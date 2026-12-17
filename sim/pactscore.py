"""sim.pactscore - B121 diplomatic-effect execution core over a synthetic 3-faction world.

Executes the B109 30-row relation table and the B57 AI diplomatic choice turn by turn
on one world (factions 0,1,2; no human in the world), recording for every action the
pre/post relation words, states, B-word/cell values and the classified effect tags on
faction state.  Reuses sim.diplo (B51), sim.diplo2core (B109), sim.relations (B36)
and sim.aidiplo (B57 expel fixture) - no new law is invented here.
"""
import hashlib
import json

from sim import aidiplo as AD
from sim import diplo as D
from sim import diplo2core as X
from sim import relations as R

TURNS = 50
ACTORS = (0, 1, 2)
HUMAN = -1
LEASE_MASK = X.LEASE_MASK          # 0x40 SET_TREATY / lease arm
LEASE_TICKS = X.LEASE_TICKS        # 50
SLOT_SEED = 1                      # declared fixture: 0x94d5dc slot dwords start nonzero

STATE_BITS = (("pact", R.PACT), ("treaty", R.TREATY), ("truce", R.TRUCE),
              ("commlink", R.COMMLINK))


def sha16(obj):
    blob = json.dumps(obj, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16], blob


def policy_plan(actors=ACTORS):
    """B57 pairing/partner lists for an arbitrary actor set.

    Disjoint pairs as in B57 (range(0, len-1, 2)); an odd leftover actor has no match
    partner (no turn-0 lease) but still gets its allowed action list and the B57
    rotation formula.
    """
    actors = list(actors)
    match = [(actors[i], actors[i + 1]) for i in range(0, len(actors) - 1, 2)]
    partner_of = {}
    for a, b in match:
        partner_of[a] = b
        partner_of[b] = a
    allowed = {f: [p for p in actors if p != f and p != partner_of.get(f)]
               for f in actors}
    return match, partner_of, allowed


def plan_for(rnd, f, actors, partner_of, allowed):
    """The B57 hook choice for one (turn, faction): turn-0 lease for a matched actor,
    then SCHEDULE[rnd % 8] on the B57-rotated partner.  Identical to
    sim.diplo2core.ai_rows whenever f has a match partner (`f in partner_of`)."""
    actors = list(actors)
    out = []
    if rnd == 0 and f in partner_of:
        out.append(("lease", partner_of[f]))
    kind = AD.SCHEDULE[rnd % 8]
    if kind and f in actors:
        others = allowed.get(f) or []
        if others:
            partner = others[((rnd // 8) + actors.index(f)) % len(others)]
            out.append((kind, partner))
    return out


def effect_tags(pre, post, slot_before=0, slot_after=0):
    """Classify one relation-word transition onto faction state."""
    t = []
    if not (pre & R.AT_WAR) and (post & R.AT_WAR):
        t.append("declares_war")
    if (pre & R.AT_WAR) and not (post & R.AT_WAR):
        t.append("ends_war")
    if (pre & R.LADDER_MASK) and not (post & R.LADDER_MASK):
        t.append("ladder_cleared")
    if not (pre & R.COMMLINK) and (post & R.COMMLINK):
        t.append("commlink_added")
    for nm, bit in (("pact_added", R.PACT), ("treaty_added", R.TREATY),
                    ("truce_added", R.TRUCE)):
        if not (pre & bit) and (post & bit):
            t.append(nm)
    if (post & R.PACT) and (post & R.TREATY):
        t.append("pact_implies_treaty")
    if slot_before != 0 and slot_after == 0:
        t.append("slot_zeroed")
    return t


def faction_state(d, f, actors):
    """Per-faction state snapshot: raw words, state names, partner sets, lease cells."""
    words = [d.A[f][p] for p in actors]
    return {
        "words": words,
        "states": [X.state_of(w) for w in words],
        "partners": {name: [p for p in actors if d.A[f][p] & bit]
                     for name, bit in STATE_BITS},
        "at_war": [p for p in actors if d.A[f][p] & R.AT_WAR],
        "cells": [d.C[f][p] for p in actors],
    }


def founding_contact_law(word, human_mask, founder, rival, founder_contact=True):
    """FUN_004cca50 guard (ghidra_out/shard_012.c:595-605), decoded:

    if founder contact flag != 0, rival found and != founder, pair word has neither
    PACT nor AT_WAR ((word & 0x11) == 0), and one side is human (0x985b10 bit), then
    no treaty bit 0x2 -> FUN_00551a20(founder, rival, 0x10) declares VENDETTA; with a
    treaty the FUN_005076d0 query branch runs instead.
    """
    if not founder_contact:
        return "skipped:no-contact"
    if rival < 0:
        return "skipped:no-rival"
    if rival == founder:
        return "skipped:self"
    if word & 0x11:
        return "skipped:pact-or-war"
    if not ((human_mask & (1 << founder)) or (human_mask & (1 << rival))):
        return "skipped:no-human"
    if word & 0x2:
        return "query:no-vendetta"
    return "vendetta"


class PacWorld(object):
    """The synthetic 3-faction world: B109 state machine + B57 choice + B37 tick."""

    def __init__(self, actors=ACTORS, human=HUMAN, turns=TURNS, slot_seed=SLOT_SEED):
        self.actors = list(actors)
        self.human = human
        self.turns = turns
        self.d = D.Diplomacy(n=len(self.actors), human=human)
        self.m = X.Diplomacy2(self.d)
        self.match, self.partner_of, self.allowed = policy_plan(self.actors)
        self.slot_seed = slot_seed
        for f in range(self.d.n):
            for p in range(self.d.n):
                self.d.rel.slot[(f, p)] = slot_seed
        self.events = []
        self.turn_log = []
        self.trace = []
        self.arms = []
        self.expired = []

    def apply_event(self, rnd, f, p, kind):
        d = self.d
        pre_ab, pre_ba = d.A[f][p], d.A[p][f]
        pre_b = (d.B[f][p], d.B[p][f])
        pre_c = (d.C[f][p], d.C[p][f])
        slot_before = d.rel.slot.get((f, p), 0) + d.rel.slot.get((p, f), 0)
        if kind == "lease":
            d.arm_lease(f, p, LEASE_MASK)
            self.arms.append((rnd, f, p))
        elif kind == "expel":
            W = AD.expel_fixture(f, p)
            d.expel(f, p, W)
        else:
            self.m.apply(f, p, kind)
        post_ab, post_ba = d.A[f][p], d.A[p][f]
        slot_after = d.rel.slot.get((f, p), 0) + d.rel.slot.get((p, f), 0)
        tags = effect_tags(pre_ab, post_ab, slot_before, slot_after)
        if kind == "expel":
            tags = tags + ["expel"]
        ev = {
            "turn": rnd, "actor": f, "target": p, "action": kind,
            "pre_word": pre_ab, "post_word": post_ab,
            "mirror_pre": pre_ba, "mirror_post": post_ba,
            "pre_state": X.state_of(pre_ab), "post_state": X.state_of(post_ab),
            "b_pre": list(pre_b), "b_post": [d.B[f][p], d.B[p][f]],
            "cell_pre": list(pre_c), "cell_post": [d.C[f][p], d.C[p][f]],
            "slot_pre": slot_before, "slot_post": slot_after,
            "effects": tags,
        }
        self.events.append(ev)
        self.trace.append((rnd, f, kind, p))
        return ev

    def run(self):
        for rnd in range(self.turns):
            evs = []
            for f in self.actors:
                for (kind, p) in plan_for(rnd, f, self.actors, self.partner_of,
                                          self.allowed):
                    evs.append(self.apply_event(rnd, f, p, kind))
            exp = self.d.tick()
            for (f, p) in exp:
                self.expired.append((rnd, f, p))
            snap = {str(f): faction_state(self.d, f, self.actors)
                    for f in self.actors}
            self.turn_log.append({
                "turn": rnd,
                "events": evs,
                "expired": [[f, p] for (f, p) in exp],
                "factions": snap,
            })
        return self


def human_global_check():
    """The writer's human-gated globals (0x7485b4 flag, 0x447620(0xcc), 0x5e4afc
    refresh, 0x7485b4 bit0 war-visible) on a 2-faction human-in-world pair."""
    d = D.Diplomacy(n=3, human=0)
    d.rel.slot[(0, 1)] = d.rel.slot[(1, 0)] = 1
    out = {}
    d.act(0, 1, "contact")
    out["after_contact"] = (d.rel.war_flag, d.rel.cc_calls, d.rel.refresh_calls,
                            d.rel.war_visible)
    d.act(0, 1, "truce")
    d.act(0, 1, "treaty")
    d.act(0, 1, "pact")
    out["after_pact"] = (d.rel.war_flag, d.rel.cc_calls, d.rel.refresh_calls,
                         d.rel.war_visible)
    d.rel.war_visible = 1          # fixture: war-visible flag set so the peace clear is observable
    d.act(0, 1, "vendetta")
    out["after_war"] = (d.rel.war_flag, d.rel.cc_calls, d.rel.refresh_calls,
                        d.rel.war_visible, d.rel.slot.get((0, 1), 0))
    d.act(0, 1, "truce")
    out["after_peace"] = (d.rel.war_flag, d.rel.cc_calls, d.rel.refresh_calls,
                          d.rel.war_visible)
    d2 = D.Diplomacy(n=3, human=0)
    d2.act(1, 2, "vendetta")
    out["nonhuman_war"] = (d2.rel.war_flag, d2.rel.cc_calls, d2.rel.refresh_calls,
                           d2.rel.war_visible)
    return out

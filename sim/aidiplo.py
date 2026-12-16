"""sim.aidiplo - rung B57: AI diplomacy wired into the B44 50-turn AI turn loop.

Reuses the settled legs, no new law: the B51 `Diplomacy` pair model (A 0x94d448 / B 0x94d468 /
cell 0x94d4c8) over the B36-B40 laws is driven by a DECLARED deterministic AI action-policy
fixture from the `sim.ai.simulate` diplo_hook/diplo_end callbacks (B44 loop unchanged when the
hooks are None).

Policy fixture (declared): the six base-holding AI factions of m54b_clean.SAV (human slot 3;
faction 0 holds no base) are paired for a stable 50-tick treaty lease (pairs (1,2),(4,5),(6,7),
armed by arm_lease(0x40) at turn 0) and otherwise act on a rotating partner from the four
non-matched AI factions on an 8-turn schedule: contact, truce, treaty, pact, vendetta, expel,
contact (turn r % 8 = 0..6), no action at 7.  The expel is the B40 host over a declared
expelhost fixture.  One B37 tick() runs per turn after the faction phases.

`python3 -u -m sim.aidiplo` prints `PASS B57: <n>/<n> gates  digest <hex16>` and writes
evidence/b57_aidiplo.txt.  NO /proc, NO gdb, NO Wine, NO game-binary load.
"""
import argparse
import hashlib
import json
import os
import sys
from collections import Counter

from sim import ai as AI
from sim import expelhost as EH
from sim import relations as R
from sim import treaty as T
from sim.diplo import ACTIONS, A_OFF, B_OFF, CELL_OFF, LEASE_IMM, Diplomacy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b57_aidiplo.txt")
TURNS = AI.TURNS
KINDS = ["contact", "truce", "treaty", "pact", "vendetta", "lease", "expel"]
SCHEDULE = ["contact", "truce", "treaty", "pact", "vendetta", "expel", "contact", None]
B44_DIGEST = "4c5edb1a92011258"
ANCHOR = "e309f628c0c0e92a"   # pinned on the measured run (review-hardened v2)
LINES = []
FAIL = []


def gate(gid, cond, msg):
    ok = bool(cond)
    line = "%s %s %s" % ("ok  " if ok else "BAD ", gid, msg)
    LINES.append(line)
    print(line)
    if not ok:
        FAIL.append(gid)
    return ok


def say(msg=""):
    LINES.append(msg)
    print(msg)


def sha16(obj):
    blob = json.dumps(obj, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16], blob


def expel_fixture(host, guest):
    """Declared B40 host fixture: a guest unit standing on host land, guest base at (20,10),
    ring tiles host land, no ring entry (ac860 0) -> the direct nearest-base relocation path."""
    tiles = {(10, 10): EH.LAND(host)}
    for k in range(len(EH.RING_DX)):
        tiles[(10 + EH.RING_DX[k], 10 + EH.RING_DY[k])] = EH.LAND(host)
    return EH._world([EH._unit(10, 10, guest)], tiles, bases=[(20, 10, guest)], ac860={0: 0})


class DiploRun(object):
    """The declared AI diplomacy policy over one B51 Diplomacy model in the B44 loop."""

    def __init__(self, rival=None):
        self.rival = rival
        self.d = None
        self.initialized = False
        self.counts = [Counter() for _ in range(8)]
        self.trace = []
        self.expel_details = []
        self.expired = []
        self.tick_log = []
        self.diag_ok = True
        self.diag_max = 0
        self.self_targets = 0
        self.tick_ok = True
        self.lease_cells = {}
        self.arms = []
        self.ticks = 0
        self.law_violations = []
        self.law_max_pact = 0
        self.law_max_war = 0
        self.calls = []
        self.world_mutations = 0
        self.diag_snapshots = 0
        self.tick_pair_checks = 0
        self.nonlease_max = 0

    # ---- lazy init from the live world's save facts
    def init(self, world):
        self.human = world.sv.own_player
        self.actors = sorted(set(b["owner"] for b in world.bases
                                 if b["owner"] != self.human))
        self.d = Diplomacy(human=self.human)
        self.match = [(self.actors[i], self.actors[i + 1])
                      for i in range(0, len(self.actors) - 1, 2)]
        self.partner_of = {}
        for a, b in self.match:
            self.partner_of[a], self.partner_of[b] = b, a
        self.allowed = {f: [p for p in self.actors
                            if p != f and p != self.partner_of.get(f)]
                        for f in self.actors}
        self.initialized = True

    # ---- the per-faction policy hook (one call per AI faction phase)
    def hook(self, world, f, rnd, counts, events):
        sig0 = world_sig(world)
        self.calls.append((rnd, f))
        self._hook(world, f, rnd)
        if world_sig(world) != sig0:
            self.world_mutations += 1

    def _hook(self, world, f, rnd):
        if not self.initialized:
            self.init(world)
        if self.rival == "silent":
            return
        if f == self.human:
            if self.rival != "human_acts":
                return
        elif f not in self.actors:
            return
        if rnd == 0 and f in self.actors:
            self.do_lease(f, self.partner_of[f], rnd)
        if f not in self.actors:
            return
        kind = SCHEDULE[rnd % 8]
        if not kind:
            return
        others = self.allowed[f]
        partner = others[((rnd // 8) + self.actors.index(f)) % len(others)]
        if self.rival == "self_target":
            partner = f
        self.do_action(f, partner, kind, rnd)

    def do_lease(self, f, p, rnd):
        self.d.arm_lease(f, p, 0x40)
        self.counts[f]["lease"] += 1
        self.trace.append((rnd, f, "lease", p))
        self.arms.append((rnd, f, p))
        self.lease_cells[(f, p)] = [self.d.C[f][p]]
        self.check_diag()
        self.check_laws()

    def do_action(self, f, p, kind, rnd):
        if f == p:
            self.self_targets += 1
        if kind == "expel":
            if f == p:
                self.self_targets += 1
            W = expel_fixture(f, p)
            n = self.d.expel(f, p, W)
            self.expel_details.append((rnd, f, p, n))
        else:
            self.d.act(f, p, kind)
        self.counts[f][kind] += 1
        self.trace.append((rnd, f, kind, p))
        self.check_diag()
        self.check_laws()

    def check_diag(self):
        self.diag_snapshots += 1
        for M in (self.d.A, self.d.B, self.d.C):
            for f in range(self.d.n):
                v = M[f][f]
                if v:
                    self.diag_ok = False
                    self.diag_max = max(self.diag_max, v)

    def check_laws(self):
        """B36 word-A law consistency over the shared matrices at this snapshot."""
        A, n = self.d.A, self.d.n
        pact = war = 0
        for f in range(n):
            for p in range(n):
                a = A[f][p]
                if a & R.PACT:
                    pact += 1
                if a & R.AT_WAR:
                    war += 1
                if (a & R.PACT) and (a & R.AT_WAR):
                    self.law_violations.append((f, p, "pact+war"))
                if (a & R.AT_WAR) and (a & R.WAR_SET) != R.WAR_SET:
                    self.law_violations.append((f, p, "war-lacks-80000108"))
                if (a & R.PACT) and (a & R.UPGRADE) != R.UPGRADE:
                    self.law_violations.append((f, p, "pact-lacks-upgrade"))
                if (a & 0x1F) != (A[p][f] & 0x1F):
                    self.law_violations.append((f, p, "status-asym"))
        self.law_max_pact = max(self.law_max_pact, pact)
        self.law_max_war = max(self.law_max_war, war)

    # ---- per-round upkeep: one B37 tick over every ordered pair (with invariant checks)
    def end_round(self, world, rnd):
        sig0 = world_sig(world)
        self._end_round(world, rnd)
        if world_sig(world) != sig0:
            self.world_mutations += 1

    def _end_round(self, world, rnd):
        if not self.initialized:
            self.init(world)
        if self.rival == "no_tick":
            return
        d = self.d
        n = d.n
        before = [[(d.A[f][p], d.C[f][p]) for p in range(n)] for f in range(n)]
        for f in range(n):
            if before[f][f][0] or before[f][f][1] or d.B[f][f]:
                self.diag_ok = False
        exp = d.tick()
        self.ticks += 1
        for f in range(n):
            for p in range(n):
                self.tick_pair_checks += 1
                a0, c0 = before[f][p]
                a1, c1 = d.A[f][p], d.C[f][p]
                if c0 > 0:
                    if c1 != c0 - 1:
                        self.tick_ok = False
                    if c0 == 1:
                        if c1 != 0 or (a0 & T.SET_TREATY and a1 & T.SET_TREATY):
                            self.tick_ok = False
                elif c1 != 0:
                    self.tick_ok = False
                if self.diag_ok and (f == p) and (a1 or d.B[f][p] or c1):
                    self.diag_ok = False
                if (f, p) not in self.lease_cells and c1:
                    self.nonlease_max = max(self.nonlease_max, c1)
        for (a, b) in exp:
            self.expired.append((rnd, a, b))
        for (a, b), cells in self.lease_cells.items():
            cells.append(d.C[a][b])
        for (f, p) in self.match:
            c = d.C[f][p]
            if c > 0 and not (d.A[f][p] & T.SET_TREATY):
                self.tick_ok = False
        self.tick_log.append((rnd, len(exp), sorted(exp)))
        self.check_diag()
        self.check_laws()


def world_sig(w):
    """Observable base-loop state the diplomacy hook must never touch (G5 separation)."""
    return (tuple(w.energy), len(w.bases), len(w.units), tuple(w.techs),
            tuple(w.tech), tuple(w.acc), tuple(w.rem), tuple(w.thr))


def run(rival=None, snapshots=None):
    dr = DiploRun(rival=rival)
    res = AI.simulate(turns=TURNS, diplo_hook=dr.hook, diplo_end=dr.end_round,
                      snapshots=snapshots)
    return dr, res


def run_digest(dr, res):
    base_dig, _blob = AI.run_digest(res)
    payload = {
        "base": base_dig,
        "counts": {str(f): dict(sorted(dr.counts[f].items())) for f in range(8)},
        "trace": dr.trace,
        "calls": dr.calls,
        "expired": dr.expired,
        "tick_log": dr.tick_log,
        "diag_ok": dr.diag_ok, "diag_max": dr.diag_max,
        "diag_snapshots": dr.diag_snapshots,
        "tick_ok": dr.tick_ok, "tick_pair_checks": dr.tick_pair_checks,
        "nonlease_max": dr.nonlease_max, "world_mutations": dr.world_mutations,
        "self_targets": dr.self_targets,
        "A": dr.d.A if dr.d else None, "B": dr.d.B if dr.d else None,
        "C": dr.d.C if dr.d else None,
        "expel": dr.expel_details,
    }
    dig, blob = sha16(payload)
    return dig, blob, base_dig


def expected_counts():
    """Schedule arithmetic over TURNS: SCHEDULE[r % 8] per faction plus the turn-0 lease."""
    c = Counter()
    for r in range(TURNS):
        k = SCHEDULE[r % 8]
        if k:
            c[k] += 1
    c["lease"] = 1
    return dict(sorted(c.items()))


def phase_order(human):
    """The B3 successor walk from the human slot: the order sim.ai iterates phases."""
    from sim import turn as soturn
    eng = soturn.Engine(2150, human=human)
    out = []
    s = human
    for _ in range(len(eng.order)):
        s = eng._successor(s)
        out.append(s)
    return out


def expected_trace(actors, partner_of, allowed, call_order):
    """The declared schedule re-derived from the policy formula: every row's kind + partner."""
    rows = []
    for rnd in range(TURNS):
        for f in call_order:
            if f not in actors:
                continue
            if rnd == 0:
                rows.append((0, f, "lease", partner_of[f]))
            kind = SCHEDULE[rnd % 8]
            if kind:
                others = allowed[f]
                partner = others[((rnd // 8) + actors.index(f)) % len(others)]
                rows.append((rnd, f, kind, partner))
    return rows


def accept(out_path=EVID):
    LINES[:] = []
    FAIL[:] = []
    say("B57  AI diplomacy in the B44 turn loop: B51 pair model (A/B/cell) over B36-B40 laws")
    say("     declared policy: 6 base-holding AI factions, stable 50-tick leases, 8-turn ladder,")
    say("     B40 expel fixture, one B37 tick per turn; 50 turns headless (m54b_clean.SAV)")
    snaps_h, snaps_b = [], []
    dr, res = run(snapshots=snaps_h)
    dr2, res2 = run()
    say("POLICY DECLARED: actors = sorted base-holding non-human factions %s from save; "
        "human slot %d excluded; schedule %s; live AI attitude/caller UNMODELED"
        % (dr.actors, dr.human, SCHEDULE))
    dig1, blob1, base1 = run_digest(dr, res)
    dig2, blob2, base2 = run_digest(dr2, res2)
    base_only = AI.simulate(turns=TURNS, snapshots=snaps_b)
    base_dig0, base_blob0 = AI.run_digest(base_only)
    base_blob1 = AI.run_digest(res)[1]
    w = res["world"]
    sv = w.sv
    d = dr.d

    # ---- G0 pins + save facts + B44 base digest
    pins = (A_OFF == 0x94D448 and B_OFF == 0x94D468 and B_OFF - A_OFF == 0x20
            and CELL_OFF == 0x94D4C8 and LEASE_IMM == T.ARM_CELL_VALUE == 0x32
            and T.SET_TREATY == 0x40 and R.WAR_SET == 0x80000108
            and ACTIONS == R.ACTIONS
            and SCHEDULE == ["contact", "truce", "treaty", "pact", "vendetta", "expel",
                             "contact", None]
            and dr.match == [(1, 2), (4, 5), (6, 7)])
    say("")
    say("G0  pins: A=%#x B=%#x (+%#x) cell=%#x lease=%#x actions=%s"
        % (A_OFF, B_OFF, B_OFF - A_OFF, CELL_OFF, LEASE_IMM,
           {k: hex(v) for k, v in sorted(ACTIONS.items())}))
    say("    save year=%d human=%d actors=%s match=%s; B44 base digest no-hook=%s pinned=%s"
        % (sv.year, sv.own_player, dr.actors, dr.match, base_dig0, B44_DIGEST))
    gate("G0", pins and sv.year == 2150 and sv.own_player == 3
         and dr.actors == [1, 2, 4, 5, 6, 7] and len(dr.actors) == 6
         and base_dig0 == B44_DIGEST,
         "B51 offsets/masks/lease literal and save facts (2150/human 3/6 base-holding AI "
         "actors) pinned; the unhooked B44 run digest equals the pin %s" % B44_DIGEST)

    # ---- G1 the 50-turn run + per-faction diplo action counts
    want_counts = {"contact": 13, "truce": 7, "treaty": 6, "pact": 6, "vendetta": 6,
                   "expel": 6, "lease": 1}
    exp = expected_counts()
    tbl_ok = all(dict(dr.counts[f]) == exp for f in dr.actors)
    human_acts = sum(dr.counts[dr.human].values())
    total = sum(sum(dr.counts[f].values()) for f in range(8))
    call_order = [f for f in phase_order(dr.human) if f != dr.human]
    exp_calls = [(r, f) for r in range(TURNS) for f in call_order]
    calls_ok = dr.calls == exp_calls and len(dr.calls) == TURNS * len(call_order)
    exp_trace = expected_trace(dr.actors, dr.partner_of, dr.allowed, call_order)
    trace_ok = dr.trace == exp_trace
    say("")
    say("PER-FACTION DIPLO ACTION COUNTS over %d turns (human = slot %d, NO actions):"
        % (TURNS, dr.human))
    say("  fac  " + " ".join("%8s" % k for k in KINDS) + "   total")
    for f in range(8):
        say("  %3d  " % f + " ".join("%8d" % dr.counts[f].get(k, 0) for k in KINDS)
            + "   %5d" % sum(dr.counts[f].values()))
    say("    expected per actor: %s (schedule arithmetic %s)" % (want_counts, exp))
    say("    hook calls=%d order/turn=%s expected=%s; trace rows=%d exact schedule+partner=%s"
        % (len(dr.calls), call_order, exp_calls[:len(call_order)], len(dr.trace), trace_ok))
    gate("G1", res["engine"].year == 2150 + TURNS == 2200
         and (res["engine"].cur, res["engine"].tf) == (dr.human, 0)
         and human_acts == 0 and dr.ticks == TURNS and total == 6 * 45
         and exp == want_counts and tbl_ok
         and all(dr.counts[f][k] >= 1 for f in dr.actors for k in KINDS)
         and call_order == [4, 5, 6, 7, 0, 1, 2] and calls_ok and trace_ok,
         "year 2150->%d, 6 AI actors issued %d diplo actions (45 each: contact 13 truce 7 "
         "treaty 6 pact 6 vendetta 6 expel 6 lease 1), human %d, %d ticks; hook fired %d "
         "times in the B3 order %s and every trace row matches the schedule+partner formula"
         % (res["engine"].year, total, human_acts, dr.ticks, len(dr.calls), call_order))

    # ---- G2 B36 word-A law consistency on every snapshot
    fin_pact = fin_war = 0
    fin_viol = []
    for f in range(8):
        for p in range(8):
            a = d.A[f][p]
            if a & R.PACT:
                fin_pact += 1
            if a & R.AT_WAR:
                fin_war += 1
            if (a & R.PACT) and (a & R.AT_WAR):
                fin_viol.append((f, p, "pact+war"))
            if (a & R.AT_WAR) and (a & R.WAR_SET) != R.WAR_SET:
                fin_viol.append((f, p, "war-lacks-80000108"))
            if (a & R.PACT) and (a & R.UPGRADE) != R.UPGRADE:
                fin_viol.append((f, p, "pact-lacks-upgrade"))
            if (a & 0x1F) != (d.A[p][f] & 0x1F):
                fin_viol.append((f, p, "status-asym"))
    say("")
    say("G2  snapshot law checks: violations=%d final_violations=%d max_pact_pairs=%d "
        "max_war_pairs=%d final_war=%d final_pact=%d final_nonzero_A=%d"
        % (len(dr.law_violations), len(fin_viol), dr.law_max_pact, dr.law_max_war,
           fin_war, fin_pact, sum(1 for f in range(8) for p in range(8) if d.A[f][p])))
    gate("G2", not dr.law_violations and not fin_viol and dr.law_max_pact == 12
         and dr.law_max_war == 24 and fin_war == 12 and fin_pact == 0,
         "after every action/tick and on the final state: no A pair holds PACT|AT_WAR "
         "together, every AT_WAR word carries 0x80000108, every PACT word carries 0x1|0x2, "
         "low status bits symmetric; pinned max pact %d / war %d pairs and final war %d"
         % (dr.law_max_pact, dr.law_max_war, fin_war))

    # ---- G3 no self-pair writes
    tr_self = sum(1 for (_r, f, _k, p) in dr.trace if f == p)
    ex_self = sum(1 for (_r, f, p, _n) in dr.expel_details if f == p)
    final_diag = max([d.A[f][f] for f in range(8)] + [d.B[f][f] for f in range(8)]
                     + [d.C[f][f] for f in range(8)])
    say("")
    say("G3  no self-pair: diagonals all zero=%s max=%d; action actor==target %d; "
        "expel host==guest %d (policy self_targets=%d, trace rows=%d, diag snapshots=%d == "
        "trace+ticks %d)"
        % (dr.diag_ok, dr.diag_max, tr_self, ex_self, dr.self_targets, len(dr.trace),
           dr.diag_snapshots, len(dr.trace) + dr.ticks))
    gate("G3", dr.diag_ok and dr.diag_max == 0 and final_diag == 0
         and dr.self_targets == 0 and tr_self == 0 and ex_self == 0
         and dr.diag_snapshots == len(dr.trace) + dr.ticks,
         "diagonal A/B/C stay 0 at every snapshot (%d: after each of %d trace actions/leases "
         "and each of %d ticks, pre-tick included); %d actions and %d expels all target a "
         "distinct faction (self_targets 0)"
         % (dr.diag_snapshots, len(dr.trace), dr.ticks, len(dr.trace), len(dr.expel_details)))

    # ---- G4 B37 lease tick holds
    exp_pairs = sorted(set((a, b) for (_r, a, b) in dr.expired))
    exp_turns = sorted(set(r for (r, _a, _b) in dr.expired))
    lease_ok = all(len(c) == TURNS + 1 and c[0] == 50 and c[-1] == 0
                   and all(c[i] - c[i + 1] == 1 for i in range(TURNS))
                   for c in dr.lease_cells.values())
    fin_lease = (all(d.C[f][p] == 0 and not (d.A[f][p] & T.SET_TREATY)
                     for f, p in dr.lease_cells)
                 and all(d.C[f][p] == 0 for f in range(8) for p in range(8)))
    sample = dr.lease_cells.get((1, 2), [])
    say("")
    say("G4  lease tick: arms=%d expired=%d turns=%s pairs=%s tick_ok=%s final cells zero=%s; "
        "pair checks=%d (== %d*%d) nonlease_max_cell=%d; cell (1,2): t0=%s t1=%s t49=%s t50=%s"
        % (len(dr.arms), len(dr.expired), exp_turns, exp_pairs, dr.tick_ok, fin_lease,
           dr.tick_pair_checks, TURNS, 64, dr.nonlease_max,
           sample[0] if sample else None, sample[1] if len(sample) > 1 else None,
           sample[-2] if len(sample) > 1 else None, sample[-1] if sample else None))
    gate("G4", dr.tick_ok and dr.ticks == TURNS and len(dr.arms) == 6
         and len(dr.expired) == 6 and exp_turns == [TURNS - 1]
         and exp_pairs == sorted(dr.match + [(b, a) for a, b in dr.match])
         and lease_ok and fin_lease
         and dr.tick_pair_checks == TURNS * 64 and dr.nonlease_max == 0,
         "6 directed leases armed cell 50 at t0 decrement exactly 1 per tick over %d ticks, "
         "0x40 present until the tick cell reaches 0, 6 expiries at t%d, every cell ends 0; "
         "each tick checked all %d ordered pairs (%d checks), no non-lease cell ever nonzero"
         % (TURNS, TURNS - 1, 64, dr.tick_pair_checks))

    # ---- G5 B44 parity: the hook never perturbs the base AI loop
    say("")
    say("G5  B44 parity: no-hook digest=%s hooked base digest=%s observable blob equal=%s "
        "snapshots equal=%s (%d) world_mutations=%d (pinned %s)"
        % (base_dig0, base1, base_blob0 == base_blob1, snaps_h == snaps_b, len(snaps_h),
           dr.world_mutations, B44_DIGEST))
    gate("G5", base_dig0 == B44_DIGEST == base1 and base_blob0 == base_blob1
         and snaps_h == snaps_b and len(snaps_h) == TURNS and dr.world_mutations == 0,
         "the 50-turn base observable log and every per-turn snapshot are byte-identical with "
         "and without the diplomacy hook, digest %s; the hook left the base-loop world "
         "state unchanged on all %d calls (world_mutations 0)"
         % (B44_DIGEST, len(dr.calls) + dr.ticks))

    # ---- G6 determinism + anchors twice
    a1 = run_digest(*run())[0]
    a2 = run_digest(*run())[0]
    say("")
    say("G6  digest %s / %s  anchors %s / %s  pinned=%s  (%d B payload)"
        % (dig1, dig2, a1, a2, ANCHOR, len(blob1)))
    gate("G6", dig1 == dig2 and blob1 == blob2 and a1 == a2 == dig1 == ANCHOR,
         "two full runs and two fresh anchor replays give the identical digest %s" % dig1)

    # ---- G7 rivals fail on the printed numbers
    rs, _ = run(rival="self_target")
    rn, _ = run(rival="no_tick")
    rq, _ = run(rival="silent")
    n_s = sum(sum(c.values()) for c in rs.counts)
    n_q = sum(sum(c.values()) for c in rq.counts)
    ps = (not rs.diag_ok) and rs.diag_max == 2148532504 and rs.self_targets == 300
    pn = rn.ticks == 0 and rn.expired == [] and rn.tick_log == []
    pq = n_q == 0 and rq.trace == []
    say("")
    say("G7  rivals: self-target policy diag_max=%d self_targets=%d (%d actions) pinned "
        "2148532504/300; tick-skip policy ticks=%d expired=%d tick_log=%d pinned 0/0/0; "
        "silent policy actions=%d trace=%d pinned 0/0"
        % (rs.diag_max, rs.self_targets, n_s, rn.ticks, len(rn.expired), len(rn.tick_log),
           n_q, len(rq.trace)))
    gate("G7", ps and pn and pq,
         "each rival's exact printed numbers are pinned and fail the model's invariants: "
         "self-pair diagonal %d / self_targets %d, tick-skip %d ticks / %d expiries, silent "
         "%d actions" % (rs.diag_max, rs.self_targets, rn.ticks, len(rn.expired), n_q))

    dig = hashlib.sha256("\n".join(LINES).encode("utf-8")).hexdigest()[:16]
    gl = [l for l in LINES if l.startswith(("ok  ", "BAD "))]
    n_ok = sum(1 for l in gl if l.startswith("ok  "))
    if FAIL:
        code = "FAIL B57: %d/%d gates  red=%s  digest %s" % (n_ok, len(gl),
                                                             sorted(set(FAIL)), dig)
        LINES.append(code)
        print(code)
        return 1
    code = "PASS B57: %d/%d gates  digest %s" % (n_ok, len(gl), dig)
    LINES.append(code)
    print(code)
    if not os.environ.get("B57_NOEVID"):
        open(out_path, "w").write("\n".join(LINES) + "\n")
    return 0


def main(argv=None):
    return accept()


if __name__ == "__main__":
    sys.exit(main())

"""sim.aicombat - rung B61 (slice P20): combat in the AI turn loop.

Accept: python3 -u -m sim.aicombat -> PASS B61: n/n gates  digest <hex>
        writes evidence/b61_aicombat.txt

AI factions issue attack orders through the B54 order layer (OrderUnit.issue("move_to")
byte 0x18 + apply_round under the B25/B7 movement economy) and arrived fights resolve
through the B52 combat law (sim.combat.resolve / promote) inside the B44 50-turn run
(sim.ai.simulate combat_hook).  The attack policy is a DECLARED fixture (BUILD_SPINE B61).
NO /proc, NO gdb, NO Wine, NO game-binary load.
"""
import hashlib
import json
import os
import sys
from collections import Counter

from sim import ai as AI
from sim import combat as C
from sim import orders as O
from sim import units as U

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b61_aicombat.txt")
TURNS = AI.TURNS
B44_DIGEST = "4c5edb1a92011258"
MORALE0 = 2
ORDER_ATTACK = 0x18
D_CHASSIS, D_WEAPON, D_ARMOR, D_REACTOR, D_PLAN = 0x24, 0x25, 0x26, 0x27, 0x2A
DESIGN_STRIDE = 52
# alpha #CHASSIS index -> alpha #TRIAD domain (0 Land, 1 Sea, 2 Air); declared mapping
CHASSIS_DOMAIN = {0: 0, 1: 0, 2: 0, 3: 1, 4: 1, 5: 2, 6: 2, 7: 2, 8: 2}
SEED = 0x434F4D42
ANCHOR = "bbfea0776373c7b0"          # pinned on the hardened 50-turn run (review #457)
HEAD = ["B61  combat in the AI turn loop - B54 attack orders (0x18 move_to) + B52 combat law",
        "     inside the B44 50-turn run; declared attack-policy fixture (m54b_clean.SAV, 2150)"]
DECLARED = ("DECLARED UNMODELED: real attack-from-ring action/stacking legality/base defense, "
            "artillery/bombard/airdrop/retreat, stack loop, combat modifier triggers (empty), "
            "SE/faction effective morale (fixed 2), design upgrades, live AI target-priority "
            "policy and caller, PRNG distribution/seed (LCG fixture), messages/cleanup")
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


class LcgRng(object):
    """Declared deterministic rng fixture: 31-bit LCG, randrange(n) = state % n."""

    def __init__(self, seed=SEED):
        self.state = seed & 0x7FFFFFFF
        self.rolls = 0

    def randrange(self, n):
        if n <= 1:
            return 0
        self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
        self.rolls += 1
        return self.state % n


def design(sv, t):
    """One 52-B design row from the save's table (M354/M359 offsets)."""
    off = sv.units_pred - AI.DESIGN_BLOCK + DESIGN_STRIDE * t
    rec = sv.data[off:off + DESIGN_STRIDE]
    return {"name": rec[:32].split(b"\0")[0].decode("latin-1"),
            "chassis": rec[D_CHASSIS], "weapon": rec[D_WEAPON],
            "armor": rec[D_ARMOR], "reactor": rec[D_REACTOR], "plan": rec[D_PLAN]}


def domain_of(chassis):
    return CHASSIS_DOMAIN.get(chassis, 0)


def utype(d):
    return C.UnitType(weapon=d["weapon"], armor=d["armor"], reactor=d["reactor"],
                      plan=d["plan"], domain=domain_of(d["chassis"]), name=d.get("name", ""))


def weapon_strength(d):
    if d["weapon"] >= len(C.alpha()["WEAPONS"]):
        return 0
    return C.weapon_signed(utype(d))


def wrap_dx(a, b, W):
    dx = (b - a) % W
    if dx > W // 2:
        dx -= W
    return dx


def dist(x, y, tx, ty, W):
    return abs(wrap_dx(x, tx, W)) + abs(ty - y)


class CombatRun(object):
    """The declared AI attack policy over the B44 loop (B54 orders + B52 combat)."""

    def __init__(self, rival=None, seed=SEED):
        self.rival = rival
        self.rng = LcgRng(seed)
        self.human = None
        self.W = self.H = 0
        self.next_cid = 0
        self.dead = set()

    def init(self, world):
        self.human = world.sv.own_player
        self.W, self.H = world.W, world.H

    def _cid(self, u):
        if "cid" not in u:
            u["cid"] = self.next_cid
            self.next_cid += 1
        return u["cid"]

    def hook(self, world, f, rnd, counts, events):
        if self.human is None:
            self.init(world)
        if self.rival == "silent":
            return
        for u in list(world.units):
            if u["owner"] != f and not (self.rival == "human_units"
                                        and u["owner"] == self.human):
                continue
            if self._cid(u) in self.dead:
                continue
            self.unit_action(world, f, u, rnd, events)

    def pick_target(self, world, u, d):
        W = world.W
        best = None
        for t in world.units:
            if t is u:
                continue
            if self.rival != "friendly" and t["owner"] == u["owner"]:
                continue
            if ((t["x"] + t["y"]) & 1) != ((u["x"] + u["y"]) & 1):
                continue
            key = (dist(u["x"], u["y"], t["x"], t["y"], W), self._cid(t))
            if best is None or key < best[0]:
                best = (key, t)
        return None if best is None else best[1]

    def unit_action(self, world, f, u, rnd, events):
        d = design(world.sv, u["type"])
        armed = weapon_strength(d) != 0 or self.rival == "unarmed"
        if not armed:
            return
        cid = self._cid(u)
        target = self.pick_target(world, u, d)
        if target is None:
            return
        tcid = self._cid(target)
        tx, ty = target["x"], target["y"]
        sx, sy = u["x"], u["y"]
        dd = design(world.sv, target["type"])
        if self.rival == "teleport":
            if dist(sx, sy, tx, ty, world.W) <= 2:
                self.fight(world, f, u, target, d, dd, rnd, events)
            return
        ou = O.OrderUnit(cid, sx, sy, width=world.W, height=world.H)
        order = ou.issue("move_to", dest=(tx, ty))
        ev = ou.apply_round()
        moved = [list(p) for p in ev.get("moved", [])]
        arrived = bool(ev.get("arrived"))
        u["x"], u["y"] = ou.x, ou.y
        aev = {"turn": rnd, "kind": "attack_order", "faction": f, "owner": u["owner"],
               "unit": cid, "type": u["type"], "weapon": d["weapon"],
               "from": [sx, sy], "to": [ou.x, ou.y], "target": tcid,
               "target_owner": target["owner"], "target_type": target["type"],
               "target_pos": [tx, ty], "order": order, "moved": moved,
               "steps": len(moved), "spent": ou.spent, "arrived": arrived,
               "byte_after": ou.byte}
        events.append(aev)
        if arrived:
            self.fight(world, f, u, target, d, dd, rnd, events)

    def fight(self, world, f, attacker, defender, da, dd, rnd, events):
        ab, db = attacker.get("dmg", 0), defender.get("dmg", 0)
        am, dm = attacker.get("morale", MORALE0), defender.get("morale", MORALE0)
        ua = C.Unit(utype(da), morale=am)
        ua.damage = ab
        ud = C.Unit(utype(dd), morale=dm)
        ud.damage = db
        A = C.attack_strength(ua, ud)
        D = C.defense_strength(ud, ua)
        res = C.resolve(ua, ud, self.rng)
        winner = res["winner"]
        wu = ua if winner == "attacker" else ud
        pfrom = wu.morale
        promoted = C.promote(wu, self.rng)
        attacker["dmg"], defender["dmg"] = ua.damage, ud.damage
        attacker["morale"], defender["morale"] = ua.morale, ud.morale
        loser = defender if winner == "attacker" else attacker
        lcid = self._cid(loser)
        self.dead.add(lcid)
        for k, v in enumerate(world.units):
            if v is loser:
                del world.units[k]
                break
        cev = {"turn": rnd, "kind": "combat", "faction": f,
               "attacker": self._cid(attacker), "defender": self._cid(defender),
               "att_fac": attacker["owner"], "def_fac": defender["owner"],
               "att_type": attacker["type"], "def_type": defender["type"],
               "att_pos": [attacker["x"], attacker["y"]],
               "def_pos": [defender["x"], defender["y"]],
               "att": {"chassis": da["chassis"], "weapon": da["weapon"],
                       "armor": da["armor"], "reactor": da["reactor"], "plan": da["plan"],
                       "morale": am, "damage_before": ab},
               "def": {"chassis": dd["chassis"], "weapon": dd["weapon"],
                       "armor": dd["armor"], "reactor": dd["reactor"], "plan": dd["plan"],
                       "morale": dm, "damage_before": db},
               "A": A, "D": D, "winner": winner, "rounds": res["rounds"],
               "att_hits": res["att_hits"], "def_hits": res["def_hits"],
               "att_damage": ua.damage, "def_damage": ud.damage,
               "att_hp": ua.hp, "def_hp": ud.hp,
               "att_maxhp": ua.max_hp, "def_maxhp": ud.max_hp,
               "promoted": bool(promoted), "promoted_from": pfrom,
               "att_morale_after": ua.morale, "def_morale_after": ud.morale}
        events.append(cev)


def run(rival=None, seed=SEED):
    cr = CombatRun(rival=rival, seed=seed)
    res = AI.simulate(turns=TURNS, combat_hook=cr.hook)
    return cr, res


def run_digest(res):
    base_dig, _blob = AI.run_digest(res)
    M = analyze(res)
    w = res["world"]
    units = [[u.get("cid"), u["owner"], u["x"], u["y"], u.get("dmg", 0),
              u.get("morale", MORALE0)] for u in w.units]
    payload = {"base": base_dig, "per_turn": M["per_turn"],
               "fac": {str(f): dict(sorted(M["fac"][f].items())) for f in range(8)},
               "V": dict(sorted(M["V"].items())), "n_orders": M["n_orders"],
               "n_combats": M["n_combats"], "n_final": M["n_final"], "units": units}
    dig, blob = sha16(payload)
    return dig, payload, base_dig


def analyze(res):
    """Re-derive every observable and invariant from res['events'] (no model internals)."""
    ev = res["events"]
    w = res["world"]
    W, H = w.W, w.H
    human = w.sv.own_player
    ao = [e for e in ev if e.get("kind") == "attack_order"]
    cb = [e for e in ev if e.get("kind") == "combat"]
    per_turn = []
    for t in range(TURNS):
        o_t = sum(1 for e in ao if e["turn"] == t)
        c_t = [e for e in cb if e["turn"] == t]
        aw = sum(1 for e in c_t if e["winner"] == "attacker")
        per_turn.append((t, o_t, len(c_t), aw, len(c_t) - aw))
    fac = {f: Counter() for f in range(8)}
    for e in ao:
        fac[e["owner"]]["order"] += 1
    for e in cb:
        fac[e["att_fac"]]["fight"] += 1
        if e["winner"] == "attacker":
            fac[e["att_fac"]]["win"] += 1
            fac[e["att_fac"]]["kill"] += 1
            fac[e["def_fac"]]["loss"] += 1
        else:
            fac[e["def_fac"]]["win"] += 1
            fac[e["def_fac"]]["kill"] += 1
            fac[e["att_fac"]]["loss"] += 1
    V = Counter()
    dead = set()
    ident = {}
    lastd = {}
    lastm = {}
    arrived = Counter()
    ao_by_key = {}
    used = Counter()

    def reg(cid, own, typ):
        old = ident.get(cid)
        if old is None:
            ident[cid] = (own, typ)
        elif old != (own, typ):
            V["dup_cid"] += 1

    def indep_maxhp(p):
        """Independent 10*clamp(reactor,1,3) from the design params (plan 12 -> 1)."""
        if p["plan"] == C.SPECIAL_PLAN:
            return 1
        r = p["reactor"]
        return 10 * (1 if r < 1 else (3 if r > 3 else r))

    for e in ev:
        if e.get("kind") == "attack_order":
            reg(e["unit"], e["owner"], e["type"])
            reg(e["target"], e["target_owner"], e["target_type"])
            if e["unit"] in dead:
                V["dead_acts"] += 1
            if e["target"] in dead:
                V["dead_target"] += 1
            if e["target"] == e["unit"]:
                V["self"] += 1
            if e["target_owner"] == e["owner"]:
                V["friendly"] += 1
            if e["owner"] == human:
                V["human_actions"] += 1
            if e["owner"] != e["faction"]:
                V["wrong_owner"] += 1
            if e["weapon"] >= len(C.alpha()["WEAPONS"]) or \
                    C.weapon_signed(C.UnitType(weapon=e["weapon"])) == 0:
                V["unarmed"] += 1
            if e["order"] != ORDER_ATTACK or \
                    e["byte_after"] != (0 if e["arrived"] else ORDER_ATTACK):
                V["order_byte"] += 1
            if e["arrived"]:
                kk = (e["turn"], e["unit"], e["target"])
                arrived[kk] += 1
                ao_by_key[kk] = e
            continue
        if e.get("kind") != "combat":
            continue
        pa, pd = e["att"], e["def"]
        reg(e["attacker"], e["att_fac"], e["att_type"])
        reg(e["defender"], e["def_fac"], e["def_type"])
        if e["attacker"] == e["defender"]:
            V["self"] += 1
        if e["att_fac"] == e["def_fac"]:
            V["friendly"] += 1
        if e["att_fac"] == human:
            V["human_actions"] += 1
        if e["att_fac"] != e["faction"]:
            V["wrong_owner"] += 1
        if e["attacker"] in dead:
            V["dead_acts"] += 1
        if e["defender"] in dead:
            V["dead_target"] += 1
        k = (e["turn"], e["attacker"], e["defender"])
        if arrived.get(k):
            used[k] += 1
            a = ao_by_key[k]
            if a["to"] != e["att_pos"] or a["target_pos"] != e["def_pos"]:
                V["combat_tile"] += 1
        else:
            V["combat_without_order"] += 1
        ua = C.Unit(utype(pa), morale=pa["morale"])
        ua.damage = pa["damage_before"]
        ud = C.Unit(utype(pd), morale=pd["morale"])
        ud.damage = pd["damage_before"]
        A2, D2 = C.attack_strength(ua, ud), C.defense_strength(ud, ua)
        if (A2, D2) != (e["A"], e["D"]):
            V["law"] += 1
        if (indep_maxhp(pa), indep_maxhp(pd)) != (e["att_maxhp"], e["def_maxhp"]):
            V["law"] += 1
        if (ua.max_hp, ud.max_hp) != (e["att_maxhp"], e["def_maxhp"]):
            V["law"] += 1
        if e["att_hp"] != max(0, e["att_maxhp"] - e["att_damage"]):
            V["hp"] += 1
        if e["def_hp"] != max(0, e["def_maxhp"] - e["def_damage"]):
            V["hp"] += 1
        if e["att_hits"] + e["def_hits"] != e["rounds"]:
            V["rounds"] += 1
        win = e["winner"]
        if win == "attacker":
            okw = (e["def_damage"] >= e["def_maxhp"] and e["att_damage"] < e["att_maxhp"]
                   and e["def_hp"] == 0 and e["att_hp"] > 0)
            wb, wa = pa["morale"], e["att_morale_after"]
            lb, la = pd["morale"], e["def_morale_after"]
            wt = utype(pa)
        elif win == "defender":
            okw = (e["att_damage"] >= e["att_maxhp"] and e["def_damage"] < e["def_maxhp"]
                   and e["att_hp"] == 0 and e["def_hp"] > 0)
            wb, wa = pd["morale"], e["def_morale_after"]
            lb, la = pa["morale"], e["att_morale_after"]
            wt = utype(pd)
        else:
            okw = False
            wb = wa = lb = la = 0
            wt = utype(pa)
        if not okw:
            V["winner"] += 1
        if la != lb:
            V["morale_loss"] += 1
        if wa != wb + (1 if e["promoted"] else 0) or wa > 6 or wa < wb:
            V["promote"] += 1
        eligible = (wt.plan < 8 or C.armor_signed(wt) > 1)
        if e["promoted"]:
            if wb >= 6 or not eligible:
                V["promote"] += 1
        elif wb <= 2 and eligible:
            V["promote"] += 1
        if pa["damage_before"] != lastd.get(e["attacker"], 0):
            V["persist"] += 1
        if pd["damage_before"] != lastd.get(e["defender"], 0):
            V["persist"] += 1
        if pa["morale"] != lastm.get(e["attacker"], MORALE0):
            V["persist"] += 1
        if pd["morale"] != lastm.get(e["defender"], MORALE0):
            V["persist"] += 1
        lastd[e["attacker"]] = e["att_damage"]
        lastd[e["defender"]] = e["def_damage"]
        lastm[e["attacker"]] = e["att_morale_after"]
        lastm[e["defender"]] = e["def_morale_after"]
        dead.add(e["defender"] if win == "attacker" else e["attacker"])
    for k, n in arrived.items():
        if used[k] < n:
            V["order_without_combat"] += n - used[k]
        elif used[k] > n:
            V["combat_without_order"] += used[k] - n
    for u in w.units:
        if "cid" in u:
            cid = u["cid"]
            if cid in dead:
                V["dead_present"] += 1
            if u.get("dmg", 0) != lastd.get(cid, 0):
                V["persist"] += 1
            if u.get("morale", MORALE0) != lastm.get(cid, MORALE0):
                V["persist"] += 1
    n_complete = sum(1 for e in ev if e.get("kind") == "complete")
    n_found = sum(1 for e in ev if e.get("kind") == "found")
    n_initial = w.sv.n_units
    n_final = len(w.units)
    exp_final = n_initial + n_complete - n_found - len(cb)
    return {"ao": ao, "cb": cb, "n_orders": len(ao), "n_combats": len(cb),
            "per_turn": per_turn, "fac": fac, "V": V, "n_complete": n_complete,
            "n_found": n_found, "n_initial": n_initial, "n_final": n_final,
            "exp_final": exp_final, "acct_ok": (exp_final == n_final),
            "W": W, "H": H, "human": human}


def accept(out_path=EVID):
    LINES[:] = []
    FAIL[:] = []
    for h in HEAD:
        say(h)
    res0 = AI.simulate(turns=TURNS)
    base_dig = AI.run_digest(res0)[0]
    w0 = res0["world"]
    alpha = C.alpha()
    so, s130, s8, s7, s9 = (design(w0.sv, t) for t in (0, 130, 8, 7, 9))
    pins = (D_CHASSIS == 0x24 and D_WEAPON == 0x25 and D_ARMOR == 0x26
            and D_REACTOR == 0x27 and D_PLAN == 0x2A and DESIGN_STRIDE == 52
            and ORDER_ATTACK == O.ORDER_BYTE["move_to"] == 0x18
            and (len(alpha["WEAPONS"]), len(alpha["DEFENSES"]), len(alpha["MORALE"]),
                 len(alpha["REACTORS"]), len(alpha["PLANS"]), len(alpha["TRIAD"]))
            == (21, 10, 7, 4, 13, 3)
            and tuple(zip(U.DIR_DX, U.DIR_DY)) == O.STEP_TABLE[:8]
            and all((dx + dy) % 2 == 0 for dx, dy in O.STEP_TABLE))
    samples = (so["name"] == "Colony Pod" and so["weapon"] == 14 and weapon_strength(so) == 0
               and s130["name"] == "Laser Infantry"
               and (s130["weapon"], s130["armor"], s130["plan"]) == (1, 1, 1)
               and (s8["weapon"], s8["armor"]) == (12, 9) and weapon_strength(s8) < 0
               and s7["plan"] == 12 and s9["chassis"] == 3
               and domain_of(s9["chassis"]) == 1)
    actors = sorted(set(w0.sv.base(i)["fac"] for i in range(w0.sv.n_bases))
                    - {w0.sv.own_player})
    save_name = os.path.basename(w0.sv.path)
    facts = (save_name == "m54b_clean.SAV"
             and w0.sv.year == 2150 and w0.sv.n_bases == 18 and w0.sv.n_units == 67
             and w0.sv.own_player == 3 and actors == [1, 2, 4, 5, 6, 7])
    say("")
    say("G0  pins: design +0x24 chassis +0x25 weapon +0x26 armor +0x27 reactor +0x2a plan "
        "(stride 52); ORDER_ATTACK=%#x == orders.ORDER_BYTE['move_to']; ring8 == "
        "STEP_TABLE[:8] even parity; alpha 21/10/7/4/13/3" % ORDER_ATTACK)
    say("    save %s year=%d bases=%d units=%d human=%d actors=%s; samples: slot0 %r w%d "
        "s%d; slot130 %r w%d a%d plan%d; slot8 %r w%d a%d; slot7 plan %d; slot9 chassis %d "
        "domain %d; unhooked B44 digest=%s pinned=%s"
        % (save_name, w0.sv.year, w0.sv.n_bases, w0.sv.n_units, w0.sv.own_player, actors,
           so["name"], so["weapon"], weapon_strength(so),
           s130["name"], s130["weapon"], s130["armor"], s130["plan"],
           s8["name"], s8["weapon"], s8["armor"], s7["plan"], s9["chassis"],
           domain_of(s9["chassis"]), base_dig, B44_DIGEST))
    gate("G0", pins and samples and facts and base_dig == B44_DIGEST,
         "design offsets/stride, alpha counts 21/10/7/4/13/3, order byte 0x18, ring8 == "
         "STEP_TABLE[:8] even parity, save %s 2150/18/67/human 3/actors %s, 5 design "
         "decode samples, unhooked B44 digest == %s" % (save_name, actors, B44_DIGEST))

    cr, res = run()
    cr2, res2 = run()
    M = analyze(res)
    pt = M["per_turn"]
    say("")
    say("PER-TURN COMBAT TABLE (turn | attack orders | fights | attacker wins | defender wins):")
    for row in pt:
        if row[1] or row[2]:
            say("  t%02d  %4d  %4d  %4d  %4d" % row)
    say("  ALL   %4d  %4d  %4d  %4d" % (M["n_orders"], M["n_combats"],
                                        sum(r[3] for r in pt), sum(r[4] for r in pt)))
    say("")
    say("PER-FACTION COMBAT COUNTS (owner side: orders issued, fights, wins, losses, kills):")
    say("  fac  orders  fights   wins  losses   kills")
    for f in range(8):
        c = M["fac"][f]
        say("  %3d  %6d  %6d  %6d  %6d  %6d" % (f, c["order"], c["fight"], c["win"],
                                                 c["loss"], c["kill"]))
    sums_ok = (sum(r[1] for r in pt) == M["n_orders"]
               and sum(r[2] for r in pt) == M["n_combats"]
               and sum(c["order"] for c in M["fac"].values()) == M["n_orders"]
               and sum(c["fight"] for c in M["fac"].values()) == M["n_combats"]
               and sum(c["win"] for c in M["fac"].values()) == M["n_combats"]
               and sum(c["loss"] for c in M["fac"].values()) == M["n_combats"]
               and sum(c["kill"] for c in M["fac"].values()) == M["n_combats"])
    gate("G1", res["engine"].year == 2150 + TURNS == 2200
         and (res["engine"].cur, res["engine"].tf) == (M["human"], 0)
         and M["n_combats"] == 115 and M["n_orders"] == 256 and sums_ok
         and sum(r[3] for r in pt) == 66 and sum(r[4] for r in pt) == 49
         and M["fac"][M["human"]]["order"] == 0 and M["fac"][M["human"]]["fight"] == 0
         and M["V"]["human_actions"] == 0,
         "50-turn run 2150->2200: pinned 256 attack orders, 115 combat events (66 attacker / "
         "49 defender wins), per-turn and per-faction tables sum to the totals, human slot "
         "%d issued 0" % M["human"])

    lawv = {k: M["V"][k] for k in ("law", "hp", "rounds", "winner", "morale_loss",
                                   "promote", "persist")}
    say("")
    say("G2  combat-law invariants over %d fights: %s"
        % (M["n_combats"], {k: lawv[k] for k in sorted(lawv)}))
    gate("G2", all(v == 0 for v in lawv.values()) and M["n_combats"] > 0,
         "every fight satisfies the B52 law: A/D == combat.attack_strength/defense_strength "
         "recomputed from the stored design/morale params, maxHP 10*clamp(reactor,1,3), "
         "hp == maxHP - damage, loser damage >= maxHP and survivor < maxHP, one hit per "
         "round, loser morale unchanged, winner promotion +1 only when eligible (cap 6, "
         "auto at <= 2), damage/morale persist across fights and into the final world")

    W, H = M["W"], M["H"]
    bad = Counter()
    for e in M["ao"]:
        if e["order"] != ORDER_ATTACK or \
                e["byte_after"] != (0 if e["arrived"] else ORDER_ATTACK):
            bad["byte"] += 1
        if e["steps"] > 2 or e["steps"] != len(e["moved"]):
            bad["steps"] += 1
        if e["spent"] != U.STEP_MP * e["steps"] or e["spent"] > U.MP_PER_TURN:
            bad["spent"] += 1
        prev = tuple(e["from"])
        if not (0 <= prev[0] < W and 0 <= prev[1] < H):
            bad["bounds"] += 1
        for p in e["moved"]:
            dx = wrap_dx(prev[0], p[0], W)
            dy = p[1] - prev[1]
            if (dx, dy) not in O.STEP_TABLE:
                bad["step"] += 1
            if not (0 <= p[0] < W and 0 <= p[1] < H):
                bad["bounds"] += 1
            prev = tuple(p)
        if list(prev) != e["to"]:
            bad["end"] += 1
        if ((e["from"][0] + e["from"][1]) & 1) != ((e["to"][0] + e["to"][1]) & 1):
            bad["parity"] += 1
        if e["arrived"] != (e["to"] == e["target_pos"]):
            bad["arrived"] += 1
        ou = O.OrderUnit(e["unit"], e["from"][0], e["from"][1], width=W, height=H)
        ou.issue("move_to", dest=tuple(e["target_pos"]))
        ev = ou.apply_round()
        if ([ou.x, ou.y] != e["to"]
                or [list(p) for p in ev.get("moved", [])] != e["moved"]
                or bool(ev.get("arrived")) != e["arrived"]):
            bad["replay"] += 1
    say("")
    say("G3  movement-law over %d attack orders: violations %s; arrived=%d, "
        "orders-without-fight=%d, fights-without-order=%d"
        % (M["n_orders"], dict(sorted(bad.items())),
           sum(1 for e in M["ao"] if e["arrived"]), M["V"]["order_without_combat"],
           M["V"]["combat_without_order"]))
    gate("G3", not bad and M["V"]["order_byte"] == 0
         and M["V"]["order_without_combat"] == 0 and M["V"]["combat_without_order"] == 0
         and M["V"]["combat_tile"] == 0 and M["n_orders"] > 0,
         "every attack order is a B54 move_to (byte 0x18, cleared on arrival), <= 2 steps "
         "costing 3 MP each (<= 6), every step in STEP_TABLE (wrapped x), y in bounds, "
         "parity preserved, end == target tile iff arrived, a fresh OrderUnit.issue + "
         "apply_round replay equals the recorded path, and every fight matches one arrived "
         "order (0 unmatched both ways)")

    inv = {k: M["V"][k] for k in ("friendly", "self", "unarmed", "human_actions",
                                  "wrong_owner", "dup_cid", "dead_acts", "dead_target",
                                  "dead_present")}
    cb0 = M["cb"][0]
    loser = cb0["defender"] if cb0["winner"] == "attacker" else cb0["attacker"]
    lo_own = cb0["def_fac"] if cb0["winner"] == "attacker" else cb0["att_fac"]
    lo_typ = cb0["def_type"] if cb0["winner"] == "attacker" else cb0["att_type"]
    tmpl = M["ao"][0]
    forge_a = dict(tmpl, turn=TURNS - 1, unit=loser, owner=lo_own, type=lo_typ,
                   arrived=False, moved=[], steps=0, spent=0, to=tmpl["from"],
                   byte_after=ORDER_ATTACK)
    forge_t = dict(forge_a, unit=tmpl["unit"], owner=tmpl["owner"], type=tmpl["type"],
                   target=loser, target_owner=lo_own, target_type=lo_typ)
    probe_a = analyze({"events": res["events"] + [forge_a], "world": res["world"]})
    probe_t = analyze({"events": res["events"] + [forge_t], "world": res["world"]})
    dead_probe = (probe_a["V"]["dead_acts"] >= 1 and probe_t["V"]["dead_target"] >= 1)
    say("")
    say("G4  world invariants: %s; accounting %d initial + %d complete - %d found - %d "
        "combats == %d expected vs %d final units (acct_ok=%s, pins 67+52-2-115==2=%s); "
        "dead-check probe dead_acts=%d dead_target=%d"
        % ({k: inv[k] for k in sorted(inv)}, M["n_initial"], M["n_complete"],
           M["n_found"], M["n_combats"], M["exp_final"], M["n_final"], M["acct_ok"],
           (M["n_initial"], M["n_complete"], M["n_found"], M["n_combats"],
            M["n_final"]) == (67, 52, 2, 115, 2),
           probe_a["V"]["dead_acts"], probe_t["V"]["dead_target"]))
    gate("G4", all(v == 0 for v in inv.values()) and M["acct_ok"] and dead_probe
         and (M["n_initial"], M["n_complete"], M["n_found"], M["n_combats"],
              M["n_final"]) == (67, 52, 2, 115, 2),
         "no friendly fire, no self fight, no unarmed attacker, no action for a human-owned "
         "unit, every order/fight by a unit owned by the acting faction, cid identity "
         "consistent, no dead unit acts or is targeted (probe: a forged event naming a dead "
         "unit is caught), no dead unit survives in the world; pinned accounting 67 + 52 "
         "complete - 2 found - 115 combats == 2 final units")

    dig1, blob1, base1 = run_digest(res)
    dig2, blob2, base2 = run_digest(res2)
    a1 = run_digest(run()[1])[0]
    a2 = run_digest(run()[1])[0]
    say("")
    say("G5  digest %s / %s  anchors %s / %s  pinned=%s  (%d B payload, B44-base %s)"
        % (dig1, dig2, a1, a2, ANCHOR, len(blob1), base1))
    gate("G5", dig1 == dig2 and blob1 == blob2 and a1 == a2 == dig1 == ANCHOR,
         "two full 50-turn runs and two fresh anchor replays give the identical digest %s"
         % dig1)

    riv = {}
    for name in ("friendly", "unarmed", "silent", "human_units", "teleport"):
        riv[name] = analyze(run(rival=name)[1])
    rf, ru, rs = riv["friendly"], riv["unarmed"], riv["silent"]
    rh, rt = riv["human_units"], riv["teleport"]
    ok6 = (rf["V"]["friendly"] == 149 and rf["n_orders"] == 117 and rf["n_combats"] == 96
           and ru["V"]["unarmed"] == 45 and ru["n_orders"] == 274 and ru["n_combats"] == 113
           and rs["n_orders"] == 0 and rs["n_combats"] == 0
           and rh["V"]["human_actions"] == 14 and rh["V"]["wrong_owner"] == 14
           and rt["V"]["combat_without_order"] == 8 and rt["n_orders"] == 0
           and rt["n_combats"] == 8)
    say("")
    say("G6  rivals: friendly-fire friendly=%d orders=%d combats=%d; unarmed unarmed=%d "
        "orders=%d combats=%d; silent orders=%d combats=%d; human-units human_actions=%d "
        "wrong_owner=%d; teleport combat_without_order=%d orders=%d combats=%d"
        % (rf["V"]["friendly"], rf["n_orders"], rf["n_combats"], ru["V"]["unarmed"],
           ru["n_orders"], ru["n_combats"], rs["n_orders"], rs["n_combats"],
           rh["V"]["human_actions"], rh["V"]["wrong_owner"],
           rt["V"]["combat_without_order"], rt["n_orders"], rt["n_combats"]))
    gate("G6", ok6 and rf["V"]["friendly"] > 0 and ru["V"]["unarmed"] > 0
         and rh["V"]["human_actions"] > 0 and rt["V"]["combat_without_order"] > 0,
         "each rival's exact printed numbers are pinned and fail the model's invariants: "
         "friendly-fire %d, unarmed %d, silent 0 orders/0 fights, human-units %d human "
         "actions / %d wrong-owner, teleport %d fights without a B54 order"
         % (rf["V"]["friendly"], ru["V"]["unarmed"], rh["V"]["human_actions"],
            rh["V"]["wrong_owner"], rt["V"]["combat_without_order"]))

    say(DECLARED)
    dig = hashlib.sha256("\n".join(LINES).encode("utf-8")).hexdigest()[:16]
    gl = [l for l in LINES if l.startswith(("ok  ", "BAD "))]
    n_ok = sum(1 for l in gl if l.startswith("ok  "))
    if FAIL:
        code = "FAIL B61: %d/%d gates  red=%s  digest %s" % (n_ok, len(gl),
                                                             sorted(set(FAIL)), dig)
        LINES.append(code)
        print(code)
        return 1
    code = "PASS B61: %d/%d gates  digest %s" % (n_ok, len(gl), dig)
    LINES.append(code)
    print(code)
    if not os.environ.get("B61_NOEVID"):
        open(out_path, "w").write("\n".join(LINES) + "\n")
    return 0


def main(argv=None):
    return accept()


if __name__ == "__main__":
    sys.exit(main())


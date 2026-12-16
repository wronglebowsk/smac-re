"""sim.combatrecord - rung B69 (slice P28): B52's combat law against a live recorded fight.

Accept: python3 -u -m sim.combatrecord -> PASS B69: <n>/<n> gates  digest <hex>
        writes evidence/b69_combatrecord.txt

The record `evidence/b69_gdbraw.txt` is a live capture of the original: terran.exe under Wine
loaded with m54b_clean.SAV (year 2150), turns driven by `scripts/smac_play.py --turns 22
--no-orders --no-verify --tag b69r2`, gdb 17.1 attached in batch with breakpoints at
FUN_00502cd0 entry (0x502cd0) and at the round compare 0x504f6e (`cmp edi,edx; jle`).  Every
round of every fight logs its operands: rA/rD = rand()%A / rand()%D, A/D = the strengths in
the function's locals, unit offsets (index*52), design type indices, morale bytes and the
damage bytes 0x933288+off BEFORE the round's hit.  The gate reads only that committed
capture: NO /proc, NO gdb, NO Wine, NO game-binary load.
"""
import hashlib
import os
import re

from sim import combat as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "evidence", "b69_gdbraw.txt")
EVID = os.path.join(ROOT, "evidence", "b69_combatrecord.txt")
SHARD = os.path.join(ROOT, "ghidra_out", "shard_012.c")
CHASSIS_DOMAIN = {0: 0, 1: 0, 2: 0, 3: 1, 4: 1, 5: 2, 6: 2, 7: 2, 8: 2}
UNIT_STRIDE = 52
HP_PER_REACTOR = 10
PINS = dict(fights=55, rounds=689, ties=2, odds_only=264, designs=18, named_designs=15,
            plan0c=1, valid=47, psi_fights=25, psi_hits=173, startnz=18, exact_a=8, exact_d=17,
            raw_sha16="0d837676bce64596")
RAW_HEADER = [
    "B69 combat record - live fight capture (original terran.exe under Wine, gdb 17.1 -batch attach)",
    "provenance: save m54b_clean.SAV (year 2150, 18 bases, 67 units, human slot 3); driver "
    "scripts/smac_play.py --turns 22 --no-orders --no-verify --tag b69r2 "
    "(evidence/trace_b69r2_*.jsonl is the run trace); game launched by scripts/m54a_load.py --relaunch",
    "probe: break *0x502cd0 (FUN_00502cd0 entry, args at [esp+4..]); break *0x504f6e (round compare "
    "cmp edi,edx; jle -> defender hits)",
    "columns: rA/rD = rand()%A and rand()%D of the round; A/D = strengths in the function's locals "
    "[ebp-0xc]/[ebp-0x20]; attoff/defoff = unit index*52; dmg_att/dmg_def = damage bytes 0x933288+off "
    "BEFORE the round's hit; at/dt = unit type index (0x933282+off); am/dm = morale byte (0x93329c+off)",
    "unit record 0x933278 stride 52: type +0xa, owner +0xe, damage +0x10, morale +0x24; design row "
    "0x98ad88 stride 52: chassis +0x24, weapon +0x25, armor +0x26, reactor +0x27, plan +0x2a "
    "(dumped at save load)",
]
HEAD = ["B69  combat record - B52 attack-resolution law validated against a live recorded fight",
        "     (evidence/b69_gdbraw.txt: gdb on FUN_00502cd0 @0x502cd0 / round compare 0x504f6e,",
        "      terran.exe Wine m54b_clean.SAV, 22 turns, 55 fights / 689 rounds)"]
DECLARED = ("DECLARED UNMODELED: 7 fights whose unit design slot (65/324/325) was filled after "
            "the start-of-run design dump (excluded; 47 valid); 1 non-death ending (retreat / early exit) "
            "excluded; 264 odds-only calls (a6=0) carry no rounds; caller strength modifiers (SE "
            "scaling, base/terrain/ability rule triggers) are NOT explained by this record: only "
            "the unmodified base matches in 8 (A) / 17 (D) fights; all valid fights have reactor 1 "
            "so psi hit damage == 1 == normal; PRNG distribution/seed (the recorded rolls are the "
            "rng fixture); multi-defender stack loop, promotion, messages")
GATES = []


def _line(ok, g, text):
    return "%s   %s %s" % ("ok" if ok else "BAD", g, text)


def parse(path=RAW):
    designs, fights, cur = {}, [], None
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line.startswith("DESIGN "):
                m = re.match(r'DESIGN (\d+) name="([^"]*)" chassis=(\d+) weapon=(\d+) armor=(\d+) '
                             r'reactor=(\d+) plan=(\d+)', line)
                designs[int(m.group(1))] = dict(name=m.group(2), chassis=int(m.group(3)),
                                                weapon=int(m.group(4)), armor=int(m.group(5)),
                                                reactor=int(m.group(6)), plan=int(m.group(7)))
            elif line.startswith("ENTRY "):
                cur = dict(args={k: int(v) for k, v in re.findall(r"(a\d)=(-?\d+)", line)},
                           rounds=[])
                fights.append(cur)
            elif line.startswith("ROUND ") and cur is not None:
                cur["rounds"].append({k: int(v) for k, v in re.findall(
                    r"(rA|rD|A|D|attoff|defoff|dmg_att|dmg_def|at|dt|am|dm)=(-?\d+)", line)})
    return designs, fights


def unit_of(designs, t, morale):
    d = designs.get(t)
    if not d or not d["name"]:
        return None
    ut = C.UnitType(d["weapon"], d["armor"], d["reactor"], d["plan"],
                    CHASSIS_DOMAIN.get(d["chassis"], 0), d["name"])
    return C.Unit(ut, morale)


def local_max_hp(designs, t):
    d = designs[t]
    if d["plan"] == 0x0c:
        return 1
    return HP_PER_REACTOR * min(3, max(1, d["reactor"]))


def split_fights(designs, fights):
    """(valid, retreat, unknown): valid = both designs known and the fight ends in a death."""
    valid, retreat, unknown = [], [], []
    for f in fights:
        if not f["rounds"]:
            continue
        r0 = f["rounds"][0]
        att = unit_of(designs, r0["at"], r0["am"])
        dfn = unit_of(designs, r0["dt"], r0["dm"])
        if att is None or dfn is None:
            unknown.append(f)
            continue
        last = f["rounds"][-1]
        att_hits = last["rA"] > last["rD"]
        inc = C.hit_damage(att, dfn, att_hits)
        fa, fd = last["dmg_att"], last["dmg_def"]
        if att_hits:
            fd += inc
        else:
            fa += inc
        ma, md = C.max_hp(att.utype), C.max_hp(dfn.utype)
        if (fa >= ma) != (fd >= md):
            valid.append((f, att, dfn))
        else:
            retreat.append(f)
    return valid, retreat, unknown


def decode(att, dfn, f):
    """Outcome read off the recorded damage bytes (independent of sim.combat.resolve)."""
    last = f["rounds"][-1]
    att_hits = last["rA"] > last["rD"]
    inc = C.hit_damage(att, dfn, att_hits)
    fa, fd = last["dmg_att"], last["dmg_def"]
    if att_hits:
        fd += inc
    else:
        fa += inc
    ma, md = C.max_hp(att.utype), C.max_hp(dfn.utype)
    if fd >= md and fa < ma:
        winner = "attacker"
    elif fa >= ma and fd < md:
        winner = "defender"
    else:
        winner = "none"
    return dict(winner=winner, rounds=len(f["rounds"]), att_damage=fa, def_damage=fd,
                att_hits=sum(1 for r in f["rounds"] if r["rA"] > r["rD"]),
                def_hits=sum(1 for r in f["rounds"] if r["rA"] <= r["rD"]))


class ExactRng:
    """Injected rng replaying the recorded per-round (rA, rD) values verbatim."""

    def __init__(self, seq):
        self.seq = list(seq)
        self.i = 0

    def randrange(self, n):
        if self.i >= len(self.seq):
            raise ValueError("ExactRng exhausted: resolve consumed more rolls than recorded")
        v = self.seq[self.i]
        self.i += 1
        return v


def gate_g0():
    designs, fights = parse()
    real = [f for f in fights if f["rounds"]]
    odds = [f for f in fights if not f["rounds"]]
    rounds = sum(len(f["rounds"]) for f in real)
    src = C._shard(SHARD)
    anchors = {
        "fn 0x502cd0 size 18238": "FUN_00502cd0 @ 0x502cd0 size=18238" in src,
        "rA % uVar9": "iVar5 = iVar5 % (int)uVar9;" in src,
        "rD % uVar9": "iVar6 = iVar6 % (int)uVar9;" in src,
        "tie -> defender": "if (iVar5 <= iVar6) break;" in src,
        "att-hit store": "(&DAT_00933288)[local_14] = bVar17;" in src,
        "def-hit store": "(&DAT_00933288)[local_18] = bVar17;" in src,
    }
    alpha = (len(C.alpha()["WEAPONS"]), len(C.alpha()["DEFENSES"]),
             len(C.alpha()["MORALE"]))
    with open(RAW, "rb") as fh:
        raw_bytes = fh.read()
    raw_sha16 = hashlib.sha256(raw_bytes).hexdigest()[:16]
    head5 = raw_bytes.decode("utf-8").splitlines()[:len(RAW_HEADER)]
    pins_ok = (len(real) == PINS["fights"] and rounds == PINS["rounds"]
               and len(odds) == PINS["odds_only"] and len(designs) == PINS["designs"]
               and all(f["args"].get("a6") == 1 for f in real)
               and all(f["args"].get("a6") == 0 for f in odds)
               and all(r["attoff"] % UNIT_STRIDE == 0 and r["defoff"] % UNIT_STRIDE == 0
                       for f in real for r in f["rounds"]))
    prov_ok = raw_sha16 == PINS["raw_sha16"] and head5 == RAW_HEADER
    ok = pins_ok and prov_ok and all(anchors.values()) and alpha == (21, 10, 7)
    rows = ["    record: fights=%d rounds=%d odds_only=%d designs=%d; flow pins: attoff/defoff "
            "stride %d, a6 1/0 = %s; capture sha16 %s header pinned = %s" %
            (len(real), rounds, len(odds), len(designs), UNIT_STRIDE, pins_ok, raw_sha16,
             prov_ok),
            "    shard anchors: %s; alpha #WEAPONS/#DEFENSES/#MORALE = %s" % (anchors, alpha),
            _line(ok, "G0", "pins: capture shape 55 fights/689 rounds/264 odds-only/18 design rows, "
                  "a6 flag, unit stride 52, sha16 pin + provenance header (m54b_clean.SAV, 18 "
                  "bases/67 units, tag b69r2, field-offset tables); FUN_00502cd0 anchors (rA/rD "
                  "% uVar9, tie->defender, both damage stores); alpha tables 21/10/7")]
    return ok, rows


def gate_g1():
    _, fights = parse()
    real = [f for f in fights if f["rounds"]]
    n_rounds = n_bad = ties = 0
    for f in real:
        rs = f["rounds"]
        for i, r in enumerate(rs):
            n_rounds += 1
            if r["rA"] == r["rD"]:
                ties += 1
            if not (0 <= r["rA"] < max(r["A"], 1)) or (r["A"] <= 1 and r["rA"] != 0):
                n_bad += 1
            if not (0 <= r["rD"] < max(r["D"], 1)) or (r["D"] <= 1 and r["rD"] != 0):
                n_bad += 1
            if i + 1 < len(rs):
                nxt = rs[i + 1]
                if r["rA"] > r["rD"]:
                    good = nxt["dmg_def"] == r["dmg_def"] + 1 and nxt["dmg_att"] == r["dmg_att"]
                else:
                    good = nxt["dmg_att"] == r["dmg_att"] + 1 and nxt["dmg_def"] == r["dmg_def"]
                if not good:
                    n_bad += 1
    ok = n_bad == 0 and n_rounds == PINS["rounds"] and ties == PINS["ties"] and ties > 0
    rows = ["    hit rule: %d rounds across %d fights, %d violations, %d ties (rA==rD -> defender); "
            "(rA in [0,A), rD in [0,D), rA>rD -> dmg_def+1 else dmg_att+1 between consecutive rows)"
            % (n_rounds, len(real), n_bad, ties),
            _line(ok, "G1", "hit rule: rA=rand()%%A, rD=rand()%%D, attacker hits iff rA>rD (else "
                  "defender; %d live tie rounds both struck the attacker), struck byte +1, 689/689 "
                  "rounds" % ties)]
    return ok, rows


def gate_g2():
    designs, fights = parse()
    valid, _, _ = split_fights(designs, fights)
    psi = psi_hits = startnz = 0
    bad = []
    hp_checked = plan0c = 0
    for t, d in sorted(designs.items()):
        if not d["name"]:
            continue
        u = unit_of(designs, t, 0)
        want = local_max_hp(designs, t)
        if C.max_hp(u.utype) != want or want <= 0:
            bad.append("maxhp")
        hp_checked += 1
        if d["plan"] == 0x0c:
            plan0c += 1
    for f, att, dfn in valid:
        rs = f["rounds"]
        r0 = rs[0]
        if (r0["dmg_att"], r0["dmg_def"]) != (0, 0):
            startnz += 1
        is_psi = C.is_psi(att.utype, dfn.utype)
        psi += 1 if is_psi else 0
        for i, r in enumerate(rs):
            att_hits = r["rA"] > r["rD"]
            inc = C.hit_damage(att, dfn, att_hits)
            if is_psi and att_hits:
                psi_hits += 1
            if i + 1 < len(rs):
                nxt = rs[i + 1]
                obs = (nxt["dmg_def"] - r["dmg_def"]) if att_hits else (nxt["dmg_att"] - r["dmg_att"])
                if obs != inc:
                    bad.append("inc")
        out = decode(att, dfn, f)
        ma, md = C.max_hp(att.utype), C.max_hp(dfn.utype)
        if out["winner"] == "attacker":
            loser_dmg, loser_hp, win_dmg, win_hp = out["def_damage"], md, out["att_damage"], ma
        else:
            loser_dmg, loser_hp, win_dmg, win_hp = out["att_damage"], ma, out["def_damage"], md
        if out["winner"] == "none" or loser_dmg != loser_hp or win_dmg >= win_hp:
            bad.append("death")
    ok = (not bad and len(valid) == PINS["valid"] and psi == PINS["psi_fights"]
          and psi_hits == PINS["psi_hits"] and startnz == PINS["startnz"]
          and hp_checked == PINS["named_designs"] and plan0c == PINS["plan0c"])
    rows = ["    damage law: valid fights=%d psi fights=%d psi hits=%d start-damage!=0 fights=%d "
            "designs_hp=%d plan0c=%d bad=%s" % (len(valid), psi, psi_hits, startnz, hp_checked,
                                                plan0c, sorted(set(bad)) or "[]"),
            _line(ok, "G2", "damage/HP: per-hit damage == combat.hit_damage (%d psi fights, %d psi "
                  "hits), maxHP == 10*clamp(reactor,1,3) (all %d named designs, plan 0x0c -> 1 for "
                  "%d), loser dies at damage == maxHP, winner damage persists (start damage != 0 in "
                  "%d fights)" % (psi, psi_hits, hp_checked, plan0c, startnz))]
    return ok, rows


def gate_g3():
    designs, fights = parse()
    valid, _, _ = split_fights(designs, fights)
    bad, n = 0, 0
    for f, att, dfn in valid:
        rs = f["rounds"]
        r0 = rs[0]
        seq = []
        for r in rs:
            seq.extend([r["rA"], r["rD"]])
        want = decode(att, dfn, f)
        att.damage, dfn.damage = r0["dmg_att"], r0["dmg_def"]
        rng = ExactRng(seq)
        want_used = len(rs) * ((1 if C.attack_strength(att, dfn) > 1 else 0)
                               + (1 if C.defense_strength(dfn, att) > 1 else 0))
        try:
            got = C.resolve(att, dfn, rng)
        except ValueError:
            bad += 1
            n += 1
            continue
        if rng.i != want_used:
            bad += 1
            n += 1
            continue
        n += 1
        if (got["winner"], got["rounds"], got["att_damage"], got["def_damage"]) != \
                (want["winner"], want["rounds"], want["att_damage"], want["def_damage"]):
            bad += 1
    ok = bad == 0 and n == PINS["valid"]
    rows = ["    replay: combat.resolve(att, defn, ExactRng(recorded rA/rD pairs)) vs the recorded "
            "outcome over %d valid fights, %d mismatches" % (n, bad),
            _line(ok, "G3", "reproduction: sim.combat.resolve replays every valid fight to the "
                  "recorded winner/rounds/damage from the recorded designs, morale bytes and rolls "
                  "(%d/%d)" % (n - bad, n))]
    return ok, rows


def gate_g4():
    designs, fights = parse()
    valid, _, _ = split_fights(designs, fights)
    exact_a = exact_d = 0
    bad = 0
    for f, att, dfn in valid:
        r0 = f["rounds"][0]
        if r0["A"] == C.attack_strength(att, dfn):
            exact_a += 1
        if r0["D"] == C.defense_strength(dfn, att):
            exact_d += 1
        if r0["A"] <= 0 or r0["D"] <= 0:
            bad += 1
    ok = bad == 0 and exact_a == PINS["exact_a"] and exact_d == PINS["exact_d"] \
        and exact_a > 0 and exact_d > 0
    rows = ["    strength seeds: recorded A == combat.attack_strength in %d/%d fights, recorded D == "
            "combat.defense_strength in %d/%d; other fights carry caller modifiers (SE/rule rows)" %
            (exact_a, len(valid), exact_d, len(valid)),
            _line(ok, "G4", "strength: the unmodified base law is visible unchanged in live data "
                  "(A exact in %d fights, D exact in %d fights); every recorded A/D > 0" %
                  (exact_a, exact_d))]
    return ok, rows


GATES[:] = [("G0", gate_g0), ("G1", gate_g1), ("G2", gate_g2), ("G3", gate_g3), ("G4", gate_g4)]


def measure():
    gates, all_rows = [], []
    for name, fn in GATES:
        ok, rows = fn()
        gates.append((name, ok))
        all_rows.extend(rows)
    return gates, all_rows


def _digest(rows):
    h = hashlib.sha256()
    for r in rows:
        h.update(r.encode("utf-8"))
        h.update(b"\n")
    return h.hexdigest()[:16]


def main(argv=None):
    g1, rows1 = measure()
    d1 = _digest(rows1)
    g2, rows2 = measure()
    d2 = _digest(rows2)
    same = (g1 == g2 and rows1 == rows2 and d1 == d2)
    n_ok = sum(1 for _, o in g1 if o)
    n_all = len(GATES)
    pass_ok = same and n_ok == n_all
    out = list(HEAD) + rows1 + [
        "DIGEST %s" % d1,
        "PREVIOUS DIGEST %s" % d2,
        ("PASS B69: %d/%d gates  digest %s" if pass_ok else "FAIL B69: %d/%d gates  digest %s")
        % (n_ok if same else 0, n_all, d1),
        DECLARED,
    ]
    if not os.environ.get("B69_NOEVID"):
        with open(EVID, "w") as fh:
            fh.write("\n".join(out) + "\n")
    print("\n".join(out))
    return 0 if pass_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

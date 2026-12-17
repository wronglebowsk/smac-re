#!/usr/bin/env python3
"""B77 mutant harness (review_lint law: every V row in NAMED ## B77 names its mutant).

Re-creates each defect in a COPY of sim/orders3.py (one anchor -> replacement, installed as
sim/_b77_mut_<id>.py so `-m` resolution still works) and runs its accept against the same
oracle.  A mutant must redden EXACTLY its declared gate set; the NO-OP mutant must redden
nothing.  An anchor that does not occur exactly once is a harness error.
B77_NOEVID=1 stops mutant runs overwriting evidence/b77_orders3.txt.

  python3 -u scripts/b77_mutate.py             # full run
  python3 -u scripts/b77_mutate.py --selftest  # machinery only
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "orders3.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", 'if kind == TUBE_TO and TECH_MAGNETS not in world.techs:',
     'if kind == TUBE_TO and False:', ["G2", "G5"],
     "tube-to tech gate dropped: G2 refusal and G5 silent-refusal row redden"),
    ("MU2", 'if not (tile.mask & ROAD_BIT):', 'if not (tile.mask & 0x40):', ["G1", "G2", "G5"],
     "road-bit test reads 0x40: G1/G2 ladder rounds and G5 batch rows redden"),
    ("MU3", 'if unit.get("class_") != 9:', 'if False:', ["G1"],
     "Former class gate dropped: G1 Scout NEEDTERRAFORMERS reddens"),
    ("MU4", 'if unit.get("domain", "land") != "land":', 'if False:', ["G1"],
     "land-domain gate dropped: G1 sea domain NOTINTRIAD reddens"),
    ("MU5", 'if land_cat(world.tile(unit["x"], unit["y"])) < 0x60:', 'if False:', ["G1"],
     "ocean-tile issue gate dropped: G1 sea-tile NOTINOCEAN reddens"),
    ("MU6", '        if not (tile.mask & ROAD_BIT):\n            ev = _terraform_step(world, unit, ROAD_MODE)',
     '        if not (tile.mask & ROAD_BIT):\n            ev = _terraform_step(world, unit, 0)',
     ["G1", "G2", "G5"], "road block terraforms mode 0 not 5: G1/G2 ladder and G5 rows redden"),
    ("MU7", 'if order == TUBE_TO and not (tile.mask & TUBE_BIT) and TECH_MAGNETS in world.techs:',
     'if order == TUBE_TO and TECH_MAGNETS in world.techs:', ["G2", "G5"],
     "tube-bit test dropped: G2 walks-off-tube and G5 tube rows redden"),
    ("MU8", '            unit["order"] = TUBE_TO\n', '            unit["order"] = 0\n', ["G2", "G5"],
     "tube ladder clears the order byte: G2 order-kept and G5 rows redden"),
    ("MU9", 'return {"action": "done", "msg": "ROADTODONE" if order == ROAD_TO else "TUBETODONE"}',
     'return {"action": "done", "msg": "TUBETODONE" if order == ROAD_TO else "ROADTODONE"}',
     ["G1", "G2", "G5"], "DONE messages swapped: G1 ROADTODONE, G2 TUBETODONE, G5 rows redden"),
    ("MU10", 'return T.nutrient_y(tile, special=special, base=None)[0]',
     'return T.nutrient_y(tile, special=special, base=None)[0] + 1', ["G3", "G4", "G5"],
     "branch-A nutrient magnitude +1: G3 table, G4 fold (12->13) and G5 crawler row redden"),
    ("MU11", 'if u.get("order") == CONVOY_BYTE and tile_yield_ok(world.tile(u["x"], u["y"])):',
     'if u.get("order") == CONVOY_BYTE:', ["G3"],
     "yield-OK predicate dropped in branch A: G3 baseowned tile yields instead of 0 reddens"),
    ("MU12", '        elif (u["x"], u["y"]) == (bx, by) and u.get("order") == CONVOY_BYTE and bidx >= 0:\n            scratch[slot] += 1',
     '        elif (u["x"], u["y"]) == (bx, by) and u.get("order") == CONVOY_BYTE and bidx >= 0:\n            scratch[slot] += 2',
     ["G3", "G4", "G5"], "branch B adds +2 not +1: G3 branch-B, G4 c0 fold and G5 row redden"),
    ("MU13", '        bc, c0, c4 = rebuilt\n        bc += scratch[0]',
     '        bc += scratch[0]', ["G4", "G5"],
     "per-pass accumulation (rebuild removed inside the pass loop): G4 per-visit fold and G5 2-pass row redden"),
    ("MU14", '        c0 += scratch[1]', '        c0 += scratch[2]', ["G4", "G5"],
     "mineral slot folds energy scratch: G4 branch-B c0 fold and G5 branch-B row redden"),
    ("MU15", 'PIN_G3_DIGEST = "d1b9719fe45ad4eb"', 'PIN_G3_DIGEST = "0000000000000000"', ["G3"],
     "G3 table digest pin zeroed: G3 reddens"),
    ("MU16", '        "ROADTODONE": "s_ROADTODONE_0068bc20" in b_exec,',
     '        "ROADTODONE": "s_ROADTODONE_WRONG" in b_exec,', ["G0"],
     "shard anchor string typo: G0 anchor count reddens"),
    ("MU17", 'PIN_BATCH = "d4e51cc09cb27291"', 'PIN_BATCH = "1111111111111111"', ["G5"],
     "batch digest pin wrong: G5 reddens"),
    ("MU18", 'if fung and yok and (not tech_a) and tech_b:', 'if fung and yok and tech_b:',
     ["G1"], "fungus tech_a gate dropped: G1 fungus tech_a->Road case reddens"),
    ("MU19", 'WORK_PER_ROUND = 2', 'WORK_PER_ROUND = 1', ["G1", "G2", "G5"],
     "per-round terraform work 1 not 2: G1/G2 ladder rounds and G5 rows redden"),
    ("MU20", '\"\"\"sim.orders3 - rung B77', '\"\"\"sim.orders3 -  rung B77', [],
     "NO-OP: a docstring space changes nothing, so every gate must stay green"),
]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    src = open(SRC).read()
    fails, noop = [], None
    for mid, anchor, repl, want, why in MUTANTS:
        n = src.count(anchor)
        if n != 1:
            print("HARNESS ERROR %s anchor occurs %d times" % (mid, n))
            return 2
        if args.selftest:
            print("%s anchor ok" % mid)
            continue
        mod = "_b77_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ)
            env["B77_NOEVID"] = "1"
            res = subprocess.run([sys.executable, "-u", "-m", "sim." + mod], cwd=ROOT, env=env,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
        finally:
            os.unlink(path)
        out = res.stdout.decode("utf-8", "replace")
        red = sorted(set(m for s, m in GATE_RE.findall(out) if s == "BAD"))
        if "Traceback" in out:
            fails.append(mid)
            print("BAD  %s crashed (traceback) - expected %s red, got %s"
                  % (mid, sorted(want), red))
            continue
        if "PASS B77" in out and not want:
            noop = mid
            print("ok   %s NO-OP   %s" % (mid, why))
            continue
        if red == sorted(want):
            print("ok   %s reddens %s   %s" % (mid, red, why))
        else:
            fails.append(mid)
            print("BAD  %s expected %s got %s" % (mid, sorted(want), red))

    if args.selftest:
        print("RUN PASS %d anchors unique" % len(MUTANTS))
        return 0
    if fails or noop is None:
        print("RUN FAIL %d/%d mutants misbehaved: %s (noop=%s)"
              % (len(fails), len(MUTANTS), fails, noop))
        return 1
    print("RUN PASS %d mutants, NO-OP %s" % (len(MUTANTS), noop))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

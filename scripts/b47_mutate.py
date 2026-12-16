#!/usr/bin/env python3
"""B47 Tier-A mutant harness: ONE named mutant per gate, a NO-OP control, and
the whole suite measured twice (same digest).

  MU1 G0 alpha work vector altered;      MU2 G1 template road bit flipped;
  MU3 G2 issue remap disabled;           MU4 G3 threshold loses the x2;
  MU5 G4 threshold loses all adjustments; MU6 G5 road SET bit dropped;
  MU7 G6 borehole nutrient row changed;  MU8 G7 improved-sea nutrient changed;
  MU9 G8 core digest differs from pin.
Run: python3 -u scripts/b47_mutate.py  -> prints PASS/FAIL + digest; writes
evidence/b47_mutate.txt.
"""
import hashlib
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import terrain


def baseline():
    return [terrain.gate_g0(), terrain.gate_g1(), terrain.gate_g2(),
            terrain.gate_g3(), terrain.gate_g4(), terrain.gate_g5(),
            terrain.gate_g6(), terrain.gate_g7(), terrain.gate_g8()]


def run_mutants():
    res = {}
    res["MU1"] = terrain.gate_g0(work=[5] + terrain.WORK[1:])[0]
    ms = list(terrain.MASK_SET)
    ms[5] = 0x8
    res["MU2"] = terrain.gate_g1(mask_set=ms)[0]
    old = terrain.remap_issue
    terrain.remap_issue = lambda mode, tile, techs=("Magnets", "EcoEng2"): mode
    try:
        res["MU3"] = terrain.gate_g2()[0]
    finally:
        terrain.remap_issue = old
    res["MU4"] = terrain.gate_g3(th=lambda m, t: terrain.work_units(m, t))[0]
    res["MU5"] = terrain.gate_g4(th=lambda m, t, **kw: 2 * terrain.WORK[m])[0]
    old_set = terrain.MASK_SET[5]
    terrain.MASK_SET[5] = 0
    try:
        res["MU6"] = terrain.gate_g5()[0]
    finally:
        terrain.MASK_SET[5] = old_set
    old8 = terrain.RI[8]
    terrain.RI[8] = (2,) + old8[1:]
    try:
        res["MU7"] = terrain.gate_g6()[0]
    finally:
        terrain.RI[8] = old8
    old6 = terrain.RI[6]
    terrain.RI[6] = (1,) + old6[1:]
    try:
        res["MU8"] = terrain.gate_g7()[0]
    finally:
        terrain.RI[6] = old6
    res["MU9"] = terrain.gate_g8(core=lambda: "a" * 16)[0]
    return res


def suite_digest(rows):
    return hashlib.sha256("\n".join(rows).encode()).hexdigest()[:16]


def main():
    rows = []
    b = baseline()
    noop = baseline()
    ok = all(o for o, _ in b)
    rows.append("baseline %s" % ["%s=%s" % (g, o) for g, (o, _) in
                                 zip(["G0", "G1", "G2", "G3", "G4", "G5",
                                      "G6", "G7", "G8"], b)])
    ok = ok and noop == b
    rows.append("NO-OP MU10 baseline_repeat_identical=%s all_pass=%s"
                % (noop == b, all(o for o, _ in noop)))
    m1 = run_mutants()
    m2 = run_mutants()
    ok = ok and m1 == m2
    for k in ["MU1", "MU2", "MU3", "MU4", "MU5", "MU6", "MU7", "MU8", "MU9"]:
        rows.append("%s target_gate=%s" % (k, m1[k]))
        ok = ok and m1[k] is False
    dig = suite_digest(rows)
    out = rows + ["digest %s" % dig]
    with open(os.path.join(ROOT, "evidence", "b47_mutate.txt"), "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))
    print(("RUN PASS 9 mutants, NO-OP MU10" if ok else "RUN FAIL") +
          "  digest %s" % dig)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

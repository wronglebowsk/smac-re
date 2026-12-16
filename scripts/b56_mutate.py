#!/usr/bin/env python3
"""B56 mutant harness (review_lint law: every V row in NAMED ## B56 names its mutant).

Each mutant re-creates one defect in a COPY of sim/se.py (anchor -> replacement, installed as
sim/_b56_mut_<id>.py) and runs its accept against the same evidence/oracles. A mutant must
redden EXACTLY its declared gate set; the NO-OP mutant must stay green. B56_NOEVID=1 stops
mutant runs overwriting evidence/b56_se.txt.

  python3 -u scripts/b56_mutate.py             # full run
  python3 -u scripts/b56_mutate.py --selftest  # anchors only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "se.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", 'SHA_ALPHA = "955d147a67031da6"', 'SHA_ALPHA = "955d147a67031da7"', ["G0"],
     "the alpha.json pin literal changed: G0's pin check reddens, the model itself is intact"),
    ("MU2", "B38_TOTALS = (0, -4, 1, 0, 4, 4, 2, 0, 2, -1, 0)",
     "B38_TOTALS = (0, -4, 1, 0, 4, 4, 2, 0, 2, -1, 1)", ["G1"],
     "the expected B38 total vector is off by one in RESEARCH: G1's field-for-field compare reddens"),
    ("MU3", "    return tuple(a + b for a, b in zip(soc.apply(choices), d))",
     "    return tuple(a for a, b in zip(soc.apply(choices), d))", ["G2", "G6"],
     "the D-accrual is dropped from effects(): the save rebuild law fails 119 rows and the "
     "turn-loop economy term sees zero for every faction"),
    ("MU4", '"energy_delta": row["amount"] * mult}',
     '"energy_delta": row["amount"] * mult + (1 if row["amount"] > 0 else 0)}', ["G3", "G6"],
     "a +1 bonus is added to every positive #SOCECONOMY delta: Wealth gives +4/per base, the "
     "economy gate reddens and G6's zero-economy/square factions gain a phantom +1"),
    ("MU5", "    fac = sogrow.growth_factor(growth_se=g, f30_byte0=f30_byte0,",
     "    fac = sogrow.growth_factor(growth_se=0, f30_byte0=f30_byte0,", ["G4"],
     "the SE growth rating is never passed to B49: B38's GROWTH=+2 leaves factor 10 / threshold 20"),
    ("MU6", '    r = clamp_rating([x["rating"] for x in t["socmorale"]], totals[IDX["MORALE"]])',
     '    r = clamp_rating([x["rating"] for x in t["socmorale"]], 0)', ["G5"],
     "the SE morale rating is replaced by 0: the +4 totals no longer raise the morale level"),
    ("MU7", '"effects": effects(soc, ch, dd)}',
     '"effects": (0,) + effects(soc, ch, dd)[1:]}', ["G6"],
     "save_se_state zeroes the ECONOMY slot: the se=True run moves no economy row"),
    ("MU8", '    mult = {"base": n_bases, "hq": n_hq, "square": n_squares, "none": 0}[row["unit"]]',
     "    mult = 0", ["G3", "G6", "G7"],
     "the #SOCECONOMY unit multiplier is zeroed: G3's deltas collapse, G6 moves nothing and G7's "
     "economy rival equals the model"),
    ("MU9", '"""sim.se - B56:', '"""sim.se -  B56:', [],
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
        mod = "_b56_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ)
            env["B56_NOEVID"] = "1"
            res = subprocess.run([sys.executable, "-u", "-m", "sim." + mod], cwd=ROOT,
                                 env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 timeout=600)
        finally:
            os.unlink(path)
        out = res.stdout.decode("utf-8", "replace")
        red = sorted(set(m for s, m in GATE_RE.findall(out) if s == "BAD"))
        if "Traceback" in out:
            fails.append(mid)
            print("BAD  %s crashed (traceback) - a crash is not a red gate" % mid)
            continue
        if "PASS B56" in out and not want:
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

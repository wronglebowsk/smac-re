#!/usr/bin/env python3
"""B50 mutant harness (review_lint law: every V row in NAMED ## B50 names its mutant).

Re-creates each defect in a COPY of sim/support.py (one anchor -> replacement, installed as
sim/_b50_mut_<id>.py so `-m` resolution still works) and runs it against the same data.
A mutant must redden EXACTLY its declared gate set; the NO-OP mutant must redden nothing.
An anchor that does not occur exactly once is a harness error.  B50_NOEVID=1 stops mutant
runs overwriting evidence/b50_support.txt.

  python3 -u scripts/b50_mutate.py             # full run
  python3 -u scripts/b50_mutate.py --selftest  # machinery only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "support.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", 'SHA_ALPHA = "bac04f33eb692085"', 'SHA_ALPHA = "bac04f33eb692086"', ["G0"],
     "the alpha sha pin mistyped: the recorded dump no longer matches its pinned identity"),
    ("MU2", 'cost, up = 1, ("up to base size" in low)', "cost, up = 1, False", ["G1", "G4"],
     "rating 3's 'OR up to base size' clause dropped: free stays 4 for a pop-6 base"),
    ("MU3", 'elif "normal morale" in low:\n            mod = 0', 'elif "normal morale" in low:\n            mod = 1',
     ["G2", "G4"],
     "the rating-0 'Normal Morale' row given +1: the mods list and the default morale level (Green->Disciplined) redden"),
    ("MU4", 'assert us[2]["name"] == m2.group(1)', 'assert us[3]["name"] == m2.group(1)',
     ["G3"], "the unit id map off by one: recorded q50=2 reads Transport Foil, not Scout Patrol"),
    ("MU5", 'return max(policy["free"], pop) if policy["up_to_base"] else policy["free"]',
     'return policy["free"]', ["G4"],
     "the base-size branch removed from free_for: rating 3 pop-6 base now supports only 4 free"),
    ("MU6", '"energy_delta": -facility_energy_upkeep,', '"energy_delta": -(facility_energy_upkeep + total),',
     ["G5", "G6"],
     "support charged to ENERGY: the recorded idle-round energy flat 19/19 and m46e energy 19 redden"),
    ("MU7", '"mineral_delta": -total}', '"mineral_delta": 0}', ["G6"],
     "the mineral debit dropped from round_upkeep: m46e records mineral_delta -4, model says 0"),
    ("MU8", '"""sim.support - B50:', '"""sim.support -  B50:', [],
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
        mod = "_b50_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ)
            env["B50_NOEVID"] = "1"
            res = subprocess.run([sys.executable, "-u", "-m", "sim." + mod], cwd=ROOT, env=env,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
        finally:
            os.unlink(path)
        out = res.stdout.decode("utf-8", "replace")
        red = sorted(set(m for s, m in GATE_RE.findall(out) if s == "BAD"))
        if "Traceback" in out:
            fails.append(mid)
            print("BAD  %s crashed (traceback) - a crash is not a red gate" % mid)
            continue
        if "PASS B50" in out and not want:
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
        print("RUN FAIL %d/%d mutants misbehaved: %s (noop=%s)" % (len(fails), len(MUTANTS), fails, noop))
        return 1
    print("RUN PASS %d mutants, NO-OP %s" % (len(MUTANTS), noop))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

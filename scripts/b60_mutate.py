#!/usr/bin/env python3
"""B60 mutant harness: every V gate in NAMED ## B60 names its mutant.

Copies sim/humanparity.py to sim/_b60_mut_<id>.py with ONE anchor replaced and runs it;
a mutant must redden EXACTLY its declared gate set, and the NO-OP must redden nothing.
Usage: python3 -u scripts/b60_mutate.py [--selftest]
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "humanparity.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+\w*)\b", re.M)

MUTANTS = [
    ("MU1", '"golden": "0af0c4bdce180038"', '"golden": "0af0c4bdce180037"', ["G0"],
     "the golden sha pin broken: G0 no longer matches the recorded trace"),
    ("MU2", 'pol = ssup.policy_for(ssup.parse_socsupport(ssup.load_doc()), 0)',
            'pol = ssup.policy_for(ssup.parse_socsupport(ssup.load_doc()), 1)', ["G1"],
     "the support policy read at rating 1 (3 free): charge(homed 5) no longer equals recorded f0 3"),
    ("MU3", 'k, pop, box = sg.step(pop, box, base["cc"], factor, tuple(base["facilities"]))',
            'k, pop, box = sg.step(pop, box, 1, factor, tuple(base["facilities"]))', ["G2"],
     "growth fed cc=1 instead of the save's +0xcc=0: G2 sees growth it should not"),
    ("MU4", 'LOSS_ATTR = "unhomed_first"', 'LOSS_ATTR = "all_homed"', ["G3", "G4", "G6"],
     "the recorded attrition attributed to homed units only: d0=3 ramps builds early, series diverges"),
    ("MU5", 'PRODUCED_HOMED = False', 'PRODUCED_HOMED = True', ["G3", "G4", "G6"],
     "produced Scout Patrols support-charged: built units slow the cadence, series diverges"),
    ("MU6", '"tf": [r["state_after"]["turn_flags"] for r in body]',
            '"tf": [r["state_after"]["turn_flags"] & ~2 for r in body]', ["G5"],
     "turn_flags bit 2 masked before the capture audit: the mid-transition turn set is wrong"),
    ("MU7", 'rows2, events2, _final2 = simulate(st, pinfo["price"], loss_rounds, turns=turns)',
            'rows2, events2, _final2 = simulate(st, pinfo["price"], loss_rounds, turns=turns - 1)',
     ["G6"],
     "the second determinism build runs one turn short: digests differ"),
    ("MU8", '"""sim.humanparity - rung B60', '"""sim.humanparity -  rung B60', [],
     "NO-OP: a docstring space changes nothing, so every gate stays green"),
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
        mod = "_b60_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ)
            env["B60_OUT"] = os.devnull
            res = subprocess.run([sys.executable, "-u", "-m", "sim." + mod],
                                 cwd=ROOT, env=env, timeout=600,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        finally:
            os.unlink(path)
        out = res.stdout.decode("utf-8", "replace")
        red = sorted(set(m for s, m in GATE_RE.findall(out) if s == "BAD"))
        if "Traceback" in out:
            fails.append(mid)
            print("BAD  %s crashed (traceback) - a crash is not a red gate" % mid)
            continue
        if "PASS B60" in out and not want:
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

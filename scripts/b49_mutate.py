#!/usr/bin/env python3
"""B49 mutant harness (review_lint law: every V row in NAMED ## B49 names its mutant).

Re-creates each defect in a COPY of sim/growth.py (one anchor -> replacement, installed as
sim/_b49_mut_<id>.py so `-m` resolution still works) and runs it against the same data.
A mutant must redden EXACTLY its declared gate set; the NO-OP mutant must redden nothing -
that is what proves the comparison bites.  An anchor that does not occur exactly once is a
harness error.  B49_NOEVID=1 stops mutant runs overwriting evidence/b49_growth.txt.

  python3 -u scripts/b49_mutate.py             # full run
  python3 -u scripts/b49_mutate.py --selftest  # machinery only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "growth.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", "INTAKE, MULT, CAP_COMPLEX, CAP_DOME = 2, 10, 7, 14",
            "INTAKE, MULT, CAP_COMPLEX, CAP_DOME = 2, 9, 7, 14", ["G0"],
     "the alpha nutrient cost multiplier mistyped 10 -> 9: the model constant no longer equals RULES[5]"),
    ("MU2", "    if score < -2:\n        score = -2",
            "    if score < -2:\n        score = -3", ["G1"],
     "the growth-score floor lowered -2 -> -3: growth_se -3 yields factor (10*13+9)//10 = 13, not the clamped 12"),
    ("MU3", '    return ("accrue", pop, box + cc)',
            '    return ("accrue", pop, box + cc + 1)', ["G2", "G6"],
     "the nutrient accrual off by one: the live series 40 -> 37 -> 34 -> 31 and the G6 79 -> 76 accrual fail"),
    ("MU4", '            return ("grow", pop + 1, cc)',
            '            return ("grow", pop + 1, 0)', ["G3"],
     "the growth reset drops the post-growth recalculation accrual: recorded box_new == cc_new fails"),
    ("MU5", "    if g7 != 0:\n        g7 -= 1",
            "    if g7 != 0:\n        g7 -= 2", ["G4", "G5"],
     "the countdown tick decrements 2 per round where the recorded series falls 1 (U.N. Court 16..12)"),
    ("MU6", "CAPTURE_TICKS = 0x32",
            "CAPTURE_TICKS = 0x31", ["G5"],
     "the capture countdown 0x32 -> 0x31 no longer equals the `and $0x32,%ecx` immediate in the disasm"),
    ("MU7", "    return (pop < cap1 or 24 in facilities) and (pop < cap2 or 25 in facilities)",
            "    return (pop < cap1 or 24 in facilities) and (pop < cap2 or 24 in facilities)",
     ["G6"],
     "the Hab Dome gate replaced by Hab Complex: allowed(14,[24]) becomes true though the cap is 7+7"),
    ("MU9", '        return ("cap", pop, trunc_div2(T) + cc)',
            '        return ("cap", pop, trunc_div2(T))', ["G6"],
     "the cap branch drops the post-clamp accrual: the recorded pop-7 cap store predicts 37 (40 + cc -3), not 40"),
    ("MU10", "    if difficulty_level == 1:\n        rate = (rate * 9) // 10",
             "    if difficulty_level == 1:\n        rate = (rate * 8) // 10", ["G1"],
     "the difficulty-1 rescale 9/10 -> 8/10: factor(ada8=1) becomes 8 not the 9 the law derives"),
    ("MU8", '"""B49 population-growth slice (BUILD_SPINE.md',
            '"""B49 population-growth slice  (BUILD_SPINE.md', [],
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
        mod = "_b49_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ)
            env["B49_NOEVID"] = "1"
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
        if "PASS B49" in out and not want:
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

#!/usr/bin/env python3
"""B43 mutant harness (review_lint law: every V row in NAMED ## B43 names its mutant).

Re-creates each defect in a COPY of scripts/b43_probe.py (one anchor -> replacement,
installed as scripts/_b43_mut_<id>.py so its ROOT stays the repo root) and runs it
against the same artifacts. A mutant must redden EXACTLY its declared gate set; the
NO-OP mutant must redden nothing. An anchor that does not occur exactly once is a
harness error.

  python3 -u scripts/b43_mutate.py             # full run
  python3 -u scripts/b43_mutate.py --selftest  # machinery only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "scripts", "b43_probe.py")
SCRIPTS = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", "EXPECT_AFTER = 1", "EXPECT_AFTER = 2", ["G0"],
     "the recorded transition target changed to 2: the six traces all measure order_after 1, so G0 reddens"),
    ("MU2", "EXPECT_ORDERS = 9", "EXPECT_ORDERS = 8", ["G1"],
     "the #ORDERS row count changed to 8: alpha.json ships 9 rows, so G1 reddens"),
    ("MU3", "EXPECT_PLAY_ATTACK = 0", "EXPECT_PLAY_ATTACK = 1", ["G2"],
     "the no-attack expectation flipped: smac_play.py has 0 attack occurrences, so G2 reddens"),
    ("MU4", '"""B43 blocked probe (s346-b43)', '"""B43 blocked probe  (s346-b43)', [],
     "NO-OP: a docstring space changes nothing, so every gate must stay green"),
]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    src = open(SRC, encoding="utf-8").read()
    fails = []
    noop = None
    for mid, anchor, repl, want, why in MUTANTS:
        n = src.count(anchor)
        if n != 1:
            print("HARNESS ERROR %s anchor occurs %d times" % (mid, n))
            return 2
        if args.selftest:
            print("%s anchor ok" % mid)
            continue
        mod = "_b43_mut_%s" % mid
        path = os.path.join(SCRIPTS, mod + ".py")
        open(path, "w", encoding="utf-8").write(src.replace(anchor, repl, 1))
        try:
            res = subprocess.run([sys.executable, "-u", path], cwd=ROOT,
                                 capture_output=True, timeout=120)
        finally:
            os.unlink(path)
        out = res.stdout.decode("utf-8", "replace")
        red = sorted(set(m for s, m in GATE_RE.findall(out) if s == "BAD"))
        if "Traceback" in out:
            fails.append(mid)
            print("BAD  %s crashed (traceback) - a crash is not a red gate" % mid)
            continue
        if "PASS B43-PROBE" in out and not want:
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

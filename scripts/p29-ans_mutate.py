#!/usr/bin/env python3
"""P29-ANS mutant harness (review_lint law: every V row in NAMED ## P29-ANS names its mutant).

Copies scripts/p29-ans_probe.py, applies one anchor -> replacement, runs the mutant with
P29_NOEVID=1 (never overwrites evidence/p29-ans.txt) and compares the reddened gate set
against the declaration. MU7 is the NO-OP control and must redden nothing.

  python3 -u scripts/p29-ans_mutate.py
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "scripts", "p29-ans_probe.py")
GATE_RE = re.compile(r"^\s*(ok|FAIL)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", '"0x999fa0" not in st and "0x92a380" not in st', '"0x999fa0" in st and "0x92a380" not in st',
     ["G0"], "smac_state expected to expose 0x999fa0: G0 reddens"),
    ("MU2", '"* 0x343fd + 0x269ec3" in b23', '"* 0x343fd + 0x269ec4" in b23',
     ["G1"], "CRT LCG constant off by one: G1 reddens"),
    ("MU3", '"FUN_00530510(DVar1);" in fn', '"FUN_00530511(DVar1);" in fn',
     ["G2"], "srand seed call not found in FUN_005804a0: G2 reddens"),
    ("MU4", '"block_b_end": 0x92a270,', '"block_b_end": 0x92a271,',
     ["G3"], "block B end off by one: G3 reddens"),
    ("MU5", '"steps": 6,', '"steps": 5,',
     ["G4"], "inverse-step count 5 not 6: G4 reddens"),
    ("MU6", '"score50": 5,', '"score50": 6,',
     ["G5"], "claimed secondary score 6 not 5: G5 reddens"),
    ("MU7", 'out = ["P29-ANS: golden policy under the original\'s clock-seeded RNG',
     'out = ["P29-ANS:  golden policy under the original\'s clock-seeded RNG', [],
     "NO-OP: one extra space in the printed header changes nothing, every gate stays green"),
]


def main():
    src = open(SRC, encoding="utf-8").read()
    fails = []
    for mid, anchor, repl, want, why in MUTANTS:
        if src.count(anchor) != 1:
            print("HARNESS ERROR %s anchor occurs %d times" % (mid, src.count(anchor)))
            return 2
        path = os.path.join(ROOT, "scripts", "_p29_ans_mut_%s.py" % mid)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ, P29_NOEVID="1")
            res = subprocess.run([sys.executable, "-u", path], cwd=ROOT, env=env,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
        finally:
            os.unlink(path)
        out = res.stdout.decode("utf-8", "replace")
        red = sorted(set(g for s, g in GATE_RE.findall(out) if s == "FAIL"))
        if "Traceback" in out:
            fails.append(mid)
            print("BAD  %s crashed (traceback)" % mid)
            print(out[-400:])
            continue
        if "PASS P29-ANS" not in out and "FAIL P29-ANS" not in out:
            fails.append(mid)
            print("BAD  %s no verdict line" % mid)
            continue
        want = want or []
        if red != sorted(want):
            fails.append(mid)
            print("BAD  %s expected red %s got %s (%s)" % (mid, sorted(want), red, why))
            continue
        print("ok   %s red %s  %s" % (mid, red, why))
    print("%s %d mutants, NO-OP MU7" % ("RUN PASS" if not fails else "RUN FAIL " + ",".join(fails),
                                       len(MUTANTS)))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())

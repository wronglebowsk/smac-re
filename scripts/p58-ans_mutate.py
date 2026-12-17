#!/usr/bin/env python3
"""P58-ANS mutant harness (review_lint law: every V row in NAMED ## P58-ANS names its mutant).

Copies scripts/p58-ans_probe.py, applies one anchor -> replacement, runs the mutant with
P58_NOEVID=1 (never overwrites evidence/p58_prod.txt) and compares the reddened gate set
against the declaration. MU7 is the NO-OP control and must redden nothing.

  python3 -u scripts/p58-ans_mutate.py
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "scripts", "p58-ans_probe.py")
GATE_RE = re.compile(r"^\s*(ok|FAIL)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", '"hook_sha16": "d4c33a22c540d2ce"', '"hook_sha16": "d4c33a22c540d2cf"',
     ["G0"], "hook sha16 pin off by one: G0 reddens"),
    ("MU2", '"queue_total": 216,', '"queue_total": 217,',
     ["G0", "G3"], "claimed QUEUE total 217 not 216: G0+G3 redden"),
    ("MU3", '(2162, 62, 62, 6, 20, 48, 18),', '(2162, 62, 62, 6, 20, 48, 19),',
     ["G2"], "first founder result 19 not 18: G2 reddens"),
    ("MU4", '"item0": 21,', '"item0": 22,',
     ["G3"], "claimed Colony Pod choices 22 not 21: G3 reddens"),
    ("MU5", '"trace_deltas": [12, 14, 16, 19, 25, 28],',
     '"trace_deltas": [12, 15, 16, 19, 25, 28],', ["G1", "G4"],
     "trace delta list with 15 instead of 14: G1+G4 redden"),
    ("MU6", '"blob_sha16": "aa1e59b6acb68ae4"', '"blob_sha16": "aa1e59b6acb68ae5"',
     ["G5"], "canonical blob digest pin off by one: G5 reddens"),
    ("MU7", "P58-ANS: forced-seed production calendar + founder-call capture (box n100 Wine+gdb; ",
     "P58-ANS:  forced-seed production calendar + founder-call capture (box n100 Wine+gdb; ",
     [], "NO-OP: one extra space in the printed header changes nothing, every gate stays green"),
]


def main():
    src = open(SRC, encoding="utf-8").read()
    fails = []
    for mid, anchor, repl, want, why in MUTANTS:
        if src.count(anchor) != 1:
            print("HARNESS ERROR %s anchor occurs %d times" % (mid, src.count(anchor)))
            return 2
        path = os.path.join(ROOT, "scripts", "_p58_ans_mut_%s.py" % mid)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ, P58_NOEVID="1")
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
        if "PASS P58-ANS" not in out and "FAIL P58-ANS" not in out:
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

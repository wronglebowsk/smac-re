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
    ("MU8", '"clock": 0x12345678,', '"clock": 0x12345679,',
     ["G0"], "forced clock literal off by one: G0 seed check reddens"),
    ("MU9", '"snap_rows": 574,', '"snap_rows": 575,',
     ["G0", "G3"], "claimed BASESNAP total 575 not 574: G0+G3 redden"),
    ("MU10", '"aipod": 149,', '"aipod": 150,',
     ["G0"], "claimed AIPOD count 150 not 149: G0 reddens"),
    ("MU11", '"live_destroy_turn": 15,', '"live_destroy_turn": 14,',
     ["G4"], "claimed live destroy turn 14 not 15: G4 reddens"),
    ("MU12", '"live_founder_turns": [12, 16, 19, 25, 29],',
     '"live_founder_turns": [13, 16, 19, 25, 29],', ["G4"],
     "claimed live founder turn 13 not 12: G4 reddens"),
    ("MU13", '"trans": {2163: 1, 2166: -1, 2167: 1, 2170: 1, 2176: 1, 2180: 1},',
     '"trans": {2163: 1, 2166: -1, 2167: 1, 2170: 1, 2176: 2, 2180: 1},', ["G3"],
     "count transition at 2176 as +2: G3 reddens"),
    ("MU14", '"drops": [(2166, 16, 4, 5)],', '"drops": [(2166, 16, 5, 5)],',
     ["G3"], "destroyed base tile (16,5) not (16,4): G3 reddens"),
    ("MU15", '"trans_own": [(2156, 15, 11, 1, 2),', '"trans_own": [(2156, 15, 12, 1, 2),',
     ["G3"], "owner transfer tile x=12 not 11: G3 reddens"),
    ("MU16", '"n_first": 153,', '"n_first": 154,',
     ["G3"], "claimed 154 tile-years not 153: G3 reddens"),
    ("MU17", '"first_bad": [(2170, (5, 11), 130, 135)],', '"first_bad": [(2170, (5, 11), 131, 135)],',
     ["G3"], "head break 131 not 130: G3 reddens"),
    ("MU18", '"item2": 19,', '"item2": 18,',
     ["G3"], "claimed Scout Patrol item2 count 18 not 19: G3 reddens"),
    ("MU19", '"item0_switch": 14,', '"item0_switch": 15,',
     ["G3"], "claimed Colony Pod switches 15 not 14: G3 reddens"),
    ("MU20", '"n_boundary": 31,', '"n_boundary": 30,',
     ["G0"], "claimed BOUNDARY events 30 not 31: G0 reddens"),
    ("MU21", '"podcall": 128,', '"podcall": 129,',
     ["G0"], "claimed PODCALL count 129 not 128: G0 reddens"),
    ("MU22", '"foundcall": 5,', '"foundcall": 4,',
     ["G0", "G2"], "claimed FOUNDCALL count 4 not 5: G0+G2 redden"),
    ("MU23", '"foundres": 5,', '"foundres": 4,',
     ["G0", "G2"], "claimed FOUNDRES count 4 not 5: G0+G2 redden"),
    ("MU24", '"destroy_round": 65,', '"destroy_round": 64,',
     ["G3"], "claimed destroy round 64 not 65: G3 reddens"),
    ("MU25", '"snap_counts": {2163: 19, 2165: 19, 2166: 18, 2179: 21, 2180: 22},',
     '"snap_counts": {2163: 19, 2165: 19, 2166: 18, 2179: 21, 2180: 21},',
     ["G3", "G4"], "boundary 2180 count 21 not 22: G3+G4 redden"),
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

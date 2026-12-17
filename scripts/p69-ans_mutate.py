#!/usr/bin/env python3
"""P69-ANS mutant harness (review_lint law: every V row in NAMED ## P69-ANS names its mutant).

Copies scripts/p69-ans_probe.py, applies one anchor -> replacement, runs the mutant with
P69_NOEVID=1 (never overwrites evidence/p69_inputs.txt) and compares the reddened gate set
against the declaration. MU26 is the NO-OP control and must redden nothing.

  python3 -u scripts/p69-ans_mutate.py
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "scripts", "p69-ans_probe.py")
GATE_RE = re.compile(r"^\s*(ok|FAIL)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", '"hook_sha16": "3f878986a838392c",', '"hook_sha16": "3f878986a838392d",',
     ["G0"], "hook sha16 pin off by one: G0 reddens"),
    ("MU2", '"gdb_a_sha16": "624e86b3f3594c76",', '"gdb_a_sha16": "624e86b3f3594c75",',
     ["G0"], "log A sha16 pin off by one: G0 reddens"),
    ("MU3", '"gdb_b_sha16": "cb422e7a22ab51d7",', '"gdb_b_sha16": "cb422e7a22ab51d6",',
     ["G0"], "log B sha16 pin off: G0 reddens"),
    ("MU4", '"events": 1406,', '"events": 1407,',
     ["G0"], "claimed event stream 1407 not 1406: G0 reddens"),
    ("MU5", '"n_p69": 216,', '"n_p69": 217,',
     ["G0"], "claimed P69 rows 217 not 216: G0 reddens"),
    ("MU6", '"n_p69s": 30,', '"n_p69s": 29,',
     ["G0"], "claimed P69S rows 29 not 30: G0 reddens"),
    ("MU7", '"n_p69t": 1,', '"n_p69t": 0,',
     ["G0"], "claimed P69T rows 0 not 1: G0 reddens"),
    ("MU8", '"owners": {"1": 29, "2": 59, "4": 21, "5": 34, "6": 58, "7": 15},',
     '"owners": {"1": 29, "2": 59, "4": 21, "5": 34, "6": 57, "7": 15},',
     ["G3"], "owner 6 event count 57 not 58: G3 reddens"),
    ("MU9", '"bld_ids": [1, 2, 3, 10, 27, 28, 29, 30, 31, 32, 33],',
     '"bld_ids": [1, 2, 3, 10, 26, 28, 29, 30, 31, 32, 33],',
     ["G2"], "governor building id 26 not 27: G2 reddens"),
    ("MU10", '"bld_bits_hist": {"0": 43, "1": 83, "2": 33, "3": 19, "4": 36, "5": 2},',
     '"bld_bits_hist": {"0": 43, "1": 83, "2": 33, "3": 19, "4": 35, "5": 2},',
     ["G2"], "bitset bitcount histogram 35 not 36: G2 reddens"),
    ("MU11", '"a4_nonzero": 216,', '"a4_nonzero": 215,',
     ["G2"], "0x95daa4 nonzero 215 not 216: G2 reddens"),
    ("MU12", '"n_tech_tuples": 29,', '"n_tech_tuples": 30,',
     ["G3"], "distinct (owner,tech) tuples 30 not 29: G3 reddens"),
    ("MU13", '"tech_nonzero_words": 247,', '"tech_nonzero_words": 248,',
     ["G3"], "tech nonzero word total 248 not 247: G3 reddens"),
    ("MU14", '"en_range": [7, 30],', '"en_range": [7, 31],',
     ["G3"], "energy range max 31 not 30: G3 reddens"),
    ("MU15", '"strat_nonzero_events": 15,', '"strat_nonzero_events": 16,',
     ["G3"], "strategy nonzero events 16 not 15: G3 reddens"),
    ("MU16", '"nunit_sum": 2316,', '"nunit_sum": 2317,',
     ["G4"], "unit-count sum 2317 not 2316: G4 reddens"),
    ("MU17", '"psp_distinct": 21,', '"psp_distinct": 22,',
     ["G4"], "distinct player-state pointers 22 not 21: G4 reddens"),
    ("MU18", '"ps_event_distinct": 214,', '"ps_event_distinct": 213,',
     ["G4"], "distinct event ps digests 213 not 214: G4 reddens"),
    ("MU19", '"ps_boundary_distinct": 30,', '"ps_boundary_distinct": 29,',
     ["G4"], "distinct boundary ps digests 29 not 30: G4 reddens"),
    ("MU20", '"item_sha16": "c02bdff4b173e72c",', '"item_sha16": "c02bdff4b173e72d",',
     ["G4"], "static item table sha16 off by one: G4 reddens"),
    ("MU21", '"des_sha16": "cbea1ba0c79358d5",', '"des_sha16": "cbea1ba0c79358d4",',
     ["G4"], "static design table sha16 off by one: G4 reddens"),
    ("MU22", '"types16": [8, 9, 3, 7, 9, 10, 11, 12, 1, 7, 4, 3, 4, 7, 0, 0],',
     '"types16": [7, 9, 3, 7, 9, 10, 11, 12, 1, 7, 4, 3, 4, 7, 0, 0],',
     ["G4"], "design 0 type 7 not 8: G4 reddens"),
    ("MU23", '"blob_sha16": "24afd6b99b005234",', '"blob_sha16": "24afd6b99b005235",',
     ["G5"], "canonical blob digest pin off by one: G5 reddens"),
    ("MU24", '"blob_len": 39514,', '"blob_len": 39515,',
     ["G5"], "canonical blob length 39515 not 39514: G5 reddens"),
    ("MU25", '"nunit": [67, 70, 73, 72, 71, 73, 73, 71, 76, 75, 76, 73, 68, 74, 76, 73,',
     '"nunit": [68, 70, 73, 72, 71, 73, 73, 71, 76, 75, 76, 73, 68, 74, 76, 73,',
     ["G4"], "first boundary nunit 68 not 67: G4 reddens"),
    ("MU26", '"P69-ANS: per-visit governor input snapshot capture (box n100 Wine+gdb; "',
     '"P69-ANS:  per-visit governor input snapshot capture (box n100 Wine+gdb; "',
     [], "NO-OP: one extra space in the printed header changes nothing, every gate stays green"),
    ("MU27", '"n_queue": 216,', '"n_queue": 217,',
     ["G0", "G1"], "claimed QUEUE rows 217 not 216: G0+G1 redden"),
    ("MU28", 'if psp == 0x95da10 + int(d["b"]) * 0x130 and ps[:0x130] == br:',
     'if psp == 0x95da10 + int(d["b"]) * 0x130 + 1 and ps[:0x130] == br:', ["G4"],
     "pointer identity shifted +1 with content check intact: G4 reddens"),
    ("MU29", 'if (x, y2) != (int(q["bx"]), int(q["by"])):',
     'if (x, y2) != (int(q["bx"]) + 1, int(q["by"])):', ["G1"],
     "QUEUE<->record x/y join compares bx+1: G1 reddens"),
]


def main():
    src = open(SRC, encoding="utf-8").read()
    fails = []
    for mid, anchor, repl, want, why in MUTANTS:
        if src.count(anchor) != 1:
            print("HARNESS ERROR %s anchor occurs %d times" % (mid, src.count(anchor)))
            return 2
        path = os.path.join(ROOT, "scripts", "_p69_ans_mut_%s.py" % mid)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ, P69_NOEVID="1")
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
        if "PASS P69-ANS" not in out and "FAIL P69-ANS" not in out:
            fails.append(mid)
            print("BAD  %s no verdict line" % mid)
            continue
        want = want or []
        if red != sorted(want):
            fails.append(mid)
            print("BAD  %s expected red %s got %s (%s)" % (mid, sorted(want), red, why))
            continue
        print("ok   %s red %s  %s" % (mid, red, why))
    print("%s %d mutants, NO-OP MU26" % ("RUN PASS" if not fails else "RUN FAIL " + ",".join(fails),
                                         len(MUTANTS)))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())

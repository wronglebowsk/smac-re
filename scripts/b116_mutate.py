#!/usr/bin/env python3
"""B116 mutant harness (review_lint law: every V row in NAMED ## B116 names its mutant).

Copies sim/cal50.py, applies one anchor -> replacement, runs the mutant with
CAL50_NOEVID=1 (never overwrites evidence/b116_cal50.txt) and compares the reddened
gate set against the declaration. MU27 is the NO-OP control and must redden nothing.

  python3 -u scripts/b116_mutate.py
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "cal50.py")
GATE_RE = re.compile(r"^\s*(ok|FAIL)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", '"hook_sha16": "d4c33a22c540d2ce"', '"hook_sha16": "d4c33a22c540d2cf"',
     ["G0"], "hook sha16 pin off by one"),
    ("MU2", '"log_a_sha16": "4d7ec26c3ff5aeaa"', '"log_a_sha16": "4d7ec26c3ff5aea9"',
     ["G0"], "raw capture A sha16 pin off by one"),
    ("MU3", '"trace_a_sha16": "ba1229b18a67a8d1"', '"trace_a_sha16": "ba1229b18a67a8d0"',
     ["G0"], "trace A sha16 pin off by one"),
    ("MU4", '"clock": 0x12345678,', '"clock": 0x12345679,',
     ["G0"], "forced clock literal off by one"),
    ("MU5", '"n_boundary": 51,', '"n_boundary": 52,',
     ["G0"], "claimed BOUNDARY events 52 not 51"),
    ("MU6", '"events": 2428,', '"events": 2429,',
     ["G0"], "claimed event stream length 2429 not 2428"),
    ("MU7", '"snap_rows": 1089,', '"snap_rows": 1090,',
     ["G0", "G3"], "claimed BASESNAP total 1090 not 1089"),
    ("MU8", '"queue_total": 554,', '"queue_total": 555,',
     ["G0", "G3"], "claimed QUEUE total 555 not 554"),
    ("MU9", '"aipod": 326,', '"aipod": 327,',
     ["G0"], "claimed AIPOD count 327 not 326"),
    ("MU10", '"trace_deltas": [12, 14, 16, 19, 25, 28, 30, 34, 35, 36, 38, 39, 40, 46],',
     '"trace_deltas": [12, 15, 16, 19, 25, 28, 30, 34, 35, 36, 38, 39, 40, 46],',
     ["G1"], "trace delta list with 15 instead of 14"),
    ("MU11", '(2162, 62, 62, 6, 20, 48, 18),', '(2162, 62, 62, 6, 20, 48, 19),',
     ["G2"], "first founder result 19 not 18"),
    ("MU12", '"foundcall": 12,', '"foundcall": 11,',
     ["G0", "G2"], "claimed FOUNDCALL count 11 not 12"),
    ("MU13", '"trans": {2163: 1, 2166: -1,', '"trans": {2163: 1, 2166: -2,',
     ["G3"], "count transition at 2166 as -2"),
    ("MU14", '"drops": [(2166, 16, 4, 5),', '"drops": [(2166, 16, 5, 5),',
     ["G3"], "destroyed base tile (16,5) not (16,4)"),
    ("MU15", '"trans_own": [(2156, 15, 11, 1, 2),', '"trans_own": [(2156, 15, 12, 1, 2),',
     ["G3"], "owner transfer tile x=12 not 11"),
    ("MU16", '"n_first": 356,', '"n_first": 357,',
     ["G3"], "claimed 357 tile-years not 356"),
    ("MU17", '"first_bad": [(2170, (5, 11), 130, 135)],', '"first_bad": [(2170, (5, 11), 131, 135)],',
     ["G3"], "head break 131 not 130"),
    ("MU18", '"item0": 30,', '"item0": 31,',
     ["G3"], "claimed Colony Pod choices 31 not 30"),
    ("MU19", '"item0_switch": 22,', '"item0_switch": 23,',
     ["G3"], "claimed Colony Pod switches 23 not 22"),
    ("MU20", '"item2": 22,', '"item2": 23,',
     ["G3"], "claimed Scout Patrol item2 count 23 not 22"),
    ("MU21", '"live_founder_turns": [12, 16, 19, 25, 29],',
     '"live_founder_turns": [13, 16, 19, 25, 29],',
     ["G4"], "claimed live founder turn 13 not 12"),
    ("MU22", '"live_destroy_turn": 15,', '"live_destroy_turn": 14,',
     ["G4"], "claimed live destroy turn 14 not 15"),
    ("MU23", '"mapping_sha16": "010268e08e132711"', '"mapping_sha16": "010268e08e132710"',
     ["G4"], "mapping digest pin off by one"),
    ("MU24", '"snap_counts": {2163: 19, 2165: 19, 2166: 18, 2179: 21, 2180: 22, 2200: 27},',
     '"snap_counts": {2163: 19, 2165: 19, 2166: 18, 2179: 21, 2180: 21, 2200: 27},',
     ["G3", "G4"], "boundary 2180 count 21 not 22"),
    ("MU25", '"blob_sha16": "dcab7782a95a9306"', '"blob_sha16": "dcab7782a95a9307"',
     ["G5"], "canonical blob digest pin off by one"),
    ("MU26", '"destroy_round": 65,', '"destroy_round": 64,',
     ["G3"], "claimed destroy round 64 not 65"),
    ("MU28", 'out.append((r["turn"], r["year_before"], r["year_after"], sb["year"],',
     'out.append((id(r), r["turn"], r["year_before"], r["year_after"], sb["year"],',
     ["G1"], "canonical row carries a run-specific id: A==B canonical equality reddens G1"),
    ("MU29", '"n_chain": 194,', '"n_chain": 195,',
     ["G3"], "claimed intra-year chain count 195 not 194"),
    ("MU30", '"n_chain": n_chain, "chain_bad": chain_bad,',
     '"n_chain": n_chain, "chain_bad": chain_bad + [(0,)],',
     ["G3"], "a broken intra-year head chain entry is injected: G3 reddens"),
    ("MU31", '"drops": drops, "bad_join": bad_join,',
     '"drops": drops, "bad_join": bad_join + [(0,)],',
     ["G3"], "a QUEUE row failing to join a snapshot is injected: G3 reddens"),
    ("MU32", '"queue_run": 550,', '"queue_run": 551,',
     ["G3"], "claimed run QUEUE events 551 not 550"),
    ("MU27", "B116: forced-seed 50-turn production/founder capture (box n100 Wine+gdb; \"",
     "B116:  forced-seed 50-turn production/founder capture (box n100 Wine+gdb; \"",
     [], "NO-OP: one extra space in the printed header changes nothing"),
]


def main():
    src = open(SRC, encoding="utf-8").read()
    fails = []
    lines = []

    def say(s):
        lines.append(s)
        print(s)

    for mid, anchor, repl, want, why in MUTANTS:
        if src.count(anchor) != 1:
            print("HARNESS ERROR %s anchor occurs %d times" % (mid, src.count(anchor)))
            return 2
        path = os.path.join(ROOT, "sim", "_cal50_mut_%s.py" % mid)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ, CAL50_NOEVID="1")
            res = subprocess.run([sys.executable, "-u", path], cwd=ROOT, env=env,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
        finally:
            os.unlink(path)
        out = res.stdout.decode("utf-8", "replace")
        red = sorted(set(g for s, g in GATE_RE.findall(out) if s == "FAIL"))
        if "Traceback" in out:
            fails.append(mid)
            say("BAD  %s crashed (traceback)" % mid)
            say(out[-400:])
            continue
        if "PASS B116" not in out and "FAIL B116" not in out:
            fails.append(mid)
            say("BAD  %s no verdict line" % mid)
            continue
        want = want or []
        if red != sorted(want):
            fails.append(mid)
            say("BAD  %s expected red %s got %s (%s)" % (mid, sorted(want), red, why))
            continue
        say("ok   %s red %s  %s" % (mid, red, why))
    say("%s %d mutants, NO-OP MU27" % ("RUN PASS" if not fails else "RUN FAIL " + ",".join(fails),
                                       len(MUTANTS)))
    if not os.environ.get("CAL50_NOEVID"):
        with open(os.path.join(ROOT, "evidence/b116_mutate.txt"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())

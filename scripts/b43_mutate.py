#!/usr/bin/env python3
"""B43 mutant harness (review_lint law: every V row in NAMED ## B43 names its mutant).

Re-creates each defect in a COPY of scripts/b43_probe.py (one anchor -> replacement,
installed as scripts/_b43_mut_<id>.py so its ROOT stays the repo root) and runs it
against the same artifacts. A mutant must redden EXACTLY its declared gate set; the
NO-OP mutant must redden nothing. Every anchor is checked before any mutant runs; an
anchor that does not occur exactly once is reported and exits 2.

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
    ("MU5", 'EXPECT_ORDER1 = ["Sentry/Board Transport", "L"]',
            'EXPECT_ORDER1 = ["Sentry/Board Transport", "S"]', ["G0", "G1"],
     "the alpha #ORDERS[1] hotkey changed to S: row 1 carries L, so both gates that read EXPECT_ORDER1 (G0, G1) redden"),
    ("MU2", "EXPECT_ORDERS = 9", "EXPECT_ORDERS = 8", ["G1"],
     "the #ORDERS row count changed to 8: alpha.json ships 9 rows, so G1 reddens"),
    ("MU6", "EXPECT_MORALE = 7", "EXPECT_MORALE = 6", ["G1"],
     "the #MORALE row count changed to 6: alpha.json ships 7 rows, so G1 reddens"),
    ("MU7", "EXPECT_WEAPONS = 21", "EXPECT_WEAPONS = 20", ["G1"],
     "the #WEAPONS row count changed to 20: alpha.json ships 21 rows, so G1 reddens"),
    ("MU8", "EXPECT_COMBAT_ROWS = list(range(21, 42))",
            "EXPECT_COMBAT_ROWS = list(range(21, 40))", ["G1"],
     "the combat RULES index range shortened to 21..39: the 21 Combat rows run through 41, so G1 reddens"),
    ("MU3", "EXPECT_PLAY_ATTACK = 0", "EXPECT_PLAY_ATTACK = 1", ["G2"],
     "the no-attack expectation flipped: smac_play.py has 0 attack occurrences, so G2 reddens"),
    ("MU9", "EXPECT_FIGHT_JSONL = 0", "EXPECT_FIGHT_JSONL = 1", ["G2"],
     "the fight-key expectation flipped: no evidence jsonl carries an hp/damage/morale/fight key, so G2 reddens"),
    ("MU10", "EXPECT_PICK_LINE = 1288", "EXPECT_PICK_LINE = 1287", ["G2"],
     "the pick-archive line moved to 1287: the no-footing quote is on 1288, so G2 reddens"),
    ("MU11", '"FUN_004cffa0 @ 0x4cffa0"', '"FUN_004cffa1 @ 0x4cffa1"', ["G2"],
     "the shard_012 name spelling changed: the file carries FUN_004cffa0 @ 0x4cffa0, so G2 reddens"),
    ("MU4", '"""B43 blocked probe (s346-b43)', '"""B43 blocked probe  (s346-b43)', [],
     "NO-OP: a docstring space changes nothing, so every gate must stay green"),
]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    src = open(SRC, encoding="utf-8").read()
    bad_anchors = [(mid, src.count(anchor)) for mid, anchor, _r, _w, _y in MUTANTS
                   if src.count(anchor) != 1]
    if bad_anchors:
        for mid, n in bad_anchors:
            print("HARNESS ERROR %s anchor occurs %d times" % (mid, n))
        return 2
    if args.selftest:
        for mid, _a, _r, _w, _y in MUTANTS:
            print("%s anchor ok" % mid)
        print("RUN PASS %d anchors unique" % len(MUTANTS))
        return 0
    fails = []
    noop = None
    for mid, anchor, repl, want, why in MUTANTS:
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

    if fails or noop is None:
        print("RUN FAIL %d/%d mutants misbehaved: %s (noop=%s)"
              % (len(fails), len(MUTANTS), fails, noop))
        return 1
    print("RUN PASS %d mutants, NO-OP %s" % (len(MUTANTS), noop))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

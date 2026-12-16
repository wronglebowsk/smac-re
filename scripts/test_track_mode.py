#!/usr/bin/env python3
"""test_track_mode.py — the operating-model-v2 contract of scripts/track_mode.py.

Pins: a pending DECISION is the head (MODE=DECISION) before any slice; a DONE decision lets the
queue head through (READY -> BUILD with next_rung from FULL merged history; BLOCKED -> ANALYSE with
the exact question); DONE slices skipped; empty queue -> ANALYSE + add-a-slice; malformed line ->
MODE=ERROR (never a BUILD from a partly-parsed queue); and the SHIPPED SLICE_QUEUE.md itself yields
the expected head with no parse/history error. rc always 0.

    python3 scripts/test_track_mode.py
"""
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TM = os.path.join(ROOT, "scripts", "track_mode.py")
HEAD = "## QUEUE\n\n"
DEC_DONE = "\n## DECISION (note)\n\nP0 | DECISION | DONE | adopt-vs-build | accept: doc | blocked_on: -\n"
DEC_OPEN = "\n## DECISION (note)\n\nP0 | DECISION | READY | adopt-vs-build | accept: doc | blocked_on: -\n"
PARK = "\n## PARKED\n\n- some parked thing\n"

# (name, queue body, decision block, expected mode, needles, forbidden needles)
CASES = [
    ("ready", "P1 | B41 | READY | slice one | accept: x | blocked_on: -\n", DEC_DONE,
     "BUILD", ["slice=P1", "next_rung=B"], []),
    ("blocked", "P1 | B41 | BLOCKED | slice one | accept: x | blocked_on: how does X tick\n", DEC_DONE,
     "ANALYSE", ['question="how does X tick"'], []),
    ("skip-done", "P1 | B41 | DONE | old slice | accept: x | blocked_on: -\n"
                  "P2 | B42 | READY | slice two | accept: y | blocked_on: -\n", DEC_DONE,
     "BUILD", ["slice=P2"], []),
    ("empty", "", DEC_DONE, "ANALYSE", ["slice=none"], []),
    ("bad-fields", "P1 | B41 | READY | too few fields\nP2 | B42 | READY | fine | accept: y | blocked_on: -\n",
     DEC_DONE, "ERROR", ["QUEUE-ERROR"], ["MODE=BUILD", "MODE=ANALYSE"]),
    ("decision-first", "P1 | B41 | READY | slice one | accept: x | blocked_on: -\n", DEC_OPEN,
     "DECISION", ["slice=P0", "NOTE next in queue after the DECISION: slice P1"], []),
]


def run(args):
    r = subprocess.run([sys.executable, TM] + args, cwd=ROOT, capture_output=True, text=True)
    return r.returncode, r.stdout


def main():
    fails = []
    with tempfile.TemporaryDirectory() as td:
        for name, body, dec, want_mode, needles, forbid in CASES:
            p = os.path.join(td, name + ".md")
            open(p, "w").write("# queue\n\n" + HEAD + body + dec + PARK)
            rc, out = run(["--queue", p])
            ok = (rc == 0 and ("MODE=%s " % want_mode) in out
                  and all(n in out for n in needles)
                  and not any(f in out for f in forbid))
            print("%s %s -> %s" % ("ok  " if ok else "BAD ", name, out.splitlines()[0][:110]))
            if not ok:
                fails.append(name)
    # the SHIPPED queue: its actual head (s348: P17 READY -> BUILD the next rung B58) must parse
    # cleanly and name the head slice and the rung derived from merged history
    rc, out = run([])
    lines = out.splitlines()
    ok = (rc == 0 and lines
          and re.match(r"^MODE=BUILD analyse_since_build=\d+ last_build=B\d+ next_rung=B58 slice=P17 ", lines[0])
          and lines[0].count("slice=") == 1 and lines[0].count("next_rung=") == 1
          and out.count("MODE=") == 1
          and "attack-resolution law" not in out
          and "QUEUE-ERROR" not in out and "HISTORY-ERROR" not in out
          and "next_rung=B?" not in out)
    print("%s real-queue -> %s" % ("ok  " if ok else "BAD ", lines[0][:110] if lines else "<no output>"))
    if not ok:
        fails.append("real-queue")
    total = len(CASES) + 1
    print("TEST %s (%d/%d)" % ("PASS" if not fails else "FAIL: " + ",".join(fails),
                               total - len(fails), total))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())

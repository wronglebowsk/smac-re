#!/usr/bin/env python3
"""test_track_mode.py — the operating-model-v2 contract of scripts/track_mode.py.

Pins: head READY -> BUILD with next_rung from merged history; head BLOCKED -> ANALYSE with the
exact question; DONE slices skipped; empty queue -> ANALYSE + add-a-slice; decision lines noted
separately; wrong field count reported (not crashed); rc always 0.

    python3 scripts/test_track_mode.py
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TM = os.path.join(ROOT, "scripts", "track_mode.py")
HEAD = "## QUEUE\n\n"
DEC = "\n## DECISION (note)\n\nP0 | DECISION | READY | adopt-vs-build | accept: doc | blocked_on: -\n"
PARK = "\n## PARKED\n\n- some parked thing\n"

CASES = [
    ("ready", "P1 | B41 | READY | slice one | accept: x | blocked_on: -\n", "BUILD", ["slice=P1", "next_rung=B"]),
    ("blocked", "P1 | B41 | BLOCKED | slice one | accept: x | blocked_on: how does X tick\n",
     "ANALYSE", ['question="how does X tick"']),
    ("skip-done", "P1 | B41 | DONE | old slice | accept: x | blocked_on: -\n"
                  "P2 | B42 | READY | slice two | accept: y | blocked_on: -\n", "BUILD", ["slice=P2"]),
    ("empty", "", "ANALYSE", ["slice=none"]),
    ("bad-fields", "P1 | B41 | READY | too few fields\n", "ANALYSE", ["QUEUE-ERROR"]),
]


def main():
    fails = []
    with tempfile.TemporaryDirectory() as td:
        for name, body, want_mode, needles in CASES:
            p = os.path.join(td, name + ".md")
            open(p, "w").write("# queue\n\n" + HEAD + body + DEC + PARK)
            r = subprocess.run([sys.executable, TM, "--queue", p], cwd=ROOT,
                               capture_output=True, text=True)
            out = r.stdout
            ok = (r.returncode == 0 and ("MODE=%s " % want_mode) in out
                  and all(n in out for n in needles))
            if name == "ready" and "NOTE decision:" not in out:
                ok = False
            if name == "bad-fields" and "slice=P1" in out:
                ok = False          # a malformed line must not be read as a slice
            print("%s %s -> %s" % ("ok  " if ok else "BAD ", name, out.splitlines()[0][:110]))
            if not ok:
                fails.append(name)
    print("TEST %s (%d/%d)" % ("PASS" if not fails else "FAIL: " + ",".join(fails),
                               len(CASES) - len(fails), len(CASES)))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())

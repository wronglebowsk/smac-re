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
    # the SHIPPED queue: derive the expected head from SLICE_QUEUE.md itself (first non-DONE slice;
    # BLOCKED -> ANALYSE and the printed question must be the row's blocked_on text; READY -> BUILD with
    # a numeric next_rung=B<n>) and check track_mode agrees token-for-token.
    q = open(os.path.join(ROOT, "SLICE_QUEUE.md"), encoding="utf-8").read()
    head = None
    for ln in q.splitlines():
        mq = re.match(r"^(P\w+) \| ([^|]+) \| (READY|BLOCKED|DONE) \|", ln)
        if mq and mq.group(3) != "DONE":
            bo = ln.split("blocked_on:")[-1].strip() if "blocked_on:" in ln else ""
            head = (mq.group(1), mq.group(3), bo)
            break
    rc, out = run([])
    lines = out.splitlines()
    # track_mode may print a leading NOTE line (queue rung != merged next_rung) before MODE=
    mline = next((l for l in lines if l.startswith("MODE=")), "")
    toks = mline.split() if mline else []
    if head:
        sid, state, bo = head
        want_mode = "ANALYSE" if state == "BLOCKED" else "BUILD"
        ok = (rc == 0 and toks
              and toks[0] == "MODE=%s" % want_mode
              and ("slice=%s" % sid) in toks
              and any(re.match(r"^next_rung=B\d+$", x) for x in toks)
              and sum(x.startswith("slice=") for x in toks) == 1
              and sum(x.startswith("next_rung=") for x in toks) == 1
              and out.count("MODE=") == 1
              and "QUEUE-ERROR" not in out and "HISTORY-ERROR" not in out
              and "next_rung=B?" not in out)
        if ok and state == "BLOCKED":
            ok = bool(bo) and ('question="%s' % bo[:60]) in mline
        if ok and state == "READY":
            ok = "next_rung=B" in mline and 'question="' not in mline
    else:
        ok = (rc == 0 and toks and toks[0] == "MODE=ANALYSE"
              and "slice=none" in toks and out.count("MODE=") == 1)
    print("%s real-queue (head %s) -> %s" % ("ok  " if ok else "BAD ",
          ("%s/%s" % (head[0], head[1])) if head else "none", lines[0][:110] if lines else "<no output>"))
    if not ok:
        fails.append("real-queue")
    total = len(CASES) + 1
    print("TEST %s (%d/%d)" % ("PASS" if not fails else "FAIL: " + ",".join(fails),
                               total - len(fails), total))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())

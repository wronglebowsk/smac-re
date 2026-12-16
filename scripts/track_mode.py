#!/usr/bin/env python3
"""track_mode.py — the pick verdict for the unattended loop (operating model v2, s345).

`docs/OPERATING-MODEL.md` made SLICE_QUEUE.md the single pick source and BUILD the default
every fire. This script reads the queue and prints ONE actionable line:

    MODE=BUILD analyse_since_build=0 last_build=B40 next_rung=B41 slice=P1 — this fire BUILDS slice P1 (author the rung in BUILD_SPINE.md)
    MODE=ANALYSE analyse_since_build=2 last_build=B40 next_rung=B41 slice=P2 — this fire ANALYSES: question="…" (only that question; then set the slice READY)

Rules:
  * queue order; the HEAD is the first slice, in file order, whose state is not DONE;
  * head READY   -> MODE=BUILD      (rung = highest merged B<n> + 1)
  * head BLOCKED -> MODE=ANALYSE    (question = the slice's blocked_on field)
  * queue empty  -> MODE=ANALYSE    (no slice to build — add one to SLICE_QUEUE.md first)
  * a `## DECISION` section is reported as a NOTE line (not a rung);
  * a line with a different field count is reported on stdout (never a crash: exit code is
    ALWAYS 0 so a fire cannot read a cadence reading as a failure).

Why `next_rung` still comes from merged history: a state file can drift or be dropped by a
sibling's checkout, while `git log` on origin/main cannot. The queue decides WHAT to build;
git decides the rung NUMBER.

Subject conventions this script depends on:
  * build commits   -> subject starts with  B<n>       (B0, B1, B2, ... B40)
  * analyse commits -> subject starts with  M<n>       (M217, M222-M226, ...)
  * squash-merge suffixes such as " (#168)" are ignored.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_QUEUE = os.path.join(ROOT, "SLICE_QUEUE.md")
BUILD_RE = re.compile(r"^B(\d+)\b")
ANALYSE_RE = re.compile(r"^M(\d+)\b")
STATES = ("READY", "BLOCKED", "DONE")


def git_subjects(base, limit=400):
    """[(short_sha, subject)] newest first, following `base`."""
    out = subprocess.run(["git", "log", "--format=%h\t%s", f"-{limit}", base],
                         capture_output=True, text=True, check=True).stdout
    rows = []
    for line in out.splitlines():
        if "\t" in line:
            sha, subj = line.split("\t", 1)
            rows.append((sha.strip(), subj.strip()))
    return rows


def historical(base):
    """(next_rung, last_build, analyse_since_build, error) from merged history only."""
    try:
        rows = git_subjects(base)
    except subprocess.CalledProcessError:
        try:
            rows = git_subjects("HEAD")
        except subprocess.CalledProcessError:
            return "B1", "none", 0, "git unreadable"
    highest, last_build, analyse_since = -1, None, 0
    for _sha, subj in rows:
        m = BUILD_RE.match(subj)
        if m:
            highest = max(highest, int(m.group(1)))
            if last_build is None:
                last_build = f"B{int(m.group(1))}"
            continue
        if last_build is None and ANALYSE_RE.match(subj):
            analyse_since += 1
    return f"B{highest + 1}", last_build or "none", analyse_since, None


def parse_queue(path):
    """([slices], [decision lines], [errors]).

    A slice is every pipe line inside `## QUEUE` with 6 fields
    `id | rung | state | title | accept | blocked_on`; a DECISION line is a pipe line inside
    `## DECISION`; every other section (`## PARKED`, preamble) is ignored.
    """
    slices, decisions, errors = [], [], []
    if not os.path.exists(path):
        return slices, decisions, ["queue file missing: %s" % path]
    section = None
    for n, raw in enumerate(open(path, encoding="utf-8"), 1):
        ln = raw.rstrip("\n")
        if ln.startswith("## "):
            h = ln[3:].strip().upper()
            section = "QUEUE" if h.startswith("QUEUE") else "DECISION" if h.startswith("DECISION") else None
            continue
        if section is None or "|" not in ln or ln.lstrip().startswith("#"):
            continue
        fields = [f.strip() for f in ln.split("|")]
        if section == "DECISION":
            decisions.append(ln.strip())
            continue
        if len(fields) != 6:
            errors.append("line %d: %d fields (want 6): %s" % (n, len(fields), ln[:60]))
            continue
        sid, rung, state, title, accept, blocked = fields
        blocked = re.sub(r"^blocked_on:\s*", "", blocked).strip()
        state = state.upper()
        if state not in STATES:
            errors.append("line %d: unknown state %r for %s" % (n, state, sid))
            continue
        slices.append({"id": sid, "rung": rung, "state": state, "title": title,
                       "accept": accept, "blocked_on": blocked})
    return slices, decisions, errors


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--queue", default=DEFAULT_QUEUE)
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args(argv)

    next_rung, last_build, analyse_since, _giterr = historical(a.base)
    slices, decisions, errors = parse_queue(a.queue)
    head = next((s for s in slices if s["state"] != "DONE"), None)

    if errors:
        print("QUEUE-ERROR %s" % "; ".join(errors))
    if head is None:
        print(f"MODE=ANALYSE analyse_since_build={analyse_since} last_build={last_build} next_rung={next_rung} "
              f"slice=none — queue empty or all DONE: add a slice to SLICE_QUEUE.md first (operating model v2)")
    elif head["state"] == "BLOCKED":
        q = head["blocked_on"] if head["blocked_on"] not in ("", "-") else "UNSPECIFIED (set blocked_on)"
        print(f'MODE=ANALYSE analyse_since_build={analyse_since} last_build={last_build} next_rung={next_rung} '
              f'slice={head["id"]} — this fire ANALYSES: question="{q}" (only that question; then set the slice READY)')
    else:
        if head["rung"] and head["rung"] != next_rung:
            print(f"NOTE queue rung {head['rung']} != merged next_rung {next_rung} for {head['id']} — "
                  f"use {next_rung} for the commit/PR id")
        print(f"MODE=BUILD analyse_since_build={analyse_since} last_build={last_build} next_rung={next_rung} "
              f"slice={head['id']} — this fire BUILDS slice {head['id']} ({head['title'][:60]}) — "
              f"author the rung in BUILD_SPINE.md BEFORE probing")
    for d in decisions:
        print("NOTE decision: %s" % d[:200])
    if a.verbose:
        for s in slices:
            print("  slice %s %s rung=%s %s" % (s["id"], s["state"], s["rung"], s["title"][:60]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

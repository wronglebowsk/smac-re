#!/usr/bin/env python3
"""track_mode.py — the pick verdict for the unattended loop (operating model v2, s345).

`docs/OPERATING-MODEL.md` made SLICE_QUEUE.md the single pick source, BUILD the default every
fire, and a pending DECISION block the head. This script reads the queue and prints ONE
actionable line:

    MODE=DECISION ... slice=P0 — this fire executes the DECISION (docs/ADOPT-VS-BUILD.md), sets it DONE, then re-run track_mode
    MODE=BUILD    ... next_rung=B41 slice=P1 — this fire BUILDS slice P1 (author the rung in BUILD_SPINE.md)
    MODE=ANALYSE  ... slice=P2 — this fire ANALYSES: question="…" (only that question; then set the slice READY)
    MODE=ERROR    ... slice=unknown — the queue is malformed; fix SLICE_QUEUE.md (no work is picked)
    MODE=ANALYSE  ... slice=none — queue empty or all DONE: add a slice to SLICE_QUEUE.md first

Order of precedence:
  1. a malformed queue line -> MODE=ERROR (a malformed head must never be silently skipped);
  2. a pending `## DECISION` line (state != DONE) -> MODE=DECISION for the first of them;
  3. the HEAD slice = first slice in `## QUEUE` order whose state is not DONE:
       READY   -> MODE=BUILD   (rung = highest merged B<n> + 1)
       BLOCKED -> MODE=ANALYSE (question = the slice's blocked_on field)
     no slice -> MODE=ANALYSE (queue empty: add a slice first).

`next_rung` comes from the FULL merged history on the base ref (never a recent window: a capped
scan that misses every B<n> commit would silently print B0). If no B<n> subject exists at all the
verdict prints `HISTORY-ERROR` and `next_rung=B?` — it never invents a number.
`git log` failures (missing git, unreadable ref, linked worktree) are caught and produce the
readable fallback; exit code is ALWAYS 0 so a fire cannot mistake a verdict for a failure.

Subject conventions this script depends on:
  * build commits   -> subject starts with  B<n>       (B0, B1, B2, ... B40)
  * analyse commits -> subject starts with  M<n>       (M217, M222-M226, ...)
  * squash-merge suffixes such as " (#168)" are ignored; any other subject is ignored.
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


def git_subjects(base):
    """[(short_sha, subject)] newest first, the FULL history reachable from `base`."""
    out = subprocess.run(["git", "log", "--format=%h\t%s", base],
                         capture_output=True, text=True, check=True).stdout
    rows = []
    for line in out.splitlines():
        if "\t" in line:
            sha, subj = line.split("\t", 1)
            rows.append((sha.strip(), subj.strip()))
    return rows


def historical(base):
    """(next_rung, last_build, analyse_since_build, errors) from the full merged history."""
    errors = []
    try:
        rows = git_subjects(base)
    except (subprocess.SubprocessError, OSError):
        try:
            rows = git_subjects("HEAD")
            errors.append("git could not read %s; scanned HEAD instead" % base)
        except (subprocess.SubprocessError, OSError):
            return "B1", "none", 0, ["git unreadable — treat as ANALYSE / no work picked"]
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
    if highest < 0:
        errors.append("HISTORY-ERROR: no B<n> commit found in history — rung unknown")
        return "B?", last_build or "none", analyse_since, errors
    return f"B{highest + 1}", last_build or "none", analyse_since, errors


def parse_queue(path):
    """([slices], [decisions], [errors]).

    A slice is every pipe line inside `## QUEUE` with 6 fields
    `id | rung | state | title | accept | blocked_on`; a decision is a pipe line inside
    `## DECISION` (same 6 fields; state DONE removes it from the head); every other section
    (`## PARKED`, preamble) is ignored. Any malformed pipe line in QUEUE/DECISION is an error -
    the caller must NOT pick a slice from a queue it could not fully parse.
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
        if len(fields) != 6:
            errors.append("line %d: %d fields (want 6): %s" % (n, len(fields), ln[:60]))
            continue
        sid, rung, state, title, accept, blocked = fields
        blocked = re.sub(r"^blocked_on:\s*", "", blocked).strip()
        state = state.upper()
        if state not in STATES:
            errors.append("line %d: unknown state %r for %s" % (n, state, sid))
            continue
        row = {"id": sid, "rung": rung, "state": state, "title": title,
               "accept": accept, "blocked_on": blocked}
        (decisions if section == "DECISION" else slices).append(row)
    return slices, decisions, errors


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--queue", default=DEFAULT_QUEUE)
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args(argv)

    next_rung, last_build, analyse_since, herr = historical(a.base)
    slices, decisions, errors = parse_queue(a.queue)
    head = next((s for s in slices if s["state"] != "DONE"), None)
    pending_dec = [d for d in decisions if d["state"] != "DONE"]
    tag = f"analyse_since_build={analyse_since} last_build={last_build} next_rung={next_rung}"

    if errors:
        for e in errors:
            print("QUEUE-ERROR %s" % e)
        print(f"MODE=ERROR {tag} slice=unknown — SLICE_QUEUE.md did not parse cleanly; "
              f"no work is picked until it is fixed")
        return 0
    for e in herr:
        print(e)

    if pending_dec:
        d = pending_dec[0]
        print(f"MODE=DECISION {tag} slice={d['id']} — this fire executes the DECISION "
              f"({d['title'][:70]}) per docs/ADOPT-VS-BUILD.md, sets {d['id']} DONE, then re-runs track_mode")
    elif head is None:
        print(f"MODE=ANALYSE {tag} slice=none — queue empty or all DONE: add a slice to "
              f"SLICE_QUEUE.md first (operating model v2)")
    elif head["state"] == "BLOCKED":
        q = head["blocked_on"] if head["blocked_on"] not in ("", "-") else "UNSPECIFIED (set blocked_on)"
        print(f'MODE=ANALYSE {tag} slice={head["id"]} — this fire ANALYSES: question="{q}" '
              f'(only that question; then set the slice READY)')
    else:
        if head["rung"] and head["rung"] != next_rung:
            print(f"NOTE queue rung {head['rung']} != merged next_rung {next_rung} for {head['id']} — "
                  f"use {next_rung} for the commit/PR id")
        print(f"MODE=BUILD {tag} slice={head['id']} — this fire BUILDS slice {head['id']} "
              f"({head['title'][:60]}) — author the rung in BUILD_SPINE.md BEFORE probing")
    if pending_dec and head is not None:
        print("NOTE next in queue after the DECISION: slice %s (%s)" % (head["id"], head["state"]))
    if a.verbose:
        for s in slices:
            print("  slice %s %s rung=%s %s" % (s["id"], s["state"], s["rung"], s["title"][:60]))
        for d in decisions:
            print("  decision %s %s %s" % (d["id"], d["state"], d["title"][:60]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

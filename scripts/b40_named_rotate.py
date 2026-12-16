#!/usr/bin/env python3
"""b40_named_rotate.py - move NAMED.md's settled `## B31` block VERBATIM into
`docs/named-archive-b40-b31-rows.md` and leave a one-line-per-claim stub in NAMED.

B40 must add a block and NAMED.md is near its 250,000 B FAIL.  B31 (`sim/facoracle.py`) is a
settled BUILD rung (superseded by B32-B39); its numbers survive in `evidence/b31_facoracle.txt`
and `evidence/b31_mutate.txt`, which stay put.  The rotated text is byte-for-byte what NAMED
carried; the stub repeats every claim with its gate/mutant and cites, so a grep of NAMED still
lands on a path:line.

    python3 scripts/b40_named_rotate.py            # rotate (idempotent if already done)
    python3 scripts/b40_named_rotate.py --verify   # sha1 byte-exactness + claim tokens
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b40-b31-rows.md")
HEAD = "## B31 (s324 BUILD, zero box)"
TAG = "B31"
HEADER = ("# NAMED.md `## B31` - ROTATED VERBATIM (byte-exact) by scripts/b40_named_rotate.py "
          "(s344, B40)\n\n")


def sha1(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


def block(text, head=HEAD):
    lines = text.splitlines(keepends=True)
    start = next(i for i, ln in enumerate(lines) if ln.startswith(head))
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    return "".join(lines[start:end])


def make_stub(body, digest):
    rows = []
    for ln in body.splitlines():
        if ln.startswith("| ") and not ln.startswith("| claim") and not ln.startswith("|---"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if len(cells) >= 3:
                rows.append("- %s - %s - %s" % (cells[0], cells[1], cells[2]))
    out = ["## B31 (s324 BUILD, zero box) - ROTATED VERBATIM to `docs/named-archive-b40-b31-rows.md` "
           "(sha1 `%s`): the game's own 10-boundary run is the COMPLETION ORACLE "
           "(`sim/facoracle.py`; spine §B31). One line per claim, same cites:" % digest, ""]
    out += rows
    out.append("- ACCEPT `python3 -u -m sim.facoracle` -> `PASS B31: 16/16 gates` "
               "(`evidence/b31_facoracle.txt:63`); harness `python3 -u scripts/b31_mutate.py` -> "
               "`PASS HARNESS B31: 12/12` (`evidence/b31_mutate.txt:14`) - V")
    out.append("")
    out.append("")
    return "\n".join(out)


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args(argv)
    named = open(NAMED, encoding="utf-8").read()

    if args.verify:
        arch = open(ARCHIVE, encoding="utf-8").read()
        m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (TAG, TAG), arch, re.S)
        if not m:
            print("FAIL: archive has no %s sentinel pair" % TAG)
            return 1
        body = m.group(1)
        stub = block(named)
        ms = re.search(r"sha1 `([0-9a-f]{40})`", stub)
        ok = bool(ms) and sha1(body) == ms.group(1)
        print("%s: archived %d B sha1 %s == stub sha1 %s -> %s"
              % (TAG, len(body.encode()), sha1(body), ms.group(1) if ms else None, ok))
        for tok in re.findall(r"`([^`]*(?:evidence|NAMED|scripts)[^`]*)`", stub):
            if tok not in arch:
                print("FAIL: stub token %r not in archive" % tok)
                ok = False
        # row coverage: every archived table row's claim text is in the stub, and the stub's
        # claim-line count is rows + the instrument line - no row dropped, none invented
        rows = [ln for ln in body.splitlines()
                if ln.startswith("| ") and not ln.startswith("| claim") and not ln.startswith("|---")]
        claims = [ln for ln in stub.splitlines() if ln.startswith("- ")]
        missing = [r for r in rows if r.strip("|").split("|")[0].strip() not in stub]
        cov = (not missing) and len(claims) == len(rows) + 1
        print("%s rows: archived %d, stub claim lines %d (rows+1=%d), missing %d -> %s"
              % (TAG, len(rows), len(claims), len(rows) + 1, len(missing), cov))
        ok = ok and cov
        print("VERIFY %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1

    if os.path.exists(ARCHIVE) and (HEAD not in named or "ROTATED VERBATIM to `docs/named-archive-b40-b31-rows.md`" in named):
        print("already rotated; nothing to do (run --verify)")
        return 0
    body = block(named).rstrip("\n") + "\n"
    digest = sha1(body)
    stub = make_stub(body, digest)
    open(ARCHIVE, "w", encoding="utf-8").write(
        HEADER + "~~~%s\n" % TAG + body + "~~~%s\n" % TAG)
    new_named = named.replace(block(named), stub, 1)
    open(NAMED, "w", encoding="utf-8").write(new_named)
    print("rotated %s: %d B -> %d B stub, sha1 %s" % (TAG, len(body.encode()),
                                                      len(stub.encode()), digest))
    print("NAMED.md %d B (was %d B)" % (len(new_named.encode()), len(named.encode())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

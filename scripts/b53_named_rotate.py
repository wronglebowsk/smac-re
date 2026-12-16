#!/usr/bin/env python3
"""b53_named_rotate.py - move NAMED.md's settled `## B45` block VERBATIM into
`docs/named-archive-b53-b45-rows.md` and leave a one-line-per-claim stub in NAMED.

B53 closes with NAMED.md at 247,224 B (headroom 2,776 B < 3 KB): B45 (`sim.play` golden-trace
parity, s346) is a settled FULL block and not footing-cited.  The rotated text is byte-for-byte
what NAMED carried; the stub keeps one line per claim plus every path token the block carried.

    python3 scripts/b53_named_rotate.py            # rotate (idempotent)
    python3 scripts/b53_named_rotate.py --verify   # sha1 byte-exactness + claim tokens
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b53-b45-rows.md")
TAG = "B45"
HEAD = "## B45 "
HEADER = ("# NAMED.md `## B45` - ROTATED VERBATIM (byte-exact) by scripts/b53_named_rotate.py "
          "(s347, B53)\n\n")
PATH_RE = re.compile(r"(?:evidence|scripts|sim)/[A-Za-z0-9_./-]+(?:[:0-9,-]+)?")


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
                rows.append("- %s [%s]" % (cells[0][:130], cells[-1][:40]))
    have = set(PATH_RE.findall("\n".join(rows)))
    toks = []
    for t in PATH_RE.findall(body):
        if t not in toks and t not in have:
            toks.append(t)
    out = ["## %s - ROTATED VERBATIM to `docs/named-archive-b53-b45-rows.md` (sha1 `%s`, %d B): "
           "sim.play golden-trace parity + SLICE SCORE (s346 slice P5). One line per archived "
           "claim:" % (TAG, digest, len(body.encode()))]
    out += rows
    if toks:
        out.append("- path tokens: " + " ".join("`%s`" % t for t in toks))
    out += ["", ""]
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
        missing = [t for t in set(PATH_RE.findall(body)) if t not in stub]
        print("path tokens missing from stub: %s" % missing)
        return 0 if ok and not missing else 1

    if "## %s - ROTATED VERBATIM to `docs/named-archive-b53-b45-rows.md`" % TAG in named:
        print("already rotated (idempotent)")
        return 0
    body = block(named)
    digest = sha1(body)
    with open(ARCHIVE, "w", encoding="utf-8") as fh:
        fh.write(HEADER + "~~~%s\n%s~~~%s\n" % (TAG, body, TAG))
    stub = make_stub(body, digest)
    named2 = named.replace(body, stub, 1)
    with open(NAMED, "w", encoding="utf-8") as fh:
        fh.write(named2)
    print("rotated %s (%d B, sha1 %s) -> %s; NAMED %d -> %d B"
          % (TAG, len(body.encode()), digest, os.path.relpath(ARCHIVE, ROOT),
             len(named.encode()), len(named2.encode())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""b53_named_rotate4.py - rotate settled FULL NAMED block B44 VERBATIM into
`docs/named-archive-b53-b44-rows.md` for B53 block headroom after the second merge.

    python3 scripts/b53_named_rotate4.py            # rotate (idempotent)
    python3 scripts/b53_named_rotate4.py --verify   # sha1 byte-exactness + token coverage
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b53-b44-rows.md")
TAG = "B44"
HEADER = ("# NAMED.md block B44 - ROTATED VERBATIM (byte-exact) by "
          "scripts/b53_named_rotate4.py (s347, B53 merge headroom)\n\n")
PATH_RE = re.compile(r"(?:evidence|scripts|sim)/[A-Za-z0-9_./-]+(?:[:0-9,-]+)?")


def sha1(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


def find_block(text, tag):
    lines = text.splitlines(keepends=True)
    start = next((i for i, ln in enumerate(lines) if ln.startswith("## " + tag + " ")), None)
    if start is None:
        return None, None
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    return start, "".join(lines[start:end])


def make_stub(tag, body, digest):
    head = re.sub(r"\s+", " ", body.splitlines()[0][3 + len(tag):].strip())[:100]
    rows = []
    for ln in body.splitlines()[1:]:
        if ln.startswith("| ") and not ln.startswith("| claim") and not ln.startswith("|---"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if len(cells) >= 3:
                rows.append("- %s [%s]" % (cells[0][:130], cells[-1][:40]))
    have = set(PATH_RE.findall("\n".join(rows)))
    toks = []
    for t in PATH_RE.findall(body):
        if t not in toks and t not in have:
            toks.append(t)
    out = ["## %s - ROTATED VERBATIM to `docs/named-archive-b53-b44-rows.md` (sha1 `%s`, %d B): %s. One line per archived claim:"
           % (tag, digest, len(body.encode()), head)]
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
        _s, stub = find_block(named, TAG)
        ms = re.search(r"sha1 `([0-9a-f]{40})`", stub or "")
        ok = bool(ms) and sha1(body) == ms.group(1)
        missing = [t for t in set(PATH_RE.findall(body)) if stub is None or t not in stub]
        print("%s: archived %d B sha1 %s == stub sha1 %s -> %s; tokens missing %s"
              % (TAG, len(body.encode()), sha1(body), ms.group(1) if ms else None, ok, missing))
        return 0 if ok and not missing else 1
    if re.search(r"## %s - ROTATED VERBATIM to `docs/named-archive-b53-b44-rows.md`" % TAG, named):
        print("already rotated (idempotent)")
        return 0
    _s, body = find_block(named, TAG)
    if body is None:
        print("FAIL: block %s not found" % TAG)
        return 1
    with open(ARCHIVE, "w", encoding="utf-8") as fh:
        fh.write(HEADER + "~~~%s\n%s~~~%s\n" % (TAG, body, TAG))
    named2 = named.replace(body, make_stub(TAG, body, sha1(body)), 1)
    with open(NAMED, "w", encoding="utf-8") as fh:
        fh.write(named2)
    print("rotated %s -> %s; NAMED now %d B" % (TAG, os.path.relpath(ARCHIVE, ROOT),
                                                len(named2.encode())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

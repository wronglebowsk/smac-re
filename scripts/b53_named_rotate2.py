#!/usr/bin/env python3
"""b53_named_rotate2.py - rotate settled FULL NAMED blocks B51 and B49 VERBATIM into
`docs/named-archive-b53-s347-rows.md` to make room for B53 after the origin/main merge
(NAMED 249,605 B, only 395 B free before the B53 block).

Both blocks are settled s346 rungs, not stubs and not footing-cited.  The rotated text is
byte-for-byte what NAMED carried; the stub keeps one line per claim plus every path token.

    python3 scripts/b53_named_rotate2.py            # rotate (idempotent)
    python3 scripts/b53_named_rotate2.py --verify   # sha1 byte-exactness + token coverage
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b53-s347-rows.md")
TAGS = ["B51", "B49"]
HEADER = ("# NAMED.md blocks B51, B49 - ROTATED VERBATIM (byte-exact) by "
          "scripts/b53_named_rotate2.py (s347, B53 merge headroom)\n\n")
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
    out = ["## %s - ROTATED VERBATIM to `docs/named-archive-b53-s347-rows.md` (sha1 `%s`, %d B): %s. One line per archived claim:"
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
        ok_all = True
        for tag in TAGS:
            m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (tag, tag), arch, re.S)
            if not m:
                print("FAIL: archive has no %s sentinel pair" % tag)
                return 1
            body = m.group(1)
            _s, stub = find_block(named, tag)
            ms = re.search(r"sha1 `([0-9a-f]{40})`", stub or "")
            ok = bool(ms) and sha1(body) == ms.group(1)
            missing = [t for t in set(PATH_RE.findall(body)) if stub is None or t not in stub]
            print("%s: archived %d B sha1 %s == stub sha1 %s -> %s; tokens missing %s"
                  % (tag, len(body.encode()), sha1(body), ms.group(1) if ms else None, ok,
                     missing))
            ok_all = ok_all and ok and not missing
        return 0 if ok_all else 1

    if all(re.search(r"## %s - ROTATED VERBATIM to `docs/named-archive-b53-s347-rows.md`" % t,
                     named) for t in TAGS):
        print("already rotated (idempotent)")
        return 0
    arch_parts = [HEADER]
    for tag in TAGS:
        _s, body = find_block(named, tag)
        if body is None:
            print("FAIL: block %s not found" % tag)
            return 1
        arch_parts.append("~~~%s\n%s~~~%s\n" % (tag, body, tag))
        named = named.replace(body, make_stub(tag, body, sha1(body)), 1)
    with open(ARCHIVE, "w", encoding="utf-8") as fh:
        fh.write("".join(arch_parts))
    with open(NAMED, "w", encoding="utf-8") as fh:
        fh.write(named)
    print("rotated %s -> %s; NAMED now %d B" % (",".join(TAGS), os.path.relpath(ARCHIVE, ROOT),
                                                len(named.encode())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

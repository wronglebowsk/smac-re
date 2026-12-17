#!/usr/bin/env python3
"""b120_named_rotate.py - rotate NAMED.md settled full blocks VERBATIM to an archive.

NAMED.md sits at 249,984/250,000 B; B120 needs room for its own block, so three
settled full blocks (not stubs, not footing-cited rows B39/B34/B35/M327/M310/
M368/M354) are moved BYTE-FOR-BYTE (including trailing blank lines) into
docs/named-archive-b120-b113-b115-b111-rows.md between ~~~<tag> sentinels and
replaced by one-line-per-claim stubs keeping every evidence/scripts/sim/docs
path token.  TAGS: B113 (842 B), B115 (704 B), B111 (818 B).

  python3 scripts/b120_named_rotate.py            # rotate (idempotent)
  python3 scripts/b120_named_rotate.py --verify   # sha1 + bidirectional tokens
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b120-b113-b115-b111-rows.md")
ARCHIVE_REL = "docs/named-archive-b120-b113-b115-b111-rows.md"
TAGS = ["B113", "B115", "B111"]
HEADER = ("# NAMED.md blocks B113, B115, B111 - ROTATED VERBATIM (byte-exact) by "
          "scripts/b120_named_rotate.py (s358 B120 merge headroom)\n\n")
PATH_RE = re.compile(r"(?:evidence|scripts|sim|docs)/[A-Za-z0-9_./-]+(?:[:0-9,-]+)?")


def sha1(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


def find_block(text, tag):
    lines = text.splitlines(keepends=True)
    start = None
    for i, ln in enumerate(lines):
        if ln.startswith("## " + tag + " "):
            start = i
            break
    if start is None:
        return None, None
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
               len(lines))
    return "".join(lines[start:end])


def make_stub(tag, body, digest):
    head = re.sub(r"\s+", " ", body.splitlines()[0][3 + len(tag):]).strip()[:140]
    out = ["## %s - ROTATED VERBATIM to `%s` (sha1 `%s`, %d B): %s. One line per archived claim:"
           % (tag, ARCHIVE_REL, digest, len(body.encode()), head)]
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if l.startswith("| ") and not l.startswith("| claim") and not l.startswith("|---"):
            cells = [c.strip() for c in l.strip("|").split("|")]
            claim = cells[0][:130] if cells else ""
            conf = cells[-1][:16] if len(cells) >= 3 else ""
            if claim:
                out.append("- " + claim + ((" [" + conf + "]") if conf else ""))
    have = set(PATH_RE.findall("\n".join(out)))
    extra = [t for t in dict.fromkeys(PATH_RE.findall(body)) if t not in have]
    if extra:
        out.append("- path tokens: " + " ".join("`%s`" % t for t in extra))
    out += ["", ""]
    return "\n".join(out)


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    a = ap.parse_args(argv)
    named = open(NAMED, encoding="utf-8").read()
    if a.verify:
        arch = open(ARCHIVE, encoding="utf-8").read()
        ok = True
        for tag in TAGS:
            m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (tag, tag), arch, re.S)
            stub = find_block(named, tag)
            if not m or stub is None:
                print("FAIL: missing archive sentinel or NAMED block for %s" % tag)
                ok = False
                continue
            body = m.group(1)
            ms = re.search(r"sha1 `([0-9a-f]{40})`", stub)
            same = bool(ms and ms.group(1) == sha1(body)) and "ROTATED VERBATIM" in stub
            bt, st = set(PATH_RE.findall(body)), set(PATH_RE.findall(stub))
            bidir = bt <= st
            print("%s %s sha1 %s stub %s tokens block %d stub %d coverage %s"
                  % ("ok  " if same and bidir else "FAIL", tag, sha1(body),
                     same, len(bt), len(st), bidir))
            ok = ok and same and bidir
        print("VERIFY %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1
    bodies = {}
    placeholders = []
    for tag in TAGS:
        body = find_block(named, tag)
        if body is None:
            print("already rotated / absent: %s" % tag)
            continue
        if "ROTATED VERBATIM" in body.splitlines()[0]:
            print("already a stub: %s" % tag)
            continue
        bodies[tag] = body
        sb = make_stub(tag, body, sha1(body))
        placeholders.append((tag, body, sb))
        print("rotate %s %d B -> stub %d B" % (tag, len(body.encode()), len(sb.encode())))
    if not bodies:
        return 0
    with open(ARCHIVE, "w", encoding="utf-8") as fh:
        fh.write(HEADER)
        for tag in TAGS:
            if tag in bodies:
                fh.write("~~~%s\n" % tag)
                fh.write(bodies[tag])
                fh.write("~~~%s\n" % tag)
    new = named
    for tag, body, sb in placeholders:
        new = new.replace(body, sb, 1)
    with open(NAMED, "w", encoding="utf-8") as fh:
        fh.write(new)
    print("NAMED %d -> %d B" % (len(named.encode()), len(new.encode())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

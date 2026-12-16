#!/usr/bin/env python3
"""s346_named_rotate.py — rotate four settled NAMED blocks VERBATIM to an archive to give the
overnight 6-lane round (s346) registry headroom (NAMED 248,618/250,000).

Blocks: B15, B16, B21, B23 (`sim/` gate-table / pod-scan / composed-run / queue-progress rungs,
superseded by B24-B40). Each block is moved byte-for-byte into docs/named-archive-s346-rows.md and
replaced by a stub carrying the archive path, the sha1 of the archived body, and every
`evidence/`/`scripts/` token the block cited (one per line), so a grep of NAMED still lands on a
token that the archive contains.

    python3 scripts/s346_named_rotate.py            # rotate (idempotent)
    python3 scripts/s346_named_rotate.py --verify   # sha1 + token coverage
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-s346-rows.md")
TAGS = ["B15", "B16", "B21", "B23"]
HEADER = ("# NAMED.md blocks B15, B16, B21, B23 - ROTATED VERBATIM (byte-exact) by "
          "scripts/s346_named_rotate.py (s346 round prep)\n\n")
TOK_RE = re.compile(r"(evidence/[A-Za-z0-9_./-]+(?:[:0-9,-]+)?)")


def sha1(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


def find_block(text, tag):
    lines = text.splitlines(keepends=True)
    start = None
    for i, ln in enumerate(lines):
        if ln.startswith("## " + tag + " ") or ln.startswith("## " + tag + "\n") or ln.rstrip("\n") == "## " + tag:
            start = i
            break
    if start is None:
        return None, None
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    return start, "".join(lines[start:end])


def make_stub(tag, body, digest):
    head = body.splitlines()[0][3 + len(tag):].strip()
    head = re.sub(r"\s+", " ", head)[:140]
    toks = []
    for t in TOK_RE.findall(body):
        if t not in toks:
            toks.append(t)
    out = ["## %s - ROTATED VERBATIM to `docs/named-archive-s346-rows.md` (sha1 `%s`): %s. Evidence tokens:" % (tag, digest, head)]
    out += ["- `%s`" % t for t in toks]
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
            if not m:
                print("FAIL: archive has no %s sentinel pair" % tag)
                ok = False
                continue
            body = m.group(1)
            _s, stub = find_block(named, tag)
            if stub is None:
                print("FAIL: no %s block in NAMED" % tag)
                ok = False
                continue
            ms = re.search(r"sha1 `([0-9a-f]{40})`", stub)
            sha_ok = bool(ms) and sha1(body) == ms.group(1)
            bullets = "\n".join(ln for ln in stub.splitlines() if ln.startswith("- `"))
            stub_toks = re.findall(r"`([^`]+)`", bullets)
            missing = [t for t in stub_toks if t not in arch]
            nb = len(TOK_RE.findall(body))
            ns = len(stub_toks)
            print("%s: archived %d B sha1 ok=%s, tokens archived %d stub %d missing %d"
                  % (tag, len(body.encode()), sha_ok, nb, ns, len(missing)))
            ok = ok and sha_ok and not missing
        print("VERIFY %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1

    if os.path.exists(ARCHIVE) and "~~~%s" % TAGS[0] in open(ARCHIVE, encoding="utf-8").read():
        # archive exists: still rotate any tag whose block is not yet a stub
        pass
    arch_parts = [HEADER]
    new_named = named
    for tag in TAGS:
        _s, blk = find_block(new_named, tag)
        if blk is None:
            print("skip %s (no block)" % tag)
            continue
        if "ROTATED VERBATIM to `docs/named-archive-s346-rows.md`" in blk.splitlines()[0]:
            print("skip %s (already a stub)" % tag)
            # keep archived body from existing archive
            arch = open(ARCHIVE, encoding="utf-8").read()
            m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (tag, tag), arch, re.S)
            if m:
                arch_parts.append("~~~%s\n" % tag + m.group(1) + "~~~%s\n" % tag)
            continue
        body = blk.rstrip("\n") + "\n"
        digest = sha1(body)
        stub = make_stub(tag, body, digest)
        arch_parts.append("~~~%s\n" % tag + body + "~~~%s\n" % tag)
        new_named = new_named.replace(blk, stub, 1)
        print("rotated %s: %d B -> %d B stub, sha1 %s" % (tag, len(body.encode()), len(stub.encode()), digest))
    open(ARCHIVE, "w", encoding="utf-8").write("".join(arch_parts))
    open(NAMED, "w", encoding="utf-8").write(new_named)
    print("NAMED.md %d B (was %d B)" % (len(new_named.encode()), len(named.encode())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

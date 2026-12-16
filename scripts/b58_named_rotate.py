#!/usr/bin/env python3
"""b58_named_rotate.py - rotate one settled NAMED block VERBATIM to an archive for B58 headroom.

Block: M288 (settled static dialog-dispatch block, 1,646 B, not cited in NEXT_PROMPT/OPERATING-MODEL).
Moved BYTE-FOR-BYTE (trailing blank lines included) into docs/named-archive-b58-m288-rows.md
between ~~~M288 sentinels; sha1 over exactly those bytes. Stub keeps one line per archived claim
plus every path token the block carried.

    python3 scripts/b58_named_rotate.py            # rotate (idempotent)
    python3 scripts/b58_named_rotate.py --verify   # sha1 + bidirectional token coverage
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b58-m288-rows.md")
TAG = "M288"
HEADER = ("# NAMED.md block M288 - ROTATED VERBATIM (byte-exact) by scripts/b58_named_rotate.py "
          "(s348 lane b41, B58 headroom)\n\n")
PATH_RE = re.compile(r"(?:evidence|scripts|sim)/[A-Za-z0-9_./-]+(?:[:0-9,-]+)?")


def sha1(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


def find_block(text, tag):
    lines = text.splitlines(keepends=True)
    start = None
    for i, ln in enumerate(lines):
        if ln.startswith("## " + tag + " ") or ln.rstrip("\n") == "## " + tag or ln.startswith("## " + tag + "\n"):
            start = i
            break
    if start is None:
        return None, None
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    return start, "".join(lines[start:end])


def make_stub(tag, body, digest):
    head = body.splitlines()[0][3 + len(tag):].strip()
    head = re.sub(r"\s+", " ", head)[:140]
    out = ["## %s - ROTATED VERBATIM to `docs/named-archive-b58-m288-rows.md` (sha1 `%s`, %d B): %s. One line per archived claim:"
           % (tag, digest, len(body.encode()), head)]
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if l.startswith("| ") and not l.startswith("| claim") and not l.startswith("|---"):
            cells = [c.strip() for c in l.strip("|").split("|")]
            claim = cells[0][:130] if cells else ""
            conf = cells[-1][:16] if len(cells) >= 3 else ""
            if claim:
                out.append("- " + claim + (" [" + conf + "]" if conf else ""))
        elif l.startswith("- "):
            out.append("- " + l[2:].strip()[:72])
        elif l.startswith("  ") and out and out[-1].startswith("- "):
            pass                            # wrapped bullet continuation
    have = set(PATH_RE.findall("\n".join(out)))
    toks, extra = [], []
    for t in PATH_RE.findall(body):
        if t not in toks:
            toks.append(t)
    extra = [t for t in toks if t not in have]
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
        m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (TAG, TAG), arch, re.S)
        if not m:
            print("FAIL: archive has no %s sentinel pair" % TAG)
            return 1
        body = m.group(1)
        _s, stub = find_block(named, TAG)
        ms = re.search(r"sha1 `([0-9a-f]{40})`", stub or "")
        want = ms.group(1) if ms else None
        got = sha1(body)
        btok, stok = set(PATH_RE.findall(body)), set(PATH_RE.findall(stub or ""))
        lost, invented = sorted(btok - stok), sorted(stok - btok)
        print("%s: archived %d B sha1 computed %s stub %s match=%s tokens body %d stub %d lost %d invented %d"
              % (TAG, len(body.encode()), got, want, got == want, len(btok), len(stok), len(lost), len(invented)))
        if lost:
            print("   LOST:", lost)
        if invented:
            print("   INVENTED:", invented)
        print("VERIFY %s" % ("PASS" if got == want and not lost and not invented else "FAIL"))
        return 0 if (got == want and not lost and not invented) else 1
    if "ROTATED VERBATIM to `docs/named-archive-b58-m288-rows.md`" in named:
        print("already rotated (run --verify)")
        return 0
    _s, blk = find_block(named, TAG)
    if blk is None:
        print("FAIL: no %s block" % TAG)
        return 1
    digest = sha1(blk)
    stub = make_stub(TAG, blk, digest)
    open(ARCHIVE, "w", encoding="utf-8").write(HEADER + "~~~%s\n" % TAG + blk + "~~~%s\n" % TAG)
    new_named = named.replace(blk, stub, 1)
    open(NAMED, "w", encoding="utf-8").write(new_named)
    print("rotated %s: %d B -> %d B stub, sha1 %s" % (TAG, len(blk.encode()), len(stub.encode()), digest))
    print("NAMED.md %d B (was %d B)" % (len(new_named.encode()), len(named.encode())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

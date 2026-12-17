#!/usr/bin/env python3
"""b100_named_rotate.py — rotate settled full NAMED blocks M375, M359, M356
VERBATIM to docs/named-archive-b100-m375-m359-m356-rows.md for B100 merge
headroom (NAMED 250,731/250,000 after merging origin/main B101+B103 blocks).
Pattern: scripts/s346_named_rotate.py / scripts/b103_named_rotate.py.

    python3 scripts/b100_named_rotate.py            # rotate (idempotent)
    python3 scripts/b100_named_rotate.py --verify   # sha1 + bidirectional token coverage
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b100-m375-m359-m356-rows.md")
TAGS = ["M375", "M359", "M356"]
ARCH_REL = "docs/named-archive-b100-m375-m359-m356-rows.md"
HEADER = ("# NAMED.md blocks M375 M359 M356 - ROTATED VERBATIM (byte-exact) by "
          "scripts/b100_named_rotate.py (s355 lane b42, B100 merge headroom)\n\n")
PATH_RE = re.compile(r"(?:evidence|scripts|sim)/[A-Za-z0-9_./-]+(?:[:0-9,-]+)?")


def sha1(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


def find_block(text, tag):
    lines = text.splitlines(keepends=True)
    start = None
    for i, ln in enumerate(lines):
        if ln.startswith("## " + tag + " ") or ln.rstrip("\n") == "## " + tag:
            start = i
            break
    if start is None:
        return None, None
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    return start, "".join(lines[start:end])


def make_stub(tag, body, digest):
    head = body.splitlines()[0][3 + len(tag):].strip()
    head = re.sub(r"\s+", " ", head)
    if len(head) > 140:
        head = head[:140].rsplit(" ", 1)[0]
    out = ["## %s - ROTATED VERBATIM to `%s` (sha1 `%s`, %d B): %s. One line per archived claim:"
           % (tag, ARCH_REL, digest, len(body.encode()), head)]
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if l.startswith("|") and not l.startswith("| claim") and not l.startswith("|---") and not l.startswith("| ---"):
            cells = [c.strip() for c in l.strip("|").split("|")]
            claim = (cells[0][:130] if cells else "") or (" ".join(cells)[:130])
            conf = cells[-1][:16] if len(cells) >= 3 else ""
            if claim:
                out.append("- " + claim + (" [" + conf + "]" if conf else ""))
    have = set(PATH_RE.findall("\n".join(out)))
    toks = []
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
            want = ms.group(1) if ms else None
            got = sha1(body)
            btok = set(PATH_RE.findall(body))
            stok = set(PATH_RE.findall(stub))
            lost = sorted(btok - stok)
            invented = sorted(stok - btok)
            print("%s: archived %d B  sha1 %s stub %s match=%s tokens %d/%d lost %d invented %d"
                  % (tag, len(body.encode()), got, want, got == want, len(btok), len(stok), len(lost), len(invented)))
            if lost:
                print("   LOST:", lost)
            if invented:
                print("   INVENTED:", invented)
            ok = ok and got == want and not lost and not invented
        print("VERIFY %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1
    if not (os.path.exists(ARCHIVE) and "~~~%s" % TAGS[0] in open(ARCHIVE, encoding="utf-8").read()):
        arch_parts = [HEADER]
        new_named = named
        for tag in TAGS:
            _s, blk = find_block(new_named, tag)
            if blk is None:
                print("skip %s (no block)" % tag)
                continue
            if "ROTATED VERBATIM to `%s`" % ARCH_REL in blk.splitlines()[0]:
                print("skip %s (already a stub)" % tag)
                continue
            body = blk
            digest = sha1(body)
            stub = make_stub(tag, body, digest)
            arch_parts.append("~~~%s\n" % tag + body + "~~~%s\n" % tag)
            new_named = new_named.replace(blk, stub, 1)
            print("rotated %s: %d B -> %d B stub, sha1 %s" % (tag, len(body.encode()), len(stub.encode()), digest))
        open(ARCHIVE, "w", encoding="utf-8").write("".join(arch_parts))
        open(NAMED, "w", encoding="utf-8").write(new_named)
        print("NAMED.md %d B (was %d B)" % (len(new_named.encode()), len(named.encode())))
    else:
        print("archive exists; nothing to rotate (run --verify)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""b61_named_rotate.py — rotate five settled NAMED.md blocks VERBATIM to an archive to give
B61 (s348 lane b43) registry headroom (NAMED 249,850/250,000 = 150 B free, under the 3 KB
rule after the s348 round-3 prep merges).

Blocks: M304, M321, M306, M317, M295 (settled STATIC analysis blocks; none is a stub, none is
in the footing-cited set B39/B34/B35/M327/M310/M368/M354, and each was measured: archived
bytes vs stub bytes saved 1058 + 923 + 786 + 591 + 1023 = 4381 B).  Each block is moved
BYTE-FOR-BYTE (including its trailing blank lines) into docs/named-archive-b61-rows.md
between ~~~<tag> sentinels; the sha1 is over exactly those bytes.  The stub keeps one line
per archived claim (claim + conf cell, same as s346/b57) plus every evidence/ + scripts/ +
sim/ + docs/ path token the block carried.

    python3 scripts/b61_named_rotate.py            # rotate (idempotent)
    python3 scripts/b61_named_rotate.py --verify   # sha1 + bidirectional token coverage
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b61-rows.md")
ARCHIVE_REL = "docs/named-archive-b61-rows.md"
TAGS = ["M304", "M321", "M306", "M317", "M295"]
HEADER = ("# NAMED.md blocks M304, M321, M306, M317, M295 - ROTATED VERBATIM (byte-exact) by "
          "scripts/b61_named_rotate.py (s348 lane b43, B61 headroom rotation)\n\n")
PATH_RE = re.compile(r"(?:evidence|scripts|sim|docs|scratch)/[A-Za-z0-9_./-]+(?:[:0-9,-]+)?")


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
    head = re.sub(r"\s+", " ", head)[:120]
    out = ["## %s - ROTATED VERBATIM to `%s` (sha1 `%s`, %d B): %s. One line per archived claim:"
           % (tag, ARCHIVE_REL, digest, len(body.encode()), head)]
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if l.startswith("| ") and not l.startswith("| claim") and not l.startswith("|---"):
            cells = [c.strip() for c in l.strip("|").split("|")]
            claim = cells[0] if cells else ""
            if len(claim) > 120:
                claim = claim[:120].rsplit(" ", 1)[0]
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
    ap.add_argument("--restub", action="store_true")
    a = ap.parse_args(argv)
    named = open(NAMED, encoding="utf-8").read()

    if a.restub:
        arch = open(ARCHIVE, encoding="utf-8").read()
        new_named = named
        for tag in TAGS:
            m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (tag, tag), arch, re.S)
            body = m.group(1)
            _s, stub = find_block(new_named, tag)
            newstub = make_stub(tag, body, sha1(body))
            new_named = new_named.replace(stub, newstub, 1)
            print("restub %s: %d B -> %d B" % (tag, len(stub.encode()),
                                               len(newstub.encode())))
        open(NAMED, "w", encoding="utf-8").write(new_named)
        print("NAMED.md %d B" % len(new_named.encode()))
        return 0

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
            invented = sorted(stok - btok - {ARCHIVE_REL})
            nclaims = sum(1 for ln in body.splitlines()
                          if ln.startswith("| ") and not ln.startswith("| claim")
                          and not ln.startswith("|---"))
            nbul = sum(1 for ln in stub.splitlines() if ln.startswith("- ") and "path tokens" not in ln)
            print("%s: archived %d B  sha1 computed %s stub %s match=%s  tokens body %d "
                  "stub %d lost %d invented %d  claims archived %d stub-bullets %d"
                  % (tag, len(body.encode()), got, want, got == want, len(btok), len(stok),
                     len(lost), len(invented), nclaims, nbul))
            if lost:
                print("   LOST:", lost)
            if invented:
                print("   INVENTED:", invented)
            ok = ok and got == want and not lost and not invented and nclaims == nbul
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
            if "ROTATED VERBATIM to `%s`" % ARCHIVE_REL in blk.splitlines()[0]:
                print("skip %s (already a stub)" % tag)
                continue
            body = blk                       # BYTE-EXACT: trailing blank lines included
            digest = sha1(body)
            stub = make_stub(tag, body, digest)
            arch_parts.append("~~~%s\n" % tag + body + "~~~%s\n" % tag)
            new_named = new_named.replace(blk, stub, 1)
            print("rotated %s: %d B -> %d B stub, sha1 %s"
                  % (tag, len(body.encode()), len(stub.encode()), digest))
        open(ARCHIVE, "w", encoding="utf-8").write("".join(arch_parts))
        open(NAMED, "w", encoding="utf-8").write(new_named)
        print("NAMED.md %d B (was %d B)" % (len(new_named.encode()), len(named.encode())))
    else:
        print("archive exists; nothing to rotate (run --verify)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

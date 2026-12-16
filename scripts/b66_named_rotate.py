#!/usr/bin/env python3
"""b66_named_rotate.py — rotate the settled NAMED blocks B56 (faction SE settings
in the turn loop; superseded by later SE/socio work) and M292 (the pod movement
law, a static BOX row) VERBATIM to docs/named-archive-s349-b66-rows.md to make
room for the B66 row (NAMED was 249,791/250,000 B after the origin/main merge).
Same pattern as scripts/b68_named_rotate.py: block bytes between ~~~<tag>
sentinels, sha1 over those bytes, stub keeps the claim/evidence/conf cells +
every path token.

    python3 scripts/b66_named_rotate.py --verify
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-s349-b66-rows.md")
TAGS = ["B56", "M292"]
HEADER = ("# NAMED.md blocks B56, M292 - ROTATED VERBATIM (byte-exact) by "
          "scripts/b66_named_rotate.py (s349-b42)\n\n")
PATH_RE = re.compile(r"(?:evidence|scripts|sim)/[A-Za-z0-9_./-]+(?:[:0-9,-]+)?")


def sha1(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


def find_block(text, tag):
    lines = text.splitlines(keepends=True)
    start = next((i for i, ln in enumerate(lines)
                  if ln.startswith("## " + tag + " ")), None)
    if start is None:
        return None, None
    end = next((i for i in range(start + 1, len(lines))
                if lines[i].startswith("## ")), len(lines))
    return start, "".join(lines[start:end])


def make_stub(tag, body, digest):
    head = body.splitlines()[0][3 + len(tag):].strip()
    head = re.sub(r"\s+", " ", head)[:140]
    out = ["## %s - ROTATED VERBATIM to `docs/named-archive-s349-b66-rows.md` "
           "(sha1 `%s`, %d B): %s. One line per archived claim:"
           % (tag, digest, len(body.encode()), head)]
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if l.startswith("| ") and not l.startswith("| claim") \
                and not l.startswith("|---"):
            cells = [c.strip() for c in l.strip("|").split("|")]
            claim = cells[0][:130] if cells else ""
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
            _s, stub = find_block(named, tag)
            if not m or stub is None:
                print("FAIL: missing %s archive/stub" % tag)
                ok = False
                continue
            ms = re.search(r"sha1 `([0-9a-f]{40})`", stub)
            got, want = sha1(m.group(1)), ms.group(1)
            btok = set(PATH_RE.findall(m.group(1)))
            stok = set(PATH_RE.findall(stub))
            lost, inv = sorted(btok - stok), sorted(stok - btok)
            ok = ok and got == want and not lost and not inv
            print("%s: archived %d B sha1 %s match=%s tokens lost %d invented %d"
                  % (tag, len(m.group(1).encode()), got, got == want,
                     len(lost), len(inv)))
        print("VERIFY %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1
    arch_parts = [HEADER]
    new_named = named
    for tag in TAGS:
        _s, blk = find_block(new_named, tag)
        if blk is None or "ROTATED VERBATIM" in blk.splitlines()[0]:
            kept = False
            if os.path.exists(ARCHIVE):
                m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (tag, tag),
                              open(ARCHIVE, encoding="utf-8").read(), re.S)
                if m:
                    arch_parts.append("~~~%s\n%s~~~%s\n"
                                      % (tag, m.group(1), tag))
                    print("kept %s from existing archive" % tag)
                    kept = True
            if not kept:
                print("skip %s (absent or already rotated)" % tag)
            continue
        digest = sha1(blk)
        arch_parts.append("~~~%s\n%s~~~%s\n" % (tag, blk, tag))
        stub = make_stub(tag, blk, digest)
        new_named = new_named.replace(blk, stub, 1)
        print("rotated %s bytes=%d sha1=%s -> stub %d B"
              % (tag, len(blk.encode()), digest, len(stub.encode())))
    if len(arch_parts) > 1:
        with open(ARCHIVE, "w", encoding="utf-8") as f:
            f.write("".join(arch_parts))
        open(NAMED, "w", encoding="utf-8").write(new_named)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

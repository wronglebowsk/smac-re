#!/usr/bin/env python3
"""b112_named_rotate3.py - rotate settled full NAMED blocks P29-ANS, B98, B93, M308,
B70, B52 VERBATIM to docs/named-archive-b112-p29ans-b98-b93-m308-b70-b52-rows.md
(merged s357 NAMED headroom for B112 + B113).

Same pattern as scripts/b107_named_rotate.py. Each block moves BYTE-FOR-BYTE
(incl. trailing blank lines) between ~~~<tag> sentinels; the stub keeps one line
per archived claim plus every evidence/scripts/sim path token (bidirectional).

    python3 scripts/b112_named_rotate3.py [--verify]
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs",
                       "named-archive-b112-p29ans-b98-b93-m308-b70-b52-rows.md")
TAGS = ["P29-ANS", "B98", "B93", "M308", "B70", "B52"]
HEADER = ("# NAMED.md blocks P29-ANS, B98, B93, M308, B70, B52 - ROTATED VERBATIM "
          "(byte-exact) by scripts/b112_named_rotate3.py (s357-b44)\n\n")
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
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
               len(lines))
    return start, "".join(lines[start:end])


def make_stub(tag, body, digest):
    head = body.splitlines()[0][3 + len(tag):].strip()
    head = re.sub(r"\s+", " ", head)
    if len(head) > 120:
        cut = head[:120]
        cut = cut[:cut.rfind(" ")].rstrip("`")
        head = cut + " ..."
    out = ["## %s - ROTATED VERBATIM to `docs/named-archive-b112-p29ans-b98-b93-m308-b70-b52-rows.md` "
           "(sha1 `%s`, %d B): %s. One line per archived claim:"
           % (tag, digest, len(body.encode()), head)]
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if not l.startswith("|"):
            continue
        if l.startswith("| claim") or l.startswith("|---") or re.match(r"^\|\s*-+", l):
            continue
        cells = [c.strip() for c in l.strip("|").split("|")]
        if len(cells) >= 3 and cells[0] and cells[0] != "claim" and not set(cells[0]) <= set("-: "):
            claim = cells[0]
            conf = cells[-1]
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
            ms = re.search(r"sha1 `([0-9a-f]{40})`", stub or "")
            want = ms.group(1) if ms else None
            got = sha1(body)
            btok, stok = set(PATH_RE.findall(body)), set(PATH_RE.findall(stub or ""))
            lost, inv = sorted(btok - stok), sorted(stok - btok)
            print("%s: %d B sha1 %s match=%s lost=%d invented=%d"
                  % (tag, len(body.encode()), got, got == want, len(lost), len(inv)))
            ok = ok and got == want and not lost and not inv
        print("VERIFY %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1
    arch_parts = [HEADER]
    new_named = named
    for tag in TAGS:
        _s, blk = find_block(new_named, tag)
        if blk is None:
            print("skip %s (no block)" % tag)
            continue
        if "ROTATED VERBATIM to `docs/named-archive-b112" in blk.splitlines()[0]:
            print("skip %s (already stub)" % tag)
            continue
        digest = sha1(blk)
        stub = make_stub(tag, blk, digest)
        arch_parts.append("~~~%s\n" % tag + blk + "~~~%s\n" % tag)
        new_named = new_named.replace(blk, stub, 1)
        print("rotated %s: %d B -> %d B stub, sha1 %s"
              % (tag, len(blk.encode()), len(stub.encode()), digest))
    open(ARCHIVE, "w", encoding="utf-8").write("".join(arch_parts))
    open(NAMED, "w", encoding="utf-8").write(new_named)
    print("NAMED.md %d B (was %d B)" % (len(new_named.encode()), len(named.encode())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

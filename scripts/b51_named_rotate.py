#!/usr/bin/env python3
"""b51_named_rotate.py — rotate NAMED.md's settled `## M278`, `## M279`, `## M280` blocks
VERBATIM to an archive to give B51 (s346 lane b44) registry headroom (NAMED 249,064/250,000 =
936 B free, under the 3 KB rule).

The three blocks (s219-s222 static PASS 7/7 row-family blocks) are settled, not stubs and not
cited by NEXT_PROMPT/SLICE_QUEUE/BUILD_SPINE/skill/docs/OPERATING-MODEL.  Each block is moved
BYTE-FOR-BYTE (including trailing blank lines) into docs/named-archive-b51-m278-m280-rows.md
between ~~~<tag> sentinels; the sha1 is over exactly those bytes.  The stub keeps one line per
archived claim (the claim plus its conf cell; the archived row keeps the evidence cell) plus
every evidence/ + scripts/ + sim/ + docs/ path token.

    python3 scripts/b51_named_rotate.py            # rotate (idempotent)
    python3 scripts/b51_named_rotate.py --verify   # sha1 + bidirectional token coverage
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b51-m278-m280-rows.md")
ARCHIVE_REL = "docs/named-archive-b51-m278-m280-rows.md"
TAGS = ["M278", "M279", "M280"]
HEADER = ("# NAMED.md `## M278`, `## M279`, `## M280` - ROTATED VERBATIM (byte-exact) by "
          "scripts/b51_named_rotate.py (s346 lane b44, B51 headroom rotation)\n\n")
PATH_RE = re.compile(r"(?:evidence|scripts|sim|docs)/[A-Za-z0-9_./-]+(?:[:0-9,-]+)?")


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
    head = re.sub(r"(?:evidence|scripts|sim|docs)/[A-Za-z0-9_./-]*$", "", head).rstrip(" ,;:`")
    out = ["## %s - ROTATED VERBATIM to `%s` (sha1 `%s`, %d B): %s. One line per archived claim:"
           % (tag, ARCHIVE_REL, digest, len(body.encode()), head)]
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if l.startswith("| ") and not l.startswith("| claim") and not l.startswith("|---"):
            cells = [c.strip() for c in l.strip("|").split("|")]
            claim = cells[0] if cells else ""
            if len(claim) > 120:
                claim = claim[:120].rsplit(" ", 1)[0]
            conf = cells[-1][:12] if len(cells) >= 3 else ""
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
            ms = re.search(r"sha1 `([0-9a-f]{40})`", stub or "")
            want = ms.group(1) if ms else None
            got = sha1(body)
            btok, stok = set(PATH_RE.findall(body)), set(PATH_RE.findall(stub or ""))
            lost = sorted(btok - stok)
            invented = sorted(stok - btok - {ARCHIVE_REL})
            ncl = sum(1 for ln in body.splitlines() if ln.startswith("| ") and not ln.startswith("| claim")
                      and not ln.startswith("|---"))
            nbul = sum(1 for ln in (stub or "").splitlines() if ln.startswith("- "))
            print("%s: archived %d B  sha1 computed %s stub %s match=%s  tokens body %d stub %d "
                  "lost %d invented %d  claims archived %d stub-bullets %d"
                  % (tag, len(body.encode()), got, want, got == want, len(btok), len(stok),
                     len(lost), len(invented), ncl, nbul))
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
            if "ROTATED VERBATIM to `%s`" % ARCHIVE_REL in blk.splitlines()[0]:
                print("skip %s (already a stub)" % tag)
                continue
            digest = sha1(blk)
            stub = make_stub(tag, blk, digest)
            arch_parts.append("~~~%s\n" % tag + blk + "~~~%s\n" % tag)
            new_named = new_named.replace(blk, stub, 1)
            print("rotated %s: %d B -> %d B stub, sha1 %s" % (tag, len(blk.encode()), len(stub.encode()), digest))
        open(ARCHIVE, "w", encoding="utf-8").write("".join(arch_parts))
        open(NAMED, "w", encoding="utf-8").write(new_named)
        print("NAMED.md %d B (was %d B)" % (len(new_named.encode()), len(named.encode())))
    else:
        print("archive exists; nothing to rotate (run --verify)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

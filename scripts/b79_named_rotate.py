#!/usr/bin/env python3
"""b79_named_rotate.py — rotate one settled FULL NAMED block (B53, 847 B) VERBATIM to
docs/named-archive-b79-rows.md to give the B79 block headroom (NAMED was 249,177/250,000 B).
B53 is a settled rung block, not a stub and not one of the excluded footing rows
(B39/B34/B35/M327/M310/M368/M354).  The block is moved BYTE-FOR-BYTE (including its trailing
blank lines) between ~~~B53 sentinels; the sha1 is over exactly those bytes.  The stub keeps one
line per archived claim plus every evidence/ + scripts/ + sim/ path token the block carried.

    python3 scripts/b79_named_rotate.py
    python3 scripts/b79_named_rotate.py --verify
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b79-rows.md")
TAGS = ["B53", "M297"]
HEADER = ("# NAMED.md blocks B53 + M297 - ROTATED VERBATIM (byte-exact) by scripts/b79_named_rotate.py "
          "(s351-b44, B79 headroom; B53 saved only 34 B so M297 supplies the room)\n\n")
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
    out = ["## %s - ROTATED VERBATIM to `docs/named-archive-b79-rows.md` (sha1 `%s`, %d B): %s. "
           "One line per archived claim:" % (tag, digest, len(body.encode()), head)]
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if l.startswith("| ") and not l.startswith("| claim") and not l.startswith("|---"):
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
            btok, stok = set(PATH_RE.findall(body)), set(PATH_RE.findall(stub))
            lost, invented = sorted(btok - stok), sorted(stok - btok)
            nclaims = sum(1 for ln in body.splitlines()
                          if ln.startswith("| ") and not ln.startswith("| claim")
                          and not ln.startswith("|---"))
            nbul = sum(1 for ln in stub.splitlines() if ln.startswith("- "))
            print("%s: archived %d B  sha1 computed %s stub %s match=%s  tokens body %d stub %d "
                  "lost %d invented %d  claims archived %d stub-bullets %d"
                  % (tag, len(body.encode()), got, want, got == want, len(btok), len(stok),
                     len(lost), len(invented), nclaims, nbul))
            if lost:
                print("   LOST:", lost)
            if invented:
                print("   INVENTED:", invented)
            ok = ok and got == want and not lost and not invented
        print("VERIFY %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1
    arch_exists = os.path.exists(ARCHIVE)
    arch_text = open(ARCHIVE, encoding="utf-8").read() if arch_exists else HEADER
    if arch_exists and not arch_text.startswith("# NAMED.md"):
        arch_text = HEADER + arch_text
    new_named = named
    changed = False
    for tag in TAGS:
        if re.search(r"~~~%s\n.*?~~~%s\n" % (tag, tag), arch_text, re.S):
            print("skip %s (already archived)" % tag)
            continue
        _s, blk = find_block(new_named, tag)
        if blk is None:
            print("skip %s (no block)" % tag)
            continue
        if "ROTATED VERBATIM to `docs/named-archive-b79-rows.md`" in blk.splitlines()[0]:
            print("skip %s (already a stub)" % tag)
            continue
        body = blk                           # BYTE-EXACT: trailing blank lines included
        digest = sha1(body)
        stub = make_stub(tag, body, digest)
        arch_text += "~~~%s\n" % tag + body + "~~~%s\n" % tag
        new_named = new_named.replace(blk, stub, 1)
        changed = True
        print("rotated %s: %d B -> %d B stub, sha1 %s"
              % (tag, len(body.encode()), len(stub.encode()), digest))
    if changed:
        open(ARCHIVE, "w", encoding="utf-8").write(arch_text)
        open(NAMED, "w", encoding="utf-8").write(new_named)
        print("NAMED.md %d B (was %d B)" % (len(new_named.encode()), len(named.encode())))
    else:
        print("nothing to rotate (run --verify)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

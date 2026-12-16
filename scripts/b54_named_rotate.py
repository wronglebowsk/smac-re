#!/usr/bin/env python3
"""b54_named_rotate.py — rotate ONE settled NAMED block (B17, s248 BUILD 10/10) VERBATIM to
docs/named-archive-b54-b17-rows.md so NAMED headroom stays >= 3 KB for the B54 block.

The block is moved BYTE-FOR-BYTE (including trailing blank lines) between ~~~<tag> sentinels;
the sha1 is over exactly those bytes.  The stub in NAMED keeps one line per archived claim
(the same claim/evidence/conf cells) plus every evidence/ + scripts/ + sim/ path token.

    python3 scripts/b54_named_rotate.py            # rotate (idempotent)
    python3 scripts/b54_named_rotate.py --verify   # sha1 (printed) + BIDIRECTIONAL token coverage
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b54-b17-rows.md")
TAGS = ["B17", "M331", "M349", "M341", "M345"]
HEADER = ("# NAMED.md blocks B17 - ROTATED VERBATIM (byte-exact) by scripts/b54_named_rotate.py\n\n")
PATH_RE = re.compile(r"(?:evidence|scripts|sim)/[A-Za-z0-9_./-]+(?:[:0-9,-]+)?"
                     r"|(?<![/\w])[A-Za-z0-9][A-Za-z0-9_./-]*\.(?:txt|log|json|jsonl|gdb|png|csv)(?::[0-9,-]+)?")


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
    out = ["## %s - ROTATED VERBATIM to `docs/named-archive-b54-b17-rows.md` (sha1 `%s`, %d B): %s. One line per archived claim:"
           % (tag, digest, len(body.encode()), head)]
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if l.startswith("| ") and not l.startswith("| claim") and not l.startswith("|---"):
            cells = [c.strip() for c in l.strip("|").split("|")]
            claim = cells[0][:100] if cells else ""
            if claim.count("`") % 2:
                claim = claim[:claim.rfind("`")]
            claim = re.sub(r"(?:evidence|scripts|sim)/[A-Za-z0-9_./-]*$", "", claim).rstrip()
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
        arch0 = open(ARCHIVE, encoding="utf-8").read()
        for tag in TAGS:
            m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (tag, tag), arch0, re.S)
            if not m:
                print("no archive body for %s (skip restub)" % tag); continue
            body = m.group(1)
            _s, stub = find_block(named, tag)
            if stub is None:
                print("FAIL: no %s block in NAMED" % tag); return 1
            named = named.replace(stub, make_stub(tag, body, sha1(body)), 1)
        open(NAMED, "w", encoding="utf-8").write(named)
        print("RESTUB %s: NAMED %d B" % (",".join(TAGS), len(named.encode())))
        return 0
    if a.verify:
        arch = open(ARCHIVE, encoding="utf-8").read()
        ok = True
        for tag in TAGS:
            m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (tag, tag), arch, re.S)
            if not m:
                print("FAIL: archive has no %s sentinel pair" % tag); ok = False; continue
            body = m.group(1)
            _s, stub = find_block(named, tag)
            if stub is None:
                print("FAIL: no %s block in NAMED" % tag); ok = False; continue
            ms = re.search(r"sha1 `([0-9a-f]{40})`", stub)
            want = ms.group(1) if ms else None
            got = sha1(body)
            btok, stok = set(PATH_RE.findall(body)), set(PATH_RE.findall(stub))
            lost, invented = sorted(btok - stok), sorted(stok - btok)
            nclaims = sum(1 for ln in body.splitlines() if ln.startswith("| ") and not ln.startswith("| claim") and not ln.startswith("|---"))
            print("%s: archived %d B sha1 %s stub %s match=%s tokens body %d stub %d lost %d invented %d claims %d"
                  % (tag, len(body.encode()), got, want, got == want, len(btok), len(stok), len(lost), len(invented), nclaims))
            if lost:
                print("   LOST:", lost)
            if invented:
                print("   INVENTED:", invented)
            ok = ok and got == want and not lost and not invented
        print("VERIFY %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1
    arch = open(ARCHIVE, encoding="utf-8").read() if os.path.exists(ARCHIVE) else HEADER
    new_named, changed = named, False
    for tag in TAGS:
        if "~~~%s\n" % tag in arch:
            continue
        _s, blk = find_block(new_named, tag)
        if blk is None:
            print("skip %s (no block)" % tag); continue
        if "ROTATED VERBATIM to `docs/named-archive-b54-b17-rows.md`" in blk.splitlines()[0]:
            print("skip %s (already a stub)" % tag); continue
        digest = sha1(blk)
        stub = make_stub(tag, blk, digest)
        arch = arch + "~~~%s\n" % tag + blk + "~~~%s\n" % tag
        new_named = new_named.replace(blk, stub, 1)
        changed = True
        print("rotated %s: %d B -> %d B stub, sha1 %s" % (tag, len(blk.encode()), len(stub.encode()), digest))
    if changed:
        open(ARCHIVE, "w", encoding="utf-8").write(arch)
        open(NAMED, "w", encoding="utf-8").write(new_named)
        print("NAMED.md %d B (was %d B)" % (len(new_named.encode()), len(named.encode())))
    else:
        print("archive covers all tags; nothing to rotate (run --verify)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

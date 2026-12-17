#!/usr/bin/env python3
"""b85_named_rotate.py - rotate NAMED.md's settled `## M307` block VERBATIM to
an archive to give B85 (s352 lane b42) registry headroom (NAMED 249,849 B).

M307 (s266 STATIC 0x4f35e0 21x loop / tables) is a full table block (not a
stub), not a footing-cited row (B39/B34/B35/M327/M310/M368/M354) and settled
(older static census superseded by later builds).  The block is moved
BYTE-FOR-BYTE (including trailing blank lines) into
docs/named-archive-b85-m307-rows.md between ~~~M307 sentinels; the sha1 is
over exactly those bytes.  The stub keeps one line per archived claim plus
every evidence/ + scripts/ + sim/ + docs/ path token and the full citation cell.

    python3 scripts/b85_named_rotate.py            # rotate (idempotent)
    python3 scripts/b85_named_rotate.py --verify   # sha1 + bidirectional token coverage
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b85-m307-rows.md")
ARCHIVE_REL = "docs/named-archive-b85-m307-rows.md"
TAGS = ["M307"]
HEADER = ("# NAMED.md `## M307` - ROTATED VERBATIM (byte-exact) by "
          "scripts/b85_named_rotate.py (s352 lane b42, B85 headroom rotation)\n\n")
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
    end = next((i for i in range(start + 1, len(lines))
                if lines[i].startswith("## ")), len(lines))
    return start, "".join(lines[start:end])


def _balance(head):
    if head.count("`") % 2:
        cut = head.rfind("`")
        head = head[:cut].rstrip(" ,;:-")
    return head


def make_stub(tag, body, digest):
    head = body.splitlines()[0][3 + len(tag):].strip()
    if not head:
        for ln in body.splitlines()[1:]:
            if ln.strip():
                head = ln.strip()
                break
    head = re.sub(r"\s+", " ", head)
    if len(head) > 150:
        head = head[:150].rsplit(" ", 1)[0]
    head = re.sub(r"(?:evidence|scripts|sim|docs)/[A-Za-z0-9_./-]*$", "",
                  head).rstrip(" ,;:`")
    head = _balance(head).rstrip(" ,;:-.>")
    out = ["## %s - ROTATED VERBATIM to `%s` (sha1 `%s`, %d B): %s. "
           "One line per archived claim:"
           % (tag, ARCHIVE_REL, digest, len(body.encode()), head)]
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if l.startswith("| ") and not l.startswith("| claim") \
                and not l.startswith("|---"):
            cells = [c.strip() for c in l.strip("|").split("|")]
            claim = cells[0] if cells else ""
            if len(claim) > 150:
                claim = claim[:150].rsplit(" ", 1)[0]
            conf = cells[-1] if len(cells) >= 3 else ""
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
    a = ap.parse_args(argv[1:])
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
            invented = sorted(stok - btok - {ARCHIVE_REL})
            nclaims = sum(1 for ln in body.splitlines()
                          if ln.startswith("| ") and not ln.startswith("| claim")
                          and not ln.startswith("|---"))
            nbul = sum(1 for ln in stub.splitlines() if ln.startswith("- "))
            confs = [c[-1].strip() for c in
                     (ln.strip("|").split("|") for ln in body.splitlines()
                      if ln.startswith("| ") and not ln.startswith("| claim")
                      and not ln.startswith("|---")) if len(c) >= 3]
            lost_cites = [c for c in confs if ("[" + c + "]") not in stub]
            bad_ticks = [ln for ln in stub.splitlines() if ln.count("`") % 2]
            print("%s: archived %d B  sha1 computed %s stub %s match=%s  "
                  "tokens body %d stub %d lost %d invented %d  claims "
                  "archived %d stub-bullets %d citations lost %d "
                  "unbounded-ticks %d"
                  % (tag, len(body.encode()), got, want, got == want,
                     len(btok), len(stok), len(lost), len(invented),
                     nclaims, nbul, len(lost_cites), len(bad_ticks)))
            if lost:
                print("   LOST:", lost)
            if invented:
                print("   INVENTED:", invented)
            if lost_cites:
                print("   LOST CITES:", lost_cites)
            if bad_ticks:
                print("   ODD TICKS:", bad_ticks)
            ok = (ok and got == want and not lost and not invented
                  and nbul >= nclaims and not lost_cites and not bad_ticks)
        print("VERIFY %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1

    if not (os.path.exists(ARCHIVE)
            and "~~~%s" % TAGS[0] in open(ARCHIVE, encoding="utf-8").read()):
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
            print("rotated %s: %d B -> %d B stub, sha1 %s" % (
                tag, len(blk.encode()), len(stub.encode()), digest))
        open(ARCHIVE, "w", encoding="utf-8").write("".join(arch_parts))
        open(NAMED, "w", encoding="utf-8").write(new_named)
        print("NAMED.md %d B (was %d B)" % (
            len(new_named.encode()), len(named.encode())))
    else:
        print("archive exists; nothing to rotate (run --verify)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

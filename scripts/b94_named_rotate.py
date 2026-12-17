#!/usr/bin/env python3
"""b94_named_rotate.py - rotate NAMED.md's settled `## M381` block VERBATIM to an archive to
give B94 (s354 lane b42) registry headroom (NAMED 249,495 B; B94 block ~850 B).

The M381 block is full (not a stub) and not a footing-cited row (B39/B34/B35/M327/M310/M368/M354).
The block is moved BYTE-FOR-BYTE (including trailing blank lines) into
docs/named-archive-b94-m381-rows.md between ~~~M381 sentinels; the sha1 is over exactly those
bytes.  The stub keeps one line per archived claim plus every evidence/ + scripts/ + sim/ +
docs/ path token.

    python3 scripts/b94_named_rotate.py            # rotate (idempotent)
    python3 scripts/b94_named_rotate.py --verify   # sha1 + bidirectional token coverage
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b94-m381-rows.md")
ARCHIVE_REL = "docs/named-archive-b94-m381-rows.md"
TAGS = ["M381"]
HEADER = ("# NAMED.md `## M381` - ROTATED VERBATIM (byte-exact) by scripts/b94_named_rotate.py "
          "(s354 lane b42, B94 merge headroom rotation)\n\n")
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


def _balance(head):
    """Cut a head that ends inside an unmatched inline-code span."""
    if head.count("`") % 2:
        cut = head.rfind("`")
        head = head[:cut].rstrip(" ,;:-")
    return head


def make_stub(tag, body, digest):
    head = body.splitlines()[0][3 + len(tag):].strip()
    head = re.sub(r"\s+", " ", head)
    if len(head) > 150:
        head = head[:150].rsplit(" ", 1)[0]
    head = re.sub(r"(?:evidence|scripts|sim|docs)/[A-Za-z0-9_./-]*$", "", head).rstrip(" ,;:`")
    head = _balance(head).rstrip(" ,;:-.>")
    out = ["## %s - ROTATED VERBATIM to `%s` (sha1 `%s`, %d B): %s. One line per archived claim:"
           % (tag, ARCHIVE_REL, digest, len(body.encode()), head)]
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if l.startswith("| ") and not l.startswith("| claim") and not l.startswith("|---"):
            cells = [c.strip() for c in l.strip("|").split("|")]
            claim = cells[0] if cells else ""
            if len(claim) > 150:
                claim = claim[:150].rsplit(" ", 1)[0]
            conf = cells[-1] if len(cells) >= 3 else ""      # FULL citation cell, never truncated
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
    ap.add_argument("--rebuild", action="store_true",
                    help="restore the archived block into NAMED, drop the archive, then re-rotate")
    ap.add_argument("--tag", action="append", default=None,
                    help="NAMED block tag(s) to rotate/verify (default: TAGS)")
    ap.add_argument("--archive", default=None,
                    help="archive path relative to repo root (default: ARCHIVE_REL)")
    a = ap.parse_args(argv[1:])
    global ARCHIVE, ARCHIVE_REL, TAGS
    if a.tag:
        TAGS = list(a.tag)
    if a.archive:
        ARCHIVE_REL = a.archive
        ARCHIVE = os.path.join(ROOT, a.archive)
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
            nclaims = sum(1 for ln in body.splitlines() if ln.startswith("| ") and not ln.startswith("| claim") and not ln.startswith("|---"))
            nbul = sum(1 for ln in stub.splitlines() if ln.startswith("- "))
            confs = [c[-1].strip() for c in
                     (ln.strip("|").split("|") for ln in body.splitlines()
                      if ln.startswith("| ") and not ln.startswith("| claim") and not ln.startswith("|---"))
                     if len(c) >= 3]
            lost_cites = [c for c in confs if ("[" + c + "]") not in stub]
            bad_ticks = [ln for ln in stub.splitlines() if ln.count("`") % 2]
            print("%s: archived %d B  sha1 computed %s stub %s match=%s  tokens body %d stub %d lost %d invented %d  claims archived %d stub-bullets %d citations lost %d unbounded-ticks %d"
                  % (tag, len(body.encode()), got, want, got == want, len(btok), len(stok), len(lost), len(invented), nclaims, nbul, len(lost_cites), len(bad_ticks)))
            if lost:
                print("   LOST:", lost)
            if invented:
                print("   INVENTED:", invented)
            if lost_cites:
                print("   LOST CITES:", lost_cites)
            if bad_ticks:
                print("   ODD TICKS:", bad_ticks)
            ok = (ok and got == want and not lost and not invented and nbul >= nclaims
                  and not lost_cites and not bad_ticks)
        print("VERIFY %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1

    if a.rebuild:
        arch = open(ARCHIVE, encoding="utf-8").read()
        for tag in TAGS:
            m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (tag, tag), arch, re.S)
            _s, stub = find_block(named, tag)
            if m and stub and "ROTATED VERBATIM to `%s`" % ARCHIVE_REL in stub.splitlines()[0]:
                named = named.replace(stub, m.group(1), 1)
                print("restored %s from archive (%d B)" % (tag, len(m.group(1).encode())))
        open(NAMED, "w", encoding="utf-8").write(named)
        os.remove(ARCHIVE)
        print("archive removed; rerun without --rebuild to rotate with the fixed stub")
        return 0

    if not (os.path.exists(ARCHIVE) and "~~~%s" % TAGS[0] in open(ARCHIVE, encoding="utf-8").read()):
        arch_parts = [HEADER.replace("## M381", "## " + TAGS[0]).replace("named-archive-b94-m381-rows.md", ARCHIVE_REL)
                      .replace("scripts/b94_named_rotate.py", "scripts/b94_named_rotate.py")]
        new_named = named
        for tag in TAGS:
            _s, blk = find_block(new_named, tag)
            if blk is None:
                print("skip %s (no block)" % tag)
                continue
            if "ROTATED VERBATIM to `%s`" % ARCHIVE_REL in blk.splitlines()[0]:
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
    sys.exit(main(sys.argv))

#!/usr/bin/env python3
"""p29_named_rotate.py — rotate NAMED.md's settled `## B69` block VERBATIM to an archive to
give P29-ANS (s351 lane b43) registry headroom (NAMED 249,177/250,000 B; P29-ANS block ~1 KB).

The B69 block (s349-b43 P28 combat-record rung, settled/DONE, measured by this lane) is full
(not a stub), not a footing-cited row (B39/B34/B35/M327/M310/M368/M354).  The block is moved
BYTE-FOR-BYTE (including trailing blank lines) into docs/named-archive-p29-b69-rows.md
between ~~~B69 sentinels; the sha1 is over exactly those bytes.  The stub keeps one line per
archived claim plus every evidence/ + scripts/ + sim/ + docs/ path token.

    python3 scripts/p29_named_rotate.py            # rotate (idempotent)
    python3 scripts/p29_named_rotate.py --verify   # sha1 + bidirectional token coverage
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-p29-rows.md")
ARCHIVE_REL = "docs/named-archive-p29-rows.md"
TAGS = ["B69", "M329", "B14"]
HEADER = ("# NAMED.md `## B69` - ROTATED VERBATIM (byte-exact) by scripts/p29_named_rotate.py "
          "(s351 lane b43, P29-ANS headroom rotation)\n\n")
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
            ci = 1 if len(cells) >= 3 and re.fullmatch(r"\d+", cells[0]) else 0
            claim = cells[ci] if cells else ""
            if len(claim) > 90:
                claim = claim[:90].rsplit(" ", 1)[0]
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
            nclaims = sum(1 for ln in body.splitlines() if ln.startswith("| ") and not ln.startswith("| claim") and not ln.startswith("|---"))
            nbul = sum(1 for ln in stub.splitlines() if ln.startswith("- "))
            print("%s: archived %d B  sha1 computed %s stub %s match=%s  tokens body %d stub %d lost %d invented %d  claims archived %d stub-bullets %d"
                  % (tag, len(body.encode()), got, want, got == want, len(btok), len(stok), len(lost), len(invented), nclaims, nbul))
            if lost:
                print("   LOST:", lost)
            if invented:
                print("   INVENTED:", invented)
            ok = ok and got == want and not lost and not invented
        print("VERIFY %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1

    arch_text = open(ARCHIVE, encoding="utf-8").read() if os.path.exists(ARCHIVE) else HEADER
    if ARCHIVE_REL not in arch_text:
        # rename any pre-existing trickle archive (B69 only, old filename) on first run
        old_arch = os.path.join(ROOT, "docs", "named-archive-p29-b69-rows.md")
        if os.path.exists(old_arch):
            arch_text = open(old_arch, encoding="utf-8").read().replace("named-archive-p29-b69-rows.md", ARCHIVE_REL)
            os.remove(old_arch)
    changed = False
    new_named = named
    arch_parts = [arch_text]
    for tag in TAGS:
        if "~~~%s\n" % tag in arch_text:
            print("skip %s (already archived)" % tag)
            continue
        _s, blk = find_block(new_named, tag)
        if blk is None:
            print("skip %s (no block)" % tag)
            continue
        body = blk
        digest = sha1(body)
        stub = make_stub(tag, body, digest)
        arch_parts.append("~~~%s\n" % tag + body + "~~~%s\n" % tag)
        new_named = new_named.replace(blk, stub, 1)
        print("rotated %s: %d B -> %d B stub, sha1 %s" % (tag, len(body.encode()), len(stub.encode()), digest))
        changed = True
    if changed:
        open(ARCHIVE, "w", encoding="utf-8").write("".join(arch_parts))
        open(NAMED, "w", encoding="utf-8").write(new_named)
        print("NAMED.md %d B (was %d B)" % (len(new_named.encode()), len(named.encode())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

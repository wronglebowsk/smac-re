#!/usr/bin/env python3
"""p69_named_rotate.py — rotate four settled FULL NAMED.md blocks VERBATIM to an
archive to give the `## P69-ANS` block (s358 lane b43) registry headroom
(NAMED origin/main 249,981/250,000 B; P58-ANS block ~<=850 B).

Moved byte-for-byte (including trailing blank lines) into
docs/named-archive-p69-ans-b109-b101-b99-rows.md between ~~~TAG sentinels; the sha1
is over exactly those bytes. The stub keeps one line per archived claim (claim head
60 chars, full conf column) plus every evidence/ + scripts/ + sim/ + docs/ path token.

    python3 scripts/p69_named_rotate.py            # rotate (idempotent)
    python3 scripts/p69_named_rotate.py --verify   # sha1 + bidirectional token coverage
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-p69-ans-b109-b101-b99-rows.md")
ARCHIVE_REL = "docs/named-archive-p69-ans-b109-b101-b99-rows.md"
TAGS = ["B109", "B101", "B99", "B35"]
HEADER = ("# NAMED.md `## B109`/`## B101`/`## B99`/`## B35` - ROTATED VERBATIM (byte-exact) by "
          "scripts/p69_named_rotate.py (s358 lane b43, P69-ANS headroom rotation)\n\n")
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
            if len(claim) > 60:
                claim = claim[:60].rstrip()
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
            # After the s358 merge, B101/B99 stubs point at another archive that
            # holds the identical-sha1 block (same rotation by lane b46).  Accept an
            # alternate archive ref only when that file really contains this block.
            alt = set()
            for ref in stok - btok:
                if not ref.startswith("docs/named-archive-"):
                    continue
                fp = os.path.join(ROOT, ref)
                if os.path.isfile(fp):
                    alt_text = open(fp, encoding="utf-8").read()
                    am = re.search(r"~~~%s\n(.*?)~~~%s\n" % (tag, tag), alt_text, re.S)
                    if am and sha1(am.group(1)) == got:
                        alt.add(ref)
            lost = sorted(btok - stok)
            invented = sorted(stok - btok - {ARCHIVE_REL} - alt)
            nclaims = sum(1 for ln in body.splitlines() if ln.startswith("| ") and
                          not ln.startswith("| claim") and not ln.startswith("|---"))
            nbul = sum(1 for ln in stub.splitlines() if ln.startswith("- "))
            prefixes = []
            for ln in body.splitlines():
                if ln.startswith("| ") and not ln.startswith("| claim") and not ln.startswith("|---"):
                    cells = [c.strip() for c in ln.strip("|").split("|")]
                    ci = 1 if len(cells) >= 3 and re.fullmatch(r"\d+", cells[0]) else 0
                    claim = cells[ci] if cells else ""
                    if claim:
                        prefixes.append(claim[:40])
            miss = [pfx for pfx in prefixes if pfx not in stub]
            print("%s: archived %d B  sha1 computed %s stub %s match=%s  tokens body %d stub %d "
                  "lost %d invented %d  claims archived %d stub-bullets %d claim-prefixes %d missing %d"
                  % (tag, len(body.encode()), got, want, got == want, len(btok), len(stok),
                     len(lost), len(invented), nclaims, nbul, len(prefixes), len(miss)))
            if lost:
                print("   LOST:", lost)
            if invented:
                print("   INVENTED:", invented)
            if miss:
                print("   CLAIM PREFIX MISSING:", miss)
            ok = ok and got == want and not lost and not invented and not miss and nclaims <= nbul
        print("VERIFY %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1

    arch_text = open(ARCHIVE, encoding="utf-8").read() if os.path.exists(ARCHIVE) else HEADER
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
        print("rotated %s: %d B -> %d B stub, sha1 %s"
              % (tag, len(body.encode()), len(stub.encode()), digest))
        changed = True
    if changed:
        open(ARCHIVE, "w", encoding="utf-8").write("".join(arch_parts))
        open(NAMED, "w", encoding="utf-8").write(new_named)
        print("NAMED.md %d B (was %d B)" % (len(new_named.encode()), len(named.encode())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

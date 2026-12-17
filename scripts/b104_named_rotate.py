#!/usr/bin/env python3
"""b104_named_rotate.py - rotate two settled FULL NAMED blocks (M338, M339) VERBATIM to
docs/named-archive-b104-m338-m339-rows.md to give the B104 merge headroom under the
250,000 B cap (NAMED 250,219 B after auto-merging B100+B101+B102+B103+B105).

Chosen blocks: `## M338` (s319-chain2, STATIC 8/8, 1824 B) and `## M339`
(s320-chain2, STATIC 7/7, 1474 B) - full blocks, settled, not a stub, not a footing-cited row (B39/B34/B35/M327/M310/
M368/M354). Pattern identical to scripts/s346_named_rotate.py: the block moves
BYTE-FOR-BYTE (including trailing blank lines) between ~~~<tag> sentinels; sha1 is
over exactly those bytes; the stub keeps one line per archived claim plus every
evidence/ + scripts/ + sim/ path token.

    python3 scripts/b104_named_rotate.py            # rotate (idempotent)
    python3 scripts/b104_named_rotate.py --verify   # sha1 + bidirectional token coverage
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b104-m338-m339-rows.md")
ARCHIVE_REL = "docs/named-archive-b104-m338-m339-rows.md"
TAGS = ["M338", "M339"]
HEADER = ("# NAMED.md blocks M338 + M339 - ROTATED VERBATIM (byte-exact) by scripts/b104_named_rotate.py "
          "(s355 lane b41, B104 merge headroom rotation)\n\n")
PATH_RE = re.compile(r"(?:evidence|scripts|sim)/[A-Za-z0-9_./-]+(?:[:0-9,-]+)?")
TOK_RE = re.compile(r"\b(?:MU\d+[A-Za-z]*|ALG[A-Za-z0-9_]+)\b")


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
    out = ["## %s - ROTATED VERBATIM to `%s` (sha1 `%s`, %d B): %s. One line per archived claim:"
           % (tag, ARCHIVE_REL, digest, len(body.encode()), head)]
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if l.startswith("|") and not l.strip().startswith("|---") and not l.strip().startswith("| claim") and not l.strip().startswith("|claim"):
            cells = [c.strip() for c in l.strip("|").split("|")]
            claim = cells[0][:150] if cells else ""
            conf = cells[-1][:80] if len(cells) >= 3 else ""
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
            btok = set(PATH_RE.findall(body))
            stok = set(PATH_RE.findall(stub))
            lost = sorted(btok - stok)
            invented = sorted(stok - btok)
            btok2, stok2 = set(TOK_RE.findall(body)), set(TOK_RE.findall(stub))
            lost2 = sorted(btok2 - stok2)
            nclaims = sum(1 for ln in body.splitlines() if ln.startswith("|") and not ln.strip().startswith("|---") and not ln.strip().startswith("| claim") and not ln.strip().startswith("|claim"))
            nbul = sum(1 for ln in stub.splitlines() if ln.startswith("- "))
            print("%s: archived %d B  sha1 computed %s stub %s match=%s  tokens body %d stub %d lost %d invented %d  claims archived %d stub-bullets %d  mutant-tokens body %d stub %d lost %s"
                  % (tag, len(body.encode()), got, want, got == want, len(btok), len(stok), len(lost), len(invented), nclaims, nbul, len(btok2), len(stok2), lost2))
            if lost:
                print("   LOST:", lost)
            if invented:
                print("   INVENTED:", invented)
            if lost2:
                print("   LOST-MUTANT-TOKENS:", lost2)
            ok = ok and got == want and not lost and not invented and not lost2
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
            print("rotated %s: %d B -> %d B stub, sha1 %s" % (tag, len(body.encode()), len(stub.encode()), digest))
        open(ARCHIVE, "w", encoding="utf-8").write("".join(arch_parts))
        open(NAMED, "w", encoding="utf-8").write(new_named)
        print("NAMED.md %d B (was %d B)" % (len(new_named.encode()), len(named.encode())))
    else:
        print("archive exists; nothing to rotate (run --verify)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""b113_named_rotate.py — rotate settled FULL NAMED blocks VERBATIM to an archive for
B113 registry headroom (NAMED 249,997/250,000).

Blocks: B110 (s356-b46, P68, mapscreen), B100 (s355-b42, P58, BLOCKED foundtime),
B77 (s351-b42, P36, orders3) — all settled full BUILD rung blocks, none footing-cited,
none a stub. Each block is moved BYTE-FOR-BYTE (including trailing blank lines) into
docs/named-archive-b113-b110-b100-b77-rows.md between ~~~<tag> sentinels; the sha1 is
over exactly those bytes. The stub keeps one line per archived claim plus every
evidence/ + scripts/ + sim/ path token the block carried (pattern: s346_named_rotate.py).

    python3 scripts/b113_named_rotate.py            # rotate (idempotent)
    python3 scripts/b113_named_rotate.py --verify   # sha1 + BIDIRECTIONAL token coverage
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b113-b110-b100-b77-rows.md")
TAGS = ["B110", "B100", "B77"]
HEADER = ("# NAMED.md blocks B110, B100, B77 - ROTATED VERBATIM (byte-exact) by "
          "scripts/b113_named_rotate.py (s357 lane p0, B113)\n\n")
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
    out = ["## %s - ROTATED VERBATIM to `docs/named-archive-b113-b110-b100-b77-rows.md` (sha1 `%s`, %d B): %s. One line per archived claim:"
           % (tag, digest, len(body.encode()), head)]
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
            btok = set(PATH_RE.findall(body))
            stok = set(PATH_RE.findall(stub))
            lost = sorted(btok - stok)
            invented = sorted(stok - btok)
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

    if not (os.path.exists(ARCHIVE) and "~~~%s" % TAGS[0] in open(ARCHIVE, encoding="utf-8").read()):
        arch_parts = [HEADER]
        new_named = named
        for tag in TAGS:
            _s, blk = find_block(new_named, tag)
            if blk is None:
                print("skip %s (no block)" % tag)
                continue
            if "ROTATED VERBATIM to `docs/named-archive-b113" in blk.splitlines()[0]:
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

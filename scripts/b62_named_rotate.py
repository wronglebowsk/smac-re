#!/usr/bin/env python3
"""b62_named_rotate.py — rotate NAMED.md's settled `## B57` block VERBATIM to an archive to
give B62 (s348 lane b46) registry headroom (NAMED 249,850/250,000, over the 3 KB rule).

The B57 block (s347 lane p0 AI-diplomacy rung, full V rows, settled and merged #445) is
settled, not a stub and not a footing-cited row (B39/B34/B35/M327/M310/M368/M354).  The block
is moved BYTE-FOR-BYTE (including trailing blank lines) into
docs/named-archive-b62-b57-rows.md between ~~~B57 sentinels; the sha1 is over exactly those
bytes.  The stub keeps one line per archived claim (the claim plus its conf cell) plus every
evidence/ + scripts/ + sim/ + docs/ path token.

    python3 scripts/b62_named_rotate.py            # rotate (idempotent)
    python3 scripts/b62_named_rotate.py --verify   # sha1 + bidirectional token coverage
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b62-b57-rows.md")
ARCHIVE_REL = "docs/named-archive-b62-b57-rows.md"
TAGS = ["B57", "B11", "M282", "M288", "M281"]
RESTORE = ["M329"]
HEADER = ("# NAMED.md `## B57` - ROTATED VERBATIM (byte-exact) by scripts/b62_named_rotate.py "
          "(s348 lane b46, B62 headroom rotation)\n\n")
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
    claim_idx = 0
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if not l.startswith("| "):
            continue
        cells = [c.strip() for c in l.strip("|").split("|")]
        if cells and cells[0] == "#":
            claim_idx = 1
            continue
        if not cells or cells[0] in ("claim", "---") or set(cells[0]) <= {"-"}:
            continue
        claim = cells[claim_idx] if claim_idx < len(cells) else cells[0]
        conf = cells[-1] if len(cells) >= 3 else ""
        if not claim:
            continue
        # FULL claim and FULL conf cell (all mutant ids preserved): no truncation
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

    arch = open(ARCHIVE, encoding="utf-8").read() if os.path.exists(ARCHIVE) else ""
    new_named = named
    bodies = {}
    for tag in TAGS:
        m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (tag, tag), arch, re.S)
        if m:
            bodies[tag] = m.group(1)

    # restore blocks that were themselves prior stubs (must never be rotated)
    for tag in RESTORE:
        m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (tag, tag), arch, re.S)
        if not m:
            print("skip restore %s (not archived)" % tag)
            continue
        body = m.group(1)
        _s, blk = find_block(new_named, tag)
        if blk is None:
            print("skip restore %s (no block)" % tag)
            continue
        if "ROTATED VERBATIM to `%s`" % ARCHIVE_REL in blk.splitlines()[0]:
            new_named = new_named.replace(blk, body, 1)
            print("restored %s: %d B (was %d B stub)" % (tag, len(body.encode()), len(blk.encode())))
        else:
            print("skip restore %s (already full)" % tag)

    for tag in TAGS:
        if tag in bodies:
            body = bodies[tag]
            digest = sha1(body)
            stub = make_stub(tag, body, digest)
            _s, blk = find_block(new_named, tag)
            if blk is None:
                print("skip restub %s (no block)" % tag)
                continue
            if blk != stub:
                new_named = new_named.replace(blk, stub, 1)
                print("restubbed %s: %d B -> %d B" % (tag, len(blk.encode()), len(stub.encode())))
            continue
        _s, blk = find_block(new_named, tag)
        if blk is None:
            print("skip %s (no block)" % tag)
            continue
        head0 = blk.splitlines()[0]
        if ("ROTATED VERBATIM" in head0 or "stub governs" in blk
                or "FULL rows moved" in head0 or "FULL-LENGTH ROWS" in head0):
            print("REFUSE stub-like %s (never rotate a stub)" % tag)
            continue
        digest = sha1(blk)
        stub = make_stub(tag, blk, digest)
        bodies[tag] = blk
        new_named = new_named.replace(blk, stub, 1)
        print("rotated %s: %d B -> %d B stub, sha1 %s"
              % (tag, len(blk.encode()), len(stub.encode()), digest))
    arch_out = [HEADER]
    for tag in TAGS:
        if tag in bodies:
            arch_out.append("~~~%s\n" % tag + bodies[tag] + "~~~%s\n" % tag)
    open(ARCHIVE, "w", encoding="utf-8").write("".join(arch_out))
    open(NAMED, "w", encoding="utf-8").write(new_named)
    print("NAMED.md %d B (was %d B)" % (len(new_named.encode()), len(named.encode())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

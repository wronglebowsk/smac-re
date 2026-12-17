#!/usr/bin/env python3
"""b119_named_rotate.py - rotate NAMED.md settled full blocks (B61, B75, B115, B88, B91, B99) VERBATIM
to an archive so the B119 block fits under the 250,000 B cap (NAMED 249,984 B
before rotation).

Each block is moved BYTE-FOR-BYTE (including trailing blank lines) into
docs/named-archive-b119-b83-rows.md between ~~~TAG sentinels; the sha1 is over
exactly those bytes.  The stub keeps one line per archived claim (claim head
60 chars + full conf column) plus every evidence/ + scripts/ + sim/ + docs/
path token.

    python3 scripts/b119_named_rotate.py            # rotate (idempotent)
    python3 scripts/b119_named_rotate.py --verify   # sha1 + bidirectional token coverage
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b119-rows.md")
ARCHIVE_REL = "docs/named-archive-b119-rows.md"
TAGS = ["B91", "B94", "B83", "M372", "B114", "B84", "M273", "B122", "B120"]
HEADER = ("# NAMED.md `## B91`/`## B94`/`## B83`/`## M372`/`## B114`/`## B84`/`## M273`/`## B122`/`## B120` - ROTATED VERBATIM (byte-exact) by "
          "scripts/b119_named_rotate.py (s358 lane b44, B119 headroom rotation)\n\n")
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


def _tick_trim(s):
    if s.count("`") % 2:
        cut = s.rfind("`")
        s = s[:cut].rstrip(" ,;:-.")
    return s


def make_stub(tag, body, digest):
    head = body.splitlines()[0][3 + len(tag):].strip()
    head = re.sub(r"\s+", " ", head)[:120]
    head = re.sub(r"(?:evidence|scripts|sim|docs)/[A-Za-z0-9_./-]*$", "", head).rstrip(" ,;:`")
    head = _tick_trim(head)
    out = ["## %s - ROTATED VERBATIM to `%s` (sha1 `%s`, %d B): %s. One line per archived claim:"
           % (tag, ARCHIVE_REL, digest, len(body.encode()), head)]
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if l.startswith("|") and not l.startswith("| claim") and not l.startswith("|claim|") and not l.startswith("|---"):
            cells = [c.strip() for c in l.strip("|").split("|")]
            ci = 1 if len(cells) >= 3 and re.fullmatch(r"\d+", cells[0]) else 0
            claim = cells[ci] if cells else ""
            if len(claim) > 60:
                claim = claim[:60].rstrip()
            claim = _tick_trim(claim)
            conf = cells[-1] if len(cells) >= 3 else ""
            if claim:
                out.append("- " + claim + (" [" + conf + "]" if conf else ""))
        elif l.startswith("- "):
            claim = l[2:].strip()
            if len(claim) > 60:
                claim = claim[:60].rstrip()
            claim = _tick_trim(claim)
            if claim:
                out.append("- " + claim)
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


def _claims(body):
    out = []
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if l.startswith("|") and not l.startswith("| claim") and not l.startswith("|claim|") and not l.startswith("|---"):
            cells = [c.strip() for c in l.strip("|").split("|")]
            ci = 1 if len(cells) >= 3 and re.fullmatch(r"\d+", cells[0]) else 0
            out.append((cells[ci] if cells else "", cells[-1] if len(cells) >= 3 else ""))
        elif l.startswith("- "):
            out.append((l[2:].strip(), ""))
    return out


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
            nclaims = len(_claims(body))
            nbul = sum(1 for ln in stub.splitlines() if ln.startswith("- "))
            bad_ticks = [ln for ln in stub.splitlines() if ln.count("`") % 2]
            print("%s: archived %d B  sha1 computed %s stub %s match=%s  tokens body %d stub %d "
                  "lost %d invented %d  claims archived %d stub-bullets %d unbounded-ticks %d"
                  % (tag, len(body.encode()), got, want, got == want, len(btok), len(stok),
                     len(lost), len(invented), nclaims, nbul, len(bad_ticks)))
            if lost:
                print("   LOST:", lost)
            if invented:
                print("   INVENTED:", invented)
            if bad_ticks:
                print("   ODD TICKS:", bad_ticks)
            ok = ok and got == want and not lost and not invented and nbul >= nclaims and not bad_ticks
        print("VERIFY %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1

    arch = open(ARCHIVE, encoding="utf-8").read() if os.path.exists(ARCHIVE) else HEADER
    if arch.startswith("# NAMED.md"):
        rest = arch.split("\n\n", 1)[1] if "\n\n" in arch else ""
        arch = HEADER + rest
    new_named = named
    for tag in TAGS:
        m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (tag, tag), arch, re.S)
        _s, blk = find_block(new_named, tag)
        if blk is None:
            print("skip %s (no block)" % tag)
            continue
        already = "ROTATED VERBATIM to `%s`" % ARCHIVE_REL in blk.splitlines()[0]
        if already:
            if m is None:
                print("skip %s (stub but no archive body)" % tag)
                continue
            body = m.group(1)
            stub = make_stub(tag, body, sha1(body))
            if stub != blk:
                new_named = new_named.replace(blk, stub, 1)
                print("restubbed %s: %d B stub" % (tag, len(stub.encode())))
            continue
        body = blk
        digest = sha1(body)
        stub = make_stub(tag, body, digest)
        if m is None:
            arch = arch + "~~~%s\n" % tag + body + "~~~%s\n" % tag
        new_named = new_named.replace(blk, stub, 1)
        print("rotated %s: %d B -> %d B stub, sha1 %s"
              % (tag, len(body.encode()), len(stub.encode()), digest))
    open(ARCHIVE, "w", encoding="utf-8").write(arch)
    open(NAMED, "w", encoding="utf-8").write(new_named)
    print("NAMED.md %d B (was %d B)" % (len(new_named.encode()), len(named.encode())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

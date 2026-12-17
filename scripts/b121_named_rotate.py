#!/usr/bin/env python3
"""b121_named_rotate.py — rotate settled FULL NAMED.md blocks VERBATIM to an archive to
give the `## B121` block (s358 lane b41) registry headroom.

Blocks B113, B115, B112, B111, P58-ANS are moved byte-for-byte into
docs/named-archive-b121-rows.md between ~~~TAG sentinels; sha1 over
exactly those bytes. The stub keeps one line per archived claim (table rows -> 60-char
claim prefix + conf column; bullet claims kept verbatim) plus every evidence/ + scripts/
+ sim/ + docs/ path token.

    python3 scripts/b121_named_rotate.py            # rotate + restub (idempotent)
    python3 scripts/b121_named_rotate.py --verify   # sha1 + bidirectional token coverage
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b121-rows.md")
ARCHIVE_REL = "docs/named-archive-b121-rows.md"
TAGS = ["B61", "B88", "B99", "B75", "B97", "B91", "P3-ANS", "M272", "M273",
        "B101", "B81", "B79", "B72", "M372", "B94"]
HEADER = ("# NAMED.md settled blocks - ROTATED "
          "VERBATIM (byte-exact) by scripts/b121_named_rotate.py (s358 lane b41, B121 "
          "headroom rotation)\n\n")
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
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
               len(lines))
    return start, "".join(lines[start:end])


def cells_of(l):
    if not l.startswith("|"):
        return None
    c = [x.strip() for x in l.strip().strip("|").split("|")]
    if len(c) < 2 or c[0] in ("claim", "---") or set(c[0]) <= {"-"}:
        return None
    return c


def claims_of(body):
    """(kind, text, conf) for every claim in a block: table rows and bullet lines."""
    out = []
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if l.startswith("|"):
            c = cells_of(l)
            if c:
                ci = 1 if len(c) >= 3 and re.fullmatch(r"\d+", c[0]) else 0
                claim = c[ci] if ci < len(c) else ""
                conf = c[-1] if len(c) >= 3 else ""
                out.append(("table", claim, conf))
        elif l.startswith("- "):
            out.append(("bullet", l, ""))
    return out


def make_stub(tag, body, digest):
    head = body.splitlines()[0][3 + len(tag):].strip()
    head = re.sub(r"\s+", " ", head)[:120]
    head = re.sub(r"(?:evidence|scripts|sim|docs)/[A-Za-z0-9_./-]*$", "", head).rstrip(" ,;:`")
    out = ["## %s - ROTATED VERBATIM to `%s` (sha1 `%s`, %d B): %s. One line per archived claim:"
           % (tag, ARCHIVE_REL, digest, len(body.encode()), head)]
    for kind, claim, conf in claims_of(body):
        if kind == "table":
            short = claim[:60].rstrip()
            if short:
                out.append("- " + short + (" [" + conf + "]" if conf else ""))
        else:
            out.append(claim)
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
            claims = claims_of(body)
            nclaims = len(claims)
            nbul = sum(1 for ln in stub.splitlines() if ln.startswith("- "))
            miss = []
            for kind, claim, _conf in claims:
                pfx = (claim[:40] if kind == "table" else claim[:40])
                if pfx and pfx not in stub:
                    miss.append(pfx)
            print("%s: archived %d B  sha1 computed %s stub %s match=%s  tokens body %d "
                  "stub %d lost %d invented %d  claims archived %d stub-bullets %d "
                  "claim-prefixes missing %d"
                  % (tag, len(body.encode()), got, want, got == want, len(btok),
                     len(stok), len(lost), len(invented), nclaims, nbul, len(miss)))
            if lost:
                print("   LOST:", lost)
            if invented:
                print("   INVENTED:", invented)
            if miss:
                print("   CLAIM PREFIX MISSING:", miss)
            ok = ok and got == want and not lost and not invented and not miss and \
                nclaims <= nbul
        print("VERIFY %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1

    arch_text = open(ARCHIVE, encoding="utf-8").read() if os.path.exists(ARCHIVE) else HEADER
    changed = False
    new_named = named
    arch_parts = [arch_text]
    for tag in TAGS:
        m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (tag, tag), arch_text, re.S)
        if m:
            body = m.group(1)
            digest = sha1(body)
            stub = make_stub(tag, body, digest)
            _s, cur = find_block(new_named, tag)
            if cur is not None and cur != stub:
                new_named = new_named.replace(cur, stub, 1)
                print("restubbed %s: %d B -> %d B stub, sha1 %s"
                      % (tag, len(body.encode()), len(stub.encode()), digest))
                changed = True
            else:
                print("skip %s (already archived+stubbed)" % tag)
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

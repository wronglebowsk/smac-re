#!/usr/bin/env python3
"""b55_named_rotate.py - rotate the settled NAMED block ## B46 VERBATIM to the s347 archive
(NAMED headroom 2.7 KB < 3 KB at the B55 close; lane B46 own block B46 is settled).

    python3 scripts/b55_named_rotate.py           # rotate (idempotent)
    python3 scripts/b55_named_rotate.py --verify  # sha1 + bidirectional path-token coverage
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-s347-rows.md")
TAGS = ["B46", "B45", "B48"]
PATH_RE = re.compile(r"(?:evidence|scripts|sim)/[A-Za-z0-9_/-]+(?:\.[A-Za-z0-9_/-]+)*(?::[0-9,-]+)?")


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
    head = re.sub(r"\s+", " ", head)[:140]
    head = re.sub(r"(?:evidence|scripts|sim)/[A-Za-z0-9_./-]*$", "", head).rstrip(" ,;:`")
    out = ["## %s - ROTATED VERBATIM to `docs/named-archive-s347-rows.md` (sha1 `%s`, %d B): %s. One line per archived claim:"
           % (tag, digest, len(body.encode()), head)]
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if l.startswith("| ") and not l.startswith("| claim") and not l.startswith("|---"):
            cells = [c.strip() for c in l.strip("|").split("|")]
            claim = cells[0] if cells else ""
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
    ap.add_argument("--restub", action="store_true")
    a = ap.parse_args(argv)
    named = open(NAMED, encoding="utf-8").read()
    arch = open(ARCHIVE, encoding="utf-8").read()

    if a.restub:
        new_named = named
        for tag in TAGS:
            m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (tag, tag), arch, re.S)
            if not m:
                print("FAIL: archive has no %s sentinel pair" % tag)
                return 1
            body = m.group(1)
            _s, old = find_block(new_named, tag)
            if old is None:
                print("FAIL: no %s block in NAMED" % tag)
                return 1
            stub = make_stub(tag, body, sha1(body))
            new_named = new_named.replace(old, stub, 1)
            print("restubbed %s: %d B (was %d B)" % (tag, len(stub.encode()), len(old.encode())))
        open(NAMED, "w", encoding="utf-8").write(new_named)
        return 0

    if a.verify:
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
            btok, stok = set(PATH_RE.findall(body)), set(PATH_RE.findall(stub))
            lost, invented = sorted(btok - stok), sorted(stok - btok)
            brow = [[c.strip() for c in ln.strip("|").split("|")] for ln in body.splitlines()
                    if ln.startswith("| ") and not ln.startswith("| claim") and not ln.startswith("|---")]
            rows_ok = all((r[0] in stub) and (len(r) < 3 or r[-1] in stub) for r in brow)
            print("%s: archived %d B sha1 %s match=%s tokens body %d stub %d lost %d invented %d rows %d preserved=%s"
                  % (tag, len(body.encode()), got, got == want, len(btok), len(stok), len(lost), len(invented),
                     len(brow), rows_ok))
            if lost:
                print("   LOST:", lost)
            if invented:
                print("   INVENTED:", invented)
            ok = ok and got == want and not lost and not invented and rows_ok
        print("VERIFY %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1

    new_named, parts = named, []
    for tag in TAGS:
        if "~~~%s\n" % tag in arch:
            print("skip %s (already archived)" % tag)
            continue
        _s, blk = find_block(new_named, tag)
        if blk is None:
            print("skip %s (no block)" % tag)
            continue
        if "ROTATED VERBATIM to" in blk.splitlines()[0]:
            print("skip %s (already a stub)" % tag)
            continue
        digest = sha1(blk)
        stub = make_stub(tag, blk, digest)
        parts.append("~~~%s\n" % tag + blk + "~~~%s\n" % tag)
        new_named = new_named.replace(blk, stub, 1)
        print("rotated %s: %d B -> %d B stub, sha1 %s" % (tag, len(blk.encode()), len(stub.encode()), digest))
    if not parts:
        print("nothing to rotate (run --verify)")
        return 0
    open(ARCHIVE, "w", encoding="utf-8").write(arch + "".join(parts))
    open(NAMED, "w", encoding="utf-8").write(new_named)
    print("NAMED.md %d B (was %d B)" % (len(new_named.encode()), len(named.encode())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""b112_named_rotate4.py - faithful-claim rotation + restub for s357-b44.

Rotates settled full NAMED blocks B58, B80, B82 VERBATIM to
docs/named-archive-b112-b58-b80-b82-rows.md, and offers --restub to rebuild
stubs for every block whose current stub drops/corrupts claim lines.

Faithful stub rules (review #521 P1-2/P1-3):
  * a claim row is ANY line starting with '|' that is not the header/separator
    (handles both '| claim |' and '|claim|' table styles);
  * the claim cell and the conf cell are kept VERBATIM (no truncation, so a
    digest, formula or MU id can never be cut);
  * the head is trimmed at a word boundary only, never inside a token;
  * every evidence/scripts/sim path token of the block appears in the stub;
  * --verify checks sha1, bidirectional token coverage AND claim-count parity.

    python3 scripts/b112_named_rotate4.py [--verify] [--restub]
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b112-b58-b80-b82-rows.md")
COMBINED = os.path.join(ROOT, "docs", "named-archive-b112-rows.md")
TAGS = ["B58", "B80", "B82"]
ARCH = "docs/named-archive-b112-rows.md"
HEADER = ("# NAMED.md blocks B58, B80, B82 - ROTATED VERBATIM (byte-exact) by "
          "scripts/b112_named_rotate4.py (s357-b44)\n\n")
PATH_RE = re.compile(r"(?:evidence|scripts|sim)/[A-Za-z0-9_./-]+(?:[:0-9,-]+)?")
# restub map: tag -> archive that holds the verbatim block
RESTUB = {t: "docs/named-archive-b112-rows.md" for t in (
    "B106", "B103", "B107", "P29-ANS", "B98", "B93", "M308", "B70", "B52", "B58", "B80", "B82")}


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


def claim_rows(body):
    out = []
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if not l.startswith("|"):
            continue
        if l.startswith("| claim") or l.startswith("|---"):
            continue
        if re.match(r"^\|\s*-+", l) or l.startswith("| ---"):
            continue
        cells = [c.strip() for c in l.strip("|").split("|")]
        if len(cells) >= 3 and cells[0] and cells[0] != "claim" and not set(cells[0]) <= set("-: "):
            out.append("- " + cells[0] + " [" + cells[-1] + "]")
    return out


def make_stub(tag, body, digest, arch=ARCH):
    head = body.splitlines()[0][3 + len(tag):].strip()
    head = re.sub(r"\s+", " ", head)
    if len(head) > 120:
        cut = head[:120]
        cut = cut[:cut.rfind(" ")].rstrip("`")
        head = cut + " ..."
    out = ["## %s - ROTATED VERBATIM to `%s` (sha1 `%s`, %d B): %s. "
           "One line per archived claim:" % (tag, arch, digest, len(body.encode()), head)]
    out += claim_rows(body)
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


def verify_one(tag, named, arch_text, arch_path):
    m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (re.escape(tag), re.escape(tag)), arch_text, re.S)
    if not m:
        print("FAIL: archive %s has no %s sentinel pair" % (arch_path, tag))
        return False
    body = m.group(1)
    _s, stub = find_block(named, tag)
    ms = re.search(r"sha1 `([0-9a-f]{40})`", stub or "")
    want = ms.group(1) if ms else None
    got = sha1(body)
    btok, stok = set(PATH_RE.findall(body)), set(PATH_RE.findall(stub or ""))
    lost, inv = sorted(btok - stok), sorted(stok - btok)
    nclaims = len(claim_rows(body))
    nstub = sum(1 for l in (stub or "").splitlines() if l.startswith("- ") and not l.startswith("- path tokens:"))
    print("%s: %d B sha1 %s match=%s claims %d/%d lost=%d invented=%d"
          % (tag, len(body.encode()), got, got == want, nstub, nclaims, len(lost), len(inv)))
    if lost:
        print("   LOST:", lost)
    if inv:
        print("   INVENTED:", inv)
    return got == want and not lost and not inv and nstub == nclaims


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--restub", action="store_true")
    a = ap.parse_args(argv)
    named = open(NAMED, encoding="utf-8").read()
    if a.verify:
        arch = open(ARCHIVE, encoding="utf-8").read()
        ok = all(verify_one(tag, named, arch, ARCH) for tag in TAGS)
        for tag, apath in RESTUB.items():
            ok = verify_one(tag, named, open(os.path.join(ROOT, apath),
                                             encoding="utf-8").read(), apath) and ok
        print("VERIFY %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1
    if a.restub:
        new_named = named
        for tag, apath in RESTUB.items():
            arch_text = open(os.path.join(ROOT, apath), encoding="utf-8").read()
            m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (re.escape(tag), re.escape(tag)), arch_text, re.S)
            if not m:
                print("skip %s (no archive block)" % tag)
                continue
            body = m.group(1)
            _s, old = find_block(new_named, tag)
            if old is None:
                print("skip %s (no NAMED block)" % tag)
                continue
            new = make_stub(tag, body, sha1(body), apath)
            new_named = new_named.replace(old, new, 1)
            print("restub %s: %d -> %d B (%d claims)"
                  % (tag, len(old.encode()), len(new.encode()), len(claim_rows(body))))
        open(NAMED, "w", encoding="utf-8").write(new_named)
        print("NAMED.md %d -> %d B" % (len(named.encode()), len(new_named.encode())))
        return 0
    arch_parts = [HEADER]
    new_named = named
    for tag in TAGS:
        _s, blk = find_block(new_named, tag)
        if blk is None:
            print("skip %s (no block)" % tag)
            continue
        if "ROTATED VERBATIM to `docs/named-archive-b112" in blk.splitlines()[0]:
            print("skip %s (already stub)" % tag)
            continue
        digest = sha1(blk)
        stub = make_stub(tag, blk, digest)
        arch_parts.append("~~~%s\n" % tag + blk + "~~~%s\n" % tag)
        new_named = new_named.replace(blk, stub, 1)
        print("rotated %s: %d B -> %d B stub, sha1 %s"
              % (tag, len(blk.encode()), len(stub.encode()), digest))
    open(ARCHIVE, "w", encoding="utf-8").write("".join(arch_parts))
    open(NAMED, "w", encoding="utf-8").write(new_named)
    print("NAMED.md %d B (was %d B)" % (len(new_named.encode()), len(named.encode())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

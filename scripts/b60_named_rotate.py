#!/usr/bin/env python3
"""b60_named_rotate.py — rotate the settled FULL NAMED block ## M248/M249 VERBATIM to
docs/named-archive-b60-m248-m249-rows.md to make headroom for the ## B60 block.

    python3 scripts/b60_named_rotate.py           # rotate (idempotent)
    python3 scripts/b60_named_rotate.py --verify  # sha1 + bidirectional token coverage
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b60-m248-m249-rows.md")
TAG = "M248/M249"
PATH_RE = re.compile(r"(?:evidence|scripts|sim|docs)/[A-Za-z0-9_./-]+(?:[:0-9,-]+)?")
HEADER = ("# NAMED.md block %s - ROTATED VERBATIM (byte-exact) by scripts/b60_named_rotate.py "
          "(s348 lane b42, B60)\n\n" % TAG)


def sha1(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


def find_block(text):
    lines = text.splitlines(keepends=True)
    start = next((i for i, ln in enumerate(lines) if ln.startswith("## " + TAG + " ")), None)
    if start is None:
        return None
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
               len(lines))
    return "".join(lines[start:end])


def make_stub(body, digest):
    head = body.splitlines()[0][3 + len(TAG):].strip()
    head = re.sub(r"\s+", " ", head)[:140]
    out = ["## %s - ROTATED VERBATIM to `docs/named-archive-b60-m248-m249-rows.md` "
           "(sha1 `%s`, %d B): %s. One line per archived claim:"
           % (TAG, digest, len(body.encode()), head)]
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if l.startswith("| ") and not l.startswith("| claim") and not l.startswith("|---"):
            cells = [c.strip() for c in l.strip("|").split("|")]
            claim = cells[0][:130] if cells else ""
            conf = cells[-1][:16] if len(cells) >= 3 else ""
            if claim:
                out.append("- " + claim + (" [" + conf + "]" if conf else ""))
        elif l.startswith("- ") and not l.startswith("- path tokens:"):
            out.append(l[:150])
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
    body = find_block(named)
    if a.verify:
        if body is None or "ROTATED VERBATIM" not in body:
            print("FAIL block still full in NAMED")
            return 1
        arch = open(ARCHIVE, encoding="utf-8").read()
        m = re.search(r"~~~%s\n(.*?)~~~%s" % (re.escape(TAG), re.escape(TAG)), arch, re.S)
        if not m:
            print("FAIL archive sentinel")
            return 1
        got = m.group(1)
        stub = find_block(named)
        if stub is None:
            print("FAIL stub missing")
            return 1
        d = sha1(got)
        ok = d in stub
        toks_a = set(PATH_RE.findall(got))
        toks_s = set(PATH_RE.findall(stub))
        missing = sorted(toks_a - toks_s)
        print("archive %s sha1 %s (%d B) stub_cites=%s missing_tokens=%d"
              % (TAG, d, len(got.encode()), ok, len(missing)))
        return 0 if ok and not missing else 1
    if body is None or "ROTATED VERBATIM" in body:
        print("already rotated (stub present)")
        return 0
    d = sha1(body)
    stub = make_stub(body, d)
    arch = HEADER + "~~~%s\n%s~~~%s\n" % (TAG, body, TAG)
    open(ARCHIVE, "w", encoding="utf-8").write(arch)
    named2 = named.replace(body, stub, 1)
    open(NAMED, "w", encoding="utf-8").write(named2)
    print("rotated %s: %d B -> stub %d B; sha1 %s; NAMED %d -> %d B"
          % (TAG, len(body.encode()), len(stub.encode()), d,
             len(named.encode()), len(named2.encode())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

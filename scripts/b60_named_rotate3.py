#!/usr/bin/env python3
"""b60_named_rotate3.py — rotate settled FULL NAMED blocks ## B5 and ## B6 VERBATIM to
docs/named-archive-b60-b5-b6-rows.md (headroom for the ## B60 block after review fixes).
    python3 scripts/b60_named_rotate3.py [--verify]
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b60-b5-b6-rows.md")
TAGS = ["B5", "B6"]
PATH_RE = re.compile(r"(?:evidence|scripts|sim|docs)/[A-Za-z0-9_./-]+(?:[:0-9,-]+)?")
HEADER = ("# NAMED.md blocks B5 and B6 - ROTATED VERBATIM (byte-exact) by scripts/b60_named_rotate3.py "
          "(s348 lane b42, B60 review headroom)\n\n")


def sha1(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


def find_block(text, tag):
    lines = text.splitlines(keepends=True)
    start = next((i for i, ln in enumerate(lines) if ln.startswith("## " + tag + " ")), None)
    if start is None:
        return None
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
               len(lines))
    return "".join(lines[start:end])


def make_stub(tag, body, digest):
    head = body.splitlines()[0][3 + len(tag):].strip()
    head = re.sub(r"\s+", " ", head)[:140]
    out = ["## %s - ROTATED VERBATIM to `docs/named-archive-b60-b5-b6-rows.md` "
           "(sha1 `%s`, %d B): %s. One line per archived claim:" % (tag, digest,
                                                                   len(body.encode()), head)]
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
    if a.verify:
        arch = open(ARCHIVE, encoding="utf-8").read()
        for tag in TAGS:
            m = re.search(r"~~~%s\n(.*?)~~~%s" % (re.escape(tag), re.escape(tag)), arch, re.S)
            stub = find_block(named, tag)
            if not m or stub is None or "ROTATED VERBATIM" not in stub:
                print("FAIL %s" % tag)
                return 1
            got = m.group(1)
            d = sha1(got)
            missing = sorted(set(PATH_RE.findall(got)) - set(PATH_RE.findall(stub)))
            print("%s sha1 %s (%d B) stub_cites=%s missing_tokens=%d"
                  % (tag, d, len(got.encode()), d in stub, len(missing)))
            if d not in stub or missing:
                return 1
        return 0
    blocks = {tag: find_block(named, tag) for tag in TAGS}
    if all(b is None or "ROTATED VERBATIM" in b for b in blocks.values()):
        print("already rotated (stubs present)")
        return 0
    arch_parts = [HEADER]
    for tag in TAGS:
        body = blocks[tag]
        if body is None or "ROTATED VERBATIM" in body:
            continue
        d = sha1(body)
        stub = make_stub(tag, body, d)
        arch_parts.append("~~~%s\n%s~~~%s\n" % (tag, body, tag))
        named = named.replace(body, stub, 1)
        print("rotated %s: %d B -> stub %d B sha1 %s"
              % (tag, len(body.encode()), len(stub.encode()), d))
    open(ARCHIVE, "w", encoding="utf-8").write("".join(arch_parts))
    open(NAMED, "w", encoding="utf-8").write(named)
    print("NAMED now %d B" % len(named.encode()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

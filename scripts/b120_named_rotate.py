#!/usr/bin/env python3
"""b120_named_rotate.py - rotate NAMED.md settled full blocks VERBATIM to an archive.

NAMED.md sits at 249,984/250,000 B; B120 needs room for its own block, so three
settled full blocks (not stubs, not footing-cited rows B39/B34/B35/M327/M310/
M368/M354) are moved BYTE-FOR-BYTE (including trailing blank lines) into
docs/named-archive-b120-b113-b115-b111-rows.md between ~~~<tag> sentinels and
replaced by one-line-per-claim stubs keeping every evidence/scripts/sim/docs
path token AND every abbreviated evidence anchor (`:5`, `:14,16`, ...).
TAGS: B113 (842 B), B115 (704 B), B111 (818 B).

  python3 scripts/b120_named_rotate.py            # rotate (idempotent)
  python3 scripts/b120_named_rotate.py --restub   # rebuild stubs from archive
  python3 scripts/b120_named_rotate.py --verify   # sha1 + path + anchor coverage
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b120-rows.md")
ARCHIVE_REL = "docs/named-archive-b120-rows.md"
TAGS = ["B113", "B115", "B111", "B61", "B75", "B88", "B79", "B99", "B73",
        "M287", "M286", "B72", "B97", "B81", "M309", "M364", "B101"]
HEADER = ("# NAMED.md settled blocks - ROTATED VERBATIM (byte-exact) by "
          "scripts/b120_named_rotate.py (s358 B120 merge headroom)\n\n")
PATH_RE = re.compile(r"(?:evidence|scripts|sim|docs)/[A-Za-z0-9_./-]+(?:[:0-9,-]+)?")
ANCHOR_RE = re.compile(r"(?<![A-Za-z0-9_]):\d+(?:[-,]\d+)*")


def sha1(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


def find_block(text, tag):
    lines = text.splitlines(keepends=True)
    start = None
    for i, ln in enumerate(lines):
        if ln.startswith("## " + tag + " "):
            start = i
            break
    if start is None:
        return None
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
               len(lines))
    return "".join(lines[start:end])


def _claims(body):
    out = []
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if l.startswith("|"):
            cells = [c.strip() for c in l.strip("|").split("|")]
            if not cells or cells[0].lower() == "claim" or set(cells[0]) <= set("-: "):
                continue
            ev = "|".join(cells[1:-1]) if len(cells) >= 3 else ""
            out.append((cells[0], ev, cells[-1] if len(cells) >= 3 else ""))
        elif l.startswith("- "):
            out.append((l[2:].strip(), "", ""))
    return out


def make_stub(tag, body, digest):
    head = re.sub(r"\s+", " ", body.splitlines()[0][3 + len(tag):]).strip()[:75]
    out = ["## %s - ROTATED VERBATIM `%s` sha1 `%s` %d B: %s. claims:"
           % (tag, ARCHIVE_REL, digest, len(body.encode()), head)]
    for claim, ev, conf in _claims(body):
        anc = ANCHOR_RE.findall(claim + " " + ev)
        t = claim[:70].strip()
        lost = [a for a in anc if a not in t]
        if lost:
            t += " anc " + " ".join(lost)
        out.append("- " + t + ((" [" + conf + "]") if conf else ""))
    have = set(PATH_RE.findall("\n".join(out)))
    extra = [x for x in dict.fromkeys(PATH_RE.findall(body)) if x not in have]
    if extra:
        out.append("- paths " + " ".join(extra))
    hanc = set(ANCHOR_RE.findall("\n".join(out)))
    exta = [x for x in dict.fromkeys(ANCHOR_RE.findall(body)) if x not in hanc]
    if exta:
        out.append("- anc " + " ".join(exta))
    out += ["", ""]
    return "\n".join(out)


def archived(arch, tag):
    m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (tag, tag), arch, re.S)
    return m.group(1) if m else None


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--restub", action="store_true")
    a = ap.parse_args(argv)
    named = open(NAMED, encoding="utf-8").read()
    if a.verify:
        if not os.path.exists(ARCHIVE):
            print("VERIFY FAIL: archive missing")
            return 1
        arch = open(ARCHIVE, encoding="utf-8").read()
        ok = True
        for tag in TAGS:
            body = archived(arch, tag)
            stub = find_block(named, tag)
            if body is None or stub is None:
                print("FAIL: missing archive sentinel or NAMED block for %s" % tag)
                ok = False
                continue
            ms = re.search(r"sha1 `([0-9a-f]{40})`", stub)
            same = bool(ms and ms.group(1) == sha1(body)) and "ROTATED VERBATIM" in stub
            bt, st = set(PATH_RE.findall(body)), set(PATH_RE.findall(stub))
            ba, sa_ = set(ANCHOR_RE.findall(body)), set(ANCHOR_RE.findall(stub))
            cov = bt <= st and ba <= sa_
            print("%s %s sha1 %s stub %s paths %d/%d anchors %d/%d coverage %s"
                  % ("ok  " if same and cov else "FAIL", tag, sha1(body), same,
                     len(bt - st), len(bt), len(ba - sa_), len(ba), cov))
            ok = ok and same and cov
        print("VERIFY %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1
    if a.restub:
        arch = open(ARCHIVE, encoding="utf-8").read()
        new = named
        for tag in TAGS:
            body = archived(arch, tag)
            stub = find_block(new, tag)
            if body is None or stub is None:
                continue
            sb = make_stub(tag, body, sha1(body))
            new = new.replace(stub, sb, 1)
            print("restub %s %d -> %d B" % (tag, len(stub.encode()), len(sb.encode())))
        with open(NAMED, "w", encoding="utf-8") as fh:
            fh.write(new)
        print("NAMED %d -> %d B" % (len(named.encode()), len(new.encode())))
        return 0
    bodies = {}
    for tag in TAGS:
        body = find_block(named, tag)
        if body is None:
            print("already rotated / absent: %s" % tag)
            continue
        if "ROTATED VERBATIM" in body.splitlines()[0]:
            print("already a stub: %s" % tag)
            continue
        bodies[tag] = (body, make_stub(tag, body, sha1(body)))
        print("rotate %s %d B -> stub %d B" % (tag, len(body.encode()),
                                               len(bodies[tag][1].encode())))
    if not bodies:
        return 0
    with open(ARCHIVE, "w", encoding="utf-8") as fh:
        fh.write(HEADER)
        for tag in TAGS:
            if tag in bodies:
                fh.write("~~~%s\n" % tag)
                fh.write(bodies[tag][0])
                fh.write("~~~%s\n" % tag)
    new = named
    for tag, (body, sb) in bodies.items():
        new = new.replace(body, sb, 1)
    with open(NAMED, "w", encoding="utf-8") as fh:
        fh.write(new)
    print("NAMED %d -> %d B" % (len(named.encode()), len(new.encode())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

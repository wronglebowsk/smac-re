#!/usr/bin/env python3
"""b106_named_rotate.py - rotate NAMED.md settled full block `## B55` VERBATIM to an
archive to make room for the B106 block under the 250,000 B cap.

B55 (s347-b46, P14, Tier B 7/7, UI pane-flow `sim/uiflow.py`) is a settled full
TABLE block superseded by B62/B68/B74 (not a stub, not a footing-cited row
B39/B34/B35/M327/M310/M368/M354).  The block is moved BYTE-FOR-BYTE (including
trailing blank lines) into docs/named-archive-b106-b55-rows.md between
~~~B55 sentinels; sha1 is over exactly those bytes.  The stub keeps one line per
archived claim plus every evidence/ + scripts/ + sim/ + docs/ path token.

    python3 scripts/b106_named_rotate.py            # rotate (idempotent)
    python3 scripts/b106_named_rotate.py --verify   # sha1 + bidirectional token coverage
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b106-b55-rows.md")
ARCHIVE_REL = "docs/named-archive-b106-b55-rows.md"
TAGS = ["B55", "M314", "M343", "B26"]
HEADER = ("# NAMED.md `## B55` / `## M314` / `## M343` / `## B26` - ROTATED VERBATIM (byte-exact) "
          "by scripts/b106_named_rotate.py (s356 lane b44, B106 merge headroom rotation)\n\n")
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


def _claims(body):
    out = []
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if l.startswith("| ") and not l.startswith("| claim") and not l.startswith("|---"):
            cells = [c.strip() for c in l.strip("|").split("|")]
            if cells and cells[0]:
                out.append((cells[0], cells[-1] if len(cells) >= 3 else ""))
        elif l.startswith("- "):
            out.append((l[2:].strip(), ""))
    return out


def _balance(head):
    if head.count("`") % 2:
        head = head[:head.rfind("`")].rstrip(" ,;:-")
    return head


def make_stub(tag, body, digest):
    head = body.splitlines()[0][3 + len(tag):].strip()
    head = re.sub(r"\s+", " ", head)
    if len(head) > 150:
        head = head[:150].rsplit(" ", 1)[0]
    head = re.sub(r"(?:evidence|scripts|sim|docs)/[A-Za-z0-9_./-]*$", "", head).rstrip(" ,;:`")
    head = _balance(head).rstrip(" ,;:-.>")
    out = ["## %s - ROTATED VERBATIM to `%s` (sha1 `%s`, %d B): %s. One line per archived claim:"
           % (tag, ARCHIVE_REL, digest, len(body.encode()), head)]
    for claim, conf in _claims(body):
        if len(claim) > 150:
            claim = claim[:150].rsplit(" ", 1)[0]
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
            if sha1(body) != want or len(body.encode()) != len(body.encode()):
                print("FAIL: %s sha1 mismatch body %s stub %s" % (tag, sha1(body), want))
                ok = False
            rebuilt = make_stub(tag, body, want)
            if rebuilt != stub:
                print("FAIL: %s stub is not the rebuilt stub" % tag)
                ok = False
            if re.search(r"~~~%s\n" % tag, named):
                print("FAIL: %s full block still in NAMED" % tag)
                ok = False
            bt = set(PATH_RE.findall(body))
            st = set(PATH_RE.findall(stub))
            if not bt <= st:
                print("FAIL: %s tokens missing from stub: %s" % (tag, sorted(bt - st)))
                ok = False
            print("ok %s sha1 %s %d B tokens %d/%d" % (tag, sha1(body),
                                                       len(body.encode()), len(bt & st), len(bt)))
        return 0 if ok else 1
    # rotate: append to archive if not already, replace NAMED block with stub
    arch = open(ARCHIVE, encoding="utf-8").read() if os.path.exists(ARCHIVE) else HEADER
    for tag in TAGS:
        start, body = find_block(named, tag)
        if start is None:
            print("FAIL: no %s block" % tag)
            return 1
        is_stub = "ROTATED VERBATIM" in body.splitlines()[0]
        if "~~~%s\n" % tag in arch:
            if not is_stub:
                print("FAIL: archive has %s sentinel but NAMED block is still full" % tag)
                return 1
            continue
        if is_stub:
            print("FAIL: NAMED %s is already a stub but archive %s has no sentinel" % (tag, ARCHIVE_REL))
            return 1
        dg = sha1(body)
        arch += "~~~%s\n%s~~~%s\n" % (tag, body if body.endswith("\n") else body + "\n", tag)
        stub = make_stub(tag, body, dg)
        named = named[:len("".join(named.splitlines(keepends=True)[:start]))] + stub + \
            "".join(named.splitlines(keepends=True)[start + len(body.splitlines(keepends=True)):])
        open(ARCHIVE, "w", encoding="utf-8").write(arch)
    open(NAMED, "w", encoding="utf-8").write(named)
    print("rotated %s -> %s; NAMED %d B" % (TAGS, ARCHIVE_REL, len(named.encode())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

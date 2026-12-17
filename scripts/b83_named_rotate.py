#!/usr/bin/env python3
"""b83_named_rotate.py - rotate NAMED.md's settled `## B28` block VERBATIM to an archive to
give B83 (s352 lane b44) registry headroom (NAMED 249,849 B; B83 block <= 850 B).

The B28 block (s316 BUILD: the UPKEEP FEEDER executable on base records, 7 table rows,
settled) is full (not a stub), not a footing-cited row (B39/B34/B35/M327/M310/M368/M354).
The block is moved BYTE-FOR-BYTE (including trailing blank lines) into
docs/named-archive-b83-rows.md between ~~~B28 sentinels; the sha1 is over exactly those
bytes.  The stub keeps one line per archived claim plus every evidence/ + scripts/ + sim/ +
docs/ path token.

    python3 -u scripts/b83_named_rotate.py            # rotate (idempotent)
    python3 -u scripts/b83_named_rotate.py --verify   # sha1 + token coverage, writes evidence
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b83-rows.md")
ARCHIVE_REL = "docs/named-archive-b83-rows.md"
EVID = os.path.join(ROOT, "evidence", "b83_named_rotate.txt")
TAGS = ["B28"]
PINNED = {"B28": "151d01022765ab8868bf9e7ce322718b11a883c6"}
HEADER = ("# NAMED.md `## B28` - ROTATED VERBATIM (byte-exact) by scripts/b83_named_rotate.py "
          "(s352 lane b44, B83 headroom rotation)\n\n")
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


def _balance(head):
    if head.count("`") % 2:
        cut = head.rfind("`")
        head = head[:cut].rstrip(" ,;:-")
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
    for ln in body.splitlines()[1:]:
        l = ln.rstrip()
        if l.startswith("| ") and not l.startswith("| claim") and not l.startswith("|---"):
            cells = [c.strip() for c in l.strip("|").split("|")]
            claim = cells[0] if cells else ""
            if len(claim) > 150:
                claim = claim[:150].rsplit(" ", 1)[0]
            if claim.count("`") % 2:
                claim = claim[:claim.rfind("`")].rstrip(" ,;:-")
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
    ap.add_argument("--rebuild", action="store_true")
    a = ap.parse_args(argv[1:])
    named = open(NAMED, encoding="utf-8").read()

    if a.rebuild:
        arch = open(ARCHIVE, encoding="utf-8").read()
        bad = False
        for tag in TAGS:
            m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (tag, tag), arch, re.S)
            _s, stub = find_block(named, tag)
            if m and stub and "ROTATED VERBATIM to `%s`" % ARCHIVE_REL in stub.splitlines()[0]:
                ms = re.search(r"sha1 `([0-9a-f]{40})`", stub)
                got = sha1(m.group(1))
                if ms is None or got != ms.group(1):
                    print("REFUSE rebuild %s: archive sha1 %s != stub %s"
                          % (tag, got, ms.group(1) if ms else None))
                    bad = True
                    continue
                named = named.replace(stub, m.group(1), 1)
                print("restored %s from archive (%d B, sha1 %s matches stub)"
                      % (tag, len(m.group(1).encode()), got))
        if bad:
            return 1
        open(NAMED, "w", encoding="utf-8").write(named)
        os.remove(ARCHIVE)
        print("archive removed; rerun without --rebuild to rotate")
        return 0

    if a.verify:
        arch = open(ARCHIVE, encoding="utf-8").read()
        ok, rows = True, []
        for tag in TAGS:
            m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (tag, tag), arch, re.S)
            if not m:
                rows.append("FAIL: archive has no %s sentinel pair" % tag)
                ok = False
                continue
            body = m.group(1)
            _s, stub = find_block(named, tag)
            if stub is None:
                rows.append("FAIL: no %s block in NAMED" % tag)
                ok = False
                continue
            ms = re.search(r"sha1 `([0-9a-f]{40})`", stub)
            want = ms.group(1) if ms else None
            got = sha1(body)
            pinned = PINNED.get(tag)
            btok, stok = set(PATH_RE.findall(body)), set(PATH_RE.findall(stub))
            lost = sorted(btok - stok)
            invented = sorted(stok - btok - {ARCHIVE_REL})
            nclaims = sum(1 for ln in body.splitlines()
                          if ln.startswith("| ") and not ln.startswith("| claim")
                          and not ln.startswith("|---"))
            nbul = sum(1 for ln in stub.splitlines() if ln.startswith("- "))
            confs = [c[-1].strip() for c in
                     (ln.strip("|").split("|") for ln in body.splitlines()
                      if ln.startswith("| ") and not ln.startswith("| claim")
                      and not ln.startswith("|---"))
                     if len(c) >= 3]
            lost_cites = [c for c in confs if ("[" + c + "]") not in stub]
            bad_ticks = [ln for ln in stub.splitlines() if ln.count("`") % 2]
            rows.append("%s: archived %d B  sha1 computed %s stub %s pinned %s matches=%s/%s  "
                        "tokens body %d stub %d lost %d invented %d  claims archived %d "
                        "stub-bullets %d citations lost %d unbounded-ticks %d"
                        % (tag, len(body.encode()), got, want, pinned,
                           got == want, got == pinned, len(btok), len(stok), len(lost),
                           len(invented), nclaims, nbul, len(lost_cites), len(bad_ticks)))
            if lost:
                rows.append("   LOST: %r" % lost)
            if invented:
                rows.append("   INVENTED: %r" % invented)
            if lost_cites:
                rows.append("   LOST CITES: %r" % lost_cites)
            if bad_ticks:
                rows.append("   ODD TICKS: %r" % bad_ticks)
            ok = (ok and got == want and pinned is not None and got == pinned and not lost
                  and not invented and nbul >= nclaims and not lost_cites and not bad_ticks)
        rows.append("VERIFY %s" % ("PASS" if ok else "FAIL"))
        body_out = "\n".join(rows) + "\n"
        print(body_out, end="")
        with open(EVID, "w", encoding="utf-8") as fh:
            fh.write(body_out)
        return 0 if ok else 1

    if not (os.path.exists(ARCHIVE) and "~~~%s" % TAGS[0] in open(ARCHIVE, encoding="utf-8").read()):
        arch_parts = [HEADER]
        new_named = named
        for tag in TAGS:
            _s, blk = find_block(new_named, tag)
            if blk is None:
                print("skip %s (no block)" % tag)
                continue
            if "ROTATED VERBATIM to `%s`" % ARCHIVE_REL in blk.splitlines()[0]:
                print("skip %s (already a stub)" % tag)
                continue
            body = blk
            digest = sha1(body)
            stub = make_stub(tag, body, digest)
            arch_parts.append("~~~%s\n" % tag + body + "~~~%s\n" % tag)
            new_named = new_named.replace(blk, stub, 1)
            print("rotated %s: %d B -> %d B stub, sha1 %s"
                  % (tag, len(body.encode()), len(stub.encode()), digest))
        open(ARCHIVE, "w", encoding="utf-8").write("".join(arch_parts))
        open(NAMED, "w", encoding="utf-8").write(new_named)
        print("NAMED.md %d B (was %d B)" % (len(new_named.encode()), len(named.encode())))
    else:
        print("archive exists; nothing to rotate (run --verify)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

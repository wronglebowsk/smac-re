#!/usr/bin/env python3
"""b45_named_rotate4.py - move NAMED.md's settled `## M285` block VERBATIM into
`docs/named-archive-b45-m285-rows.md` and leave a one-line-per-claim stub in NAMED.

After the merge with B50 (and the M354 rotation of b45_named_rotate.py) NAMED.md was
250,579 B (> the 250,000 B cap); M285 (MEASURED-NEGATIVE production-chooser identity w/ falsifier, s229 static 5/5, zero
box, no footing citation) is settled and gives the headroom back after the B47/B49 merges.
The rotated text is byte-for-byte what NAMED carried; the stub keeps one line per claim
plus every evidence/scripts/sim path token the block carried.

    python3 scripts/b45_named_rotate4.py            # rotate (idempotent)
    python3 scripts/b45_named_rotate4.py --verify   # sha1 byte-exactness + claim tokens
"""
import argparse
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b45-m285-rows.md")
HEAD = "## M285 "
TAG = "M285"
HEADER = ("# NAMED.md `## M285` - ROTATED VERBATIM (byte-exact) by scripts/b45_named_rotate4.py "
          "(s346, B45)\n\n")
PATH_RE = re.compile(r"(?:evidence|scripts|sim)/[A-Za-z0-9_./-]+(?:[:0-9,-]+)?")


def sha1(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


def block(text, head=HEAD):
    lines = text.splitlines(keepends=True)
    start = next(i for i, ln in enumerate(lines) if ln.startswith(head))
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    return "".join(lines[start:end])


def make_stub(body, digest):
    rows = []
    for ln in body.splitlines():
        if ln.startswith("| ") and not ln.startswith("| claim") and not ln.startswith("|---"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if len(cells) >= 3:
                rows.append("- %s [%s]" % (cells[0][:130], cells[-1][:40]))
    toks = sorted(set(PATH_RE.findall(body)))
    out = ["## %s - ROTATED VERBATIM to `docs/named-archive-b45-m285-rows.md` (sha1 `%s`, %d B): "
           "M285 = the MEASURED-NEGATIVE production-chooser identity w/ falsifier (s229, static 5/5). "
           "One line per archived claim:" % (TAG, digest, len(body.encode()))]
    out += rows
    out.append("- tokens: " + " ".join("`%s`" % t for t in toks))
    out.append("")
    out.append("")
    return "\n".join(out)


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args(argv)
    named = open(NAMED, encoding="utf-8").read()

    if args.verify:
        arch = open(ARCHIVE, encoding="utf-8").read()
        m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (TAG, TAG), arch, re.S)
        if not m:
            print("FAIL: archive has no %s sentinel pair" % TAG)
            return 1
        body = m.group(1)
        stub = block(named)
        ms = re.search(r"sha1 `([0-9a-f]{40})`", stub)
        ok = bool(ms) and sha1(body) == ms.group(1)
        print("%s: archived %d B sha1 %s == stub sha1 %s -> %s"
              % (TAG, len(body.encode()), sha1(body), ms.group(1) if ms else None, ok))
        toks = [l.split("tokens: ", 1)[1] for l in stub.splitlines() if "tokens: " in l]
        missing_toks = []
        if toks:
            for tok in re.findall(r"`([^`]+)`", toks[0]):
                if tok not in arch:
                    missing_toks.append(tok)
        rows = [ln for ln in body.splitlines()
                if ln.startswith("| ") and not ln.startswith("| claim") and not ln.startswith("|---")]
        claims = [ln for ln in stub.splitlines() if ln.startswith("- ") and "tokens:" not in ln]
        missing = [r for r in rows if r.strip("|").split("|")[0].strip()[:40] not in stub]
        cov = (not missing) and len(claims) == len(rows)
        print("%s rows: archived %d, stub claim lines %d, missing %d, token misses %d -> %s"
              % (TAG, len(rows), len(claims), len(missing), len(missing_toks), cov))
        ok = ok and cov and not missing_toks
        print("VERIFY %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1

    if os.path.exists(ARCHIVE) and "ROTATED VERBATIM to `docs/named-archive-b45-m285-rows.md`" in named:
        print("already rotated; nothing to do (run --verify)")
        return 0
    body = block(named).rstrip("\n") + "\n"
    digest = sha1(body)
    stub = make_stub(body, digest)
    open(ARCHIVE, "w", encoding="utf-8").write(
        HEADER + "~~~%s\n" % TAG + body + "~~~%s\n" % TAG)
    new_named = named.replace(block(named), stub, 1)
    open(NAMED, "w", encoding="utf-8").write(new_named)
    print("rotated %s: %d B -> %d B stub, sha1 %s" % (TAG, len(body.encode()),
                                                      len(stub.encode()), digest))
    print("NAMED.md %d B (was %d B)" % (len(new_named.encode()), len(named.encode())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

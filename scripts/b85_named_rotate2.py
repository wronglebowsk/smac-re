#!/usr/bin/env python3
"""b85_named_rotate2.py - second headroom rotation for B85: NAMED.md `## M325`
(s299-chain2, full table block, settled, not a footing-cited row) moved
VERBATIM into docs/named-archive-b85-m325-rows.md.  Reuses make_stub from
b85_named_rotate.py (same VERBATIM/sha1/token rules).

    python3 scripts/b85_named_rotate2.py            # rotate
    python3 scripts/b85_named_rotate2.py --verify   # sha1 + token coverage
"""
import hashlib
import importlib.util
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b85-m325-rows.md")
ARCHIVE_REL = "docs/named-archive-b85-m325-rows.md"
TAG = "M325"
HEADER = ("# NAMED.md `## M325` - ROTATED VERBATIM (byte-exact) by "
          "scripts/b85_named_rotate2.py (s352 lane b42, B85 headroom)\n\n")

spec = importlib.util.spec_from_file_location(
    "rot1", os.path.join(ROOT, "scripts", "b85_named_rotate.py"))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
R.ARCHIVE_REL = ARCHIVE_REL


def main(argv):
    named = open(NAMED, encoding="utf-8").read()
    if "--verify" in argv:
        if not os.path.exists(ARCHIVE):
            print("FAIL: archive missing")
            return 1
        arch = open(ARCHIVE, encoding="utf-8").read()
        m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (TAG, TAG), arch, re.S)
        _s, stub = R.find_block(named, TAG)
        body = m.group(1)
        got = hashlib.sha1(body.encode()).hexdigest()
        want = re.search(r"sha1 `([0-9a-f]{40})`", stub).group(1)
        btok = set(R.PATH_RE.findall(body))
        stok = set(R.PATH_RE.findall(stub))
        lost = sorted(btok - stok)
        invented = sorted(stok - btok - {ARCHIVE_REL})
        nclaims = sum(1 for ln in body.splitlines() if ln.startswith("| ")
                      and not ln.startswith("| claim")
                      and not ln.startswith("|---"))
        nbul = sum(1 for ln in stub.splitlines() if ln.startswith("- "))
        confs = [c[-1].strip() for c in
                 (ln.strip("|").split("|") for ln in body.splitlines()
                  if ln.startswith("| ") and not ln.startswith("| claim")
                  and not ln.startswith("|---")) if len(c) >= 3]
        lost_cites = [c for c in confs if ("[" + c + "]") not in stub]
        bad_ticks = [ln for ln in stub.splitlines() if ln.count("`") % 2]
        head = stub.splitlines()[0].split("):", 1)[-1].strip()
        head_ok = bool(head) and not head.startswith(".")
        ok = (got == want and not lost and not invented and nbul >= nclaims
              and not lost_cites and not bad_ticks and head_ok)
        print("%s: archived %d B sha1 %s stub %s match=%s tokens lost %d "
              "invented %d claims %d bullets %d lost_cites %d bad_ticks %d "
              "head_nonempty=%s" % (
                  TAG, len(body.encode()), got, want, got == want, len(lost),
                  len(invented), nclaims, nbul, len(lost_cites),
                  len(bad_ticks), head_ok))
        print("VERIFY %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1
    _s, blk = R.find_block(named, TAG)
    if blk is None:
        print("no M325 block")
        return 1
    if "ROTATED VERBATIM to `%s`" % ARCHIVE_REL in blk.splitlines()[0]:
        print("already rotated")
        return 0
    digest = hashlib.sha1(blk.encode()).hexdigest()
    stub = R.make_stub(TAG, blk, digest)
    open(ARCHIVE, "w", encoding="utf-8").write(
        HEADER + "~~~%s\n" % TAG + blk + "~~~%s\n" % TAG)
    open(NAMED, "w", encoding="utf-8").write(named.replace(blk, stub, 1))
    print("rotated %s: %d B -> %d B stub, sha1 %s; NAMED %d B" % (
        TAG, len(blk.encode()), len(stub.encode()), digest,
        len(named.replace(blk, stub, 1).encode())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

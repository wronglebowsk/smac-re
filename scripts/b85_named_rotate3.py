#!/usr/bin/env python3
"""b85_named_rotate3.py - third B85 headroom rotation: NAMED.md `## B12`
(s234 BUILD 12/12, MERGED #240, prose block, settled, not footing-cited) moved
VERBATIM into docs/named-archive-b85-b12-rows.md.

    python3 scripts/b85_named_rotate3.py            # rotate
    python3 scripts/b85_named_rotate3.py --verify   # sha1 + token coverage
"""
import hashlib
import importlib.util
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(ROOT, "NAMED.md")
ARCHIVE = os.path.join(ROOT, "docs", "named-archive-b85-b12-rows.md")
ARCHIVE_REL = "docs/named-archive-b85-b12-rows.md"
TAG = "B12"
HEADER = ("# NAMED.md `## B12` - ROTATED VERBATIM (byte-exact) by "
          "scripts/b85_named_rotate3.py (s352 lane b42, B85 headroom)\n\n")

spec = importlib.util.spec_from_file_location(
    "rot1", os.path.join(ROOT, "scripts", "b85_named_rotate.py"))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
R.ARCHIVE_REL = ARCHIVE_REL


def main(argv):
    named = open(NAMED, encoding="utf-8").read()
    if "--verify" in argv:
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
        bad_ticks = [ln for ln in stub.splitlines() if ln.count("`") % 2]
        head = stub.splitlines()[0].split("):", 1)[-1].strip()
        head_ok = bool(head) and not head.startswith(".")
        ok = (got == want and not lost and not invented and not bad_ticks
              and head_ok)
        print("%s: archived %d B sha1 %s stub %s match=%s lost %d invented %d "
              "bad_ticks %d head_nonempty=%s" % (
                  TAG, len(body.encode()), got, want, got == want, len(lost),
                  len(invented), len(bad_ticks), head_ok))
        print("VERIFY %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1
    if "--rebuild" in argv:
        if os.path.exists(ARCHIVE):
            arch = open(ARCHIVE, encoding="utf-8").read()
            m = re.search(r"~~~%s\n(.*?)~~~%s\n" % (TAG, TAG), arch, re.S)
            _s, stub = R.find_block(named, TAG)
            if m and stub:
                named = named.replace(stub, m.group(1), 1)
                open(NAMED, "w", encoding="utf-8").write(named)
                os.remove(ARCHIVE)
                print("restored %s from archive; rerun to re-rotate" % TAG)
                return 0
    _s, blk = R.find_block(named, TAG)
    if blk is None or "ROTATED VERBATIM to `%s`" % ARCHIVE_REL in blk.splitlines()[0]:
        print("nothing to rotate for %s" % TAG)
        return 1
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

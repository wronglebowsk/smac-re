#!/usr/bin/env python3
"""b89_named_rotate.py - rotate NAMED.md's settled `## M315` block VERBATIM to an archive to
give B89 (s353 lane b44) registry headroom after merging origin/main (NAMED was 250,791 B;
B89 block <= 850 B).  Reuses the b87 rotation engine (scripts/b87_named_rotate.py).

M315 (s284, STATIC, zero box; mutation-tested 29/29 post-review) is a settled FULL block and
not a footing-cited row (B39/B34/B35/M327/M310/M368/M354).  The block moves BYTE-FOR-BYTE into
docs/named-archive-b89-m315-rows.md between ~~~M315 sentinels; the stub keeps one line per
archived claim plus every path token.

    python3 scripts/b89_named_rotate.py            # rotate + verify
    python3 scripts/b89_named_rotate.py --verify   # verify only
"""
import contextlib
import importlib.util
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVE_REL = "docs/named-archive-b89-m315-rows.md"
EVID = os.path.join(ROOT, "evidence", "b89_named_rotate.txt")


def engine():
    spec = importlib.util.spec_from_file_location(
        "b87_rotate", os.path.join(ROOT, "scripts", "b87_named_rotate.py"))
    rot = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rot)
    rot.ARCHIVE = os.path.join(ROOT, ARCHIVE_REL)
    rot.ARCHIVE_REL = ARCHIVE_REL
    rot.TAGS = ["M315"]
    rot.HEADER = ("# NAMED.md `## M315` - ROTATED VERBATIM (byte-exact) by scripts/b89_named_rotate.py "
                  "(s353 lane b44, B89 headroom rotation)\n\n")
    return rot


def main(argv):
    rot = engine()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = rot.main([argv[0]] + [a for a in argv[1:] if a != "--verify"] if "--verify" in argv
                      else [argv[0]])
        if "--verify" not in argv:
            rc2 = rot.main([argv[0], "--verify"])
            rc = rc or rc2
    text = buf.getvalue()
    print(text, end="")
    with open(EVID, "w", encoding="utf-8") as fh:
        fh.write(text)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))

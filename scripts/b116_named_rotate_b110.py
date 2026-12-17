#!/usr/bin/env python3
"""b116_named_rotate_b110.py — rotate the settled FULL `## B110` NAMED.md block
VERBATIM to docs/named-archive-b116-b110-rows.md for extra B116 headroom
(reuses b116_named_rotate.py's machinery; idempotent; --verify checks sha1 + tokens)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b116_named_rotate as R

R.TAGS = ["B110"]
R.ARCHIVE = os.path.join(R.ROOT, "docs", "named-archive-b116-b110-rows.md")
R.ARCHIVE_REL = "docs/named-archive-b116-b110-rows.md"
R.HEADER = ("# NAMED.md `## B110` - ROTATED VERBATIM (byte-exact) by "
            "scripts/b116_named_rotate_b110.py (s357 lane b43, B116 headroom rotation)\n\n")

if __name__ == "__main__":
    sys.exit(R.main(sys.argv))

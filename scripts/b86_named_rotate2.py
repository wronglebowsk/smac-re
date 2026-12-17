#!/usr/bin/env python3
"""b86_named_rotate2.py - rotate NAMED.md `## B29` VERBATIM (B86 headroom, second rotation).

B29 (s319 BUILD, item table derived from alpha) is full, 1305 B, not footing-cited.
Reuses b86_named_rotate.py machinery with its own archive path.
    python3 scripts/b86_named_rotate2.py [--verify]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b86_named_rotate as R

R.ARCHIVE = os.path.join(R.ROOT, "docs", "named-archive-b86-b29-rows.md")
R.ARCHIVE_REL = "docs/named-archive-b86-b29-rows.md"
R.TAGS = ["B29"]
R.HEADER = ("# NAMED.md `## B29` - ROTATED VERBATIM (byte-exact) by scripts/b86_named_rotate2.py "
            "(s352 lane b41, B86 headroom rotation 2)\n\n")

if __name__ == "__main__":
    sys.exit(R.main(sys.argv))

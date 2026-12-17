#!/usr/bin/env python3
"""b76_named_rotate2.py — second B76 rotation: settled NAMED block M391 VERBATIM.

NAMED after rotating B37 and inserting the B76 block was over the 250,000 B fail cap;
M391 (s343-c4, STATIC 53/53, full block, not a stub and not a footing-cited row) moves
byte-exact to docs/named-archive-s351-b76-m391-rows.md with the same stub/token law.
"""
import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from scripts import b76_named_rotate as R  # noqa: E402

R.NAMED = os.path.join(ROOT, "NAMED.md")
R.ARCHIVE = os.path.join(ROOT, "docs", "named-archive-s351-b76-m391-rows.md")
R.TAGS = ["M391"]
R.HEADER = ("# NAMED.md block M391 - ROTATED VERBATIM (byte-exact) by scripts/b76_named_rotate2.py "
            "(s351 lane p0, B76)\n\n")
R.make_stub = (lambda tag, body, digest, _orig=R.make_stub: _orig(tag, body, digest)
               .replace("docs/named-archive-s351-b76-rows.md", "docs/named-archive-s351-b76-m391-rows.md"))

if __name__ == "__main__":
    sys.exit(R.main(sys.argv[1:]))

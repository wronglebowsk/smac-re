#!/usr/bin/env python3
"""b83_named_rotate2.py - second B83 headroom rotation: NAMED.md `## M346` VERBATIM.

Reuses the byte-exact rotation/verify logic of scripts/b83_named_rotate.py with the
module globals retargeted to the M346 block and its own archive/evidence files.

    python3 -u scripts/b83_named_rotate2.py            # rotate (idempotent)
    python3 -u scripts/b83_named_rotate2.py --verify   # sha1 + kernel pin, writes evidence
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b83_named_rotate as base  # noqa: E402

base.TAGS = ["M346"]
base.ARCHIVE = os.path.join(base.ROOT, "docs", "named-archive-b83-m346-rows.md")
base.ARCHIVE_REL = "docs/named-archive-b83-m346-rows.md"
base.EVID = os.path.join(base.ROOT, "evidence", "b83_named_rotate2.txt")
base.HEADER = ("# NAMED.md `## M346` - ROTATED VERBATIM (byte-exact) by "
               "scripts/b83_named_rotate2.py (s352 lane b44, B83 headroom rotation 2)\n\n")
base.PINNED = {"M346": "0a7ec04375d300d82d223b664560816f5456b336"}

if __name__ == "__main__":
    sys.exit(base.main(sys.argv))

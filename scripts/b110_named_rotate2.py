#!/usr/bin/env python3
"""b110_named_rotate2.py - rotate settled full NAMED blocks M389 and M347 VERBATIM to an archive
(docs/named-archive-b110-m389-rows.md) for B110 merge headroom (NAMED over 250,000 B
after B107 landed). Reuses the loader/verify logic of scripts/b110_named_rotate.py.

    python3 scripts/b110_named_rotate2.py [--verify]
"""
import importlib.util
import os
import sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("nr", os.path.join(R, "scripts", "b110_named_rotate.py"))
nr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nr)
nr.ARCHIVE = os.path.join(R, "docs", "named-archive-b110-m389-rows.md")
nr.ARCHIVE_REL = "docs/named-archive-b110-m389-rows.md"
nr.TAGS = ["M389", "M347", "M385", "M378", "M357", "M358", "M390", "M351", "M383", "M387", "M386", "M392", "M388", "M320", "M393", "M379", "B54", "B62", "B76"]
nr.HEADER = ("# NAMED.md `## M389` - ROTATED VERBATIM (byte-exact) by scripts/b110_named_rotate2.py "
             "(s356 lane b46, B110 merge headroom rotation)\n\n")
sys.exit(nr.main([sys.argv[0]] + sys.argv[1:]))

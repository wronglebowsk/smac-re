#!/usr/bin/env python3
"""B106 capture: objdump byte windows for the six live LCG draw sites.

One-time capture tool (needs the local game binary programs/terran.exe; NOT run by
sim.lcguse).  Writes evidence/b106_sites.txt with address, raw machine bytes and
objdump text for every window the byte-read gates decode.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "evidence", "b106_sites.txt")
BIN = os.path.join(ROOT, "programs", "terran.exe")
WINDOWS = (
    ("W1a", 0x58841A, 0x588430, "FUN_00585720"),   # bound producer: call FUN_00584640 -> [ebp-0x50]
    ("W1b", 0x588537, 0x5885CE, "FUN_00585720"),   # guard, push/call 0x588572, consumer cmp
    ("W2", 0x5EBB36, 0x5EBB74, "FUN_005ebb36"),    # whole function: loop + (0,0xffff)
    ("W3a", 0x519D3D, 0x519D81, "FUN_00519b00"),   # bound max(DAT_00985af4,100), call 0x519d4f, cmp
    ("W3b", 0x519DA6, 0x519DD8, "FUN_00519b00"),   # push 0x16, call 0x519db9, mov esi,eax
    ("W3c", 0x51A6E8, 0x51A725, "FUN_00519b00"),   # push 0x14, call 0x51a6f7, inc/store
    ("W3d", 0x51A814, 0x51A846, "FUN_00519b00"),   # ring loop cmp 9, fallback [ebp-0x20], table 0x67850c
    ("W4", 0x5AA030, 0x5AA25A, "FUN_005aa030"),    # whole function: candidate loop + (0,local_8+1)
)


def main():
    lines = ["B106  draw-use site byte windows (objdump -d -M intel programs/terran.exe; image base 0x400000)",
             "capture: python3 scripts/b106_capture_sites.py (needs local programs/terran.exe; NOT run by the accept)"]
    for tag, lo, hi, fn in WINDOWS:
        lines.append("window %s 0x%06x-0x%06x FN=%s" % (tag, lo, hi, fn))
        out = subprocess.check_output(
            ["objdump", "-d", "-M", "intel", "--start-address=0x%x" % lo,
             "--stop-address=0x%x" % hi, BIN], text=True)
        for ln in out.splitlines():
            s = ln.strip()
            if s and s[0] in "0123456789abcdef" and ":" in s and s.split(":", 1)[0].strip().isalnum():
                if s.split(":", 1)[0].strip() and all(c in "0123456789abcdef" for c in s.split(":", 1)[0].strip()):
                    lines.append("  " + s.replace("\t", "  "))
    lines.append("END")
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("wrote %s (%d lines)" % (OUT, len(lines)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

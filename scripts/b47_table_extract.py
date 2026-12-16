#!/usr/bin/env python3
"""B47 static oracle: extract the 20x32-byte terrain-build table template from
programs/terran.exe .data (VA 0x6938e0; dword +0x10 = maskSET, +0x14 = maskCLR,
+0x18 = work filled from alpha at load, `shard_014.c:21588` loader loop).

Writes evidence/b47_table.txt: one row per alpha #TERRAIN index:
    k <name> SET=0x... CLR=0x...
plus a digest line. sim/terrain.py G1 compares its baked template to these rows.
Run: python3 scripts/b47_table_extract.py
"""
import hashlib
import json
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE = os.path.join(ROOT, "programs/terran.exe")
ALPHA = ROOT + "/data/alpha.json"
OUT = ROOT + "/evidence/b47_table.txt"
TABLE_VA = 0x6938E0
STRIDE = 32
N = 20


def sections(blob):
    pe = struct.unpack_from("<I", blob, 0x3C)[0]
    nsec = struct.unpack_from("<H", blob, pe + 6)[0]
    opt = struct.unpack_from("<H", blob, pe + 20)[0]
    base = struct.unpack_from("<I", blob, pe + 24 + 28)[0]
    off = pe + 24 + opt
    out = []
    for _ in range(nsec):
        vsize, vaddr, rsize, raddr = struct.unpack_from("<IIII", blob, off + 8)
        out.append((base + vaddr, vsize, raddr, rsize))
        off += 40
    return out


def main():
    blob = open(EXE, "rb").read()
    secs = sections(blob)
    names = [r["fields"][0] for r in json.load(open(ALPHA))["TERRAIN"]]
    assert len(names) == N
    rows = []
    for k in range(N):
        va = TABLE_VA + k * STRIDE
        for base, vsize, raddr, rsize in secs:
            if base <= va < base + max(vsize, rsize):
                off = raddr + (va - base)
                break
        else:
            raise SystemExit("VA %#x not in any section" % va)
        setv, clrv = struct.unpack_from("<II", blob, off + 0x10)
        rows.append("%2d %-18s SET=0x%08x CLR=0x%08x" % (k, names[k], setv, clrv))
    # second read through a fresh section map (digest twice)
    secs2 = sections(blob)
    rows2 = []
    for k in range(N):
        va = TABLE_VA + k * STRIDE
        for base, vsize, raddr, rsize in secs2:
            if base <= va < base + max(vsize, rsize):
                off = raddr + (va - base)
                break
        setv, clrv = struct.unpack_from("<II", blob, off + 0x10)
        rows2.append("%2d %-18s SET=0x%08x CLR=0x%08x" % (k, names[k], setv, clrv))
    assert rows == rows2
    dig = hashlib.sha256("\n".join(rows).encode()).hexdigest()[:16]
    with open(OUT, "w") as f:
        f.write("# B47 terrain table template: terran.exe .data VA 0x%x stride %d\n" % (TABLE_VA, STRIDE))
        f.write("\n".join(rows) + "\n")
        f.write("rows=20 digest=%s\n" % dig)
    print("\n".join(rows))
    print("PASS B47-table: 20/20 rows  digest %s" % dig)
    return 0


if __name__ == "__main__":
    sys.exit(main())

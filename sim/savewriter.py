"""sim.savewriter - rung B8: write a .SAV-shaped image back from the sim state model.

BUILD_SPINE.md rung B8 (R2's save leg). Every layout constant is RECOMPUTED here (imported
from sim.save, applied independently): prefix 12 | state header 796 | own player 4 | block A
67,040 | block B 11,488 | small 32 | map-header struct 2,724 | grid W*H*22 | coarse region map
| 16,000 section | u32 count + count bytes | 3,584+26,624+4,096 | units 52n | bases 304m |
tail-to-EOF. A byte is either MODELED - composed from the state model: version word, record
counts, year@84, cur_player@800 (0x985DCC through the M242 block identity), turn_flags@60 bit 1
(the remaining bits are declared pass-through), own player@808, map dims inside the 2,724-B
struct, and each unit record's x/y - or a DECLARED PASS-THROUGH (blocks A/B, the small table,
the 16,000 section, the middles, the tail incl. the M-format trailer, the grid, the region map,
and the un-modeled bytes inside modeled records).

The rung's acceptance (sim.selftest --b8) arbitrates the two classes on the real bytes:
identity round-trip, the repo's own decoder re-reading the written image, mutation diffs that
land only in modeled spans at model values, and two rival writers that FAIL the same fit.
NO /proc, NO gdb, NO Wine.
"""
import argparse
import hashlib
import os
import struct
import sys

from . import save as so

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Modeled header fields, file offsets (M242: value at file 12 + (addr - 0x985ab8);
# addresses from scripts/smac_state.py: cur_player 0x985DCC, turn_flags 0x985AE8,
# year 0x985B00; the counts are sim.save's own constants).
OFF_TF = so.mem2file(0x985AE8)
OFF_COUNTS = so.mem2file(so.G_UNITS)
OFF_YEAR = so.mem2file(so.G_YEAR)
OFF_CUR = so.mem2file(0x985DCC)
OWN_OFF = so.OWN_OFF

TF_MODEL_BIT = 2  # the engine owns only "end-turn in progress" in that dword

MODELED_SPANS = None  # built at first use


def _u32(b, o):
    return struct.unpack_from("<I", b, o)[0]


def modeled_spans(extra=None):
    """Byte ranges the writer composes from the model (inside the header/own word).

    `extra` (rung B27) extends the list for a call that ALSO models block-A fields; called
    with no argument it returns exactly the pre-B27 list, so the older rungs' "every differing
    byte is modeled" gates keep their original strictness."""
    spans = [(OFF_TF, OFF_TF + 4), (OFF_COUNTS, OFF_COUNTS + 8), (OFF_YEAR, OFF_YEAR + 2),
             (OFF_CUR, OFF_CUR + 4), (OWN_OFF, OWN_OFF + 4),
             (so.MAP_HDR_OFF, so.MAP_HDR_OFF + 8)]
    return spans + list(extra or ())


def build_image(sv, year=None, cur=None, tf=None, moves=None, unit_len=None,
                lift_all=False, bases_override=None, orig_n_bases=None,
                append_units=None, block_writes=None, base_writes=None,
                unit_records=None):
    """Recompose the container. Defaults are the model values read from the loaded image,
    so an unmutated build is the identity map iff every layout constant is right.
    lift_all=True builds the rival 'pure re-emitter' (composes regions, lifts every byte);
    unit_len= is the rival with a perturbed record stride.
    append_units= grows the unit array by the given complete 52-B records (rung
    B12's written-image leg: only the units-count dword + the new records may
    differ from the original).
    unit_records= (rung B80) replaces the WHOLE unit array with the given complete
    52-B records (array may shrink, grow or reorder); it is mutually exclusive with
    moves/append_units and leaves every existing call byte-identical."""
    d = sv.data
    ulen = so.UNIT_LEN if unit_len is None else unit_len
    if unit_records is not None and (append_units or moves):
        raise ValueError("unit_records overrides moves/append_units")
    n_units = sv.n_units + (len(append_units) if append_units else 0)
    if unit_records is not None:
        n_units = len(unit_records)
    if bases_override is not None:
        n_bases = len(bases_override)
    else:
        n_bases = sv.n_bases
    year = sv.year if year is None else year
    cur = _u32(d, OFF_CUR) if cur is None else cur
    tf = _u32(d, OFF_TF) if tf is None else tf
    out = bytearray()
    # prefix 12 B, composed from constants
    out += so.MAGIC + bytes([so.MARKER]) + struct.pack("<I", sv.version)
    # state header 796 B: pass-through body, modeled fields composed from the model
    hdr = bytearray(d[so.HDR_OFF:so.HDR_OFF + so.HDR_LEN])
    if not lift_all:
        struct.pack_into("<II", hdr, OFF_COUNTS - so.HDR_OFF, n_units, n_bases)
        struct.pack_into("<H", hdr, OFF_YEAR - so.HDR_OFF, year)
        struct.pack_into("<I", hdr, OFF_CUR - so.HDR_OFF, cur)
        old = _u32(bytes(hdr), OFF_TF - so.HDR_OFF)
        struct.pack_into("<I", hdr, OFF_TF - so.HDR_OFF,
                         (old & ~TF_MODEL_BIT) | (tf & TF_MODEL_BIT))
    out += hdr
    # own player
    out += (struct.pack("<I", sv.own_player) if not lift_all
            else d[OWN_OFF:OWN_OFF + 4])
    # block A / block B / small table / map-header struct (dims modeled).
    # Block A stays a pass-through lift for every rung up to B27; `block_writes`
    # (rung B27) is the ledger's way of MODELING the fields it owns: a list of
    # (block-A-relative offset, signed dword). A write that would fall outside the
    # block is refused, never silently shifted.
    blk_a = bytearray(d[so.BLOCK_A_OFF:so.BLOCK_A_OFF + so.BLOCK_A_LEN])
    if block_writes and not lift_all:
        for off, val in block_writes:
            if not (0 <= off and off + 4 <= so.BLOCK_A_LEN):
                raise ValueError("block-A write at %d+4 escapes the %d B block"
                                 % (off, so.BLOCK_A_LEN))
            if not -0x80000000 <= int(val) < 0x80000000:
                raise ValueError("block-A write at %d is not a signed dword: %d" % (off, val))
            struct.pack_into("<i", blk_a, off, int(val))
    out += bytes(blk_a)
    out += d[so.BLOCK_B_OFF:so.BLOCK_B_OFF + so.BLOCK_B_LEN]
    out += d[so.SMALL_OFF:so.SMALL_OFF + so.SMALL_LEN]
    mh = bytearray(d[so.MAP_HDR_OFF:so.MAP_HDR_OFF + so.MAP_HDR_LEN])
    if not lift_all:
        struct.pack_into("<II", mh, 0, sv.width, sv.height)
    out += mh
    # grid (read-only model), coarse region map, 16,000 section, count + bytes, middles
    out += d[sv.grid_off:sv.grid_off + sv.grid_len]
    out += d[sv.trailer_off:sv.trailer_off + sv.region_bytes]
    out += d[sv.sec_off:sv.sec_off + so.SEC16000_LEN]
    out += struct.pack("<I", sv.count_len) + d[sv.count_off + 4:sv.count_off + 4
                                               + sv.count_len]
    mid = 3584 + 26624 + 4096
    m0 = sv.count_off + 4 + sv.count_len
    out += d[m0:m0 + mid]
    # unit array: lift each record, patch the modeled x/y from the model (+ moves),
    # then append any grown records (rung B12) verbatim after the originals
    uoff = sv.units_off
    for i in range(n_units):
        if unit_records is not None:
            rec = bytes(unit_records[i])
            if len(rec) != so.UNIT_LEN:
                raise ValueError("unit_records[%d] is %d B, need %d"
                                 % (i, len(rec), so.UNIT_LEN))
            out += rec
            continue
        if append_units and i >= sv.n_units:
            out += append_units[i - sv.n_units]
            continue
        rec = bytearray(d[uoff + ulen * i:uoff + ulen * (i + 1)])
        if not lift_all:
            x, y = rec[0:2], rec[2:4]
            if moves and i in moves:
                x, y = struct.pack("<H", moves[i][0]), struct.pack("<H", moves[i][1])
            rec[0:4] = x + y
        out += rec
    # base array: pass-through bodies unless bases_override is given (rung B10).
    # A grown ledger composes new 304-B records (x u16 +0, y u16 +2, faction +4/+5,
    # M282) and re-anchors the tail after the ORIGINAL count, so a founded image is
    # the original file with exactly BASE_LEN * grown records added.
    if bases_override is None:
        out += d[sv.bases_off:sv.bases_off + so.BASE_LEN * n_bases]
        out += d[sv.bases_off + so.BASE_LEN * n_bases:]
    else:
        orec = sv.n_bases if orig_n_bases is None else orig_n_bases
        if len(bases_override) < orec:
            raise ValueError("bases_override shorter than orig count %d" % orec)
        # rung B30: byte-granular writes into a base record the writer has already composed.
        # The completed-facility bitmap is a BYTE field, so the dword-shaped `block_writes`
        # hook cannot express it.  A write that escapes the record is refused, never shifted.
        bw = {}
        for (bi, roff, val) in (base_writes or ()):
            if not 0 <= int(bi) < len(bases_override):
                raise ValueError("base write on record %r outside 0..%d"
                                 % (bi, len(bases_override) - 1))
            if not 0 <= int(roff) < so.BASE_LEN:
                raise ValueError("base write at record+%r escapes the %d B record"
                                 % (roff, so.BASE_LEN))
            if not 0 <= int(val) < 256:
                raise ValueError("base write at +%r is not a byte: %r" % (roff, val))
            bw.setdefault(int(bi), []).append((int(roff), int(val)))
        for i in range(len(bases_override)):
            b = bases_override[i]
            if b.get("identity"):          # rung B23: emit the original verbatim
                if i in bw:
                    raise ValueError("base write on the IDENTITY record %d would be dropped" % i)
                out += d[sv.bases_off + so.BASE_LEN * i:
                         sv.bases_off + so.BASE_LEN * (i + 1)]
                continue
            if i < orec:
                rec = bytearray(d[sv.bases_off + so.BASE_LEN * i:
                                   sv.bases_off + so.BASE_LEN * (i + 1)])
            elif b.get("raw") is not None:  # rung B23: a recorded seed record
                raw = bytes(b["raw"])
                if len(raw) != so.BASE_LEN:
                    raise ValueError("raw seed must be %d B, got %d"
                                     % (so.BASE_LEN, len(raw)))
                rec = bytearray(raw)
            else:
                rec = bytearray(so.BASE_LEN)
            struct.pack_into("<H", rec, 0, int(b["x"]) % 0x10000)
            struct.pack_into("<H", rec, 2, int(b["y"]) % 0x10000)
            rec[4] = b["own4"] % 256
            rec[5] = b["fac"] % 256
            q = b.get("queue")             # rung B23: the modeled queue span
            if q is not None:
                if len(q["slots"]) != 10:  # rung B23 (Greptile P2 #297): an
                    raise ValueError(      # 11th slot would write +0x78 and
                        "queue slots must be exactly 10 dwords, got %d"
                        % len(q["slots"])) # clobber fields past the queue
                if q.get("st") is not None:
                    struct.pack_into("<i", rec, 0x40, int(q["st"]))
                struct.pack_into("<i", rec, 0x4c, int(q["pen"]))
                for k, v in enumerate(q["slots"]):
                    struct.pack_into("<i", rec, 0x50 + 4 * k, int(v))
                if q.get("mirror") is not None:
                    struct.pack_into("<i", rec, 0x98, int(q["mirror"]))
                if q.get("d0") is not None:
                    struct.pack_into("<i", rec, 0xd0, int(q["d0"]))
            for roff, val in bw.get(i, ()):     # rung B30: the byte fields (the bitmap)
                rec[roff] = val
            out += rec
        out += d[sv.bases_off + so.BASE_LEN * orec:]
    return bytes(out)


def diff_offsets(a, b):
    return {i for i in range(max(len(a), len(b)))
            if (a[i] if i < len(a) else None) != (b[i] if i < len(b) else None)}


def modeled_diff_check(orig, mutated, extra=None):
    """Every differing byte sits in a modeled span (header fields or a unit record's x/y;
    `extra` = a rung's own modeled spans, B27's block-A ledger fields)."""
    sv_spans = modeled_spans(extra)
    bad = []
    for i in diff_offsets(orig, mutated):
        if not any(lo <= i < hi for lo, hi in sv_spans):
            bad.append(i)
    return bad


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.savewriter")
    ap.add_argument("--sav", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    sv = so.parse(a.sav)
    img = build_image(sv)
    with open(a.out, "wb") as fh:
        fh.write(img)
    print("wrote %s (%d B, sha256 %s, identical=%s)"
          % (a.out, len(img), hashlib.sha256(img).hexdigest()[:16], img == sv.data))
    return 0


if __name__ == "__main__":
    sys.exit(main())

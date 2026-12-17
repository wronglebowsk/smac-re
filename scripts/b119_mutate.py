#!/usr/bin/env python3
"""B119 mutant harness (Tier A: every gate G0-G7 names its mutant).

Applies ONE defect in-process to sim/govstatecore.py / sim/govstate.py, runs
evaluate(write=False) and requires the exact declared gate set to redden; the
NO-OP control must redden nothing.  Writes evidence/b119_mutate.txt only.
Zero box, /proc, gdb or game-binary load.

  python3 -u scripts/b119_mutate.py
"""
import contextlib
import copy
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import govstate as G  # noqa: E402
from sim import govstatecore as C  # noqa: E402

C_ATTRS = ("PINS", "BASE_STRIDE", "BLD_GLOBAL", "CNT_GLOBAL", "EXT_FIELDS",
           "decode", "build_artifact", "missing_for_keys")
BASE = {}
for _n in C_ATTRS:
    _v = getattr(C, _n)
    BASE[_n] = copy.deepcopy(_v) if isinstance(_v, (dict, list)) else _v
BASE_PIN = G.PS_TABLE_PIN

_orig_decode = C.decode
_orig_build = C.build_artifact
_orig_missing = C.missing_for_keys


def reset():
    for n in C_ATTRS:
        v = BASE[n]
        if n in ("decode", "build_artifact", "missing_for_keys"):
            setattr(C, n, v)
            continue
        cur = getattr(C, n)
        if isinstance(v, dict):
            cur.clear()
            cur.update(copy.deepcopy(v))
        elif isinstance(v, list):
            cur[:] = copy.deepcopy(v)
        else:
            setattr(C, n, v)
    G.PS_TABLE_PIN = BASE_PIN


def _decode_wrap(fn):
    def d():
        r = _orig_decode()
        fn(r)
        return r
    return d


def _build_wrap(fn):
    def b():
        art, blob, dg, d = _orig_build()
        return fn(art, blob, dg, d)
    return b


def apply(mid):
    if mid == "MU1":
        C.PINS["shard_012.c"] = "0" * 16
    elif mid == "MU2":
        C.BASE_STRIDE = 0x128
    elif mid == "MU3":
        C.BLD_GLOBAL = 0x95da9e
    elif mid == "MU4":
        C.decode = _decode_wrap(lambda r: r["resolver_check"].__setitem__("mask", 4))
    elif mid == "MU5":
        C.decode = _decode_wrap(lambda r: r["tech"].__setitem__("stride", 0x105c))
    elif mid == "MU6":
        C.decode = _decode_wrap(lambda r: r["faction"]["energy"].__setitem__("stride", 0x20b8))
    elif mid == "MU7":
        G.PS_TABLE_PIN = "0" * 16
    elif mid == "MU8":
        C.EXT_FIELDS[0] = ("bld", "hex", 7) + tuple(C.EXT_FIELDS[0][3:])
    elif mid == "MU9":
        C.missing_for_keys = lambda keys: [k for k in _orig_missing(keys) if k != "ps"]
    elif mid == "MU10":
        C.build_artifact = _build_wrap(lambda a, b, dg, d: (a, b, dg[:15] + "0", d))
    elif mid == "MU12":
        C.decode = _decode_wrap(lambda r: r["buildings"].__setitem__("mask_decls_ok", False))
    elif mid == "MU13":
        C.decode = _decode_wrap(
            lambda r: (r["tech"].__setitem__("high_byte_refs", 12),
                       r["tech"].__setitem__("word_refs", 9)))
    elif mid == "MU14":
        pass
    else:
        raise KeyError(mid)


MUTANTS = [
    ("MU1", {"G0", "G7"}, "shard sha16 pin zeroed"),
    ("MU2", {"G1", "G7"}, "base stride 0x130 -> 0x128"),
    ("MU3", {"G2", "G7"}, "buildings offset 0x8c -> 0x8e"),
    ("MU4", {"G2"}, "resolver mask fac&7 -> forced mask 4"),
    ("MU5", {"G3", "G7"}, "tech stride 0x105e -> 0x105c"),
    ("MU6", {"G4", "G7"}, "energy faction stride 0x20bc -> 0x20b8"),
    ("MU7", {"G5"}, "player-state table pin zeroed"),
    ("MU8", {"G6", "G7"}, "extended bld width 16 -> 14 hex"),
    ("MU9", {"G6"}, "missing map drops ps (0x8f0d60)"),
    ("MU10", {"G7"}, "digest salted"),
    ("MU12", {"G2", "G7"}, "mask-array byte decl dropped (mask_decls_ok False)"),
    ("MU13", {"G3", "G7"}, "tech high-byte/word split 13/8 -> 12/9"),
    ("MU14", set(), "NO-OP"),
]


def main():
    rows, bad = [], 0
    for mid, want, why in MUTANTS:
        reset()
        try:
            apply(mid)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                Rr, _art, _dg = G.evaluate(write=False)
            red = {n.split()[0] for n, ok in Rr.gates if not ok}
        finally:
            reset()
        ok = red == want
        if not ok:
            bad += 1
        if mid == "MU14":
            rows.append("ok   NO-OP %s" % why if ok
                        else "BAD  %s reddens %r want []  %s" % (mid, red, why))
        else:
            rows.append("ok   %s reddens %r   %s" % (mid, want, why) if ok
                        else "BAD  %s reddens %r want %r  %s" % (mid, red, want, why))
        print(rows[-1])
    if bad:
        rows.append("RUN FAIL %d mutants off their declared gate set" % bad)
        print(rows[-1])
    else:
        rows.append("RUN PASS %d mutants, NO-OP MU14" % (len(MUTANTS) - 1))
        print(rows[-1])
    with open(os.path.join(ROOT, "evidence", "b119_mutate.txt"), "w") as fh:
        fh.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""B102 mutant harness (Tier A: every V row in NAMED ## B102 names its mutant).

Each mutant applies ONE defect in-process to sim/rngreplay.py (or the core it reads)
and runs the same gates via sim.rngreplay.evaluate(); a mutant must redden EXACTLY
its declared gate set and the NO-OP control must redden nothing.  All patched names
are restored between mutants.  Writes only evidence/b102_mutate.txt.
Zero box, zero /proc, zero gdb, zero game-binary load.

  python3 -u scripts/b102_mutate.py
"""
import contextlib
import copy
import hashlib
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import rngreplay as b  # noqa: E402
from sim import rngreplaycore as c  # noqa: E402

NAMES = ("SHA_B95_PIN", "RANGES_N_PIN", "RANGE_SITES_PIN", "RANGES_DIGEST_PIN",
         "TABLE_DIGEST_PIN", "DIGEST_PIN", "BLOB_BYTES_PIN", "SEED_TURNS", "TOTAL_CRT",
         "TOTAL_Lcg", "FIRST_PINS", "LAST_PINS", "B_LCG_MUL", "B_LCG_ADD", "B_SEED_BASE",
         "B_SEED_MUL", "B_SEED_RET", "B95", "SCHEMA")
CORE_NAMES = ("parse_rows", "parse_boundaries", "parse_totals", "literal_ranges",
              "ranges_digest", "chain", "table_row", "table_digest", "collapse",
              "blob_of", "digest_of", "sha16_bytes", "MASK16", "IDENTITY")
BASE = {n: (copy.deepcopy(getattr(b, n)) if isinstance(getattr(b, n), (dict, list, tuple))
            else getattr(b, n)) for n in NAMES}
CBASE = {n: getattr(c, n) for n in CORE_NAMES}


def reset():
    for n in NAMES:
        v = BASE[n]
        cur = getattr(b, n)
        if isinstance(v, dict):
            cur.clear()
            cur.update(copy.deepcopy(v))
        elif isinstance(v, list):
            cur[:] = copy.deepcopy(v)
        else:
            setattr(b, n, v)
    for n in CORE_NAMES:
        setattr(c, n, CBASE[n])


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        _t, _d, R, _s = b.evaluate()
    return {name.split()[0]: ok for name, ok in R.gates}


def m1():
    """B95 evidence pin tampered."""
    b.SHA_B95_PIN = "0" * 16


def m2():
    """Reseed law multiplier tampered (seed args no longer 9661 + round*13)."""
    b.B_SEED_MUL = 12


def m3():
    """Chain drops its last draw of every interval."""
    base = CBASE["chain"]

    def chain(row, stepfn):
        ch = base(row, stepfn)
        ch["states"] = ch["states"][:-1]
        ch["values"] = ch["values"][:-1]
        return ch
    c.chain = chain


def m4():
    """Reseed ignored: chain starts from prev_lcg instead of the seed arg."""
    base = CBASE["chain"]

    def chain(row, stepfn):
        r = dict(row)
        r["seed"] = None
        return base(r, stepfn)
    c.chain = chain


def m5():
    """Range-collapse mapping shifted the wrong way (>> 15)."""
    c.collapse = lambda v, lo, hi: ((((v & c.MASK16) * (abs(hi - lo))) >> 15) + min(lo, hi))


def m6():
    """Literal-range scan truncated: the last range row is dropped."""
    base = CBASE["literal_ranges"]
    c.literal_ranges = lambda root: base(root)[:-1]


def m7():
    """Pinned per-interval table digest tampered."""
    b.TABLE_DIGEST_PIN = "0" * 16


def m8():
    """Artifact/determinism defect: digest salted with id(art)."""
    c.digest_of = lambda art: hashlib.sha256(
        (c.blob_of(art) + "|" + str(id(art) // 3)).encode()).hexdigest()[:16]


def m9():
    pass


MUTANTS = [
    ("MU1", m1, ["G0", "G4"], "SHA_B95_PIN zeroed: B95 evidence sha16 != pin -> G0; G4 shape "
                              "checks the artifact b95_sha16 against the pin -> G4"),
    ("MU2", m2, ["G0"], "B_SEED_MUL 13->12: reseed arg law fails -> G0"),
    ("MU3", m3, ["G1", "G3", "G4"], "chain() drops the last draw per interval: counts != "
                                    "B95 lcg_steps -> G1; table counts + digest move -> G3; "
                                    "artifact values move -> G4"),
    ("MU4", m4, ["G1", "G3", "G4"], "seed ignored (prev_lcg start): walks miss the boundary "
                                    "-> G1; first/last + table digest move -> G3; artifact "
                                    "moves -> G4"),
    ("MU5", m5, ["G2"], "collapse shifts >>15: 1712 range-collapse checks mismatch -> G2"),
    ("MU6", m6, ["G0", "G4"], "literal_ranges drops the last range: 14 ranges/44 sites and "
                              "range digest -> G0; artifact ranges shrink -> G4"),
    ("MU7", m7, ["G3", "G4"], "TABLE_DIGEST_PIN zeroed: G3 pin and G4 shape -> red"),
    ("MU8", m8, ["G4"], "digest salted with id(art): build1 != build2 and digest != pin -> G4"),
    ("MU9", m9, [], "NO-OP: no defect applied, every gate must stay green"),
]


def main():
    rows, bad = [], 0
    for mid, fn, want, why in MUTANTS:
        reset()
        fn()
        try:
            g = gates()
            red = [k for k in sorted(g) if not g[k]]
        except Exception as e:
            reset()
            bad += 1
            rows.append("BAD  %s crashed (%r) want %r" % (mid, e, want))
            print(rows[-1])
            continue
        reset()
        ok = red == want
        if not ok:
            bad += 1
        if mid == "MU9":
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
        rows.append("RUN PASS %d mutants, NO-OP MU9" % (len(MUTANTS) - 1))
        print(rows[-1])
    with open(os.path.join(ROOT, "evidence", "b102_mutate.txt"), "w") as f:
        f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""B108 mutant harness (Tier A: every V row in NAMED ## B108 names its mutant).

Each mutant applies ONE defect in-process to sim/rngledger.py (or its core) and
runs the same gates via sim.rngledger.evaluate(); a mutant must redden EXACTLY
its declared gate set and the NO-OP control must redden nothing.  All patched
names are restored between mutants.  Writes only evidence/b108_mutate.txt.
Zero box, zero /proc, zero gdb, zero game-binary load.

  python3 -u scripts/b108_mutate.py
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
from sim import rngledger as b  # noqa: E402
from sim import rngledgercore as c  # noqa: E402

NAMES = ("SHA_B95_PIN", "HIST_SHA16_PIN", "B102_DIGEST_PIN", "N_HIST_ROWS", "N_SITES",
         "N_INTERVALS", "TOTAL_EVENTS", "TOTAL_LCG", "TOTAL_CRT", "SITE_FN_PIN",
         "DIGEST_PIN", "BLOB_BYTES_PIN", "SCHEMA", "blocks_for", "values_of", "VALUES_DIGEST_PIN")
CORE_NAMES = ("parse_b101_hist", "parse_b102_table", "hist_sha16", "site_callers",
              "build_events", "value_sha16", "values_digest", "blob_of", "digest_of",
              "sha16", "R_ORD1", "r_ord1_blocks")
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
    """B95 evidence sha16 pin zeroed."""
    b.SHA_B95_PIN = "0" * 16


def m2():
    """B101 histogram sha16 pin zeroed."""
    b.HIST_SHA16_PIN = "0" * 16


def m3():
    """B101 histogram parser drops one row (turn-10 0x5aa212 x7)."""
    base = CBASE["parse_b101_hist"]
    c.parse_b101_hist = lambda text: [r for r in base(text)
                                      if not (r["turn"] == 10 and r["site"] == 0x5aa212)]


def m4():
    """Site caller misattributed: 0x588577 -> FUN_005aa030 in the ledger blocks."""
    base = BASE["blocks_for"]

    def blocks_for(hist, turn):
        return [(s, "FUN_005aa030" if s == 0x588577 else fn, n)
                for s, fn, n in base(hist, turn)]
    b.blocks_for = blocks_for


def m5():
    """One interval's value list reversed (interval 5)."""
    base = BASE["values_of"]
    b.values_of = lambda ch: (list(reversed(ch["values"])) if ch["turn"] == 5
                              else base(ch))


def m6():
    """R-ORD1 order reversed: blocks by descending site address."""
    base = CBASE["r_ord1_blocks"]
    c.r_ord1_blocks = lambda hist_rows, turn: list(reversed(base(hist_rows, turn)))


def m7():
    """Artifact/determinism defect: digest salted with id(art)."""
    c.digest_of = lambda art: hashlib.sha256(
        (c.blob_of(art) + "|" + str(id(art) // 3)).encode()).hexdigest()[:16]


def m8():
    pass


MUTANTS = [
    ("MU1", m1, ["G0", "G4"], "SHA_B95_PIN zeroed: B95 evidence sha16 != pin -> G0; G4 shape "
                              "checks artifact sources b95_sha16 against the pin -> G4"),
    ("MU2", m2, ["G0", "G1", "G4"], "HIST_SHA16_PIN zeroed: G0 hist pin and G1 recomputed "
                                    "sha16 == pin -> red; G4 sources shape -> red"),
    ("MU3", m3, ["G0", "G1", "G3", "G4"], "B101 hist parser drops turn-10 0x5aa212 row: 22 rows "
                                          "and per-turn count 9 != 16 -> G0; blocks 22, total "
                                          "101 -> G1; site blocks != hist -> G3; artifact moves -> G4"),
    ("MU4", m4, ["G1", "G4"], "0x588577 caller -> FUN_005aa030: ledger per-site counts vs B101 "
                              "rows mismatch -> G1; artifact digest moves -> G4"),
    ("MU5", m5, ["G2", "G4"], "interval 5 values reversed: ledger values != B102 reconstruction "
                              "-> G2; artifact digest moves -> G4"),
    ("MU6", m6, ["G3", "G4"], "R-ORD1 reversed (descending site blocks): site blocks != ascending "
                              "rule -> G3; artifact digest moves -> G4"),
    ("MU7", m7, ["G4"], "digest salted with id(art): build1 != build2 and digest != pin -> G4"),
    ("MU8", m8, [], "NO-OP: no defect applied, every gate must stay green"),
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
        if mid == "MU8":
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
        rows.append("RUN PASS %d mutants, NO-OP MU8" % (len(MUTANTS) - 1))
        print(rows[-1])
    with open(os.path.join(ROOT, "evidence", "b108_mutate.txt"), "w") as f:
        f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

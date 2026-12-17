#!/usr/bin/env python3
"""B95 mutant harness (Tier A: every V row in NAMED ## B95 names its mutant).

Each mutant applies ONE defect in-process to sim/drawsched.py (or the constants/core it
reads) and runs the same gates via sim.drawsched.evaluate(); a mutant must redden EXACTLY
its declared gate set and the NO-OP control must redden nothing.  All patched names are
restored between mutants.  Writes only evidence/b95_mutate.txt.  Zero box, zero /proc, zero gdb.

  python3 -u scripts/b95_mutate.py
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
from sim import drawsched as b  # noqa: E402
from sim import drawschedcore as c  # noqa: E402

NAMES = ("FORCED_CLOCK", "FORCED_HEX", "SHA_HOOK", "SHA_GDB_A", "SHA_GDB_B", "SHA_TRACE_A",
         "SHA_TRACE_B", "DIGEST_PIN", "BLOB_BYTES_PIN", "ROWS_PIN", "HOOK_BPS", "HOOK_GDB",
         "HOOK_MEM_READS", "SEED_BPS", "SITES", "BOUNDARIES", "TURNS", "YEAR0", "YEAR_STORE",
         "BOUNDARY_BP", "ZERO", "CAP", "GDB_A", "GDB_B", "TRACE_A", "TRACE_B", "SCHEMA",
         "parse_log", "compare_boundaries", "walk_back", "forward", "intervals", "load_trace",
         "digest_of", "blob_of")
CORE_NAMES = ("FORCED_CLOCK", "FORCED_HEX", "SHA_HOOK", "SHA_GDB_A", "SHA_GDB_B", "SHA_TRACE_A",
              "SHA_TRACE_B", "HOOK_BPS", "HOOK_GDB", "HOOK_MEM_READS", "SEED_BPS", "SITES",
              "BOUNDARIES", "TURNS", "YEAR0", "YEAR_STORE", "BOUNDARY_BP", "ZERO", "CAP",
              "GDB_A", "GDB_B", "TRACE_A", "TRACE_B", "SCHEMA", "parse_log",
              "compare_boundaries", "walk_back", "forward", "intervals", "load_trace",
              "digest_of", "blob_of")
BASE = {n: (copy.deepcopy(getattr(b, n)) if isinstance(getattr(b, n), (dict, list))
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
    """Pin tamper: forced clock constant changed to 1."""
    b.FORCED_CLOCK = c.FORCED_CLOCK = 1
    b.FORCED_HEX = c.FORCED_HEX = "0x1"


def m2():
    """Box-read state tamper: parse_log reports zeroed CRT / LCG states."""
    base = BASE["parse_log"]

    def fake(path):
        g = base(path)
        for k in ("crt", "lcg_init", "lcg_climate"):
            g[k] = [0]
        return g
    b.parse_log = fake


def m3():
    """Hook pin tamper: hook sha16 pin zeroed."""
    b.SHA_HOOK = "0" * 16


def m4():
    """Boundary-equality comparator blinded to the crt field."""
    base = BASE["compare_boundaries"]

    def blind(x, y):
        return [(i, f) for (i, f) in base(x, y) if f != "crt"]
    b.compare_boundaries = blind


def m5():
    """Forward re-derivation disabled: drawschedcore.forward() returns the state unchanged."""
    c.forward = lambda state, n, step: state


def m6():
    """Table pin tamper: ROWS_PIN row 3 counts shifted."""
    rows = list(BASE["ROWS_PIN"])
    y, crt, lcg = rows[3]
    rows[3] = (y, crt + 1, lcg)
    b.ROWS_PIN = tuple(rows)


def m7():
    """Artifact/determinism defect: digest salted with id(art)."""
    b.digest_of = lambda art: hashlib.sha256(
        (b.blob_of(art) + "|" + str(id(art) // 3)).encode()).hexdigest()[:16]


def m8():
    """Interval defect: the last interval is dropped."""
    base = BASE["intervals"]
    b.intervals = lambda bounds: base(bounds)[:-1]


def m9():
    """Log pin tamper: gdb A sha16 pin zeroed."""
    b.SHA_GDB_A = "0" * 16


def m10():
    """Seed-chain defect: parse_log drops the LCG_SEED events."""
    base = BASE["parse_log"]

    def fake(path):
        g = base(path)
        g["seeds"] = []
        for bd in g["boundaries"]:
            bd["seeds"] = []
        return g
    b.parse_log = fake


def m11():
    """Seed-equality defect: parse_log perturbs one seed arg in run B only."""
    base = BASE["parse_log"]

    def fake(path):
        g = base(path)
        if path.endswith("b.log"):
            for e in g["seeds"]:
                e["arg"] ^= 1
                break
        return g
    b.parse_log = fake


def m12():
    """Trace pin tamper: trace A sha16 pin zeroed."""
    b.SHA_TRACE_A = "0" * 16


def m13():
    pass


MUTANTS = [
    ("MU1", m1, ["G0", "G2", "G4"], "FORCED_CLOCK changed to 1: box-read states no longer equal "
                              "the forced value -> G0; boot seed arg no longer equals the clock -> "
                              "G2; artifact forced_clock moves G4 digest"),
    ("MU2", m2, ["G0"], "parse_log zeroes CRT/LCG seed reads: box-read seeded states no longer "
                        "equal the forced value -> G0 (seed reads are not in the artifact)"),
    ("MU3", m3, ["G0"], "SHA_HOOK zeroed: hook sha16 != pin -> G0"),
    ("MU4", m4, ["G1"], "compare_boundaries blinded to crt: synthetic crt@7 probe no longer "
                        "flagged -> G1"),
    ("MU5", m5, ["G2", "G3", "G4"], "drawschedcore.forward() returns the state unchanged: "
                                    "forward re-derivation fails -> G2; intervals ok flags drop "
                                    "lcg_steps to None -> G3 rows + G4 digest"),
    ("MU6", m6, ["G3"], "ROWS_PIN row 3 counts shifted: pinned (year, crt_steps, lcg_steps) "
                        "table no longer matches -> G3"),
    ("MU7", m7, ["G4"], "digest salted with id(art): build digest != sha256(blob) and two "
                        "builds disagree -> G4"),
    ("MU8", m8, ["G2", "G3", "G4"], "intervals() drops the last turn: G2 row count, G3 pinned "
                                    "rows, G4 interval count all redden"),
    ("MU9", m9, ["G0"], "SHA_GDB_A zeroed: gdb A log sha16 != pin -> G0"),
    ("MU10", m10, ["G2", "G3", "G4"], "parse_log drops the LCG_SEED events: the reseed intervals "
                                       "no longer reconcile -> G2; counts drop to None -> G3 rows; "
                                       "artifact seed lists move G4 digest"),
    ("MU11", m11, ["G1", "G2", "G4"], "parse_log flips one LCG_SEED arg bit in run B only: seed lists "
                                "differ between A and B -> G1; run-B seed law fails -> G2; artifact "
                                "run-b seeds move G4 digest"),
    ("MU12", m12, ["G0"], "SHA_TRACE_A zeroed: trace A sha16 != pin -> G0"),
    ("MU13", m13, [], "NO-OP: no defect applied, every gate must stay green"),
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
        if mid == "MU13":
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
        rows.append("RUN PASS %d mutants, NO-OP MU13" % (len(MUTANTS) - 1))
        print(rows[-1])
    with open(os.path.join(ROOT, "evidence", "b95_mutate.txt"), "w") as f:
        f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

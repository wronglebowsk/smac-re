#!/usr/bin/env python3
"""B63 mutant harness (Tier B: every V row in NAMED ## B63 names its mutant).

Each mutant applies ONE defect in-process to sim/board.py (or the B45 pin it reads) and runs
the same gates via sim.board.evaluate(); a mutant must redden EXACTLY its declared gate set
and the NO-OP control must redden nothing.  No evidence file is written by this harness (only
evidence/b63_mutate.txt with the run lines).  Zero box, zero /proc, zero gdb.

  python3 -u scripts/b63_mutate.py
"""
import contextlib
import hashlib
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import board as b  # noqa: E402
from sim import play as sop  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
BASE = {
    "cell_ok": b.cell_ok, "slice_for": b.slice_for, "order_key": b.order_key,
    "blob_of": b.blob_of, "digest_of": b.digest_of, "fmt_lines": b.fmt_lines,
    "build_worklist": b.build_worklist, "SCHEMA": b.SCHEMA,
    "OWNER_SLICE": {m: dict(v) for m, v in b.OWNER_SLICE.items()},
    "PINS": dict(sop.PINS),
}


def reset():
    b.cell_ok = BASE["cell_ok"]
    b.slice_for = BASE["slice_for"]
    b.order_key = BASE["order_key"]
    b.blob_of = BASE["blob_of"]
    b.digest_of = BASE["digest_of"]
    b.fmt_lines = BASE["fmt_lines"]
    b.build_worklist = BASE["build_worklist"]
    b.SCHEMA = BASE["SCHEMA"]
    b.OWNER_SLICE = {m: dict(v) for m, v in BASE["OWNER_SLICE"].items()}
    sop.PINS = dict(BASE["PINS"])


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        _board, _digest, R = b.evaluate()
    return {name.split()[0]: ok for name, ok in R.gates}


def m1():
    b.cell_ok = lambda a, c: True


def m2():
    b.OWNER_SLICE["new"]["n_bases"] = "P18/B59"
    b.slice_for = lambda mode, field: b.OWNER_SLICE[mode][field]


def m3():
    b.order_key = lambda e: (-e["first_turn"], e["field"], e["slice"])


def m4():
    base = BASE["build_worklist"]

    def wrap(modes):
        ms = {}
        for m, v in modes.items():
            v2 = dict(v)
            v2["fields"] = {}
            for f, fs in v["fields"].items():
                fs2 = dict(fs)
                if fs2["first_turn"] is None:
                    fs2["first_turn"] = 30
                v2["fields"][f] = fs2
            ms[m] = v2
        return base(ms)
    b.build_worklist = wrap


def m5():
    b.digest_of = lambda board: hashlib.sha256(
        (b.blob_of(board) + "|" + str(len(board["modes"]["new"]["turns"]))
         + "|" + str(id(board) // 3)).encode()).hexdigest()[:16]


def m6():
    b.SCHEMA = "smac-board/0"


def m7():
    base = BASE["build_worklist"]

    def wrap(modes):
        out = base(modes)
        for e in out:
            for m, v in e["by_mode"].items():
                v["sim"], v["golden"] = v["golden"], v["sim"]
        return out
    b.build_worklist = wrap


def m8():
    base = BASE["fmt_lines"]

    def wrap(board):
        lines = base(board)
        return [ln for ln in lines if not (ln.startswith("    30  ") or ln.startswith("    29  "))]
    b.fmt_lines = wrap


def m9():
    sop.PINS["golden"] = "0" * 16


def m10():
    pass


MUTANTS = [
    ("MU1", m1, ["G1", "G2", "G5", "G6"],
     "cell_ok forced True: every cell looks equal - G1/G2 cell consistency reddens and the blob "
     "(ok flags + mismatch count) moves off DIGEST_PIN -> G5/G6"),
    ("MU2", m2, ["G1", "G4", "G5", "G6"],
     "--new n_bases slice mis-attributed to P18/B59: G1 per-field slice reddens and the worklist "
     "entries for new+sav collide into one (G4 length, G5 JSON worklist length, G6 txt line count)"),
    ("MU3", m3, ["G4", "G5", "G6"],
     "worklist sorted descending by first_turn: G4 rank/order redden and the reordered worklist "
     "moves the blob off DIGEST_PIN -> G5/G6"),
    ("MU4", m4, ["G4", "G5", "G6"],
     "matching fields (year, bases_ours) kept in the worklist as turn 30: G4 count, G5 worklist "
     "length and G6 worklist-line count redden"),
    ("MU5", m5, ["G5", "G6"],
     "digest mixed with id(board): G5 digest != sha256(blob)[:16] and G6 two builds disagree redden"),
    ("MU6", m6, ["G5", "G6"],
     "JSON schema smac-board/0: G5 schema literal reddens and the blob moves off DIGEST_PIN -> G6"),
    ("MU7", m7, ["G4", "G5", "G6"],
     "worklist by_mode sim/golden swapped: G4 by_mode dicts redden and the blob moves off "
     "DIGEST_PIN -> G5/G6"),
    ("MU8", m8, ["G6"],
     "txt table drops the last two rows: G6 60-data-row count reddens"),
    ("MU9", m9, ["G0", "G5", "G6"],
     "sim.play.PINS['golden'] zeroed: G0 pins gate reddens and inputs.golden_sha16 moves the blob "
     "off DIGEST_PIN -> G5/G6"),
    ("MU10", m10, [],
     "NO-OP: no defect applied, every gate must stay green"),
]


def main(argv):
    rows, bad = [], 0
    for mid, fn, want, why in MUTANTS:
        reset()
        fn()
        try:
            g = gates()
            red = [k for k in sorted(g) if not g[k]]
        except Exception as e:          # a harness crash is a failed mutant
            reset()
            print("HARNESS ERROR %s crashed: %r" % (mid, e))
            return 2
        reset()
        ok = red == want
        if not ok:
            bad += 1
        if mid == "MU10":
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
        rows.append("RUN PASS %d mutants, NO-OP MU10" % (len(MUTANTS) - 1))
        print(rows[-1])
    os.makedirs(EVID, exist_ok=True)
    with open(os.path.join(EVID, "b63_mutate.txt"), "w") as f:
        f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

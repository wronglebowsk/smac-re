#!/usr/bin/env python3
"""B64 mutant harness (Tier B: every V row in NAMED ## B64 names its mutant).

Each mutant applies ONE defect in-process to sim/board.py (or the live golden-loaded board it
reads) and runs the same gates via sim.board.evaluate(); a mutant must redden EXACTLY its
declared gate set and the NO-OP control must redden nothing.  The live-gate mutants perturb
ONE CELL of the golden-loaded board (a board cell, a golden row cell before the build, or the
second build only for determinism) - not only the synthetic comparator.  No evidence file is
written by this harness except evidence/b64_mutate.txt.  Zero box, zero /proc, zero gdb.

  python3 -u scripts/b64_mutate.py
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
from sim import board as b  # noqa: E402
from sim import play as sop  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
BASE = {
    "build_board": b.build_board, "cell_ok": b.cell_ok, "order_key": b.order_key,
    "slice_for": b.slice_for, "blob_of": b.blob_of, "digest_of": b.digest_of,
    "build_worklist": b.build_worklist, "OWNER_SLICE": copy.deepcopy(b.OWNER_SLICE),
    "SLICE_TITLE": dict(b.SLICE_TITLE), "OWNER_TEXT": dict(b.OWNER_TEXT),
    "load_golden": sop.load_golden, "score": sop.score, "PINS": dict(sop.PINS),
    "SCORE_NEW": sop.SCORE_NEW, "SCORE_SAV": sop.SCORE_SAV,
}


def reset():
    b.build_board = BASE["build_board"]
    b.cell_ok = BASE["cell_ok"]
    b.order_key = BASE["order_key"]
    b.slice_for = BASE["slice_for"]
    b.blob_of = BASE["blob_of"]
    b.digest_of = BASE["digest_of"]
    b.build_worklist = BASE["build_worklist"]
    b.OWNER_SLICE = copy.deepcopy(BASE["OWNER_SLICE"])
    b.SLICE_TITLE = dict(BASE["SLICE_TITLE"])
    b.OWNER_TEXT = dict(BASE["OWNER_TEXT"])
    sop.load_golden = BASE["load_golden"]
    sop.score = BASE["score"]
    sop.PINS = dict(BASE["PINS"])
    sop.SCORE_NEW = BASE["SCORE_NEW"]
    sop.SCORE_SAV = BASE["SCORE_SAV"]


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        _board, _digest, R = b.evaluate()
    return {name.split()[0]: ok for name, ok in R.gates}


def m1():
    """One-cell perturbation of the LIVE --new board (year cell on turn 6)."""
    base = BASE["build_board"]

    def wrap(*a, **kw):
        board, traces, gobs, g = base(*a, **kw)
        board["modes"]["new"]["turns"][5]["cells"]["year"]["sim"] += 1
        return board, traces, gobs, g
    b.build_board = wrap


def m2():
    """One-cell perturbation of the LIVE --sav board (year cell on turn 6)."""
    base = BASE["build_board"]

    def wrap(*a, **kw):
        board, traces, gobs, g = base(*a, **kw)
        board["modes"]["sav"]["turns"][5]["cells"]["year"]["sim"] += 1
        return board, traces, gobs, g
    b.build_board = wrap


def m3():
    """One-cell perturbation of a loaded GOLDEN row cell (turn 3 n_bases +1)."""
    base = BASE["load_golden"]

    def wrap(path=sop.GOLDEN):
        g = base(path)
        g["rows"][2]["n_bases"] += 1
        return g
    sop.load_golden = wrap


def m4():
    """One-cell perturbation applied to the SECOND golden-loaded build only (G6)."""
    base = BASE["build_board"]
    calls = {"n": 0}

    def wrap(*a, **kw):
        board, traces, gobs, g = base(*a, **kw)
        calls["n"] += 1
        if calls["n"] >= 2:
            board["modes"]["new"]["turns"][5]["cells"]["year"]["sim"] += 1
        return board, traces, gobs, g
    b.build_board = wrap


def m5():
    sop.PINS["golden"] = "0" * 16


def m6():
    b.cell_ok = lambda a, c: True


def m7():
    """Worklist entry first_turn tampered (+1) on the golden-loaded board."""
    base = BASE["build_board"]

    def wrap(*a, **kw):
        board, traces, gobs, g = base(*a, **kw)
        board["worklist"][0]["first_turn"] += 1
        return board, traces, gobs, g
    b.build_board = wrap


def m8():
    b.digest_of = lambda board: hashlib.sha256(
        (b.blob_of(board) + "|" + str(id(board) // 3)).encode()).hexdigest()[:16]


def m9():
    pass


MUTANTS = [
    ("MU1", m1, ["G1", "G3", "G4", "G5"],
     "one-cell perturbation of the live --new board cell (turn 6 year +1): G1 cell values/summary "
     "redden, G3/G5 board != fresh board_of, G4 cells-derived worklist moves"),
    ("MU2", m2, ["G2", "G3", "G4", "G5"],
     "one-cell perturbation of the live --sav board cell (turn 6 year +1): G2 reddens, G3/G5 "
     "identity reddens, G4 cells-derived worklist moves"),
    ("MU3", m3, ["G1", "G2", "G5"],
     "one-cell perturbation of a loaded golden row cell (turn 3 n_bases 18->19): both live scores "
     "fall to 2 != SCORE pins -> G1/G2/G5 (G3 identity stays green: it uses the board's own "
     "score as pin, so input-data changes do not masquerade as comparator failures)"),
    ("MU4", m4, ["G6"],
     "one-cell perturbation of the second golden-loaded build (turn 6 year +1): G6 determinism "
     "blob/digest disagree"),
    ("MU5", m5, ["G0"],
     "sim.play.PINS['golden'] zeroed: G0 pins gate reddens"),
    ("MU6", m6, ["G1", "G2", "G3"],
     "cell_ok forced True: live board ok flags mismatch sim==golden (G1/G2) and the synthetic "
     "selftest mismatch count fails (G3)"),
    ("MU7", m7, ["G4", "G5"],
     "worklist entry first_turn tampered (+1): G4 comparator/cells/summary mismatch and G5 JSON "
     "worklist != comparator worklist"),
    ("MU8", m8, ["G5", "G6"],
     "digest mixed with id(board): G5 digest != sha256(blob)[:16] and G6 two builds disagree"),
    ("MU9", m9, [],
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
        except Exception as e:          # a harness crash is a failed mutant, still recorded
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
    os.makedirs(EVID, exist_ok=True)
    with open(os.path.join(EVID, "b64_mutate.txt"), "w") as f:
        f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

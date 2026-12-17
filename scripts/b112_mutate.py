#!/usr/bin/env python3
"""B112 mutant harness (Tier A: every gate G0-G7 names its mutant).

Applies ONE defect in-process to sim/govchoicecore.py / sim/govchoice.py, runs
evaluate(write=False) and requires the exact declared gate set to redden; the
NO-OP control must redden nothing.  Writes evidence/b112_mutate.txt only.
Zero box, /proc, gdb or game-binary load.

  python3 -u scripts/b112_mutate.py
"""
import contextlib
import copy
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import govchoice as G  # noqa: E402
from sim import govchoicecore as C  # noqa: E402

C_NAMES = ("PINS", "P58_PASS_PIN", "ANCHORS", "MISSING_REQUIRED", "FAC2_OFF",
           "FORMULA", "corpus", "decode", "build")
BASE = {}
for _n in C_NAMES:
    _v = getattr(C, _n)
    BASE[_n] = copy.deepcopy(_v) if isinstance(_v, (dict, list)) else _v


def reset():
    for n in C_NAMES:
        v = BASE[n]
        cur = getattr(C, n)
        if isinstance(v, dict):
            cur.clear()
            cur.update(copy.deepcopy(v))
        elif isinstance(v, list):
            cur[:] = copy.deepcopy(v)
        else:
            setattr(C, n, v)


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        R, _a, _d = G.evaluate(write=False)
    return {name.split()[0]: ok for name, ok in R.gates}


def m1():
    """G0 pin tamper: shard_012.c sha16 pin + P58-ANS PASS digest pin zeroed."""
    C.PINS = dict(BASE["PINS"])
    C.PINS["shard_012.c"] = "0" * 16
    C.P58_PASS_PIN = "0" * 16


def m2():
    """G1 corpus defect: the 4 y=2150 events are dropped (212 not 216)."""
    base = BASE["corpus"]

    def fake():
        c = dict(base())
        ev = [e for e in c["events"] if e["y"] != 2150]
        c["events"] = ev
        c["n"] = len(ev)
        c["n_y2150"] = 0
        h = {}
        for e in ev:
            h[e["item"]] = h.get(e["item"], 0) + 1
        c["hist"] = h
        return c
    C.corpus = fake


def m3():
    """G2 decode defect: entry anchor expectation mutated (param_1 < 1)."""
    a = copy.deepcopy(BASE["ANCHORS"])
    ln, _sub = a["G2"][0]
    a["G2"][0] = (ln, "if ((int)param_1 < 1) {")
    C.ANCHORS = a


def m4():
    """G3 item-encoding defect: facility loop-2 offset 0x27 -> 0x26."""
    C.FAC2_OFF = 0x26


def m5():
    """G4 scoring defect: formula scale 0x400 -> 0x3ff."""
    C.FORMULA = ("0x3ff", "0x400", 8, 8)


def m6():
    """G5 outputs defect: return-slot anchor expectation mutated."""
    a = copy.deepcopy(BASE["ANCHORS"])
    a["G5"] = [(ln, "return local_104;" if sub == "return pbVar10;" else sub)
               for (ln, sub) in a["G5"]]
    C.ANCHORS = a


def m7():
    """G6 blocked-premise defect: required missing input 0x95da9c dropped."""
    base = BASE["decode"]

    def fake():
        d = dict(base())
        d["missing_present"] = [x for x in d["missing_present"] if x != 0x95DA9C]
        d["missing_refs"] = {k: v for k, v in d["missing_refs"].items() if k != "0x95da9c"}
        return d
    C.decode = fake


def m8():
    """G7 digest defect: returned digest salted (two builds disagree with sha)."""
    base = BASE["build"]

    def fake():
        a, b, _dg, c, d = base()
        return a, b, "00" * 8, c, d
    C.build = fake


def m9():
    """G1 core-set defect: switch predicate mutated (hb!=0 -> hb==0)."""
    base = BASE["corpus"]

    def fake():
        c = dict(base())
        c["n_switch"] = sum(1 for e in c["switches"] if e["hb"] == 0)
        return c
    C.corpus = fake


def m11():
    """G6+G7 evaluability blinder: required-missing input list emptied -> evaluable != 0."""
    C.MISSING_REQUIRED = []


def m10():
    pass


MUTANTS = [
    ("MU1", m1, ["G0", "G7"], "PINS shard + P58 PASS pin zeroed -> G0 red; artifact -> G7"),
    ("MU2", m2, ["G1", "G7"], "y=2150 events dropped -> G1 (212!=216) red; artifact rows -> G7"),
    ("MU3", m3, ["G2", "G7"], "entry anchor expectation mutated -> G2 red; anchor digest -> G7"),
    ("MU4", m4, ["G3"], "facility loop-2 offset 0x27->0x26 -> G3 red only (parsed artifact value unchanged)"),
    ("MU5", m5, ["G4"], "formula scale 0x400->0x3ff -> G4 red only (parsed artifact value unchanged)"),
    ("MU6", m6, ["G5", "G7"], "return-slot anchor mutated -> G5 red; anchor digest -> G7"),
    ("MU7", m7, ["G6", "G7"], "required missing input 0x95da9c dropped -> G6 red; artifact -> G7"),
    ("MU8", m8, ["G7"], "digest salted -> G7 red (sha/pin) only"),
    ("MU9", m9, ["G1", "G7"], "switch predicate hb!=0 -> hb==0 -> G1 (14->7) red; artifact -> G7"),
    ("MU11", m11, ["G6", "G7"], "required-missing list emptied -> evaluable != 0, G6+G7 red"),
    ("MU10", m10, [], "NO-OP: no defect applied, every gate must stay green"),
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
    with open(os.path.join(ROOT, "evidence", "b112_mutate.txt"), "w") as fh:
        fh.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

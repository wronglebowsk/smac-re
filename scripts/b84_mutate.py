#!/usr/bin/env python3
"""B84 mutant harness (Tier A: every V row in NAMED ## B84 names its mutant).

Each mutant applies ONE defect in-process to sim/bandwork.py and runs the same gates via
sim.bandwork.evaluate(); a mutant must redden EXACTLY its declared gate set and the NO-OP
control must redden nothing.  All patched names are restored between mutants.  Writes only
evidence/b84_mutate.txt.  Zero box, zero /proc, zero gdb.

  python3 -u scripts/b84_mutate.py
"""
import contextlib
import copy
import hashlib
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import bandwork as b  # noqa: E402

BASE = {n: getattr(b, n) for n in
        ("build_b79", "classify", "determinism_map", "worklist", "digest_of")}


def reset():
    for n, fn in BASE.items():
        setattr(b, n, fn)


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        _t, _d, R = b.evaluate()
    return {name.split()[0]: ok for name, ok in R.gates}


def m1():
    """G0 defect: returned B79 digest zeroed (blob intact)."""
    base = BASE["build_b79"]

    def wrap():
        res = dict(base())
        res["digest"] = "0" * 16
        return res
    b.build_b79 = wrap


def m2():
    """G1 defect: classify reports counts.in_band one lower (cell lists intact)."""
    base = BASE["classify"]

    def wrap(obs, blob):
        res = base(obs, blob)
        res["counts"] = dict(res["counts"])
        res["counts"]["in_band"] -= 1
        return res
    b.classify = wrap


def m3():
    """G2 defect: determinism_map reports n_bases deterministic 30/0."""
    base = BASE["determinism_map"]

    def wrap(blob):
        d = base(blob)
        d["fields"]["n_bases"] = {"kind": "deterministic", "det_turns": 30, "var_turns": 0,
                                  "n1_turns": 20, "var": []}
        return d
    b.determinism_map = wrap


def m4():
    """G3 defect: worklist ranking reversed (worst gap ranked #1)."""
    base = BASE["worklist"]
    b.worklist = lambda out_cells: list(reversed(base(out_cells)))


def m5():
    """G4 defect: classifier tolerates above-max (value == hi+1 dropped from out-of-band)."""
    base = BASE["classify"]

    def wrap(obs, blob):
        res = base(obs, blob)
        res["out_of_band_cells"] = [c for c in res["out_of_band_cells"]
                                    if c["value"] != c["hi"] + 1]
        return res
    b.classify = wrap


def m6():
    """G5 defect: digest salted with id(table) -> digest != sha256(blob)/pin; G6 builds differ."""
    b.digest_of = lambda table: hashlib.sha256(
        (b.blob_of(table) + "|" + str(id(table) // 3)).encode()).hexdigest()[:16]


def m7():
    """G6 defect: second build_b79 call perturbs blob band turn-0 year hi +1."""
    base = BASE["build_b79"]
    calls = {"n": 0}

    def wrap():
        calls["n"] += 1
        res = base()
        if calls["n"] >= 2:
            res = dict(res)
            parsed = json.loads(res["blob"])
            parsed["band"][0]["year"][1] += 1
            res["blob"] = json.dumps(parsed, sort_keys=True, separators=(",", ":"))
        return res
    b.build_b79 = wrap


def m8():
    pass


MUTANTS = [
    ("MU1", m1, ["G0"], "build_b79 returned digest zeroed: G0 blob pin gate reddens"),
    ("MU2", m2, ["G1", "G5", "G6"], "classify counts.in_band one lower (cells intact): G1 "
                                    "partition gate reddens; the changed counts move the "
                                    "artifact digest off DIGEST_PIN so G5/G6 redden"),
    ("MU3", m3, ["G2", "G5", "G6"], "determinism_map reports n_bases deterministic 30/0: G2 "
                                    "map pins redden; the changed map moves the artifact "
                                    "digest off DIGEST_PIN so G5/G6 redden"),
    ("MU4", m4, ["G3", "G5", "G6"], "worklist ranking reversed: G3 worklist pins/order "
                                    "redden; the changed worklist moves the artifact digest "
                                    "off DIGEST_PIN so G5/G6 redden"),
    ("MU5", m5, ["G4", "G5", "G6"], "classify drops above-max cells (value == hi+1) from "
                                    "out-of-band: above-max / single-value-out / "
                                    "clean-trace-one-out probes stop rejecting -> G4 reddens; "
                                    "the probe records carried in the artifact move its "
                                    "digest off DIGEST_PIN so G5/G6 redden (real out-of-band "
                                    "cells unaffected)"),
    ("MU6", m6, ["G5", "G6"], "digest mixed with id(table): G5 digest != sha256(blob)/pin and "
                              "G6 two builds disagree"),
    ("MU7", m7, ["G6"], "second build_b79 call perturbs blob band turn-0 year hi +1: G6 "
                        "two-build blob/digest disagree"),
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
    with open(os.path.join(ROOT, "evidence", "b84_mutate.txt"), "w") as fh:
        fh.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

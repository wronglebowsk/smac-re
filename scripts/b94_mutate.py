#!/usr/bin/env python3
"""B94 mutant harness (Tier A: every gate G0-G5 names its mutant).

Applies ONE defect in-process to sim/playai.py / sim/playaicore.py (or the decoded
B90 byte reader), runs sim.playai.evaluate() and requires the exact declared gate set
to redden; the NO-OP control must redden nothing.  Writes evidence/b94_mutate.txt.
Zero box, /proc, gdb or game-binary load.

  python3 -u scripts/b94_mutate.py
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
from sim import aifoundcore as afc  # noqa: E402
from sim import playai as a  # noqa: E402
from sim import playaicore as pc  # noqa: E402

DICT_NAMES = ("PINS",)
FN_NAMES = ("regression", "score_obs", "digest_of")
BASE = {n: copy.deepcopy(getattr(pc, n)) for n in DICT_NAMES}
FNS = {n: getattr(pc, n) for n in FN_NAMES}
LAW_EXP = pc.LawExpansion
APPLY = pc.LawExpansion.apply_round
AFC_FUNC_BODY = afc.func_body


def reset():
    for n in DICT_NAMES:
        cur = getattr(pc, n)
        cur.clear()
        cur.update(copy.deepcopy(BASE[n]))
    for n in FN_NAMES:
        setattr(pc, n, FNS[n])
    pc.LawExpansion = LAW_EXP
    pc.LawExpansion.apply_round = APPLY
    afc.func_body = AFC_FUNC_BODY


def _mutate_body(fn_name, old, new, count=1):
    base = AFC_FUNC_BODY

    def fake(path, name):
        b = base(path, name)
        if name == fn_name:
            b = b.replace(old, new, count) if count > 0 else b.replace(old, new)
        return b
    afc.func_body = fake


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        R, _st = a.evaluate(write=False)
    return {name.split()[0]: ok for name, ok in R.gates}


def m1():
    """Pin tamper: forced30 trace pin zeroed."""
    pc.PINS["forced30"] = "0" * 16


def m2():
    """Law-table decode defect: decoded FUN_0059ce10 cap local_24 = 3 -> 4."""
    _mutate_body("FUN_0059ce10", "local_24 = 3;", "local_24 = 4;")


def m3():
    """Anti-copy: the law expansion reports the forced trace's n_bases series as fixture."""
    nb = pc.load_forced(pc.FORCED30)["nb"]
    base = APPLY

    def apply_round(self, w, rnd, events, counts):
        base(self, w, rnd, events, counts)
        self.series[-1] = nb[rnd] if rnd < len(nb) else nb[-1]
    pc.LawExpansion.apply_round = apply_round


def m4():
    """Regression literal defect: regression reports literals (29, 30)."""
    base = FNS["regression"]

    def fake():
        r = dict(base())
        r["literals"] = (29, 30)
        return r
    pc.regression = fake


def m5():
    """Score/divergence blinded: score_obs returns (0, None) for every comparison."""
    pc.score_obs = lambda sim_obs, gold_obs: (0, None)


def m6():
    """Digest defect: digest_of salted with id(table) (two builds disagree)."""
    base = FNS["digest_of"]

    def fake(table):
        h, n = base(table)
        return hashlib.sha256((h + "|" + str(id(table))).encode()).hexdigest()[:16], n
    pc.digest_of = fake


def m7():
    """Law-table RNG guard: inject a spaced _rand( call into the FUN_0055f650 body bytes."""
    _mutate_body("FUN_0055f650", "FUN_004cca50(param_1,0);",
                 "FUN_004cca50(param_1,0); /* _rand( */")


def m8():
    """Law-table decode defect: FUN_0055f650 plan predicate (local_48 == 8) -> 9."""
    _mutate_body("FUN_0055f650", "(local_48 == 8)", "(local_48 == 9)", count=-1)


def m9():
    pass


MUTANTS = [
    ("MU1", m1, ["G0"], "PINS forced30 trace pin zeroed -> G0 red (computed pins unchanged)"),
    ("MU2", m2, ["G1", "G5"], "decoded FUN_0059ce10 cap local_24 3->4 -> G1 red; law table in artifact moves G5"),
    ("MU3", m3, ["G2", "G5"], "law expansion reports the forced trace n_bases series as fixture -> G2 red; artifact series move G5"),
    ("MU4", m4, ["G3", "G5"], "regression literals reported (29,30) -> G3 red; artifact moves G5"),
    ("MU5", m5, ["G4", "G5"], "score_obs returns (0, None) -> G4 red; artifact scores move G5"),
    ("MU6", m6, ["G5"], "digest salted with id(table) -> G5 red"),
    ("MU7", m7, ["G1", "G5"], "spurious _rand( injected into FUN_0055f650 body -> b55_rng non-empty G1 red; artifact moves G5"),
    ("MU8", m8, ["G1", "G5"], "FUN_0055f650 plan predicate (local_48 == 8) -> 9 -> G1 red; artifact moves G5"),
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
    with open(os.path.join(ROOT, "evidence", "b94_mutate.txt"), "w") as fh:
        fh.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

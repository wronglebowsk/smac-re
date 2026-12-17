#!/usr/bin/env python3
"""B90 mutant harness (Tier A: every gate G0-G5 names its mutant).

Applies ONE defect in-process to sim/aifound.py / sim/aifoundcore.py, runs
sim.aifound.evaluate() and requires the exact declared gate set to redden; the
NO-OP control must redden nothing.  Writes evidence/b90_mutate.txt only.
Zero box, /proc, gdb or game-binary load.

  python3 -u scripts/b90_mutate.py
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
from sim import aifound as a  # noqa: E402
from sim import aifoundcore as c  # noqa: E402
from sim import podscan as ps  # noqa: E402

NAMES = ("PINS", "STARTUP_TUPLES", "anchor_report", "scan_rng", "found_predicate",
         "site_chooser", "chooser_probe", "forced_replay", "old_first_div", "regression",
         "digest_of", "DIGEST_PIN", "SCORE_LITERALS")
BASE = {n: (copy.deepcopy(getattr(a, n)) if isinstance(getattr(a, n), (dict, list, tuple))
            else getattr(a, n)) for n in NAMES}
CBASE = {"func_body": c.func_body}


def reset():
    for n in NAMES:
        v = BASE[n]
        cur = getattr(a, n)
        if isinstance(v, dict):
            cur.clear()
            cur.update(copy.deepcopy(v))
        elif isinstance(v, list):
            cur[:] = copy.deepcopy(v)
        else:
            setattr(a, n, v)
    for n, v in CBASE.items():
        setattr(c, n, v)


def _mutate_body(fn_name, old, new, count=1):
    base = CBASE["func_body"]

    def fake(path, name):
        b = base(path, name)
        if name == fn_name:
            b = b.replace(old, new, count) if count > 0 else b.replace(old, new)
        return b
    c.func_body = fake


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        R, _st = a.evaluate(write=False)
    return {name.split()[0]: ok for name, ok in R.gates}


def first_better(g, x, y, occ):
    cf, ob = g.catflag(x, y), g.own3(x, y)
    for i in range(25):
        nx, ny = (x + ps.RING_DX[i]) % g.W, y + ps.RING_DY[i]
        if not (0 <= ny < g.H):
            continue
        if g.catflag(nx, ny) != cf or g.own3(nx, ny) != ob:
            continue
        if g.blocked(nx, ny) or (nx, ny) in occ:
            continue
        if g.val(nx, ny) > 0:
            return i
    return None


def m1():
    """Pin tamper: trace_a pin zeroed."""
    a.PINS = dict(BASE["PINS"], trace_a="0" * 16)


def m2():
    """Decode defect (bytes instrument reads): plan predicate mutated 8 -> 9."""
    _mutate_body("FUN_0055f650", "(local_48 == 8)", "(local_48 == 9)", count=-1)


def m3():
    """RNG guard (bytes instrument reads): inject a spaced _rand( into FUN_0055f650."""
    _mutate_body("FUN_0055f650", "(local_48 == 8)", "(local_48 == 8) /* _rand( */")


def m4():
    """Startup tuple defect (bytes instrument reads): local_24 = 3 -> 4 in FUN_0059ce10."""
    _mutate_body("FUN_0059ce10", "local_24 = 3;", "local_24 = 4;")


def m5():
    """Predicate weakened: every case/esi founds."""
    a.found_predicate = lambda case, esi: True


def m6():
    """Chooser blinded to first-better: probe mismatches the brute argmax."""
    base = BASE["chooser_probe"]

    def fake(led):
        r = dict(base(led))
        r["mism"] = [[0, 0]]
        return r
    a.chooser_probe = fake


def m7():
    """Replay defect: the destroy at round 14 is dropped from the rebuilt series."""
    base = BASE["forced_replay"]

    def fake(trace_nb, led):
        r = dict(base(trace_nb, led))
        r["series"] = [v if i != 14 else trace_nb[14] - 1 for i, v in enumerate(r["series"])]
        return r
    a.forced_replay = fake


def m8():
    """Old-fixture divergence check blinded: old_first_div never finds a divergence."""
    a.old_first_div = lambda old_nb, gold_nb: (None, None)


def m9():
    """Regression literal defect: regression reports literals (29, 30)."""
    base = BASE["regression"]

    def fake():
        r = dict(base())
        r["literals"] = (29, 30)
        return r
    a.regression = fake


def m10():
    """Digest defect: digest salted with id(table) (two builds disagree)."""
    base = BASE["digest_of"]

    def fake(table):
        h, n = base(table)
        return hashlib.sha256((h + "|" + str(id(table))).encode()).hexdigest()[:16], n
    a.digest_of = fake


def m11():
    pass


MUTANTS = [
    ("MU1", m1, ["G0"], "PINS trace_a zeroed: trace pin check fails -> G0 red"),
    ("MU2", m2, ["G1", "G5"], "plan8 predicate anchor reported absent -> G1 red; artifact anchors move G5"),
    ("MU3", m3, ["G1", "G5"], "scan_rng reports a spurious LCG ref -> G1 red; artifact anchors move G5"),
    ("MU4", m4, ["G1", "G5"], "startup local_24 caps changed 3/4/5 -> 4/5/6 -> G1 red; artifact tuples move G5"),
    ("MU5", m5, ["G2"], "found_predicate accepts every case/esi -> G2 red"),
    ("MU6", m6, ["G2", "G5"], "chooser probe mismatches brute argmax -> G2 red; artifact probe moves G5"),
    ("MU7", m7, ["G3", "G5"], "replay drops the round-14 destroy from the series -> G3 red; artifact moves G5"),
    ("MU8", m8, ["G3", "G5"], "old_first_div blinded -> G3 red; artifact old divergence moves G5"),
    ("MU9", m9, ["G4", "G5"], "regression literals reported (29,30) -> G4 red; artifact moves G5"),
    ("MU10", m10, ["G5"], "digest salted with id(table) -> G5 red"),
    ("MU11", m11, [], "NO-OP: no defect applied, every gate must stay green"),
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
        if mid == "MU11":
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
        rows.append("RUN PASS %d mutants, NO-OP MU11" % (len(MUTANTS) - 1))
        print(rows[-1])
    with open(os.path.join(ROOT, "evidence", "b90_mutate.txt"), "w") as fh:
        fh.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

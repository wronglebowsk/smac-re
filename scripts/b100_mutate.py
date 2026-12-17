#!/usr/bin/env python3
"""B100 mutant harness (Tier A: every probe gate G0-G6 names its mutant).

Applies ONE defect in-process to sim/foundtime_b100.py (the B100 BLOCKED
probe; sim.foundtime is B111 since s357), runs evaluate(write=False)
and requires the exact declared gate set to redden; the NO-OP control must
redden nothing.  Writes evidence/b100_mutate.txt only.
Zero box, /proc, gdb or game-binary load.

  python3 -u scripts/b100_mutate.py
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
from sim import foundtime_b100 as ft  # noqa: E402

NAMES = ("PINS", "find_calls", "order_checks", "body_of", "blocked_result", "digest_of")
BASE = {n: (copy.deepcopy(getattr(ft, n)) if isinstance(getattr(ft, n), dict)
            else getattr(ft, n)) for n in NAMES}


def reset():
    for n in NAMES:
        v = BASE[n]
        if isinstance(v, dict):
            cur = getattr(ft, n)
            cur.clear()
            cur.update(copy.deepcopy(v))
        else:
            setattr(ft, n, v)


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        R, _st = ft.evaluate(write=False)
    return {name.split()[0]: ok for name, ok in R.gates}


def m1():
    """Pin tamper: trace_a pin zeroed."""
    ft.PINS = dict(BASE["PINS"], trace_a="0" * 16)


def m2():
    """Caller scan defect: an extra bogus FUN_0055f650 call site appears."""
    base = BASE["find_calls"]

    def fake(name):
        r = list(base(name))
        if name == "FUN_0055f650":
            r.append(("shard_013.c", 9999, "FUN_FAKE"))
        return r
    ft.find_calls = fake


def m3():
    """Caller scan defect: the last FUN_005aa030 site is dropped."""
    base = BASE["find_calls"]

    def fake(name):
        r = list(base(name))
        if name == "FUN_005aa030":
            r = r[:-1]
        return r
    ft.find_calls = fake


def m4():
    """Within-turn order defect: the first ordering check is inverted."""
    base = BASE["order_checks"]

    def fake():
        r = dict(base())
        k = next(iter(r))
        r[k] = not r[k]
        return r
    ft.order_checks = fake


def m5():
    """Trigger anchor defect: the governor call is removed from FUN_004ef6d0 body."""
    base = BASE["body_of"]

    def fake(name):
        b = base(name)
        if name == "FUN_004ef6d0":
            b = b.replace("FUN_004e5ae0();", "FUN_004e5ae0 /*x*/();")
        return b
    ft.body_of = fake


def m6():
    """Anti-copy defect: blocked result replaced by a trace-sourced prediction."""
    ft.blocked_result = lambda info: {"predicted": list(ft.EXPECT_FOUNDS),
                                 "source": "trace", "question": ft.QUESTION}


def m7():
    """Digest defect: digest salted with id(table) (two builds disagree)."""
    base = BASE["digest_of"]

    def fake(table):
        h, n = base(table)
        return hashlib.sha256((h + "|" + str(id(table))).encode()).hexdigest()[:16], n
    ft.digest_of = fake


def m8():
    pass


MUTANTS = [
    ("MU1", m1, ["G0", "G6"], "PINS trace_a zeroed -> G0 red; declared pins in artifact move G6"),
    ("MU2", m2, ["G1", "G6"], "extra bogus FUN_0055f650 call site -> G1 red; artifact moves G6"),
    ("MU3", m3, ["G2", "G6"], "one FUN_005aa030 call site dropped -> G2 red; artifact moves G6"),
    ("MU4", m4, ["G3", "G6"], "within-turn order check inverted -> G3 red; artifact moves G6"),
    ("MU5", m5, ["G4", "G6"], "governor call anchor removed from FUN_004ef6d0 -> G4 red; artifact moves G6"),
    ("MU6", m6, ["G5", "G6"], "trace-sourced founding prediction -> G5 red; artifact moves G6"),
    ("MU7", m7, ["G6"], "digest salted with id(table) -> G6 red"),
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
    with open(os.path.join(ROOT, "evidence", "b100_mutate.txt"), "w") as fh:
        fh.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

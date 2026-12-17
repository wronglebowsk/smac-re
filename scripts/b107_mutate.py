#!/usr/bin/env python3
"""B107 mutant harness (Tier A: every gate G0-G7 names its mutant).

Applies ONE defect in-process to sim/prodvisitcore.py / sim/prodvisit.py, runs
evaluate(write=False) and requires the exact declared gate set to redden; the
NO-OP control must redden nothing.  Writes evidence/b107_mutate.txt only.
Zero box, /proc, gdb or game-binary load.

  python3 -u scripts/b107_mutate.py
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
from sim import prodvisit as pv  # noqa: E402
from sim import prodvisitcore as pc  # noqa: E402

PC_NAMES = ("PINS", "order_facts", "chain_facts", "startup_caps",
            "find_calls", "visit_trace", "build_artifact", "colony_branch_for")
PV_NAMES = ("digest_of",)
BASE_PC = {n: (copy.deepcopy(getattr(pc, n)) if isinstance(getattr(pc, n), dict)
               else getattr(pc, n)) for n in PC_NAMES}
BASE_PV = {n: getattr(pv, n) for n in PV_NAMES}


def reset():
    for n in PC_NAMES:
        v = BASE_PC[n]
        if isinstance(v, dict):
            cur = getattr(pc, n)
            cur.clear()
            cur.update(copy.deepcopy(v))
        else:
            setattr(pc, n, v)
    for n in PV_NAMES:
        setattr(pv, n, BASE_PV[n])


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        R, _st = pv.evaluate(write=False)
    return {name.split()[0]: ok for name, ok in R.gates}


def m1():
    """Pin tamper: shard_012.c pin zeroed."""
    pc.PINS = dict(BASE_PC["PINS"], **{"shard_012.c": "0" * 16})


def m2():
    """Order defect: the phase order is inverted."""
    base = BASE_PC["order_facts"]

    def fake():
        r = dict(base())
        r["phase_order"] = list(reversed(r["phase_order"]))
        return r
    pc.order_facts = fake


def m3():
    """Visit-chain defect: the full governor-gate token check is reported false."""
    base = BASE_PC["chain_facts"]

    def fake():
        r = dict(base())
        r["governor_gate_full"] = False
        return r
    pc.chain_facts = fake


def m4():
    """Founder caps defect: the third cap is 6 instead of 5."""
    base = BASE_PC["startup_caps"]

    def fake():
        c = list(base())
        c[-1] = 6
        return tuple(c)
    pc.startup_caps = fake


def m5():
    """Caller defect: an extra bogus FUN_0055f650 call site appears."""
    base = BASE_PC["find_calls"]

    def fake(name):
        r = list(base(name))
        if name == "FUN_0055f650":
            r.append(("shard_013.c", 9999, "FUN_FAKE"))
        return r
    pc.find_calls = fake


def m6():
    """Trace defect: the colony case pays one unit too little."""
    base = BASE_PC["visit_trace"]

    def fake(bases=None):
        t = copy.deepcopy(base(bases))
        t["cases"][0]["pay"][0]["storage_after"] += 1
        return t
    pc.visit_trace = fake


def m7():
    """Scope defect: a governor item choice is invented and scope marked modeled."""
    base = BASE_PC["visit_trace"]
    base_build = BASE_PC["build_artifact"]

    def fake(bases=None):
        t = copy.deepcopy(base(bases))
        for c in t["cases"]:
            if c["gov_called"]:
                c["gov_choice"] = 42
                c["gov_status"] = "MODELED"
            for s in c["steps"]:
                if s.get("op") == "governor_call":
                    s["choice"] = 42
                    s["status"] = "MODELED"
        return t

    def fake_build():
        a = base_build()
        a["scope"]["governor_choice"] = "MODELED"
        return a
    pc.visit_trace = fake
    pc.build_artifact = fake_build


def m8():
    """Digest defect: digest salted with id(table) (two builds disagree)."""
    base = BASE_PV["digest_of"]

    def fake(table):
        h, n = base(table)
        return hashlib.sha256((h + "|" + str(id(table))).encode()).hexdigest()[:16], n
    pv.digest_of = fake


def m9():
    """Colony-branch defect: the decoded branch predicate always returns False."""
    pc.colony_branch_for = lambda plan, world_byte, capacity: False


def m10():
    pass


MUTANTS = [
    ("MU1", m1, ["G0", "G6"], "PINS shard_012.c zeroed -> G0 red; artifact moves G6"),
    ("MU2", m2, ["G1", "G5", "G6"], "phase_order reversed -> G1+G5 red (trace phase order); artifact moves G6"),
    ("MU3", m3, ["G2", "G6"], "governor_gate_full token check false -> G2 red; artifact moves G6"),
    ("MU4", m4, ["G3", "G6"], "startup caps third value 6 -> G3 red; artifact moves G6"),
    ("MU5", m5, ["G4", "G6"], "bogus FUN_0055f650 call site -> G4 red; artifact moves G6"),
    ("MU6", m6, ["G5", "G6"], "colony case storage arithmetic off by one -> G5 red; G6"),
    ("MU7", m7, ["G6", "G7"], "governor choice invented / scope modeled -> G7 red; G6"),
    ("MU8", m8, ["G6"], "digest salted with id(table) -> G6 red"),
    ("MU9", m9, ["G5", "G6"], "colony branch predicate forced False -> G5 red; G6"),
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
    with open(os.path.join(ROOT, "evidence", "b107_mutate.txt"), "w") as fh:
        fh.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

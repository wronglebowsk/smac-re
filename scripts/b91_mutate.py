#!/usr/bin/env python3
"""B91 mutant harness (Tier A: every gate in NAMED ## B91 names its mutant).

Each mutant applies ONE defect in-process to sim/board2core.py and runs the same gates via
sim.board2.evaluate(); a mutant must redden EXACTLY its declared gate set and the NO-OP
control must redden nothing.  All patched names are restored between mutants.  Writes only
evidence/b91_mutate.txt.  Zero box, zero /proc, zero gdb.

  python3 -u scripts/b91_mutate.py
"""
import contextlib
import copy
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import board2 as b2  # noqa: E402
from sim import board2core as bc  # noqa: E402

BASE = {n: getattr(bc, n) for n in
        ("load_traces", "measure", "band_summary", "policy_of", "build_board")}


def reset():
    for n, fn in BASE.items():
        setattr(bc, n, fn)


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        _b, _d, R = b2.evaluate()
    return {name.split()[0]: ok for name, ok in R.gates}


def m1():
    """G0 defect: first golden's observed sha16 zeroed (obs/board intact)."""
    base = BASE["load_traces"]

    def wrap():
        res = copy.deepcopy(base())
        res[0]["sha16"] = "0" * 16
        return res
    bc.load_traces = wrap


def m2():
    """G1 defect: board b70_50t new score shifted +1 (fresh comparator untouched)."""
    base = BASE["build_board"]

    def wrap():
        res = copy.deepcopy(base())
        res["goldens"][1]["scores"]["new"]["score"] += 1
        return res
    bc.build_board = wrap


def m3():
    """G2 defect: comparator measure drops bases_ours from its compared fields."""
    from sim import play as sop

    def wrap(sim_obs, gold_obs):
        return sop.score(sim_obs, gold_obs, fields=("year", "n_bases", "units_ours"))
    bc.measure = wrap


def m4():
    """G3 defect: band summary reports agreement one lower (mode blocks otherwise intact)."""
    base = BASE["band_summary"]

    def wrap():
        res = copy.deepcopy(base())
        for m in bc.MODES:
            res["modes"][m]["counts"]["agreement"] -= 1
        return res
    bc.band_summary = wrap


def m5():
    """G4 defect: policy ratchets b70_50t too (reported_not_ratcheted policy broken)."""
    base = BASE["policy_of"]

    def wrap():
        res = copy.deepcopy(base())
        res["ratchet"] = list(res["ratchet"]) + ["b70_50t"]
        return res
    bc.policy_of = wrap


def m6():
    """G5 defect: second build_board call perturbs golden 0 new score +1."""
    base = BASE["build_board"]
    calls = {"n": 0}

    def wrap():
        calls["n"] += 1
        res = base()
        if calls["n"] >= 2:
            res = copy.deepcopy(res)
            res["goldens"][0]["scores"]["new"]["score"] += 1
        return res
    bc.build_board = wrap


def m7():
    pass


MUTANTS = [
    ("MU1", m1, ["G0"], "load_traces observed sha16 zeroed: G0 golden pin reddens"),
    ("MU2", m2, ["G1", "G5"], "build_board b70_50t new score +1: G1 board == pinned "
                              "measured scores reddens; changed board moves digest off pin -> G5 reddens"),
    ("MU3", m3, ["G2"], "measure drops bases_ours: G2 bases_ours perturbation probe stops "
                        "being rejected; real scores unchanged (bases_ours constant 1) so G1 stays green"),
    ("MU4", m4, ["G3", "G5"], "band_summary agreement count -1: G3 B84 count pins redden; "
                              "changed band summary moves artifact digest off pin -> G5 reddens"),
    ("MU5", m5, ["G4"], "policy_of ratchet adds b70_50t: G4 scoreboard policy reddens "
                        "(policy is not part of the rendered board block, so the block digest stays green)"),
    ("MU6", m6, ["G5"], "second build_board perturbs golden 0 new score +1: G5 two-build "
                        "blob/digest disagree"),
    ("MU7", m7, [], "NO-OP: no defect applied, every gate must stay green"),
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
        if mid == "MU7":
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
        rows.append("RUN PASS %d mutants, NO-OP MU7" % (len(MUTANTS) - 1))
        print(rows[-1])
    with open(os.path.join(ROOT, "evidence", "b91_mutate.txt"), "w") as fh:
        fh.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

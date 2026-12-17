#!/usr/bin/env python3
"""B81 mutant harness (Tier A: every V row in NAMED ## B81 names its mutant).

Each mutant applies ONE defect in-process to sim/golden50.py (or the pins it reads) and runs the
same gates via sim.golden50.evaluate(); a mutant must redden EXACTLY its declared gate set and
the NO-OP control must redden nothing.  All patched names are restored between mutants.  Writes
only evidence/b81_mutate.txt.  Zero box, zero /proc, zero gdb.

  python3 -u scripts/b81_mutate.py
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
from sim import golden50 as b  # noqa: E402

NAMES = ("GOLDEN50", "SIM50", "M289", "M289_VS_50T", "load_trace50", "obs_of", "perturb",
         "sim_score", "primary_score", "m289_vs_50t", "build_table", "digest_of", "blob_of",
         "model_obs", "measure", "writes_primary_scores")
BASE = {n: (copy.deepcopy(getattr(b, n)) if isinstance(getattr(b, n), (dict, list))
            else getattr(b, n)) for n in NAMES}


def reset():
    for n in NAMES:
        v = BASE[n]
        cur = getattr(b, n)
        if isinstance(v, dict):
            cur.clear()
            cur.update(copy.deepcopy(v))   # in place: golden50core shares these dicts
        elif isinstance(v, list):
            cur[:] = copy.deepcopy(v)
        else:
            setattr(b, n, v)


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        _t, _d, R = b.evaluate()
    return {name.split()[0]: ok for name, ok in R.gates}


def m1():
    """Pin tamper: the trace_b70_50t sha16 pin is zeroed."""
    b.GOLDEN50["sha16"] = "0" * 16


def m2():
    """Comparator-identity defect: perturb returns an unperturbed copy."""
    b.perturb = lambda obs, idx, field, delta=1: [dict(o) for o in obs]


def m3():
    """Secondary-score defect: sim_score drops the first modeled turn ([1:])."""
    base = BASE["sim_score"]
    b.sim_score = lambda sim_obs, gold_obs: base(sim_obs[1:], gold_obs)


def m4():
    """Primary-anchor defect: primary_score truncates the modeled timeline to 25 turns."""
    base = BASE["primary_score"]
    b.primary_score = lambda sim_obs, m289_obs: base(sim_obs[:25], m289_obs)


def m5():
    """Artifact/determinism defect: digest salted with id(table)."""
    b.digest_of = lambda table: hashlib.sha256(
        (b.blob_of(table) + "|" + str(id(table) // 3)).encode()).hexdigest()[:16]


def m6():
    pass


MUTANTS = [
    ("MU1", m1, ["G0", "G4"], "GOLDEN50['sha16'] zeroed: G0 pin gate reddens and the artifact "
                               "carries the zeroed pin, moving the pinned G4 digest (37f295086f36d554)"),
    ("MU2", m2, ["G1"], "perturb is a no-op copy: the four one-cell identity probes no longer "
                        "diverge -> G1 reddens"),
    ("MU3", m3, ["G2", "G4"], "sim_score models from turn 2 ([1:]): both sim-vs-50t scores/"
                              "divergences move to turn 1 -> G2 reddens; scores in the artifact "
                              "move the pinned G4 digest"),
    ("MU4", m4, ["G3", "G4"], "primary_score truncates the modeled timeline to 25 turns: sim vs "
                              "m289 scores 25/25 not 30/30 -> G3 reddens; scores in the artifact "
                              "move the pinned G4 digest"),
    ("MU5", m5, ["G4"], "digest salted with id(table): build digest != sha256(blob) and the two "
                        "builds disagree -> G4 reddens"),
    ("MU6", m6, [], "NO-OP: no defect applied, every gate must stay green"),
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
        if mid == "MU6":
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
        rows.append("RUN PASS %d mutants, NO-OP MU6" % (len(MUTANTS) - 1))
        print(rows[-1])
    with open(os.path.join(ROOT, "evidence", "b81_mutate.txt"), "w") as f:
        f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

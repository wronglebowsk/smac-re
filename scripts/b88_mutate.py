#!/usr/bin/env python3
"""B88 mutant harness (Tier A: every V row in NAMED ## B88 names its mutant).

Each mutant applies ONE defect in-process to sim/seedpin50.py (or the constants/core it
reads) and runs the same gates via sim.seedpin50.evaluate(); a mutant must redden EXACTLY
its declared gate set and the NO-OP control must redden nothing.  All patched names are
restored between mutants.  Writes only evidence/b88_mutate.txt.  Zero box, zero /proc, zero gdb.

  python3 -u scripts/b88_mutate.py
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
from sim import seedpin50 as b  # noqa: E402
from sim import seedpin50core as c  # noqa: E402

NAMES = ("FORCED_CLOCK", "FORCED_HEX", "SHA_A", "SHA_B", "SHA_GDB_A", "SHA_GDB_B",
         "SHA_HOOK", "SITES", "SEED_SITES", "HOOK_BPS", "HOOK_MEM_READS", "HOOK_GDB",
         "TRACE_A", "TRACE_B", "GDB_A", "GDB_B", "TURNS", "START", "START_FIELDS",
         "START_FULL", "M289", "PRIMARY_DIGESTS", "NORM_KEYS", "NORM_PIN", "STATE_KEYS",
         "HARNESS_KEYS", "SCHEMA", "PERTURB", "SIM50", "DIGEST_PIN", "BLOB_BYTES_PIN",
         "FIELDS", "FIELDS_PIN", "MODES", "parse_gdb", "compare_rows", "norm_rows",
         "perturb", "sim_score", "primary_score", "score_obs", "digest_of", "blob_of",
         "ROW0_GOLDEN", "ROW50_GOLDEN")
CORE_NAMES = ("FORCED_CLOCK", "FORCED_HEX", "SHA_A", "SHA_B", "SHA_GDB_A", "SHA_GDB_B",
              "SHA_HOOK", "SITES", "SEED_SITES", "HOOK_BPS", "HOOK_MEM_READS", "HOOK_GDB",
              "TRACE_A", "TRACE_B", "GDB_A", "GDB_B", "TURNS", "START", "START_FIELDS",
              "START_FULL", "M289", "PRIMARY_DIGESTS", "NORM_KEYS", "NORM_PIN", "STATE_KEYS",
              "HARNESS_KEYS", "SCHEMA", "PERTURB", "MODES", "FIELDS", "FIELDS_PIN",
              "DIGEST_PIN", "BLOB_BYTES_PIN")
BASE = {n: (copy.deepcopy(getattr(b, n)) if isinstance(getattr(b, n), (dict, list))
            else getattr(b, n)) for n in NAMES}
CBASE = {n: getattr(c, n) for n in CORE_NAMES}


def reset():
    for n in NAMES:
        v = BASE[n]
        cur = getattr(b, n)
        if isinstance(v, dict):
            cur.clear()
            cur.update(copy.deepcopy(v))
        elif isinstance(v, list):
            cur[:] = copy.deepcopy(v)
        else:
            setattr(b, n, v)
    for n in CORE_NAMES:
        setattr(c, n, CBASE[n])


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        _t, _d, R = b.evaluate()
    return {name.split()[0]: ok for name, ok in R.gates}


def m1():
    """Pin tamper: the forced clock constant is changed to 1."""
    b.FORCED_CLOCK = c.FORCED_CLOCK = 1
    b.FORCED_HEX = c.FORCED_HEX = "0x1"


def m2():
    """Box-read state tamper: parse_gdb reports zeroed CRT / LCG states."""
    base = BASE["parse_gdb"]

    def fake(path):
        g = base(path)
        for k in ("crt", "lcg_init", "lcg_climate"):
            g[k] = [0]
        return g
    b.parse_gdb = fake


def m3():
    """Trace pin tamper: trace A sha16 pin is zeroed."""
    b.SHA_A = c.SHA_A = "0" * 16


def m4():
    """Row-equality defect: compare_rows ignores the state_after key."""
    base = BASE["compare_rows"]

    def blind(x, y):
        strip = lambda rows: [{k: v for k, v in r.items() if k != "state_after"} for r in rows]
        return base(strip(x), strip(y))
    b.compare_rows = blind


def m5():
    """Comparator-identity defect: perturb returns an unperturbed copy."""
    b.perturb = lambda obs, idx, field, delta=1: [dict(o) for o in obs]


def m6():
    """Measured-score defect: sim_score drops the first modeled turn ([1:])."""
    base = BASE["sim_score"]
    b.sim_score = lambda sim_obs, gold_obs: base(sim_obs[1:], gold_obs)


def m7():
    """Artifact/determinism defect: digest salted with id(table)."""
    b.digest_of = lambda table: hashlib.sha256(
        (b.blob_of(table) + "|" + str(id(table) // 3)).encode()).hexdigest()[:16]


def m8():
    """Comparator drop/extra defect: score_obs returns (0, None) on a short observed list."""
    base = BASE["score_obs"]
    b.score_obs = lambda sim_obs, gold_obs: ((0, None) if len(sim_obs) < len(gold_obs)
                                            else base(sim_obs, gold_obs))


def m9():
    """Key-set defect: the row projection drops its last key (moves_verified)."""
    b.NORM_KEYS = c.NORM_KEYS = tuple(BASE["NORM_KEYS"][:-1])


def m10():
    pass


MUTANTS = [
    ("MU1", m1, ["G0", "G4"], "FORCED_CLOCK changed to 1: the box-read seeded states no longer "
                               "equal the forced value -> G0 reddens; the artifact forced_clock "
                               "moves the pinned G4 digest"),
    ("MU2", m2, ["G0", "G4"], "parse_gdb zeroes the CRT/LCG state reads: the seeded-state print "
                               "is gone -> G0 reddens; seeded_states in the artifact move the "
                               "G4 digest"),
    ("MU3", m3, ["G0", "G4"], "SHA_A zeroed: trace A sha16 != pin -> G0 reddens; the artifact "
                               "pin moves the G4 digest"),
    ("MU4", m4, ["G1"], "compare_rows ignores state_after: the synthetic state_after probe no "
                        "longer flags -> G1 reddens (row equality blinded)"),
    ("MU5", m5, ["G2"], "perturb is a no-op copy: the four one-cell identity probes no longer "
                        "diverge -> G2 reddens"),
    ("MU6", m6, ["G3", "G4"], "sim_score drops the first modeled turn: sim-vs-forced scores move "
                              "-> G3 reddens; scores in the artifact move the G4 digest"),
    ("MU7", m7, ["G4"], "digest salted with id(table): build digest != sha256(blob) and two "
                        "builds disagree -> G4 reddens"),
    ("MU8", m8, ["G2"], "score_obs returns (0, None) on a short observed list: the dropped-row "
                        "probe no longer names the turn-field divergence -> G2 reddens"),
    ("MU9", m9, ["G0", "G1", "G4"], "NORM_KEYS projection drops moves_verified: G0 NORM_KEYS != "
                                    "NORM_PIN reddens, G1 normalized row key set != NORM_PIN "
                                    "reddens, compared_keys in the artifact move the G4 digest"),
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
    with open(os.path.join(ROOT, "evidence", "b88_mutate.txt"), "w") as f:
        f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

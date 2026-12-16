#!/usr/bin/env python3
"""B71 mutant harness (Tier A: every V row in NAMED ## B71 names its mutant).

Each mutant applies ONE defect in-process to sim/goldens.py (or the pins it reads) and runs
the same gates via sim.goldens.evaluate(); a mutant must redden EXACTLY its declared gate set
and the NO-OP control must redden nothing.  No evidence file is written by this harness except
evidence/b71_mutate.txt.  Zero box, zero /proc, zero gdb.

  python3 -u scripts/b71_mutate.py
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
from sim import goldens as b  # noqa: E402
from sim import play as sop  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
BASE = {
    "RUNS": copy.deepcopy(b.RUNS), "load_run": b.load_run, "table_ok": b.table_ok,
    "compare": b.compare, "digest_of": b.digest_of, "model_timeline": b.model_timeline,
    "score": sop.score,
}


def reset():
    b.RUNS = copy.deepcopy(BASE["RUNS"])
    b.load_run = BASE["load_run"]
    b.table_ok = BASE["table_ok"]
    b.compare = BASE["compare"]
    b.digest_of = BASE["digest_of"]
    b.model_timeline = BASE["model_timeline"]
    sop.score = BASE["score"]


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        _table, _digest, R = b.evaluate()
    return {name.split()[0]: ok for name, ok in R.gates}


def m1():
    """Pin tamper: m294adv sha16 pin zeroed."""
    b.RUNS[0]["sha16"] = "0" * 16


def m2():
    """Loaded-header tamper: every load_run seeds the header seed +1."""
    base = BASE["load_run"]

    def wrap(path):
        g = base(path)
        g["seed"] += 1
        return g
    b.load_run = wrap


def m3():
    """Loaded-row tamper: row 10 state_after n_bases +1 (continuity/delta breach)."""
    base = BASE["load_run"]

    def wrap(path):
        g = base(path)
        g["rows"][10]["state_after"]["n_bases"] += 1
        return g
    b.load_run = wrap


def m4():
    """Table gate neutered: table_ok always True (a UNMODELED-START row stops failing)."""
    b.table_ok = lambda rows: True


def m5():
    """Silent 0: an UNMODELED-START row is reported as ok (anchored at the header state)
    with score 0 instead."""
    base = BASE["compare"]

    def wrap(hdr, obs, models):
        res = base(hdr, obs, models)
        if res["status"] == "UNMODELED-START":
            res["status"] = "ok"
            res["score"] = 0
            res["divergence"] = None
            res["matched_mode"] = "sav"
            res["matched"] = {"mode": "sav", "year": hdr["year"],
                              "state": {k: hdr[k] for k in b.STATE_FIELDS},
                              "nb_delta": 0, "uo_delta": 0}
        return res
    b.compare = wrap


def m6():
    """Score-table pin tamper: m292 divergence pin turn 1 -> 2."""
    b.RUNS[1]["div"] = {"turn": 2, "field": "n_bases", "sim": 20, "golden": 21}


def m7():
    """Digest salted with id(table): G5 digest != sha256(blob) and G6 builds disagree."""
    b.digest_of = lambda table: hashlib.sha256(
        (b.blob_of(table) + "|" + str(id(table) // 3)).encode()).hexdigest()[:16]


def m8():
    """Second-build modeled timeline tampered: the sav model of the G6 build (call 5) gets
    states[2151] n_bases +1 (the m294adv anchor), leaving the first build intact."""
    base = BASE["model_timeline"]
    calls = {"n": 0}

    def wrap(mode, turns=b.HORIZON):
        calls["n"] += 1
        model = base(mode, turns)
        if calls["n"] >= 5 and mode == "sav":
            model["states"][2151]["n_bases"] += 1
        return model
    b.model_timeline = wrap


def m9():
    """Comparator forced identity: sim.play.score always returns (len(sim), None)."""
    sop.score = lambda sim, gold, fields=None: (len(sim), None)


def m10():
    """Anchor shifted: compare() anchors every run at header start year + 1."""
    base = BASE["compare"]

    def wrap(hdr, obs, models):
        h2 = dict(hdr)
        h2["year"] = hdr["year"] + 1
        return base(h2, obs, models)
    b.compare = wrap


def m11():
    """Comparator output shifted: a positive compare() score is decremented by 1."""
    base = BASE["compare"]

    def wrap(hdr, obs, models):
        res = base(hdr, obs, models)
        if res["score"] is not None and res["score"] > 0:
            res["score"] -= 1
        return res
    b.compare = wrap


def m12():
    pass


MUTANTS = [
    ("MU1", m1, ["G0"], "RUNS[0] sha16 pin zeroed: G0 pins gate reddens"),
    ("MU2", m2, ["G0"], "load_run seeds the header seed +1: G0 header literal gate reddens"),
    ("MU3", m3, ["G1"], "loaded row 10 state_after n_bases +1: G1 continuity/delta gate "
                        "reddens (score/divergence and anchors untouched)"),
    ("MU4", m4, ["G3"], "table_ok forced True: the UNMODELED-START probes stop failing the "
                        "table gate -> G3 reddens"),
    ("MU5", m5, ["G3"], "UNMODELED-START reported as ok score 0 (silent 0): the probes no "
                        "longer print UNMODELED-START / score None -> G3 reddens"),
    ("MU6", m6, ["G4"], "m292 divergence pin turn 1 -> 2: G4 score table pin gate reddens"),
    ("MU7", m7, ["G5", "G6"], "digest mixed with id(table): G5 digest != sha256(blob) and G6 "
                              "two builds disagree"),
    ("MU8", m8, ["G6"], "second-build sav modeled timeline states[2151] n_bases +1: G6 "
                        "determinism blob/digest disagree"),
    ("MU9", m9, ["G2", "G4", "G5", "G6"], "sim.play.score forced to identity (len, None): G2 "
                                          "identity controls redden, G4 measured scores 37/26/24 != "
                                          "pins, G5 run scores != pins, G6 table-shape pin-score "
                                          "check reddens"),
    ("MU10", m10, ["G3"], "compare() anchors every run at header start year + 1: G3 matched-modeled-"
                          "start pins redden (score/divergence untouched)"),
    ("MU11", m11, ["G4", "G5"], "compare() decrements a positive score by 1: G4 score pins and G5 "
                                "run scores != pins redden"),
    ("MU12", m12, [], "NO-OP: no defect applied, every gate must stay green"),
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
        if mid == "MU12":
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
        rows.append("RUN PASS %d mutants, NO-OP MU12" % (len(MUTANTS) - 1))
        print(rows[-1])
    os.makedirs(EVID, exist_ok=True)
    with open(os.path.join(EVID, "b71_mutate.txt"), "w") as f:
        f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

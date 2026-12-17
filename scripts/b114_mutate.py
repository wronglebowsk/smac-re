#!/usr/bin/env python3
"""B114 mutant harness (Tier A: every gate G0-G6 names its mutant).

Applies ONE defect in-process to sim/destroycore.py / sim/destroy.py, runs
evaluate(write=False) and requires the exact declared gate set to redden; the
NO-OP control must redden nothing.  Writes evidence/b114_mutate.txt only.
Zero box, /proc, gdb or game-binary load.

  python3 -u scripts/b114_mutate.py
"""
import contextlib
import copy
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import destroy as dv      # noqa: E402
from sim import destroycore as dc  # noqa: E402

DC_NAMES = ("PINS", "ANCHORS", "capture_law", "starve_law", "destroy_array",
            "destroy_len", "corpus_events", "save_inputs", "guard_terms",
            "destroy_census", "census_lines_ok", "cede_no_pop", "cede_record")
DV_NAMES = ("digest_of", "replay")
BASE_DC = {n: getattr(dc, n) for n in DC_NAMES}
BASE_DV = {n: getattr(dv, n) for n in DV_NAMES}


def reset():
    for n in DC_NAMES:
        setattr(dc, n, BASE_DC[n])
    for n in DV_NAMES:
        setattr(dv, n, BASE_DV[n])


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        R, _ok = dv.evaluate(write=False)
    return {name.split()[0]: ok for name, ok in R.gates}


def m1():
    """Pin tamper: shard_012.c pin zeroed."""
    dc.PINS = dict(BASE_DC["PINS"], **{"shard_012.c": "0" * 16})


def m2():
    """Guard defect: the human-seen term is dropped from the term set."""
    base = BASE_DC["guard_terms"]

    def fake():
        g = dict(base())
        g["(DAT_00985b10 & (&DAT_0095da1a)"] = False
        return g
    dc.guard_terms = fake


def m3():
    """Capture defect: pop==2 also dies (destroy at pop 2)."""
    base = BASE_DC["capture_law"]

    def fake(pop, prev_owner, new_owner, **kw):
        out, q = base(pop, prev_owner, new_owner, **kw)
        if out == "capture" and pop == 2 and q == 1:
            return "destroy", 0
        return out, q
    dc.capture_law = fake


def m4():
    """Destroy-core defect: move-last instead of shift-left."""
    dc.destroy_array = BASE_DC["destroy_array"].__globals__["destroy_last_array"]


def m5():
    """Census defect: a bogus FUN_004e4e10 call site appears."""
    base = BASE_DC["destroy_census"]

    def fake():
        r = list(base())
        r.append(("shard_013.c", 9999, "FUN_FAKE"))
        return r
    dc.destroy_census = fake


def m6():
    """Corpus defect: destroy detection disabled."""
    base = BASE_DC["corpus_events"]

    def fake(snap):
        adds, des, tr = base(snap)
        return adds, [], tr
    dc.corpus_events = fake


def m7():
    """Corpus defect: destroy accepted as move-last (shift-left flag false)."""
    base = BASE_DC["corpus_events"]

    def fake(snap):
        adds, des, tr = base(snap)
        for d in des:
            d["shiftleft"] = False
        return adds, des, tr
    dc.corpus_events = fake


def m8():
    """Input defect: human-seen forced True at (16,4)."""
    base = BASE_DC["save_inputs"]

    def fake(tiles):
        r = base(tiles)
        r["tile4"] = dict(r["tile4"])
        r["tile4"]["16,4"] = r["tile4"]["16,4"] | dc.HUMAN_MASK
        return r
    dc.save_inputs = fake


def m9():
    """Starve-arm defect: the starvation arm returns capture instead of destroy."""
    dc.starve_law = lambda pop, protected=False: ("capture", pop)


def m10():
    """Replay defect: the 2166 destroy transform is dropped from the replay."""
    base = BASE_DV["replay"]

    def fake(snap, apply_destroy=True):
        return base(snap, apply_destroy=False)
    dv.replay = fake


def m11():
    """Digest defect: digest salted with id(blob) (two builds disagree)."""
    base = BASE_DV["digest_of"]

    def fake(blob):
        return base(blob + "|" + str(id(blob)))
    dv.digest_of = fake


def m13():
    """Guard defect: the pop-- token is dropped from the term set."""
    base = BASE_DC["guard_terms"]

    def fake():
        g = dict(base())
        g["(&DAT_0095da16)[iVar14] + -1"] = False
        return g
    dc.guard_terms = fake


def m14():
    """Cede defect: FUN_005437d0 body reported as touching the pop array."""
    dc.cede_no_pop = lambda: {"span": [30298, 30468], "pop_refs": [30500],
                              "ok": False}


def m15():
    """Census-line defect: a pinned census line is reported unreadable."""
    dc.census_lines_ok = lambda: False


def m16():
    pass


MUTANTS = [
    ("MU1", m1, ["G0"], "PINS shard_012.c zeroed -> G0 red only (artifact pins are computed sha16, not PINS)"),
    ("MU2", m2, ["G1", "G6"], "human-seen guard term dropped -> G1 red; G6"),
    ("MU3", m3, ["G1", "G6"], "capture_law kills pop 2 -> truth table G1 red; artifact G6"),
    ("MU4", m4, ["G2", "G5", "G6"], "destroy_array move-last -> G2 synthetic, G5 array, G6"),
    ("MU5", m5, ["G3", "G6"], "bogus census site -> G3 red; artifact G6"),
    ("MU6", m6, ["G4", "G6"], "destroy detection disabled -> G4 red; replay G6"),
    ("MU7", m7, ["G4"], "shift-left flag false -> G4 red only"),
    ("MU8", m8, ["G5", "G6"], "human_seen forced True at (16,4) -> G5 red; G6"),
    ("MU9", m9, ["G5", "G6"], "starve arm returns capture -> G5 red; artifact G6"),
    ("MU10", m10, ["G6"], "replay drops 2166 destroy -> G6 red only"),
    ("MU11", m11, ["G6"], "digest salted with id(blob) -> G6 red only"),
    ("MU13", m13, ["G1", "G6"], "guard pop-- token dropped -> G1 red; G6"),
    ("MU14", m14, ["G4"], "cede pop-array ref -> G4 red only"),
    ("MU15", m15, ["G3"], "census-line re-read false -> G3 red only"),
    ("MU16", m16, [], "NO-OP: no defect applied, every gate must stay green"),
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
        if not want:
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
        rows.append("RUN PASS %d mutants, NO-OP %s" % (len(MUTANTS) - 1, MUTANTS[-1][0]))
        print(rows[-1])
    with open(os.path.join(ROOT, "evidence", "b114_mutate.txt"), "w") as fh:
        fh.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

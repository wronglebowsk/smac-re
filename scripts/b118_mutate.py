#!/usr/bin/env python3
"""B118 mutant harness (Tier A: every gate G0-G5 names its mutant).

Applies ONE defect in-process to sim/playlaw.py / sim/playlawcore.py, runs
playlaw.evaluate(write=False) and requires the exact declared gate set to redden;
the NO-OP control must redden nothing. Writes evidence/b118_mutate.txt only.
Zero box, /proc, gdb or game-binary load.

  python3 -u scripts/b118_mutate.py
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
from sim import playlaw as pw  # noqa: E402
from sim import playlawcore as pl  # noqa: E402

BASE = {
    "PINS": copy.deepcopy(pl.PINS),
    "FIRST_DIV": copy.deepcopy(pl.FIRST_DIV),
    "schedule_from_prod": pl.schedule_from_prod,
    "schedule_from_snaps": pl.schedule_from_snaps,
    "regression": pl.regression,
    "score_obs": pl.score_obs,
    "digest_of": pl.digest_of,
}
BASE_APPLY = pl.PlayLawExpansion.apply_round
EVID = os.path.join(ROOT, "evidence", "b118_mutate.txt")


def reset():
    cur = pl.PINS
    cur.clear()
    cur.update(copy.deepcopy(BASE["PINS"]))
    pl.FIRST_DIV.clear()
    pl.FIRST_DIV.update(copy.deepcopy(BASE["FIRST_DIV"]))
    for n in ("schedule_from_prod", "schedule_from_snaps", "regression",
              "score_obs", "digest_of"):
        setattr(pl, n, BASE[n])
    pl.PlayLawExpansion.apply_round = BASE_APPLY


def redset():
    with contextlib.redirect_stdout(io.StringIO()):
        R, _dg = pw.evaluate(write=False)
    return [name.split()[0] for name, ok in R.gates if not ok]


def m1():
    """Pin tamper: the p58_prod.txt sha16 pin is zeroed."""
    pl.PINS = dict(BASE["PINS"], p58_prod="0" * 16)


def m2():
    """Anti-copy (i): schedule_from_prod is fed the trace's n_bases deltas."""
    def from_trace(text):
        td = pl.trace_delta_turns(pl.FORCED30)
        founders = [[t, 0, 0, 0, None] for t in td["founders"]]
        destroys = [[t, 0, 0, 0] for t in td["destroys"]]
        return {"founders": sorted(founders), "destroys": sorted(destroys),
                "transfers": []}
    pl.schedule_from_prod = from_trace


def m3():
    """Anti-copy (ii): both derivations bypass the snapshots and return the law output."""
    def const_prod(text):
        return copy.deepcopy(pl.EXPECTED_SCHED)

    def const_snaps(text):
        return copy.deepcopy(pl.EXPECTED_SCHED)
    pl.schedule_from_prod = const_prod
    pl.schedule_from_snaps = const_snaps


def m4():
    """Independent re-derivation defect: snapshot founders shift live turn +1."""
    base = BASE["schedule_from_snaps"]

    def bad(text):
        s = base(text)
        return {"founders": sorted([[f[0] + 1, f[1], f[2], f[3], f[4]]
                                    for f in s["founders"]]),
                "destroys": s["destroys"], "transfers": s["transfers"]}
    pl.schedule_from_snaps = bad


def m5():
    """Expansion ignores the law schedule: founders are never applied."""
    base = BASE_APPLY

    def apply_round(self, w, rnd, events, counts):
        saved = self.founders
        self.founders = []
        try:
            return base(self, w, rnd, events, counts)
        finally:
            self.founders = saved
    pl.PlayLawExpansion.apply_round = apply_round


def m6():
    """Parity-literal defect: regression reports literals (29, 30)."""
    base = BASE["regression"]

    def fake():
        r = dict(base())
        r["literals"] = (29, 30)
        return r
    pl.regression = fake


def m7():
    """Score changed: score_obs reports every score + 1."""
    base = BASE["score_obs"]

    def fake(sim_obs, gold_obs):
        sc, dv = base(sim_obs, gold_obs)
        return sc + 1, dv
    pl.score_obs = fake


def m8():
    """Digest defect: digest_of salted with id(table) (builds disagree)."""
    base = BASE["digest_of"]

    def fake(table):
        h, n = base(table)
        return hashlib.sha256((h + "|" + str(id(table))).encode()).hexdigest()[:16], n
    pl.digest_of = fake


def m9():
    """Destroy skipped: the expansion leaves the destroyed base in place."""
    base = BASE_APPLY

    def apply_round(self, w, rnd, events, counts):
        saved = self.destroys
        self.destroys = []
        try:
            return base(self, w, rnd, events, counts)
        finally:
            self.destroys = saved
    pl.PlayLawExpansion.apply_round = apply_round


def m10():
    """Transfers skipped: the expansion never changes a base owner."""
    base = BASE_APPLY

    def apply_round(self, w, rnd, events, counts):
        saved = self.transfers
        self.transfers = []
        try:
            return base(self, w, rnd, events, counts)
        finally:
            self.transfers = saved
    pl.PlayLawExpansion.apply_round = apply_round


def m11():
    """Transfer misclassified: snapshot diff turns owner changes into destroy+found."""
    base = BASE["schedule_from_snaps"]

    def bad(text):
        s = base(text)
        f = list(s["founders"])
        d = list(s["destroys"])
        for live, src, dst, x, y in s["transfers"]:
            d.append([live, src, x, y])
            f.append([live, dst, x, y, 0])
        return {"founders": sorted(f), "destroys": sorted(d), "transfers": []}
    pl.schedule_from_snaps = bad


def m12():
    """Regression score changed: m289 reported 29 for both modes (literals stay 30)."""
    base = BASE["regression"]

    def fake():
        r = dict(base())
        r["new"] = dict(r["new"], score=29)
        r["sav"] = dict(r["sav"], score=29)
        return r
    pl.regression = fake


def m13():
    """FIRST_DIV literal tampered: pinned divergence turn 10 -> 11."""
    pl.FIRST_DIV["turn"] = 11


MUTANTS = [
    ("MU1", m1, ["G0"], "PINS p58_prod pin zeroed -> G0 red"),
    ("MU2", m2, ["G1", "G2", "G5"],
     "schedule_from_prod fed trace n_bases deltas -> G1 red; runs move G2/G5"),
    ("MU3", m3, ["G1"], "both derivations return the law output -> perturb probes redden G1"),
    ("MU4", m4, ["G1"], "snapshot re-derivation off-by-one live turn -> G1 red"),
    ("MU5", m5, ["G2", "G5"], "expansion drops founders -> G2 red; artifact moves G5"),
    ("MU6", m6, ["G3", "G5"], "regression literals (29,30) -> G3 red; artifact moves G5"),
    ("MU7", m7, ["G4", "G5"], "score_obs +1 -> G4 red; artifact scores move G5"),
    ("MU8", m8, ["G5"], "digest salted with id(table) -> G5 red"),
    ("MU9", m9, ["G2", "G5"], "expansion skips destroy -> G2 red; artifact moves G5"),
    ("MU10", m10, ["G2", "G5"], "expansion skips transfers -> G2 red; artifact moves G5"),
    ("MU11", m11, ["G1"], "snapshot diff misclassifies transfer as destroy+found -> G1 red"),
    ("MU12", m12, ["G3", "G5"], "regression actual score 29 -> G3 red; artifact moves G5"),
    ("MU13", m13, ["G4"], "FIRST_DIV literal turn 10->11 -> G4 red"),
    ("MU14", lambda: None, [], "NO-OP: no defect applied, every gate must stay green"),
]


def main():
    lines = ["B118 sim.playlaw mutant harness: one named defect per gate + NO-OP"]
    ok_all = True
    for mid, fn, exp, why in MUTANTS:
        reset()
        fn()
        got = redset()
        reset()
        ok = got == exp
        ok_all = ok_all and ok
        lines.append("%-4s red %-14s expect %-14s %s  %s"
                     % (mid, ",".join(got) or "-", ",".join(exp) or "-",
                        "ok" if ok else "MISMATCH", why))
    lines.append("RUN %s %d mutants, NO-OP MU14" % ("PASS" if ok_all else "FAIL",
                                                   len(MUTANTS) - 1))
    with open(EVID, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())

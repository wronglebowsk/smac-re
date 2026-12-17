#!/usr/bin/env python3
"""B98 mutant harness (Tier A: every V row in NAMED ## B98 names its mutant).

Each mutant applies ONE defect in-process to sim/combat5.py's namespace, then
runs the same gates via sim.combat5.measure(); a mutant must redden EXACTLY its
declared gate set and the NO-OP control must redden nothing.  Writes
evidence/b98_mutate.txt only.  Zero box, zero /proc, zero gdb.

  python3 -u scripts/b98_mutate.py
"""
import contextlib
import copy
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import combat5 as b  # noqa: E402
from sim import combat4 as C4  # noqa: E402

EVID = os.path.join(ROOT, "evidence", "b98_mutate.txt")
BASE = {
    "TYPE_OFF": copy.deepcopy(b.TYPE_OFF),
    "REGRESS": copy.deepcopy(b.REGRESS),
    "RING_ALLIED": b.RING_ALLIED, "RING_ENEMY": b.RING_ENEMY,
    "DMG_ADD_MULT": b.DMG_ADD_MULT,
    "_line": b._line, "_better": b._better,
    "_scan_own_ring": b._scan_own_ring,
    "_is_foreign_base": b._is_foreign_base,
    "bf5_detail": b.bf5_detail, "febe0_5": b.febe0_5,
    "doc": b.__doc__, "CF": C4.base_factor,
}


def reset():
    b.TYPE_OFF = copy.deepcopy(BASE["TYPE_OFF"])
    b.REGRESS = copy.deepcopy(BASE["REGRESS"])
    b.RING_ALLIED = BASE["RING_ALLIED"]
    b.RING_ENEMY = BASE["RING_ENEMY"]
    b.DMG_ADD_MULT = BASE["DMG_ADD_MULT"]
    b._line = BASE["_line"]
    b._better = BASE["_better"]
    b._scan_own_ring = BASE["_scan_own_ring"]
    b._is_foreign_base = BASE["_is_foreign_base"]
    b.bf5_detail = BASE["bf5_detail"]
    b.febe0_5 = BASE["febe0_5"]
    b.__doc__ = BASE["doc"]
    C4.base_factor = BASE["CF"]


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        g, _rows = b.measure()
    return {n: ok for n, ok in g}


def mu1():
    """G0 pin: TYPE_OFF class offset shifted off +0x2a."""
    b.TYPE_OFF["cls"] = 0x2b


def mu2():
    """G1: clause A attacker-owner-0 arm dropped (returns 3)."""
    orig = BASE["bf5_detail"]

    def bad(att, defn, w):
        f, arm = orig(att, defn, w)
        if arm == "clauseA" and att is not None and att["owner"] == 0:
            return 3, "c=1"
        return f, arm

    b.bf5_detail = bad


def mu3():
    """G1+G2: clause B defender native-psi c=2 arm dropped."""
    orig = BASE["bf5_detail"]

    def bad(att, defn, w):
        f, arm = orig(att, defn, w)
        if arm == "c=2":
            return 3, "c=1"
        return f, arm

    b.bf5_detail = bad


def mu4():
    """G1: clause C attacker-land arm (0x200000) fires for air attackers."""
    orig = BASE["bf5_detail"]

    def bad(att, defn, w):
        f, arm = orig(att, defn, w)
        t = w.tile(defn["x"], defn["y"])
        if arm == "c=0" and (t["flags"] & 0x200000) and att is not None \
                and C4.tri(att) != 0:
            return 3, "c=1"
        return f, arm

    b.bf5_detail = bad


def mu5():
    """G2: febe0_5 clamps base factor to <= 2 (row 26 never fires)."""
    orig = BASE["febe0_5"]

    def bad(att, defn, w, param_5=0):
        old = C4.base_factor
        C4.base_factor = lambda a, d, ww: min(2, b.base_factor5(a, d, ww))
        try:
            return C4.febe0(att, defn, w, param_5)
        finally:
            C4.base_factor = old

    b.febe0_5 = bad


def mu6():
    """G3: allied and enemy base ring offsets swapped."""
    b.RING_ALLIED, b.RING_ENEMY = b.RING_ENEMY, b.RING_ALLIED


def mu7():
    """G3: strict `<` argmin changed to `<=` (ties take the later index)."""
    b._better = lambda v, best: v <= best


def mu8():
    """G4: no-base landing damage add halved."""
    b.DMG_ADD_MULT = 1


def mu9():
    """G4: foreign-base capture branch removed."""
    b._is_foreign_base = lambda base, u, w: False


def mu10():
    """G5: 8-ring friendly-tile scan dropped (local_8=0 for AI ring hits)."""
    b._scan_own_ring = lambda w, tx, ty, own: False


def mu11():
    """G6: gate row text salted per call."""
    orig = BASE["_line"]
    n = [0]

    def noisy(ok, g, text):
        n[0] += 1
        return orig(ok, g, "%s #%d" % (text, n[0]))

    b._line = noisy


def mu12():
    """G7: B92 regress digest pin zeroed."""
    b.REGRESS["b92"] = "0" * 16


def mu13():
    """NO-OP: module docstring trailing space changes nothing."""
    b.__doc__ = BASE["doc"] + " "


MUTANTS = [
    ("MU1", mu1, ["G0"], "G0 TYPE_OFF cls offset shifted"),
    ("MU2", mu2, ["G1"], "G1 clause A owner-0 arm dropped"),
    ("MU3", mu3, ["G1", "G2"], "G1/G2 clause B native-psi c=2 arm dropped"),
    ("MU4", mu4, ["G1"], "G1 clause C attacker-land arm fires for air"),
    ("MU5", mu5, ["G2"], "G2 febe0_5 factor clamped to 2 (row 26 off)"),
    ("MU6", mu6, ["G3"], "G3 allied/enemy base ring offsets swapped"),
    ("MU7", mu7, ["G3"], "G3 tie rule <= (later index wins)"),
    ("MU8", mu8, ["G4"], "G4 no-base damage add halved"),
    ("MU9", mu9, ["G4"], "G4 foreign-base capture branch removed"),
    ("MU10", mu10, ["G5"], "G5 local_8 ring scan dropped"),
    ("MU11", mu11, ["G6"], "G6 gate row text salted per call"),
    ("MU12", mu12, ["G7"], "G7 B92 regress digest pin zeroed"),
    ("MU13", mu13, [], "NO-OP docstring space"),
]


def main():
    lines = []
    ok_all = True
    for name, fn, want, desc in MUTANTS:
        reset()
        fn()
        g = gates()
        bad = sorted(n for n, ok in g.items() if not ok)
        good = (bad == want)
        ok_all = ok_all and good
        lines.append("%s %-4s reddens %s%s   %s: %s" % (
            "ok " if good else "BAD", name, want,
            "" if good else " (got %s)" % bad,
            "NO-OP" if not want else name, desc))
    reset()
    g = gates()
    lines.append("%s NO-OP control all gates green %s" % (
        "ok " if all(g.values()) else "BAD", all(g.values())))
    ok_all = ok_all and all(g.values())
    nop = [m for m in MUTANTS if not m[2]]
    pass_m = [m for m in MUTANTS if m[2]]
    nop_ok = (len(nop) == 1 and nop[0][0] == "MU13")
    ok_all = ok_all and nop_ok
    lines.append(("RUN PASS %d mutants, NO-OP %s" if ok_all else
                  "RUN FAIL %d mutants, NO-OP %s") % (len(pass_m), nop[0][0]))
    os.makedirs(os.path.dirname(EVID), exist_ok=True)
    with open(EVID, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())

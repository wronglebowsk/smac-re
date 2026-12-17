#!/usr/bin/env python3
"""B76 mutant harness (Tier A: every V row in NAMED ## B76 names its mutant).

Each mutant applies ONE defect in-process to sim/combat2.py, sim/combat.py or the
pins it reads, then runs the same gates via sim.combat2.measure(); a mutant must
redden EXACTLY its declared gate set and the NO-OP control must redden nothing.
Writes evidence/b76_mutate.txt only.  Zero box, zero /proc, zero gdb.

  python3 -u scripts/b76_mutate.py
"""
import contextlib
import copy
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import combat as C  # noqa: E402
from sim import combat2 as b  # noqa: E402

EVID = os.path.join(ROOT, "evidence", "b76_mutate.txt")
BASE = {
    "B69_SHA16": b.B69_SHA16, "BOMB_NUM": b.BOMB_NUM, "TIE_LAST": b.TIE_LAST,
    "SCORE_PLAN_MULT": b.SCORE_PLAN_MULT, "PARITY": copy.deepcopy(b.PARITY),
    "REGRESS": copy.deepcopy(b.REGRESS), "weapon_base_ex": C.weapon_base_ex,
    "se_spread": C.se_spread, "retreat_allowed": C.retreat_allowed, "doc": b.__doc__,
}


def reset():
    b.B69_SHA16 = BASE["B69_SHA16"]
    b.BOMB_NUM = BASE["BOMB_NUM"]
    b.TIE_LAST = BASE["TIE_LAST"]
    b.SCORE_PLAN_MULT = BASE["SCORE_PLAN_MULT"]
    b.PARITY = copy.deepcopy(BASE["PARITY"])
    b.REGRESS = copy.deepcopy(BASE["REGRESS"])
    C.weapon_base_ex = BASE["weapon_base_ex"]
    C.se_spread = BASE["se_spread"]
    C.retreat_allowed = BASE["retreat_allowed"]
    b.__doc__ = BASE["doc"]


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        g, _rows = b.measure()
    return {n: ok for n, ok in g}


def mu1():
    """G0 pin tamper: B69 raw sha16 zeroed."""
    b.B69_SHA16 = "0" * 16


def mu2():
    """G1 domain arm dropped: weapon_base_ex ignores the chassis (no x3/2)."""
    base = BASE["weapon_base_ex"]
    C.weapon_base_ex = lambda att, defn=None, allow_psi=0, chassis=None: base(
        att, defn, allow_psi, -1)


def mu3():
    """G2 SE spread flattened: se_spread returns the raw clamped dword."""
    C.se_spread = lambda x: x


def mu4():
    """G3 defender tie-break keeps the first unit instead of the last."""
    b.TIE_LAST = False


def mu5():
    """G4 bombard numerator 3 -> 4: n/rand damage changes."""
    b.BOMB_NUM = 4


def mu6():
    """G5 retreat guard removed: always None."""
    C.retreat_allowed = lambda *a: None


def mu7():
    """G6 parity pin tamper: exact A 8 -> 9."""
    b.PARITY["exact_a"] = 9


def mu8():
    """G8 regress pin tamper: B52 expected digest zeroed."""
    b.REGRESS["b52"] = "0" * 16


def mu9():
    """NO-OP: module docstring trailing space changes nothing."""
    b.__doc__ = BASE["doc"] + " "


MUTANTS = [
    ("MU1", mu1, ["G0"], "G0 pin tamper (B69 sha16 zeroed)"), 
    ("MU2", mu2, ["G1"], "G1 domain arm dropped (missile flag ignored)"),
    ("MU3", mu3, ["G2"], "G2 SE spread flattened"),
    ("MU4", mu4, ["G3"], "G3 tie-break keeps first candidate"),
    ("MU5", mu5, ["G4"], "G4 bombard numerator 3 -> 4"),
    ("MU6", mu6, ["G5"], "G5 retreat guard always None"),
    ("MU7", mu7, ["G6"], "G6 parity exact_a pin 8 -> 9"),
    ("MU8", mu8, ["G8"], "G8 B52 regress digest pin zeroed"),
    ("MU9", mu9, [], "NO-OP docstring space"),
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
            "ok " if good else "BAD", name, want, "" if good else " (got %s)" % bad,
            "NO-OP" if not want else name, desc))
    reset()
    g = gates()
    lines.append("%s NO-OP control all gates green %s" % (
        "ok " if all(g.values()) else "BAD", all(g.values())))
    ok_all = ok_all and all(g.values())
    pass_m = [m for m in MUTANTS if m[2]]
    lines.append(("RUN PASS %d mutants, NO-OP MU9" if ok_all else "RUN FAIL %s") %
                 (len(pass_m),))
    os.makedirs(os.path.dirname(EVID), exist_ok=True)
    with open(EVID, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())

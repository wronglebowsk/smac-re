#!/usr/bin/env python3
"""B92 mutant harness (Tier A: every V row in NAMED ## B92 names its mutant).

Each mutant applies ONE defect in-process to sim/combat4.py's namespace, then
runs the same gates via sim.combat4.measure(); a mutant must redden EXACTLY its
declared gate set and the NO-OP control must redden nothing.  Writes
evidence/b92_mutate.txt only.  Zero box, zero /proc, zero gdb.

  python3 -u scripts/b92_mutate.py
"""
import contextlib
import copy
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import combat4 as b  # noqa: E402

EVID = os.path.join(ROOT, "evidence", "b92_mutate.txt")
BASE = {
    "ROW_GLOBAL": copy.deepcopy(b.ROW_GLOBAL),
    "REGRESS": copy.deepcopy(b.REGRESS),
    "drop_msg_id": b.drop_msg_id, "abit": b.abit, "ut": b.ut,
    "is_probe": b.is_probe, "secondary_cap": b.secondary_cap,
    "native_morale": b.native_morale, "_line": b._line,
    "allied": b.World.allied, "doc": b.__doc__,
}


def reset():
    b.ROW_GLOBAL = copy.deepcopy(BASE["ROW_GLOBAL"])
    b.REGRESS = copy.deepcopy(BASE["REGRESS"])
    b.drop_msg_id = BASE["drop_msg_id"]
    b.abit = BASE["abit"]
    b.ut = BASE["ut"]
    b.is_probe = BASE["is_probe"]
    b.secondary_cap = BASE["secondary_cap"]
    b.native_morale = BASE["native_morale"]
    b._line = BASE["_line"]
    b.World.allied = BASE["allied"]
    b.__doc__ = BASE["doc"]


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        g, _rows = b.measure()
    return {n: ok for n, ok in g}


def mu1():
    """G0 pin: ROW_GLOBAL[21] address shifted off the alpha loader global."""
    b.ROW_GLOBAL[21] = 0x92a2f9


def mu2():
    """G1: air-drop row-28 message selector constant 0x6d4 (never 0x6d8)."""
    b.drop_msg_id = lambda owner, w: 0x6d4


def mu3():
    """G1: Empath Song ability bit zeroed (row 33 never fires)."""
    orig = BASE["abit"]

    def bad(name):
        return 0 if name == "Empath Song" else orig(name)

    b.abit = bad


def mu4():
    """G2: Blink Displacer bit 0x20000 stripped from every unit type (row 21
    never suppressed)."""
    orig = BASE["ut"]

    def bad(*a, **k):
        d = orig(*a, **k)
        d["ab"] &= ~0x20000
        return d

    b.ut = bad


def mu5():
    """G2: probe attacker not recognised (x4 early return dropped)."""
    b.is_probe = lambda u: False


def mu6():
    """G3: alliances always true (DROPUNIT + foreign-base landing disabled)."""
    b.World.allied = lambda self, a, b2: True


def mu7():
    """G4: FUN_00502cd0 secondary cap removed (returns A unchanged)."""
    b.secondary_cap = lambda a, u, w, param_5=0, dmg_byte=0: a


def mu8():
    """G5: FUN_004fe5b0 native morale thresholds flattened to 0."""
    b.native_morale = lambda u, w, opp_owner=-1: 0


def mu9():
    """G6: row text salted per call (nondeterminism between the two runs)."""
    orig = BASE["_line"]
    cnt = [0]

    def noisy(ok, g, text):
        cnt[0] += 1
        return orig(ok, g, text + " #%d" % cnt[0])

    b._line = noisy


def mu10():
    """G7: B85 regress expected digest zeroed."""
    b.REGRESS["b85"] = "0" * 16


def mu11():
    """NO-OP: module docstring trailing space changes nothing."""
    b.__doc__ = BASE["doc"] + " "


MUTANTS = [
    ("MU1", mu1, ["G0"], "G0 ROW_GLOBAL[21] address pin shifted"),
    ("MU2", mu2, ["G1"], "G1 row-28 message selector constant 0x6d4"),
    ("MU3", mu3, ["G1"], "G1 Empath Song bit zeroed (row 33)"),
    ("MU4", mu4, ["G2"], "G2 Blink bit stripped (row 21 always fires)"),
    ("MU5", mu5, ["G2"], "G2 probe recognition dropped (x4 early return)"),
    ("MU6", mu6, ["G3"], "G3 allied() always true (DROPUNIT + base landing)"),
    ("MU7", mu7, ["G4"], "G4 secondary cap removed"),
    ("MU8", mu8, ["G5"], "G5 native morale thresholds flattened"),
    ("MU9", mu9, ["G6"], "G6 gate row text salted per call"),
    ("MU10", mu10, ["G7"], "G7 B85 regress digest pin zeroed"),
    ("MU11", mu11, [], "NO-OP docstring space"),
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
    pass_m = [m for m in MUTANTS if m[2]]
    lines.append(("RUN PASS %d mutants, NO-OP MU11" if ok_all else
                  "RUN FAIL %s") % (len(pass_m),))
    os.makedirs(os.path.dirname(EVID), exist_ok=True)
    with open(EVID, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""B85 mutant harness (Tier A: every V row in NAMED ## B85 names its mutant).

Each mutant applies ONE defect in-process to sim/combat3.py, then runs the same
gates via sim.combat3.measure(); a mutant must redden EXACTLY its declared gate
set and the NO-OP control must redden nothing.  Writes evidence/b85_mutate.txt
only.  Zero box, zero /proc, zero gdb.

  python3 -u scripts/b85_mutate.py
"""
import contextlib
import copy
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import combat3 as b  # noqa: E402

EVID = os.path.join(ROOT, "evidence", "b85_mutate.txt")
BASE = {
    "B69_SHA16": b.B69_SHA16, "PROBE_PLAN": b.PROBE_PLAN,
    "CAPTURE_PLAN": b.CAPTURE_PLAN, "NERVE_NUM": b.NERVE_NUM,
    "REGRESS": copy.deepcopy(b.REGRESS),
    "wonder_owned": b.wonder_owned, "c_div2": b.c_div2,
    "game_dist": b.game_dist, "messages": b.messages,
    "_line": b._line, "doc": b.__doc__,
}


def reset():
    b.B69_SHA16 = BASE["B69_SHA16"]
    b.PROBE_PLAN = BASE["PROBE_PLAN"]
    b.CAPTURE_PLAN = BASE["CAPTURE_PLAN"]
    b.NERVE_NUM = BASE["NERVE_NUM"]
    b.REGRESS = copy.deepcopy(BASE["REGRESS"])
    b.wonder_owned = BASE["wonder_owned"]
    b.c_div2 = BASE["c_div2"]
    b.game_dist = BASE["game_dist"]
    b.messages = BASE["messages"]
    b._line = BASE["_line"]
    b.__doc__ = BASE["doc"]


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        g, _rows = b.measure()
    return {n: ok for n, ok in g}


def mu1():
    """G0 pin tamper: B69 raw sha16 zeroed."""
    b.B69_SHA16 = "0" * 16


def mu2():
    """G1 wonder prereq/ownership gate always false."""
    b.wonder_owned = lambda rec, owner: False


def mu3():
    """G2 C-trunc halving replaced by floor division."""
    b.c_div2 = lambda x: x // 2


def mu4():
    """G3 capture plan id 12 -> 13 (capture branch never fires)."""
    b.CAPTURE_PLAN = 13


def mu5():
    """G4 game distance metric replaced by Chebyshev max."""
    b.game_dist = lambda dx, dy: max(dx, dy)


def mu6():
    """G5 nerve-gas halving rounds down without the +1."""
    b.NERVE_NUM = 0


def mu7():
    """G6 COMBATWIN and COMBATLOSS swapped."""
    orig = BASE["messages"]

    def bad(*a, **k):
        name, args = orig(*a, **k)
        if name == "COMBATWIN":
            return "COMBATLOSS", args
        if name == "COMBATLOSS":
            return "COMBATWIN", args
        return name, args

    b.messages = bad


def mu8():
    """G8 regress pin tamper: B76 expected digest zeroed."""
    b.REGRESS["b76"] = "0" * 16


def mu9():
    """G7 determinism broken: gate row text salted with a counter."""
    orig = BASE["_line"]
    cnt = [0]

    def noisy(ok, g, text):
        cnt[0] += 1
        return orig(ok, g, text + " #%d" % cnt[0])

    b._line = noisy


def mu10():
    """NO-OP: module docstring trailing space changes nothing."""
    b.__doc__ = BASE["doc"] + " "


MUTANTS = [
    ("MU1", mu1, ["G0"], "G0 pin tamper (B69 sha16 zeroed)"),
    ("MU2", mu2, ["G1"], "G1 wonder owner/prereq gate false"),
    ("MU3", mu3, ["G2"], "G2 facility halving floor instead of C trunc"),
    ("MU4", mu4, ["G3"], "G3 capture plan 12 -> 13"),
    ("MU5", mu5, ["G4"], "G4 distance metric -> max(dx,dy)"),
    ("MU6", mu6, ["G5"], "G5 nerve-gas halving (pop+1)//2 -> pop//2"),
    ("MU7", mu7, ["G6"], "G6 COMBATWIN/LOSS swapped"),
    ("MU8", mu8, ["G8"], "G8 B76 regress digest pin zeroed"),
    ("MU9", mu9, ["G7"], "G7 gate row text salted per call (nondeterminism)"),
    ("MU10", mu10, [], "NO-OP docstring space"),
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
    lines.append(("RUN PASS %d mutants, NO-OP MU10" if ok_all else
                  "RUN FAIL %s") % (len(pass_m),))
    os.makedirs(os.path.dirname(EVID), exist_ok=True)
    with open(EVID, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())

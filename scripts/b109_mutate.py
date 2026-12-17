#!/usr/bin/env python3
"""B109 mutant harness (Tier A: every V row in NAMED ## B109 names its mutant).

Each mutant applies ONE defect in-process to sim/diplo2.py / diplo2core.py,
then runs the same gates via sim.diplo2.measure(); a mutant must redden the
declared gate set and the NO-OP control must redden nothing.  Writes
evidence/b109_mutate.txt only.  Zero box, zero /proc, zero gdb.

  python3 -u scripts/b109_mutate.py
"""
import contextlib
import copy
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import diplo2 as b  # noqa: E402
from sim import diplo2core as X  # noqa: E402
from sim import relations as R  # noqa: E402

EVID = os.path.join(ROOT, "evidence", "b109_mutate.txt")
BASE = {
    "WINDOW_DIGEST": b.WINDOW_DIGEST,
    "REGRESS": copy.deepcopy(b.REGRESS),
    "_line": b._line,
    "table_exec_byte": b.table_exec_byte,
    "table_exec_model": b.table_exec_model,
    "state_of": X.state_of,
    "LADDER": X.LADDER,
    "LEASE_TICKS": X.LEASE_TICKS,
    "ai_rows": X.ai_rows,
    "apply": X.Diplomacy2.apply,
    "doc": b.__doc__,
}


def reset():
    b.WINDOW_DIGEST = BASE["WINDOW_DIGEST"]
    b.REGRESS = copy.deepcopy(BASE["REGRESS"])
    b._line = BASE["_line"]
    b.table_exec_byte = BASE["table_exec_byte"]
    b.table_exec_model = BASE["table_exec_model"]
    X.state_of = BASE["state_of"]
    X.LADDER = BASE["LADDER"]
    X.LEASE_TICKS = BASE["LEASE_TICKS"]
    X.ai_rows = BASE["ai_rows"]
    X.Diplomacy2.apply = BASE["apply"]
    b.__doc__ = BASE["doc"]


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        g, _rows = b.measure()
    return {n: ok for n, ok in g}


def mu1():
    """G0 pin: window digest pin zeroed."""
    b.WINDOW_DIGEST = "0" * 16


def mu2():
    """G1: war row executor drops the ladder clear (keeps the pre-state ladder)."""
    orig = BASE["table_exec_byte"]

    def bad(pre, mask):
        ab, ba = orig(pre, mask)
        if mask & R.AT_WAR:
            ab |= pre & 0x7
            ba |= pre & 0x7
        return ab, ba

    b.table_exec_byte = bad


def mu3():
    """G1: pact row drops the treaty upgrade (model loses bit 0x2 on a pact mask)."""
    orig = BASE["table_exec_model"]

    def bad(pre, mask):
        ab, ba = orig(pre, mask)
        if mask & 0x1:
            ab &= ~0x2
            ba &= ~0x2
        return ab, ba

    b.table_exec_model = bad


def mu4():
    """G2: ladder order TRUCE > TREATY > PACT (PACT words named TRUCE)."""
    X.LADDER = (("TRUCE", 0x4), ("TREATY", 0x2), ("PACT", 0x1))


def mu5():
    """G3: Diplomacy2.apply writes the contact mask regardless of the action."""
    def bad(self, a, b_, action):
        pre = self.state(a, b_)
        self.d.act(a, b_, "contact")
        return pre, self.state(a, b_)

    X.Diplomacy2.apply = bad


def mu6():
    """G4: lease ticks 49 (expiry never reached on the pinned row)."""
    X.LEASE_TICKS = 49


def mu7():
    """G5: ai_rows swaps truce/treaty in the schedule."""
    orig = BASE["ai_rows"]

    def bad(rnd, f, actors, partner_of, allowed):
        out = orig(rnd, f, actors, partner_of, allowed)
        return [(("treaty" if k == "truce" else ("truce" if k == "treaty" else k)),
                 p) for (k, p) in out]

    X.ai_rows = bad


def mu8():
    """G6: gate row text salted per call."""
    orig = BASE["_line"]
    n = [0]

    def noisy(ok, g, text):
        n[0] += 1
        return orig(ok, g, "%s #%d" % (text, n[0]))

    b._line = noisy


def mu9():
    """G7: B57 regress digest pin zeroed."""
    b.REGRESS["b57"] = "0" * 16


def mu10():
    """NO-OP: module docstring trailing space changes nothing."""
    b.__doc__ = BASE["doc"] + " "


MUTANTS = [
    ("MU1", mu1, ["G0"], "G0 window digest pin zeroed"),
    ("MU2", mu2, ["G1"], "G1 war row executor drops the ladder clear"),
    ("MU3", mu3, ["G1"], "G1 pact row drops the treaty upgrade"),
    ("MU4", mu4, ["G1", "G2", "G4"], "G1/G2/G4 ladder order swaps PACT/TRUCE"),
    ("MU5", mu5, ["G3", "G4", "G5"], "G3/G4/G5 apply writes contact mask always"),
    ("MU6", mu6, ["G4"], "G4 lease ticks 49"),
    ("MU7", mu7, ["G5"], "G5 ai_rows swaps truce/treaty"),
    ("MU8", mu8, ["G6"], "G6 gate row text salted"),
    ("MU9", mu9, ["G7"], "G7 B57 regress pin zeroed"),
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
    nop = [m for m in MUTANTS if not m[2]]
    pass_m = [m for m in MUTANTS if m[2]]
    nop_ok = (len(nop) == 1 and nop[0][0] == "MU10")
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

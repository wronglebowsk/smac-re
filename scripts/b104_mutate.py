#!/usr/bin/env python3
"""B104 mutant harness (Tier A: every V row in NAMED ## B104 names its mutant).

Each mutant applies ONE defect in-process to sim/combat6.py / combat6core.py,
then runs the same gates via sim.combat6.measure(); a mutant must redden the
declared gate set and the NO-OP control must redden nothing.  Writes
evidence/b104_mutate.txt only.  Zero box, zero /proc, zero gdb.

  python3 -u scripts/b104_mutate.py
"""
import contextlib
import copy
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import combat6 as b  # noqa: E402
from sim import combat6core as X  # noqa: E402

EVID = os.path.join(ROOT, "evidence", "b104_mutate.txt")
BASE = {
    "SPANS": copy.deepcopy(b.SPANS),
    "CAP_EXPECT": copy.deepcopy(b.CAP_EXPECT),
    "MSG": copy.deepcopy(X.MSG),
    "REGRESS": copy.deepcopy(b.REGRESS),
    "_line": b._line,
    "airdrop_dir": X.airdrop_dir,
    "facing_armed": X.facing_armed,
    "airdrop6": X.airdrop6,
    "combat_result_post": X.combat_result_post,
    "promotion_post": X.promotion_post,
    "surprise_post": X.surprise_post,
    "doc": b.__doc__,
}


def reset():
    b.SPANS = copy.deepcopy(BASE["SPANS"])
    b.CAP_EXPECT = copy.deepcopy(BASE["CAP_EXPECT"])
    X.MSG = copy.deepcopy(BASE["MSG"])
    b.REGRESS = copy.deepcopy(BASE["REGRESS"])
    b._line = BASE["_line"]
    X.airdrop_dir = BASE["airdrop_dir"]
    X.facing_armed = BASE["facing_armed"]
    X.airdrop6 = BASE["airdrop6"]
    X.combat_result_post = BASE["combat_result_post"]
    X.promotion_post = BASE["promotion_post"]
    X.surprise_post = BASE["surprise_post"]
    b.__doc__ = BASE["doc"]


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        g, _rows = b.measure()
    return {n: ok for n, ok in g}


def mu1():
    """G0 pin: FUN_00550350 span pin shifted one line."""
    b.SPANS[4] = (13, 0x550350, (36332, 36854))


def mu2():
    """G1: airdrop_dir drops the ^4 (ring index passed as direction)."""
    X.airdrop_dir = lambda local_c: local_c & 7


def mu3():
    """G1: facing store unconditional (flag_920434 ignored)."""
    X.facing_armed = lambda w: True


def mu4():
    """G2: HUSKS caption placeholder expectation broken."""
    b.CAP_EXPECT["HUSKS"] = [{"NUM9"}]


def mu5():
    """G3: COMBAT* gate ignores flag_920434 (always posts)."""
    orig = BASE["combat_result_post"]

    def bad(*a, **k):
        if not k.get("flag_920434", 0) and k.get("both_alive") is None:
            k["attacker_wins"] = False
        k["flag_920434"] = 1
        return orig(*a, **k)

    X.combat_result_post = bad


def mu6():
    """G4: refusal gate drops marks&1 (refusals always posted to human)."""
    orig = BASE["airdrop6"]

    def bad(u, tx, ty, w, rng=None, marks=3):
        return orig(u, tx, ty, w, rng=rng, marks=3)

    X.airdrop6 = bad


def mu7():
    """G2+G4: MADEAIRDROP/MADEORBITAL sink moved to the advisor pane."""
    X.MSG["MADEAIRDROP"]["sink"] = X.SINK_ADVISOR


def mu8():
    """G5: MORALE2 selected regardless of native psi."""
    orig = BASE["promotion_post"]

    def bad(owner, human, human_bit, eff_before, eff_after, tid=0x40,
            psi_weapon=False):
        return orig(owner, human, human_bit, eff_before, eff_after,
                    tid=0x40, psi_weapon=False)

    X.promotion_post = bad


def mu9():
    """G5: SURPRISE gate dropped (always posts for the surprised owner)."""
    orig = BASE["surprise_post"]
    X.surprise_post = lambda o, h: orig(o, o)


def mu10():
    """G6: gate row text salted per call."""
    orig = BASE["_line"]
    n = [0]

    def noisy(ok, g, text):
        n[0] += 1
        return orig(ok, g, "%s #%d" % (text, n[0]))

    b._line = noisy


def mu11():
    """G7: B98 regress digest pin zeroed."""
    b.REGRESS["b98"] = "0" * 16


def mu12():
    """NO-OP: module docstring trailing space changes nothing."""
    b.__doc__ = BASE["doc"] + " "


MUTANTS = [
    ("MU1", mu1, ["G0"], "G0 FUN_00550350 span pin shifted"),
    ("MU2", mu2, ["G1"], "G1 airdrop_dir drops the ^4"),
    ("MU3", mu3, ["G1"], "G1 facing store unconditional"),
    ("MU4", mu4, ["G2"], "G2 HUSKS caption placeholder pin broken"),
    ("MU5", mu5, ["G3"], "G3 COMBAT* gate ignores flag_920434"),
    ("MU6", mu6, ["G4"], "G4 refusal gate drops marks&1"),
    ("MU7", mu7, ["G2", "G4"], "G2/G4 MADEAIRDROP sink moved to advisor"),
    ("MU8", mu8, ["G5"], "G5 MORALE2 chosen regardless of native psi"),
    ("MU9", mu9, ["G5"], "G5 SURPRISE gate dropped"),
    ("MU10", mu10, ["G6"], "G6 gate row text salted"),
    ("MU11", mu11, ["G7"], "G7 B98 regress pin zeroed"),
    ("MU12", mu12, [], "NO-OP docstring space"),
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
    nop_ok = (len(nop) == 1 and nop[0][0] == "MU12")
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

#!/usr/bin/env python3
"""B52 mutant harness (review_lint law: every V row in NAMED ## B52 names its mutant).

Re-creates each defect in a COPY of sim/combat.py (one anchor -> replacement, installed as
sim/_b52_mut_<id>.py so `-m` resolution still works) and runs its accept against the same
alpha/ghidra oracle.  A mutant must redden EXACTLY its declared gate set; the NO-OP mutant must
redden nothing.  An anchor that does not occur exactly once is a harness error.
B52_NOEVID=1 stops mutant runs overwriting evidence/b52_combat.txt.

  python3 -u scripts/b52_mutate.py             # full run
  python3 -u scripts/b52_mutate.py --selftest  # machinery only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "combat.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", 'MORALE_NAMES = ("Very Green", "Green"', 'MORALE_NAMES = ("Very Green ", "Green"',
     ["G0"], "MORALE name table typo: G0 alpha-table name assertion reddens"),
    ("MU2", "r = min(REACTOR_CLAMP[1], max(REACTOR_CLAMP[0], r))",
     "r = min(REACTOR_CLAMP[1], r)", ["G1"],
     "reactor clamp loses lower bound 1: maxHP for raw reactor 0 becomes 0, G1 clamp tuple reddens"),
    ("MU3", "factor = (100 - pct) if penalty else (100 + pct)", "factor = (100 + pct)",
     ["G2"], "penalty modifier becomes a bonus: mod(256, 50, penalty)=384 not 128, G2 reddens"),
    ("MU4", "wins = k * (A - 1) - k * (k - 1) // 2", "wins = k * (A - 1) - k * (k + 1) // 2",
     ["G3"], "hit count formula off by k: P(256,256)=32385/65536 not 32640, G3 reddens"),
    ("MU5", "if rA <= rD:                   # tie goes to the defender",
     "if rA < rD:                    # tie goes to the defender", ["G4"],
     "tie goes to the attacker: the all-ties fight is won by the attacker, G4 reddens"),
    ("MU6", "if u.effective_morale > 2:", "if u.effective_morale > 3:", ["G5"],
     "promotion 50% gate moves to >3: effective 3 promotes on roll 1, G5 reddens"),
    ("MU7", "if s < 0:                          # Psi weapon: ratio by target's triad domain",
     "if s < -2:                         # Psi weapon: ratio by target's triad domain", ["G1"],
     "Psi weapon not recognized (strength -1 treated as normal abs=1): psi bases become 8/8/8, G1 reddens"),
    ("MU8", "EXPECT_RULES = (25, 0, 0, 0, 25,", "EXPECT_RULES = (24, 0, 0, 0, 25,",
     ["G2"], "expected RULES row 21 value 24 not alpha's 25: G2 value list reddens"),
    ("MU9", "if utype.plan == SPECIAL_PLAN:\n        return 1\n    r = int(utype.reactor)",
     "if utype.plan == SPECIAL_PLAN:\n        return 2\n    r = int(utype.reactor)", ["G1", "G4"],
     "special plan 0x0c maxHP 2 not 1: G1 special check and G4 one-hit kill both redden"),
    ("MU10", "u.morale += 1", "u.morale += 2", ["G5"],
     "promotion increments by 2 not 1: G5 raw byte 3->5 not 3->4, reddens"),
    ("MU11", '"""sim.combat - rung B52', '"""sim.combat -  rung B52', [],
     "NO-OP: a docstring space changes nothing, so every gate must stay green"),
    ("MU12", "b_atk = _fn_body(s12, 0x4fe720)", "b_atk = _fn_body(s12, 0x4fe930)", ["G0"],
     "G0 attack anchor read from FUN_004fe930 instead of FUN_004fe720: scoped anchor reddens G0"),
    ("MU13", 'return psi_ratios()["def"][def_type.domain] * WEAPON_SCALE',
     'return psi_ratios()["att"][def_type.domain] * WEAPON_SCALE', ["G1"],
     "psi armor reads the attack-ratio row (3/1/1) not defense (2/1/1): G1 psi def base 24 not 16, reddens"),
]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    src = open(SRC).read()
    fails, noop = [], None
    for mid, anchor, repl, want, why in MUTANTS:
        n = src.count(anchor)
        if n != 1:
            print("HARNESS ERROR %s anchor occurs %d times" % (mid, n))
            return 2
        if args.selftest:
            print("%s anchor ok" % mid)
            continue
        mod = "_b52_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ)
            env["B52_NOEVID"] = "1"
            res = subprocess.run([sys.executable, "-u", "-m", "sim." + mod], cwd=ROOT, env=env,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
        finally:
            os.unlink(path)
        out = res.stdout.decode("utf-8", "replace")
        red = sorted(set(m for s, m in GATE_RE.findall(out) if s == "BAD"))
        if "Traceback" in out:
            fails.append(mid)
            missing = [g for g in want if g not in red]
            print("BAD  %s crashed (traceback) - expected %s red, got %s, missing %s; a crash is not a red gate"
                  % (mid, sorted(want), red, missing))
            continue
        if "PASS B52" in out and not want:
            noop = mid
            print("ok   %s NO-OP   %s" % (mid, why))
            continue
        if red == sorted(want):
            print("ok   %s reddens %s   %s" % (mid, red, why))
        else:
            fails.append(mid)
            print("BAD  %s expected %s got %s" % (mid, sorted(want), red))

    if args.selftest:
        print("RUN PASS %d anchors unique" % len(MUTANTS))
        return 0
    if fails or noop is None:
        print("RUN FAIL %d/%d mutants misbehaved: %s (noop=%s)" % (len(fails), len(MUTANTS), fails, noop))
        return 1
    print("RUN PASS %d mutants, NO-OP %s" % (len(MUTANTS), noop))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""B54 mutant harness (review_lint law: every V row in NAMED ## B54 names its mutant).

Re-creates each defect in a COPY of sim/orders.py (one anchor -> replacement, installed as
sim/_b54_mut_<id>.py so `-m` resolution still works) and runs its accept against the same
recorded evidence.  A mutant must redden EXACTLY its declared gate set; the NO-OP mutant must
redden nothing.  An anchor that does not occur exactly once is a harness error.
B54_NOEVID=1 stops mutant runs overwriting evidence/b54_orders.txt.

  python3 -u scripts/b54_mutate.py             # full run
  python3 -u scripts/b54_mutate.py --selftest  # machinery only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "orders.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", '"move_to": 0x18', '"move_to": 4', ["G0", "G1", "G4"],
     "Move to maps to byte 4 (menu row index) instead of 0x18: G0 row mismatch, G1 move-to-base, G4 loop"),
    ("MU2", '"hold": 2,', '"hold": 9,', ["G0", "G1", "G4"],
     "Hold byte 9 not 2: alpha row 2, recorded hold transitions and the loop's hold unit (becomes road) redden"),
    ("MU3", 'self.byte = (mode + TERRAFORM_BASE) & 0xFF', 'self.byte = (mode + TERRAFORM_BASE + 1) & 0xFF',
     ["G2", "G3", "G4", "G5"],
     "terraform byte mode+5 not mode+4: G2 issue check, G3 issued bytes, G4 road mask and the G5 anchor replay redden"),
    ("MU4", 'T.step(self.accum, mode, self.tile, 2)', 'T.step(self.accum, mode, self.tile, 1)',
     ["G3", "G4", "G5"],
     "terraform work 1/round not 2: every recorded ladder chain and the loop's road ladder redden"),
    ("MU5", '        moved = []\n        while self.can_act():',
            '        moved = []\n        while self.spent < 9:', ["G4"],
     "move budget 9 MP not 6: the 3-step route lands in round 1 and spent exceeds the B25 budget"),
    ("MU6", '(0, 2), (-1, 1), (-2, 0), (-1, -1), (0, -2),',
            '(0, 2), (-1, 1), (-2, 0), (-1, -1), (0, -1),', ["G4"],
     "step table parity broken: the odd-parity dest (28,42) becomes reachable"),
    ("MU7", 'rows_b = gate_g3()[1]', 'rows_b = gate_g3()[1][:-1]', ["G5"],
     "the second anchor replay drops a row: the two replay digests disagree"),
    ("MU8", '"""sim.orders - rung B54', '"""sim.orders -  rung B54', [],
     "NO-OP: a docstring space changes nothing, so every gate must stay green"),
    ("MU9", 'for i in range(sv.n_units))', 'for i in range(0))', ["G2"],
     "the save +17 census reads zero unit records: the non-empty/269-unit count assertion reddens G2"),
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
        mod = "_b54_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ)
            env["B54_NOEVID"] = "1"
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
        if "PASS B54" in out and not want:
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

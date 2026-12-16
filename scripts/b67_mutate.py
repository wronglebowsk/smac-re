#!/usr/bin/env python3
"""B67 mutant harness (review_lint law: every V row in NAMED ## B67 names its mutant).

Re-creates each defect in a COPY of sim/orderplay.py (one anchor -> replacement,
installed as sim/_b67_mut_<id>.py so `-m` resolution still works) and runs its accept.
A mutant must redden EXACTLY its declared gate set; the NO-OP mutant must redden
nothing.  An anchor that does not occur exactly once is a harness error.
B67_NOEVID=1 stops mutant runs overwriting evidence/b67_orderplay.txt (and the plan
fixture is deterministic so it is unchanged by mutant runs).

  python3 -u scripts/b67_mutate.py             # full run
  python3 -u scripts/b67_mutate.py --selftest  # machinery only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "orderplay.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", '"sav": "74d0f44ab9b9290b"', '"sav": "74d0f44ab9b9290c"',
     ["G0"], "the pinned save sha is off by one: only G0's pin check reddens"),
    ("MU2", 'B45_NEW_PIN = "c3d0bb8416f0f16f"', 'B45_NEW_PIN = "c3d0bb8416f0f16e"',
     ["G1"], "the no-orders --new digest pin is off by one: only G1's byte-identical gate reddens"),
    ("MU3", '        for e in self.by_turn.get(rnd, ()):', '        for e in ():',
     ["G2", "G3", "G4", "G5", "G6"],
     "the hook issues no plan orders at all: human events 0 (G2), no move/terraform execs "
     "(G3/G4), positions unchanged and anchor digest off (G5), issue-only rival 0 orders (G6)"),
    ("MU4", '        ou.spent = 0\n        fx, fy, b0 = ou.x, ou.y, ou.byte',
     '        ou.spent = 3\n        fx, fy, b0 = ou.x, ou.y, ou.byte',
     ["G3", "G5"],
     "the hook's MP refresh leaves 3 MP already spent (driver defect, 1 step/round): the "
     "cid 0/7 arrival turns miss the pinned trajectories (G3) and the plan run digest moves "
     "off its anchor (G5)"),
    ("MU5", '        ev = ou.apply_round()\n        out_move = ev.get("moved", [])',
     '        ev = ou.apply_round()\n        if kind == "terraform":\n'
     '            ev = ou.apply_round()\n        out_move = ev.get("moved", [])',
     ["G4", "G5"],
     "terraform executes twice per round: the +2 work ladder finishes at the wrong turn with "
     "no completion event (G4) and the plan digest moves off its anchor (G5)"),
    ("MU6", 'ANCHOR_PLAN = "795cce4643ae1a80"', 'ANCHOR_PLAN = "795cce4643ae1a81"',
     ["G5"], "the pinned plan-run digest anchor is off by one: only G5 reddens"),
    ("MU7", 'and rp_pos == [(0, 36, 42)] and rp_last_byte == 24 and wrong_raised',
     'and rp_pos == [(0, 36, 43)] and rp_last_byte == 24 and wrong_raised',
     ["G6"], "the odd-parity rival's pinned stuck position is off by one: only G6 reddens"),
    ("MU8", '"""sim.orderplay - rung B67 (slice P26): human order injection in sim.play.',
     '"""sim.orderplay -  rung B67 (slice P26): human order injection in sim.play.',
     [], "NO-OP: a docstring space changes nothing, so every gate must stay green"),
    ("MU9", '            raise PlanError("duplicate turn/unit %r" % ((turn, unit),))',
     '            pass',
     ["G2"],
     "the duplicate (turn,unit) rejection is disabled: the dup invalid plan is accepted and "
     "only G2's 7-invalid-plans check reddens"),
    ("MU10", '    want0 = [(0, [28, 42], [32, 42], [[30, 42], [32, 42]], 24, 24, 6, False),',
     '    want0 = [(0, [28, 42], [32, 42], [[30, 42], [31, 42]], 24, 24, 6, False),',
     ["G3"], "the cid 0 pinned moved path is off by one cell: only G3 reddens"),
    ("MU11", '        for cid in sorted(list(self.state)):\n'
             '            self.execute(w, rnd, cid, counts, events)',
     '        for cid in sorted(list(self.state)):\n'
     '            self.execute(w, rnd, cid, counts, events)\n'
     '        w.units.append({"i": 9000 + rnd, "x": 28, "y": 42, "type": 2,\n'
     '                        "owner": self.human, "flag": 0, "target": None})',
     ["G5"],
     "the hook appends a phantom human unit at (28,42) every round: units_ours observables "
     "drift from the no-plan run and the final-position/anchor checks fail (G5 only; the "
     "issue-only rival's extra units still sit at (28,42) so G6 stays green)"),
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
        mod = "_b67_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ)
            env["B67_NOEVID"] = "1"
            res = subprocess.run([sys.executable, "-u", "-m", "sim." + mod], cwd=ROOT,
                                 env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 timeout=600)
        finally:
            os.unlink(path)
        out = res.stdout.decode("utf-8", "replace")
        red = sorted(set(m for s, m in GATE_RE.findall(out) if s == "BAD"))
        if "Traceback" in out:
            fails.append(mid)
            print("BAD  %s crashed (traceback) - a crash is not a red gate" % mid)
            continue
        if "PASS B67" in out and not want:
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
        print("RUN FAIL %d/%d mutants misbehaved: %s (noop=%s)"
              % (len(fails), len(MUTANTS), fails, noop))
        return 1
    print("RUN PASS %d mutants, NO-OP %s" % (len(MUTANTS), noop))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

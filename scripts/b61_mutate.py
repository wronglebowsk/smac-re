#!/usr/bin/env python3
"""B61 mutant harness (review_lint law: every V row in NAMED ## B61 names its mutant).

Re-creates each defect in a COPY of sim/aicombat.py (one anchor -> replacement, installed as
sim/_b61_mut_<id>.py so `-m` resolution still works) and runs its accept against the same
pinned run.  A mutant must redden EXACTLY its declared gate set; the NO-OP mutant must redden
nothing.  An anchor that does not occur exactly once is a harness error.
B61_NOEVID=1 stops mutant runs overwriting evidence/b61_aicombat.txt.

  python3 -u scripts/b61_mutate.py             # full run
  python3 -u scripts/b61_mutate.py --selftest  # machinery only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "aicombat.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", 'ANCHOR = "bbfea0776373c7b0"', 'ANCHOR = "bbfea0776373c7b1"',
     ["G5"],
     "the pinned anchor digest is off by one: G5's anchor check reddens"),
    ("MU2", 'B44_DIGEST = "4c5edb1a92011258"', 'B44_DIGEST = "4c5edb1a92011259"',
     ["G0"],
     "the unhooked B44 parity pin is off by one: G0's digest pin reddens"),
    ("MU3", '            key = (dist(u["x"], u["y"], t["x"], t["y"], W), self._cid(t))',
     '            key = (0, self._cid(t))',
     ["G1", "G4", "G5", "G6"],
     "target choice ignores distance (first enemy in world order): the run moves off the "
     "pinned counts (G1) and accounting (G4) and off every rival number (G6)"),
    ("MU4", '        armed = weapon_strength(d) != 0 or self.rival == "unarmed"',
     "        armed = True",
     ["G1", "G4", "G5", "G6"],
     "unarmed units (Colony Pod, Formers, Artifact) issue attack orders: G4's unarmed "
     "invariant counts them and the run moves"),
    ("MU5", '        if arrived:\n            self.fight(world, f, u, target, d, dd, rnd, events)',
     '        if arrived or dist(ou.x, ou.y, tx, ty, world.W) <= 2:\n'
     '            self.fight(world, f, u, target, d, dd, rnd, events)',
     ["G1", "G3", "G4", "G5", "G6"],
     "a fight resolves from ring distance before the order arrives: G3 sees fights with "
     "no matching arrived move_to order and fights at the wrong tile"),
    ("MU6", '        promoted = C.promote(wu, self.rng)', '        promoted = False',
     ["G1", "G2", "G4", "G5", "G6"],
     "winner promotion is skipped: G2's auto-promote rule (effective morale <= 2 must "
     "promote) reddens, the run moves"),
    ("MU7", '        for k, v in enumerate(world.units):\n'
            '            if v is loser:\n'
            '                del world.units[k]\n'
            '                break',
     '        pass',
     ["G1", "G4", "G5", "G6"],
     "the loser is never removed from the world: G4's accounting and dead_present "
     "invariants redden"),
    ("MU8", '            if self.rival != "friendly" and t["owner"] == u["owner"]:\n'
            '                continue',
     '            if False:\n                continue',
     ["G1", "G4", "G5", "G6"],
     "the enemy-only target filter is dropped: same-faction fights fire in the main run "
     "(G4 friendly), the run moves off the pinned counts"),
    ("MU9", '            if u["owner"] != f and not (self.rival == "human_units"\n'
            '                                        and u["owner"] == self.human):\n'
            '                continue',
     '            if u["owner"] != f and u["owner"] != self.human:\n'
     '                continue',
     ["G1", "G4", "G5", "G6"],
     "the human slot's units get attack orders: G1/G4 human-action invariants redden"),
    ("MU10", '"""sim.aicombat - rung B61 (slice P20): combat in the AI turn loop.',
     '"""sim.aicombat -  rung B61 (slice P20): combat in the AI turn loop.',
     [], "NO-OP: a docstring space changes nothing, so every gate must stay green"),
    ("MU11", '        ua = C.Unit(utype(da), morale=am)',
     "        ua = C.Unit(utype(da), morale=am + 1)",
     ["G1", "G2", "G4", "G5", "G6"],
     "the attacker is built one morale point high: the recorded A disagrees with the "
     "strength recomputed from the stored params (G2 law)"),
    ("MU12", '        ou = O.OrderUnit(cid, sx, sy, width=world.W, height=world.H)',
     '        ou = O.OrderUnit(cid, sx, sy, width=world.W, height=world.H)\n'
     '        ou.spent = -3',
     ["G1", "G3", "G4", "G5", "G6"],
     "the unit starts the round with extra MP: it can take 3 steps (spent 9 > 6, steps > 2) "
     "and the fresh-order replay disagrees (G3)"),
    ("MU13", '    ok6 = (rf["V"]["friendly"] == 149 and rf["n_orders"] == 117 and '
             'rf["n_combats"] == 96',
     '    ok6 = (rf["V"]["friendly"] == 148 and rf["n_orders"] == 117 and '
     'rf["n_combats"] == 96',
     ["G6"],
     "the friendly-fire rival number pin is off by one: only G6 reddens"),
    ("MU14", '            if e["unit"] in dead:\n                V["dead_acts"] += 1',
     '            if False and e["unit"] in dead:\n                V["dead_acts"] += 1',
     ["G4"],
     "the dead-actor check on attack orders is disabled: the G4 forged-event probe "
     "(a dead cid issued an order) is no longer caught"),
    ("MU15", '         and M["n_combats"] == 115 and M["n_orders"] == 256 and sums_ok',
     '         and M["n_combats"] == 114 and M["n_orders"] == 256 and sums_ok',
     ["G1"],
     "the pinned combat-count literal is off by one: only G1 reddens"),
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
        mod = "_b61_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ)
            env["B61_NOEVID"] = "1"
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
        if "PASS B61" in out and not want:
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

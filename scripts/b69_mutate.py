#!/usr/bin/env python3
"""B69 mutant harness (review_lint law: every V row in NAMED ## B69 names its mutant).

Re-creates each defect in a COPY of sim/combatrecord.py (one anchor -> replacement, installed
as sim/_b69_mut_<id>.py so `-m` resolution still works) and runs its accept against the same
committed record.  A mutant must redden EXACTLY its declared gate set; the NO-OP mutant must
redden nothing.  An anchor that does not occur exactly once is a harness error.
B69_NOEVID=1 stops mutant runs overwriting evidence/b69_combatrecord.txt.

  python3 -u scripts/b69_mutate.py             # full run
  python3 -u scripts/b69_mutate.py --selftest  # machinery only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "combatrecord.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", "PINS = dict(fights=55,", "PINS = dict(fights=54,", ["G0"],
     "capture shape pin fights 54 not 55: G0 reddens"),
    ("MU2", '"tie -> defender": "if (iVar5 <= iVar6) break;" in src,',
     '"tie -> defender": "if (iVar5 < iVar6) break;" in src,', ["G0"],
     "G0 tie->defender anchor looks for the wrong compare text: shard anchor False, G0 reddens"),
    ("MU3", 'nxt["dmg_def"] == r["dmg_def"] + 1', 'nxt["dmg_def"] == r["dmg_def"] + 2', ["G1"],
     "hit rule expects the struck damage byte +2: every attacker-hit pair fails, G1 reddens"),
    ("MU4", "HP_PER_REACTOR = 10", "HP_PER_REACTOR = 12", ["G2"],
     "maxHP constant 12 not 10: independent maxHP disagrees with combat.max_hp, G2 reddens"),
    ("MU5", 'obs = (nxt["dmg_def"] - r["dmg_def"]) if att_hits else (nxt["dmg_att"] - r["dmg_att"])',
     'obs = (nxt["dmg_def"] - r["dmg_def"]) + 1 if att_hits else (nxt["dmg_att"] - r["dmg_att"])',
     ["G2"], "observed hit increment off by +1: damage law mismatch, G2 reddens"),
    ("MU6", 'seq.extend([r["rA"], r["rD"]])', 'seq.extend([r["rD"], r["rA"]])', ["G3"],
     "replay feeds the roll pair in the wrong order: resolve outcomes diverge, G3 reddens"),
    ("MU7", 'if r0["A"] == C.attack_strength(att, dfn):',
     'if r0["A"] == C.attack_strength(att, dfn) * 2:', ["G4"],
     "strength seed compares A against 2x attack_strength: exact_a becomes 0, G4 reddens"),
    ("MU8", "if r0[\"D\"] == C.defense_strength(dfn, att):",
     "if r0[\"D\"] == C.defense_strength(dfn, att) * 2:", ["G4"],
     "strength seed compares D against 2x defense_strength: exact_d becomes 0, G4 reddens"),
    ("MU9", '"""sim.combatrecord - rung B69', '"""sim.combatrecord -  rung B69', [],
     "NO-OP: a docstring space changes nothing, so every gate must stay green"),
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
        mod = "_b69_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ)
            env["B69_NOEVID"] = "1"
            res = subprocess.run([sys.executable, "-u", "-m", "sim." + mod], cwd=ROOT, env=env,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
        finally:
            os.unlink(path)
        out = res.stdout.decode("utf-8", "replace")
        red = sorted(set(m for s, m in GATE_RE.findall(out) if s == "BAD"))
        if "Traceback" in out:
            fails.append(mid)
            print("BAD  %s crashed (traceback) - expected %s red, got %s; a crash is not a red gate"
                  % (mid, sorted(want), red))
            continue
        if "PASS B69" in out and not want:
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
        print("RUN FAIL %d/%d mutants misbehaved: %s (noop=%s)" % (len(fails), len(MUTANTS),
                                                                  fails, noop))
        return 1
    print("RUN PASS %d mutants, NO-OP %s" % (len(MUTANTS), noop))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""B73 mutant harness (review_lint law: every V row in NAMED ## B73 names its mutant).

Re-creates each defect in a COPY of sim/playcli.py (one anchor -> replacement,
installed as sim/_b73_mut_<id>.py so `-m` resolution still works) and runs its accept.
A mutant must redden EXACTLY its declared gate set; the NO-OP mutant must redden
nothing.  An anchor that does not occur exactly once is a harness error.
B73_NOEVID=1 stops mutant runs overwriting evidence/b73_playcli.txt.

  python3 -u scripts/b73_mutate.py             # full run
  python3 -u scripts/b73_mutate.py --selftest  # machinery only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "playcli.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", '"sav": "74d0f44ab9b9290b"', '"sav": "74d0f44ab9b9290c"',
     ["G0"], "the pinned save sha is off by one: only G0's pin check reddens"),
    ("MU2", 'B45_NEW_PIN = "953df090e2ab3b41"', 'B45_NEW_PIN = "953df090e2ab3b40"',
     ["G1"], "the no-plan B66 trace pin is off by one: only G1's parity gate reddens"),
    ("MU3", '    r = soP.play("new", turns=turns, seed=seed, plan=plan)',
     '    r = soP.play("new", turns=turns, seed=seed)',
     ["G2", "G3", "G4"],
     "the plan is dropped before the B44 loop: no human_order/exec events or trajectories "
     "(G2), HUD2 human_order 0 vs 3 (G3), and the save image loses the moved positions (G4)"),
    ("MU4", '        "units_ours": fac["units"],', '        "units_ours": fac["units"] + 1,',
     ["G3"], "the HUD units_ours field is one too high: only G3's printed-vs-state gate reddens"),
    ("MU5", '                moves[i] = (u["x"], u["y"])', '                pass',
     ["G4"], "the save image drops every computed unit move (this run: the plan's two human moves): only G4's image gate reddens"),
    ("MU6", '        "schema": STATE_SCHEMA,',
     '        "schema": STATE_SCHEMA, "nonce": __import__("time").time_ns(),',
     ["G5"], "the state document carries a wall-clock nonce: only G5 determinism reddens"),
    ("MU7", '"""sim.playcli - rung B73 (slice P32): scripted end-to-end play CLI.',
     '"""sim.playcli -  rung B73 (slice P32): scripted end-to-end play CLI.',
     [], "NO-OP: a docstring space changes nothing, so every gate must stay green"),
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
        mod = "_b73_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ)
            env["B73_NOEVID"] = "1"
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
        if "PASS B73" in out and not want:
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

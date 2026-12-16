#!/usr/bin/env python3
"""B58 mutant harness (review_lint law: every V row in NAMED ## B58 names its mutant).

Re-creates each defect in a COPY of sim/startparity.py (one anchor -> replacement, installed as
sim/_b58_mut_<id>.py so `-m` resolution still works) and runs its accept against the same
pinned evidence.  A mutant must redden EXACTLY its declared gate set; the NO-OP mutant must
redden nothing.  An anchor that does not occur exactly once is a harness error.
B58_NOEVID=1 stops mutant runs overwriting evidence/b58_startparity.txt.

  python3 -u scripts/b58_mutate.py             # full run
  python3 -u scripts/b58_mutate.py --selftest  # machinery only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "startparity.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", '"census": "efdd3dd06ed336e9"', '"census": "efdd3dd06ed336e0"',
     ["G0"], "the census sha pin is off by one: G0's pin check reddens"),
    ("MU2", 'TURN1 = {"year": 2151, "n_bases": 18, "bases_ours": 1, "units_ours": 6}',
     'TURN1 = {"year": 2151, "n_bases": 18, "bases_ours": 2, "units_ours": 6}',
     ["G1"], "the golden turn-1 bases_ours literal becomes 2: G1's state_after check reddens"),
    ("MU3", "    seed_state = [sv.year, sv.n_bases, sv.own_player, bases_by[sv.own_player],",
     "    seed_state = [sv.year, sv.n_bases, sv.own_player, bases_by[0],",
     ["G2"], "the seed's human base count is read from faction 0 (0 bases): G2 sees 0 != 1"),
    ("MU4", "    net = len(gf) - destroys", "    net = len(gf) + destroys",
     ["G3"], "destroys are added to founds: net 9 != 5, PRE 18 + 9 != POST 23"),
    ("MU5", "    pre_img = sonew.start_image(sonew.DEFAULTS)",
     '    pre_img = sonew.build(sonew.DEFAULTS)["img"]',
     ["G4"], "the start image becomes the B41 POST image: sha/nb/diff all leave the turn-0 state"),
    ("MU6", '    obs_new = soplay.trace_obs(run30["snaps"])',
     '    obs_new = soplay.trace_obs(run30["snaps"][1:])',
     ["G5"], "the first snapshot is dropped: turn stamps misalign and the score falls to 0"),
    ("MU7", "SCORE_NEW = soplay.SCORE_NEW        # the ratcheted pin (30, B66 human slot closed units_ours)",
     "SCORE_NEW = soplay.SCORE_NEW + 1    # mutant",
     ["G5"], "the score pin is one turn above the measured value: G5's pin gate reddens"),
    ("MU8", '    det = soplay.play("new", turns=TURNS, seed=soplay.SEED, golden=g)',
     '    det = soplay.play("new", turns=TURNS, seed=soplay.SEED + 1, golden=g)',
     ["G6"], "the second run is given another seed: the trace header digest differs"),
    ("MU9", '\"\"\"sim.startparity - rung B58 (slice P17)',
     '\"\"\"sim.startparity -  rung B58 (slice P17)',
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
        mod = "_b58_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ)
            env["B58_NOEVID"] = "1"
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
        if "PASS B58" in out and not want:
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
    out_path = os.environ.get("B58_MUT_OUT") or os.path.join(
        ROOT, "evidence", "b58_mutate.txt")
    with open(out_path, "w") as fh:
        fh.write("B58 mutant harness: %d mutants, NO-OP %s\n"
                 % (len(MUTANTS), noop))
        for mid, _a, _r, want, why in MUTANTS:
            fh.write("%s reddens %s  %s\n" % (mid, want, why))
        fh.write("RUN PASS %d mutants, NO-OP %s\n" % (len(MUTANTS), noop))
    print("RUN PASS %d mutants, NO-OP %s" % (len(MUTANTS), noop))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

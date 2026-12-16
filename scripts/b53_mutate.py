#!/usr/bin/env python3
"""B53 mutant harness (review_lint law: every V row in NAMED ## B53 names its mutant).

Re-creates each defect in a COPY of sim/pipeline.py (one anchor -> replacement, installed as
sim/_b53_mut_<id>.py so `-m` resolution still works) and runs it against the same pinned
inputs.  A mutant must redden EXACTLY its declared gate set; the NO-OP mutant must redden
nothing - that is what proves the comparison bites.  An anchor that does not occur exactly
once is a harness error.

  python3 -u scripts/b53_mutate.py             # full run
  python3 -u scripts/b53_mutate.py --selftest  # anchors only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "pipeline.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+\w*)\b", re.M)

MUTANTS = [
    ("MU1", '"rules": "bac04f33eb692085"', '"rules": "bac04f33eb692084"', ["G0"],
     "the alpha sha pin broken: G0 no longer matches the recorded rules digest"),
    ("MU2", '"techs": sf["techs"], "tech": sf["tech"],',
            '"techs": sf["techs"],', ["G1"],
     "the per-turn tech observable dropped: G1's faction key shape reddens"),
    ("MU3", '    y = ster.yields(t, special=0, extra=0, base=tuple(b.get("facilities", ())),\n'
            '                    cap=True, mirrors=0, adv_eco=False)\n'
            '    return [int(y[0]), int(y[1]), int(y[2])]\n\n\ndef init_bases',
            '    y = ster.yields(t, special=0, extra=0, base=tuple(b.get("facilities", ())),\n'
            '                    cap=True, mirrors=0, adv_eco=False)\n'
            '    return [int(y[0]), int(y[1]), int(y[2]) + 1]\n\n\ndef init_bases', ["G2"],
     "terrain energy yield off by one: no base sits at the recycling-bonus (3,2,2) yields"),
    ("MU4", '            if kind == "grow":', '            if kind == "never":', ["G3", "G5"],
     "the growth branch never taken: zero grow events, pop never rises and the support-charge counts move"),
    ("MU5", 'e["tech_name"] = rows[ti]["name"] if 0 <= ti < len(rows) else None',
            'e["tech_name"] = "BOGUS"', ["G4"],
     "the discovered tech name no longer resolves from sim.research.load_rows()"),
    ("MU6", 'home = hb["i"] if hb else (fb[0]["i"] if fb else None)',
            "home = None", ["G5"],
     "unit home assignment dropped: no garrison counts, support minerals debit 0"),
    ("MU7", "BASELINE = soplay.SCORE_NEW", "BASELINE = 99", ["G6"],
     "the B45 --new baseline raised to 99: the pipeline's SLICE SCORE 0 fails the check"),
    ("MU8", "    r2 = run_pipeline(turns=turns, seed=seed, map_path=map_path,",
            "    r2 = run_pipeline(turns=turns - 1, seed=seed, map_path=map_path,", ["G7"],
     "the second determinism build run one turn short: digests and blobs differ"),
    ("MU9", '"""sim.pipeline - rung B53', '"""sim.pipeline -  rung B53', [],
     "NO-OP: a docstring space changes nothing, so every gate must stay green"),
    ("MU10", "human=(f == human))", "human=False)", ["G3"],
     "the human growth-factor leg disabled: human grow events record factor 9 not 10"),
]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    src = open(SRC).read()
    fails = []
    noop = None
    for mid, anchor, repl, want, why in MUTANTS:
        n = src.count(anchor)
        if n != 1:
            print("HARNESS ERROR %s anchor occurs %d times" % (mid, n))
            return 2
        if args.selftest:
            print("%s anchor ok" % mid)
            continue
        mod = "_b53_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ)
            env["B53_OUT"] = os.devnull
            res = subprocess.run([sys.executable, "-u", "-m", "sim." + mod],
                                 cwd=ROOT, env=env, timeout=600,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        finally:
            os.unlink(path)
        out = res.stdout.decode("utf-8", "replace")
        red = sorted(set(m for s, m in GATE_RE.findall(out) if s == "BAD"))
        if "Traceback" in out:
            fails.append(mid)
            print("BAD  %s crashed (traceback) - a crash is not a red gate" % mid)
            continue
        if "PASS B53" in out and not want:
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

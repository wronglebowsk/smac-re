#!/usr/bin/env python3
"""B48 mutant harness (review_lint law: every V row in NAMED ## B48 names its mutant).

Re-creates each defect in a COPY of sim/roundtrip.py (one anchor -> replacement, installed as
sim/_b48_mut_<id>.py so `-m` resolution still works) and runs it against the same pinned
inputs.  A mutant must redden EXACTLY its declared gate set; the NO-OP mutant must redden
nothing - that is what proves the comparison bites.  An anchor that does not occur exactly
once is a harness error.

  python3 -u scripts/b48_mutate.py             # full run
  python3 -u scripts/b48_mutate.py --selftest  # anchors only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "roundtrip.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+\w*)\b", re.M)

MUTANTS = [
    ("MU1", '"sav": "74d0f44ab9b9290b", "map": "24b1a6b018f0aadd",',
            '"sav": "74d0f44ab9b9290a", "map": "24b1a6b018f0aadd",', ["G0"],
     "a pinned sha broken: the seed image no longer matches its recorded digest"),
    ("MU2", "    img1 = sow.build_image(sv0, year=by, cur=bc, tf=bt)",
            "    img1 = sow.build_image(sv0, year=sv0.year, cur=bc, tf=bt)",
     ["G3", "G4", "G5", "G6", "G7", "G8"],
     "the year dropped from the written image: no byte differs, the reload reads year 2150, "
     "the continuation ends 2155 not 2158 and its non-energy rounds diverge (G6)"),
    ("MU3", 'paths["rules"], TOTAL)', 'paths["rules"], TOTAL - 1)', ["G1", "G5", "G6", "G8"],
     "the direct oracle run shortened by one turn: G1's clock, the tail comparisons and the G6 energy-only delta redden"),
    ("MU4", 'paths["rules"], SPLIT)', 'paths["rules"], SPLIT + 1)', ["G2", "G3", "G4", "G5", "G6", "G7", "G8"],
     "the first leg runs SPLIT+1 turns: the split prefix no longer equals direct history[:3] and the literal 2153/offset-84 pins bite"),
    ("MU5", "TOTAL - SPLIT, energy0=en_f)", "TOTAL - SPLIT)",
     ["G5"],
     "the energy ledger not carried across the reload: the continuation restarts at 0 and "
     "diverges from the direct tail"),
    ("MU6", "str_, _br = sohead.simulate(p1, paths[\"map\"], paths[\"rules\"],\n"
            "                                                 TOTAL - SPLIT)",
            "str_, _br = sohead.simulate(p1, paths[\"map\"], paths[\"rules\"],\n"
            "                                                 TOTAL - SPLIT, energy0=en_f)",
     ["G6"],
     "the no-carry rival given the carried ledger: G6's discriminating diff drops to 0"),
    ("MU7", "sto, _bo = sohead.simulate(paths[\"sav\"], paths[\"map\"],\n"
            "                                                paths[\"rules\"], TOTAL - SPLIT)",
            "sto, _bo = sohead.simulate(paths[\"sav\"], paths[\"map\"],\n"
            "                                                paths[\"rules\"], TOTAL)",
     ["G7"],
     "rival-leg control: the no-reload rival run for TOTAL turns ends 2158 == the direct "
     "year and G7's comparison reddens (the clock-carry killers are MU2/MU9)"),
    ("MU8", "            fh.write(img2)", "            fh.write(img1)", ["G8"],
     "the second edge writes the first image instead of the recomposed one: the reload reads "
     "year 2153 not 2155 and the second continuation diverges"),
    ("MU9", "        sv1 = sosave.parse(p1)", "        sv1 = sosave.parse(paths[\"sav\"])",
     ["G4", "G7"],
     "the reload checked against the original save instead of the written image: the "
     "reload-identity and clock-carry gates redden"),
    ("MU10", "    g = build(paths)", "    g = build(paths)\n    g[\"st2\"][\"final\"][\"year\"] += 1",
     ["G9"],
     "the second in-process build's returned continuation state disagrees by a year: the "
     "determinism gate over image bytes + canonical continuation state reddens"),
    ("MU11", '\"\"\"sim.roundtrip - rung B48', '\"\"\"sim.roundtrip -  rung B48', [],
     "NO-OP: a docstring space changes nothing, so every gate must stay green"),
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
        mod = "_b48_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ)
            env["B48_OUT"] = os.devnull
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
        if "PASS B48" in out and not want:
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

#!/usr/bin/env python3
"""B59 mutant harness (review_lint law: every V row in NAMED ## B59 names its mutant).

Re-creates each defect in a COPY of sim/foundparity.py (one anchor -> replacement,
installed as sim/_b59_mut_<id>.py so `-m` resolution still works) and runs its accept
against the same pinned inputs.  A mutant must redden EXACTLY its declared gate set; the
NO-OP mutant must redden nothing - that is what proves the comparison bites.  An anchor
that does not occur exactly once is a harness error.  --out goes to a temp file so the
real evidence/b59_foundparity.txt is never overwritten.

  python3 -u scripts/b59_mutate.py             # full run
  python3 -u scripts/b59_mutate.py --selftest  # anchors only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "foundparity.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", '"census": "efdd3dd06ed336e9", "sav": "74d0f44ab9b9290b",',
            '"census": "efdd3dd06ed336e8", "sav": "74d0f44ab9b9290b",', ["G0"],
     "the census sha pin is broken: G0's pins check reddens (the sav pin still matches, "
     "so the recorded expansion is still installed)"),
    ("MU2", "K_FEASIBLE = 11", "K_FEASIBLE = 10", ["G1"],
     "the feasible-schedule count pin is 10 instead of the measured 11: G1 reddens"),
    ("MU3", "                gone = w.bases.pop(-1)          # B13 destroy-last slot assumption",
            "                gone = w.bases.pop(-2)          # mutant: not the ledger tail",
            ["G2"],
     "the DESTROY pops the second-to-last base: the destroyed sites disagree with the "
     "ledger-tail assumption (G2), while the n_bases counts stay right"),
    ("MU4", "                gone = w.bases.pop(-1)          # B13 destroy-last slot assumption",
            "                gone = w.bases.pop(-1) if rnd < 29 else None\n"
            "                if gone is None:\n                    continue",
            ["G2", "G3", "G4"],
     "the recorded round-29 DESTROY is dropped: the stream has 1 destroy and n_bases ends "
     "24 not 23 (G2, G3, G4's n_bases-all-30 check), while turns 1-18 still match so the "
     "SLICE SCORE stays 17"),
    ("MU5", 'pin17 = {"turn": 18, "field": "units_ours", "sim": 6, "golden": 5}',
            'pin17 = {"turn": 18, "field": "units_ours", "sim": 5, "golden": 5}', ["G4"],
     "the pinned turn-18 divergence literal is moved (sim 5): G4's divergence pin reddens"),
    ("MU6", '        payload = {"events": r_["events"],',
            '        payload = {"events": r_["events"], "id": id(r_),', ["G5"],
     "the digest payload carries the run's object id: two in-process builds no longer "
     "agree, so G5 reddens"),
    ("MU7", '            if op["kind"] == "found":\n                cur += 1',
            '            if op["kind"] in ("found", "destroy"):\n                cur += 1',
            ["G6"],
     "the drops-destroys rival counts DESTROY rows as foundings: its curve rival match "
     "changes, so G6 reddens"),
    ("MU8", '"""sim.foundparity - rung B59', '"""sim.foundparity -  rung B59', [],
     "NO-OP: a docstring space changes nothing, so every gate must stay green"),
]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    src = open(SRC, encoding="utf-8").read()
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
        mod = "_b59_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w", encoding="utf-8").write(src.replace(anchor, repl, 1))
        fd, outp = tempfile.mkstemp(prefix="b59mut_", suffix=".txt")
        os.close(fd)
        try:
            res = subprocess.run([sys.executable, "-u", "-m", "sim." + mod,
                                  "--out", outp],
                                 cwd=ROOT, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, timeout=900)
        finally:
            os.unlink(path)
            if os.path.exists(outp):
                os.unlink(outp)
        out = res.stdout.decode("utf-8", "replace")
        red = sorted(set(m for s, m in GATE_RE.findall(out) if s == "BAD"))
        if "Traceback" in out:
            fails.append(mid)
            print("BAD  %s crashed (traceback) - a crash is not a red gate" % mid)
            continue
        if "PASS B59" in out and not want:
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

#!/usr/bin/env python3
"""B65 mutant harness (review_lint law: every V row in NAMED ## B65 names its mutant).

Re-creates each defect by anchoring on the rung instrument (sim/newfound.py) or the model
under test (sim/play.py B65 expansion wiring), running `python3 -u -m sim.newfound --out
<tmp>` against the same pinned inputs and restoring the file byte-for-byte afterwards.  A
mutant must redden EXACTLY its declared gate set; the NO-OP mutant must redden nothing.
An anchor that does not occur exactly once is a harness error.

  python3 -u scripts/b65_mutate.py             # full run
  python3 -u scripts/b65_mutate.py --selftest  # anchors only

Zero box, zero /proc, zero gdb.
"""
import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NF = os.path.join(ROOT, "sim", "newfound.py")
PLAY = os.path.join(ROOT, "sim", "play.py")
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", NF, '"census": "efdd3dd06ed336e9", "sav": "74d0f44ab9b9290b",',
     '"census": "efdd3dd06ed336e8", "sav": "74d0f44ab9b9290b",', ["G0"],
     "the census sha pin is broken: G0's pins check reddens"),
    ("MU2", PLAY, "            exp = sofp.recorded_expansion(p)   # B65: recorded m289 "
     "expansion for --new",
     "            exp = None   # mutant: B44 pod-scan expansion", ["G1", "G2", "G3", "G4", "G6"],
     "the --new expansion stream is not installed (B44 pod-scan rival): expansion_recorded "
     "false, 2 early founds, nb 20 at turn 4, score 3, --new != --sav"),
    ("MU3", NF, "               21, 22, 22, 22, 23, 24, 24, 24, 24, 24, 24, 23]",
     "               21, 22, 22, 22, 23, 24, 24, 24, 24, 24, 24, 24]", ["G2", "G3"],
     "the pinned 30-turn series ends 24 not 23: G2's series equality and G3's n_bases "
     "30/30 check redden"),
    ("MU4", NF, 'PIN17 = {"turn": 18, "field": "units_ours", "sim": 6, "golden": 5}',
     'PIN17 = {"turn": 18, "field": "units_ours", "sim": 5, "golden": 5}', ["G3"],
     "the pinned turn-18 divergence literal is moved (sim 5): G3 reddens"),
    ("MU5", NF, 'POD_DIV = {"turn": 4, "field": "n_bases", "sim": 20, "golden": 18}',
     'POD_DIV = {"turn": 4, "field": "n_bases", "sim": 21, "golden": 18}', ["G4"],
     "the pod-scan rival's turn-4 n_bases pin becomes 21: G4 reddens"),
    ("MU6", NF, '        payload = {"events": run["trace"]["events"], "obs": obs,',
     '        payload = {"events": run["trace"]["events"], "obs": obs, "id": id(run),',
     ["G5"], "the determinism digest payload carries the run object id: G5 reddens"),
    ("MU7", NF, '    sav = soplay.play("sav", sav_path=sav_path, turns=EQUIV_TURNS, '
     "seed=soplay.SEED,",
     '    sav = soplay.play("sav", sav_path=sav_path, turns=EQUIV_TURNS + 1, '
     "seed=soplay.SEED,", ["G6"],
     "the --sav equivalence run is one turn longer: the 30-turn observables differ, G6 reddens"),
    ("MU8", NF, "REC_FOUND_ROUNDS = [6, 9, 18, 19, 19, 22, 23]",
     "REC_FOUND_ROUNDS = [6, 8, 18, 19, 19, 22, 23]", ["G1"],
     "the recorded founding rounds literal is 8 not 9 for the second FOUND: G1 reddens"),
    ("MU9", NF, '"""sim.newfound - rung B65', '"""sim.newfound -  rung B65', [],
     "NO-OP: a docstring space changes nothing, so every gate must stay green"),
]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--out", default=os.path.join(ROOT, "evidence", "b65_mutate.txt"))
    args = ap.parse_args(argv)
    srcs = {p: open(p, encoding="utf-8").read() for p in (NF, PLAY)}
    for mid, path, anchor, _repl, _want, _why in MUTANTS:
        n = srcs[path].count(anchor)
        if n != 1:
            print("HARNESS ERROR %s anchor occurs %d times in %s"
                  % (mid, n, os.path.basename(path)))
            return 2
        if args.selftest:
            print("%s anchor ok" % mid)
    if args.selftest:
        print("RUN PASS %d anchors unique" % len(MUTANTS))
        return 0
    fails, noop, lines = [], None, []
    for mid, path, anchor, repl, want, why in MUTANTS:
        orig = open(path, "rb").read()
        sha = hashlib.sha256(orig).hexdigest()
        fd, outp = tempfile.mkstemp(prefix="b65mut_", suffix=".txt")
        os.close(fd)
        try:
            open(path, "w", encoding="utf-8").write(
                srcs[path].replace(anchor, repl, 1))
            shutil.rmtree(os.path.join(ROOT, "sim", "__pycache__"), ignore_errors=True)
            res = subprocess.run([sys.executable, "-u", "-m", "sim.newfound",
                                  "--out", outp],
                                 cwd=ROOT, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, timeout=900)
        finally:
            open(path, "wb").write(orig)
        if hashlib.sha256(open(path, "rb").read()).hexdigest() != sha:
            print("HARNESS ERROR %s failed to restore %s" % (mid, path))
            return 2
        if os.path.exists(outp):
            os.unlink(outp)
        out = res.stdout.decode("utf-8", "replace")
        red = sorted(set(m for s, m in GATE_RE.findall(out) if s == "BAD"))
        if "Traceback" in out:
            fails.append(mid)
            lines.append("BAD  %s crashed (traceback) - a crash is not a red gate" % mid)
            continue
        if "PASS B65" in out and not want:
            noop = mid
            lines.append("ok   %s NO-OP   %s" % (mid, why))
            continue
        if red == sorted(want):
            lines.append("ok   %s reddens %s   %s" % (mid, red, why))
        else:
            fails.append(mid)
            lines.append("BAD  %s expected %s got %s" % (mid, sorted(want), red))
    for ln in lines:
        print(ln)
    if fails or noop is None:
        print("RUN FAIL %d/%d mutants misbehaved: %s (noop=%s)"
              % (len(fails), len(MUTANTS), fails, noop))
        return 1
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write("B65 mutant harness: %d mutants, NO-OP %s\n" % (len(MUTANTS), noop))
            for ln in lines:
                fh.write(ln + "\n")
            fh.write("RUN PASS %d mutants, NO-OP %s\n" % (len(MUTANTS), noop))
    print("RUN PASS %d mutants, NO-OP %s" % (len(MUTANTS), noop))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

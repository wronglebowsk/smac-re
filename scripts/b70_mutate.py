#!/usr/bin/env python3
"""B70 mutant harness (review_lint law: every V row in NAMED ## B70 names its mutant).

Copies scripts/b70_probe.py, applies one anchor -> replacement, runs the mutant with
B70_NOEVID=1 (never overwrites evidence/b70_blocked.txt) and compares the reddened gate
set against the declaration.  The NO-OP control must redden nothing.

  python3 -u scripts/b70_mutate.py
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "scripts", "b70_probe.py")
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", '"g50": "7e9a0c60b2b30c43"', '"g50": "7e9a0c60b2b30c44"', ["G0"],
     "g50 sha16 pin off by one: G0 pins redden"),
    ("MU2", '"prefix_rows_equal": 10', '"prefix_rows_equal": 11', ["G1"],
     "expected equal prefix rows 11 not 10: G1 reddens"),
    ("MU3", '"prefix_first_div": (6, "n_bases", 19, 18)', '"prefix_first_div": (6, "n_bases", 19, 19)', ["G1"],
     "first-divergence golden value 19 not 18: G1 reddens"),
    ("MU4", '"retry_m289": (6, 7, "n_bases", 18, 19)', '"retry_m289": (6, 6, "n_bases", 18, 19)', ["G2"],
     "retry-vs-m289 divergence turn 6 not 7: G2 reddens"),
    ("MU5", '"retry_b70": (5, 6, "n_bases", 18, 19)', '"retry_b70": (5, 5, "n_bases", 18, 19)', ["G2"],
     "retry-vs-b70 divergence turn 5 not 6: G2 reddens"),
    ("MU6", '"sim_scores": {"new": 5, "sav": 5}', '"sim_scores": {"new": 6, "sav": 5}', ["G3"],
     "sim --new score pin 6 not 5: G3 reddens"),
    ("MU7", 'say("B70 probe: fresh 50-turn recording', 'say("B70 probe:  fresh 50-turn recording', [],
     "NO-OP: one extra space in a printed line changes nothing, every gate stays green"),
]


def main():
    src = open(SRC, encoding="utf-8").read()
    fails = []
    for mid, anchor, repl, want, why in MUTANTS:
        if anchor == repl:
            continue
        if src.count(anchor) != 1:
            print("HARNESS ERROR %s anchor occurs %d times" % (mid, src.count(anchor)))
            return 2
        path = os.path.join(ROOT, "scripts", "_b70_mut_%s.py" % mid)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ, B70_NOEVID="1")
            res = subprocess.run([sys.executable, "-u", path], cwd=ROOT, env=env,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
        finally:
            os.unlink(path)
        out = res.stdout.decode("utf-8", "replace")
        red = sorted(set(m for s, m in GATE_RE.findall(out) if s == "BAD"))
        if "Traceback" in out:
            fails.append(mid)
            print("BAD  %s crashed (traceback)" % mid)
            print(out[-500:])
            continue
        if "PASS B70-PROBE" not in out and "FAIL B70-PROBE" not in out:
            fails.append(mid)
            print("BAD  %s no verdict line" % mid)
            continue
        want = want or []
        if red != sorted(want):
            fails.append(mid)
            print("BAD  %s expected red %s got %s (%s)" % (mid, sorted(want), red, why))
        else:
            print("ok   %s red %s  %s" % (mid, red, why))
    if fails:
        print("RUN FAIL %d mutants: %s" % (len(fails), fails))
        return 1
    print("RUN PASS %d mutants, NO-OP MU7" % (len(MUTANTS) - 1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""B86 mutant harness (review_lint law: every V row in NAMED ## B86 names its mutant).

Each mutant re-creates one defect in a copy of sim/pathfind.py or an in-place patched
copy of sim/pathfindcore.py (restored in finally), runs the accept with B86_NOEVID=1,
and must redden EXACTLY its declared gate set.  NO-OP must redden nothing.

  python3 -u scripts/b86_mutate.py             # full run
  python3 -u scripts/b86_mutate.py --selftest  # anchors only
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(ROOT, "sim", "pathfindcore.py")
MAIN = os.path.join(ROOT, "sim", "pathfind.py")
SIM = os.path.dirname(CORE)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", "main", 'PIN_SAV = "74d0f44ab9b9290b"', 'PIN_SAV = "0000000000000000"',
     ["G0"], "save sha16 pin zeroed: G0 reddens"),
    ("MU2", "core", "            return 3 * SCALE", "            return 2 * SCALE",
     ["G1"], "sea special water cost 2 not 3: G1 sea_special reddens"),
    ("MU3", "core", "        key = total * 2 + (d & 1)",
     "        key = total * 2 + ((d & 1) ^ 1)",
     ["G2", "G3", "G4"], "tail tie-break flips cardinal/diagonal preference: G2, G3 and G4 end-to-end route redden"),
    ("MU4", "main", 'PIN_G3 = "728c40cbc9156e66"', 'PIN_G3 = "0000000000000000"',
     ["G3"], "real-grid route digest pin zeroed: G3 reddens"),
    ("MU5", "core", "else BASE_ENTRY_1000", "else 999",
     ["G4"], "base entry 1000 replaced by 999: G4 base_entry reddens"),
    ("MU6", "core", "ZOC_100, ZOC_500, ZOC_2500 = 100, 500, 0x9C4",
     "ZOC_100, ZOC_500, ZOC_2500 = 100, 500, 0x9C5",
     ["G4"], "friendly-ring 2500 becomes 2501: G4 friendly_pen reddens"),
    ("MU7", "main", '        return _digest([str(a["rounds"]), b])',
     '        return _digest([str(a["rounds"]), b, __import__("time").time_ns()])',
     ["G5"], "snapshot salted with time_ns: G5 determinism reddens"),
    ("MU8", "main", 'dig == "603e23280967a1e3"', 'dig == "0000000000000000"',
     ["G6"], "B77 regression digest pin wrong: G6 reddens"),
    ("MU9", "main", '"""sim.pathfind - rung B86', '"""sim.pathfind -  rung B86',
     [], "NO-OP: a docstring space changes nothing, so every gate stays green"),
]


def clear_pyc():
    d = os.path.join(SIM, "__pycache__")
    if os.path.isdir(d):
        for f in os.listdir(d):
            if f.startswith(("pathfind", "_b86_mut")):
                try:
                    os.unlink(os.path.join(d, f))
                except OSError:
                    pass


def run_mutant(target, anchor, repl, env):
    clear_pyc()
    if target == "main":
        src = open(MAIN).read()
        if src.count(anchor) != 1:
            return None, "anchor occurs %d times" % src.count(anchor)
        mod = "_b86_mut_tmp"
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        try:
            res = subprocess.run([sys.executable, "-u", "-m", "sim." + mod], cwd=ROOT,
                                 env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 timeout=600)
        finally:
            os.unlink(path)
        return res.stdout.decode("utf-8", "replace"), None
    src = open(CORE).read()
    if src.count(anchor) != 1:
        return None, "anchor occurs %d times" % src.count(anchor)
    try:
        open(CORE, "w").write(src.replace(anchor, repl, 1))
        res = subprocess.run([sys.executable, "-u", "-m", "sim.pathfind"], cwd=ROOT,
                             env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             timeout=600)
        return res.stdout.decode("utf-8", "replace"), None
    finally:
        open(CORE, "w").write(src)


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    env = dict(os.environ)
    env["B86_NOEVID"] = "1"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    clear_pyc()
    fails, noop = [], None
    for mid, target, anchor, repl, want, why in MUTANTS:
        src = open(MAIN if target == "main" else CORE).read()
        n = src.count(anchor)
        if n != 1:
            print("HARNESS ERROR %s anchor occurs %d times" % (mid, n))
            return 2
        if args.selftest:
            print("%s anchor ok" % mid)
            continue
        out, err = run_mutant(target, anchor, repl, env)
        if err:
            print("HARNESS ERROR %s %s" % (mid, err))
            return 2
        red = sorted(set(m for s, m in GATE_RE.findall(out) if s == "BAD"))
        if "Traceback" in out:
            fails.append(mid)
            print("BAD  %s crashed (traceback) - expected %s red, got %s"
                  % (mid, sorted(want), red))
            continue
        if "PASS B86" in out and not want:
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

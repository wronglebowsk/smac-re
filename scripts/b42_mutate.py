#!/usr/bin/env python3
"""B42 mutant harness (review_lint law: every V row in NAMED ## B42 names its mutant).

Re-creates each defect in a COPY of sim/research.py (one anchor -> replacement, installed as
sim/_b42_mut_<id>.py so `-m` resolution still works) and runs it against the same data.
A mutant must redden EXACTLY its declared gate set; the NO-OP mutant must redden nothing -
that is what proves the comparison bites.  An anchor that does not occur exactly once is a
harness error.  B42_NOEVID=1 stops mutant runs overwriting evidence/b42_research.txt.

  python3 -u scripts/b42_mutate.py             # full run
  python3 -u scripts/b42_mutate.py --selftest  # machinery only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "research.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+\w*)\b", re.M)

MUTANTS = [
    ("MU1", 'SHA_ALPHA, SHA_T1, SHA_T2 = ("bac04f33eb692085"',
            'SHA_ALPHA, SHA_T1, SHA_T2 = ("bac04f33eb692086"', ["G0"],
     "the alpha sha pin mistyped: the recorded dump no longer matches its pinned identity"),
    ("MU2", "alpha[live + 1][1] == pfx", "alpha[live][1] == pfx", ["G1"],
     "the live=alpha-1 offset dropped: the 6 recorded live names read the row before them"),
    ("MU3", "    return known(rows, mask, p2, fac)", "    return True", ["G2"],
     "prereq2 no longer gated: a pick whose p2 known-bit is cleared stays eligible"),
    ("MU4", "    return (s << 8) // d", "    return (s << 7) // d", ["G3"],
     "the 0x200-bit rescale shift off by one: (255<<7)//14 decodes 2331 not 4662"),
    ("MU5", "        if roll > best: best, bi = roll, i",
            "        if roll >= best: best, bi = roll, i", ["G4"],
     "the strict-max tie rule flipped to >=: equal rolls keep the LAST candidate, not the first"),
    ("MU6", "    return start + (need - 1) // income", "    return start + need // income", ["G5"],
     "the completion-turn ceil replaced by a floor: a 6-rate at income 2 lands on 13, not the oracle's 12"),
    ("MU7", "assert ctrl_r - ent_r == {75, 76, 78}", "assert ctrl_r - ent_r == {75, 76}", ["G6"],
     "an armed but pickless round dropped from the set: the trace's CTRL-only 75/76/78 check no longer bites"),
    ("MU9", "    rows2 = load_rows()[1]", "    rows2 = load_rows()[1][:-1]", ["G0"],
     "the second decode truncated: the two row digests no longer agree, so the digest-twice gate reddens"),
    ("MU10", "        if (human_mask >> fac) & 1:            # DAT_00985b10 bit: FUN_00625af1 leg (UNMODELED)",
             "        if False:            # DAT_00985b10", ["G4"],
     "the human chooser bit ignored: a human faction falls through to the _rand leg instead of refusing"),
    ("MU11", "    return (s << 8) // d", "    return (s * 256 + d - 1) // d", ["G3"],
     "the floor division turned into a ceiling: rescale(7,3) becomes 598, not the engine's 597"),
    ("MU8", '"""B42 research slice.', '"""B42 research slice ', [],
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
        mod = "_b42_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ)
            env["B42_NOEVID"] = "1"
            res = subprocess.run([sys.executable, "-u", "-m", "sim." + mod], cwd=ROOT, env=env,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
        finally:
            os.unlink(path)
        out = res.stdout.decode("utf-8", "replace")
        red = sorted(set(m for s, m in GATE_RE.findall(out) if s == "BAD"))
        if "Traceback" in out:
            fails.append(mid)
            print("BAD  %s crashed (traceback) - a crash is not a red gate" % mid)
            continue
        if "PASS B42" in out and not want:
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
        print("RUN FAIL %d/%d mutants misbehaved: %s (noop=%s)" % (len(fails), len(MUTANTS), fails, noop))
        return 1
    print("RUN PASS %d mutants, NO-OP %s" % (len(MUTANTS), noop))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

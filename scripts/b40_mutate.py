#!/usr/bin/env python3
"""B40 mutant harness (review_lint law: every V row in NAMED ## B40 names its mutant).

Re-creates each defect in a COPY of sim/expelhost.py (one anchor -> replacement, installed as
sim/_b40_mut_<id>.py so `-m` resolution still works) and runs it against the same dump.  A mutant
must redden EXACTLY its declared gate set; the NO-OP mutant must redden nothing - that is what
proves the comparison bites.  An anchor that does not occur exactly once is a harness error.

  python3 -u scripts/b40_mutate.py             # full run
  python3 -u scripts/b40_mutate.py --selftest  # machinery only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "expelhost.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+\w*)\b", re.M)

MUTANTS = [
    ("MU1", '    (0x53FC01, "jl", "0x53fabc"),', '    (0x53FC01, "jl", "0x53fabb"),', ["G0"],
     "an anchor target mistyped: the ring-loop `jl` is pinned to 0x53fabb, which the bytes do not carry"),
    ("MU2", "        args = list(reversed(p))     # cdecl: the LAST push is arg 1",
            "        args = list(p)", ["G1"],
     "the cdecl order flipped: the decoded args become the destination registers, so the calls no longer read f=ARG2 p=ARG1"),
    ("MU3", 'prev_ok.append(any(x[2] == "0x5ab320" for x in near))',
            'prev_ok.append(any(x[2] == "0x4738c0" for x in near))', ["G2"],
     "the relocate call swapped for the notify call: the second `inc` has no 0x4738c0 within its window, so the counter gate reddens"),
    ("MU4", '            v = v << int(q[1], 16)', '            v = v << (int(q[1], 16) - 1)', ["G3"],
     "the shl multiplier off by one bit: the type scale decodes 26 and the base/domain scales 152/72"),
    ("MU5", '        if t["b10"] == 0xB:                        # 0x53fa31  cmp BYTE [52*type+0x98adb2],0xb',
            '        if t["b10"] == 0xC:                        # 0x53fa31', ["G4"],
     "the type gate immediate changed to 0xC: the 0xb type is no longer skipped and S5 relocates"),
    ("MU6", "        _RA.api_551cf0(A, cell, arg2, arg1, 0x100000, 1)   # 0x53fcc4  f=arg2  p=arg1",
            "        _RA.api_551cf0(A, cell, arg2, arg1, 0x100040, 1)   # 0x53fcc4", ["G4", "G5"],
     "an extra 0x40 bit in the A mask: the B37 lease cell gets armed, which both the execution and the lease gates refuse"),
    ("MU7", '    mine_calls = ["%08x" % a for a, op, _p in rel if op == "0x551cf0"]',
            '    mine_calls = ["%07x" % a for a, op, _p in rel if op == "0x551cf0"]', ["G6"],
     "the address format shortened: the census no longer renders the 0053fcc4 M375's recorded line names"),
    ("MU8", "    if n == 0:\n        _RA.api_551d70(B, arg2, arg1, 0x2, 1)",
            "    if False:\n        _RA.api_551d70(B, arg2, arg1, 0x2, 1)", ["G7"],
     "the unconditional-tail rival defused: it no longer writes on the empty world, so the rival stops differing"),
    ("MU9", "        _RA.api_551d70(B, arg2, arg1, 0x2, 1)      # 0x53fcb3  f=arg2  p=arg1",
            "        _RA.api_551d70(B, arg1, arg2, 0x2, 1)      # 0x53fcb3", ["G4", "G5", "G7"],
     "the model's B write takes the argument names at face value: the pair writes the transposed cell and the seeded/execution/rival numbers move"),
    ("MU11", "    ins2 = load()\n    d2 = dig(ins2)", "    ins2 = load()[:-1]\n    d2 = dig(ins2)", ["G8"],
     "the second decode truncated: the two decodes no longer agree, so the digest-reproducibility gate reddens"),
    ("MU12", '                _relocate(W, u, i, found[0], found[1], 2, "A")\n                count += 1\n                W.log.append(("notifyA", ox, oy, 2))',
             '                _relocate(W, u, i, found[0], found[1], 2, "A")\n                count += 1\n                break\n                W.log.append(("notifyA", ox, oy, 2))',
             ["G4", "G7"],
     "the ring loop breaks after its first relocation: S8's one-unit-two-homes count falls to 1 (G4) and the distinct-unit rival stops differing from it (G7)"),
    ("MU10", '"""sim.expelhost - rung B40', '"""sim.expelhost - rung B40 ', [],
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
        mod = "_b40_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ)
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
        if "PASS B40" in out and not want:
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

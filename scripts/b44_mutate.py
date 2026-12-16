#!/usr/bin/env python3
"""B44 mutant harness (review_lint law: every V row in NAMED ## B44 names its mutant).

Re-creates each defect in a COPY of sim/ai.py (one anchor -> replacement, installed as
sim/_b44_mut_<id>.py so `-m` resolution still works) and runs it against the same save.
A mutant must redden EXACTLY its declared gate set; the NO-OP mutant must redden nothing
- that is what proves the comparison bites.  An anchor that does not occur exactly once
is a harness error.  Every mutant run passes --out to a temp file so the real
evidence/b44_ai.txt is never overwritten.

  python3 -u scripts/b44_mutate.py             # full run
  python3 -u scripts/b44_mutate.py --selftest  # machinery only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "ai.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d)\b", re.M)

MUTANTS = [
    ("MU1", '                if leg is not None and leg[0] == "found":',
            '                if leg is not None and leg[0] in ("found", "walk"):',
            ["G3", "G7"],
     "the walk leg is routed to the founder: pods found at esi>=9 (non-self-argmax) sites, "
     "so the expansion gate and the walk-rival measurement redden"),
    ("MU2", "    prices = {2: price, 0: p0}",
            "    prices = {2: price - 1, 0: p0}",
            ["G4"],
     "the recorded per-visit price is off by one (8): a completion pays when storage+income "
     "= 8 < the recorded price 9, so the build gate's gate/pay/price checks redden"),
    ("MU3", "                disc = (thr0 >= 0 and thr0 <= w.acc[f])",
            "                disc = (thr0 >= 0)",
            ["G5", "G7"],
     "the threshold comparison is dropped: a discovery fires every round below the "
     "threshold, so the research gate's iff check reddens and the eager-discover rival "
     "measurement (rows below threshold where the model does not discover) collapses"),
    ("MU4", "            if f == human:\n                continue",
            "            if False:\n                continue",
            ["G2", "G7"],
     "the human phase is no longer skipped: the human faction takes actions, so the human-"
     "idle gate and the human-driven rival measurement redden"),
    ("MU5", '            after = soecon.apply_round(before, fr["net"])',
            '            after = soecon.apply_round(before, fr["gross"])',
            ["G6"],
     "the upkeep term is dropped from the energy step: energy_next no longer equals "
     "max(0, before+gross-upkeep), so the economy gate reddens"),
    ("MU6", "FOUNDER_SIG = (1, 3, 6, 7, 26)",
            "FOUNDER_SIG = (1,)",
            ["G3"],
     "the B35 founder facility signature is truncated to {1}: every new base's bitmap fails "
     "the founder-signature check, so the expansion gate reddens"),
    ("MU7", '                return int(p["price"])',
            '                return int(p["price"]) + 1',
            ["G0", "G4"],
     "the recorded head-2 price is bumped to 10: the G0 oracle pin (price == 9) reddens and "
     "the completion count moves off the pinned 52, so the build gate reddens too"),
    ("MU8", "    for _ in range(cycles):\n        emitted.extend(e3.press())",
            "    for _ in range(cycles - 1):\n        emitted.extend(e3.press())",
            ["G1"],
     "the m30 replay presses one cycle short: the ordered-subsequence match drops below "
     "67/67 and the round-walk gate reddens"),
    ("MU9", '        "turns": res["turns"],\n        "counts":',
            '        "turns": res["turns"],\n        "id": id(res),\n        "counts":',
            ["G8"],
     "the digest payload carries the run's object id: two runs no longer agree, so the "
     "determinism gate reddens"),
    ("MU10", '"""sim.ai - rung B44', '"""sim.ai - rung B44 ',
     [], "NO-OP: a docstring space changes nothing, so every gate must stay green"),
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
        mod = "_b44_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        fd, outp = tempfile.mkstemp(prefix="b44mut_", suffix=".txt")
        os.close(fd)
        try:
            res = subprocess.run([sys.executable, "-u", "-m", "sim." + mod, "--out", outp],
                                 cwd=ROOT, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, timeout=600)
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
        if "PASS B44" in out and not want:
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

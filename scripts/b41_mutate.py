#!/usr/bin/env python3
"""B41 mutant harness (review_lint law: every V row in NAMED ## B41 names its mutant).

Re-creates each defect in a COPY of sim/newgame.py (one anchor -> replacement, installed as
sim/_b41_mut_<id>.py so `-m` resolution still works) and runs it against the same recorded
inputs.  A mutant must redden EXACTLY its declared gate set; the NO-OP mutant must redden
nothing - that is what proves the comparison bites.  An anchor that does not occur exactly
once is a harness error.

  python3 -u scripts/b41_mutate.py             # full run
  python3 -u scripts/b41_mutate.py --selftest  # anchors only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "newgame.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+\w*)\b", re.M)

MUTANTS = [
    ("MU9", '"sav": "74d0f44ab9b9290b", "log": "c92c5073f1ba9275",',
            '"sav": "74d0f44ab9b9290a", "log": "c92c5073f1ba9275",', ["G0"],
     "a pinned sha broken: the seed image no longer matches its recorded digest"),
    ("MU7", '            return r["state"]',
            '            return dict(r["state"], n_bases=int(r["state"]["n_bases"]) + 1)',
     ["G1"],
     "the trace's start row misread by one base: the seed-vs-recordings parity check reddens"),
    ("MU6", "    pods = [(fac, x, y, cnt, soh.pod_record(fac, x, y))",
            "    pods = [(fac, x, y, cnt, soh.pod_record(fac, y, x))",
     ["G2", "G4"],
     "pod x/y transposed: the founder args read back from the POD RECORD disagree and the gated dispatch stops matching the golden tuple"),
    ("MU1", "        esi = sops.scan_esi(g, x, y, occ, own_gate=True)",
            "        esi = sops.scan_esi(g, x, y, occ, own_gate=False)",
     ["G3"],
     "the scan's own-tile (rec byte3) gate dropped: B14's measured rival loses exactly fac1(27,29)"),
    ("MU2", '        if soh.dispatch(rec, None) == ("found", fac, x, y):',
            '        if soh.dispatch(rec, soh.FAR_TARGET) == ("found", fac, x, y):',
     ["G4"],
     "the ungated leg: founding pressed at a DISTANT target - B13 founds NOTHING there, so no pod matches"),
    ("MU3", "            landed, rec_pre = led.destroy(len(led) - 1) is not None, e[1]",
            "            landed, rec_pre = True, e[1]",
     ["G5", "G6", "G7"],
     "the destroyer skipped: the op stream's pre-counts stop closing and the ledger ends 25, not the recorded 23"),
    ("MU4", "            landed, rec_pre = led.destroy(len(led) - 1) is not None, e[1]",
            "            landed, rec_pre = led.destroy(sv.n_bases) is not None, e[1]",
     ["G7"],
     "FIFO compaction (kills the FIRST founded record) instead of the recorded LAST-slot move: the two destroyed tiles come out wrong"),
    ("MU5", "    img = sow.build_image(sv, bases_override=led.records)",
            "    img = sow.build_image(sv, bases_override=led.records[:-1])",
     ["G6", "G7"],
     "a truncated written array: the image re-parses 22 bases, and one surviving founding is missing"),
    ("MU8", "TURNS = 5", "TURNS = 4", ["G8"],
     "the played leg pressed 4 turns: the accept line says year +5 and the B6 clock gate refuses"),
    ("MU11", '    g = build(paths)',
     '    g = build(paths)\n    g["digest"] += "0"', ["G9"],
     "the second in-process build disagrees with the first: the digest-reproducibility gate reddens"),
    ("MU12", "        u = soh.dispatch_ungated(rec, soh.FAR_TARGET)",
     "        u = soh.dispatch_ungated(rec, (x, y))", ["G4"],
     "the ungated rival founds at its OWN tile instead of the target: G4's AT-TARGET clause reddens"),
    ("MU10", '"""sim.newgame - rung B41', '"""sim.newgame -  rung B41', [],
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
        mod = "_b41_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ)
            env["B41_OUT"] = os.devnull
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
        if "PASS B41" in out and not want:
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

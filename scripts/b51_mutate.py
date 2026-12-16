#!/usr/bin/env python3
"""B51 mutant harness (review_lint law: every V row in NAMED ## B51 names its mutant).

Re-creates each defect in a COPY of sim/diplo.py (one anchor -> replacement, installed as
sim/_b51_mut_<id>.py so `-m` resolution still works) and runs its accept against the same
recorded evidence vectors.  A mutant must redden EXACTLY its declared gate set; the NO-OP
mutant must redden nothing.  An anchor that does not occur exactly once is a harness error.
B51_NOEVID=1 stops mutant runs overwriting evidence/b51_diplo.txt.

  python3 -u scripts/b51_mutate.py             # full run
  python3 -u scripts/b51_mutate.py --selftest  # machinery only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "diplo.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", 'A_OFF, B_OFF, CELL_OFF = 0x94D448, 0x94D468, 0x94D4C8',
            'A_OFF, B_OFF, CELL_OFF = 0x94D448, 0x94D467, 0x94D4C8', ["G0"],
     "B's displacement off by one: the wiring pin G0 sees B_OFF - A_OFF != 0x20 and B_OFF != RA.WORD_B"),
    ("MU2", 'ACTIONS = dict(R.ACTIONS)',
            'ACTIONS = dict(R.ACTIONS)\nACTIONS["pact"] = R.TREATY', ["G0", "G1", "G5", "G6"],
     "pact's action mask becomes treaty: B36 transcript steps at pact and the G5 ladder stop at 0xe"),
    ("MU3", "        self.A[b][a] = r.w[(b, a)]",
            "        self.A[b][a] = 0  # mutant", ["G1", "G2", "G5", "G6"],
     "the reverse word is dropped after a status write: transcript symmetry, host A pair and the expel A cell redden"),
    ("MU4", "        RA.api_551d70(self.B, f, p, mask, mode)",
            "        RA.api_551d70(self.B, f, p, mask, 0 if mode else 1)", ["G2"],
     "0x551d70's mode arg inverted: set-then-clear leaves 0x2 in B[4][5] instead of 0"),
    ("MU5", "        RA.api_551cf0(self.A, self.C, f, p, mask, mode)",
            "        RA.api_551cf0(self.A, self.C, f, p, mask, mode, lease_imm=0x31)", ["G0", "G2", "G3", "G5", "G6"],
     "the lease arm value is 49 not 50: cell 0x31, t29 cell 20, G5 arm cell 49"),
    ("MU6", "        if (arow & 0x1) and (arow & 0x2000000):",
            "        if False:", ["G2"],
     "the peace host's 0x2000000 guard dropped: the skip vector writes B 0x2000"),
    ("MU7", "                self.A[f][p] = lc.word",
            "                self.A[f][p] = lc.word & ~T.SET_TREATY", ["G3", "G5", "G6"],
     "every tick clears 0x40 from A: the trace at t29 loses 0x40 and G5's mid-lease word reddens"),
    ("MU8", "        n, self.A, self.B, self.C = EH.expel_host(W, host, guest, A=self.A, B=self.B,",
            "        n, self.A, self.B, self.C = EH.expel_host(W, guest, host, A=self.A, B=self.B,",
            ["G4", "G5", "G6"],
     "expel host and guest swapped: the B/A words land on the transposed cell in every scenario"),
    ("MU9", "        n, self.A, self.B, self.C = EH.expel_host(W, host, guest, A=self.A, B=self.B,\n                                                  cell=self.C)",
            "        n, self.A, self.B, self.C = EH.expel_host(W, host, guest, A=None, B=self.B,\n                                                  cell=self.C)", ["G4", "G5", "G6"],
     "the expel host gets a fresh blank A matrix: S9's seeded A is lost and G5's ladder word is replaced"),
    ("MU10", "        self.A[b][a] = r.w[(b, a)]\n        return w",
             "        self.A[b][a] = r.w[(b, a)]\n        self.C[a][b] = 0\n        return w",
             ["G3", "G5", "G6"],
     "every status write disarms the lease cell: t40 cell 0 not 39 and the host clears G5's cell"),
    ("MU11", "    a2 = anchors()", "    a2 = anchors()[:-1]", ["G6"],
     "the second anchor replay drops a group: the two replay digests disagree"),
    ("MU12", '"""sim.diplo - rung B51:', '"""sim.diplo -  rung B51:', [],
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
        mod = "_b51_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ)
            env["B51_NOEVID"] = "1"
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
        if "PASS B51" in out and not want:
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

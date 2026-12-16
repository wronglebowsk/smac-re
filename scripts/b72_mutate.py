#!/usr/bin/env python3
"""B72 mutant harness (review_lint law: every V row in NAMED ## B72 names its mutant).

Re-creates each defect in a COPY of sim/orders2.py (one anchor -> replacement, installed as
sim/_b72_mut_<id>.py so `-m` resolution still works) and runs its accept against the same
recorded evidence.  A mutant must redden EXACTLY its declared gate set; the NO-OP mutant must
redden nothing.  An anchor that does not occur exactly once is a harness error.
B72_NOEVID=1 stops mutant runs overwriting evidence/b72_orders2.txt.

  python3 -u scripts/b72_mutate.py             # full run
  python3 -u scripts/b72_mutate.py --selftest  # machinery only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "orders2.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", '"Forest", "Road",', '"Forest", "Roads",', ["G0"],
     "TERRAIN_NAMES Road misspelled: alpha #TERRAIN row name pin reddens G0"),
    ("MU2", '"data/alpha.json": "bac04f33eb692085"', '"data/alpha.json": "0000000000000000"',
     ["G0"], "input sha16 pin for alpha.json wrong: G0 pins redden"),
    ("MU3", 'self.issued_byte = (self.mode + 4) & 0xFF',
     'self.issued_byte = (self.mode + 5) & 0xFF', ["G1", "G2", "G5"],
     "terraform byte mode+5 not mode+4: G1 byte table, G2 byte checks, G5 batch diff bytes redden"),
    ("MU4", 'self.threshold = T.threshold(self.mode, tile)',
     'self.threshold = T.threshold(self.mode, tile) + 1', ["G1", "G2", "G5"],
     "reported threshold off by +1: G1 table, G2 threshold checks, G5 pinned diffs redden"),
    ("MU5", 'order.rounds, t0.mask, t.mask, t0.elev, t.elev))',
     'order.rounds, t0.mask, t.mask | 1, t0.elev, t.elev))', ["G1"],
     "effect-table row prints mask|1: G1 exact pinned rows redden"),
    ("MU6", 'term = (abs(tile.elev - 3) + 2) ** 2',
     'term = (abs(tile.elev - 3) + 2) ** 2 + 1', ["G2", "G5"],
     "cost formula +1: G2 cost/debit points and G5 raise diffs/refusal strings redden"),
    ("MU7", 'PAY_MODES = (16, 17)', 'PAY_MODES = (16, 17, 5)', ["G2", "G5"],
     "Road enters the pay block: G2 road cost/debit and G5 batch road/magtube actions redden"),
    ("MU8", 'if req != "None" and (req == "Disable" or req not in world.techs):',
     'if req == "Disable":', ["G2", "G5"],
     "tech capability gate dropped: G2 magtube/condenser/raise gates and G5 batch actions redden"),
    ("MU9", 'if unit.get("class_") != 9:', 'if False:', ["G2"],
     "Former class gate dropped: G2 Scout Patrol NEEDTERRAFORMERS reddens"),
    ("MU10", 'if (b5 & 0xC0) > 0x40 and hi > 0x5F:\n        reasons.append("NOTONROCKY")',
     'if False:\n        reasons.append("NOTONROCKY")', ["G3"],
     "NOTONROCKY gate dropped: G3 rocky refusal case founds and reddens"),
    ("MU11", 'struct.pack_into("<H", rec, 0, unit["x"])',
     'struct.pack_into("<H", rec, 0, unit["x"] + 1)', ["G3", "G5"],
     "founder appends x+1: G3 record/head and G5 founding diff redden"),
    ("MU12", '("order", unit.get("order") == CONVOY_BYTE),', '("order", True),', ["G4"],
     "crawler Convoy-order predicate dropped: G4 order-0 negative case reddens"),
    ("MU13", 'struct.pack_into("<I", rec, 0xBC, b_bc + 1)',
     'struct.pack_into("<I", rec, 0xBC, b_bc + 2)', ["G4", "G5"],
     "crawler adds +2 to +0xbc: G4 diff/record and G5 batch crawler diff redden"),
    ("MU14", 'return {"kind": res["kind"], "alpha_row": res["alpha_row"],',
     'return {"kind": res["kind"], "alpha_row": None,', ["G5"],
     "applied ledger drops the alpha row: G5 alpha-row resolve/self-check reddens"),
    ("MU15", '"""sim.orders2 - rung B72', '"""sim.orders2 -  rung B72', [],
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
        mod = "_b72_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ)
            env["B72_NOEVID"] = "1"
            res = subprocess.run([sys.executable, "-u", "-m", "sim." + mod], cwd=ROOT, env=env,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
        finally:
            os.unlink(path)
        out = res.stdout.decode("utf-8", "replace")
        red = sorted(set(m for s, m in GATE_RE.findall(out) if s == "BAD"))
        if "Traceback" in out:
            fails.append(mid)
            print("BAD  %s crashed (traceback) - expected %s red, got %s"
                  % (mid, sorted(want), red))
            continue
        if "PASS B72" in out and not want:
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

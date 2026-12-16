#!/usr/bin/env python3
"""B57 mutant harness (review_lint law: every V row in NAMED ## B57 names its mutant).

Re-creates each defect in a COPY of sim/aidiplo.py (one anchor -> replacement, installed as
sim/_b57_mut_<id>.py so `-m` resolution still works) and runs its accept against the same
pinned run.  A mutant must redden EXACTLY its declared gate set; the NO-OP mutant must redden
nothing.  An anchor that does not occur exactly once is a harness error.
B57_NOEVID=1 stops mutant runs overwriting evidence/b57_aidiplo.txt.

  python3 -u scripts/b57_mutate.py             # full run
  python3 -u scripts/b57_mutate.py --selftest  # machinery only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "aidiplo.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", 'B44_DIGEST = "4c5edb1a92011258"', 'B44_DIGEST = "4c5edb1a92011259"',
     ["G0", "G5"],
     "the B44 parity pin is off by one: G0's unhooked-digest pin and G5's parity redden"),
    ("MU2", '        if self.rival == "self_target":\n            partner = f\n        self.do_action',
     '        if self.rival == "self_target":\n            partner = f\n        partner = f\n'
     '        self.do_action',
     ["G1", "G2", "G3", "G6"],
     "every action pairs a faction with itself: the trace breaks the schedule+partner formula "
     "(G1), diagonal A/B/C go nonzero (G3), and the digest moves off ANCHOR"),
    ("MU3", 'SCHEDULE = ["contact", "truce", "treaty", "pact", "vendetta", "expel", "contact", None]',
     'SCHEDULE = ["contact", "truce", "treaty", "pact", "truce", "expel", "contact", None]',
     ["G0", "G1", "G2", "G6", "G7"],
     "vendetta becomes truce in the schedule: G1's literal counts redden and G2 loses every "
     "war snapshot"),
    ("MU4", "        exp = d.tick()", "        exp = []  # mutant",
     ["G4", "G6"],
     "the B37 tick is never called: cells stay 50, tick_ok trips (no decrement) and no expiry"),
    ("MU5", "            self.do_lease(f, self.partner_of[f], rnd)",
     "            pass",
     ["G1", "G4", "G6"],
     "the turn-0 lease arm is dropped: lease count 0, arms/expiries 0, cell traces absent"),
    ("MU6", 'SCHEDULE = ["contact", "truce", "treaty", "pact", "vendetta", "expel", "contact", None]',
     'SCHEDULE = ["contact", "truce", "treaty", "pact", "vendetta", "contact", "contact", None]',
     ["G0", "G1", "G6", "G7"],
     "the expel slot becomes a contact: G1 counts redden (no expel, contact 20)"),
    ("MU7", "            self.d.act(f, p, kind)",
     '            self.d.act(f, p, "pact")',
     ["G2", "G6", "G7"],
     "every status action writes the pact mask instead of its own: G2 sees no war snapshot"),
    ("MU8", 'ANCHOR = "e309f628c0c0e92a"', 'ANCHOR = "e309f628c0c0e92b"',
     ["G6"],
     "the pinned anchor digest is off by one: the anchor gate reddens"),
    ("MU9", '        if self.rival == "no_tick":', '        if self.rival == "no_tick_XX":',
     ["G7"],
     "the tick-skip rival is disabled: it now behaves like the normal policy and G7's rival "
     "predicate no longer holds"),
    ("MU10", '"""sim.aidiplo - rung B57:', '"""sim.aidiplo -  rung B57:',
     [], "NO-OP: a docstring space changes nothing, so every gate must stay green"),
    ("MU11", "partner = others[((rnd // 8) + self.actors.index(f)) % len(others)]",
     "partner = others[((rnd // 8) + 1 + self.actors.index(f)) % len(others)]",
     ["G1", "G2", "G6"], "the rotating partner formula is shifted by one: the trace no longer matches the "
         "declared schedule formula (G1) and the digest moves"),
    ("MU12", "        self.calls.append((rnd, f))", "        pass",
     ["G1", "G6"], "the hook call sequence is not recorded: G1's B3-order call check fails and the "
         "anchor digest moves"),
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
        mod = "_b57_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w").write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ)
            env["B57_NOEVID"] = "1"
            res = subprocess.run([sys.executable, "-u", "-m", "sim." + mod], cwd=ROOT,
                                 env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 timeout=600)
        finally:
            os.unlink(path)
        out = res.stdout.decode("utf-8", "replace")
        red = sorted(set(m for s, m in GATE_RE.findall(out) if s == "BAD"))
        if "Traceback" in out:
            fails.append(mid)
            print("BAD  %s crashed (traceback) - a crash is not a red gate" % mid)
            continue
        if "PASS B57" in out and not want:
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

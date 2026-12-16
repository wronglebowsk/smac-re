#!/usr/bin/env python3
"""B45 mutant harness (review_lint law: every V row in NAMED ## B45 names its mutant).

Re-creates each defect in a COPY of sim/play.py (one anchor -> replacement, installed as
sim/_b45_mut_<id>.py so `-m` resolution still works) and runs its accept against the same
inputs.  A mutant must redden EXACTLY its declared gate set; the NO-OP mutant must redden
nothing - that is what proves the comparison bites.  An anchor that does not occur exactly
once is a harness error.  Every mutant run passes --out to a temp file so the real
evidence/b45_play.txt is never overwritten.

  python3 -u scripts/b45_mutate.py             # full run
  python3 -u scripts/b45_mutate.py --selftest  # machinery only

Zero box, zero /proc, zero gdb.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "play.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d)\b", re.M)

MUTANTS = [
    ("MU1", '"golden": "0af0c4bdce180038", "log": "c92c5073f1ba9275", "census": "efdd3dd06ed336e9",',
            '"golden": "0000000000000000", "log": "c92c5073f1ba9275", "census": "efdd3dd06ed336e9",',
            ["G0"],
     "the golden-trace pin is broken: sha16(GOLDEN) != PINS[golden], so the pins gate reddens"),
    ("MU2", "GOLDEN_UO = [6] * 17 + [5, 4, 3, 3, 3, 3, 4, 4, 4, 4, 4, 5, 5]",
            "GOLDEN_UO = [6] * 18 + [4, 3, 3, 3, 3, 4, 4, 4, 4, 4, 5, 5]",
            ["G1", "G3", "G4"],
     "the Pinned units_ours series is shifted by one turn: the golden-structure gate and the "
     "B66 units_ours checks in G3/G4 redden"),
    ("MU3", 'SCHEMA = "smac-sim-state/2"', 'SCHEMA = "smac-sim-state/1"',
            ["G2"],
     "the trace schema is the old smac-sim-state/1: the trace gate's schema literal reddens"),
    ("MU4", "        start_img = sonew.start_image(sonew.DEFAULTS)   # B58: m289 turn-0 state (18 bases)",
            '        start_img = ng["img"]   # mutant: the B41 POST 23-base image',
            ["G2", "G3"],
     "the --new path starts from the B41 POST image: the trace start state leaves the golden "
     "turn-0 state (23 != 18) and the pinned new score falls to 0"),
    ("MU5", "SCORE_NEW = 30       # --new: B58 start + B65 recorded expansion + B66 human slot -> all",
            "SCORE_NEW = 31       # --new: B58 start + B65 recorded expansion + B66 human slot -> all",
            ["G3"],
     "the pinned --new SLICE SCORE is 31 instead of the measured 30: the new-score gate "
     "reddens (a one-turn regression fails)"),
    ("MU6", "            if s[f] != g[f]:", "            if False:",
            ["G4", "G5", "G7"],
     "the comparator never detects a divergent field: every score becomes 30, so the --sav "
     "perturbation check (G4), the comparator self-test (G5) and the rivals gate (G7) redden "
     "(G3 stays green now that both modes match the golden 30/30)"),
    ("MU7", '        "events": res["events"],', '        "events": [],',
            ["G2", "G6"],
     "the trace's event log is dropped: the new-trace human-event count (G2) and the "
     "event-log gate's per-turn consistency and accounting checks (G6) redden"),
    ("MU8", "IDLE_SCORE = 6 ", "IDLE_SCORE = 5 ",
            ["G7"],
     "the idle-rival score pin is moved to 5: the rivals gate reddens"),
    ("MU9", '    blob = json.dumps(trace, sort_keys=True, separators=(",", ":"))',
            '    trace["id"] = id(trace)\n    blob = json.dumps(trace, sort_keys=True, separators=(",", ":"))',
            ["G8"],
     "the canonical trace carries the run's object id: two builds no longer agree, so the "
     "determinism gate reddens"),
    ("MU10", 'and tr["inputs"]["newgame_b41_digest"] == "77d48caeb9fe3213"',
             'and tr["inputs"]["newgame_b41_digest"] == "0000000000000000"',
             ["G2"],
     "the B41 new-game digest pin is broken: the --new trace gate's B41-composition check reddens"),
    ("MU11", '"""sim.play - rung B45', '"""sim.play - rung B45 ',
     [], "NO-OP: a docstring space changes nothing, so every gate must stay green"),
    ("MU12", '"schema": SCHEMA, "mode": mode, "seed": seed, "turns": turns,',
             '"schema": SCHEMA, "mode": mode, "seed": 0, "turns": turns,',
             ["G2", "G7"],
     "the trace header seed is a constant 0 instead of the requested run seed: the trace gate's "
     "header-seed check and the rivals gate's seed-invariance check (header seed == seed+1) redden"),
    ("MU13", '        if s["turn"] != g["turn"]:', '        if False:',
             ["G5"],
     "the comparator's turn-alignment check is dropped: a dropped first snapshot re-aligns "
     "instead of reporting field turn, so the comparator gate reddens"),
    ("MU14", 'and len(human_ev) == 9 and human_kinds == {"complete": 6, "loss": 3}',
             'and len(human_ev) == 10 and human_kinds == {"complete": 6, "loss": 3}',
             ["G2"],
     "the B66 human-event count pin is 10 not the measured 9 (6 complete + 3 loss): the "
     "--new trace gate's human-slot event check reddens"),
    ("MU15", 'NO_HUMAN_SCORE = 17  #', 'NO_HUMAN_SCORE = 16  #', ["G7"],
     "the no-slot rival score pin is moved to 16: the rivals gate reddens"),
]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    src = open(SRC, encoding="utf-8").read()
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
        mod = "_b45_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w", encoding="utf-8").write(src.replace(anchor, repl, 1))
        fd, outp = tempfile.mkstemp(prefix="b45mut_", suffix=".txt")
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
        if "PASS B45" in out and not want:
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

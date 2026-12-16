#!/usr/bin/env python3
"""B66 mutant harness: every V gate in NAMED ## B66 names its mutant.

Copies sim/humanparity.py to sim/_b66_mut_<id>.py with ONE anchor replaced and runs it
(the copy's own `human_model`/`rival_*` factories are what sim.play.play receives, so the
mutated law is the one in the loop); a mutant must redden EXACTLY its declared gate set,
and the NO-OP must redden nothing.
Usage: python3 -u scripts/b66_mutate.py [--selftest]
"""
import argparse
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sim", "humanparity.py")
SIM = os.path.dirname(SRC)
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", '"golden": "0af0c4bdce180038", "sav": "74d0f44ab9b9290b",',
            '"golden": "0af0c4bdce180037", "sav": "74d0f44ab9b9290b",', ["G0"],
     "the golden sha pin broken: G0 no longer matches the recorded trace"),
    ("MU2", 'pol = ssup.policy_for(ssup.parse_socsupport(ssup.load_doc()), 0)',
            'pol = ssup.policy_for(ssup.parse_socsupport(ssup.load_doc()), 1)', ["G1"],
     "the support policy read at rating 1 (3 free): charge(homed 5) no longer equals f0 3"),
    ("MU3", 'k, pop, box = sg.step(pop, box, base["cc"], factor, tuple(base["facilities"]))',
            'k, pop, box = sg.step(pop, box, 1, factor, tuple(base["facilities"]))', ["G2"],
     "growth fed cc=1 instead of the save's +0xcc=0: G2 sees growth it should not"),
    ("MU4", 'LOSS_ATTR = "unhomed_first"', 'LOSS_ATTR = "all_homed"',
     ["G3", "G4", "G5", "G6"],
     "the recorded attrition attributed to homed units only: d0 ramps, builds move, the "
     "series and the rival scores diverge"),
    ("MU5", 'PRODUCED_HOMED = False', 'PRODUCED_HOMED = True',
     ["G3", "G4", "G5", "G6"],
     "produced Scout Patrols support-charged: built units slow the cadence, series and "
     "rival scores diverge"),
    ("MU6", 'PRICE_EXTRA = 0', 'PRICE_EXTRA = 1', ["G3", "G4", "G5", "G6"],
     "the slot price is 10 not the recorded 9: builds shift a turn, series and rival "
     "scores diverge"),
    ("MU7", 'NEW_HOOK = True', 'NEW_HOOK = False', ["G4"],
     "the human slot is omitted from --new: units_ours stays 6 and G4 reddens"),
    ("MU8", '    return human_model(sav_path, price_extra=1)',
            '    return human_model(sav_path, price_extra=0)', ["G6"],
     "the price+1 rival drifts back to the recorded price: it scores 30 like the model, "
     "so G6's rival check reddens"),
    ("MU9", 'sav2 = soplay.play("sav", turns=LOOP_TURNS, human_model_fn=human_model)',
            'sav2 = soplay.play("sav", turns=LOOP_TURNS - 1, human_model_fn=human_model)',
            ["G7"],
     "the second determinism build runs one turn short: the digests differ, G7 reddens"),
    ("MU10", '"""sim.humanparity - rung B66', '"""sim.humanparity -  rung B66', [],
     "NO-OP: a docstring space changes nothing, so every gate stays green"),
]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    src = open(SRC, encoding="utf-8").read()
    fails, noop = [], None
    for mid, anchor, repl, want, why in MUTANTS:
        n = src.count(anchor)
        if n != 1:
            print("HARNESS ERROR %s anchor occurs %d times" % (mid, n))
            return 2
        if args.selftest:
            print("%s anchor ok" % mid)
            continue
        mod = "_b66_mut_%s" % mid
        path = os.path.join(SIM, mod + ".py")
        open(path, "w", encoding="utf-8").write(src.replace(anchor, repl, 1))
        try:
            env = dict(os.environ)
            env["B66_OUT"] = os.devnull
            res = subprocess.run([sys.executable, "-u", "-m", "sim." + mod],
                                 cwd=ROOT, env=env, timeout=900,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        finally:
            os.unlink(path)
        out = res.stdout.decode("utf-8", "replace")
        red = sorted(set(m for s, m in GATE_RE.findall(out) if s == "BAD"))
        if "Traceback" in out:
            fails.append(mid)
            print("BAD  %s crashed (traceback) - a crash is not a red gate" % mid)
            continue
        if "PASS B66" in out and not want:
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
    print("RUN PASS %d mutants, NO-OP %s" % (len(MUTANTS) - 1, noop))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

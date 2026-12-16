#!/usr/bin/env python3
"""B62 mutant harness (Tier B: every discriminating assertion names its mutant).

Each mutant applies ONE defect to the walkthrough model in-process (pins, plan
step, transcript writer, per-screen render, collect determinism) and runs the
same gates; a mutant must redden EXACTLY its declared gate set and the NO-OP
control must redden nothing.  B62_NOEVID=1 keeps a run from rewriting
evidence/b62_mutate.txt (the baseline PNG/transcript files on disk are the
artifacts written by `python3 -u -m sim.uiwalk`).

  python3 -u scripts/b62_mutate.py
Zero box, zero /proc, zero gdb.
"""
import argparse
import copy
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import uiwalk as w  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
P = w.u.load_panes()
A = w.u.load_alpha()
BASE = {
    "PANES_PIN": w.PANES_PIN, "STEPS_PIN": w.STEPS_PIN,
    "FACTION_PIN": w.FACTION_PIN, "TOGGLE_IDX_PIN": w.TOGGLE_IDX_PIN,
    "TRUNCATED_FINAL": w.TRUNCATED_FINAL,
    "TRANSCRIPT_LINES_PIN": w.TRANSCRIPT_LINES_PIN,
    "TRANSCRIPT_SHA": w.TRANSCRIPT_SHA, "SCREENS_SHA": w.SCREENS_SHA,
    "HUD_SHA": w.HUD_SHA, "PLAN": copy.deepcopy(w.PLAN),
    "transcript_text": w.transcript_text, "render_screen": w.render_screen,
    "collect": w.collect, "hud_state_lines": w.hud_state_lines,
}


def reset():
    for k, v in BASE.items():
        setattr(w, k, copy.deepcopy(v))


def gates():
    c1 = w.collect(P, A)
    c2 = w.collect(P, A)
    g = {}
    g["G0"] = w.gate_g0(P, A, c1[0])[0]
    g["G1"] = w.gate_g1(c1[0], c1[1])[0]
    g["G2"] = w.gate_g2(P, A, c1[0], c1[1])[0]
    g["G3"] = w.gate_g3(P, A, c1[0], c1[1], c1[3])[0]
    g["G4"] = w.gate_g4(P, A)[0]
    g["G5"] = w.gate_g5(P, A, c1[0], c1[1])[0]
    g["G6"] = w.gate_g6(c1, c2)[0]
    return g


def m1():
    w.TRANSCRIPT_LINES_PIN = 19


def m2():
    w.SCREENS_SHA = "f" * 64


def m3():
    w.HUD_SHA = "f" * 64


def m4():
    w.TRUNCATED_FINAL = "INGAME_HUD"


def m5():
    p = list(w.PLAN[-1])
    p[4] = "goto"
    w.PLAN[-1] = tuple(p)


def m6():
    w.PANES_PIN = 1356


def m7():
    base = BASE["transcript_text"]

    def wrap(steps, ui):
        return base(steps, ui).replace("scripted", "SCRIPTED", 1)
    w.transcript_text = wrap


def m8():
    base = BASE["render_screen"]

    def wrap(panes, alpha, ui, pid, steps):
        if pid == "RULES":
            return base(panes, alpha, ui, "TOPMENU", steps)
        return base(panes, alpha, ui, pid, steps)
    w.render_screen = wrap


def m9():
    w.FACTION_PIN = 3


def m10():
    base = BASE["collect"]
    n = [0]

    def wrap(panes, alpha):
        n[0] += 1
        ui, steps, tr, screens = base(panes, alpha)
        if n[0] >= 2:
            tr = tr + "# jitter\n"
        return ui, steps, tr, screens
    w.collect = wrap


def m11():
    pass


MUTANTS = [
    ("MU1", m1, ["G2"],
     "transcript line-count pin off by one: G2 line/format check fails"),
    ("MU2", m2, ["G3"],
     "combined per-screen sha pin mistyped: G3 combined_ok fails"),
    ("MU3", m3, ["G5"],
     "game-pane PNG sha pin mistyped: G5 sha_ok fails"),
    ("MU4", m4, ["G4"],
     "truncated walk expected final pane wrong: G4 truncated control fails"),
    ("MU5", m5, ["G1"],
     "NEWBASE OK step expects outcome goto instead of terminal: G1 walk step fails"),
    ("MU6", m6, ["G0"],
     "pinned pane corpus count 1356 vs Script.txt 1357: G0 pins fail"),
    ("MU7", m7, ["G2"],
     "transcript writer changes its header after the file was written: G2 disk==mem fails"),
    ("MU8", m8, ["G3"],
     "RULES screen renders TOPMENU bytes instead of its own pane: G3 bad screens fails"),
    ("MU9", m9, ["G1", "G5"],
     "expected faction row pin 3 vs walked row 2 (UNIV): G1 faction + G5 HUD state fail"),
    ("MU10", m10, ["G6"],
     "second collect run appends jitter to the transcript: G6 determinism fails"),
    ("MU11", m11, [],
     "NO-OP: no defect applied, every gate must stay green"),
]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv[1:])
    rows, bad = [], 0
    for mid, fn, want, why in MUTANTS:
        reset()
        fn()
        try:
            g = gates()
            red = [k for k in sorted(g) if not g[k]]
        except Exception as e:
            reset()
            print("HARNESS ERROR %s crashed: %r" % (mid, e))
            return 2
        reset()
        ok = red == want
        if not ok:
            bad += 1
        if mid == "MU11":
            rows.append("%s NO-OP %s" % ("ok" if ok else "BAD", why)
                        if ok else "BAD %s reddens %r want []  %s" % (mid, red, why))
            print(rows[-1])
        else:
            rows.append("ok   %s reddens %r   %s" % (mid, want, why) if ok
                        else "BAD %s reddens %r want %r  %s" % (mid, red, want, why))
            print(rows[-1])
        if args.selftest:
            continue
    if bad:
        rows.append("RUN FAIL %d mutants off their declared gate set" % bad)
        print(rows[-1])
    else:
        rows.append("RUN PASS %d mutants, NO-OP MU11" % (len(MUTANTS) - 1))
        print(rows[-1])
    if not args.selftest and not os.environ.get("B62_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "b62_mutate.txt"), "w") as f:
            f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

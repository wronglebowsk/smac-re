#!/usr/bin/env python3
"""B68 mutant harness (Tier B: every discriminating assertion names its mutant).

Each mutant applies ONE defect to the B68 HUD walkthrough model in-process
(pins, plan step, transcript writer, per-screen render, HUD geometry, collect
determinism) and runs the same G0-G6 gates; a mutant must redden EXACTLY its
declared gate set and the NO-OP control must redden nothing.
B68_NOEVID=1 keeps a run from rewriting evidence/b68_mutate.txt.

  python3 -u scripts/b68_mutate.py
Zero box, zero /proc, zero gdb.
"""
import argparse
import copy
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import uiwalk as w  # noqa: E402
from sim import hud as H  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
P = w.u.load_panes()
A = w.u.load_alpha()
RECTS_BASE = copy.deepcopy(w.u.HUD_BUTTON_RECTS)
BASE = {
    "PANES_PIN": w.PANES_PIN, "FACTION_PIN": w.FACTION_PIN,
    "TRUNCATED_FINAL": w.TRUNCATED_FINAL,
    "TRANSCRIPT_LINES_PIN": w.TRANSCRIPT_LINES_PIN,
    "TRANSCRIPT_SHA": w.TRANSCRIPT_SHA, "SCREENS_SHA": w.SCREENS_SHA,
    "HUD_SHA": w.HUD_SHA, "TOTAL_PLAN": copy.deepcopy(w.TOTAL_PLAN),
    "transcript_text": w.transcript_text, "render_screen": w.render_screen,
    "collect": w.collect, "TRANSCRIPT_PATH": w.TRANSCRIPT_PATH,
    "screen_path": w.screen_path, "hud_screen_path": H.hud_screen_path,
}


def reset():
    for k, v in BASE.items():
        if k == "hud_screen_path":
            H.hud_screen_path = v
        else:
            setattr(w, k, copy.deepcopy(v))
    w.u.HUD_BUTTON_RECTS.clear()
    w.u.HUD_BUTTON_RECTS.update(copy.deepcopy(RECTS_BASE))


def gates():
    """Run G0-G6 against artifacts regenerated from the (mutated) model in a
    private temp dir — never against stale checked-in evidence."""
    td = tempfile.mkdtemp(prefix="b68mut_")
    w.TRANSCRIPT_PATH = os.path.join(td, "transcript.txt")
    w.screen_path = (lambda pid: os.path.join(
        td, "ng_%02d_%s.png" % (w.NG_SCREENS.index(pid), pid)))
    H.hud_screen_path = (lambda key: os.path.join(td, "hud_%s.png" % key))
    c1 = w.collect(P, A)
    c2 = w.collect(P, A)
    ui, steps, tr, screens, huds = c1
    with open(w.TRANSCRIPT_PATH, "w", encoding="utf-8") as f:
        f.write(tr)
    for pid in w.NG_SCREENS:
        with open(w.screen_path(pid), "wb") as f:
            f.write(screens[pid])
    for k in w.HUD_KEYS:
        with open(H.hud_screen_path(k), "wb") as f:
            f.write(huds[k])
    g = {}
    g["G0"] = w.gate_g0(P, A, ui)[0]
    g["G1"] = w.gate_g1(ui, steps)[0]
    g["G2"] = w.gate_g2(P, A, ui, steps)[0]
    g["G3"] = w.gate_g3(P, A, ui, steps, huds)[0]
    g["G4"] = w.gate_g4(P, A)[0]
    g["G5"] = w.gate_g5(P, A, ui, steps, huds)[0]
    g["G6"] = w.gate_g6(c1, c2)[0]
    shutil.rmtree(td, ignore_errors=True)
    return g


def m1():
    w.TRANSCRIPT_LINES_PIN = 28


def m2():
    w.SCREENS_SHA = "f" * 64


def m3():
    w.HUD_SHA = "f" * 64


def m4():
    w.TRUNCATED_FINAL = "INGAME_HUD"


def m5():
    p = list(w.TOTAL_PLAN[16])
    p[4] = "goto"
    w.TOTAL_PLAN[16] = tuple(p)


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
        out = base(panes, alpha)
        if n[0] >= 2:
            ui, steps, tr, screens, huds = out
            tr = tr + "# jitter\n"
            return ui, steps, tr, screens, huds
        return out
    w.collect = wrap


def m11():
    p = list(w.TOTAL_PLAN[17])
    p[3] = "INGAME_HUD"
    w.TOTAL_PLAN[17] = tuple(p)


def m12():
    r = list(w.u.HUD_BUTTON_RECTS["TURN COMPLETE"])
    r[3] = 444
    w.u.HUD_BUTTON_RECTS["TURN COMPLETE"] = tuple(r)


def m13():
    pass


MUTANTS = [
    ("MU1", m1, ["G2"],
     "transcript line-count pin off by one: G2 line check fails"),
    ("MU2", m2, ["G3"],
     "combined per-screen sha pin mistyped: G3 combined_ok fails"),
    ("MU3", m3, ["G5"],
     "INGAME_HUD PNG sha pin mistyped: G5 sha_ok fails"),
    ("MU4", m4, ["G4"],
     "truncated walk expected final pane wrong: G4 truncated control fails"),
    ("MU5", m5, ["G1"],
     "NEWBASE OK step expects goto instead of terminal: G1 walk step fails"),
    ("MU6", m6, ["G0"],
     "pinned pane corpus count 1356 vs Script.txt 1357: G0 pins fail"),
    ("MU7", m7, ["G2"],
     "transcript writer changes its header: regenerated transcript sha != pinned TRANSCRIPT_SHA (G2 fails)"),
    ("MU8", m8, ["G3"],
     "RULES screen renders TOPMENU bytes: regenerated combined PNG sha != pin (G3 fails)"),
    ("MU9", m9, ["G0", "G1", "G5"],
     "expected faction row pin 3 vs walked row 2 (UNIV): G0 alpha pin + G1 faction + G5 HUD state fail"),
    ("MU10", m10, ["G6"],
     "second collect run appends jitter to the transcript: G6 determinism fails"),
    ("MU11", m11, ["G1"],
     "first HUD step (LABS) expects INGAME_HUD instead of STATUSLABS: G1 HUD sequence fails"),
    ("MU12", m12, ["G2", "G3", "G4", "G5"],
     "TURN COMPLETE rect stretched to 444: regenerated transcript/PNG sha pins fail (G2/G3), band-offset hits (G4), tc_cy 423 (G5)"),
    ("MU13", m13, [],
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
        if mid == "MU13":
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
        rows.append("RUN PASS %d mutants, NO-OP MU13" % (len(MUTANTS) - 1))
        print(rows[-1])
    if not args.selftest and not os.environ.get("B68_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "b68_mutate.txt"), "w") as f:
            f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

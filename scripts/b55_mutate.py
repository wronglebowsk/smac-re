#!/usr/bin/env python3
"""B55 mutant harness (Tier B: every discriminating assertion names its mutant).

Each mutant applies ONE defect to the model in-process (ROUTES / geometry /
alpha item source / hit-test / render) and runs the same gates; a mutant must
redden EXACTLY its declared gate set and the NO-OP control must redden nothing.
B55_NOEVID=1 keeps a run from rewriting evidence/b55_mutate.txt.

  python3 -u scripts/b55_mutate.py
Zero box, zero /proc, zero gdb.
"""
import argparse
import copy
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import uiflow as u  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
P = u.load_panes()
A = u.load_alpha()
BASE_ROUTES = copy.deepcopy(u.ROUTES)
BASE_HIT = u.hit_test
BASE_ALPHA = u.alpha_items
BASE_RENDER = u.render_shot
BASE_SHA = u.PNG_SHA
BASE_ROWH = u.ROW_H


def reset():
    u.ROUTES = copy.deepcopy(BASE_ROUTES)
    u.ROW_H = BASE_ROWH
    u.PNG_SHA = BASE_SHA
    u.hit_test = BASE_HIT
    u.alpha_items = BASE_ALPHA
    u.render_shot = BASE_RENDER


def gates():
    ui = u.fresh(P, A)
    g = {}
    g["G0"] = u.gate_g0(P, ui)[0]
    g["G1"] = u.gate_g1(ui)[0]
    g["G2"] = u.gate_g2(ui, A)[0]
    g["G3"] = u.gate_g3(ui)[0]
    g["G4"] = u.gate_g4(P, A)[0]
    g["G5"] = u.gate_g5(P, A)[0]
    g["G6"] = u.gate_g6(P, A)[0]
    return g


def m1():
    u.ROUTES["CUSTOMNAMES"]["ok"] = "NO_SUCH_PANE"


def m2():
    u.ROW_H = 18


def m3():
    def wrap(m, x, y):
        r = BASE_HIT(m, x, y)
        if r is None and m["rect"][0] <= x < m["rect"][2] \
                and m["rect"][1] <= y < m["rect"][3]:
            return ("item", 0)
        return r
    u.hit_test = wrap


def m4():
    def wrap(alpha, pid):
        rows = BASE_ALPHA(alpha, pid)
        if pid == "FACTION" and rows:
            rows = [rows[1], rows[0]] + rows[2:]
        return rows
    u.alpha_items = wrap


def m5():
    u.ROUTES["USERULES"]["items"] = ["RULES", "FACTION", "FACTION"]


def m6():
    u.ROUTES["TOPMENU"]["items"][2] = "MAPMENU"


def m7():
    u.ROUTES["MAPMENU"]["items"] = u.ROUTES["MAPMENU"]["items"][:4]


def m8():
    u.ROUTES["DIFFICULTY"]["items"] = ["MAPMENU"] * 6


def m9():
    u.ROUTES["RULES"]["cancel"] = "TOPMENU"


def m10():
    u.ROUTES["TOPMENU"]["items"][1] = "MAPMENU"


def m11():
    u.PNG_SHA = "0" * 64


def m12():
    n = [0]

    def wrap(panes, alpha, walk_ui):
        b = BASE_RENDER(panes, alpha, walk_ui)
        n[0] += 1
        return b if n[0] % 2 else b + b"\x00"
    u.render_shot = wrap


def m13():
    pass


MUTANTS = [
    ("MU1", m1, ["G0", "G3"],
     "CUSTOMNAMES ok route names a pane absent from corpus and terminals: G0 bad_targets + G3 target validation"),
    ("MU2", m2, ["G1"],
     "row pitch 18 (console-bar spacing) instead of the recorded 20: G1 layout pin fails"),
    ("MU3", m3, ["G1", "G5"],
     "hit-test falls back to item row 0 inside the pane rect: header/caption clicks stop being NO-OPs"),
    ("MU4", m4, ["G2"],
     "FACTION listbox rows swapped vs alpha #FACTIONS order: G2 alpha parity fails"),
    ("MU5", m5, ["G2", "G4", "G5", "G6"],
     "USERULES item 2 (Customize Rules) routed to FACTION, item 0 to RULES: G2 mapping + walk + S1 fail (G6 trace changes)"),
    ("MU6", m6, ["G3", "G5"],
     "TOPMENU SCENARIO routed to rival MAPMENU (B46's false edge): G3 rival + S4 scenario fail"),
    ("MU7", m7, ["G3", "G5"],
     "MAPMENU drops the 5th item route (LOAD MAP FILE): G3 items_len + S4 loadmap fail"),
    ("MU8", m8, ["G2", "G4", "G5", "G6"],
     "DIFFICULTY items routed back to MAPMENU: G2 edge, coordinate walk (G4), setup branches (G5) and trace render (G6) fail"),
    ("MU9", m9, ["G5"],
     "Escape from RULES goes to TOPMENU instead of USERULES: G5 S1 escape check fails"),
    ("MU10", m10, ["G5"],
     "QUICK START routed to MAPMENU instead of the live-recorded PLANETFALL bypass: G5 S3 fails"),
    ("MU11", m11, ["G6"],
     "pinned PNG sha256 mistyped: G6 sha_ok fails"),
    ("MU12", m12, ["G6"],
     "render returns two different byte strings: G6 deterministic fails"),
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
        except Exception as e:          # a harness crash is a failed mutant
            reset()
            print("HARNESS ERROR %s crashed: %r" % (mid, e))
            return 2
        reset()
        ok = red == want
        if not ok:
            bad += 1
        if mid == "MU13":
            rows.append("%s %s %s" % ("ok" if ok else "BAD", "NO-OP", why)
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
    if not args.selftest and not os.environ.get("B55_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "b55_mutate.txt"), "w") as f:
            f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

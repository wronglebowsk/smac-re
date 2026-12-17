#!/usr/bin/env python3
"""B78 mutant harness (Tier B: every gate names its killer, plus a NO-OP).

Each mutant applies ONE defect to the B78 click-to-order session in-process
(chip-table pin, setup click action, scripted turn sequence, action->plan
dispatch, HUD redraw state, second-run determinism, chip refusal) and runs the
same G0-G6 gates; a mutant must redden EXACTLY its declared gate set and the
NO-OP control must redden nothing. No evidence files are rewritten.

  python3 -u scripts/b78_mutate.py
Zero box, zero /proc, zero gdb.
"""
import argparse
import copy
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import hud as H  # noqa: E402
from sim import session as S  # noqa: E402
from sim import uiflow as u  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
P = u.load_panes()
A = u.load_alpha()
BASE = {
    "CHIP_SHA": S.CHIP_SHA,
    "SCRIPT": copy.deepcopy(S.SCRIPT),
    "click": S.click,
    "dispatch": S.dispatch,
    "run_session": S.run_session,
    "render": H.render_hud_screen,
}


def reset():
    S.CHIP_SHA = BASE["CHIP_SHA"]
    S.SCRIPT = copy.deepcopy(BASE["SCRIPT"])
    S.click = BASE["click"]
    S.dispatch = BASE["dispatch"]
    S.run_session = BASE["run_session"]
    H.render_hud_screen = BASE["render"]


def gates():
    g, rows, digest, c1 = S.evaluate(P, A)
    return {k: o for k, o in g}


def m1():
    S.CHIP_SHA = "0" * 16


def m2():
    base = BASE["click"]

    def wrap(ui, pane, kind, ident):
        r = base(ui, pane, kind, ident)
        if pane == "TOPMENU" and kind == "item":
            r = dict(r, action="GOTO:WRONG")
        return r
    S.click = wrap


def m3():
    scr = copy.deepcopy(S.SCRIPT)
    scr[0] = [x for x in scr[0]
              if not (x[0] in ("INGAME_HUD", "STATUSLABS")
                      and x[1] in ("button", "cancel")
                      and x[2] in ("LABS", None))]
    S.SCRIPT = scr


def m4():
    base = BASE["dispatch"]

    def wrap(action, ui_turn, base_i=None):
        e = base(action, ui_turn, base_i)
        if e is not None and e["kind"] == "build":
            e = dict(e, turn=ui_turn)
        return e
    S.dispatch = wrap


def m5():
    base = BASE["render"]

    def wrap(panes, alpha, ui, key):
        saved = ui.hud.get("energy")
        ui.hud["energy"] = u.HUD_ENERGY
        try:
            return base(panes, alpha, ui, key)
        finally:
            ui.hud["energy"] = saved
    H.render_hud_screen = wrap


def m6():
    base = BASE["run_session"]
    n = [0]

    def wrap(panes, alpha):
        n[0] += 1
        out = base(panes, alpha)
        if n[0] >= 2:
            tr = out["transcript"] + "# jitter\n"
            out = dict(out, transcript=tr,
                       transcript_sha16=S.sha16_bytes(tr.encode()))
        return out
    S.run_session = wrap


def m7():
    base = BASE["click"]

    def wrap(ui, pane, kind, ident):
        if kind == "chip":
            c = S.CHIPS[ident]
            return {"ok": True, "pane": "INGAME_HUD", "x": 0, "y": 0,
                    "region": "SESSION/chip:%d" % ident, "label": c["name"],
                    "action": c["action"], "status": "OK", "out": "CMD"}
        return base(ui, pane, kind, ident)
    S.click = wrap


def m8():
    pass


MUTANTS = [
    ("MU1", m1, ["G0"], "chip-table sha pin zeroed: G0 chip_sha fails"),
    ("MU2", m2, ["G1"], "TOPMENU setup click action GOTO:WRONG: G1 action sequence fails"),
    ("MU3", m3, ["G2"], "turn-1 LABS/cancel pair dropped from SCRIPT: G2 step/region/action sequence fails"),
    ("MU4", m4, ["G3"], "build entry turn ui_turn (off-by-one): G3 entries pin fails"),
    ("MU5", m5, ["G4"], "HUD redraw forced to base energy 11: G4 png pins + changed-energy control fail"),
    ("MU6", m6, ["G5"], "second run transcript jitter: G5 determinism fails"),
    ("MU7", m7, ["G6"], "chip click not refused off the HUD: G6 chip_refused fails"),
    ("MU8", m8, [], "NO-OP: no defect applied, every gate must stay green"),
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
            red = sorted(k for k in g if not g[k])
        except Exception as e:
            reset()
            print("HARNESS ERROR %s crashed: %r" % (mid, e))
            return 2
        reset()
        ok = red == sorted(want)
        if not ok:
            bad += 1
        if mid == "MU8":
            rows.append("ok NO-OP %s" % why if ok
                        else "BAD %s reddens %r want []  %s" % (mid, red, why))
        else:
            rows.append("ok   %s reddens %r   %s" % (mid, want, why) if ok
                        else "BAD %s reddens %r want %r  %s"
                        % (mid, red, want, why))
        print(rows[-1])
    if bad:
        rows.append("RUN FAIL %d mutants off their declared gate set" % bad)
        print(rows[-1])
    else:
        rows.append("RUN PASS %d mutants, NO-OP MU8" % (len(MUTANTS) - 1))
        print(rows[-1])
    if not args.selftest and not os.environ.get("B78_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "b78_mutate.txt"), "w") as f:
            f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

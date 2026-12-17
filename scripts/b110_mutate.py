#!/usr/bin/env python3
"""B110 mutant harness (Tier B: one named killer per gate, plus a NO-OP).

Each mutant applies ONE defect in-process to the B110 map-screen instrument
(a corrupted input pin, tile (63,63) hidden from the draw, the overlay
precedence reversed, a selection highlight drawn, a salted digest, a dropped
text-digest row, the map pane bottom moved) and runs the same G0-G4 gates; a
mutant must redden EXACTLY its declared gate set and the NO-OP control must
redden nothing. Evidence files are not rewritten.

  python3 -u scripts/b110_mutate.py
Zero box, zero /proc, zero gdb.
"""
import argparse
import copy
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import basescreencore as BC  # noqa: E402
from sim import mapscreen as B  # noqa: E402
from sim import mapscreencore as MC  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
BASE = {
    "PINS": copy.deepcopy(B.PINS),
    "live_state": MC.live_state,
    "build_model": MC.build_model,
    "digest_of": MC.digest_of,
    "render_png": B.render_png,
    "text_lines": MC.text_lines,
    "pane_rect": MC.pane_rect,
    "HUD_BOTTOM_Y": MC.HUD_BOTTOM_Y,
    "MAP_PANE_RECT": MC.MAP_PANE_RECT,
    "PRECEDENCE": MC.PRECEDENCE,
    "REVERSED": MC.REVERSED,
    "occupancy": MC.occupancy,
}


def reset():
    B.PINS.clear()
    B.PINS.update(copy.deepcopy(BASE["PINS"]))
    MC.live_state = BASE["live_state"]
    MC.build_model = BASE["build_model"]
    MC.digest_of = BASE["digest_of"]
    B.render_png = BASE["render_png"]
    MC.text_lines = BASE["text_lines"]
    MC.pane_rect = BASE["pane_rect"]
    MC.HUD_BOTTOM_Y = BASE["HUD_BOTTOM_Y"]
    MC.MAP_PANE_RECT = BASE["MAP_PANE_RECT"]
    MC.PRECEDENCE = BASE["PRECEDENCE"]
    MC.REVERSED = BASE["REVERSED"]
    MC.occupancy = BASE["occupancy"]


def gates():
    g, rows, digest, png, lines = B.evaluate()
    return {k: o for k, o in g}


def m1():
    B.PINS["icons"] = "0" * 16


def m2():
    orig = BASE["render_png"]

    def wrap(model, selected=None, hide_tile=None):
        if hide_tile is None:
            hide_tile = (63, 63)
        return orig(model, selected, hide_tile)
    B.render_png = wrap


def m3():
    orig = BASE["build_model"]

    def wrap(world=None, alpha=None, panes=None, prec=None):
        return orig(world, alpha, panes, MC.REVERSED)
    MC.build_model = wrap


def m4():
    orig = BASE["render_png"]

    def wrap(model, selected=None, hide_tile=None):
        data, img = orig(model, selected, hide_tile)
        if selected is not None:
            from PIL import ImageDraw
            d = ImageDraw.Draw(img)
            gx, gy, _x1, _y1 = model["grid_rect"]
            s = model["scale"]
            x, y = selected
            d.rectangle([gx + x * s, gy + y * s,
                         gx + (x + 1) * s - 1, gy + (y + 1) * s - 1],
                        fill=MC.HIGHLIGHT_RGB)
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            return buf.getvalue(), img
        return data, img
    B.render_png = wrap


def m5():
    orig = BASE["digest_of"]

    def wrap(model):
        d, blob = orig(model)
        return BC.sha16_bytes((d + "salt").encode()), blob
    MC.digest_of = wrap


def m6():
    orig = BASE["text_lines"]

    def wrap(model):
        return orig(model)[:-1]
    MC.text_lines = wrap


def m7():
    MC.HUD_BOTTOM_Y = 540


def m8():
    pass


def m9():
    def buggy(world):
        bases_at = {}
        for b in world.bases:
            k = (b["x"], b["y"])
            if k not in bases_at or b["i"] < bases_at[k][0]:
                bases_at[k] = (b["owner"], b["owner"])
        units_at = {}
        for un in world.units:
            k = (un["x"], un["y"])
            if k not in units_at or un["i"] < units_at[k][0]:
                units_at[k] = (un["owner"], un["owner"])
        return bases_at, units_at
    MC.occupancy = buggy


MUTANTS = [
    ("MU1", m1, ["G0"], "PINS icons pin corrupted: G0 pin check fails"),
    ("MU2", m2, ["G1", "G4"],
     "tile (63,63) hidden from the draw: G1 coverage/centre pixel, G4 PNG pin fail"),
    ("MU3", m3, ["G2", "G4"],
     "overlay precedence reversed (terrain wins): G2 order/probes, G4 digest/pin fail"),
    ("MU4", m4, ["G3"],
     "selection highlight drawn for a selected tile: G3 selected render differs"),
    ("MU5", m5, ["G4"],
     "digest salted: G4 digest pin/hash check fails"),
    ("MU6", m6, ["G4"],
     "text digest row dropped: G4 text lines/sha fail"),
    ("MU7", m7, ["G0", "G1", "G4"],
     "map pane bottom moved (HUD_BOTTOM_Y 540): G0 rect, G1 rect match, G4 digest fail"),
    ("MU8", m8, [], "NO-OP: no defect applied, every gate must stay green"),
    ("MU9", m9, ["G2"],
     "occupancy reverts to the owner-vs-index bug: G2 owner-selection probe fails"),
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
    if not args.selftest and not os.environ.get("B110_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "b110_mutate.txt"), "w") as fh:
            fh.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

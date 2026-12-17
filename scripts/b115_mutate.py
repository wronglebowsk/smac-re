#!/usr/bin/env python3
"""B115 mutant harness (Tier B: one named killer per gate, plus a NO-OP).

Each mutant applies ONE defect in-process to the B115 screen-walk instrument
(a corrupted input pin, live_state built per screen, the canonical screen order
swapped, back re-rendering a depth-salted frame, the PNG strip image shifted, a
dropped text-digest line, the artifact schema dropped) and runs the same G0-G5
gates; a mutant must redden EXACTLY its declared gate set and the NO-OP control
must redden nothing.  Evidence files are not rewritten.

  python3 -u scripts/b115_mutate.py
Zero box, zero /proc, zero gdb.
"""
import argparse
import copy
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import screens as B  # noqa: E402
from sim import screenscore as SC  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
BASE = {
    "PINS": copy.deepcopy(B.PINS),
    "live_state": SC.live_state,
    "SCREEN_ORDER": SC.SCREEN_ORDER,
    "build_strip": SC.build_strip,
    "build_artifact": SC.build_artifact,
    "text_lines": SC.text_lines,
    "back": SC.ScreenStack.back,
}


def reset():
    B.PINS.clear()
    B.PINS.update(copy.deepcopy(BASE["PINS"]))
    SC.live_state = BASE["live_state"]
    SC.SCREEN_ORDER = BASE["SCREEN_ORDER"]
    SC.build_strip = BASE["build_strip"]
    SC.build_artifact = BASE["build_artifact"]
    SC.text_lines = BASE["text_lines"]
    SC.ScreenStack.back = BASE["back"]


def gates():
    g, rows, digest, png, lines, blob = B.evaluate()
    return {k: o for k, o in g}


def m1():
    B.PINS["icons"] = "0" * 16


def m2():
    orig = BASE["live_state"]

    def twice():
        orig()
        return orig()
    SC.live_state = twice


def m3():
    SC.SCREEN_ORDER = ("base", "map", "report")


def m4():
    orig = BASE["back"]

    def bad(self):
        ok = orig(self)
        if ok:
            cur = self.current()
            f = copy.deepcopy(self.frames[cur])
            f["frame_digest_salt"] = "d"
            self.frames[cur] = f
        return ok
    SC.ScreenStack.back = bad


def m5():
    orig = BASE["build_strip"]

    def wrap(stack):
        png, img = orig(stack)
        bad = img.copy()
        bad.paste(img.crop((0, 0, 2399, 600)), (1, 0))
        return png, bad
    SC.build_strip = wrap


def m6():
    orig = BASE["text_lines"]

    def wrap(records, art):
        return orig(records, art)[:-1]
    SC.text_lines = wrap


def m7():
    orig = BASE["build_artifact"]

    def wrap(frames, strip_png):
        art, _blob, _dg = orig(frames, strip_png)
        art.pop("schema", None)
        blob2 = B.json.dumps(art, sort_keys=True, separators=(",", ":"))
        return art, blob2, SC.sha16_bytes(blob2.encode("utf-8"))
    SC.build_artifact = wrap


def m8():
    pass


MUTANTS = [
    ("MU1", m1, ["G0"], "PINS icons pin corrupted: G0 pin check fails"),
    ("MU2", m2, ["G1"],
     "live_state called twice per stack build: G1 one-shared-state call count fails"),
    ("MU3", m3, ["G2", "G4", "G5"],
     "canonical order swapped (map before report): G2 walk order, G4 strip, G5 order fail"),
    ("MU4", m4, ["G3"],
     "back re-renders a depth-salted frame: G3 back != first-visit frame"),
    ("MU5", m5, ["G4"],
     "PNG strip image shifted one pixel: G4 strip columns != frames"),
    ("MU6", m6, ["G4"], "text digest last line dropped: G4 text line count fails"),
    ("MU7", m7, ["G5"], "artifact schema dropped: G5 schema shape fails"),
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
    if not args.selftest and not os.environ.get("B115_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "b115_mutate.txt"), "w") as fh:
            fh.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

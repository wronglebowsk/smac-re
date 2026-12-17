#!/usr/bin/env python3
"""B122 mutant harness (Tier B: one named killer per gate, plus a NO-OP).

Each mutant applies ONE defect in-process to the B122 input-walk instrument (a
corrupted pin, an extra bogus region in the rendered geometry, a swapped Back
route target, back re-rendering a salted frame, rejection weakened, a NONE
click advancing the stack, the PNG strip image shifted, the artifact schema
dropped) and runs the same G0-G6 gates; a mutant must redden EXACTLY its
declared gate set and the NO-OP control must redden nothing.  Evidence files
are not rewritten.

  python3 -u scripts/b122_mutate.py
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
from sim import uiwalk2 as W  # noqa: E402
from sim import uiwalk2core as UW  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
BASE = {
    "PINS": copy.deepcopy(W.PINS),
    "ROUTES": copy.deepcopy(UW.ROUTES),
    "build_regions": UW.build_regions,
    "resolve": UW.resolve,
    "dispatch": UW.Dispatcher.dispatch,
    "back": SC.ScreenStack.back,
    "build_strip": UW.build_strip,
    "build_artifact": UW.build_artifact,
}


def reset():
    W.PINS.clear()
    W.PINS.update(copy.deepcopy(BASE["PINS"]))
    UW.ROUTES = copy.deepcopy(BASE["ROUTES"])
    UW.build_regions = BASE["build_regions"]
    UW.resolve = BASE["resolve"]
    UW.Dispatcher.dispatch = BASE["dispatch"]
    SC.ScreenStack.back = BASE["back"]
    UW.build_strip = BASE["build_strip"]
    UW.build_artifact = BASE["build_artifact"]


def gates():
    g, rows, digest, png, lines, blob = W.evaluate()
    return {k: o for k, o in g}


def m1():
    W.PINS["icons"] = "0" * 16


def m2():
    orig = BASE["build_regions"]

    def wrap(screen, model):
        regs = orig(screen, model)
        if screen == "base":
            regs.append({"name": "base/gap:probe", "label": "probe",
                         "kind": "gap", "ident": "probe",
                         "rect": (20, 20, 30, 30), "action": "NONE"})
        return regs
    UW.build_regions = wrap


def m3():
    UW.ROUTES["base"]["cancel"] = "map"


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
    orig = BASE["resolve"]

    def wrap(regions, x, y):
        r = orig(regions, x, y)
        if r["status"] == "REJECT":
            return {"status": "OK", "region": "?", "label": "?",
                    "kind": "?", "ident": None, "rect": [0, 0, 1, 1],
                    "action": "NONE"}
        return r
    UW.resolve = wrap


def m6():
    orig = BASE["dispatch"]

    def wrap(self, x, y):
        ev = orig(self, x, y)
        if ev["status"] == "OK" and ev["action"] == "NONE":
            self.stack.enter()
            ev["out"] = "goto"
            ev["ok"] = True
            ev["stack_after"] = self.state()
        return ev
    UW.Dispatcher.dispatch = wrap


def m7():
    orig = BASE["build_strip"]

    def wrap(recs):
        png, img = orig(recs)
        bad = img.copy()
        bad.paste(img.crop((0, 0, 2399, 600)), (1, 0))
        return png, bad
    UW.build_strip = wrap


def m8():
    orig = BASE["build_artifact"]

    def wrap(recs, strip_png):
        art, _blob, _dg = orig(recs, strip_png)
        art.pop("schema", None)
        blob2 = B.json.dumps(art, sort_keys=True, separators=(",", ":"))
        return art, blob2, UW.sha16_bytes(blob2.encode("utf-8"))
    UW.build_artifact = wrap


def m9():
    pass


MUTANTS = [
    ("MU1", m1, ["G0"], "PINS icons pin corrupted: G0 pin check fails"),
    ("MU2", m2, ["G1"],
     "extra bogus base region: G1 counts + table sha fail"),
    ("MU3", m3, ["G1", "G2", "G3", "G4", "G5", "G6"],
     "base Back route target swapped to map: table sha, walk, frames, cross-control, strip, artifact red"),
    ("MU4", m4, ["G3"],
     "back re-renders a depth-salted frame: G3 back != step frame"),
    ("MU5", m5, ["G4"],
     "rejection weakened to OK: G4 off-pane/gap rejects fail"),
    ("MU6", m6, ["G4"],
     "NONE-action click advances the stack: G4 non-navigation fails"),
    ("MU7", m7, ["G5"], "PNG strip image shifted one pixel: G5 columns fail"),
    ("MU8", m8, ["G6"], "artifact schema dropped: G6 schema shape fails"),
    ("MU9", m9, [], "NO-OP: no defect applied, every gate must stay green"),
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
        if mid == "MU9":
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
        rows.append("RUN PASS %d mutants, NO-OP MU9" % (len(MUTANTS) - 1))
        print(rows[-1])
    if not args.selftest and not os.environ.get("B122_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "b122_mutate.txt"), "w") as fh:
            fh.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

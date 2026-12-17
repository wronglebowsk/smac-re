#!/usr/bin/env python3
"""B99 mutant harness (Tier B: one named killer per gate, plus a NO-OP).

Each mutant applies ONE defect in-process to the B99 unit-screen instrument
(a corrupted input pin, the live unit swapped to the rival unit 1, the
Script.txt UNITSELECT caption placeholders left unsubstituted, the owner unit
sheet rows reversed, a salted digest, the layout MENU constant corrupted) and
runs the same G0-G5 gates; a mutant must redden EXACTLY its declared gate set
and the NO-OP control must redden nothing. No evidence files are rewritten.

  python3 -u scripts/b99_mutate.py
Zero box, zero /proc, zero gdb.
"""
import argparse
import copy
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import basescreencore as BC  # noqa: E402
from sim import unitscreen as B  # noqa: E402
from sim import unitscreencore as UC  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
BASE = {
    "PINS": copy.deepcopy(B.PINS),
    "live_state": UC.live_state,
    "subst_caption": UC.subst_caption,
    "sheet_rows": UC.sheet_rows,
    "digest_of": UC.digest_of,
    "stat_value": UC.stat_value,
    "sha16_bytes": UC.sha16_bytes,
    "bc_sha16_bytes": BC.sha16_bytes,
    "MENU": list(BC.MENU),
    "TABS": list(BC.TABS),
    "STAT_RECTS": list(BC.STAT_RECTS),
}


def reset():
    B.PINS.clear()
    B.PINS.update(copy.deepcopy(BASE["PINS"]))
    UC.live_state = BASE["live_state"]
    UC.subst_caption = BASE["subst_caption"]
    UC.sheet_rows = BASE["sheet_rows"]
    UC.digest_of = BASE["digest_of"]
    UC.stat_value = BASE["stat_value"]
    UC.sha16_bytes = BASE["sha16_bytes"]
    BC.sha16_bytes = BASE["bc_sha16_bytes"]
    BC.MENU[:] = BASE["MENU"]
    BC.TABS[:] = BASE["TABS"]
    BC.STAT_RECTS[:] = BASE["STAT_RECTS"]


def gates():
    g, rows, digest, png, lines = B.evaluate()
    return {k: o for k, o in g}


def m1():
    B.PINS["icons"] = "0" * 16


def m2():
    orig = BASE["live_state"]

    def wrap(*a, **kw):
        world, res = orig(*a, **kw)
        world.units = world.units[1:] + world.units[:1]
        return world, res
    UC.live_state = wrap


def m3():
    UC.subst_caption = lambda cap, view: cap


def m4():
    orig = BASE["sheet_rows"]

    def wrap(sheet):
        return list(reversed(orig(sheet)))
    UC.sheet_rows = wrap


def m5():
    orig = BASE["digest_of"]

    def wrap(model):
        d, blob = orig(model)
        return BC.sha16_bytes((d + "salt").encode()), blob
    UC.digest_of = wrap


def m6():
    pass


def m7():
    BC.MENU[0] = ("WRONG", BC.MENU[0][1])


def m8():
    BC.TABS[0] = ("WRONG", BC.TABS[0][1])


def m9():
    UC.stat_value = lambda lab, b0: "9"


MUTANTS = [
    ("MU1", m1, ["G0"], "PINS icons pin corrupted: G0 pin check fails"),
    ("MU2", m2, ["G1", "G2", "G3", "G4", "G5"],
     "live unit swapped to rival unit 1: G1 fields/sheet, G2 caption, G3 content, G4/G5 pins fail"),
    ("MU3", m3, ["G2", "G3", "G4", "G5"],
     "UNITSELECT caption placeholders left unsubstituted: G2 caption, G3 caption, G4/G5 pins fail"),
    ("MU4", m4, ["G3", "G4", "G5"],
     "owner unit sheet rows reversed: G3 rows, G4/G5 pins fail"),
    ("MU5", m5, ["G4", "G5"],
     "digest salted: G4 digest pin/hash check, G5 digest pin fail"),
    ("MU6", m6, [], "NO-OP: no defect applied, every gate must stay green"),
    ("MU7", m7, ["G3", "G4", "G5"],
     "layout MENU constant corrupted: G3 pin, G4/G5 pins fail"),
    ("MU8", m8, ["G3", "G4", "G5"],
     "layout TABS constant corrupted: G3 tabs pin, G4/G5 pins fail"),
    ("MU9", m9, ["G3", "G4", "G5"],
     "stat_value forced to constant 9: G3 stats pin, G4/G5 pins fail"),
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
        if mid == "MU6":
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
        rows.append("RUN PASS %d mutants, NO-OP MU6" % (len(MUTANTS) - 1))
        print(rows[-1])
    if not args.selftest and not os.environ.get("B99_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "b99_mutate.txt"), "w") as f:
            f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

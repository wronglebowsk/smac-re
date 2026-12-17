#!/usr/bin/env python3
"""B105 mutant harness (Tier B: one named killer per gate, plus a NO-OP).

Each mutant applies ONE defect in-process to the B105 city/report-screen
instrument (a corrupted input pin, the live owner swapped to faction 2, the
report caption header left unsubstituted, the list row text stripped of its
production field, the row productions blanked in owner_rows, a salted digest,
the layout MENU/TABS constants corrupted, stat_value forced) and runs the same
G0-G5 gates; a mutant must redden EXACTLY its declared gate set and the NO-OP
control must redden nothing. No evidence files are rewritten.

  python3 -u scripts/b105_mutate.py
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
from sim import reportscreen as B  # noqa: E402
from sim import reportscreencore as RC  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
BASE = {
    "PINS": copy.deepcopy(B.PINS),
    "EXPECT_MENU": B.EXPECT_MENU,
    "EXPECT_TABS": B.EXPECT_TABS,
    "EXPECT_CAPTION": B.EXPECT_CAPTION,
    "EXPECT_ROW": list(B.EXPECT_ROW),
    "EXPECT_PANEL": list(B.EXPECT_PANEL),
    "live_state": RC.live_state,
    "caption_for": RC.caption_for,
    "row_text": RC.row_text,
    "owner_rows": RC.owner_rows,
    "digest_of": RC.digest_of,
    "stat_value": RC.stat_value,
    "sha16_bytes": RC.sha16_bytes,
    "bc_sha16_bytes": BC.sha16_bytes,
    "MENU": list(BC.MENU),
    "TABS": list(BC.TABS),
    "STAT_RECTS": list(BC.STAT_RECTS),
}


def reset():
    B.PINS.clear()
    B.PINS.update(copy.deepcopy(BASE["PINS"]))
    B.EXPECT_MENU = BASE["EXPECT_MENU"]
    B.EXPECT_TABS = BASE["EXPECT_TABS"]
    B.EXPECT_CAPTION = BASE["EXPECT_CAPTION"]
    B.EXPECT_ROW = list(BASE["EXPECT_ROW"])
    B.EXPECT_PANEL = list(BASE["EXPECT_PANEL"])
    RC.live_state = BASE["live_state"]
    RC.caption_for = BASE["caption_for"]
    RC.row_text = BASE["row_text"]
    RC.owner_rows = BASE["owner_rows"]
    RC.digest_of = BASE["digest_of"]
    RC.stat_value = BASE["stat_value"]
    RC.sha16_bytes = BASE["sha16_bytes"]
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
        world.sv.own_player = RC.ALT_OWNER
        return world, res
    RC.live_state = wrap


def m3():
    RC.caption_for = lambda alpha, owner, n: "City Report $FACTION - $N"


def m4():
    orig = BASE["row_text"]

    def wrap(r):
        return "%s size %d" % (r["name"].upper(), r["size"])
    RC.row_text = wrap


def m5():
    orig = BASE["digest_of"]

    def wrap(model):
        d, blob = orig(model)
        return BC.sha16_bytes((d + "salt").encode()), blob
    RC.digest_of = wrap


def m6():
    pass


def m7():
    BC.MENU[0] = ("WRONG", BC.MENU[0][1])


def m8():
    BC.TABS[0] = ("WRONG", BC.TABS[0][1])


def m9():
    RC.stat_value = lambda lab, b0: "9"


def m10():
    orig = BASE["owner_rows"]

    def wrap(world, alpha, owner):
        out = orig(world, alpha, owner)
        for r in out:
            r["production"] = ""
        return out
    RC.owner_rows = wrap


MUTANTS = [
    ("MU1", m1, ["G0"], "PINS icons pin corrupted: G0 pin check fails"),
    ("MU2", m2, ["G1", "G2", "G3", "G4", "G5"],
     "live owner swapped to faction 2 (4 bases): G1 list/parity, G2 caption/rect, G3 rows, G4/G5 pins fail"),
    ("MU3", m3, ["G2", "G3", "G4", "G5"],
     "report caption header left unsubstituted: G2 caption, G3 pane caption, G4/G5 pins fail"),
    ("MU4", m4, ["G3", "G4", "G5"],
     "list row text stripped of its production field: G3 rows, G4/G5 pins fail"),
    ("MU5", m5, ["G4", "G5"],
     "digest salted: G4 digest pin/hash check, G5 digest pin fail"),
    ("MU6", m6, [], "NO-OP: no defect applied, every gate must stay green"),
    ("MU7", m7, ["G3", "G4", "G5"],
     "layout MENU constant corrupted: G3 pin, G4/G5 pins fail"),
    ("MU8", m8, ["G3", "G4", "G5"],
     "layout TABS constant corrupted: G3 tabs pin, G4/G5 pins fail"),
    ("MU9", m9, ["G3", "G4", "G5"],
     "stat_value forced to constant 9: G3 stats pin, G4/G5 pins fail"),
    ("MU10", m10, ["G1", "G3", "G4", "G5"],
     "row productions blanked in owner_rows: G1 production parity, G3 rows/panel, G4/G5 pins fail"),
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
    if not args.selftest and not os.environ.get("B105_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "b105_mutate.txt"), "w") as fh:
            fh.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

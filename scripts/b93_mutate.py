#!/usr/bin/env python3
"""B93 mutant harness (Tier B: one named killer per gate, plus a NO-OP).

Each mutant applies ONE defect in-process to the B93 base-screen instrument
(a corrupted input pin, the live base swapped to base 1, an unsubstituted
Script.txt caption, reversed parsed facility labels, a salted digest) and runs
the same G0-G5 gates; a mutant must redden EXACTLY its declared gate set and
the NO-OP control must redden nothing. No evidence files are rewritten.

  python3 -u scripts/b93_mutate.py
Zero box, zero /proc, zero gdb.
"""
import argparse
import copy
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import basescreen as B  # noqa: E402
from sim import basescreencore as BC  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
BASE = {
    "PINS": copy.deepcopy(B.PINS),
    "live_state": BC.live_state,
    "pane_geometry": BC.pane_geometry,
    "facility_labels": BC.facility_labels,
    "digest_of": BC.digest_of,
}


def reset():
    B.PINS.clear()
    B.PINS.update(copy.deepcopy(BASE["PINS"]))
    BC.live_state = BASE["live_state"]
    BC.pane_geometry = BASE["pane_geometry"]
    BC.facility_labels = BASE["facility_labels"]
    BC.digest_of = BASE["digest_of"]


def gates():
    g, rows, digest, png, lines = B.evaluate()
    return {k: o for k, o in g}


def m1():
    B.PINS["icons"] = "0" * 16


def m2():
    orig = BASE["live_state"]

    def wrap(*a, **kw):
        world, res = orig(*a, **kw)
        world.bases = world.bases[1:] + world.bases[:1]
        return world, res
    BC.live_state = wrap


def m3():
    orig = BASE["pane_geometry"]

    def wrap(pane, base_name, rows, origin=BC.QUEUE_ORIGIN):
        return orig(pane, "$BASENAME0", rows, origin)
    BC.pane_geometry = wrap


def m4():
    orig = BASE["facility_labels"]

    def wrap(alpha, ids):
        return list(reversed(orig(alpha, ids)))
    BC.facility_labels = wrap


def m5():
    orig = BASE["digest_of"]

    def wrap(model):
        d, blob = orig(model)
        return BC.sha16_bytes((d + "salt").encode()), blob
    BC.digest_of = wrap


def m6():
    pass


def m7():
    BC.MENU[0] = ("WRONG", BC.MENU[0][1])


MUTANTS = [
    ("MU1", m1, ["G0"], "PINS icons pin corrupted: G0 pin check fails"),
    ("MU2", m2, ["G1", "G2", "G3", "G4", "G5"],
     "live base swapped to base 1: G1 fields, G2 caption, G3 name/facilities, G4/G5 pins fail"),
    ("MU3", m3, ["G2", "G3", "G4", "G5"],
     "PRODQUEUE $BASENAME0 caption left unsubstituted: G2 caption, G3 name, G4/G5 pins fail"),
    ("MU4", m4, ["G1", "G3", "G4", "G5"],
     "parsed facility labels reversed: G1 labels, G3 facpanel, G4/G5 pins fail"),
    ("MU5", m5, ["G4", "G5"],
     "digest salted: G4 digest pin/hash check, G5 digest pin fail"),
    ("MU6", m6, [], "NO-OP: no defect applied, every gate must stay green"),
    ("MU7", m7, ["G3", "G4", "G5"],
     "layout MENU constant corrupted: G3 pin, G4/G5 pins fail"),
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
    if not args.selftest and not os.environ.get("B93_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "b93_mutate.txt"), "w") as f:
            f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

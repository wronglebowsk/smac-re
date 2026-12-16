#!/usr/bin/env python3
"""B74 mutant harness (Tier B: every discriminating assertion names its mutant).

Each mutant applies ONE defect to the B74 click-dispatch model in-process
(region-count pin, path-name pin, action-code derivation, off-pane reason
classification, region rect geometry, collect determinism) and runs the same
G0-G5 gates; a mutant must redden EXACTLY its declared gate set and the
NO-OP control must redden nothing. No evidence files are rewritten.

  python3 -u scripts/b74_mutate.py
Zero box, zero /proc, zero gdb.
"""
import argparse
import copy
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import uiinput as I  # noqa: E402
from sim import uiflow as u  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
P = u.load_panes()
A = u.load_alpha()
BASE = {
    "REGION_COUNTS": copy.deepcopy(I.REGION_COUNTS),
    "PATH_NAMES": list(I.PATH_NAMES),
    "action_code": I.action_code,
    "resolve": I.resolve,
    "region_table": I.region_table,
    "collect": I.collect,
}


def reset():
    for k, v in BASE.items():
        setattr(I, k, copy.deepcopy(v))


def gates():
    g, rows, digest, ptxt = I.evaluate(P, A)
    return {k: o for k, o in g}


def m1():
    I.REGION_COUNTS["TOPMENU"] = 6


def m2():
    I.PATH_NAMES[0] = "TOPMENU/item:1"


def m3():
    base = BASE["action_code"]

    def wrap(ui, pid, kind, ident):
        if kind in ("button", "hud"):
            return "NONE"
        return base(ui, pid, kind, ident)
    I.action_code = wrap


def m4():
    base = BASE["resolve"]

    def wrap(ui, x, y):
        r = base(ui, x, y)
        if r.get("status") == "REJECT":
            r["reason"] = "GAP"
        return r
    I.resolve = wrap


def m5():
    base = BASE["region_table"]

    def wrap(ui, pid=None):
        out = []
        for name, label, ki, (x0, y0, x1, y1), act in base(ui, pid):
            out.append((name, label, ki, (x0 - 2, y0 - 2, x1 + 2, y1 + 2), act))
        return out
    I.region_table = wrap


def m6():
    base = BASE["collect"]
    n = [0]

    def wrap(panes, alpha):
        n[0] += 1
        out = base(panes, alpha)
        if n[0] >= 2:
            ui, steps, tr = out
            return ui, steps, tr + "# jitter\n"
        return out
    I.collect = wrap


def m7():
    pass


MUTANTS = [
    ("MU1", m1, ["G0"],
     "TOPMENU region-count pin 6 vs 7: G0 counts_ok fails"),
    ("MU2", m2, ["G2"],
     "pinned path region name TOPMENU/item:1: G2 names_ok fails"),
    ("MU3", m3, ["G0", "G1", "G2"],
     "button regions lose their route action (NONE): G0 table sha, G1 action relation, G2 action pins fail"),
    ("MU4", m4, ["G3"],
     "off-pane rejection reports GAP instead of OFF_PANE: G3 reason check fails"),
    ("MU5", m5, ["G0", "G3", "G4"],
     "region rects expanded 2 px: G0 disjoint/table sha, G3 adjacent-chip gap, G4 centre/sweep overlap fail"),
    ("MU6", m6, ["G5"],
     "second collect run appends jitter to the path transcript: G5 determinism fails"),
    ("MU7", m7, [],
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
            red = sorted(k for k in g if not g[k])
        except Exception as e:
            reset()
            print("HARNESS ERROR %s crashed: %r" % (mid, e))
            return 2
        reset()
        ok = red == sorted(want)
        if not ok:
            bad += 1
        if mid == "MU7":
            rows.append("ok NO-OP %s" % why if ok
                        else "BAD %s reddens %r want []  %s" % (mid, red, why))
        else:
            rows.append("ok   %s reddens %r   %s" % (mid, want, why) if ok
                        else "BAD %s reddens %r want %r  %s"
                        % (mid, red, want, why))
        print(rows[-1])
        if args.selftest:
            continue
    if bad:
        rows.append("RUN FAIL %d mutants off their declared gate set" % bad)
        print(rows[-1])
    else:
        rows.append("RUN PASS %d mutants, NO-OP MU7" % (len(MUTANTS) - 1))
        print(rows[-1])
    if not args.selftest and not os.environ.get("B74_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "b74_mutate.txt"), "w") as f:
            f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

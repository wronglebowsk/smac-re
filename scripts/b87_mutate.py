#!/usr/bin/env python3
"""B87 mutant harness (Tier B: one named killer per gate, plus a NO-OP).

Each mutant applies ONE defect to the B87 meta-dialog flow in-process (a route
handler pin, an interruption route's action, the unknown-pane rejection, a
pane route's click, the scripted session's pane list, the session-kind cover
set, the transcript digest) and runs the same G0-G5 gates; a mutant must
redden EXACTLY its declared gate set and the NO-OP control must redden nothing.
No evidence files are rewritten.

  python3 -u scripts/b87_mutate.py
Zero box, zero /proc, zero gdb.
"""
import argparse
import copy
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import metaflow as M  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
BASE = {
    "ROUTES": copy.deepcopy(M.ROUTES),
    "SCRIPT": copy.deepcopy(M.SCRIPT),
    "SESSION_KINDS": set(M.SESSION_KINDS),
    "route": M.MetaFlow._route,
    "trans_text": M.trans_text,
}


def reset():
    M.ROUTES.clear()
    M.ROUTES.update(copy.deepcopy(BASE["ROUTES"]))
    M.SCRIPT[:] = copy.deepcopy(BASE["SCRIPT"])
    M.SESSION_KINDS.clear()
    M.SESSION_KINDS.update(BASE["SESSION_KINDS"])
    M.MetaFlow._route = BASE["route"]
    M.trans_text = BASE["trans_text"]


def gates():
    g, rows, digest, ttext = M.evaluate()
    return {k: o for k, o in g}


def m1():
    M.ROUTES["title"] = ("title_click", M.ROUTES["title"][1])


def m2():
    base = BASE["route"]

    def wrap(self, kind, phase, pane, f):
        if (kind == "loaded-game" and phase == "our" and not f.get("flipped")):
            self.state = "HUD_OUR"
            return M.act("wait", None, "mutant: LOAD confirm walked past")
        return base(self, kind, phase, pane, f)
    M.MetaFlow._route = wrap


def m3():
    base = BASE["route"]

    def wrap(self, kind, phase, pane, f):
        if (kind == "unknown" and phase == "our" and not f.get("flipped")
                and f.get("modal_bars")):
            self.pressed = True
            self.state = "WAIT_CONFIRM"
            return M.act("press", M.TURN_BTN, "mutant: unknown-with-bars blind click")
        return base(self, kind, phase, pane, f)
    M.MetaFlow._route = wrap


def m4():
    base = BASE["route"]

    def wrap(self, kind, phase, pane, f):
        if pane == "vote":
            return M.act("click", (400, 495), "mutant: vote click centre (NAY) not YEA")
        return base(self, kind, phase, pane, f)
    M.MetaFlow._route = wrap


def m5():
    t1 = M.SCRIPT[0]
    M.SCRIPT[0] = [x for x in t1 if x.get("kind") != "confirm"]


def m6():
    M.SESSION_KINDS.discard("help")


def m7():
    base = BASE["trans_text"]

    def wrap(t):
        return base(t) + "|%d" % id(t)
    M.trans_text = wrap


def m8():
    pass


MUTANTS = [
    ("MU1", m1, ["G0"], "ROUTES title handler pin wrong: G0 title_stop pin fails"),
    ("MU2", m2, ["G1"], "loaded-game route waits instead of clicking OK: G1 loaded fails"),
    ("MU3", m3, ["G2"], "unknown pane with modal bars blind-clicked, not rejected: G2 fails"),
    ("MU4", m4, ["G1"], "vote pane click at x=400 not leftmost YEA 310: G1 vote fails"),
    ("MU5", m5, ["G3", "G5"], "T1 confirm-after-press frame dropped: G3 sig + G5 pin fail"),
    ("MU6", m6, ["G4"], "SESSION_KINDS drops help: G4 kind cover fails"),
    ("MU7", m7, ["G5"], "transcript text salted with id(): G5 digest x2/pin fails"),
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
    if not args.selftest and not os.environ.get("B87_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "b87_mutate.txt"), "w") as f:
            f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

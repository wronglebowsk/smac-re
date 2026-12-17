#!/usr/bin/env python3
"""B96 mutant harness (Tier A: every claim in NAMED ## B96 names its mutant).

Each mutant applies ONE defect in-process to sim/rngattr.py / its graph or pin
modules and runs the same gates via sim.rngattr.evaluate(); a mutant must
redden EXACTLY its declared gate set and the NO-OP control must redden nothing.
All patched names are restored between mutants.  Writes evidence/b96_mutate.txt.
No box, no external process.

  python3 -u scripts/b96_mutate.py
"""
import contextlib
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import rngattr as m  # noqa: E402
from sim import rngattr_graph as G  # noqa: E402
from sim import rngattr_pins as pins  # noqa: E402

BASE = {
    "CENSUS_DIGEST_PIN": pins.CENSUS_DIGEST_PIN,
    "parse_corpus": G.parse_corpus,
    "bfs": G.bfs,
    "sha16": m.sha16,
}


def reset():
    pins.CENSUS_DIGEST_PIN = BASE["CENSUS_DIGEST_PIN"]
    G.parse_corpus = BASE["parse_corpus"]
    G.bfs = BASE["bfs"]
    m.sha16 = BASE["sha16"]


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        _a, _d, R = m.evaluate()
    return {name.split()[0]: ok for name, ok in R.gates}


def m1():
    """Census pin defect: the B89 census digest pin is changed."""
    pins.CENSUS_DIGEST_PIN = "0" * 16


def m2():
    """A real call edge removed from the corpus bytes: the turn loop's call to
    FUN_00521070 (its only call site) is renamed to an undefined token inside the
    FUN_00522240 body, so the edge vanishes and the parser recomputes counts+digest."""
    orig = BASE["parse_corpus"]

    def drop_turn_edge():
        out = []
        for e in orig():
            if e["fn"] == "FUN_00522240":
                e = dict(e)
                e["body"] = e["body"].replace("FUN_00521070(", "UNDEFINED_X(")
            out.append(e)
        return out
    G.parse_corpus = drop_turn_edge


def m3():
    """BFS truncated to depth 1: the reachability closure collapses."""
    orig = BASE["bfs"]

    def shallow(roots, edges):
        d, p = orig(roots, edges)
        d2 = {k: v for k, v in d.items() if v <= 1}
        p2 = {k: v for k, v in p.items() if k in d2}
        return d2, p2
    G.bfs = shallow


def m4():
    """Digest salted with id(art): determinism/artifact pin reddens."""
    orig = BASE["sha16"]
    m.sha16 = lambda text: orig(text + "|" + str(id(text) // 7))


def m5():
    pass


MUTANTS = [
    ("MU1", m1, ["G0"],
     "pins.CENSUS_DIGEST_PIN zeroed: G0 census-pin check reddens (only G0 reads it)"),
    ("MU2", m2, ["G1", "G2", "G3"],
     "parse_corpus renames the real turn-loop edge FUN_00522240->FUN_00521070: G1 anchor+edge digest, "
     "G2 reachability/witness, G3 artifact digest redden"),
    ("MU3", m3, ["G2", "G3"],
     "BFS truncated to depth 1: G2 reachability counts/witness/pins redden, G3 digest changes"),
    ("MU4", m4, ["G3"],
     "digest salted with id(text): G3 determinism pin reddens"),
    ("MU5", m5, [], "NO-OP: no defect applied, every gate must stay green"),
]


def main():
    rows, bad = [], 0
    for mid, fn, want, why in MUTANTS:
        reset()
        fn()
        try:
            g = gates()
            red = [k for k in sorted(g) if not g[k]]
        except Exception as e:
            reset()
            bad += 1
            rows.append("BAD  %s crashed (%r) want %r" % (mid, e, want))
            print(rows[-1])
            continue
        reset()
        ok = red == want
        if not ok:
            bad += 1
        if mid == "MU5":
            rows.append("ok   NO-OP %s" % why if ok
                        else "BAD  %s reddens %r want []  %s" % (mid, red, why))
        else:
            rows.append("ok   %s reddens %r   %s" % (mid, want, why) if ok
                        else "BAD  %s reddens %r want %r  %s" % (mid, red, want, why))
        print(rows[-1])
    if bad:
        rows.append("RUN FAIL %d mutants off their declared gate set" % bad)
        print(rows[-1])
    else:
        rows.append("RUN PASS %d mutants, NO-OP MU5" % (len(MUTANTS) - 1))
        print(rows[-1])
    with open(os.path.join(ROOT, "evidence", "b96_mutate.txt"), "w") as f:
        f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

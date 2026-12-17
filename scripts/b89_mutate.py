#!/usr/bin/env python3
"""B89 mutant harness (Tier A: every claim in NAMED ## B89 names its mutant).

Each mutant applies ONE defect in-process to sim/rngcensus.py / the pins module
and runs the same gates via sim.rngcensus.evaluate(); a mutant must redden
EXACTLY its declared gate set and the NO-OP control must redden nothing.  All
patched names are restored between mutants.  Writes evidence/b89_mutate.txt.
No box, no external process.

  python3 -u scripts/b89_mutate.py
"""
import contextlib
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import rngcensus as m  # noqa: E402
from sim import rngcensus_pins as pins  # noqa: E402

BASE = {
    "ROLE_TOKENS": m.ROLE_TOKENS,
    "SITE_KEYS": pins.SITE_KEYS,
    "DEF_KEYS": pins.DEF_KEYS,
    "derive_contexts": m.derive_contexts,
    "digest_of": m.digest_of,
    "scan_text": m.scan_text,
}


def reset():
    m.ROLE_TOKENS = BASE["ROLE_TOKENS"]
    pins.SITE_KEYS = BASE["SITE_KEYS"]
    pins.DEF_KEYS = BASE["DEF_KEYS"]
    m.derive_contexts = BASE["derive_contexts"]
    m.digest_of = BASE["digest_of"]
    m.scan_text = BASE["scan_text"]


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        _a, _d, R = m.evaluate()
    return {name.split()[0]: ok for name, ok in R.gates}


def m1():
    """Anchor/definition pin defect: the definition key pin is empty."""
    pins.DEF_KEYS = ()


def m2():
    """Pinned inventory drops its last site: the generated census has an unlisted key."""
    pins.SITE_KEYS = pins.SITE_KEYS[:-1]


def m3():
    """Scanner drops a real target (lcg_draw): FUN_00625af1 consumers vanish from the census."""
    orig = BASE["scan_text"]

    def drop_draw(text, fname="<mem>"):
        rows, defs = orig(text, fname)
        return [r for r in rows if r["role"] != "lcg_draw"], defs
    m.scan_text = drop_draw


def m4():
    """Decision-context derivation broken: every context collapses to top-level."""
    m.derive_contexts = lambda flines: {}


def m5():
    """State-ref scan blind to 999fa0: the lcg_state role is dropped from the scanner."""
    m.ROLE_TOKENS = tuple(x for x in BASE["ROLE_TOKENS"] if x[0] != "lcg_state")


def m6():
    """Artifact/determinism defect: digest salted with id(art)."""
    blob_of = m.blob_of
    m.digest_of = lambda art: m.sha16(blob_of(art) + "|" + str(id(art) // 7))


def m7():
    pass


MUTANTS = [
    ("MU1", m1, ["G0"],
     "pins.DEF_KEYS empty: G0 definition-exclusion pin reddens (only G0 reads it)"),
    ("MU2", m2, ["G1", "G3", "G5"],
     "pins.SITE_KEYS drops a site: G1 pin mismatch + unlisted key, G3 unlisted/residual, "
     "G5 artifact shape/length pin"),
    ("MU3", m3, ["G1", "G2", "G3", "G4", "G5"],
     "scanner drops lcg_draw (a real consumer deleted): G1 missing sites, G2 ctx digest, "
     "G3 raw residual, G4 counts, G5 digest"),
    ("MU4", m4, ["G2", "G3", "G4", "G5"],
     "derive_contexts returns {}: every ctx collapses to top-level, G2 ctx digest, G3 "
     "positive-control ctx, G4 top/conditional split, G5 artifact digest"),
    ("MU5", m5, ["G1", "G2", "G3", "G4", "G5"],
     "lcg_state role dropped: the 999fa0 state ref is an unlisted raw line (G3) and the "
     "census loses a site (G1/G2/G4/G5)"),
    ("MU6", m6, ["G5"],
     "digest salted with id(art): G5 digest/determinism reddens"),
    ("MU7", m7, [], "NO-OP: no defect applied, every gate must stay green"),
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
        if mid == "MU7":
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
        rows.append("RUN PASS %d mutants, NO-OP MU7" % (len(MUTANTS) - 1))
        print(rows[-1])
    with open(os.path.join(ROOT, "evidence", "b89_mutate.txt"), "w") as f:
        f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""B83 mutant harness (Tier A: every V row in NAMED ## B83 names its mutant).

Each mutant applies ONE defect in-process to sim/rng.py / sim/rngcore.py and runs the
same gates via sim.rng.evaluate(); a mutant must redden EXACTLY its declared gate set
and the NO-OP control must redden nothing.  All patched names are restored between
mutants.  Writes only evidence/b83_mutate.txt.  No box, no external process.

  python3 -u scripts/b83_mutate.py
"""
import contextlib
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import rng as b  # noqa: E402
from sim import rngcore as rc  # noqa: E402

BASE = {
    "CRT_MUL": rc.CRT_MUL,
    "CRT_ADD": rc.CRT_ADD,
    "CRT_DEFAULT": rc.CRT_DEFAULT,
    "rand": rc.CrtRand.rand,
    "lcg_draw": rc.lcg_draw,
    "lcg_inverse": rc.lcg_inverse,
    "seed_scene": rc.RngPair.seed_scene,
    "POLICY_CLAIMS": b.POLICY_CLAIMS,
    "digest_of": b.digest_of,
    "rd": b.rd,
    "_save_spans": b._save_spans,
}


def reset():
    rc.CRT_MUL = BASE["CRT_MUL"]
    rc.CRT_ADD = BASE["CRT_ADD"]
    rc.CRT_DEFAULT = BASE["CRT_DEFAULT"]
    rc.CrtRand.rand = BASE["rand"]
    rc.lcg_draw = BASE["lcg_draw"]
    rc.lcg_inverse = BASE["lcg_inverse"]
    rc.RngPair.seed_scene = BASE["seed_scene"]
    b.POLICY_CLAIMS = BASE["POLICY_CLAIMS"]
    b.digest_of = BASE["digest_of"]
    b.rd = BASE["rd"]
    b._save_spans = BASE["_save_spans"]


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        _a, _d, R = b.evaluate()
    return {name.split()[0]: ok for name, ok in R.gates}


def m1():
    """CRT constant defect: CRT_MUL off by two against the byte formula (still odd/invertible)."""
    rc.CRT_MUL = 0x343ff


def m2():
    """CRT output defect: _rand returns (state >> 16) & 0xffff without stepping/masking."""
    def bad_rand(self):
        return (self.state >> 16) & 0xffff
    rc.CrtRand.rand = bad_rand


def m3():
    """LCG draw defect: takes the updated state's high 16 bits instead of low 16."""
    def bad_draw(state, lo, hi):
        if hi < lo:
            lo, hi = hi, lo
        s = rc.lcg_step(state)
        return s, (((s >> 16) * (hi - lo)) >> 16) + lo
    rc.lcg_draw = bad_draw


def m4():
    """Seed-flow defect: FUN_005804a0 order swapped (LCG first clock, CRT second)."""
    def bad_seed(self):
        t1 = self._clock()
        self.lcg.seed(t1)
        t2 = self._clock()
        self.crt.srand(t2)
        return t1, t2
    rc.RngPair.seed_scene = bad_seed


def m5():
    """LCG inverse defect: uses the CRT modular inverse instead of the LCG inverse."""
    rc.lcg_inverse = lambda state: ((state - rc.LCG_ADD) * rc.inv_crt()) & rc.MASK32


def m6():
    """Policy defect: the golden-policy doc no longer carries the DECLARED UNMODELED claim."""
    rd0 = BASE["rd"]

    def bad_rd(rel):
        text = rd0(rel)
        if rel == b.POLICY_MD:
            text = text.replace("DECLARED UNMODELED", "declared unmodeled")
        return text
    b.rd = bad_rd


def m7():
    """Artifact/determinism defect: digest salted with id(art)."""
    blob_of = b.blob_of
    b.digest_of = lambda art: rc.sha16(blob_of(art) + "|" + str(id(art) // 7))


def m8():
    """Save-span defect: the parsed SAVE_FORMAT span table is empty (0 rows, no spans)."""
    b._save_spans = lambda: (0, [])


def m9():
    """Static-guard defect: the rngcore source read carries a forbidden token."""
    tok = "/pro" + "c"
    rd0 = BASE["rd"]

    def bad_rd(rel):
        text = rd0(rel)
        if rel == "sim/rngcore.py":
            text = text + "\n# " + tok
        return text
    b.rd = bad_rd


def m10():
    pass


MUTANTS = [
    ("MU1", m1, ["G0", "G1", "G6"],
     "CRT_MUL = 0x343ff: G0 parsed-constant pin reddens, G1 CRT vectors diverge, the artifact "
     "constants/vectors move the pinned G6 digest"),
    ("MU2", m2, ["G1", "G6"],
     "CrtRand.rand returns (state >> 16) & 0xffff without stepping: G1 vectors/range fail, the "
     "artifact vectors move the pinned G6 digest"),
    ("MU3", m3, ["G2", "G3", "G6"],
     "lcg_draw takes the updated state's high 16 bits: G2 draws/low16 fail, G3 dat_92a380 + "
     "decision draw diverge, artifact moves the pinned G6 digest"),
    ("MU4", m4, ["G3", "G6"],
     "RngPair.seed_scene swaps the two timeGetTime reads: G3 scene states swap (crt 1007, lcg "
     "1000), G6 seed_flow in the artifact moves the pinned digest"),
    ("MU5", m5, ["G2", "G4", "G6"],
     "lcg_inverse uses the CRT inverse: G2 inverse roundtrip fails, G4 probe clock diverges, "
     "G6 probe in the artifact moves the pinned digest"),
    ("MU6", m6, ["G5"],
     "the policy doc loses DECLARED UNMODELED: G5 policy claim missing (only G5 reads the doc)"),
    ("MU7", m7, ["G6"],
     "digest salted with id(art): build digest != sha256(blob) and G6 reddens"),
    ("MU8", m8, ["G5"],
     "the parsed SAVE_FORMAT span table is empty: G5 save-span subclaim reddens (only G5 reads it)"),
    ("MU9", m9, ["G5"],
     "rngcore source carries a forbidden token: G5 static guard reddens (only G5 scans sources)"),
    ("MU10", m10, [], "NO-OP: no defect applied, every gate must stay green"),
]


def main():
    rows, bad = [], 0
    for mid, fn, want, why in MUTANTS:
        reset()
        fn()
        try:
            g = gates()
            red = [k for k in sorted(g) if not g[k]]
        except Exception as e:          # a harness crash is a failed mutant, still recorded
            reset()
            bad += 1
            rows.append("BAD  %s crashed (%r) want %r" % (mid, e, want))
            print(rows[-1])
            continue
        reset()
        ok = red == want
        if not ok:
            bad += 1
        if mid == "MU10":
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
        rows.append("RUN PASS %d mutants, NO-OP MU10" % (len(MUTANTS) - 1))
        print(rows[-1])
    with open(os.path.join(ROOT, "evidence", "b83_mutate.txt"), "w") as f:
        f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

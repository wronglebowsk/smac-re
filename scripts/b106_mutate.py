#!/usr/bin/env python3
"""B106 mutant harness (Tier A: every V row in NAMED ## B106 names its mutant).

Each mutant applies ONE defect in-process to sim/lcguse.py or sim/lcgusecore.py
and runs the same gates via sim.lcguse.evaluate(); a mutant must redden EXACTLY
its declared gate set and the NO-OP control must redden nothing.  Writes only
evidence/b106_mutate.txt.  Zero box, zero /proc, zero binary load.

  python3 -u scripts/b106_mutate.py
"""
import contextlib
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import lcguse as L  # noqa: E402
from sim import lcgusecore as C  # noqa: E402
from sim import drawcallscore as DC  # noqa: E402

C_NAMES = ("decode_args", "decode_feature", "resolve_hi", "hist_and_table", "b102_counts", "build")
L_NAMES = ("SITES_SHA16", "DIGEST_PIN", "B102_DIGEST_PIN")
DC_NAMES = ("HIST_SHA16", "SITE_FN_SHA16", "CALLSITES_SHA16", "B95_LCG_PIN",
            "B95_LCG_TOTAL", "GDB_A", "GDB_B")
BASE_C = {n: getattr(C, n) for n in C_NAMES}
BASE_L = {n: getattr(L, n) for n in L_NAMES}
BASE_DC = {n: getattr(DC, n) for n in DC_NAMES}


def reset():
    for n in C_NAMES:
        setattr(C, n, BASE_C[n])
    for n in L_NAMES:
        setattr(L, n, BASE_L[n])
    for n in DC_NAMES:
        setattr(DC, n, BASE_DC[n])


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        _a, _d, R, _s = L.evaluate()
    return {name.split()[0]: ok for name, ok in R.gates}


def m1():
    """G0 pin tamper: B106 sites evidence sha16 pin zeroed (shape also reads it)."""
    L.SITES_SHA16 = "0" * 16


def m2():
    """Range decode defect: hi of site 0x51a6fc forced to 15 (not the literal 0x14)."""
    base = BASE_C["decode_args"]

    def fake(win, call_addr):
        a = base(win, call_addr)
        if call_addr == 0x51A6F7:
            a = dict(a)
            a["hi"] = ("imm", 15)
        return a
    C.decode_args = fake


def m3():
    """Consumer decode defect: 0x588577 consumer jl target zeroed."""
    base = BASE_C["decode_feature"]

    def fake(site, wins):
        d = base(site, wins)
        if site == 0x588577:
            d = dict(d)
            d["consumer_jl"] = 0
        return d
    C.decode_feature = fake


def m4():
    """Per-interval table defect: interval 5 0x588577 count +1 (hist pin untouched)."""
    base = BASE_C["hist_and_table"]

    def fake():
        h = base()
        h = dict(h)
        table = [dict(r, counts=list(r["counts"])) for r in h["table"]]
        table[5]["counts"][0] += 1
        table[5]["total"] += 1
        h["table"] = table
        return h
    C.hist_and_table = fake


def m5():
    """Artifact/determinism defect: returned build digest zeroed (blob unchanged)."""
    base = BASE_C["build"]

    def fake():
        st = base()
        st = dict(st)
        st["digest"] = "0" * 16
        return st
    C.build = fake


def m6():
    """B102 join defect: replay counts shifted (interval 0 +1)."""
    base = BASE_C["b102_counts"]

    def fake():
        c = base()
        return [c[0] + 1] + c[1:]
    C.b102_counts = fake


def m7():
    """Range def-chain defect: 0x5aa212 hi slot -4 re-keyed to -8 at the push."""
    base = BASE_C["decode_args"]

    def fake(win, call_addr):
        a = base(win, call_addr)
        if call_addr == 0x5AA20D:
            a = dict(a)
            a["hi"] = ("inc", ("slot", -8))
        return a
    C.decode_args = fake


def m8():
    pass


MUTANTS = [
    ("MU1", m1, ["G0", "G4"], "SITES_SHA16 zeroed: bytes pin red -> G0; artifact shape "
                              "sites_sha16 != pin -> G4"),
    ("MU2", m2, ["G1", "G4"], "site 0x51a6fc hi forced 15 (push byte says 0x14): args "
                              "range mismatch + flip probe -> G1; artifact moves -> G4"),
    ("MU3", m3, ["G2", "G4"], "0x588577 consumer_jl zeroed: feature dict mismatch -> G2; "
                              "artifact moves -> G4"),
    ("MU4", m4, ["G3", "G4"], "interval-5 0x588577 count +1: per-interval totals / table "
                              "sha16 red -> G3; artifact moves -> G4"),
    ("MU5", m5, ["G4"], "build digest zeroed (blob unchanged): sha256(blob) != digest / "
                        "pin -> G4 only"),
    ("MU6", m6, ["G3", "G4"], "B102 replay counts interval 0 +1: B102 join mismatch -> G3; "
                              "artifact moves -> G4"),
    ("MU7", m7, ["G1", "G4"], "0x5aa212 raw hi slot -4 re-keyed to -8: def-chain link vs "
                              "[ebp-4] store mismatch -> G1; artifact moves -> G4"),
    ("MU8", m8, [], "NO-OP: no defect applied, every gate must stay green"),
]


def main():
    rows, bad = [], 0
    for mid, fn, want, why in MUTANTS:
        reset()
        if fn is not None:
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
        if mid == "MU8":
            rows.append("ok   NO-OP %s" % why if ok
                        else "BAD  %s reddens %r want []  %s" % (mid, red, why))
        else:
            rows.append("ok   %s reddens %r   %s" % (mid, want, why) if ok
                        else "BAD  %s reddens %r want %r  %s" % (mid, red, want, why))
        print(rows[-1])
    if bad:
        rows.append("RUN FAIL %d mutants off their declared gate set" % bad)
    else:
        rows.append("RUN PASS %d mutants, NO-OP MU8" % (len(MUTANTS) - 1))
    print(rows[-1])
    with open(os.path.join(ROOT, "evidence", "b106_mutate.txt"), "w") as fh:
        fh.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

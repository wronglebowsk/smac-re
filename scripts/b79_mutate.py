#!/usr/bin/env python3
"""B79 mutant harness (Tier A: every V row in NAMED ## B79 names its mutant).

Each mutant applies ONE defect in-process to sim/goldenband.py (or the pins it reads) and
runs the same gates via sim.goldenband.evaluate(); a mutant must redden EXACTLY its declared
gate set and the NO-OP control must redden nothing.  All patched names are restored between
mutants.  Writes only evidence/b79_mutate.txt.  Zero box, zero /proc, zero gdb.

  python3 -u scripts/b79_mutate.py
"""
import contextlib
import copy
import hashlib
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import goldenband as b  # noqa: E402

BASE = {n: getattr(b, n) for n in
        ("RUNS", "load_runs", "band_of", "determinism_of", "in_band_cells", "sim_scoring",
         "probes_ok", "digest_of", "build_table")}


def reset():
    b.RUNS = copy.deepcopy(BASE["RUNS"])
    for n in ("load_runs", "band_of", "determinism_of", "in_band_cells", "sim_scoring",
              "probes_ok", "digest_of", "build_table"):
        setattr(b, n, BASE[n])


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        _t, _d, R = b.evaluate()
    return {name.split()[0]: ok for name, ok in R.gates}


def m1():
    """Pin tamper: m289 sha16 pin zeroed."""
    b.RUNS[0]["sha16"] = "0" * 16


def m2():
    """Band member defect: band_of reports n=2 instead of 3 on turn 0 year (cell values intact)."""
    base = BASE["band_of"]

    def wrap(loaded_obs, tags):
        band = base(loaded_obs, tags)
        if tuple(tags) == tuple(b.BAND_TAGS):
            band[0]["year"][2] = 2
        return band
    b.band_of = wrap


def m3():
    """Determinism classifier defect: n_bases reported deterministic 30/0."""
    base = BASE["determinism_of"]

    def wrap(band, min_n=2):
        d = base(band, min_n)
        d["n_bases"] = {"det_turns": 30, "var_turns": 0, "var": [], "n1_turns": 20,
                        "kind": "deterministic"}
        return d
    b.determinism_of = wrap


def m4():
    """Sim scoring defect: in-band cells_in decremented by 1 in every mode."""
    base = BASE["sim_scoring"]

    def wrap(obs, loaded_obs, band, two_band):
        res = base(obs, loaded_obs, band, two_band)
        res["inband"]["cells_in"] -= 1
        return res
    b.sim_scoring = wrap


def m5():
    """Synthetic rejection neutered above max: max+1 is accepted as in-band."""
    base = BASE["in_band_cells"]

    def wrap(obs, band):
        return [c for c in base(obs, band) if c["value"] != c["hi"] + 1]
    b.in_band_cells = wrap


def m6():
    """Digest salted with id(table): G5 digest != sha256(blob) and G6 builds disagree."""
    b.digest_of = lambda table: hashlib.sha256(
        (b.blob_of(table) + "|" + str(id(table) // 3)).encode()).hexdigest()[:16]


def m7():
    """Second-build load defect: the second load_runs call perturbs b70 row 0 n_bases +1."""
    base = BASE["load_runs"]
    calls = {"n": 0}

    def wrap():
        calls["n"] += 1
        loaded = base()
        if calls["n"] >= 2:
            loaded["b70"]["rows"][0]["state_after"]["n_bases"] += 1
        return loaded
    b.load_runs = wrap


def m8():
    """Artifact table shape defect: build_table emits only 8 two-launch band rows."""
    base = BASE["build_table"]

    def wrap(*args):
        t = base(*args)
        t["two_launch_band"] = t["two_launch_band"][:8]
        return t
    b.build_table = wrap


def m9():
    pass


MUTANTS = [
    ("MU1", m1, ["G0"], "RUNS[0] (m289) sha16 pin zeroed: G0 pins gate reddens"),
    ("MU2", m2, ["G1", "G5", "G6"], "band_of reports n=2 on turn 0 year (cells intact): G1 "
                                    "n-count gate reddens; the changed table moves the artifact "
                                    "digest off DIGEST_PIN so G5/G6 redden"),
    ("MU3", m3, ["G2", "G5", "G6"], "determinism_of reports n_bases deterministic 30/0: G2 "
                                    "classification pins redden, and the table digest moves off "
                                    "DIGEST_PIN so G5/G6 redden"),
    ("MU4", m4, ["G3", "G5", "G6"], "sim_scoring decrements in-band cells_in by 1: G3 sim "
                                    "scoring pins redden, and the table digest moves off "
                                    "DIGEST_PIN so G5/G6 redden"),
    ("MU5", m5, ["G4"], "in_band_cells tolerates max+1: synthetic above-max / single-value-out "
                        "/ one-cell-out probes stop being rejected -> G4 reddens"),
    ("MU6", m6, ["G5", "G6"], "digest mixed with id(table): G5 digest != sha256(blob)/pin and "
                              "G6 two builds disagree"),
    ("MU7", m7, ["G6"], "second load_runs call perturbs b70 row 0 n_bases +1: G6 two-build blob/"
                        "digest disagree"),
    ("MU8", m8, ["G5", "G6"], "build_table truncates two_launch_band to 8 rows: G5 shape check "
                              "and G6 pinned digest redden"),
    ("MU9", m9, [], "NO-OP: no defect applied, every gate must stay green"),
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
        if mid == "MU9":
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
        rows.append("RUN PASS %d mutants, NO-OP MU9" % (len(MUTANTS) - 1))
        print(rows[-1])
    with open(os.path.join(ROOT, "evidence", "b79_mutate.txt"), "w") as f:
        f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

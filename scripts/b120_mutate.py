#!/usr/bin/env python3
"""B120 mutant harness (Tier A: every gate names its MU).

Applies ONE defect in-process to sim/labels.py, runs evaluate(write=False) and
requires the exact declared gate set to redden; MU9 exercises the evidence-file
disk round-trip with evaluate(write=True, out_path=scratch temp); MU10 is the
NO-OP control and must redden nothing.  Writes evidence/b120_mutate.txt.
Zero box, /proc, gdb or game-binary load.

  python3 -u scripts/b120_mutate.py
"""
import contextlib
import copy
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import labels as L  # noqa: E402

NAMES = ("TRACES", "PIN_FLAGGED", "PIN_CORRECTED", "PIN_ANOMALIES",
         "PIN_SERIES_30", "PIN_SERIES_50", "DIGEST_PIN", "BLOB_BYTES_PIN",
         "LIVE_DELTA_PIN", "write_read")
BASE = {n: copy.deepcopy(getattr(L, n)) for n in NAMES}
LC_NAMES = ("load_trace", "turn_rows")
BASE_LC = {n: getattr(L.lc, n) for n in LC_NAMES}


def reset():
    for n in NAMES:
        setattr(L, n, copy.deepcopy(BASE[n]))
    for n in LC_NAMES:
        setattr(L.lc, n, BASE_LC[n])


def gates(write=False):
    out = os.path.join(ROOT, "scratch", "b120_mut_tmp.txt")
    with contextlib.redirect_stdout(io.StringIO()):
        R, _st, _dg, _disk = L.evaluate(write=write, out_path=out)
    if write and os.path.exists(out):
        os.remove(out)
    return {name: ok for name, ok in R.gates}


def red(write=False):
    return sorted(n for n, ok in gates(write=write).items() if not ok)


def m1():
    t = list(L.TRACES)
    t[0] = (t[0][0], t[0][1], "0" * 16, t[0][3])
    L.TRACES = t


def m2():
    base = L.lc.load_trace

    def fake(path):
        rows = copy.deepcopy(base(path))
        if path.endswith("trace_p58_50t_a.jsonl"):
            tr = L.lc.turn_rows(rows)
            tr[30]["state_after"]["year"] = 2182
        return rows
    L.lc.load_trace = fake


def m3():
    L.PIN_ANOMALIES = dict(L.PIN_ANOMALIES)
    L.PIN_ANOMALIES["p58_50t_a"] = []


def m4():
    L.PIN_SERIES_30 = "0" * 16


def m5():
    L.PIN_FLAGGED = dict(L.PIN_FLAGGED)
    L.PIN_FLAGGED["b82a"] = [14]


def m6():
    L.PIN_CORRECTED = copy.deepcopy(L.PIN_CORRECTED)
    L.PIN_CORRECTED["b82a"][0][1] = 2167


def m7():
    L.LIVE_DELTA_PIN = [12, 14, 16, 19, 25, 28]


def m8():
    L.DIGEST_PIN = "0" * 16


def m9():
    def bad_write(path, text):
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text[:-7])
        return open(path, encoding="utf-8").read() == text
    L.write_read = bad_write


def m10():
    pass


MUTANTS = [
    ("MU1", m1, ["G0 pins"], "m289 trace sha16 pin zeroed"),
    ("MU2", m2, ["G1 chronology/continuity", "G5 determinism + artifact"],
     "year corrupted on already-anomalous p58_50t_a row 30"),
    ("MU3", m3, ["G1 chronology/continuity"],
     "pinned continuity anomalies for p58_50t_a dropped"),
    ("MU4", m4, ["G2 live boundary series"], "30t series digest pin zeroed"),
    ("MU5", m5, ["G3 flag criterion + pinned lists"],
     "b82a flagged list drops turn 28"),
    ("MU6", m6, ["G3 flag criterion + pinned lists"],
     "b82a corrected boundary year 2166 -> 2167"),
    ("MU7", m7, ["G4 derivation"], "live delta pin reverts to raw 28 not 29"),
    ("MU8", m8, ["G5 determinism + artifact"], "artifact digest pin zeroed"),
    ("MU9", m9, ["G5 disk readback"], "evidence write truncated by 7 bytes"),
    ("MU10", m10, [], "NO-OP control"),
]


def main():
    base = gates()
    assert all(base.values()), "baseline must be green: %s" % base
    lines = ["B120 mutant harness (in-process): each mutant must redden exactly its declared gates",
             "baseline gates %d/%d green (write=False)" % (sum(base.values()), len(base))]
    all_ok = True
    noop = None
    for mid, fn, want, desc in MUTANTS:
        reset()
        fn()
        w = mid == "MU9"
        got = red(write=w)
        ok = got == sorted(want)
        if not want:
            noop = mid
        all_ok = all_ok and ok
        lines.append("%s %s want %s got %s | %s" % (
            "ok  " if ok else "FAIL", mid, sorted(want), got, desc))
    reset()
    lines.append("")
    lines.append("RUN %s %d mutants, NO-OP %s" % (
        "PASS" if all_ok else "FAIL", len(MUTANTS), noop))
    text = "\n".join(lines) + "\n"
    out = os.path.join(ROOT, "evidence", "b120_mutate.txt")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(text, end="")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())

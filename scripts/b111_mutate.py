#!/usr/bin/env python3
"""B111 mutant harness (Tier A: every gate G0-G6 names its mutant).

Applies ONE defect in-process to sim/foundtime.py / sim/foundtimecore.py, runs
evaluate(write=False) and requires the exact declared gate set to redden; the
NO-OP control must redden nothing.  Writes evidence/b111_mutate.txt only.
Zero box, /proc, gdb or game-binary load.

  python3 -u scripts/b111_mutate.py
"""
import contextlib
import copy
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import foundtime as ft  # noqa: E402
from sim import foundtimecore as fc  # noqa: E402

FC_NAMES = ("PINS", "timing_law", "queue_calendar", "law_bytes", "trace_target")
FT_NAMES = ("artifact", "DIGEST_PIN", "BLOB_PIN")
BASE_FC = {n: (copy.deepcopy(getattr(fc, n)) if isinstance(getattr(fc, n), dict)
               else getattr(fc, n)) for n in FC_NAMES}
BASE_FT = {n: getattr(ft, n) for n in FT_NAMES}
EVID = os.path.join(ROOT, "evidence", "b111_mutate.txt")


def reset():
    for n in FC_NAMES:
        v = BASE_FC[n]
        if isinstance(v, dict):
            cur = getattr(fc, n)
            cur.clear()
            cur.update(copy.deepcopy(v))
        else:
            setattr(fc, n, v)
    for n in FT_NAMES:
        setattr(ft, n, BASE_FT[n])


def redset():
    with contextlib.redirect_stdout(io.StringIO()):
        R, _st = ft.evaluate(write=False)
    return [name.split()[0] for name, ok in R.gates if not ok]


def m1():
    fc.PINS = dict(BASE_FC["PINS"], p58_prod="0" * 16)


def m2():
    base = BASE_FC["law_bytes"]

    def bad_bytes():
        r = base()
        r = {"facts": dict(r["facts"]), "sites": r["sites"],
             "cdf_call_lines": r["cdf_call_lines"], "shards": r["shards"]}
        r["facts"]["pred_founder_call"] = False
        return r
    fc.law_bytes = bad_bytes


def m3():
    base = BASE_FC["queue_calendar"]

    def short_queue(qs):
        r = dict(base(qs))
        r["item0"] = r["item0"][:-1]
        r["item0_n"] = r["item0_n"] - 1
        return r
    fc.queue_calendar = short_queue


def m4():
    base = BASE_FC["timing_law"]

    def bad_law(rows, years):
        r = base(rows, years)
        evs = []
        for e in r["events"]:
            e = dict(e)
            if e["kind"] == "drop":
                e["round"] = e["round"] - 1
            evs.append(e)
        return {"events": evs, "series": r["series"]}
    fc.timing_law = bad_law


def m5():
    base = BASE_FC["trace_target"]

    def raw_turns(rows, series):
        out = []
        for e in base(rows, series):
            e = dict(e)
            e["live"] = e["turn"]
            out.append(e)
        return out
    fc.trace_target = raw_turns


def m6():
    base = BASE_FC["timing_law"]
    cache = {}

    def cached_law(rows, years):
        if "r" not in cache:
            cache["r"] = base(rows, years)
        return cache["r"]
    fc.timing_law = cached_law


def m7():
    base = BASE_FT["artifact"]

    def salted(st):
        a = base(st)
        a["salt"] = "x"
        return a
    ft.artifact = salted


MUTANTS = [
    ("MU1", "G0+G6 p58_prod pin zeroed", m1, ["G0", "G6"]),
    ("MU2", "G1 law-bytes founder-call anchor reported false", m2, ["G1"]),
    ("MU3", "G0+G2+G6 queue calendar drops one item0 choice", m3,
     ["G0", "G2", "G6"]),
    ("MU4", "G3 destroy round off-by-one in the timing law", m4, ["G3", "G6"]),
    ("MU5", "G4 trace target uses raw delta turns (no live mapping)", m5,
     ["G4", "G5", "G6"]),
    ("MU6", "G5 predictor ignores snapshot state (cached prediction)", m6,
     ["G5"]),
    ("MU7", "G6 artifact digest salted", m7, ["G6"]),
    ("MU8", "NO-OP control", lambda: None, []),
]


def main():
    lines = ["B111 sim.foundtime mutant harness: one named defect per gate + NO-OP"]
    ok_all = True
    for mid, desc, fn, exp in MUTANTS:
        reset()
        fn()
        got = redset()
        reset()
        ok = got == exp
        ok_all = ok_all and ok
        lines.append("%-4s %-55s red %-14s expect %-14s %s"
                     % (mid, desc, ",".join(got) or "-", ",".join(exp) or "-",
                        "ok" if ok else "MISMATCH"))
    lines.append("RUN %s 8 mutants, NO-OP MU8" % ("PASS" if ok_all else "FAIL"))
    with open(EVID, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())

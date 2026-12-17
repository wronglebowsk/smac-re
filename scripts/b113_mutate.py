#!/usr/bin/env python3
"""B113 mutant harness (Tier A: every gate G0-G6 names its mutant).

Applies ONE defect in-process to sim/calendar.py / sim/calendarcore.py, runs
evaluate(write=False) and requires the exact declared gate set to redden; the
NO-OP control must redden nothing. Writes evidence/b113_mutate.txt only.
Zero box, /proc, gdb or game-binary load.

  python3 -u scripts/b113_mutate.py
"""
import contextlib
import copy
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import calendar as cal  # noqa: E402
from sim import calendarcore as cc  # noqa: E402

CAL_NAMES = ("PROD_PIN", "TRACE_A_PIN", "TRACE_B_PIN", "MAP_PIN",
             "SERIES_PIN", "DIGEST_PIN", "BLOB_BYTES_PIN", "queue_stats",
             "digest16", "build_artifact")
CC_NAMES = ("parse_prod", "parse_trace", "build_mapping", "build_series",
            "events")
BASE_CAL = {n: getattr(cal, n) for n in CAL_NAMES}
BASE_CC = {n: getattr(cc, n) for n in CC_NAMES}


def reset():
    for n in CAL_NAMES:
        setattr(cal, n, BASE_CAL[n])
    for n in CC_NAMES:
        setattr(cc, n, BASE_CC[n])


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        R, _st = cal.evaluate(write=False)
    return {name.split()[0]: ok for name, ok in R.gates}


def m1():
    """Pin tamper: the p58_prod.txt sha16 pin is zeroed."""
    cal.PROD_PIN = "0" * 16


def m2():
    """Transition tamper: the parsed owner-transfer list is dropped."""
    base = BASE_CC["parse_prod"]

    def fake(text):
        d = copy.deepcopy(base(text))
        d["footer"]["owner_transfers"] = []
        return d
    cc.parse_prod = fake


def m3():
    """Queue defect: every item0 choice is counted as a switch."""
    base = BASE_CAL["queue_stats"]

    def fake(parsed):
        s = dict(base(parsed))
        s["item0_switch"] = s["item0"]
        return s
    cal.queue_stats = fake


def m4():
    """Founder defect: the r75 founder unit is parsed one too high."""
    base = BASE_CC["parse_prod"]

    def fake(text):
        d = copy.deepcopy(base(text))
        for f in d["founders"]:
            if f["round"] == 75:
                f["unit"] += 1
        return d
    cc.parse_prod = fake


def m5():
    """Mapping defect: live turn k is paired with year 2149+k."""
    base = BASE_CC["build_mapping"]

    def fake(parsed):
        m = dict(base(parsed))
        m["turns"] = [[k, 2149 + k] for k in range(1, 31)]
        return m
    cc.build_mapping = fake


def m6():
    """Trace-reader defect: trace A row 0 reports n_bases_after +1."""
    base = BASE_CC["parse_trace"]

    def fake(text):
        rows = base(text)
        if rows:
            rows[0]["n_after"] += 1
        return rows
    cc.parse_trace = fake


def m7():
    """Determinism defect: a per-call counter field enters the artifact."""
    base = BASE_CAL["build_artifact"]
    seq = [0]

    def fake(prod_text, ta_text, tb_text):
        st = base(prod_text, ta_text, tb_text)
        seq[0] += 1
        st["nonce"] = seq[0]
        return st
    cal.build_artifact = fake


def m8():
    pass


def m9():
    """Destroy anchor defect: destroy live_turn anchored on the drop boundary (16)."""
    base = BASE_CC["events"]

    def fake(parsed):
        ev = base(parsed)
        if ev["destroy"]:
            d = dict(ev["destroy"])
            d["live_turn"] = d["drop_boundary"] - 2150
            ev = {"founders": ev["founders"], "destroy": d}
        return ev
    cc.events = fake


MUTANTS = [
    ("MU1", m1, ["G0"], "PROD_PIN zeroed -> G0 red only; artifact reads actual file sha16"),
    ("MU2", m2, ["G1", "G6"],
     "parsed owner_transfers emptied -> G1 red; artifact G6"),
    ("MU3", m3, ["G2", "G6"], "item0 switches = item0 count -> G2 red; artifact G6"),
    ("MU4", m4, ["G3", "G6"], "r75 founder unit +1 -> G3 red; artifact G6"),
    ("MU5", m5, ["G4", "G6"], "mapping turn-year off by one -> G4 red; artifact G6"),
    ("MU6", m6, ["G5", "G6"], "trace A row 0 n_after +1 -> G5 red; artifact G6"),
    ("MU7", m7, ["G6"], "per-call counter nonce in artifact -> G6 determinism red only"),
    ("MU8", m8, [], "NO-OP: no defect applied, every gate must stay green"),
    ("MU9", m9, ["G3", "G4", "G5", "G6"],
     "destroy live_turn anchored on drop boundary 16 -> G3 destroy check, G4, G5, G6"),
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
    with open(os.path.join(ROOT, "evidence", "b113_mutate.txt"), "w") as fh:
        fh.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

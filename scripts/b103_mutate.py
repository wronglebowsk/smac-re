#!/usr/bin/env python3
"""B103 mutant harness (Tier B: one named killer per gate, one per disposition
row, plus a NO-OP control).

Each mutant applies ONE in-process defect to the B103 drift-triage gates and
must redden EXACTLY its declared gate set; the NO-OP control must redden
nothing. The live board's 48 child-process accepts (~68 s) are exercised by
the accept itself, not per mutant: here the runner REPLAYS the frozen capture
table (evidence/b97_regress.txt rows) re-classified against the updated pins,
so the stub reproduces the live 43 OK / 3 CHANGED / 2 FAIL composition and live
digest; the three named self-check commands still run for real. No evidence
files are rewritten by a mutant run except evidence/b103_mutate.txt.

  python3 -u scripts/b103_mutate.py
"""
import argparse
import copy
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import regress as B  # noqa: E402
from sim import regresscore as C  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
OUT = os.path.join(EVID, "b103_mutate.txt")
FROZEN = C.parse_frozen_table()
CAPTURE = {r: dict(v) for r, v in FROZEN["rows"].items()}

B_ATTRS = ("MANIFEST_PIN", "FROZEN_TABLE_SHA", "DIGEST_PIN", "LIVE_PIN",
           "TABLE_PIN", "EXPECT_COUNTS", "EXPECT_DISPOSITION_COUNTS",
           "EXPECT_DRIFT", "ENV_YEARS", "ENV_SE_DIGEST", "EXPECT_SELF_GATES")
C_ATTRS = ("load_manifest", "derive_dispositions", "corpus_cause",
           "parse_frozen_table", "build_triage_blob", "triage_digest",
           "table_digest")

BASE = {
    "B": {k: copy.deepcopy(getattr(B, k)) for k in B_ATTRS},
    "C": {k: getattr(C, k) for k in C_ATTRS},
    "C_data": {k: copy.deepcopy(getattr(C, k)) for k in ("SELFCHECKS",)},
}


def reset():
    for k, v in BASE["B"].items():
        setattr(B, k, copy.deepcopy(v))
    for k, v in BASE["C"].items():
        setattr(C, k, v)
    for k, v in BASE["C_data"].items():
        setattr(C, k, copy.deepcopy(v))


def stub_runner(entry, timeout=C.TIMEOUT):
    if entry.get("name"):
        return BASE["C"]["run_one"](entry, timeout)
    fr = CAPTURE[entry["rung"]]
    word = "FAIL" if fr["status"] == "FAIL" else "PASS"
    red = "  red=G2" if fr["rung"] == "B56" else ""
    out = "%s %s: %s gates%s  digest %s\n" % (
        word, fr["printed"], fr["gates"], red, fr["got"])
    return {"rc": fr["rc"], "stdout": out, "timed_out": False, "sec": 0.01}


BASE["C"]["run_one"] = C.run_one


def gates():
    checks, _r, _c, _d, _ds, _dc, _td, _ca = B.evaluate(stub_runner)
    return {g: ok for g, ok, _row in checks}


def m1():
    B.MANIFEST_PIN = "0" * 16


def m2():
    B.FROZEN_TABLE_SHA = "0" * 16


def m3():
    orig = BASE["C"]["load_manifest"]

    def wrap(path=C.MANIFEST):
        if os.path.abspath(path) == os.path.abspath(C.MANIFEST):
            return orig(C.FROZEN_MANIFEST)
        return orig(path)
    C.load_manifest = wrap


def m4():
    C.derive_dispositions = lambda *a, **k: []


def m5():
    orig = BASE["C"]["derive_dispositions"]

    def wrap(frozen_man, frozen, cause=None):
        cur = BASE["C"]["load_manifest"](C.MANIFEST)
        return orig(cur, frozen, cause)
    C.derive_dispositions = wrap


def m6():
    orig = BASE["C"]["derive_dispositions"]

    def wrap(frozen_man, frozen, cause=None):
        ds = orig(frozen_man, frozen, cause)
        for d in ds:
            if d["disposition"] == "environment-clobbered":
                d["disposition"] = "stale-pin"
                d["updated_pin"] = d["frozen_got"]
                d["action"] = "pin updated to live digest"
        return ds
    C.derive_dispositions = wrap


def m7():
    orig = BASE["C"]["derive_dispositions"]

    def wrap(frozen_man, frozen, cause=None):
        ds = orig(frozen_man, frozen, cause)
        for d in ds:
            if d["disposition"] == "unexplained" and d["frozen_status"] == "WEIRD":
                d["disposition"] = "stale-pin"
                d["updated_pin"] = d["frozen_got"]
        return ds
    C.derive_dispositions = wrap


def m8():
    c = copy.deepcopy(BASE["B"]["EXPECT_COUNTS"])
    c["ok"] = c["ok"] + 1
    B.EXPECT_COUNTS = c


def m9():
    orig = BASE["C"]["load_manifest"]

    def wrap(path=C.MANIFEST):
        m = orig(path)
        if os.path.abspath(path) == os.path.abspath(C.MANIFEST):
            m["known_drift"] = {}
        return m
    C.load_manifest = wrap


def m10():
    orig = BASE["C"]["load_manifest"]

    def wrap(path=C.MANIFEST):
        m = orig(path)
        if os.path.abspath(path) == os.path.abspath(C.MANIFEST):
            for e in m["rungs"]:
                if e["rung"] == "B60":
                    e["pin"] = "0a9c8cbc069474af"
        return m
    C.load_manifest = wrap


def m11():
    orig = BASE["C"]["corpus_cause"]

    def wrap():
        c = dict(orig())
        c["years"] = [2208, 2209, 2210, 2211, 2212]
        return c
    C.corpus_cause = wrap


def m12():
    orig = BASE["C"]["triage_digest"]

    def wrap(blob):
        return C.sha16_bytes((orig(blob) + "salt").encode())
    C.triage_digest = wrap


def m13():
    orig = BASE["C"]["build_triage_blob"]

    def wrap(*a, **k):
        b = orig(*a, **k)
        b.pop("env_cause", None)
        return b
    C.build_triage_blob = wrap


def m14():
    pass


def m15():
    C.SELFCHECKS[1]["expect"] = "OK"


def make_row_mutant(rung):
    def fn():
        orig = BASE["C"]["derive_dispositions"]

        def wrap(frozen_man, frozen, cause=None):
            ds = orig(frozen_man, frozen, cause)
            for d in ds:
                if d["rung"] == rung:
                    cur = d["disposition"]
                    d["disposition"] = {
                        "stale-pin": "stale-pin-superseded",
                        "stale-pin-superseded": "stale-pin",
                        "environment-clobbered": "stale-pin",
                    }.get(cur, cur)
            return ds
        C.derive_dispositions = wrap
    return fn


DRIFT_RUNGS = ("B45", "B49", "B53", "B56", "B58", "B60", "B62", "B63",
               "B64", "B65", "B67")

MUTANTS = [
    ("MU1", m1, ["G0", "G5"],
     "frozen manifest pin zeroed: G0 frozen_sha and G5 shape fail"),
    ("MU2", m2, ["G0", "G5"],
     "frozen table sha zeroed: G0 table_ok and G5 shape fail"),
    ("MU3", m3, ["G0", "G2", "G3", "G5"],
     "current manifest pins not applied (frozen manifest loaded): G0 pins/drift, G2 applied, G3 counts, G5 manifest sha fail"),
    ("MU4", m4, ["G2", "G3", "G5"],
     "disposition derivation blinded (returns []): G2 rows, G3 dispos_ok, G5 shape fail"),
    ("MU5", m5, ["G2", "G3", "G5"],
     "derivation uses the rewritten current pins instead of the frozen manifest: G2 counts, G3 dispos_ok, G5 fail"),
    ("MU6", m6, ["G2", "G3", "G5"],
     "env-clobbered rows flipped to stale-pin: G2 counts/pins, G3 bad rows, G5 fail"),
    ("MU7", m7, ["G2"],
     "unrecognized frozen status treated as stale-pin: unexplained probe misses, G2 red only"),
    ("MU8", m8, ["G3", "G5"],
     "counts pin corrupted (ok+1): G3 counts_pin and G5 live_counts shape fail"),
    ("MU9", m9, ["G0", "G3", "G5"],
     "known_drift ledger emptied: G0 drift, G3 ledger/ledger_eq, G5 manifest sha fail"),
    ("MU10", m10, ["G0", "G2", "G3", "G5"],
     "superseded pin B60 reverted: G0 pin_ok, G2 applied, G3 bad row, G5 manifest sha fail"),
    ("MU11", m11, ["G2", "G4", "G5"],
     "env cause years blinded to expected: G2 table digest, G4 years, G5 shape/digest fail"),
    ("MU12", m12, ["G5"],
     "triage digest salted: G5 digest pin fails"),
    ("MU13", m13, ["G5"],
     "artifact shape narrowed (env_cause dropped): G5 shape/digest fail"),
    ("MU14", m14, [], "NO-OP: no defect applied, every gate must stay green"),
]
for _r in DRIFT_RUNGS:
    MUTANTS.append(("DR" + _r, make_row_mutant(_r), ["G2", "G3", "G5"],
                    "disposition row %s flipped: G2 counts/table, G3 row check, G5 fail" % _r))
MUTANTS.append(("MU15", m15, ["G1"],
                "corrupt-pin self-check expectation flipped to OK: G1 selfchecks fail"))


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv[1:])
    rows = []
    bad = 0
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
        if mid == "MU14":
            line = ("ok NO-OP %s" % why if ok
                    else "BAD %s reddens %r want []  %s" % (mid, red, why))
        else:
            line = ("ok   %s reddens %r   %s" % (mid, want, why) if ok
                    else "BAD %s reddens %r want %r  %s" % (mid, red, want, why))
        rows.append(line)
        print(line)
    if bad:
        line = "RUN FAIL %d mutants off their declared gate set" % bad
    else:
        line = "RUN PASS %d mutants, NO-OP MU14" % (len(MUTANTS) - 1)
    rows.append(line)
    print(line)
    if not args.selftest and not os.environ.get("B103_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(OUT, "w", encoding="utf-8") as fh:
            fh.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

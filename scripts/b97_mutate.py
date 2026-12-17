#!/usr/bin/env python3
"""B97 mutant harness (Tier B: one named killer per gate, plus a NO-OP).

Each mutant applies ONE defect in-process to the B97 campaign regression board
(a corrupted manifest pin, a classifier that ignores the digest or the exit
code, a self-check expectation flipped, a salted summary line, an emptied
known-drift ledger, a salted model/live digest, a corrupted counts pin) and
runs the same G0-G4 gates; a mutant must redden EXACTLY its declared gate set
and the NO-OP control must redden nothing.

The live board's 48 child-process accepts (~70 s) are exercised by the accept
itself, not per mutant: here the runner REPLAYS the committed capture table
(the 48 rung lines of evidence/b97_regress.txt) as synthetic child results, so
the stub reproduces the live 37 OK / 9 CHANGED / 2 FAIL composition and live
digest exactly; the three named self-check commands still run for real. No
evidence files are rewritten. Zero box, zero /proc, zero gdb.

  python3 -u scripts/b97_mutate.py
"""
import argparse
import copy
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import regress as B  # noqa: E402
from sim import regresscore as C  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
CAP_EVID = os.path.join(EVID, "b97_regress.txt")
ROW_RE = re.compile(
    r"^(OK|CHANGED|FAIL)\s+(B\d+) pin=([0-9a-f]{16}) got=(\S+) printed=(\S+) "
    r"gates=(\S+) rc=(-?\d+)")


def load_capture():
    """The 48 replay rows from the committed accept evidence (rung -> tuple)."""
    out = {}
    for ln in open(CAP_EVID, encoding="utf-8"):
        m = ROW_RE.match(ln)
        if m:
            out[m.group(2)] = m.groups()
    if len(out) != 48:
        raise SystemExit("capture table %s has %d rows, want 48" % (CAP_EVID, len(out)))
    return out


CAPTURE = load_capture()
BASE = {
    "MANIFEST_PIN": B.MANIFEST_PIN,
    "EXPECT_COUNTS": dict(B.EXPECT_COUNTS),
    "classify": C.classify,
    "summary_line": C.summary_line,
    "model_digest": C.model_digest,
    "live_digest": C.live_digest,
    "load_manifest": C.load_manifest,
    "SELFCHECKS": copy.deepcopy(C.SELFCHECKS),
    "run_one": C.run_one,
}


def reset():
    B.MANIFEST_PIN = BASE["MANIFEST_PIN"]
    B.EXPECT_COUNTS = dict(BASE["EXPECT_COUNTS"])
    C.classify = BASE["classify"]
    C.summary_line = BASE["summary_line"]
    C.model_digest = BASE["model_digest"]
    C.live_digest = BASE["live_digest"]
    C.load_manifest = BASE["load_manifest"]
    C.SELFCHECKS = copy.deepcopy(BASE["SELFCHECKS"])


def stub_runner(entry, timeout=C.TIMEOUT):
    """Replay the committed capture row for a manifest rung; run the three
    named self-check commands (rung B900) for real."""
    if entry.get("name"):
        return BASE["run_one"](entry, timeout)
    status, rung, _pin, got, printed, gates, rc = CAPTURE[entry["rung"]]
    word = "FAIL" if status == "FAIL" else "PASS"
    red = "  red=G2" if rung == "B56" else ""
    out = "%s %s: %s gates%s  digest %s\n" % (word, printed, gates, red, got)
    return {"rc": int(rc), "stdout": out, "timed_out": False, "sec": 0.01}


def gates():
    checks, _rows, _counts, _digest, _ld, _drift = B.evaluate(stub_runner)
    return {g: ok for g, ok, _row in checks}


def m1():
    B.MANIFEST_PIN = "0" * 16


def m2():
    orig = BASE["classify"]

    def wrap(rc, timed_out, stdout, entry):
        if rc == 0 and not timed_out:
            res = C.parse_result(stdout)
            if res is not None and res["word"] == "PASS":
                return "OK"
        return orig(rc, timed_out, stdout, entry)
    C.classify = wrap


def m3():
    orig = BASE["classify"]

    def wrap(rc, timed_out, stdout, entry):
        if rc != 0 and not timed_out:
            res = C.parse_result(stdout)
            if res is not None and res["word"] == "PASS" and res["digest"] == entry["pin"]:
                return "OK"
        return orig(rc, timed_out, stdout, entry)
    C.classify = wrap


def m4():
    C.SELFCHECKS[1]["expect"] = "OK"


def m5():
    C.SELFCHECKS[2]["expect"] = "OK"


def m6():
    orig = BASE["summary_line"]

    def wrap(rows, counts):
        c2 = dict(counts)
        c2["ok"] = c2.get("ok", 0) + 1
        return orig(rows, c2)
    C.summary_line = wrap


def m7():
    orig = BASE["load_manifest"]

    def wrap(path=C.MANIFEST):
        man = orig(path)
        man["known_drift"] = {}
        return man
    C.load_manifest = wrap


def m8():
    orig = BASE["model_digest"]

    def wrap(model):
        return C.sha16_bytes((orig(model) + "salt").encode())
    C.model_digest = wrap


def m9():
    pass


def m10():
    orig = BASE["live_digest"]

    def wrap(rows):
        return C.sha16_bytes((orig(rows) + "salt").encode())
    C.live_digest = wrap


def m11():
    B.EXPECT_COUNTS["ok"] = B.EXPECT_COUNTS["ok"] + 1


MUTANTS = [
    ("MU1", m1, ["G0", "G4"], "manifest pin corrupted: G0 manifest_sha pin and G4 shape fail"),
    ("MU2", m2, ["G1", "G2", "G3", "G4"],
     "classifier ignores digest mismatch (returns OK): G1 digest_moved, G2 corrupt pin, G3 re-derive, G4 self-check transcript fail"),
    ("MU3", m3, ["G1", "G2", "G4"],
     "classifier ignores nonzero exit when a PASS line matches the pin: G1 exit-nonzero, G2 exit-nonzero self-check, G4 transcript fail"),
    ("MU4", m4, ["G2", "G4"], "corrupt-pin self-check expectation flipped to OK: G2 + G4 model digest fail"),
    ("MU5", m5, ["G2", "G4"], "exit-nonzero self-check expectation flipped to OK: G2 + G4 model digest fail"),
    ("MU6", m6, ["G3"], "summary counts salted (+1 ok): G3 summary/tally check fails"),
    ("MU7", m7, ["G0", "G3", "G4"], "known_drift ledger emptied: G0 manifest sha, G3 ledger equality, G4 model digest fail"),
    ("MU8", m8, ["G4"], "model digest salted: G4 digest pin/x2 fails"),
    ("MU9", m9, [], "NO-OP: no defect applied, every gate must stay green"),
    ("MU10", m10, ["G4"], "live digest salted: G4 live pin check fails"),
    ("MU11", m11, ["G3"], "counts pin corrupted (ok+1): G3 counts_pin check fails"),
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
        if mid == "MU9":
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
        rows.append("RUN PASS %d mutants, NO-OP MU9" % (len(MUTANTS) - 1))
        print(rows[-1])
    if not args.selftest and not os.environ.get("B97_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "b97_mutate.txt"), "w") as f:
            f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

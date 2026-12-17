#!/usr/bin/env python3
"""B97 - campaign regression board (slice P55); Tier B (runnable accept +
discriminating assertions, named mutants in scripts/b97_mutate.py).

    python3 -u -m sim.regress
runs every settled v2 rung's accept command from data/regress_manifest.json
(48 rungs B42-B93, short per-rung timeout 30 s), classifies each one
OK / CHANGED / FAIL against its recorded PASS digest, prints one line per rung
and summary counts, writes evidence/b97_regress.txt, and prints
`PASS B97: <n>/<n> gates  digest <hex16>`.
No box, no /proc, no gdb, no game-binary load.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import regresscore as C  # noqa: E402

MANIFEST_PIN = "be03a096fc89607f"
DIGEST_PIN = "1bc9caf8dae6b694"
LIVE_PIN = "fed0b5deada0e14b"
EXPECT_COUNTS = {"ok": 37, "changed": 9, "fail": 2}
EXPECT_DRIFT = 11
EXPECT_GATES_STATED = 46
# the 48 settled rungs with a NEXT_PROMPT result line in 42..93 (B43/B57/B70/B78 have none)
EXPECT_SPAN = tuple("B%d" % n for n in range(42, 94) if n not in (43, 57, 70, 78))
MANIFEST_PATH = C.MANIFEST


def gate_g0(man):
    np_txt = open(C.NEXT_PROMPT, encoding="utf-8").read()
    parsed = {}
    for ln in np_txt.splitlines():
        m = re.match(r"^- B(\d+)(?:\(P\d+\))?:\s*(.*)$", ln)
        if not m:
            continue
        rest = m.group(2)
        d = re.search(r"\b([0-9a-f]{16})\b", rest)
        g = re.search(r"\b(\d+)/(\d+)\b", rest)
        parsed["B" + m.group(1)] = (d.group(1) if d else None,
                                    ("%s/%s" % (g.group(1), g.group(2))) if g else None)
    rungs = man.get("rungs", [])
    ids = [e.get("rung") for e in rungs]
    uniq = len(set(ids)) == len(ids)
    # the manifest snapshot is the settled span B42..B93 minus the 4 rungs with no
    # NEXT_PROMPT result line (B43/B57/B70/B78): exactly the 48 EXPECT_SPAN ids
    span_ok = sorted(ids, key=lambda x: int(x[1:])) == list(EXPECT_SPAN)
    # NEXT_PROMPT lines OUTSIDE the snapshot: the board's own B97 result line and
    # any later settled rung (B94+) - declared outside the snapshot, never a manifest gap
    outside = sorted(set(parsed) - set(ids), key=lambda x: int(x[1:]))
    out_ok = all(int(r[1:]) > 93 for r in outside) and "B97" in outside
    self_ok = ("B97" in parsed and parsed["B97"][0] == DIGEST_PIN
               and parsed["B97"][1] == "5/5")
    keys_ok = (set(ids) <= set(parsed) and len(rungs) == 48 and span_ok
               and out_ok and self_ok)
    dig_ok = all(e.get("pin") == parsed.get(e["rung"], (None, None))[0] for e in rungs)
    stated = [e["rung"] for e in rungs if parsed.get(e["rung"], (None, None))[1] is not None]
    gates_ok = (len(stated) == EXPECT_GATES_STATED
                and all(parsed[r][1] == next(e["gates"] for e in rungs if e["rung"] == r)
                        for r in stated))
    cmd_ok = True
    ev_ok = True
    for e in rungs:
        c = e.get("cmd") or []
        if (len(c) < 4 or c[0] != "python3" or c[1] != "-u" or c[2] != "-m"
                or not c[3].startswith("sim.") or e.get("module") != c[3]
                or not os.path.isfile(os.path.join(ROOT, c[3].replace(".", "/") + ".py"))):
            cmd_ok = False
        if not os.path.isfile(os.path.join(ROOT, e.get("evidence", ""))):
            ev_ok = False
    drift = man.get("known_drift", {})
    drift_ok = (isinstance(drift, dict) and len(drift) == EXPECT_DRIFT
                and all(k in set(ids) and isinstance(v, str) and v for k, v in drift.items()))
    ok = (man.get("board") == C.BOARD_TAG and C.manifest_sha(man) == MANIFEST_PIN
          and uniq and keys_ok and dig_ok and gates_ok and cmd_ok and ev_ok and drift_ok)
    row = ("g0 manifest_sha=%s pin=%s rungs=%d span=%s nextprompt=%d outside=%d self=%s "
           "unique=%s digests=%s gates_stated=%d/%d gates=%s cmd=%s ev=%s drift=%d/%d "
           "drift_ok=%s ok=%s"
           % (C.manifest_sha(man), MANIFEST_PIN, len(rungs), span_ok, len(parsed),
              len(outside), self_ok, uniq, dig_ok, len(stated), len(rungs), gates_ok,
              cmd_ok, ev_ok, len(drift), EXPECT_DRIFT, drift_ok, ok))
    return ok, row


def gate_g1():
    P, Q = "a" * 16, "0" * 16
    E = {"rung": "B900", "pin": P}
    cases = (
        ("ok", 0, False, "PASS B900: 5/5 gates  digest " + P, E, "OK"),
        ("digest_moved", 0, False, "PASS B900: 5/5 gates  digest " + Q, E, "CHANGED"),
        ("rung_superseded", 0, False, "PASS B901: 5/5 gates  digest " + P, E, "CHANGED"),
        ("exit_nonzero_pass_line", 3, False, "PASS B900: 5/5 gates  digest " + P, E, "FAIL"),
        ("no_pass_line", 0, False, "no board line here\n", E, "FAIL"),
        ("timeout", None, True, "", E, "FAIL"),
        ("malformed_gates", 0, False, "PASS B900: five/five gates  digest " + P, E, "FAIL"),
        ("fail_word_rc0", 0, False, "FAIL B900: 5/5 gates  digest " + P, E, "FAIL"),
    )
    bad = []
    for name, rc, to, out, ent, want in cases:
        got = C.classify(rc, to, out, ent)
        if got != want:
            bad.append("%s:%s!=%s" % (name, got, want))
    ok = not bad
    return ok, "g1 cases=%d mism=%d %s" % (len(cases), len(bad), ",".join(bad) or "all-ok")


def gate_g2(runner):
    sc = C.selfchecks(runner)
    names = [s["name"] for s in sc]
    bad = [s["name"] for s in sc if not s["ok"]]
    want_names = ["control_ok", "corrupt_pin_changed", "exit_nonzero_fail"]
    ok = (names == want_names and not bad
          and sc[1]["expect"] == "CHANGED" and sc[2]["expect"] == "FAIL"
          and sc[1]["got"] == "CHANGED" and sc[2]["got"] == "FAIL")
    row = "g2 selfchecks=%d %s ok=%s" % (
        len(sc), " ".join("%s=%s" % (s["name"], s["got"]) for s in sc), ok)
    return ok, row, sc


def _derive(entry, raw):
    """Gate-local re-derivation of the status from a raw capture (own regex)."""
    if raw["timed_out"] or raw["rc"] != 0:
        return "FAIL"
    lines = [l for l in raw["stdout"].splitlines()
             if re.match(r"^(PASS|FAIL) B\d+:", l)]
    if not lines:
        return "FAIL"
    m = re.match(r"^PASS (B\d+): (\d+)/(\d+) gates\b.*?\bdigest ([0-9a-f]{16})\b",
                 lines[-1])
    if not m:
        return "FAIL"
    if m.group(4) != entry["pin"]:
        return "CHANGED"
    if m.group(1) != entry["rung"]:
        return "CHANGED"
    return "OK"


def gate_g3(man, runner):
    raws = C.execute(man, runner)
    rows, counts = C.classify_board(man, raws)
    entries = man["rungs"]
    mism = sum(1 for e, r, raw in zip(entries, rows, raws)
               if _derive(e, raw) != r["status"])
    legal = all(r["status"] in ("OK", "CHANGED", "FAIL") for r in rows)
    tally = {"ok": 0, "changed": 0, "fail": 0}
    for r in rows:
        tally[r["status"].lower()] += 1
    sl = C.summary_line(rows, counts)
    sum_ok = (counts == tally and
              sl == "SUMMARY rungs=%d ok=%d changed=%d fail=%d"
              % (len(rows), tally["ok"], tally["changed"], tally["fail"]))
    counts_ok = (counts == EXPECT_COUNTS and sum_ok)
    ledger = C.ledger_ok(rows, man["known_drift"])
    non = sorted(r["rung"] for r in rows if r["status"] != "OK")
    ledger_eq = non == sorted(man["known_drift"])
    floor = counts["ok"] >= len(rows) - len(man["known_drift"])
    probe_rows = rows + [{"rung": "B999", "status": "FAIL"}]
    probe_bad = C.ledger_ok(probe_rows, man["known_drift"])
    rows2, counts2 = C.classify_board(man, raws)
    x2 = (rows == rows2 and counts == counts2)
    ok = (len(rows) == len(entries) == 48 and len(raws) == 48 and mism == 0
          and legal and counts_ok and ledger and ledger_eq and floor
          and not probe_bad and x2)
    row = ("g3 rungs=%d ok=%d changed=%d fail=%d derived_mism=%d legal=%s "
           "counts_pin=%s summary=%s ledger_ok=%s ledger_eq=%s ok_floor=%s "
           "new_red_probe=%s x2=%s ok=%s"
           % (len(rows), counts["ok"], counts["changed"], counts["fail"], mism,
              legal, counts_ok, sum_ok, ledger, ledger_eq, floor,
              "caught" if not probe_bad else "MISSED", x2, ok))
    return ok, row, rows, counts, raws


def gate_g4(man, sc, rows, runner):
    m1 = C.build_model(man, sc)
    d1 = C.model_digest(m1)
    sc2 = C.selfchecks(runner)
    m2 = C.build_model(man, sc2)
    d2 = C.model_digest(m2)
    rd = json.loads(C.canonical(m1))
    shape = (rd.get("board") == C.MODEL_TAG and rd.get("manifest_sha16") == MANIFEST_PIN
             and len(rd.get("rungs", [])) == 48 and len(rd.get("selfchecks", [])) == 3
             and rd.get("known_drift") == man["known_drift"])
    ld = C.live_digest(rows)
    ok = (d1 == d2 and d1 == DIGEST_PIN and shape and ld == LIVE_PIN)
    row = ("g4 digest1=%s digest2=%s pin=%s x2=%s shape=%s live_digest=%s "
           "live_pin=%s ok=%s"
           % (d1, d2, DIGEST_PIN, d1 == d2, shape, ld, LIVE_PIN, ok))
    return ok, row, d1, ld


def evaluate(runner=None):
    runner = runner or C.run_one
    man = C.load_manifest(MANIFEST_PATH)
    checks = []
    try:
        ok, row = gate_g0(man)
    except Exception as e:
        ok, row = False, "g0 EXC %r" % e
    checks.append(("G0", ok, row))
    try:
        ok, row = gate_g1()
    except Exception as e:
        ok, row = False, "g1 EXC %r" % e
    checks.append(("G1", ok, row))
    try:
        ok, row, sc = gate_g2(runner)
    except Exception as e:
        ok, row, sc = False, "g2 EXC %r" % e, []
    checks.append(("G2", ok, row))
    try:
        ok, row, rows, counts, _raws = gate_g3(man, runner)
    except Exception as e:
        ok, row, rows, counts = False, "g3 EXC %r" % e, [], {"ok": 0, "changed": 0, "fail": 0}
    checks.append(("G3", ok, row))
    try:
        ok, row, digest, ld = gate_g4(man, sc, rows, runner)
    except Exception as e:
        ok, row, digest, ld = False, "g4 EXC %r" % e, "", ""
    checks.append(("G4", ok, row))
    return checks, rows, counts, digest, ld, man.get("known_drift", {})


def main(argv=None):
    checks, rows, counts, digest, ld, drift = evaluate()
    os.makedirs(os.path.dirname(C.EVID_TXT), exist_ok=True)
    with open(C.EVID_TXT, "w", encoding="utf-8") as fh:
        for g, o, _row in checks:
            fh.write("%s %s\n" % (g, "PASS" if o else "FAIL"))
        fh.write("MODEL DIGEST %s\n" % digest)
        fh.write("LIVE DIGEST %s\n" % ld)
        fh.write("BUDGET rungs=%d timeout_per_rung=%.0fs sequential_cap=%.0fs\n"
                 % (len(rows), C.TIMEOUT, len(rows) * C.TIMEOUT))
        for r in rows:
            fh.write(C.row_line(r, drift) + "\n")
        fh.write(C.summary_line(rows, counts) + "\n")
        fh.write("\n".join(row for _g, _o, row in checks) + "\n")
        fh.write("digest %s\n" % digest)
    for r in rows:
        print(C.row_line(r, drift))
    print(C.summary_line(rows, counts))
    for _g, _o, row in checks:
        print(row)
    n_ok = sum(1 for _g, o, _r in checks if o)
    good = n_ok == len(checks)
    print(("PASS B97: %d/%d gates  digest %s" if good else
           "FAIL B97: %d/%d gates  digest %s") % (n_ok, len(checks), digest))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""B103 - regression drift triage (slice P61) over the B97 campaign board;
Tier B (runnable accept + discriminating assertions, named mutants in
scripts/b103_mutate.py).

    python3 -u -m sim.regress
reads the FROZEN pre-B103 state (data/regress_manifest_b97.json canonical sha16
be03a096fc89607f and evidence/b97_regress.txt lines 9-57, sha16
a835aa5053ac93db), derives a disposition for every one of the 11 known_drift
rows from that recorded pin-vs-live comparison (never by rewriting pins first),
checks the updated manifest/board against it (stale pins updated, autosave rows
environment-dependent, 0 unexplained), prints PASS B103 and writes
evidence/b103_drift.txt. No box, no /proc, no gdb, no game-binary load.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import regresscore as C  # noqa: E402

MANIFEST_PIN = C.FROZEN_MANIFEST_PIN
FROZEN_TABLE_SHA = C.FROZEN_TABLE_SHA
DIGEST_PIN = "195261c7dac6917b"
LIVE_PIN = "6d6346881f2e6c02"
TABLE_PIN = "fbaa5038a83e276e"
EXPECT_COUNTS = {"ok": 43, "changed": 3, "fail": 2}
EXPECT_DISPOSITION_COUNTS = {"stale-pin": 6, "stale-pin-superseded": 3,
                             "environment-clobbered": 2, "unexplained": 0}
EXPECT_DRIFT = 5
EXPECT_GATES_STATED = 46
EXPECT_SELF_GATES = "6/6"
STALE = ("B45", "B53", "B58", "B64", "B65", "B67")
SUPERSEDED = C.SUPERSEDED                 # B60->B66, B62->B68, B63->B64
ENV = ("B49", "B56")
ENV_YEARS = [2168, 2169, 2170, 2171, 2172]
ENV_SE_DIGEST = "9a574116c6fb750d"
EXPECT_SPAN = tuple("B%d" % n for n in range(42, 94) if n not in (43, 57, 70, 78))
MANIFEST_PATH = C.MANIFEST
FROZEN_MANIFEST_PATH = C.FROZEN_MANIFEST
CITE_RE = re.compile(r"(evidence/[\w./-]+):(\d+)")


def parse_nextprompt():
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
    return parsed


def _derive(entry, raw):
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


def gate_g0(man, frozen_man, frozen):
    parsed = parse_nextprompt()
    frungs = frozen_man.get("rungs", [])
    fids = [e["rung"] for e in frungs]
    span_ok = sorted(fids, key=lambda x: int(x[1:])) == list(EXPECT_SPAN)
    fsha = C.manifest_sha(frozen_man)
    fdrift = frozen_man.get("known_drift", {})
    frozen_ok = (frozen_man.get("board") == C.BOARD_TAG and fsha == MANIFEST_PIN
                 and len(frungs) == 48 and span_ok and len(fdrift) == 11
                 and all(isinstance(v, str) and v for v in fdrift.values()))
    table_ok = (frozen["sha16"] == FROZEN_TABLE_SHA
                and frozen["summary"] == C.FROZEN_SUMMARY
                and len(frozen["rows"]) == 48
                and sorted(r for r, v in frozen["rows"].items()
                           if v["status"] != "OK") == sorted(fdrift))
    line_ok = all(frozen["rows"].get(r, {}).get("line") == ln
                  for r, ln in C.FROZEN_DRIFT_LINES.items())
    fpins_ok = all(frozen["rows"].get(e["rung"], {}).get("pin") == e["pin"]
                   for e in frungs)
    np_dig_ok = all(e.get("pin") == parsed.get(e["rung"], (None, None))[0]
                    for e in frungs)
    stated = [e["rung"] for e in frungs
              if parsed.get(e["rung"], (None, None))[1] is not None]
    np_gates_ok = (len(stated) == EXPECT_GATES_STATED
                   and all(parsed[r][1] == next(e["gates"] for e in frungs
                                                if e["rung"] == r)
                           for r in stated))
    outside = sorted(set(parsed) - set(fids), key=lambda x: int(x[1:]))
    out_ok = (all(int(r[1:]) > 93 for r in outside)
              and "B97" in outside and "B103" in outside)
    self_ok = (parsed.get("B103", (None, None))[0] == DIGEST_PIN
               and parsed.get("B103", (None, None))[1] == EXPECT_SELF_GATES)
    # current manifest: identical structure/cmds to frozen; pins applied per rule
    rungs = man.get("rungs", [])
    ids = [e.get("rung") for e in rungs]
    uniq = len(set(ids)) == len(ids)
    fmap = {e["rung"]: e for e in frungs}
    same_meta = (set(ids) == set(fids) and len(rungs) == 48
                 and sorted(ids, key=lambda x: int(x[1:])) == list(EXPECT_SPAN)
                 and all(e.get("cmd") == fmap[e["rung"]]["cmd"]
                         and e.get("module") == fmap[e["rung"]]["module"]
                         and e.get("evidence") == fmap[e["rung"]]["evidence"]
                         and e.get("gates") == fmap[e["rung"]]["gates"]
                         for e in rungs))
    pin_ok = True
    for e in rungs:
        r = e["rung"]
        fr = frozen["rows"][r]
        # applied-pin rule straight from the frozen comparison (no literal class lists)
        want = fr["got"] if fr["status"] == "CHANGED" else fmap[r]["pin"]
        if e.get("pin") != want:
            pin_ok = False
    drift = man.get("known_drift", {})
    drift_keys = sorted(drift)
    drift_want = sorted(r for r in frozen_man["known_drift"]
                        if frozen["rows"][r]["status"] == "FAIL"
                        or frozen["rows"][r]["printed"] != r)
    drift_ok = (drift_keys == drift_want and len(drift) == EXPECT_DRIFT
                and all(isinstance(v, str) and v for v in drift.values()))
    cmd_ok = ev_ok = True
    for e in rungs:
        c = e.get("cmd") or []
        if (len(c) < 4 or c[0] != "python3" or c[1] != "-u" or c[2] != "-m"
                or not c[3].startswith("sim.") or e.get("module") != c[3]
                or not os.path.isfile(os.path.join(ROOT, c[3].replace(".", "/") + ".py"))):
            cmd_ok = False
        if not os.path.isfile(os.path.join(ROOT, e.get("evidence", ""))):
            ev_ok = False
    ok = (frozen_ok and table_ok and line_ok and fpins_ok and np_dig_ok
          and np_gates_ok and out_ok and self_ok and man.get("board") == C.BOARD_TAG
          and uniq and same_meta and pin_ok and drift_ok and cmd_ok and ev_ok)
    row = ("g0 frozen_sha=%s frozen_table=%s rungs=48 span=%s nextprompt=%d "
           "outside=%d self=%s frozen_ok=%s table_ok=%s lines_ok=%s np_pins=%s "
           "gates_stated=%d/48 same_meta=%s pins_applied=%s drift=%d/%d "
           "drift_ok=%s ok=%s"
           % (fsha, frozen["sha16"], span_ok, len(parsed), len(outside),
              self_ok, frozen_ok, table_ok, line_ok, np_dig_ok and np_gates_ok,
              len(stated), same_meta, pin_ok, len(drift), EXPECT_DRIFT, drift_ok, ok))
    return ok, row


def gate_g1(runner):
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
    sc = C.selfchecks(runner)
    names = [s["name"] for s in sc]
    sc_bad = [s["name"] for s in sc if not s["ok"]]
    want_names = ["control_ok", "corrupt_pin_changed", "exit_nonzero_fail"]
    sc_ok = (names == want_names and not sc_bad
             and sc[1]["expect"] == "CHANGED" and sc[2]["expect"] == "FAIL"
             and sc[1]["got"] == "CHANGED" and sc[2]["got"] == "FAIL")
    ok = not bad and sc_ok
    row = ("g1 cases=%d mism=%d %s selfchecks=%d %s self_ok=%s ok=%s"
           % (len(cases), len(bad), ",".join(bad) or "all-ok", len(sc),
              " ".join("%s=%s" % (s["name"], s["got"]) for s in sc),
              sc_ok, ok))
    return ok, row


def _cites_resolve(citation):
    hits = CITE_RE.findall(citation or "")
    if not hits:
        return False
    for path, ln in hits:
        p = os.path.join(ROOT, path)
        if not os.path.isfile(p):
            return False
        n = sum(1 for _ in open(p, encoding="utf-8", errors="replace"))
        if int(ln) < 1 or int(ln) > n:
            return False
    return True


def gate_g2(frozen_man, frozen, man, cause):
    dispos = C.derive_dispositions(frozen_man, frozen, cause)
    counts = C.count_dispositions(dispos)
    tdig = C.table_digest(dispos)
    fmap = {e["rung"]: e for e in frozen_man["rungs"]}
    mmap = {e["rung"]: e for e in man["rungs"]}
    ok_rows = (len(dispos) == 11
               and sorted(d["rung"] for d in dispos) == sorted(frozen_man["known_drift"])
               and counts == EXPECT_DISPOSITION_COUNTS)
    pin_ok = line_ok = cite_ok = appl_ok = True
    for d in dispos:
        r = d["rung"]
        if d["frozen_pin"] != fmap[r]["pin"]:
            pin_ok = False
        if d["frozen_line"] != C.FROZEN_DRIFT_LINES[r]:
            line_ok = False
        if not _cites_resolve(d["citation"]):
            cite_ok = False
        if d["disposition"] in ("stale-pin", "stale-pin-superseded"):
            if d["updated_pin"] != d["frozen_got"]:
                pin_ok = False
        elif d["disposition"] == "environment-clobbered":
            if d["updated_pin"] != d["frozen_pin"]:
                pin_ok = False
        else:
            pin_ok = False
        if mmap.get(r, {}).get("pin") != d["updated_pin"]:
            appl_ok = False
    for e in man["rungs"]:
        if e["rung"] not in frozen_man["known_drift"]:
            if e["pin"] != fmap[e["rung"]]["pin"]:
                appl_ok = False
    # independence probe: poisoned current-manifest loader must not be called
    _orig_load = C.load_manifest

    def _boom(*a, **k):
        raise RuntimeError("derive read the current manifest")
    C.load_manifest = _boom
    try:
        d_ind = C.derive_dispositions(frozen_man, frozen, cause)
    finally:
        C.load_manifest = _orig_load
    same_probe = (C.table_digest(dispos) == C.table_digest(d_ind))
    # frozen-state probe: changing a DRIFT row's frozen manifest pin flips it unexplained
    pm = json.loads(C.canonical(frozen_man))
    for e in pm["rungs"]:
        if e["rung"] == "B45":
            e["pin"] = "0" * 16
    d_fp = C.derive_dispositions(pm, frozen, cause)
    fp = {r["rung"]: r for r in d_fp}
    frozen_probe = (fp["B45"]["disposition"] == "unexplained"
                    and C.count_dispositions(d_fp)["stale-pin"]
                    == EXPECT_DISPOSITION_COUNTS["stale-pin"] - 1)
    # unexplained probe: an unrecognized frozen status must be reported unexplained
    weird = json.loads(C.canonical(frozen))
    rows2 = json.loads(C.canonical(frozen["rows"]))
    rows2["B45"]["status"] = "WEIRD"
    weird["rows"] = rows2
    d_weird = C.derive_dispositions(frozen_man, weird, cause)
    weird_caught = C.count_dispositions(d_weird).get("unexplained", 0) >= 1
    counts_ok = (counts.get("unexplained") == 0 and weird_caught
                 and C.count_dispositions(d_weird)["stale-pin"]
                 == EXPECT_DISPOSITION_COUNTS["stale-pin"] - 1)
    ok = (ok_rows and pin_ok and line_ok and cite_ok and appl_ok
          and same_probe and frozen_probe and counts_ok and tdig == TABLE_PIN)
    row = ("g2 rows=%d counts=%s table_digest=%s pin=%s pin_ok=%s lines_ok=%s "
           "cites_ok=%s applied=%s frozen_probe=%s weird_caught=%s ok=%s"
           % (len(dispos),
              ",".join("%s=%d" % (k, counts[k]) for k in sorted(counts)),
              tdig, TABLE_PIN, pin_ok, line_ok, cite_ok, appl_ok, frozen_probe,
              weird_caught, ok))
    return ok, row, dispos, counts, tdig


def gate_g3(man, runner, dispos, cause, frozen):
    raws = C.execute(man, runner)
    rows, counts = C.classify_board(man, raws)
    mism = sum(1 for e, r, raw in zip(man["rungs"], rows, raws)
               if _derive(e, raw) != r["status"])
    dmap = {d["rung"]: d for d in dispos}
    rmap = {r["rung"]: r for r in rows}
    dispos_ok = (len(dispos) == 11
                 and sorted(dmap) == sorted(list(STALE) + list(SUPERSEDED)
                                            + list(ENV)))
    bad = []
    for rung, d in dmap.items():
        r = rmap.get(rung)
        if r is None:
            bad.append(rung + ":missing")
            continue
        if d["disposition"] == "stale-pin":
            if not (r["status"] == "OK" and r["got"] == d["updated_pin"]
                    and r["pin"] == d["updated_pin"]):
                bad.append(rung + ":not-ok")
        elif d["disposition"] == "stale-pin-superseded":
            succ = SUPERSEDED.get(rung)
            if not (succ and r["status"] == "CHANGED" and r["printed"] == succ
                    and r["got"] == d["updated_pin"]
                    and r["pin"] == d["updated_pin"]):
                bad.append(rung + ":superseded")
        elif d["disposition"] == "environment-clobbered":
            if not (r["status"] == "FAIL" and r["gates"] == d["frozen_gates"]
                    and r["rc"] == d["frozen_rc"]
                    and r["pin"] == d["updated_pin"]):
                bad.append(rung + ":env")
    legal = all(r["status"] in ("OK", "CHANGED", "FAIL") for r in rows)
    ledger = C.ledger_ok(rows, man["known_drift"])
    non = sorted(r["rung"] for r in rows if r["status"] != "OK")
    ledger_eq = non == sorted(man["known_drift"]) == sorted(list(SUPERSEDED) + list(ENV))
    probe_rows = rows + [{"rung": "B999", "status": "FAIL"}]
    probe_bad = C.ledger_ok(probe_rows, man["known_drift"])
    # reverted-pin probe: a stale-pin row left at its frozen pin is CHANGED
    old_pin_entry = {"rung": "B45", "pin": frozen["rows"]["B45"]["pin"]}
    raw45 = next(raw for e, raw in zip(man["rungs"], raws) if e["rung"] == "B45")
    revert_caught = C.classify(raw45["rc"], raw45["timed_out"], raw45["stdout"],
                               old_pin_entry) == "CHANGED"
    rows2, counts2 = C.classify_board(man, raws)
    x2 = rows == rows2 and counts == counts2
    ld = C.live_digest(rows)
    ok = (len(rows) == 48 and len(raws) == 48 and mism == 0 and legal
          and counts == EXPECT_COUNTS and dispos_ok and not bad and ledger
          and ledger_eq and not probe_bad and revert_caught and x2
          and ld == LIVE_PIN)
    row = ("g3 rungs=%d ok=%d changed=%d fail=%d derived_mism=%d dispos_ok=%s "
           "bad=%s counts=%s ledger=%s ledger_eq=%s new_red=%s "
           "revert_probe=%s x2=%s live=%s live_pin=%s ok=%s"
           % (len(rows), counts.get("ok", 0), counts.get("changed", 0),
              counts.get("fail", 0), mism, dispos_ok, ",".join(bad) or "none",
              counts == EXPECT_COUNTS, ledger, ledger_eq,
              "caught" if not probe_bad else "MISSED",
              "caught" if revert_caught else "MISSED", x2, ld, LIVE_PIN, ok))
    return ok, row, rows, counts


def gate_g4(cause):
    slots = cause["slots"]
    exists = all(slots[n].get("exists") for n in (5, 4, 3, 2, 1))
    after = all(slots[n].get("after_clobber") for n in (5, 4, 3, 2, 1))
    years = cause["years"]
    years_ok = years == ENV_YEARS and years != C.EXPECTED_YEARS
    sig_ok = cause["sig_hits"] == 0
    corpus_ok = (cause["n_saves"] == 17 and cause["n_rows"] == 136)
    se_ok = (cause["se_digest"] == ENV_SE_DIGEST
             and cause["se_digest"] != cause["se_digest_expected"])
    clob = cause["clobbered"] is True
    ok = exists and after and years_ok and sig_ok and corpus_ok and se_ok and clob
    row = ("g4 slots=%s after_20261216=%s years=%s expected=%s sig_hits=%d "
           "corpus=%d/%d se_digest=%s expected=%s clobbered=%s ok=%s"
           % (",".join(str(n) for n in (5, 4, 3, 2, 1)), after,
              ",".join(str(y) for y in years),
              ",".join(str(y) for y in C.EXPECTED_YEARS), cause["sig_hits"],
              cause["n_saves"], cause["n_rows"], cause["se_digest"],
              cause["se_digest_expected"], clob, ok))
    return ok, row


def gate_g5(frozen_man, frozen, man, counts, cause, runner):
    cause2 = C.corpus_cause()
    d1 = C.derive_dispositions(frozen_man, frozen, cause)
    d2 = C.derive_dispositions(frozen_man, frozen, cause2)
    b1 = C.build_triage_blob(frozen_man, frozen, d1, man, counts, cause)
    b2 = C.build_triage_blob(frozen_man, frozen, d2, man, counts, cause2)
    dg1 = C.triage_digest(b1)
    dg2 = C.triage_digest(b2)
    rd = json.loads(C.canonical(b1))
    shape = (rd.get("triage") == C.TRIAGE_TAG
             and rd.get("frozen_manifest_sha16") == MANIFEST_PIN
             and rd.get("frozen_table_sha16") == FROZEN_TABLE_SHA
             and rd.get("manifest_sha16") == C.manifest_sha(man)
             and rd.get("counts") == EXPECT_DISPOSITION_COUNTS
             and rd.get("live_counts") == EXPECT_COUNTS
             and len(rd.get("dispositions", [])) == 11
             and all(set(r) == set(C.DISPOSITION_FIELDS)
                     for r in rd.get("dispositions", []))
             and rd.get("env_cause", {}).get("clobbered") is True
             and rd.get("env_cause", {}).get("years") == ENV_YEARS)
    ok = dg1 == dg2 and dg1 == DIGEST_PIN and shape
    row = ("g5 digest1=%s digest2=%s pin=%s x2=%s shape=%s ok=%s"
           % (dg1, dg2, DIGEST_PIN, dg1 == dg2, shape, ok))
    return ok, row, dg1


def evaluate(runner=None):
    runner = runner or C.run_one
    man = C.load_manifest(MANIFEST_PATH)
    frozen_man = C.load_manifest(FROZEN_MANIFEST_PATH)
    frozen = C.parse_frozen_table()
    cause = C.corpus_cause()
    checks = []
    try:
        ok, row = gate_g0(man, frozen_man, frozen)
    except Exception as e:
        ok, row = False, "g0 EXC %r" % e
    checks.append(("G0", ok, row))
    try:
        ok, row = gate_g1(runner)
    except Exception as e:
        ok, row = False, "g1 EXC %r" % e
    checks.append(("G1", ok, row))
    try:
        ok, row, dispos, dcounts, tdig = gate_g2(frozen_man, frozen, man, cause)
    except Exception as e:
        ok, row, dispos, dcounts, tdig = False, "g2 EXC %r" % e, [], {}, ""
    checks.append(("G2", ok, row))
    try:
        ok, row, rows, counts = gate_g3(man, runner, dispos, cause, frozen)
    except Exception as e:
        ok, row, rows, counts = False, "g3 EXC %r" % e, [], {"ok": 0, "changed": 0, "fail": 0}
    checks.append(("G3", ok, row))
    try:
        ok, row = gate_g4(cause)
    except Exception as e:
        ok, row = False, "g4 EXC %r" % e
    checks.append(("G4", ok, row))
    try:
        ok, row, digest = gate_g5(frozen_man, frozen, man, counts, cause, runner)
    except Exception as e:
        ok, row, digest = False, "g5 EXC %r" % e, ""
    checks.append(("G5", ok, row))
    return (checks, rows, counts, digest, dispos, dcounts, tdig, cause)


def main(argv=None):
    (checks, rows, counts, digest, dispos, dcounts, tdig, cause) = evaluate()
    os.makedirs(os.path.dirname(C.EVID_DRIFT), exist_ok=True)
    out = []
    for g, o, _row in checks:
        out.append("%s %s" % (g, "PASS" if o else "FAIL"))
    out.append("FROZEN MANIFEST %s pin %s rungs=48 drift=11"
               % (C.manifest_sha(C.load_manifest(FROZEN_MANIFEST_PATH)), MANIFEST_PIN))
    out.append("FROZEN TABLE %s pin %s summary_line=57"
               % (C.parse_frozen_table()["sha16"], FROZEN_TABLE_SHA))
    out.append("DISPOSITION COUNTS %s"
               % " ".join("%s=%d" % (k, dcounts.get(k, 0))
                          for k in ("stale-pin", "stale-pin-superseded",
                                    "environment-clobbered", "unexplained")))
    out.append("DISPOSITION TABLE DIGEST %s" % tdig)
    for d in dispos:
        out.append("DISP %s frozen_line=%d %s pin=%s got=%s printed=%s gates=%s rc=%s "
                   "-> %s updated_pin=%s | %s | cite %s"
                   % (d["rung"], d["frozen_line"], d["frozen_status"],
                      d["frozen_pin"], d["frozen_got"], d["frozen_printed"],
                      d["frozen_gates"], d["frozen_rc"], d["disposition"],
                      d["updated_pin"], d["justification"], d["citation"]))
    out.append("")
    man = C.load_manifest(MANIFEST_PATH)
    drift = man.get("known_drift", {})
    for r in rows:
        out.append(C.row_line(r, drift))
    out.append(C.summary_line(rows, counts))
    out.append("")
    for _g, _o, row in checks:
        out.append(row)
    out.append("digest %s" % digest)
    n_ok = sum(1 for _g, o, _r in checks if o)
    good = n_ok == len(checks) and bool(digest)
    pass_line = (("PASS B103: %d/%d gates  digest %s" if good else
                  "FAIL B103: %d/%d gates  digest %s")
                 % (n_ok, len(checks), digest))
    out.append(pass_line)
    with open(C.EVID_DRIFT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    for d in dispos:
        print("DISP %s %s -> %s updated_pin=%s"
              % (d["rung"], d["frozen_status"], d["disposition"], d["updated_pin"]))
    for r in rows:
        print(C.row_line(r, drift))
    print(C.summary_line(rows, counts))
    for _g, _o, row in checks:
        print(row)
    print(pass_line)
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

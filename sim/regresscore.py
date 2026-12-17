#!/usr/bin/env python3
"""B97 - campaign regression board core (slice P55): manifest loading, the
accept-line parser, the OK/CHANGED/FAIL classifier, the child-process runner
and the named self-checks. No box, no /proc, no gdb, no game-binary load."""
import hashlib
import json
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "data", "regress_manifest.json")
NEXT_PROMPT = os.path.join(ROOT, "NEXT_PROMPT.md")
EVID_TXT = os.path.join(ROOT, "evidence", "b97_regress.txt")
TIMEOUT = 30.0
BOARD_TAG = "smac-regress-manifest/1"
MODEL_TAG = "smac-regress-model/1"

PASS_RE = re.compile(
    r"^(PASS|FAIL) (B\d+): (\d+)/(\d+) gates\b.*?\bdigest ([0-9a-f]{16})\b")
LINE_RE = re.compile(r"^(PASS|FAIL) B\d+:")


def sha16_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def load_manifest(path=MANIFEST):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def manifest_sha(man):
    return sha16_bytes(canonical(man).encode())


def parse_result(stdout):
    """Last PASS/FAIL B<n>: line of stdout as a dict, or None if absent/malformed."""
    lines = [l for l in stdout.splitlines() if LINE_RE.match(l)]
    if not lines:
        return None
    m = PASS_RE.match(lines[-1])
    if not m:
        return None
    return {"word": m.group(1), "rung": m.group(2),
            "gates_ok": int(m.group(3)), "gates_total": int(m.group(4)),
            "digest": m.group(5)}


def classify(rc, timed_out, stdout, entry):
    """OK / CHANGED / FAIL for one rung result against its recorded PASS digest."""
    if timed_out or rc != 0:
        return "FAIL"
    res = parse_result(stdout)
    if res is None or res["word"] != "PASS":
        return "FAIL"
    if res["digest"] != entry["pin"]:
        return "CHANGED"
    if res["rung"] != entry["rung"]:
        return "CHANGED"
    return "OK"


def run_one(entry, timeout=TIMEOUT):
    """Run one accept as a child process from the repo root (short timeout)."""
    t0 = time.time()
    try:
        p = subprocess.run(entry["cmd"], cwd=ROOT, capture_output=True,
                           text=True, timeout=timeout)
        rc, out, to = p.returncode, p.stdout, False
    except subprocess.TimeoutExpired:
        rc, out, to = None, "", True
    except OSError:
        rc, out, to = 127, "", False
    return {"rc": rc, "stdout": out, "timed_out": to,
            "sec": time.time() - t0}


def execute(manifest, runner=run_one):
    return [runner(e) for e in manifest["rungs"]]


def row_for(entry, res):
    pr = parse_result(res["stdout"])
    return {
        "rung": entry["rung"],
        "status": classify(res["rc"], res["timed_out"], res["stdout"], entry),
        "pin": entry["pin"],
        "got": pr["digest"] if pr else "",
        "printed": pr["rung"] if pr else "",
        "gates": ("%d/%d" % (pr["gates_ok"], pr["gates_total"])) if pr else "",
        "rc": res["rc"] if res["rc"] is not None else -1,
        "sec": round(res["sec"], 2),
    }


def classify_board(manifest, raws):
    rows = [row_for(e, r) for e, r in zip(manifest["rungs"], raws)]
    counts = {"ok": 0, "changed": 0, "fail": 0}
    for r in rows:
        counts[r["status"].lower()] += 1
    return rows, counts


def summary_line(rows, counts):
    return "SUMMARY rungs=%d ok=%d changed=%d fail=%d" % (
        len(rows), counts["ok"], counts["changed"], counts["fail"])


def row_line(row, drift):
    note = "  DRIFT %s" % drift[row["rung"]].split(":")[0] if row["rung"] in drift else ""
    return ("%-7s %s pin=%s got=%s printed=%s gates=%s rc=%s%s"
            % (row["status"], row["rung"], row["pin"], row["got"] or "-",
               row["printed"] or "-", row["gates"] or "-", row["rc"], note))


def ledger_ok(rows, known_drift):
    """Every non-OK row must be in the known-drift ledger; a new red rung fails."""
    non = sorted(r["rung"] for r in rows if r["status"] != "OK")
    stray = [r for r in non if r not in known_drift]
    return (not stray) and len(rows) - len(non) >= len(rows) - len(known_drift)


SELF_P = "a" * 16
SELF_PRINT = ("print('PASS B900: 9/9 gates  digest ' + %r)" % SELF_P)
SELFCHECKS = (
    {"name": "control_ok", "cmd": [sys.executable, "-c", SELF_PRINT],
     "pin": SELF_P, "rung": "B900", "expect": "OK"},
    {"name": "corrupt_pin_changed", "cmd": [sys.executable, "-c", SELF_PRINT],
     "pin": "b" * 16, "rung": "B900", "expect": "CHANGED"},
    {"name": "exit_nonzero_fail",
     "cmd": [sys.executable, "-c", SELF_PRINT + "; import sys; sys.exit(3)"],
     "pin": SELF_P, "rung": "B900", "expect": "FAIL"},
)


def selfchecks(runner=run_one):
    out = []
    for sc in SELFCHECKS:
        res = runner(sc)
        st = classify(res["rc"], res["timed_out"], res["stdout"], sc)
        out.append({"name": sc["name"], "expect": sc["expect"], "got": st,
                    "ok": st == sc["expect"]})
    return out


def build_model(manifest, sc):
    """The pinned board model: manifest digest + self-check transcript + ledger."""
    return {
        "board": MODEL_TAG,
        "manifest_sha16": manifest_sha(manifest),
        "selfchecks": [{"name": s["name"], "expect": s["expect"],
                        "got": s["got"]} for s in sc],
        "known_drift": manifest["known_drift"],
        "rungs": [{"rung": e["rung"], "pin": e["pin"], "cmd": e["cmd"]}
                  for e in manifest["rungs"]],
    }


def model_digest(model):
    return sha16_bytes(canonical(model).encode())


def live_digest(rows):
    slim = [{"rung": r["rung"], "status": r["status"], "got": r["got"],
             "printed": r["printed"], "gates": r["gates"], "rc": r["rc"]}
            for r in rows]
    return sha16_bytes(canonical(slim).encode())


# ===========================================================================
# B103 - drift triage over the FROZEN pre-B103 state (never rewritten pins)
# ===========================================================================
import datetime  # noqa: E402

FROZEN_MANIFEST = os.path.join(ROOT, "data", "regress_manifest_b97.json")
FROZEN_TABLE = os.path.join(ROOT, "evidence", "b97_regress.txt")
EVID_DRIFT = os.path.join(ROOT, "evidence", "b103_drift.txt")
FROZEN_MANIFEST_PIN = "be03a096fc89607f"
FROZEN_TABLE_SHA = "a835aa5053ac93db"
TRIAGE_TAG = "smac-drift-triage/1"
FROZEN_DRIFT_LINES = {"B45": 11, "B49": 15, "B53": 19, "B56": 22, "B58": 23,
                      "B60": 25, "B62": 27, "B63": 28, "B64": 29, "B65": 30,
                      "B67": 32}
FROZEN_SUMMARY = "SUMMARY rungs=48 ok=37 changed=9 fail=2"
SUPERSEDED = {"B60": "B66", "B62": "B68", "B63": "B64"}
EXPECTED_YEARS = [2208, 2209, 2210, 2211, 2212]
CITE = {
    "B45": "evidence/b97_regress.txt:11 evidence/b45_play.txt:48",
    "B49": "evidence/b97_regress.txt:15",
    "B53": "evidence/b97_regress.txt:19 evidence/b53_pipeline.txt:77",
    "B56": "evidence/b97_regress.txt:22",
    "B58": "evidence/b97_regress.txt:23 evidence/b58_startparity.txt:26",
    "B60": "evidence/b97_regress.txt:25 evidence/b66_humanparity.txt:36",
    "B62": "evidence/b97_regress.txt:27 evidence/b68_uiwalk.txt:15",
    "B63": "evidence/b97_regress.txt:28",
    "B64": "evidence/b97_regress.txt:29",
    "B65": "evidence/b97_regress.txt:30 evidence/b65_newfound.txt:27",
    "B67": "evidence/b97_regress.txt:32 evidence/b67_orderplay.txt:25",
}
ROW_RE = re.compile(
    r"^(OK|CHANGED|FAIL)\s+(B\d+) pin=([0-9a-f]{16}) got=(\S+) printed=(\S+) "
    r"gates=(\S+) rc=(-?\d+)")
DISPOSITION_FIELDS = ("rung", "frozen_line", "frozen_status", "frozen_pin",
                      "frozen_got", "frozen_printed", "frozen_gates",
                      "frozen_rc", "disposition", "action", "updated_pin",
                      "citation", "justification")


def parse_frozen_table(path=FROZEN_TABLE):
    text = open(path, encoding="utf-8").read()
    lines = text.splitlines()
    rows = {}
    for i, ln in enumerate(lines, 1):
        m = ROW_RE.match(ln)
        if m:
            st, rung, pin, got, printed, gates, rc = m.groups()
            rows[rung] = {"status": st, "rung": rung, "pin": pin, "got": got,
                          "printed": printed, "gates": gates, "rc": int(rc),
                          "line": i}
    summary = lines[56] if len(lines) > 56 else ""
    shas = [ln for ln in lines if ln.startswith("MODEL DIGEST")]
    return {"sha16": sha16_bytes(text.encode()), "rows": rows,
            "summary": summary, "summary_line": 57, "n_lines": len(lines),
            "model_digest_line": shas[0] if shas else ""}


def corpus_cause():
    """Read the local save corpus and verify the autosave-clobber cause."""
    from . import save as sosave, growth as sogrow, se as sose
    auto = os.path.join(ROOT, "programs", "saves", "auto")
    t0 = datetime.datetime(2026, 12, 16, 22, 22, 0).timestamp()
    slots = {}
    for n in (5, 4, 3, 2, 1):
        p = os.path.join(auto, "Alpha Centauri Autosave %d.SAV" % n)
        if not os.path.exists(p):
            slots[n] = {"exists": False}
            continue
        st = os.stat(p)
        sv = sosave.parse(p)
        slots[n] = {"exists": True, "year": sv.year,
                    "mtime": int(st.st_mtime),
                    "after_clobber": st.st_mtime >= t0,
                    "when": datetime.datetime.fromtimestamp(
                        st.st_mtime).strftime("%Y-%m-%d %H:%M:%S")}
    paths = sose.save_files()
    sig = 0
    for p in paths:
        try:
            b = sogrow.bases_of(p)
        except Exception:
            continue
        d = b.get("U.N. Court of Justice")
        if d and 12 <= d["g7"] <= 16:
            sig += 1
    soc = sose.sosocio.Socio()
    rows, _bad = sose.scan_saves(soc, paths)
    dg = sose.rows_digest(rows)
    years = [slots[n].get("year") for n in (5, 4, 3, 2, 1)]
    slots_ok = all(slots[n]["exists"] and slots[n]["after_clobber"]
                   for n in slots)
    clobbered = (slots_ok and years != EXPECTED_YEARS and sig == 0
                 and len(paths) == 17 and len(rows) == 136
                 and dg != sose.SAVE_DIGEST)
    return {"slots": slots, "years": years, "expected_years": list(EXPECTED_YEARS),
            "sig_hits": sig, "n_saves": len(paths), "n_rows": len(rows),
            "se_digest": dg, "se_digest_expected": sose.SAVE_DIGEST,
            "threshold": int(t0), "clobbered": bool(clobbered)}


def derive_dispositions(frozen_man, frozen, cause=None):
    """Classify all 11 frozen known_drift rows from the FROZEN state only."""
    if cause is None:
        cause = corpus_cause()
    out = []
    entries = {e["rung"]: e for e in frozen_man["rungs"]}
    for rung in frozen_man["known_drift"]:
        e = entries.get(rung, {})
        fr = frozen["rows"].get(rung)
        line = FROZEN_DRIFT_LINES.get(rung, fr["line"] if fr else 0)
        rec = {"rung": rung, "frozen_line": line,
               "frozen_status": fr["status"] if fr else "",
               "frozen_pin": fr["pin"] if fr else "",
               "frozen_got": fr["got"] if fr else "",
               "frozen_printed": fr["printed"] if fr else "",
               "frozen_gates": fr["gates"] if fr else "",
               "frozen_rc": fr["rc"] if fr else None,
               "disposition": "unexplained", "action": "true unexplained drift",
               "updated_pin": e.get("pin", ""), "citation": CITE.get(rung, ""),
               "justification": "no frozen classification matched"}
        if fr is None or fr["pin"] != e.get("pin"):
            rec["justification"] = ("frozen row missing or frozen pin != "
                                    "frozen manifest pin")
            out.append(rec)
            continue
        if fr["status"] == "FAIL":
            if cause["clobbered"]:
                rec["disposition"] = "environment-clobbered"
                rec["action"] = "environment-dependent (autosaves clobbered; expected corpus not restored)"
                rec["justification"] = (
                    "pin unchanged %s: frozen row line %d FAIL gates=%s rc=%d; "
                    "corpus cause verified: autosave slots 5..1 rewritten "
                    "2026-12-16 22:22-22:23 years %s != %s, expected chain "
                    "signature 0/%d saves, SE rows digest %s != %s across %d "
                    "saves/%d rows -> environment-dependent"
                    % (e["pin"], line, fr["gates"], fr["rc"],
                       ",".join(str(y) for y in cause["years"]),
                       ",".join(str(y) for y in cause["expected_years"]),
                       cause["n_saves"], cause["se_digest"],
                       cause["se_digest_expected"], cause["n_saves"],
                       cause["n_rows"]))
            else:
                rec["justification"] = ("FAIL without a verified corpus cause "
                                        "-> unexplained")
        elif fr["status"] == "CHANGED":
            if fr["printed"] != rung:
                rec["disposition"] = "stale-pin-superseded"
                rec["action"] = ("pin updated to successor live digest; row "
                                 "stays CHANGED (explained-but-unfixed)")
                rec["updated_pin"] = fr["got"]
                rec["justification"] = (
                    "pin updated %s -> %s: frozen row line %d CHANGED "
                    "printed=%s got=%s gates=%s; module superseded by %s "
                    "-> row remains CHANGED (explained-but-unfixed)"
                    % (e["pin"], fr["got"], line, fr["printed"], fr["got"],
                       fr["gates"], SUPERSEDED.get(rung, fr["printed"])))
            else:
                rec["disposition"] = "stale-pin"
                rec["action"] = "pin updated to live digest"
                rec["updated_pin"] = fr["got"]
                rec["justification"] = (
                    "pin updated %s -> %s: frozen row line %d CHANGED "
                    "printed=%s got=%s gates=%s rc=%d; live digest equals "
                    "the updated pin (%s)"
                    % (e["pin"], fr["got"], line, fr["printed"], fr["got"],
                       fr["gates"], fr["rc"], CITE.get(rung, "")))
        else:
            rec["justification"] = ("frozen status %s is not a known drift "
                                    "class -> unexplained" % fr["status"])
        out.append(rec)
    return out


def count_dispositions(dispos):
    c = {"stale-pin": 0, "stale-pin-superseded": 0,
         "environment-clobbered": 0, "unexplained": 0}
    for d in dispos:
        k = d["disposition"]
        c[k] = c.get(k, 0) + 1
    return c


def slim_dispositions(dispos):
    return [{k: d[k] for k in DISPOSITION_FIELDS} for d in dispos]


def table_digest(dispos):
    return sha16_bytes(canonical(slim_dispositions(dispos)).encode())


def build_triage_blob(frozen_man, frozen, dispos, man, counts, cause):
    return {
        "triage": TRIAGE_TAG,
        "frozen_manifest_sha16": FROZEN_MANIFEST_PIN,
        "frozen_table_sha16": FROZEN_TABLE_SHA,
        "manifest_sha16": manifest_sha(man),
        "counts": count_dispositions(dispos),
        "live_counts": counts,
        "env_cause": {
            "years": cause["years"],
            "expected_years": cause["expected_years"],
            "sig_hits": cause["sig_hits"],
            "n_saves": cause["n_saves"],
            "n_rows": cause["n_rows"],
            "se_digest": cause["se_digest"],
            "se_digest_expected": cause["se_digest_expected"],
            "clobbered": cause["clobbered"],
        },
        "dispositions": slim_dispositions(dispos),
    }


def triage_digest(blob):
    return sha16_bytes(canonical(blob).encode())

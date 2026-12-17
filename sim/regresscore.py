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
    return ("%-7s %s pin=%s got=%s printed=%s gates=%s rc=%s %.2fs%s"
            % (row["status"], row["rung"], row["pin"], row["got"] or "-",
               row["printed"] or "-", row["gates"] or "-", row["rc"],
               row["sec"], note))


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

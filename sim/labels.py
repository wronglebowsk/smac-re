"""sim.labels - rung B120 (slice P76): trace label-consistency audit.

  python3 -u -m sim.labels  ->  PASS B120: <n>/<n> gates  digest <hex16>
  writes evidence/b120_labels.txt.  Zero box, /proc, gdb or game-binary load.

Audits EVERY pinned trace (m289, b70_50t, forced 30t A/B, forced 50t A/B,
p58a/b) for rows whose n_bases delta timestamp (state_after.year) disagrees
with the live boundary year of that change (year-advance-at-start convention,
BUILD_SPINE.md §B120).  The live boundary series comes from the pinned
forced-seed captures: evidence/p58_gdb_a.log (30t boundaries 2151..2180) and
evidence/p58_50t_a.log (50t boundaries 2151..2200).  Unforced traces (m289,
b70_50t) have no capture: their flag test is self-referential and only
chronology/continuity/delta anomalies are listed (invariant smoke tests).

The PASS digest is sha256(canonical `smac-labels/1` artifact blob)[:16]; the
evidence text is a separate human-readable report (its body sha16 is printed
on the final DISK line and re-read from disk).
"""
import hashlib
import json
import os
import sys

from . import labelscore as lc
from . import cal50
from . import foundtimecore as fc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b120_labels.txt")
SCHEMA = "smac-labels/1"

# The eight pinned traces (order fixed; name, rel path, sha16, expected rows).
TRACES = [
    ("m289", "evidence/trace_m289_20261110_071759.jsonl", "0af0c4bdce180038", 30),
    ("b70_50t", "evidence/trace_b70_50t.jsonl", "7e9a0c60b2b30c43", 50),
    ("b82a", "evidence/trace_b82a.jsonl", "e4bf6767cc3168ec", 30),
    ("b82b", "evidence/trace_b82b.jsonl", "f31ddcfcd3f649be", 30),
    ("p58_50t_a", "evidence/trace_p58_50t_a.jsonl", "ba1229b18a67a8d1", 50),
    ("p58_50t_b", "evidence/trace_p58_50t_b.jsonl", "9c1cf07d64f25908", 50),
    ("p58a", "evidence/trace_p58a.jsonl", "53d98f53832f6b44", 30),
    ("p58b", "evidence/trace_p58b.jsonl", "b9283909573a23e8", 30),
]
CAPTURES = {
    "p58_gdb_a.log": "fcbec079caa07052",
    "p58_50t_a.log": "4d7ec26c3ff5aeaa",
}
# capture log BOUNDARY event counts (30t: header + 30; 50t: header + 50)
N_BOUNDARY = {"p58_gdb_a.log": 31, "p58_50t_a.log": 51}
ORACLE_30 = ("b82a", "b82b", "p58a", "p58b")
ORACLE_50 = ("p58_50t_a", "p58_50t_b")

# Pinned audit outputs (per trace: flagged turns, corrected labels, anomalies).
PIN_FLAGGED = {
    "m289": [], "b70_50t": [],
    "b82a": [14, 28], "b82b": [14, 28],
    "p58_50t_a": [14, 28, 36, 38, 40], "p58_50t_b": [14, 28, 36, 38, 40],
    "p58a": [14, 28], "p58b": [14, 28],
}
PIN_CORRECTED = {
    "m289": [], "b70_50t": [],
    "b82a": [[14, 2166, 15], [28, 2180, 29]],
    "b82b": [[14, 2166, 15], [28, 2180, 29]],
    "p58_50t_a": [[14, 2166, 15], [28, 2180, 29], [36, 2188, 37],
                  [38, 2192, 41], [40, 2192, 41]],
    "p58_50t_b": [[14, 2166, 15], [28, 2180, 29], [36, 2188, 37],
                  [38, 2192, 41], [40, 2192, 41]],
    "p58a": [[14, 2166, 15], [28, 2180, 29]],
    "p58b": [[14, 2166, 15], [28, 2180, 29]],
}
PIN_ANOMALIES = {"m289": [], "b70_50t": [], "b82a": [], "b82b": [],
                 "p58_50t_a": [30, 32], "p58_50t_b": [30],
                 "p58a": [], "p58b": []}
PIN_SERIES_30 = "1dea96bacbd13203"
PIN_SERIES_50 = "7438fa64a98d4f98"
DIGEST_PIN = "e0d8872a6735d759"
BLOB_BYTES_PIN = 9538
LIVE_DELTA_PIN = [12, 15, 16, 19, 25, 29]


class Report:
    def __init__(self):
        self.lines = []
        self.gates = []

    def say(self, s=""):
        self.lines.append(s)

    def gate(self, name, ok, detail):
        self.gates.append([name, bool(ok)])
        self.lines.append("%s   %s  %s\n" % ("ok" if ok else "FAIL", name, detail))

    def flip(self, name):
        for g in self.gates:
            if g[0] == name:
                g[1] = False
        for i, ln in enumerate(self.lines):
            if ln.startswith("ok   " + name + " "):
                self.lines[i] = "FAIL " + ln[5:]
                return


def sha16(rel):
    with open(os.path.join(ROOT, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")


def digest16(obj):
    return hashlib.sha256(canon(obj)).hexdigest()[:16]


def series_digest(series):
    return digest16(series)


def capture_series_30():
    ev = fc.parse_log(fc.GDB_A)
    nb = sum(1 for d in ev if d.get("k") == "BOUNDARY")
    snap = fc.snapshots(ev)
    return {int(y): len(snap[y]) for y in snap}, nb


def capture_series_50():
    ev = cal50.parse_log("evidence/p58_50t_a.log")
    nb = sum(1 for d in ev if d.get("k") == "BOUNDARY")
    snap = cal50.snapshots(ev)
    return {int(y): len(snap[y]) for y in snap}, nb


def write_read(path, text):
    """Write text and return True iff the file reads back byte-equal."""
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return open(path, encoding="utf-8").read() == text


def build():
    raw = {}
    pins = {}
    for name, rel, pin, nrows in TRACES:
        raw[name] = lc.turn_rows(lc.load_trace(os.path.join(ROOT, rel)))
        pins[name] = {"sha16": sha16(rel), "rows": len(raw[name])}
    L30, nb30 = capture_series_30()
    L50, nb50 = capture_series_50()
    aud = {}
    for name, _rel, _pin, _nrows in TRACES:
        if name in ORACLE_30:
            aud[name] = lc.audit_trace(raw[name], L30)
        elif name in ORACLE_50:
            aud[name] = lc.audit_trace(raw[name], L50)
        else:
            aud[name] = lc.audit_trace(raw[name], None)
    art = {
        "schema": SCHEMA,
        "pins": {"traces": {k: v["sha16"] for k, v in pins.items()},
                 "captures": dict(CAPTURES),
                 "series30_sha16": series_digest(lc.series_from_counts(L30)),
                 "series50_sha16": series_digest(lc.series_from_counts(L50)),
                 "rows": {k: v["rows"] for k, v in pins.items()}},
        "series": {"30": lc.series_from_counts(L30),
                   "50": lc.series_from_counts(L50)},
        "audit": {k: {"rows": aud[k]["rows"],
                      "deltas": aud[k]["deltas"],
                      "flagged": aud[k]["flagged"],
                      "corrected": [[c["turn"], c["boundary_year"], c["live_turn"]]
                                    for c in aud[k]["corrected"]],
                      "anomalies": aud[k]["anomalies"],
                      "self_reference": aud[k]["self_reference"]}
                  for k in aud},
    }
    return {"raw": raw, "pins": pins, "L30": L30, "L50": L50, "aud": aud,
            "art": art, "nb30": nb30, "nb50": nb50}


def evaluate(out_path=EVID, write=True):
    R = Report()
    R.say("B120 sim.labels: trace label-consistency audit (year-advance-at-start; live boundary year from forced captures)")
    R.say("criterion: delta row t flagged when L[state_after.year(t)] != state_after.n_bases(t); "
          "corrected live turn = first Y>=label with L[Y]==new count, live Y-2151")
    R.say("scope: 6 traces audited against a forced-capture boundary series (b82a,b82b,p58a,p58b vs 30t; "
          "p58_50t_a,p58_50t_b vs 50t); m289,b70_50t have no capture -> self-referential invariant smoke tests")
    R.say("")
    st = build()
    raw, pins, L30, L50, aud, art = (st["raw"], st["pins"], st["L30"], st["L50"],
                                     st["aud"], st["art"])

    # ---- G0 pins ----
    g0_items = []
    g0_ok = True
    for name, rel, pin, nrows in TRACES:
        ok = pins[name]["sha16"] == pin and pins[name]["rows"] == nrows
        g0_ok = g0_ok and ok
        g0_items.append("%s=%s/%d" % (name, pins[name]["sha16"], pins[name]["rows"]))
    cap_ok = all(sha16("evidence/" + c) == p for c, p in CAPTURES.items())
    head_ok = all(int(raw[n][0]["state_before"]["year"]) == 2150
                  and int(raw[n][0]["state_before"]["n_bases"]) == 18 for n in raw)
    g0_ok = g0_ok and cap_ok and head_ok
    R.say("G0  pins %s | captures %s | header 2150/18 %s" % (", ".join(g0_items), cap_ok, head_ok))
    R.gate("G0 pins", g0_ok,
           "8 trace sha16+row-count pins match (%s); capture pins %s match; every trace header year 2150 n_bases 18"
           % (", ".join(g0_items), ", ".join("%s=%s" % (c, p) for c, p in CAPTURES.items())))

    # ---- G1 chronology / continuity / independent delta sources ----
    g1_ok = True
    g1_det = []
    for name in [t[0] for t in TRACES]:
        tr = raw[name]
        turns_ok = [int(r["turn"]) for r in tr] == list(range(len(tr)))
        yr_ok = all(int(r["state_before"]["year"]) == 2150 + i
                    and int(r["state_after"]["year"]) == 2151 + i
                    and int(r.get("year_before", 2150 + i)) == 2150 + i
                    and int(r.get("year_after", 2151 + i)) == 2151 + i
                    for i, r in enumerate(tr))
        cont = aud[name]["anomalies"]
        anom_ok = cont == PIN_ANOMALIES[name]
        # source A: state_before/state_after chain anchored at the first state_before
        prev = int(tr[0]["state_before"]["n_bases"])
        chg_state = []
        for r in tr:
            b = int(r["state_after"]["n_bases"])
            if b != prev:
                chg_state.append(int(r["turn"]))
            prev = b
        # source B: the row's own delta dict (independent of the chain walk)
        chg_delta = [int(r["turn"]) for r in tr if r.get("delta", {}).get("n_bases")]
        dchg = [d["turn"] for d in aud[name]["deltas"]]
        ok = turns_ok and yr_ok and anom_ok and chg_state == chg_delta == dchg
        g1_ok = g1_ok and ok
        g1_det.append("%s anomalies %s turns %s years %s deltas %s" % (name, cont, turns_ok, yr_ok, dchg))
    R.say("G1  chronology+continuity  " + " | ".join(g1_det))
    R.gate("G1 chronology/continuity", g1_ok,
           "all 8 traces: turns contiguous 0..N-1; EVERY row state_before.year 2150+i, state_after.year 2151+i, "
           "year_before/year_after agree (year-advance-at-start, gated per row, not only via anomalies); "
           "continuity anomalies equal pins (p58_50t_a [30, 32], p58_50t_b [30], rest []); change rows recomputed "
           "two ways (state chain vs row delta dict) agree with the audit")

    # ---- G2 live boundary series from captures ----
    s30 = lc.series_from_counts(L30)
    s50 = lc.series_from_counts(L50)
    d30, d50 = series_digest(s30), series_digest(s50)
    pref_ok = s50[:30] == s30
    nb_ok = (st["nb30"] == N_BOUNDARY["p58_gdb_a.log"]
             and st["nb50"] == N_BOUNDARY["p58_50t_a.log"])
    g2_ok = (d30 == PIN_SERIES_30 and d50 == PIN_SERIES_50 and pref_ok
             and len(s30) == 30 and len(s50) == 50 and nb_ok)
    R.say("G2  live boundary series 30t sha16 %s (%d) | 50t sha16 %s (%d) | 50t first30==30t %s | "
          "BOUNDARY events 30t %d 50t %d (header + years; header y2150 is not a boundary state)"
          % (d30, len(s30), d50, len(s50), pref_ok, st["nb30"], st["nb50"]))
    R.gate("G2 live boundary series", g2_ok,
           "capture-derived boundary count series: 30t %d years sha16 %s == pin %s; 50t %d years sha16 %s == pin %s; "
           "first 30 of 50t equal 30t; capture BOUNDARY events %d/%d == 31/51 = 1 header (y2150, pre-advance, NOT in L) "
           "+ 30/50 boundary snapshots 2151.." % (len(s30), d30, PIN_SERIES_30, len(s50), d50,
                                                  PIN_SERIES_50, st["nb30"], st["nb50"]))

    # ---- G3 flagged lists + corrected labels ----
    g3_ok = True
    g3_det = []
    for name in [t[0] for t in TRACES]:
        fl = aud[name]["flagged"]
        co = [[c["turn"], c["boundary_year"], c["live_turn"]] for c in aud[name]["corrected"]]
        ok = fl == PIN_FLAGGED[name] and co == PIN_CORRECTED[name]
        g3_ok = g3_ok and ok
        g3_det.append("%s flagged %s corrected %s" % (name, fl, co))
    R.say("G3  flagged+corrected  " + " | ".join(g3_det))
    R.gate("G3 flag criterion + pinned lists", g3_ok,
           "per-trace flagged lists equal pins for ALL 8 traces (6 capture-oracled: %s; 2 self-referential: %s) "
           "and corrected live labels equal pins (30t 14->boundary 2166/live 15, 28->2180/29; 50t 36->2188/37, "
           "38->2192/41, 40->2192/41)"
           % (", ".join("%s=%s" % (n, PIN_FLAGGED[n]) for n in PIN_FLAGGED if n not in ("m289", "b70_50t")),
              ", ".join("%s=%s" % (n, PIN_FLAGGED[n]) for n in ("m289", "b70_50t"))))

    # ---- G4 derivation / anti-copy ----
    b82 = aud["b82a"]
    live = []
    for d in b82["deltas"]:
        if d["flagged"] and d["corrected"] is not None:
            live.append(d["corrected"]["live_turn"])
        else:
            live.append(int(d["label_year"]) - 2151)
    live_sorted = sorted(live)
    synth = [
        {"turn": 0, "state_before": {"year": 2150, "n_bases": 5, "turn_flags": 0,
                                     "cur_player": 3, "player": 3},
         "state_after": {"year": 2151, "n_bases": 5, "turn_flags": 0,
                         "cur_player": 3, "player": 3}},
        {"turn": 1, "state_before": {"year": 2151, "n_bases": 5, "turn_flags": 0,
                                     "cur_player": 3, "player": 3},
         "state_after": {"year": 2152, "n_bases": 6, "turn_flags": 2,
                         "cur_player": 3, "player": 3}},
        {"turn": 2, "state_before": {"year": 2152, "n_bases": 6, "turn_flags": 2,
                                     "cur_player": 3, "player": 3},
         "state_after": {"year": 2153, "n_bases": 6, "turn_flags": 0,
                         "cur_player": 3, "player": 3}},
    ]
    sL = {2151: 5, 2152: 5, 2153: 6, 2154: 7}
    sa = lc.audit_trace(lc.turn_rows(synth), sL)
    synth_ok = sa["flagged"] == [1] and sa["corrected"] == [
        {"turn": 1, "boundary_year": 2153, "live_turn": 2}]
    g4_ok = (live_sorted == LIVE_DELTA_PIN and synth_ok
             and b82["flagged"] == [14, 28])
    R.say("G4  derivation  b82a corrected live delta turns %s == %s %s | synthetic flagged %s corrected %s %s"
          % (live_sorted, LIVE_DELTA_PIN, live_sorted == LIVE_DELTA_PIN,
             sa["flagged"], sa["corrected"], synth_ok))
    R.gate("G4 derivation", g4_ok,
           "30t trace delta rows re-labelled by the corrected live turns give %s == B111 law live set %s; "
           "a synthetic 3-row trace whose row 1 carries the next boundary count is flagged [1] and corrected to "
           "boundary 2153/live 2 by the same pure function" % (live_sorted, LIVE_DELTA_PIN))

    # ---- G5 determinism + artifact (blob; NOT the evidence text) ----
    blob1 = canon(art)
    st2 = build()
    blob2 = canon(st2["art"])
    dg = hashlib.sha256(blob1).hexdigest()[:16]
    g5_ok = (blob1 == blob2 and dg == DIGEST_PIN and len(blob1) == BLOB_BYTES_PIN
             and art["schema"] == SCHEMA)
    R.say("G5  determinism x2 digest %s [sha256(canonical smac-labels/1 blob)[:16]; NOT the evidence text] | "
          "blob len %d pin %s/%d | schema %s"
          % (dg, len(blob1), DIGEST_PIN, BLOB_BYTES_PIN, art["schema"]))
    R.gate("G5 determinism + artifact", g5_ok,
           "two independent builds give the identical canonical %s blob digest %s == pin, %d B == pin; schema "
           "(the digest is the blob sha16, the evidence file is a separate report)"
           % (SCHEMA, dg, len(blob1)))

    # ---- evidence trace lines ----
    for name in [t[0] for t in TRACES]:
        R.say("TRACE %s oracle=%s rows=%d" % (
            name, "self" if aud[name]["self_reference"] else "capture", aud[name]["rows"]))
        for d in aud[name]["deltas"]:
            if d["flagged"]:
                c = d["corrected"]
                R.say("  FLAG turn=%d label_year=%d n_bases %d->%d corrected_boundary=%s live_turn=%s"
                      % (d["turn"], d["label_year"], d["prev"], d["new"],
                         c and c["boundary_year"], c and c["live_turn"]))
        R.say("  flagged=%s anomalies=%s" % (aud[name]["flagged"], aud[name]["anomalies"]))

    R.say("")
    do_write = bool(write and not os.environ.get("LABELS_NOEVID"))
    disk_detail = ("evidence/b120_labels.txt written and read back byte-equal; DISK line prints the "
                   "body (everything above the DISK line) bytes/sha16, the PASS digest is the blob sha16")
    if do_write:
        R.gate("G5 disk readback", True, disk_detail)
    ng = sum(1 for _n, ok in R.gates if ok)
    nt = len(R.gates)
    R.say("PASS %s: %d/%d gates  digest %s" % ("B120" if ng == nt else "B120-FAIL", ng, nt, dg))
    base = "\n".join(R.lines) + "\n"
    final = base + "DISK ok path=evidence/b120_labels.txt body_bytes=%d body_sha16=%s\n" % (
        len(base.encode("utf-8")), hashlib.sha256(base.encode("utf-8")).hexdigest()[:16])
    disk = True
    if do_write:
        disk = write_read(out_path, final)
        if not disk:
            R.flip("G5 disk readback")
            ng = sum(1 for _n, ok in R.gates if ok)
            nt = len(R.gates)
            # replace PASS line with FAIL
            for i, ln in enumerate(R.lines):
                if ln.startswith("PASS B120"):
                    R.lines[i] = "FAIL B120: %d/%d gates  digest %s" % (ng, nt, dg)
                    break
            base = "\n".join(R.lines) + "\n"
            final = base + "DISK FAIL path=evidence/b120_labels.txt body_bytes=%d body_sha16=%s\n" % (
                len(base.encode("utf-8")), hashlib.sha256(base.encode("utf-8")).hexdigest()[:16])
            write_read(out_path, final)
    return R, st, dg, disk


def main(argv=None):
    R, _st, _dg, disk = evaluate()
    print("\n".join(R.lines))
    return 0 if all(ok for _n, ok in R.gates) and disk else 1


if __name__ == "__main__":
    sys.exit(main())

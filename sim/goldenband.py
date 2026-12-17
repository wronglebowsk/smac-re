"""sim.goldenband - rung B79 (slice P38): distributional parity harness (BUILD_SPINE.md §B79).

Per turn x field band (min/max/n) over the recorded runs already in evidence/ — no new box runs:
  * BANDED, same start family 2150/18/1/6/player 3, aligned by trace turn index:
      m289   evidence/trace_m289_20261110_071759.jsonl  30 turns
      b70    evidence/trace_b70_50t.jsonl               50 turns
      retry  evidence/trace_b70_retry_8t.jsonl           8 turns (header tag b70chk)
    n = 3 on turns 0..7, 2 on turns 8..29, 1 on turns 30..49.  The band over the TWO b70
    launches (b70 + retry) is computed separately and pinned (n=2 on turns 0..7).
  * NOT BANDED, different start years — listed as separate rows, never mixed into the band:
      m294adv (start 2151), m292 (2162), m294 (2188).
Determinism: a field is deterministic when min == max on every band turn with n >= 2, else
run-varying; per-field counts + varying turns are printed.  Sim scoring: sim.play --new/--sav
50-turn observables are scored BOTH exact (sim.play.score vs m289 / b70 / retry) and IN-BAND
(each turn x field inside [min,max]); a synthetic out-of-band cell must be rejected.

  python3 -u -m sim.goldenband  ->  PASS B79: <n>/<n> gates  digest <hex16>
  writes evidence/b79_goldenband.txt.  Zero box, zero /proc, zero gdb, zero game-binary load.
"""
import argparse
import hashlib
import json
import os
import sys

from . import goldens as bg
from . import play as sop

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b79_goldenband.txt")
SCHEMA = "smac-goldenband/1"
FIELDS = sop.FIELDS
N_TURNS = 50
START_FIELDS = ("year", "n_bases", "bases_ours", "units_ours", "player")

def _p(name):
    return os.path.join(ROOT, "evidence", name)

RUNS = [
    {"tag": "m289", "header_tag": "m289", "band": True, "path": _p("trace_m289_20261110_071759.jsonl"),
     "sha16": "0af0c4bdce180038", "seed": 137844099, "turns": 30,
     "start": {"year": 2150, "n_bases": 18, "bases_ours": 1, "units_ours": 6, "player": 3},
     "final_year": 2180},
    {"tag": "b70", "header_tag": "b70", "band": True, "path": _p("trace_b70_50t.jsonl"),
     "sha16": "7e9a0c60b2b30c43", "seed": 1610377107, "turns": 50,
     "start": {"year": 2150, "n_bases": 18, "bases_ours": 1, "units_ours": 6, "player": 3},
     "final_year": 2200},
    {"tag": "retry", "header_tag": "b70chk", "band": True, "path": _p("trace_b70_retry_8t.jsonl"),
     "sha16": "c9fb2a5304c06642", "seed": 310993344, "turns": 8,
     "start": {"year": 2150, "n_bases": 18, "bases_ours": 1, "units_ours": 6, "player": 3},
     "final_year": 2158},
    {"tag": "m294adv", "header_tag": "m294adv", "band": False,
     "path": _p("trace_m294adv_20261110_154305.jsonl"),
     "sha16": "d58f76dec2609890", "seed": 915003633, "turns": 37,
     "start": {"year": 2151, "n_bases": 18, "bases_ours": 1, "units_ours": 6, "player": 3},
     "final_year": 2188},
    {"tag": "m292", "header_tag": "m292", "band": False, "path": _p("trace_m292_20261110_102754.jsonl"),
     "sha16": "c4db56cf3ca9bb7f", "seed": 533343815, "turns": 26,
     "start": {"year": 2162, "n_bases": 19, "bases_ours": 1, "units_ours": 6, "player": 3},
     "final_year": 2188},
    {"tag": "m294", "header_tag": "m294", "band": False, "path": _p("trace_m294_20261110_155118.jsonl"),
     "sha16": "f2ee36fe5fabb6cf", "seed": 1230858161, "turns": 24,
     "start": {"year": 2188, "n_bases": 26, "bases_ours": 1, "units_ours": 6, "player": 3},
     "final_year": 2212},
]
BAND_TAGS = ("m289", "b70", "retry")
LAUNCH_TAGS = ("b70", "retry")
UNBANDED_TAGS = ("m294adv", "m292", "m294")

# pinned key cells of the 3-run band: (turn, field) -> (min, max, n)
KEY_CELLS = {
    (0, "year"): (2151, 2151, 3), (5, "n_bases"): (18, 19, 3), (9, "n_bases"): (19, 20, 2),
    (9, "units_ours"): (6, 7, 2), (17, "units_ours"): (5, 5, 2), (29, "n_bases"): (23, 24, 2),
    (29, "units_ours"): (3, 5, 2), (30, "n_bases"): (24, 24, 1), (49, "n_bases"): (32, 32, 1),
    (49, "units_ours"): (5, 5, 1),
}
# pinned cells of the band over the two b70 launches (n=2 on turns 0..7)
TWO_PINS = {
    (0, "year"): (2151, 2151, 2), (0, "n_bases"): (18, 18, 2), (0, "bases_ours"): (1, 1, 2),
    (0, "units_ours"): (6, 6, 2), (5, "n_bases"): (18, 19, 2), (6, "n_bases"): (18, 19, 2),
    (7, "n_bases"): (18, 19, 2), (7, "units_ours"): (6, 6, 2),
}
# per field over band turns with n >= 2 (turns 0..29, 30 turns): det count, var count, var turns (0-based)
DET_PINS = {
    "year": (30, 0, []),
    "bases_ours": (30, 0, []),
    "n_bases": (12, 18, [5, 6, 7, 9, 10, 11, 12, 13, 18, 19, 20, 21, 22, 23, 24, 25, 26, 29]),
    "units_ours": (17, 13, [9, 10, 11, 15, 16, 18, 19, 20, 21, 22, 27, 28, 29]),
}
SIM_DIGESTS = {"new": "953df090e2ab3b41", "sav": "cacf0e33cf43875d"}
SIM_EXACT_PINS = {
    "m289": [30, None],
    "b70": [5, {"turn": 6, "field": "n_bases", "sim": 18, "golden": 19}],
    "retry": [6, {"turn": 7, "field": "n_bases", "sim": 19, "golden": 18}],
}
SIM_INBAND_PINS = {
    "turns_total": 50, "turns_in": 30, "cells_total": 200, "cells_in": 160,
    "out_fields": {"year": 0, "n_bases": 20, "bases_ours": 0, "units_ours": 20},
    "first_out": [31, "n_bases", 23, 24, 24], "last_out": [50, "units_ours", 9, 5, 5],
    "leading_in_band": 30,
}
SIM_TWO_PINS = {"turns_total": 8, "turns_in": 8, "cells_total": 32, "cells_in": 32,
                "leading_in_band": 8, "exact_leading": {"b70": 5, "retry": 6}}
# pinned artifact identity + rendered-table + two-launch-band content hashes
DIGEST_PIN = "858fc50b0870dd2b"
TWO_BAND_SHA = "8a2076ec277570fb"
BAND_TEXT_SHA = "a9e838858eb79c07"
TWO_TEXT_SHA = "9a51fa8f991cea9d"


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def load_runs():
    """Load all 6 recorded runs with the generic B71 loader -> {tag: run}."""
    return {s["tag"]: bg.load_run(s["path"]) for s in RUNS}


def obs_of(loaded):
    return {tag: bg.run_obs(g) for tag, g in loaded.items()}


def expected_n(turn):
    return 3 if turn < 8 else (2 if turn < 30 else 1)


def band_of(loaded_obs, tags):
    """Per turn x field [min, max, n] over the runs in `tags` that have that turn."""
    max_t = max(len(loaded_obs[t]) for t in tags)
    band = []
    for t in range(max_t):
        row = {}
        for f in FIELDS:
            vals = [loaded_obs[tag][t][f] for tag in tags if t < len(loaded_obs[tag])]
            row[f] = [min(vals), max(vals), len(vals)]
        band.append(row)
    return band


def determinism_of(band, min_n=2):
    """Per field: deterministic iff min == max on every band turn with n >= min_n."""
    out = {}
    for f in FIELDS:
        det, var, n1 = 0, 0, 0
        for t, row in enumerate(band):
            lo, hi, n = row[f]
            if n < min_n:
                n1 += 1
                continue
            if lo == hi:
                det += 1
            else:
                var += 1
        out[f] = {"det_turns": det, "var_turns": var,
                  "var": [t for t, row in enumerate(band)
                          if row[f][2] >= min_n and row[f][0] != row[f][1]],
                  "n1_turns": n1,
                  "kind": "deterministic" if var == 0 else "run-varying"}
    return out


def in_band_cells(obs, band):
    """Out-of-band cells: [{turn (1-based), field, value, lo, hi}] over min(len) turns."""
    out = []
    for t in range(min(len(obs), len(band))):
        turn = obs[t].get("turn", t) + 1
        for f in FIELDS:
            lo, hi, _n = band[t][f]
            v = obs[t][f]
            if not (lo <= v <= hi):
                out.append({"turn": turn, "field": f, "value": v, "lo": lo, "hi": hi})
    return out


def leading_in_band(obs, band):
    n = min(len(obs), len(band))
    out_turns = {c["turn"] - 1 for c in in_band_cells(obs[:n], band[:n])}
    k = 0
    for t in range(n):
        if t in out_turns:
            break
        k += 1
    return k


def sim_scoring(obs, loaded_obs, band, two_band):
    exact = {}
    for tag in BAND_TAGS:
        sc, div = sop.score(obs, loaded_obs[tag])
        exact[tag] = [sc, div]
    out = in_band_cells(obs, band)
    out_turns = sorted({c["turn"] for c in out})
    fields_out = {f: sum(1 for c in out if c["field"] == f) for f in FIELDS}
    inb = {
        "turns_total": len(obs), "turns_in": len(obs) - len(out_turns),
        "cells_total": len(obs) * len(FIELDS), "cells_in": len(obs) * len(FIELDS) - len(out),
        "out_fields": fields_out, "out_cells": len(out),
        "first_out": [out[0]["turn"], out[0]["field"], out[0]["value"], out[0]["lo"], out[0]["hi"]]
        if out else None,
        "last_out": [out[-1]["turn"], out[-1]["field"], out[-1]["value"], out[-1]["lo"],
                     out[-1]["hi"]] if out else None,
        "leading_in_band": leading_in_band(obs, band),
        "out": out,
    }
    win = min(len(loaded_obs[LAUNCH_TAGS[0]]), len(loaded_obs[LAUNCH_TAGS[1]]))
    two_out = in_band_cells(obs[:win], two_band[:win])
    two = {
        "turns_total": win, "turns_in": win - len({c["turn"] for c in two_out}),
        "cells_total": win * len(FIELDS), "cells_in": win * len(FIELDS) - len(two_out),
        "out": two_out, "leading_in_band": leading_in_band(obs[:win], two_band[:win]),
        "exact_leading": {tag: exact[tag][0] for tag in LAUNCH_TAGS},
    }
    return {"exact": exact, "inband": inb, "two_launch": two}


def _probe(name, cell, value, expected, out, extra=None):
    at = [c for c in out if c["turn"] == cell[0] and c["field"] == cell[1]]
    if expected == "rejected":
        ok = len(at) == 1 and at[0]["value"] == value
    else:
        ok = len(at) == 0
    p = {"name": name, "cell": [cell[0], cell[1]], "value": value, "expected": expected,
         "out_at_cell": len(at), "ok": ok}
    if extra:
        p.update(extra)
    return p


def _with(obs, t, field, value):
    c = [dict(o) for o in obs]
    c[t][field] = value
    return c


def synthetic_probes(obs, band):
    """Synthetic rejection controls: an out-of-band cell (max+1 / min-1) must be rejected at
    exactly that turn/field; min/max boundary values are accepted; one out cell in a full trace
    fails the band verdict."""
    probes = []
    # above max: turn index 5 (1-based turn 6) n_bases band [18,19] -> 20
    t, f = 5, "n_bases"
    hi = band[t][f][1]
    probes.append(_probe("above-max", (t + 1, f), hi + 1, "rejected",
                         in_band_cells(_with(obs, t, f, hi + 1), band)))
    # below min: turn index 9 (1-based turn 10) units_ours band [6,7] -> 5
    t, f = 9, "units_ours"
    lo = band[t][f][0]
    probes.append(_probe("below-min", (t + 1, f), lo - 1, "rejected",
                         in_band_cells(_with(obs, t, f, lo - 1), band)))
    # boundary values accepted (min and max of a 2-value cell)
    t, f = 5, "n_bases"
    lo, hi, _n = band[t][f]
    probes.append(_probe("boundary-min", (t + 1, f), lo, "accepted",
                         in_band_cells(_with(obs, t, f, lo), band)))
    probes.append(_probe("boundary-max", (t + 1, f), hi, "accepted",
                         in_band_cells(_with(obs, t, f, hi), band)))
    # single-value band: turn 1 year 2151 accepted, 2152 rejected
    t, f = 0, "year"
    lo = band[t][f][0]
    probes.append(_probe("single-value-in", (t + 1, f), lo, "accepted",
                         in_band_cells(_with(obs, t, f, lo), band)))
    probes.append(_probe("single-value-out", (t + 1, f), lo + 1, "rejected",
                         in_band_cells(_with(obs, t, f, lo + 1), band)))
    # full-trace synthetic: turn 1 n_bases 19 (band [18,18]) -> one extra out cell, turns_in 29
    bad = _with(obs, 0, "n_bases", 19)
    out_bad = in_band_cells(bad, band)
    turns_bad = len(obs) - len({c["turn"] for c in out_bad})
    t_ok = len(obs) - len({c["turn"] for c in in_band_cells(obs, band)})
    ok_full = (len(out_bad) == len(in_band_cells(obs, band)) + 1 and turns_bad == t_ok - 1
               and any(c["turn"] == 1 and c["field"] == "n_bases" for c in out_bad))
    probes.append({"name": "full-trace-one-cell-out", "cell": [1, "n_bases"], "value": 19,
                   "expected": "rejected", "out_at_cell": 1 if ok_full else 0, "ok": ok_full,
                   "turns_in_control": t_ok, "turns_in_bad": turns_bad})
    return probes


def probes_ok(probes):
    return len(probes) == 7 and all(p["ok"] for p in probes)


def sim_summary(sc):
    return {"exact": sc["exact"],
            "inband": {k: v for k, v in sc["inband"].items() if k != "out"},
            "two_launch": {k: v for k, v in sc["two_launch"].items() if k != "out"}}


def build_table(loaded, obs, band, two_band, det, sims):
    """The canonical artifact table (all JSON-safe: tuples -> lists)."""
    unbanded = []
    for s in RUNS:
        if s["band"]:
            continue
        unbanded.append({"tag": s["tag"], "header_tag": s["header_tag"], "sha16": s["sha16"],
                         "seed": s["seed"], "turns": s["turns"], "start": dict(s["start"]),
                         "final_year": s["final_year"], "band": False,
                         "note": "different start year — listed, not banded"})
    return {
        "schema": SCHEMA, "comparator": "sim.play.score", "fields": list(FIELDS),
        "n_turns": N_TURNS, "band_tags": list(BAND_TAGS),
        "two_launch_tags": list(LAUNCH_TAGS), "unbanded_tags": list(UNBANDED_TAGS),
        "band": [dict({"turn": t}, **{f: list(band[t][f]) for f in FIELDS})
                 for t in range(len(band))],
        "two_launch_band": [dict({"turn": t}, **{f: list(two_band[t][f]) for f in FIELDS})
                            for t in range(len(two_band))],
        "determinism": det,
        "sim": {m: sim_summary(sims[m]["score"]) | {"digest": sims[m]["digest"]}
                for m in ("new", "sav")},
        "unbanded": unbanded,
    }


def blob_of(table):
    return json.dumps(table, sort_keys=True, separators=(",", ":"))


def digest_of(table):
    return hashlib.sha256(blob_of(table).encode()).hexdigest()[:16]


def fmt_cell(c):
    return "%s..%s n=%d" % (c[0], c[1], c[2])


def fmt_band_line(t, row):
    return ("    band t=%-2d  %s" % (t, "  ".join("%s %s" % (f, fmt_cell(row[f]))
                                                  for f in FIELDS)))


def build_sims(loaded_obs, band, two_band):
    sims = {}
    for mode in ("new", "sav"):
        r = sop.play(mode, turns=N_TURNS)
        o = sop.trace_obs(r["snaps"])
        sims[mode] = {"digest": r["digest"], "obs": o,
                      "score": sim_scoring(o, loaded_obs, band, two_band)}
    return sims


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def evaluate():
    R = Report()
    R.say("B79  sim.goldenband: per turn x field band (min/max/n) over recorded evidence/ traces")
    R.say("     banded same-start family (2150/18/1/6/p3, aligned by trace turn): %s -> n=3 t0-7, "
          "n=2 t8-29, n=1 t30-49; two-launch band %s; unbanded different-start rows %s"
          % (list(BAND_TAGS), list(LAUNCH_TAGS), list(UNBANDED_TAGS)))

    loaded = load_runs()
    obs = obs_of(loaded)
    band = band_of(obs, BAND_TAGS)
    two_band = band_of(obs, LAUNCH_TAGS)
    det = determinism_of(band)
    sims = build_sims(obs, band, two_band)

    R.say("")
    R.say("BAND  per turn x field [min, max, n] over %s (%d turns)" % (list(BAND_TAGS), len(band)))
    for t, row in enumerate(band):
        R.say(fmt_band_line(t, row))
    R.say("TWO-LAUNCH BAND  over %s: n=2 turns 0..7, n=1 turns 8..49" % (list(LAUNCH_TAGS),))
    for t in range(8):
        R.say(fmt_band_line(t, two_band[t]))
    R.say("")
    R.say("DETERMINISM  over band turns with n>=2 (turns 0..29, 30 turns)")
    for f in FIELDS:
        d = det[f]
        R.say("    %-10s %-13s det %2d var %2d n1 %2d  var_turns(1-based) %s"
              % (f, d["kind"], d["det_turns"], d["var_turns"], d["n1_turns"],
                 [t + 1 for t in d["var"]]))
    R.say("")
    R.say("SIM SCORING  exact (sim.play.score vs one recording) vs in-band (inside [min,max])")
    for m in ("new", "sav"):
        sc = sims[m]["score"]
        R.say("    %-3s digest %s  exact m289 %s / b70 %s / retry %s  in-band %d/%d turns %d/%d "
              "cells (out %d: %s) first_out %s last_out %s  two-launch in-band %d/%d turns "
              "%d/%d cells, exact leading b70 %d retry %d"
              % (m, sims[m]["digest"], sc["exact"]["m289"], sc["exact"]["b70"],
                 sc["exact"]["retry"], sc["inband"]["turns_in"], sc["inband"]["turns_total"],
                 sc["inband"]["cells_in"], sc["inband"]["cells_total"],
                 sc["inband"]["out_cells"], sc["inband"]["out_fields"],
                 sc["inband"]["first_out"], sc["inband"]["last_out"],
                 sc["two_launch"]["turns_in"], sc["two_launch"]["turns_total"],
                 sc["two_launch"]["cells_in"], sc["two_launch"]["cells_total"],
                 sc["two_launch"]["exact_leading"]["b70"],
                 sc["two_launch"]["exact_leading"]["retry"]))
    R.say("")
    R.say("UNBANDED  different-start runs — listed, never mixed into the band")
    for s in RUNS:
        if s["band"]:
            continue
        st = s["start"]
        R.say("    unbanded %-8s sha16 %s seed %d turns %d start %d/%d/%d/%d p%d final y%d"
              % (s["tag"], s["sha16"], s["seed"], s["turns"], st["year"], st["n_bases"],
                 st["bases_ours"], st["units_ours"], st["player"], s["final_year"]))

    # ---------------- G0: pins + headers + membership ----------------
    obs_pins = {s["tag"]: sha16(s["path"]) for s in RUNS}
    exp_pins = {s["tag"]: s["sha16"] for s in RUNS}
    bad = [s["tag"] for s in RUNS if obs_pins[s["tag"]] != s["sha16"]]
    hdr_ok, hdr_lines = True, []
    for s in RUNS:
        g = loaded[s["tag"]]
        h = g["state"]
        ok = (g["tag"] == s["header_tag"] and g["seed"] == s["seed"]
              and g["turns"] == s["turns"] and len(g["rows"]) == s["turns"]
              and g["load"] is None and "--no-orders" in (g["argv"] or [])
              and all(h[k] == s["start"][k] for k in START_FIELDS)
              and g["rows"][-1]["year_after"] == s["final_year"])
        hdr_ok = hdr_ok and ok
        hdr_lines.append("%s(hdr %s) seed %d turns %d start %d/%d/%d/%d p%d final y%d"
                         % (s["tag"], g["tag"], g["seed"], g["turns"], h["year"], h["n_bases"],
                            h["bases_ours"], h["units_ours"], h["player"],
                            g["rows"][-1]["year_after"]))
    bset = tuple(s["tag"] for s in RUNS if s["band"])
    uset = tuple(s["tag"] for s in RUNS if not s["band"])
    memb = (bset == BAND_TAGS and uset == UNBANDED_TAGS
            and all(s["start"]["year"] == 2150 for s in RUNS if s["band"])
            and all(s["start"]["year"] != 2150 for s in RUNS if not s["band"])
            and len({s["start"]["year"] for s in RUNS if not s["band"]}) == 3)
    R.say("")
    R.say("G0  pins observed %s expected %s bad %s | %s | band %s unbanded %s membership %s"
          % (obs_pins, exp_pins, bad, " ; ".join(hdr_lines), list(bset), list(uset), memb))
    R.gate("G0 pins + headers", not bad and hdr_ok and memb,
           "6 recorded traces sha256[:16] observed == pins; every header tag/seed/turns/load "
           "None/--no-orders/start state/final year == pinned literal; banded set == the 3 "
           "start-2150 runs, unbanded set == the 3 different-start runs (2151/2162/2188)")

    # ---------------- G1: band construction ----------------
    n_ok = len(band) == N_TURNS and all(
        band[t][f][2] == expected_n(t) and band[t][f][0] <= band[t][f][1]
        for t in range(len(band)) for f in FIELDS)
    key_bad = [(t, f, tuple(band[t][f]), KEY_CELLS[(t, f)])
               for (t, f) in KEY_CELLS if tuple(band[t][f]) != KEY_CELLS[(t, f)]]
    tw_ok = (len(two_band) == N_TURNS
             and all(two_band[t][f][2] == (2 if t < 8 else 1) for t in range(len(two_band))
                     for f in FIELDS)
             and all(tuple(two_band[t][f]) == pin for (t, f), pin in TWO_PINS.items()))
    two_rows = [dict({"turn": t}, **{f: list(two_band[t][f]) for f in FIELDS}) for t in range(8)]
    two_sha = hashlib.sha256(json.dumps(two_rows, sort_keys=True, separators=(",", ":"))
                             .encode()).hexdigest()[:16]
    two_sha_ok = two_sha == TWO_BAND_SHA
    tw_ok = tw_ok and two_sha_ok
    n2_cells = sum(1 for t in range(8) for f in FIELDS if two_band[t][f][2] == 2)
    n1_cells = sum(1 for t in range(len(two_band)) for f in FIELDS if two_band[t][f][2] == 1)
    sum_n = sum(band[t][f][2] for t in range(len(band)) for f in FIELDS)
    mixed = band_of(obs, BAND_TAGS + ("m294adv",))
    mix_ok = (mixed[0]["year"] != band[0]["year"]
              and obs["m294adv"][0]["year"] == 2152
              and all(t not in BAND_TAGS for t in UNBANDED_TAGS))
    R.say("G1  band turns %d n ok %s key_bad %s sum_n %d cells %d | two-launch turns %d n2_cells "
          "%d n1_cells %d pins ok %s cells_sha %s (pin %s) | mixed[t0] year %s != band[t0] year "
          "%s, unbanded never banded %s"
          % (len(band), n_ok, key_bad, sum_n, len(band) * len(FIELDS), len(two_band), n2_cells,
             n1_cells, tw_ok, two_sha, TWO_BAND_SHA, mixed[0]["year"], band[0]["year"], mix_ok))
    R.gate("G1 band construction", n_ok and not key_bad and tw_ok and n2_cells == 32
           and n1_cells == 168 and sum_n == 352 and mix_ok,
           "3-run band = 50 turns, n == 3 turns 0..7 / 2 turns 8..29 / 1 turns 30..49, min<=max, "
           "pinned key cells + sum_n 352 + 200 cells; two-b70-launch band computed: 50 turns, "
           "n=2 on turns 0..7 (32 cells) and n=1 after (168 cells), pinned cells + all 32 n=2 "
           "cell triples sha16 %s == pin %s; mixing m294adv into the band would change turn-0 "
           "year %s -> %s, so unbanded rows stay out"
           % (two_sha, TWO_BAND_SHA, band[0]["year"], mixed[0]["year"]))

    # ---------------- G2: determinism classification ----------------
    det_bad, det_lines = [], []
    for f in FIELDS:
        d = det[f]
        pin = DET_PINS[f]
        ok = (d["det_turns"], d["var_turns"], d["var"]) == pin and d["n1_turns"] == 20
        if not ok:
            det_bad.append(f)
        det_lines.append("%s %s det %d var %d n1 %d var %s"
                         % (f, d["kind"], d["det_turns"], d["var_turns"], d["n1_turns"],
                            d["var"]))
    classes = (det["year"]["kind"] == "deterministic" and det["bases_ours"]["kind"] == "deterministic"
               and det["n_bases"]["kind"] == "run-varying" and det["units_ours"]["kind"] == "run-varying")
    R.say("G2  %s | both classes present %s bad %s" % (" ; ".join(det_lines), classes, det_bad))
    R.gate("G2 determinism classification", not det_bad and classes,
           "over the 30 band turns with n>=2: year deterministic 30/0 and bases_ours 30/0; "
           "n_bases deterministic 12 / run-varying 18 (var turns pinned) and units_ours 17/13 "
           "(var turns pinned); n=1 turns 30..49 excluded (20 per field); both classes present")

    # ---------------- G3: sim scoring in-band vs exact ----------------
    g3_bad, g3_lines = [], []
    for m in ("new", "sav"):
        sc, dg = sims[m]["score"], sims[m]["digest"]
        pinscore = sop.SCORE_NEW if m == "new" else sop.SCORE_SAV
        ex_ok = (sc["exact"] == SIM_EXACT_PINS and sc["exact"]["m289"][0] == pinscore)
        inb_pin = {k: sc["inband"][k] for k in SIM_INBAND_PINS}
        inb_ok = inb_pin == SIM_INBAND_PINS
        tw = sc["two_launch"]
        tw_ok = (all(tw[k] == SIM_TWO_PINS[k] for k in SIM_TWO_PINS if k != "exact_leading")
                 and tw["exact_leading"] == SIM_TWO_PINS["exact_leading"])
        ok = dg == SIM_DIGESTS[m] and ex_ok and inb_ok and tw_ok
        if not ok:
            g3_bad.append(m)
        g3_lines.append("%s digest %s exact_ok %s inband_ok %s two_ok %s" % (m, dg, ex_ok, inb_ok, tw_ok))
    same_modes = sims["new"]["obs"] == sims["sav"]["obs"]
    distinct_modes = sims["new"]["digest"] != sims["sav"]["digest"]
    R.say("G3  %s | modes identical obs %s digest distinct %s bad %s"
          % (" ; ".join(g3_lines), same_modes, distinct_modes, g3_bad))
    R.gate("G3 sim scoring in-band vs exact", not g3_bad and same_modes and distinct_modes,
           "both modes: digest pinned (new %s, sav %s); exact vs m289 30/None == SLICE SCORE pin; "
           "exact vs b70 5 div turn 6 n_bases 18 vs 19; exact vs retry 6 div turn 7 n_bases 19 vs "
           "18; in-band over full band 30/50 turns, 160/200 cells, 40 out (n_bases 20, units_ours "
           "20, year 0, bases_ours 0), first_out turn 31 n_bases 23 vs [24,24], last_out turn 50 "
           "units_ours 9 vs [5,5], leading in-band 30; two-launch band in-band 8/8 turns 32/32 "
           "cells while exact leading is 5 (b70) / 6 (retry); both modes identical observables"
           % (SIM_DIGESTS["new"], SIM_DIGESTS["sav"]))

    # ---------------- G4: synthetic rejection ----------------
    probes = synthetic_probes(sims["new"]["obs"], band)
    names = ["above-max", "below-min", "boundary-min", "boundary-max", "single-value-in",
             "single-value-out", "full-trace-one-cell-out"]
    shape_ok = [p["name"] for p in probes] == names
    R.say("")
    R.say("G4  probes: %s | shape %s ok %s"
          % (" ; ".join("%s cell t%d %s val %s exp %s out@cell %d -> %s"
                        % (p["name"], p["cell"][0], p["cell"][1], p["value"], p["expected"],
                           p["out_at_cell"], "ok" if p["ok"] else "BAD") for p in probes),
             shape_ok, probes_ok(probes)))
    R.gate("G4 synthetic rejection", shape_ok and probes_ok(probes),
           "synthetic above-max cell (turn 6 n_bases 20 > max 19) rejected at that exact cell; "
           "below-min (turn 10 units_ours 5 < min 6) rejected; boundary min/max accepted; "
           "single-value band turn 1 year 2151 accepted and 2152 rejected; a one-cell-out full "
           "trace is rejected with turns_in 30 -> 29 and one extra out cell")

    # ---------------- G5: artifact blob ----------------
    table = build_table(loaded, obs, band, two_band, det, sims)
    blob = blob_of(table)
    digest = digest_of(table)
    rt = json.loads(blob)
    a_ok = (rt == table and rt["schema"] == SCHEMA and rt["comparator"] == "sim.play.score"
            and rt["fields"] == list(FIELDS) and rt["n_turns"] == N_TURNS
            and rt["band_tags"] == list(BAND_TAGS) and rt["two_launch_tags"] == list(LAUNCH_TAGS)
            and rt["unbanded_tags"] == list(UNBANDED_TAGS)
            and len(rt["band"]) == N_TURNS and len(rt["two_launch_band"]) == N_TURNS
            and set(rt["determinism"]) == set(FIELDS)
            and set(rt["sim"]) == {"new", "sav"}
            and [u["tag"] for u in rt["unbanded"]] == list(UNBANDED_TAGS)
            and all(u["band"] is False for u in rt["unbanded"])
            and digest == hashlib.sha256(blob_of(table).encode()).hexdigest()[:16]
            and digest == DIGEST_PIN and bool(digest))
    R.say("G5  artifact %s round-trip %s digest %s == pin %s (%d B) band %d two-launch %d "
          "unbanded %d"
          % (SCHEMA, rt == table, digest, DIGEST_PIN, len(blob), len(rt["band"]),
             len(rt["two_launch_band"]), len(rt["unbanded"])))
    R.gate("G5 artifact blob", a_ok,
           "canonical JSON blob %d B (schema %s, band 50 turns, two-launch band 50 turns, "
           "determinism 4 fields, sim new/sav, 3 separate unbanded rows band=False) parses back "
           "equal to the table; digest = sha256(blob)[:16] == pinned %s"
           % (len(blob), SCHEMA, DIGEST_PIN))

    # ---------------- G6: determinism x2 + shape ----------------
    loaded2 = load_runs()
    obs2 = obs_of(loaded2)
    band2 = band_of(obs2, BAND_TAGS)
    two2 = band_of(obs2, LAUNCH_TAGS)
    det2 = determinism_of(band2)
    sims2 = build_sims(obs2, band2, two2)
    table2 = build_table(loaded2, obs2, band2, two2, det2, sims2)
    bl2, dg2 = blob_of(table2), digest_of(table2)
    band_lines = [fmt_band_line(t, band[t]) for t in range(len(band))]
    two_lines = [fmt_band_line(t, two_band[t]) for t in range(8)]
    unbanded_lines = ["unbanded %s" % s["tag"] for s in RUNS if not s["band"]]
    band_text, two_text, unb_text = "\n".join(band_lines), "\n".join(two_lines), "\n".join(unbanded_lines)
    band_sha = hashlib.sha256(band_text.encode()).hexdigest()[:16]
    two_sha = hashlib.sha256(two_text.encode()).hexdigest()[:16]
    fields_ok = all(all(f in ln for f in FIELDS) and " band t=" in ln and ".." in ln and " n=" in ln
                    for ln in band_lines + two_lines)
    shape = (len(band_lines) == N_TURNS and len(two_lines) == 8
             and len(unbanded_lines) == len(UNBANDED_TAGS)
             and all(t in unb_text for t in UNBANDED_TAGS)
             and all(t not in band_text for t in UNBANDED_TAGS)
             and "unbanded" not in band_text and fields_ok
             and band_sha == BAND_TEXT_SHA and two_sha == TWO_TEXT_SHA)
    det_ok = (bl2 == blob and dg2 == digest and digest == DIGEST_PIN and dg2 == DIGEST_PIN
              and shape)
    R.say("")
    R.say("G6  determinism: second build blob identical %s digest %s / %s (pin %s); band lines %d "
          "text_sha %s (pin %s), two-launch lines %d text_sha %s (pin %s), unbanded rows %d, "
          "unbanded tags in band block %s fields_ok %s"
          % (bl2 == blob, digest, dg2, DIGEST_PIN, len(band_lines), band_sha, BAND_TEXT_SHA,
             len(two_lines), two_sha, TWO_TEXT_SHA, len(unbanded_lines),
             any(t in band_text for t in UNBANDED_TAGS), fields_ok))
    R.gate("G6 determinism + table shape", det_ok,
           "two in-process builds (fresh loads + fresh sim runs) give the identical blob and "
           "pinned digest %s; rendered band block pinned by sha16 %s == %s (50 turn lines, all "
           "4 fields each) and two-launch block sha16 %s == %s (8 lines); 3 different-start rows "
           "(m294adv, m292, m294) listed separately, none in the band"
           % (DIGEST_PIN, band_sha, BAND_TEXT_SHA, two_sha, TWO_TEXT_SHA))
    return table, digest, R


def accept(out_path=EVID):
    table, digest, R = evaluate()
    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        R.say("FAIL B79: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc = 1
    else:
        R.say("PASS B79: %d/%d gates  digest %s" % (n_ok, n_all, digest))
        rc = 0
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return rc


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.goldenband")
    ap.add_argument("--out", default=EVID)
    a = ap.parse_args(argv)
    return accept(out_path=a.out)


if __name__ == "__main__":
    sys.exit(main())

"""sim.bandwork - rung B84 (slice P42): divergence classification over the B79 same-start band.

Recomputes the B79 goldenband artifact blob (sim.goldenband), verifies its digest against the
pin 858fc50b0870dd2b, then classifies every sim-vs-golden cell (both sim.play modes `new` and
`sav`, 50 turns x 4 fields) using ONLY the blob's [lo,hi,n] band cells and the sim observable:

  agreement         lo == hi == v
  in-band divergence lo <= v <= hi and lo < hi   (RNG-plausible: inside the recorded spread)
  out-of-band       v < lo or v > hi             (model gap; direction + gap size)

Also emits the per-field determinism map (from the blob's `determinism`: deterministic iff
identical across all banded runs on every n>=2 turn) and the ranked out-of-band worklist.

  python3 -u -m sim.bandwork  ->  PASS B84: <n>/<n> gates  digest <hex16>
  writes evidence/b84_bandwork.txt.  Zero box, zero /proc, zero gdb, zero game-binary load.
"""
import argparse
import hashlib
import json
import os
import sys

from . import goldenband as bg
from . import play as sop

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b84_bandwork.txt")
SCHEMA = "smac-bandwork/1"
FIELDS = sop.FIELDS
N_TURNS = 50
B79_SCHEMA = "smac-goldenband/1"
B79_DIGEST_PIN = "858fc50b0870dd2b"
SIM_DIGESTS = {"new": "953df090e2ab3b41", "sav": "cacf0e33cf43875d"}


def sha16(s):
    return hashlib.sha256(s.encode()).hexdigest()[:16]


def expected_n(t):
    return 3 if t < 8 else (2 if t < 30 else 1)


def build_b79():
    """Recompute the B79 artifact (canonical blob + digest) and the sim observables."""
    loaded = bg.load_runs()
    obs = bg.obs_of(loaded)
    band = bg.band_of(obs, bg.BAND_TAGS)
    two_band = bg.band_of(obs, bg.LAUNCH_TAGS)
    det = bg.determinism_of(band)
    sims = bg.build_sims(obs, band, two_band)
    table = bg.build_table(loaded, obs, band, two_band, det, sims)
    return {"blob": bg.blob_of(table), "digest": bg.digest_of(table),
            "obs": {m: sims[m]["obs"] for m in ("new", "sav")},
            "sim_digests": {m: sims[m]["digest"] for m in ("new", "sav")}}


def cell_class(v, cell):
    """Classify one sim value v against a B79 [lo, hi, n] band cell."""
    lo, hi, _n = cell
    if lo == hi == v:
        return ("agreement", None, 0, None)
    if lo <= v <= hi:
        return ("in_band", None, 0, None)
    if v < lo:
        return ("out_of_band", "below", lo - v, lo)
    return ("out_of_band", "above", v - hi, hi)


def classify(obs, blob):
    """Classify every turn x field cell of `obs` against blob['band'] only."""
    band = blob["band"]
    fields = blob["fields"]
    counts = {"agreement": 0, "in_band": 0, "out_of_band": 0}
    by_field = {f: {"agreement": 0, "in_band": 0, "out_of_band": 0} for f in fields}
    in_cells, out_cells = [], []
    turns = min(len(obs), len(band))
    for t in range(turns):
        for f in fields:
            v, cell = obs[t][f], band[t][f]
            k, d, g, bd = cell_class(v, cell)
            counts[k] += 1
            by_field[f][k] += 1
            rec = {"turn": t + 1, "field": f, "value": v, "lo": cell[0], "hi": cell[1], "n": cell[2]}
            if k == "in_band":
                in_cells.append(rec)
            elif k == "out_of_band":
                out_cells.append(dict(rec, direction=d, gap=g, boundary=bd))
    out_turns = sorted({c["turn"] for c in out_cells})
    lead = 0
    for t in range(1, turns + 1):
        if t in out_turns:
            break
        lead += 1
    return {"turns_total": turns, "cells_total": sum(counts.values()), "counts": counts,
            "by_field": by_field, "in_band_cells": in_cells, "out_of_band_cells": out_cells,
            "out_turns": out_turns, "in_band_clean": len(out_cells) == 0,
            "leading_in_band_turns": lead}


def determinism_map(blob):
    """Per-field determinism map from the B79 blob's `determinism` (var turns 1-based)."""
    det = blob["determinism"]
    fields = {}
    for f in blob["fields"]:
        d = det[f]
        fields[f] = {"kind": d["kind"], "det_turns": d["det_turns"],
                     "var_turns": d["var_turns"], "n1_turns": d["n1_turns"],
                     "var": [t + 1 for t in d["var"]]}
    return {"fields": fields,
            "deterministic_fields": [f for f in blob["fields"]
                                     if fields[f]["kind"] == "deterministic"],
            "run_varying_fields": [f for f in blob["fields"]
                                   if fields[f]["kind"] == "run-varying"]}


def _make_gap(field, cells):
    dirs = sorted({c["direction"] for c in cells})
    direction = dirs[0] if len(dirs) == 1 else "mixed"
    first, last = cells[0], cells[-1]
    return {"field": field, "first_turn": first["turn"], "last_turn": last["turn"],
            "cells": len(cells), "direction": direction,
            "first": [first["turn"], first["value"], first["lo"], first["hi"], first["gap"]],
            "last": [last["turn"], last["value"], last["lo"], last["hi"], last["gap"]],
            "max_gap": max(c["gap"] for c in cells),
            "total_gap": sum(c["gap"] for c in cells)}


def rank_key(g):
    """Deterministic worklist order: total_gap desc, cells desc, first turn asc, field asc."""
    return (-g["total_gap"], -g["cells"], g["first_turn"], g["field"])


def worklist(out_cells):
    """Group contiguous out-of-band cells per field into gaps; rank by total_gap desc,
    cells desc, first_turn asc, field asc (deterministic total order)."""
    byf = {}
    for c in out_cells:
        byf.setdefault(c["field"], []).append(c)
    gaps = []
    for f, cells in byf.items():
        cells = sorted(cells, key=lambda c: c["turn"])
        cur = []
        for c in cells:
            if cur and c["turn"] != cur[-1]["turn"] + 1:
                gaps.append(_make_gap(f, cur))
                cur = []
            cur.append(c)
        if cur:
            gaps.append(_make_gap(f, cur))
    gaps.sort(key=rank_key)
    for i, g in enumerate(gaps):
        g["rank"] = i + 1
    return gaps


def _with(obs, t, field, value):
    c = [dict(o) for o in obs]
    c[t][field] = value
    return c


def _probe_real(name, obs, blob, t, f, value, expect, direction=None, gap=None):
    res = classify(_with(obs, t, f, value), blob)
    turn = t + 1
    hit_out = [c for c in res["out_of_band_cells"]
               if c["turn"] == turn and c["field"] == f and c["value"] == value]
    hit_in = [c for c in res["in_band_cells"]
              if c["turn"] == turn and c["field"] == f and c["value"] == value]
    cc = cell_class(value, blob["band"][t][f])[0]
    if expect == "out_of_band":
        ok = (len(hit_out) == 1
              and (direction is None or hit_out[0]["direction"] == direction)
              and (gap is None or hit_out[0]["gap"] == gap))
        got = "out_of_band" if hit_out else ("in_band" if hit_in else "other")
    elif expect == "in_band":
        ok = len(hit_out) == 0 and len(hit_in) == 1
        got = "out_of_band" if hit_out else ("in_band" if hit_in else "other")
    else:  # agreement
        ok = len(hit_out) == 0 and len(hit_in) == 0 and cc == "agreement"
        got = "out_of_band" if hit_out else ("in_band" if hit_in else "agreement")
    p = {"name": name, "cell": [turn, f], "value": value, "expect": expect, "got": got,
         "ok": bool(ok)}
    if hit_out:
        p["direction"] = hit_out[0]["direction"]
        p["gap"] = hit_out[0]["gap"]
    return p


def synthetic_clean_obs(blob):
    """A trace that lies inside every band cell (v = lo): never out-of-band."""
    rows = []
    for row in blob["band"]:
        o = {"turn": row["turn"]}
        for f in blob["fields"]:
            o[f] = row[f][0]
        rows.append(o)
    return rows


def synthetic_probes(obs, blob):
    band = blob["band"]
    t, f = 5, "n_bases"
    lo, hi, _n = band[t][f]
    probes = [
        _probe_real("above-max", obs, blob, t, f, hi + 1, "out_of_band", "above", 1),
        _probe_real("below-min", obs, blob, 9, "units_ours",
                    band[9]["units_ours"][0] - 1, "out_of_band", "below", 1),
        _probe_real("boundary-min", obs, blob, t, f, lo, "in_band"),
        _probe_real("boundary-max", obs, blob, t, f, hi, "in_band"),
        _probe_real("single-value-in", obs, blob, 0, "year", band[0]["year"][0], "agreement"),
        _probe_real("single-value-out", obs, blob, 0, "year", band[0]["year"][0] + 1,
                    "out_of_band", "above", 1),
    ]
    clean = synthetic_clean_obs(blob)
    rc = classify(clean, blob)
    probes.append({"name": "clean-trace-clean", "cell": None, "value": None,
                   "expect": "in_band", "got": "in_band",
                   "out_of_band": rc["counts"]["out_of_band"],
                   "in_band_clean": rc["in_band_clean"],
                   "ok": rc["counts"]["out_of_band"] == 0 and rc["in_band_clean"] is True})
    bad = _with(clean, t, f, hi + 1)
    rb = classify(bad, blob)
    hit = [c for c in rb["out_of_band_cells"]
           if c["turn"] == t + 1 and c["field"] == f and c["value"] == hi + 1]
    prev_out = rc["counts"]["out_of_band"]
    ok = (len(rb["out_of_band_cells"]) == prev_out + 1
          and rb["counts"]["out_of_band"] == prev_out + 1
          and rb["in_band_clean"] is False
          and len(hit) == 1 and hit[0]["direction"] == "above" and hit[0]["gap"] == 1)
    probes.append({"name": "clean-trace-one-out", "cell": [t + 1, f], "value": hi + 1,
                   "expect": "out_of_band", "got": "out_of_band" if hit else "other",
                   "out_of_band": rb["counts"]["out_of_band"],
                   "in_band_clean": rb["in_band_clean"], "ok": bool(ok)})
    return probes


PROBE_NAMES = ["above-max", "below-min", "boundary-min", "boundary-max", "single-value-in",
               "single-value-out", "clean-trace-clean", "clean-trace-one-out"]


def probes_ok(probes):
    return (len(probes) == len(PROBE_NAMES)
            and [p["name"] for p in probes] == PROBE_NAMES
            and all(p["ok"] for p in probes))


def build_table(b79, detmap, classes, work, probes):
    return {
        "schema": SCHEMA,
        "b79_schema": b79["schema"],
        "b79_digest": b79["digest"],
        "fields": list(FIELDS),
        "n_turns": N_TURNS,
        "determinism": detmap,
        "modes": {m: {"digest": SIM_DIGESTS[m], "counts": classes[m]["counts"],
                      "by_field": classes[m]["by_field"],
                      "in_band_cells": classes[m]["in_band_cells"],
                      "out_of_band_cells": classes[m]["out_of_band_cells"],
                      "out_turns": classes[m]["out_turns"],
                      "leading_in_band_turns": classes[m]["leading_in_band_turns"],
                      "in_band_clean": classes[m]["in_band_clean"]}
                  for m in ("new", "sav")},
        "worklist": work,
        "probes": probes,
    }


def blob_of(table):
    return json.dumps(table, sort_keys=True, separators=(",", ":"))


def digest_of(table):
    return sha16(blob_of(table))


def fmt_cls_line(m, c):
    return ("    %-3s agree %d  in_band_divergence %d  out_of_band %d  cells %d  "
            "leading_in_band %d  in_band_clean %s"
            % (m, c["counts"]["agreement"], c["counts"]["in_band"],
               c["counts"]["out_of_band"], c["cells_total"],
               c["leading_in_band_turns"], c["in_band_clean"]))


def fmt_div_turns_line(m, c):
    parts = []
    for f in FIELDS:
        turns = sorted({x["turn"] for x in c["in_band_cells"] if x["field"] == f})
        parts.append("%s %s" % (f, turns))
    return "    %-3s in-band_divergence turns  %s" % (m, "  ".join(parts))


def fmt_work_line(g):
    return ("    #%d %-10s turns %d..%d cells %d %-5s first t%d %d vs [%d,%d] gap %d  "
            "last t%d %d vs [%d,%d] gap %d  max_gap %d total_gap %d"
            % (g["rank"], g["field"], g["first_turn"], g["last_turn"], g["cells"],
               g["direction"], g["first"][0], g["first"][1], g["first"][2], g["first"][3],
               g["first"][4], g["last"][0], g["last"][1], g["last"][2], g["last"][3],
               g["last"][4], g["max_gap"], g["total_gap"]))


# ---- pins (measured over the B79 blob 858fc50b0870dd2b; s352 lane p0) ----
B79_SUM_N = 352
B79_CELLS = 200
CLS_PINS = {"agreement": 129, "in_band": 31, "out_of_band": 40}
BY_FIELD_PINS = {
    "year": {"agreement": 50, "in_band": 0, "out_of_band": 0},
    "n_bases": {"agreement": 12, "in_band": 18, "out_of_band": 20},
    "bases_ours": {"agreement": 50, "in_band": 0, "out_of_band": 0},
    "units_ours": {"agreement": 17, "in_band": 13, "out_of_band": 20},
}
INBAND_TURNS_PINS = {
    "year": [], "bases_ours": [],
    "n_bases": [6, 7, 8, 10, 11, 12, 13, 14, 19, 20, 21, 22, 23, 24, 25, 26, 27, 30],
    "units_ours": [10, 11, 12, 16, 17, 19, 20, 21, 22, 23, 28, 29, 30],
}
FIRST_OUT = {"turn": 31, "field": "n_bases", "value": 23, "lo": 24, "hi": 24, "n": 1,
             "direction": "below", "gap": 1, "boundary": 24}
LAST_OUT = {"turn": 50, "field": "units_ours", "value": 9, "lo": 5, "hi": 5, "n": 1,
            "direction": "above", "gap": 4, "boundary": 5}
DET_PINS = {
    "year": {"kind": "deterministic", "det_turns": 30, "var_turns": 0, "n1_turns": 20, "var": []},
    "bases_ours": {"kind": "deterministic", "det_turns": 30, "var_turns": 0, "n1_turns": 20,
                   "var": []},
    "n_bases": {"kind": "run-varying", "det_turns": 12, "var_turns": 18, "n1_turns": 20,
                "var": [6, 7, 8, 10, 11, 12, 13, 14, 19, 20, 21, 22, 23, 24, 25, 26, 27, 30]},
    "units_ours": {"kind": "run-varying", "det_turns": 17, "var_turns": 13, "n1_turns": 20,
                   "var": [10, 11, 12, 16, 17, 19, 20, 21, 22, 23, 28, 29, 30]},
}
WORK_PINS = [
    {"rank": 1, "field": "n_bases", "first_turn": 31, "last_turn": 50, "cells": 20,
     "direction": "below", "first": [31, 23, 24, 24, 1], "last": [50, 23, 32, 32, 9],
     "max_gap": 9, "total_gap": 79},
    {"rank": 2, "field": "units_ours", "first_turn": 31, "last_turn": 50, "cells": 20,
     "direction": "above", "first": [31, 5, 3, 3, 2], "last": [50, 9, 5, 5, 4],
     "max_gap": 4, "total_gap": 57},
]
DIGEST_PIN = "34c1de2152ea57ee"
WORK_SHA = "7a76f59f496edeee"
CLASS_TEXT_SHA = "091dd604042cbfa1"
WORK_TEXT_SHA = "63797243e4ea2e0d"


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def inband_turns_by_field(cls):
    return {f: sorted({c["turn"] for c in cls["in_band_cells"] if c["field"] == f})
            for f in FIELDS}


def evaluate():
    R = Report()
    R.say("B84  sim.bandwork: divergence classification over the B79 same-start band "
          "(recomputed from the B79 artifact blob)")
    b79 = build_b79()
    parsed = json.loads(b79["blob"])
    b79_sha = sha16(b79["blob"])
    classes = {m: classify(b79["obs"][m], parsed) for m in ("new", "sav")}
    detmap = determinism_map(parsed)
    work = worklist(classes["new"]["out_of_band_cells"])
    probes = synthetic_probes(b79["obs"]["new"], parsed)

    R.say("     B79 blob schema %s digest %s (pin %s) band %d turns cells %d sum_n %d "
          "n profile 3 t0-7 / 2 t8-29 / 1 t30-49  sim digests new %s sav %s"
          % (parsed.get("schema"), b79_sha, B79_DIGEST_PIN, len(parsed["band"]),
             len(parsed["band"]) * len(FIELDS),
             sum(parsed["band"][t][f][2] for t in range(len(parsed["band"])) for f in FIELDS),
             b79["sim_digests"]["new"], b79["sim_digests"]["sav"]))
    R.say("")
    R.say("DETERMINISM MAP  from the B79 blob determinism (banded runs identical on n>=2 turns)")
    for f in FIELDS:
        d = detmap["fields"][f]
        R.say("    %-10s %-13s det %2d var %2d n1 %2d  var_turns(1-based) %s"
              % (f, d["kind"], d["det_turns"], d["var_turns"], d["n1_turns"], d["var"]))
    R.say("    deterministic fields %s  run-varying fields %s"
          % (detmap["deterministic_fields"], detmap["run_varying_fields"]))
    R.say("")
    R.say("CLASSIFICATION  sim vs B79 band cells: agreement (lo==hi==v) / in-band "
          "divergence (lo<=v<=hi, lo<hi) / out-of-band (v<lo or v>hi, model gap)")
    cl_lines = []
    for m in ("new", "sav"):
        c = classes[m]
        l1 = fmt_cls_line(m, c)
        l2 = fmt_div_turns_line(m, c)
        cl_lines += [l1, l2]
        R.say(l1)
        R.say(l2)
        R.say("    %-3s first_out %s  last_out %s  out_fields %s"
              % (m, c["out_of_band_cells"][0] if c["out_turns"] else None,
                 c["out_of_band_cells"][-1] if c["out_turns"] else None,
                 {f: c["by_field"][f]["out_of_band"] for f in FIELDS}))
    R.say("")
    R.say("RANKED OUT-OF-BAND WORKLIST  (contiguous gaps per field; rank total_gap desc, "
          "cells desc, first_turn asc, field)")
    w_lines = [fmt_work_line(g) for g in work]
    for ln in w_lines:
        R.say(ln)
    R.say("")
    R.say("PROBES  synthetic rejection controls (above-max / below-min, boundaries accepted, "
          "clean trace in-band-clean then one flipped out-of-band cell fails)")
    for p in probes:
        extra = ""
        if "out_of_band" in p:
            extra = " out_of_band %d in_band_clean %s" % (p["out_of_band"], p["in_band_clean"])
        R.say("    %-20s cell %s value %s expect %-12s got %-12s ok %s%s"
              % (p["name"], p["cell"], p["value"], p["expect"], p["got"], p["ok"], extra))

    # ---------------- G0: B79 blob pins + integrity ----------------
    band = parsed["band"]
    n_ok = (len(band) == N_TURNS
            and all(band[t][f][2] == expected_n(t) and band[t][f][0] <= band[t][f][1]
                    for t in range(len(band)) for f in FIELDS))
    sum_n = sum(band[t][f][2] for t in range(len(band)) for f in FIELDS)
    cells = len(band) * len(FIELDS)
    sim_ok = (parsed["sim"]["new"]["digest"] == SIM_DIGESTS["new"]
              and parsed["sim"]["sav"]["digest"] == SIM_DIGESTS["sav"]
              and b79["sim_digests"] == SIM_DIGESTS)
    memb_ok = (parsed["band_tags"] == list(bg.BAND_TAGS)
               and parsed["unbanded_tags"] == list(bg.UNBANDED_TAGS)
               and not set(parsed["band_tags"]) & set(parsed["unbanded_tags"]))
    g0_ok = (b79["digest"] == B79_DIGEST_PIN and b79_sha == B79_DIGEST_PIN
             and parsed["schema"] == B79_SCHEMA and parsed["n_turns"] == N_TURNS
             and parsed["fields"] == list(FIELDS) and n_ok and sum_n == B79_SUM_N
             and cells == B79_CELLS and sim_ok and memb_ok
             and set(parsed["determinism"]) == set(FIELDS))
    R.say("")
    R.say("G0  recomputed digest %s sha(blob) %s pin %s schema %s n_ok %s sum_n %d cells %d "
          "sim_ok %s memb_ok %s"
          % (b79["digest"], b79_sha, B79_DIGEST_PIN, parsed["schema"], n_ok, sum_n, cells,
             sim_ok, memb_ok))
    R.gate("G0 B79 blob pins", g0_ok,
           "B79 goldenband blob recomputed live: digest and sha256(blob)[:16] == pinned %s; "
           "schema %s, 50 band turns, n profile 3/2/1, 200 cells, sum_n 352, min<=max, sim "
           "digests pinned (new %s, sav %s), band tags %s / unbanded %s disjoint, determinism "
           "keys == 4 fields"
           % (B79_DIGEST_PIN, B79_SCHEMA, SIM_DIGESTS["new"], SIM_DIGESTS["sav"],
              list(bg.BAND_TAGS), list(bg.UNBANDED_TAGS)))

    # ---------------- G1: classification partition + counts ----------------
    g1_bad = []
    for m in ("new", "sav"):
        c = classes[m]
        part = (c["counts"] == CLS_PINS and c["by_field"] == BY_FIELD_PINS
                and c["turns_total"] == N_TURNS and c["cells_total"] == B79_CELLS
                and sum(c["counts"].values()) == B79_CELLS
                and all(sum(c["by_field"][f].values()) == N_TURNS for f in FIELDS)
                and inband_turns_by_field(c) == INBAND_TURNS_PINS
                and len(c["in_band_cells"]) == 31 and len(c["out_of_band_cells"]) == 40
                and c["out_turns"] == list(range(31, 51))
                and c["leading_in_band_turns"] == 30 and c["in_band_clean"] is False
                and c["out_of_band_cells"][0] == FIRST_OUT
                and c["out_of_band_cells"][-1] == LAST_OUT)
        if not part:
            g1_bad.append(m)
    same_modes = (classes["new"]["counts"] == classes["sav"]["counts"]
                  and classes["new"]["by_field"] == classes["sav"]["by_field"]
                  and classes["new"]["in_band_cells"] == classes["sav"]["in_band_cells"]
                  and classes["new"]["out_of_band_cells"] == classes["sav"]["out_of_band_cells"])
    R.say("G1  counts new %s sav %s same_modes %s bad %s"
          % (classes["new"]["counts"], classes["sav"]["counts"], same_modes, g1_bad))
    R.gate("G1 classification partition", not g1_bad and same_modes,
           "every cell of the 200 classified into exactly one class per mode: agreement 129, "
           "in-band divergence 31 (n_bases 18, units_ours 13, year 0, bases_ours 0), out-of-band "
           "40 (n_bases 20, units_ours 20); by_field pinned; in-band divergence turns pinned per "
           "field; out-of-band turns 31..50, leading in-band 30, in_band_clean False; first out "
           "t31 n_bases 23 vs [24,24] below gap 1, last out t50 units_ours 9 vs [5,5] above gap "
           "4; new and sav classifications identical")

    # ---------------- G2: determinism map + cross-check ----------------
    det_bad = [f for f in FIELDS if detmap["fields"][f] != DET_PINS[f]]
    det_cls = (detmap["deterministic_fields"] == ["year", "bases_ours"]
               and detmap["run_varying_fields"] == ["n_bases", "units_ours"])
    cross_ok = True
    for m in ("new", "sav"):
        ibf = inband_turns_by_field(classes[m])
        for f in FIELDS:
            if ibf[f] != detmap["fields"][f]["var"]:
                cross_ok = False
            if f in detmap["deterministic_fields"]:
                if (classes[m]["by_field"][f]["agreement"] != N_TURNS
                        or classes[m]["by_field"][f]["in_band"] != 0
                        or classes[m]["by_field"][f]["out_of_band"] != 0):
                    cross_ok = False
    red_ok = True
    for m in ("new", "sav"):
        obs_m = b79["obs"][m]
        rederived = sorted((t + 1, f, obs_m[t][f])
                           for t in range(N_TURNS) for f in FIELDS
                           if not (band[t][f][0] <= obs_m[t][f] <= band[t][f][1]))
        got = sorted((c["turn"], c["field"], c["value"])
                     for c in classes[m]["out_of_band_cells"])
        if rederived != got:
            red_ok = False
    for m in ("new", "sav"):
        for c in classes[m]["out_of_band_cells"]:
            if c["field"] not in detmap["run_varying_fields"]:
                cross_ok = False
    cross_ok = cross_ok and red_ok
    R.say("G2  det_bad %s det_cls %s cross_ok %s red_ok %s" % (det_bad, det_cls, cross_ok, red_ok))
    R.gate("G2 determinism map", not det_bad and det_cls and cross_ok,
           "determinism map from the B79 blob: year deterministic det 30 var 0 n1 20; "
           "bases_ours deterministic 30/0/20; n_bases run-varying 12/18 n1 20 var turns "
           "[6,7,8,10,11,12,13,14,19,20,21,22,23,24,25,26,27,30]; units_ours run-varying "
           "17/13 n1 20 var turns [10,11,12,16,17,19,20,21,22,23,28,29,30]; deterministic fields "
           "[year,bases_ours] vs run-varying [n_bases,units_ours]; cross-check: in-band "
           "divergence turns == varying turns exactly, deterministic fields agree 50/50, every "
           "out-of-band cell equals an independent re-derivation from the blob band + sim "
           "value and lies on a run-varying field")

    # ---------------- G3: ranked out-of-band worklist ----------------
    w_sha = sha16(json.dumps(work, sort_keys=True, separators=(",", ":")))
    w_text_sha = sha16("\n".join(w_lines))
    ranked = (len(work) == 2 and work == sorted(work, key=rank_key)
              and work[0]["total_gap"] > work[1]["total_gap"])
    g3_ok = (work == WORK_PINS and w_sha == WORK_SHA and ranked
             and w_text_sha == WORK_TEXT_SHA)
    R.say("G3  work gaps %d ranks %s sha %s (pin %s) text_sha %s (pin %s) ranked %s"
          % (len(work), [g["rank"] for g in work], w_sha, WORK_SHA, w_text_sha,
             WORK_TEXT_SHA, ranked))
    R.gate("G3 ranked out-of-band worklist", g3_ok,
           "2 contiguous gaps ranked total_gap desc: #1 n_bases turns 31..50, 20 cells, below, "
           "first t31 23 vs [24,24] gap 1, last t50 23 vs [32,32] gap 9, max_gap 9 total_gap 79; "
           "#2 units_ours turns 31..50, 20 cells, above, first t31 5 vs [3,3] gap 2, last t50 9 "
           "vs [5,5] gap 4, max_gap 4 total_gap 57; worklist sha16 %s == pin, text sha16 %s == "
           "pin; strictly descending total_gap" % (WORK_SHA, WORK_TEXT_SHA))

    # ---------------- G4: synthetic rejection ----------------
    p_ok = probes_ok(probes)
    clean_p = [p for p in probes if p["name"] == "clean-trace-clean"][0]
    one_p = [p for p in probes if p["name"] == "clean-trace-one-out"][0]
    fail_ok = (clean_p["out_of_band"] == 0 and clean_p["in_band_clean"] is True
               and one_p["out_of_band"] == 1 and one_p["in_band_clean"] is False
               and one_p["cell"] == [6, "n_bases"] and one_p["value"] == 20)
    R.say("G4  probes_ok %s clean_out %d clean_verdict %s one_out %d one_verdict %s fail_ok %s"
          % (p_ok, clean_p["out_of_band"], clean_p["in_band_clean"], one_p["out_of_band"],
             one_p["in_band_clean"], fail_ok))
    R.gate("G4 synthetic rejection", p_ok and fail_ok,
           "above-max cell (turn 6 n_bases hi+1 = 20) and below-min (turn 10 units_ours "
           "lo-1 = 5) classified out-of-band with direction+gap at that exact cell; boundary "
           "min/max classified in-band divergence; single-value year 2151 agreement / 2152 "
           "out-of-band above gap 1; a clean synthetic trace (v=lo every cell) is in-band-clean "
           "(out_of_band 0) and one flipped out-of-band cell (turn 6 n_bases 20) makes the "
           "verdict fail (out_of_band 1, in_band_clean False) at its exact cell")

    # ---------------- G5: artifact blob ----------------
    b79_for_table = {"schema": parsed["schema"], "digest": b79_sha}
    table = build_table(b79_for_table, detmap, classes, work, probes)
    blob = blob_of(table)
    digest = digest_of(table)
    rt = json.loads(blob)
    a_ok = (rt == table and rt["schema"] == SCHEMA and rt["b79_schema"] == B79_SCHEMA
            and rt["b79_digest"] == B79_DIGEST_PIN and rt["fields"] == list(FIELDS)
            and rt["n_turns"] == N_TURNS
            and set(rt["determinism"]["fields"]) == set(FIELDS)
            and set(rt["modes"]) == {"new", "sav"}
            and all(set(rt["modes"][m]["counts"]) == {"agreement", "in_band", "out_of_band"}
                    and set(rt["modes"][m]["by_field"]) == set(FIELDS)
                    for m in ("new", "sav"))
            and len(rt["worklist"]) == 2
            and [p["name"] for p in rt["probes"]] == PROBE_NAMES
            and digest == sha16(blob) and digest == DIGEST_PIN and bool(digest))
    R.say("G5  artifact %s round-trip %s digest %s == pin %s (%d B) modes %d worklist %d "
          "probes %d"
          % (SCHEMA, rt == table, digest, DIGEST_PIN, len(blob), len(rt["modes"]),
             len(rt["worklist"]), len(rt["probes"])))
    R.gate("G5 artifact blob", a_ok,
           "canonical JSON blob %d B (schema %s, b79_digest %s, determinism map 4 fields, "
           "modes new/sav with counts + by_field + 31 in-band cells + 40 out-of-band cells + "
           "out turns, ranked worklist 2 gaps, 8 probes) parses back equal to the table; "
           "digest = sha256(blob)[:16] == pinned %s"
           % (len(blob), SCHEMA, B79_DIGEST_PIN, DIGEST_PIN))

    # ---------------- G6: determinism x2 + rendered shape ----------------
    b79b = build_b79()
    parsedb = json.loads(b79b["blob"])
    classesb = {m: classify(b79b["obs"][m], parsedb) for m in ("new", "sav")}
    detmapb = determinism_map(parsedb)
    workb = worklist(classesb["new"]["out_of_band_cells"])
    probesb = synthetic_probes(b79b["obs"]["new"], parsedb)
    b79b_for_table = {"schema": parsedb["schema"], "digest": sha16(b79b["blob"])}
    table2 = build_table(b79b_for_table, detmapb, classesb, workb, probesb)
    blob2 = blob_of(table2)
    dg2 = digest_of(table2)
    c_sha = sha16("\n".join(cl_lines))
    wt_sha = sha16("\n".join(w_lines))
    fields_ok = all(all(f in ln for f in FIELDS) for ln in (cl_lines[1], cl_lines[3]))
    shape = (len(cl_lines) == 4 and len(w_lines) == 2
             and c_sha == CLASS_TEXT_SHA and wt_sha == WORK_TEXT_SHA
             and all(t not in "\n".join(cl_lines + w_lines) for t in bg.UNBANDED_TAGS)
             and fields_ok)
    det_ok = (blob2 == blob and dg2 == digest == DIGEST_PIN and dg2 == DIGEST_PIN and shape)
    R.say("G6  determinism: second build blob identical %s digest %s / %s (pin %s); class "
          "lines %d sha %s (pin %s), work lines %d sha %s (pin %s), shape %s"
          % (blob2 == blob, digest, dg2, DIGEST_PIN, len(cl_lines), c_sha, CLASS_TEXT_SHA,
             len(w_lines), wt_sha, WORK_TEXT_SHA, shape))
    R.gate("G6 determinism + rendered shape", det_ok,
           "two in-process builds (fresh B79 blob + fresh sim runs + fresh classification) give "
           "the identical blob and pinned digest %s; rendered classification block 4 lines "
           "sha16 %s == pin and worklist block 2 lines sha16 %s == pin; no unbanded tag in "
           "either block" % (DIGEST_PIN, CLASS_TEXT_SHA, WORK_TEXT_SHA))
    return table, digest, R


def accept(out_path=EVID):
    table, digest, R = evaluate()
    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        R.say("FAIL B84: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc = 1
    else:
        R.say("PASS B84: %d/%d gates  digest %s" % (n_ok, n_all, digest))
        rc = 0
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return rc


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.bandwork")
    ap.add_argument("--out", default=EVID)
    a = ap.parse_args(argv)
    return accept(out_path=a.out)


if __name__ == "__main__":
    sys.exit(main())

"""sim.board - rung B64 (slice P23): board health + live worklist (BUILD_SPINE.md §B64).

`sim.board` runs the B45 play loop in BOTH modes (--new = B58 start image + B44 AI loop;
--sav = m54b_clean.SAV + B59 recorded expansion + B44 AI loop), puts the per-turn observables
(sim.play.trace_obs) next to the recorded golden rows (sim.play.golden_obs) for every turn x
field, and prints the diff table, the first divergence with its owning slice, a per-field
summary and the regenerated WORKLIST.  Every board pin is DERIVED from sim.play.SCORE_NEW /
SCORE_SAV + the B45 comparator (sim.play.score): no frozen 0/3-era divergence, worklist or
digest literals.  The comparator self-test uses synthetic observable boards, and a negative
control proves a one-cell perturbation of the live board is rejected.  Writes
evidence/b64_board.txt and evidence/b64_board.json.

  python3 -u -m sim.board   ->  PASS B64: <n>/<n> gates  digest <hex16>
Zero box, zero /proc, zero gdb.
"""
import argparse
import copy
import hashlib
import json
import os
import re
import sys

from . import play as sop

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID_TXT = os.path.join(ROOT, "evidence", "b64_board.txt")
EVID_JSON = os.path.join(ROOT, "evidence", "b64_board.json")
SCHEMA = "smac-board/1"
FIELDS = sop.FIELDS
MODES = ("new", "sav")
BOARD_TURNS = 30


def score_pin(mode):
    """The live SLICE SCORE ratchet pin from sim.play (the only score pin)."""
    return sop.SCORE_NEW if mode == "new" else sop.SCORE_SAV


# owning-slice attribution (routing label, declared in BUILD_SPINE §B64: live entries route
# to the current round's slices P24/B65 and P25/B66)
OWNER_SLICE = {
    "new": {"year": "B3", "n_bases": "P24/B65", "bases_ours": "P19/B60",
            "units_ours": "P25/B66", "turn": "B45"},
    "sav": {"year": "B3", "n_bases": "P18/B59", "bases_ours": "P19/B60",
            "units_ours": "P25/B66", "turn": "B45"},
}
SLICE_TITLE = {
    "P24/B65": "--new n_bases timeline parity (AI expansion schedule follows the recorded m289 GOLDEN_NB)",
    "P25/B66": "human-slot units_ours parity (turn 18 in both modes; golden units_ours series)",
    "P17/B58": "golden start-state parity (--new begins at the 18-base m289 turn-0 state)",
    "P18/B59": "AI founding stream parity (--sav founds in the recorded m289 order)",
    "P19/B60": "human-slot no-orders parity (units_ours 6->3->5, bases_ours all 1)",
    "B3": "year edge (sim.turn)",
    "B45": "trace alignment (sim.play)",
}
OWNER_TEXT = dict(sop.OWNER)


def cell_ok(a, b):
    return a == b


def slice_for(mode, field):
    return OWNER_SLICE[mode][field]


def order_key(e):
    return (e["first_turn"], e["field"], e["slice"])


def board_of(mode, sim_obs, gold_obs):
    """One mode's board: per-turn x field cells (ok = sim == golden), the B45 score and
    first divergence, and the per-field summary from score(..., fields=(f,))."""
    sc, div = sop.score(sim_obs, gold_obs)
    n = min(len(sim_obs), len(gold_obs))
    turns, mm = [], 0
    for i in range(n):
        cells = {}
        for f in FIELDS:
            ok = cell_ok(sim_obs[i][f], gold_obs[i][f])
            if not ok:
                mm += 1
            cells[f] = {"sim": sim_obs[i][f], "golden": gold_obs[i][f], "ok": ok}
        turns.append({"turn": i + 1, "idx": sim_obs[i]["turn"], "cells": cells})
    fsum = {}
    for f in FIELDS:
        c, d = sop.score(sim_obs, gold_obs, fields=(f,))
        fsum[f] = {"matches": c, "first_turn": d["turn"] if d else None,
                   "sim": d["sim"] if d else None, "golden": d["golden"] if d else None,
                   "slice": slice_for(mode, f), "owner": OWNER_TEXT[f]}
    return {"mode": mode, "n_turns": len(turns), "cells": sum(len(t["cells"]) for t in turns),
            "turns": turns, "mismatched_cells": mm, "score": sc,
            "score_pin": score_pin(mode), "first_divergence": div,
            "first_divergence_str": sop.div_str(div), "fields": fsum}


def build_worklist(modes):
    """Aggregate per-(field, slice) first divergences across modes, ranked ascending."""
    agg = {}
    for m in MODES:
        b = modes[m]
        for f in FIELDS:
            fs = b["fields"][f]
            if fs["first_turn"] is None:
                continue
            sl = fs["slice"]
            e = agg.setdefault((f, sl), {"field": f, "slice": sl,
                                         "title": SLICE_TITLE.get(sl, ""), "owner": fs["owner"],
                                         "first_turn": fs["first_turn"], "by_mode": {}})
            e["by_mode"][m] = {"turn": fs["first_turn"], "sim": fs["sim"], "golden": fs["golden"]}
            e["first_turn"] = min(e["first_turn"], fs["first_turn"])
    out = sorted(agg.values(), key=order_key)
    for i, e in enumerate(out, 1):
        e["rank"] = i
    return out


def _first_from_cells(b, field):
    rows = b.get("turns") or []
    for i, row in enumerate(rows):
        c = (row.get("cells") or {}).get(field)
        if c is None or c.get("sim") != c.get("golden"):
            return i
    return len(rows)


def derive_from_cells(b):
    """Recompute (score, first divergence, mismatched cells, per-field summary) from the
    board's own printed turn x field cells - the independent check of stored summaries."""
    rows = b.get("turns") or []
    n = len(rows)
    fields, mm = {}, 0
    for f in FIELDS:
        i = _first_from_cells(b, f)
        for row in rows:
            c = (row.get("cells") or {}).get(f)
            if c is None or c.get("sim") != c.get("golden"):
                mm += 1
        if i < n:
            c = rows[i]["cells"][f]
            fields[f] = {"matches": i, "first_turn": i + 1, "sim": c.get("sim"),
                         "golden": c.get("golden")}
        else:
            fields[f] = {"matches": n, "first_turn": None, "sim": None, "golden": None}
    score, div = n, None
    for i, row in enumerate(rows):
        cells = row.get("cells") or {}
        bad = [f for f in FIELDS
               if f not in cells or cells[f].get("sim") != cells[f].get("golden")]
        if bad:
            f = bad[0]
            c = cells.get(f) or {}
            score = i
            div = {"turn": i + 1, "field": f, "sim": c.get("sim"), "golden": c.get("golden")}
            break
    return score, div, mm, fields


def live_check(mode, b, obs, gold_obs, pin):
    """Validate a live mode board from raw trace observables + golden rows through the B45
    comparator and the sim.play score pin.  Returns (ok, info)."""
    n = min(len(obs), len(gold_obs))
    rows = b.get("turns") or []
    shape = (b.get("n_turns") == n and b.get("cells") == n * len(FIELDS)
             and len(rows) == n and [r.get("turn") for r in rows] == list(range(1, n + 1))
             and all(set(r.get("cells") or {}) == set(FIELDS) for r in rows))
    vals = okf = True
    for i in range(min(n, len(rows))):
        cells = rows[i].get("cells") or {}
        for f in FIELDS:
            c = cells.get(f)
            if c is None or c.get("sim") != obs[i][f] or c.get("golden") != gold_obs[i][f]:
                vals = False
            if c is None or c.get("ok") != (obs[i][f] == gold_obs[i][f]):
                okf = False
    sc, div = sop.score(obs, gold_obs)
    score_c, div_c, mm_c, fields_c = derive_from_cells(b)
    fld_ok = True
    for f in FIELDS:
        c2, d2 = sop.score(obs, gold_obs, fields=(f,))
        fs = (b.get("fields") or {}).get(f) or {}
        dc = fields_c[f]
        if not (fs.get("matches") == c2 == dc["matches"]
                and fs.get("first_turn") == (d2["turn"] if d2 else None) == dc["first_turn"]
                and fs.get("sim") == (d2["sim"] if d2 else None) == dc["sim"]
                and fs.get("golden") == (d2["golden"] if d2 else None) == dc["golden"]
                and fs.get("slice") == slice_for(mode, f) and fs.get("owner") == OWNER_TEXT[f]):
            fld_ok = False
    leading_ok = True
    for i in range(min(sc, len(rows))):
        cells = rows[i].get("cells") or {}
        for f in FIELDS:
            c = cells.get(f)
            if c is None or c.get("ok") is not True or c.get("sim") != c.get("golden"):
                leading_ok = False
    score_ok = b.get("score") == pin == sc == score_c and b.get("score_pin") == pin
    div_ok = b.get("first_divergence") == div == div_c
    mm_ok = b.get("mismatched_cells") == mm_c
    ok = bool(shape and vals and okf and fld_ok and leading_ok and score_ok and div_ok and mm_ok)
    return ok, {"shadow": shape, "vals": vals, "okf": okf, "fld_ok": fld_ok,
                "leading_ok": leading_ok, "score_ok": score_ok, "div_ok": div_ok,
                "mm_ok": mm_ok, "score": sc, "pin": pin, "div": div, "mm": mm_c,
                "fields": fields_c, "score_cells": score_c, "div_cells": div_c}


def comparator_worklist(obs_by_mode, gold_obs):
    """Worklist recomputed directly from the comparator over raw observables/golden."""
    agg = {}
    for m in MODES:
        for f in FIELDS:
            _c, d = sop.score(obs_by_mode[m], gold_obs, fields=(f,))
            if not d:
                continue
            sl = slice_for(m, f)
            e = agg.setdefault((f, sl), {"field": f, "slice": sl,
                                         "title": SLICE_TITLE.get(sl, ""),
                                         "owner": OWNER_TEXT[f], "first_turn": d["turn"],
                                         "by_mode": {}})
            e["by_mode"][m] = {"turn": d["turn"], "sim": d["sim"], "golden": d["golden"]}
            e["first_turn"] = min(e["first_turn"], d["turn"])
    out = sorted(agg.values(), key=order_key)
    for i, e in enumerate(out, 1):
        e["rank"] = i
    return out


def cells_worklist(modes):
    """Worklist regenerated from the board's own printed cells (not the stored summary)."""
    syn = {}
    for m in MODES:
        _s, _d, _mm, fields_c = derive_from_cells(modes[m])
        syn[m] = {"fields": {f: dict(fields_c[f], slice=slice_for(m, f), owner=OWNER_TEXT[f])
                             for f in FIELDS}}
    return build_worklist(syn)


SYN_ROWS = [{"turn": i + 1, "year": 110 + i, "n_bases": 5 + i, "bases_ours": 2 + i,
             "units_ours": 9 - i} for i in range(6)]


def _pert(rows, idx, field, delta):
    out = [dict(r) for r in rows]
    out[idx][field] = out[idx][field] + delta
    return out


def synthetic_selftest():
    """Comparator self-test on SYNTHETIC observable boards (never the live golden data)."""
    syn = SYN_ROWS
    pin = len(syn)
    s0 = board_of("new", syn, syn)
    s0["score_pin"] = pin
    s1 = board_of("new", _pert(syn, 2, "n_bases", 1), syn)
    s2 = board_of("sav", _pert(syn, 0, "year", 1), syn)
    s3 = board_of("new", _pert(syn, 4, "units_ours", -1), syn)
    d1 = {"turn": 3, "field": "n_bases", "sim": syn[2]["n_bases"] + 1,
          "golden": syn[2]["n_bases"]}
    d2 = {"turn": 1, "field": "year", "sim": syn[0]["year"] + 1, "golden": syn[0]["year"]}
    d3 = {"turn": 5, "field": "units_ours", "sim": syn[4]["units_ours"] - 1,
          "golden": syn[4]["units_ours"]}
    ok = (s0["score"] == pin and s0["first_divergence"] is None and s0["mismatched_cells"] == 0
          and all(s0["fields"][f]["first_turn"] is None and s0["fields"][f]["matches"] == pin
                  for f in FIELDS)
          and s1["score"] == 2 and s1["first_divergence"] == d1 and s1["mismatched_cells"] == 1
          and s1["fields"]["n_bases"]["first_turn"] == 3
          and s2["score"] == 0 and s2["first_divergence"] == d2 and s2["mismatched_cells"] == 1
          and s3["score"] == 4 and s3["first_divergence"] == d3 and s3["mismatched_cells"] == 1
          and s3["fields"]["units_ours"]["first_turn"] == 5)
    clean_ok, _ = live_check("new", s0, syn, syn, pin)
    bad = copy.deepcopy(s0)
    bad["turns"][3]["cells"]["n_bases"]["sim"] += 1
    bad_ok, _ = live_check("new", bad, syn, syn, pin)
    neg_ok = clean_ok and not bad_ok
    return ok, neg_ok, (s0, s1, s2, s3, d1, d2, d3)


def build_board(turns=BOARD_TURNS, seed=sop.SEED, sav_path=None, map_path=sop.DEFAULT_MAP,
                rules_path=sop.DEFAULT_RULES, golden=None):
    g = golden or sop.load_golden(sop.GOLDEN)
    gobs = sop.golden_obs(g)
    modes, traces = {}, {}
    for m in MODES:
        r = sop.play(m, sav_path=sav_path or sop.DEFAULT_SAV, turns=turns, seed=seed,
                     map_path=map_path, rules_path=rules_path, golden=g)
        obs = sop.trace_obs(r["snaps"])
        modes[m] = board_of(m, obs, gobs)
        modes[m]["trace_digest"] = r["digest"]
        traces[m] = r
    board = {"schema": SCHEMA, "comparator": "sim.play.score (B45) - no new scoring law",
             "fields": list(FIELDS), "modes": modes, "worklist": build_worklist(modes),
             "inputs": {"golden": os.path.basename(sop.GOLDEN), "golden_sha16": sop.PINS["golden"],
                        "seed": seed, "golden_seed": g["seed"], "golden_turns": len(g["rows"]),
                        "turns": turns}}
    return board, traces, gobs, g


def blob_of(board):
    return json.dumps(board, sort_keys=True, separators=(",", ":"))


def digest_of(board):
    return hashlib.sha256(blob_of(board).encode()).hexdigest()[:16]


def _cell(c, f):
    return "%d/%d%s" % (c[f]["sim"], c[f]["golden"], "" if c[f]["ok"] else "*")


def fmt_lines(board):
    out = []
    for m in MODES:
        b = board["modes"][m]
        out.append("MODE %s: turns %d  SLICE SCORE=%d (pin %d)  mismatched cells %d/%d  trace %s"
                   % (m, b["n_turns"], b["score"], b["score_pin"], b["mismatched_cells"],
                      b["cells"], b["trace_digest"]))
        out.append("  first divergence: %s" % b["first_divergence_str"])
        out.append("  turn  year s/g   nb s/g    bo s/g    uo s/g    diff")
        for row in b["turns"]:
            c = row["cells"]
            diffs = [f for f in FIELDS if not c[f]["ok"]]
            out.append("  %4d  %-10s  %-8s  %-8s  %-8s  %s"
                       % (row["turn"], _cell(c, "year"), _cell(c, "n_bases"),
                          _cell(c, "bases_ours"), _cell(c, "units_ours"), ",".join(diffs) or "-"))
        out.append("  field        first  sim  golden  slice     owner")
        for f in FIELDS:
            fs = b["fields"][f]
            out.append("  %-11s  %4s  %4s  %6s  %-8s  %s"
                       % (f, fs["first_turn"] if fs["first_turn"] is not None else "none",
                          fs["sim"] if fs["sim"] is not None else "-",
                          fs["golden"] if fs["golden"] is not None else "-", fs["slice"], fs["owner"]))
        out.append("")
    out.append("WORKLIST (next round; generated from the board)")
    for e in board["worklist"]:
        bm = "; ".join("%s turn %d sim %s golden %s" % (m, v["turn"], v["sim"], v["golden"])
                       for m, v in sorted(e["by_mode"].items()))
        out.append("  %d. %s  %s  first turn %d  (%s)  %s"
                   % (e["rank"], e["slice"], e["field"], e["first_turn"], bm, e["title"]))
    return out


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def _report_live(R, name, mode, b, ok, info):
    R.say("")
    R.say("%s  mode %s: %d rows x %d fields, %d mismatched cells, SLICE SCORE=%d (pin %d)"
          % (name, mode, b["n_turns"], len(FIELDS), b["mismatched_cells"],
             b["score"], b["score_pin"]))
    R.say("    first divergence: %s" % b["first_divergence_str"])
    R.say("    per-field: " + " | ".join(
        "%s %s sim %s golden %s -> %s" % (f, b["fields"][f]["first_turn"],
                                          b["fields"][f]["sim"], b["fields"][f]["golden"],
                                          b["fields"][f]["slice"]) for f in FIELDS))
    R.gate(name, ok,
           "derived live board: %d rows x %d cells, shape %s, cell values == obs/golden %s, "
           "ok flags %s, per-field summaries %s, leading rows ok %s, score %d == pin %d == "
           "comparator %d == cell-derived %d, divergence %s, mismatched %d == cell-derived %d, "
           "per-field first turns %s, slices %s"
           % (b["n_turns"], b["cells"], info["shadow"], info["vals"], info["okf"],
              info["fld_ok"], info["leading_ok"], b["score"], info["pin"], info["score"],
              info["score_cells"], b["first_divergence"], b["mismatched_cells"], info["mm"],
              [b["fields"][f]["first_turn"] for f in FIELDS],
              sorted({b["fields"][f]["slice"] for f in FIELDS})))


def evaluate(turns=BOARD_TURNS, seed=sop.SEED, sav_path=None, map_path=sop.DEFAULT_MAP,
             rules_path=sop.DEFAULT_RULES):
    R = Report()
    R.say("B64  sim.board: board health + live worklist - turn x field sim vs golden, both modes")
    R.say("     comparator = sim.play.score (B45), no new scoring law; golden = evidence/%s"
          % os.path.basename(sop.GOLDEN))
    board, traces, gobs, g = build_board(turns=turns, seed=seed, sav_path=sav_path,
                                         map_path=map_path, rules_path=rules_path)
    R.say("")
    for ln in fmt_lines(board):
        R.say(ln)
    obs_by_mode = {m: sop.trace_obs(traces[m]["snaps"]) for m in MODES}
    # G0: B45 pins
    paths = {"golden": sop.GOLDEN, "log": sop.GOLDEN_LOG, "census": sop.CENSUS,
             "sav": sav_path or sop.DEFAULT_SAV, "map": map_path, "rules": rules_path}
    obs16 = {k: sop.sha16(paths[k]) for k in sop.PINS}
    bad = [k for k in sop.PINS if obs16[k] != sop.PINS[k]]
    ti = {m: traces[m]["trace"]["inputs"] for m in MODES}
    paths_ok = (ti["new"]["map"] == os.path.basename(map_path)
                and ti["new"]["rules"] == os.path.basename(rules_path)
                and ti["new"]["newgame_b41_digest"] == "77d48caeb9fe3213"
                and ti["sav"]["save"] == os.path.basename(sav_path or sop.DEFAULT_SAV)
                and ti["sav"]["map"] == os.path.basename(map_path)
                and ti["sav"]["rules"] == os.path.basename(rules_path))
    g0 = (not bad and paths_ok and len(g["rows"]) == BOARD_TURNS and g["seed"] == 137844099
          and g["turns"] == BOARD_TURNS
          and FIELDS == ("year", "n_bases", "bases_ours", "units_ours"))
    R.say("")
    R.say("G0  pins bad %s observed %s expected %s; golden %d rows seed %d turns %d; fields %s; "
          "run inputs ok %s (%s)"
          % (bad, obs16, sop.PINS, len(g["rows"]), g["seed"], g["turns"], list(FIELDS),
             paths_ok, ti))
    R.gate("G0 pins + golden parse", g0,
           "6 B45 inputs sha256[:16] observed == sim.play.PINS (bad %s); trace headers show the "
           "runs consumed map %s / rules %s / save %s and B41 digest 77d48caeb9fe3213; golden %d "
           "rows seed 137844099 (= BOARD_TURNS); 4 compared fields == sim.play.FIELDS"
           % (bad, ti["new"]["map"], ti["new"]["rules"], ti["sav"]["save"], BOARD_TURNS))
    # G1/G2: the two live mode boards, every pin derived from SCORE_NEW/SAV + comparator
    for name, mode in (("G1 new board", "new"), ("G2 sav board", "sav")):
        b = board["modes"][mode]
        ok, info = live_check(mode, b, obs_by_mode[mode], gobs, score_pin(mode))
        _report_live(R, name, mode, b, ok, info)
    # G3: comparator identity + synthetic-board selftest + one-cell live negative control
    mism = []
    for m in MODES:
        fresh = board_of(m, obs_by_mode[m], gobs)
        b = board["modes"][m]
        for k in ("mode", "n_turns", "cells", "turns", "mismatched_cells", "score",
                  "score_pin", "first_divergence", "first_divergence_str", "fields"):
            if b.get(k) != fresh.get(k):
                mism.append("%s.%s" % (m, k))
    selft_ok, syn_neg_ok, syn = synthetic_selftest()
    live_neg_ok = True
    for m in MODES:
        b = board["modes"][m]
        bs = copy.deepcopy(b)
        bs["score_pin"] = bs["score"]
        good, _ = live_check(m, bs, obs_by_mode[m], gobs, bs["score"])
        badb = copy.deepcopy(bs)
        badb["turns"][2]["cells"]["n_bases"]["sim"] += 1
        bad_ok, _ = live_check(m, badb, obs_by_mode[m], gobs, bs["score"])
        badobs = [dict(x) for x in obs_by_mode[m]]
        badobs[2]["n_bases"] += 1
        badobs_ok, _ = live_check(m, bs, badobs, gobs, bs["score"])
        live_neg_ok = live_neg_ok and good and not bad_ok and not badobs_ok
    R.say("")
    R.say("G3  comparator identity mismatches %s | synthetic self-test: %s (identity %d/%s/%d, "
          "nb@2 -> %d %s, year@0 -> %d %s, uo@4 -> %d %s) | negative controls: synthetic %s, "
          "live one-cell %s"
          % (mism, selft_ok, syn[0]["score"], syn[0]["first_divergence"],
             syn[0]["mismatched_cells"], syn[1]["score"], syn[1]["first_divergence"],
             syn[2]["score"], syn[2]["first_divergence"], syn[3]["score"],
             syn[3]["first_divergence"], syn_neg_ok, live_neg_ok))
    R.gate("G3 comparator-derived board", not mism and selft_ok and syn_neg_ok and live_neg_ok,
           "2 live boards equal sim.play.score/board_of exactly; synthetic-board selftest "
           "(6-turn synthetic obs, not the golden scoreboard) stops at turn 3 n_bases / turn 1 "
           "year / turn 5 units_ours; a one-cell perturbation of a clean board or of the trace "
           "observables fails live_check (synthetic %s, live %s)" % (syn_neg_ok, live_neg_ok))
    # G4: worklist regenerated from the comparator (no frozen wl_want)
    wl = board["worklist"]
    wl_comp = comparator_worklist(obs_by_mode, gobs)
    wl_cells = cells_worklist(board["modes"])
    wl_build = build_worklist(board["modes"])
    wl_ok = (wl == wl_comp == wl_cells == wl_build
             and [e["rank"] for e in wl] == list(range(1, len(wl) + 1))
             and wl == sorted(wl, key=order_key)
             and OWNER_TEXT == sop.OWNER
             and all(e["owner"] == OWNER_TEXT[e["field"]]
                     and e["slice"] in SLICE_TITLE and SLICE_TITLE[e["slice"]]
                     and e["title"] == SLICE_TITLE[e["slice"]] for e in wl)
             and len({(e["field"], e["slice"]) for e in wl}) == len(wl)
             and all(e["first_turn"] == min(v["turn"] for v in e["by_mode"].values())
                     for e in wl)
             and all(set(e["by_mode"]) <= set(MODES) for e in wl))
    R.say("")
    R.say("G4  worklist %s (comparator-derived %s, cells-derived %s, board-summary %s)"
          % ([(e["rank"], e["slice"], e["field"], e["first_turn"], sorted(e["by_mode"]))
              for e in wl], wl == wl_comp, wl == wl_cells, wl == wl_build))
    R.gate("G4 worklist generator", wl_ok,
           "%d entries regenerated from the comparator over the live boards (ranked 1..%d, "
           "sorted ascending, first_turn = min over modes, by_mode == comparator divergences, "
           "owner text == sim.play.OWNER, titles == SLICE_TITLE); board worklist == "
           "comparator worklist == cells-derived worklist == summary-derived worklist"
           % (len(wl), len(wl)))
    # G5: JSON artifact (schema + round-trip + derived digest)
    blob = blob_of(board)
    digest = digest_of(board)
    want_digest = hashlib.sha256(blob.encode()).hexdigest()[:16]
    rt = json.loads(blob)
    fresh_modes = {m: board_of(m, obs_by_mode[m], gobs) for m in MODES}
    json_keys = ("mode", "n_turns", "cells", "turns", "mismatched_cells", "score",
                 "score_pin", "first_divergence", "first_divergence_str", "fields")
    j_ok = (rt == board and rt["schema"] == SCHEMA == "smac-board/1"
            and set(rt["modes"]) == set(MODES)
            and all(rt["modes"][m]["score"] == score_pin(m) for m in MODES)
            and all(rt["modes"][m].get(k) == fresh_modes[m][k]
                    for m in MODES for k in json_keys)
            and rt["worklist"] == wl_comp
            and rt["comparator"].startswith("sim.play.score")
            and sum(len(rt["modes"][m]["turns"]) for m in MODES)
            == sum(len(obs_by_mode[m]) for m in MODES)
            and rt.get("inputs", {}).get("golden_sha16") == sop.PINS["golden"]
            and digest == want_digest and bool(re.fullmatch(r"[0-9a-f]{16}", digest))
            and hashlib.sha256(blob_of(board).encode()).hexdigest()[:16] == digest)
    R.say("")
    R.say("G5  JSON %s schema %s round-trip %s digest %s (%d B)"
          % (os.path.basename(EVID_JSON), SCHEMA, rt == board, digest, len(blob)))
    R.gate("G5 JSON artifact", j_ok,
           "canonical blob %d B parses back to the board; schema smac-board/1; both modes with "
           "scores == sim.play pins and contents == fresh board_of(obs, golden); worklist == "
           "comparator worklist (%d entries); digest = sha256(blob)[:16]"
           % (len(blob), len(wl_comp)))
    # G6: determinism + table shape (counts derived, no frozen digest literal)
    board2, _t2, _g2, _gg = build_board(turns=turns, seed=seed, sav_path=sav_path,
                                        map_path=map_path, rules_path=rules_path)
    txt = "\n".join(fmt_lines(board))
    rows = len(re.findall(r"(?m)^\s{2,5}\d{1,4}\s+\d{4}/", txt))
    parts = txt.split("MODE ")
    stars = {m: len(re.findall(r"\d+/\d+\*", next((x for x in parts if x.startswith(m + ":")), "")))
             for m in MODES}
    want_stars = {m: board["modes"][m]["mismatched_cells"] for m in MODES}
    want_rows = sum(len(board["modes"][m]["turns"]) for m in MODES)
    want_wl = len(board["worklist"])
    det = (blob_of(board2) == blob and digest_of(board2) == digest == want_digest
           and rows == want_rows and stars == want_stars
           and txt.count("MODE ") == len(MODES)
           and txt.count("first divergence:") == len(MODES)
           and txt.count("first turn ") == want_wl)
    R.say("")
    R.say("G6  determinism: blob identical %s digest %s / %s; txt %d data rows, star cells %s, "
          "%d MODE headers, %d worklist lines"
          % (blob_of(board2) == blob, digest, digest_of(board2), rows, stars,
             txt.count("MODE "), txt.count("first turn ")))
    R.gate("G6 determinism + table shape", det,
           "two in-process builds of both modes give the identical blob and digest %s "
           "(= sha256(blob)[:16]); txt has %d data rows, %d MODE headers, %d first-divergence "
           "lines, %d worklist lines and the printed * cells equal the mismatch counts %s"
           % (digest, want_rows, len(MODES), len(MODES), want_wl, stars))
    return board, digest, R


def accept(out_path=EVID_TXT, json_path=EVID_JSON, turns=BOARD_TURNS, seed=sop.SEED,
           sav_path=None, map_path=sop.DEFAULT_MAP, rules_path=sop.DEFAULT_RULES):
    board, digest, R = evaluate(turns=turns, seed=seed, sav_path=sav_path,
                                map_path=map_path, rules_path=rules_path)
    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        R.say("FAIL B64: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc = 1
    else:
        R.say("PASS B64: %d/%d gates  digest %s" % (n_ok, n_all, digest))
        rc = 0
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    if json_path:
        with open(json_path, "w", encoding="utf-8") as fh:
            fh.write(blob_of(board) + "\n")
        with open(json_path, encoding="utf-8") as fh:
            disk = fh.read()
        if hashlib.sha256(disk.rstrip("\n").encode()).hexdigest()[:16] != digest:
            R.say("FAIL B64: JSON readback digest mismatch on %s" % json_path)
            return 1
    return rc


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.board")
    ap.add_argument("--turns", type=int, default=BOARD_TURNS)
    ap.add_argument("--seed", type=int, default=sop.SEED)
    ap.add_argument("--sav", default=None)
    ap.add_argument("--map", dest="map_path", default=sop.DEFAULT_MAP)
    ap.add_argument("--rules", default=sop.DEFAULT_RULES)
    ap.add_argument("--out", default=EVID_TXT)
    ap.add_argument("--json", dest="json_path", default=EVID_JSON)
    a = ap.parse_args(argv)
    return accept(out_path=a.out, json_path=a.json_path, turns=a.turns, seed=a.seed,
                  sav_path=a.sav, map_path=a.map_path, rules_path=a.rules)


if __name__ == "__main__":
    sys.exit(main())

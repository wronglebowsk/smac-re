"""sim.board - rung B63 (slice P22): the campaign board (BUILD_SPINE.md §B63).

`sim.board` runs the B45 play loop in BOTH modes (--new = B41 new-game state + B44 AI loop;
--sav = m54b_clean.SAV + B44 AI loop), puts the per-turn observables (sim.play.trace_obs) next to
the recorded golden rows (sim.play.golden_obs) for every turn x field, and prints the diff table,
the first divergence with its owning slice, a per-field summary and the WORKLIST for the next
round.  Every score, divergence and per-field first turn comes from `sim.play.score` (B45
comparator) - no new scoring law.  Writes evidence/b63_board.txt and evidence/b63_board.json.

  python3 -u -m sim.board   ->  PASS B63: <n>/<n> gates  digest <hex16>
Zero box, zero /proc, zero gdb.
"""
import argparse
import hashlib
import json
import os
import re
import sys

from . import play as sop

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID_TXT = os.path.join(ROOT, "evidence", "b63_board.txt")
EVID_JSON = os.path.join(ROOT, "evidence", "b63_board.json")
SCHEMA = "smac-board/1"
FIELDS = sop.FIELDS
MODES = ("new", "sav")
BOARD_TURNS = 30
PINS_SCORE = {"new": sop.SCORE_NEW, "sav": sop.SCORE_SAV}

# owning-slice attribution (routing label, declared in BUILD_SPINE §B63)
OWNER_SLICE = {
    "new": {"year": "B3", "n_bases": "P17/B58", "bases_ours": "P19/B60",
            "units_ours": "P19/B60", "turn": "B45"},
    "sav": {"year": "B3", "n_bases": "P18/B59", "bases_ours": "P19/B60",
            "units_ours": "P19/B60", "turn": "B45"},
}
SLICE_TITLE = {
    "P17/B58": "golden start-state parity (--new begins at the 18-base m289 turn-0 state)",
    "P18/B59": "AI founding stream parity (--sav founds in the recorded m289 order)",
    "P19/B60": "human-slot no-orders parity (units_ours 6->3->5, bases_ours all 1)",
    "B3": "year edge (sim.turn)",
    "B45": "trace alignment (sim.play)",
}
OWNER_TEXT = {
    "year": "year edge - B3 (sim.turn)",
    "n_bases": "base count - B41 founder ledger (applies the recorded foundings up front) / "
               "B44 expansion timing (policy fixture)",
    "bases_ours": "human base count - human phase idle (B44 zero player input)",
    "units_ours": "human unit count - B44 production.visit / B12 (combat B43 is BLOCKED)",
    "turn": "trace alignment - the snapshot's own turn stamp (sim.play indexing)",
}
DIGEST_PIN = "0f45f952cd24ddef"
PINS_DIV = {
    "new": (0, {"turn": 1, "field": "n_bases", "sim": 23, "golden": 18}),
    "sav": (3, {"turn": 4, "field": "n_bases", "sim": 20, "golden": 18}),
}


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
            "score_pin": PINS_SCORE[mode], "first_divergence": div,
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


def _check_mode(R, name, mode, b, want_score, want_div, want_mm, want_fields, lead3=False):
    cells_ok = (all(c["ok"] == (c["sim"] == c["golden"]) for t in b["turns"]
                    for c in t["cells"].values())
                and all(set(t["cells"]) == set(FIELDS) for t in b["turns"])
                and [t["turn"] for t in b["turns"]] == list(range(1, 31)))
    fld_ok = all(b["fields"][f]["first_turn"] == want_fields[f][0]
                 and b["fields"][f]["sim"] == want_fields[f][1]
                 and b["fields"][f]["golden"] == want_fields[f][2]
                 and b["fields"][f]["slice"] == want_fields[f][3] for f in FIELDS)
    lead = all(c["ok"] for t in b["turns"][:3] for c in t["cells"].values())
    ok = (b["n_turns"] == 30 and b["cells"] == 120 and cells_ok and fld_ok
          and b["score"] == want_score and b["score_pin"] == want_score
          and b["first_divergence"] == want_div and b["mismatched_cells"] == want_mm
          and (lead if lead3 else b["fields"]["year"]["matches"] == 30))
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
           "30 rows x 4 cells consistent (%s), %d mismatched, score %d == pin %d, divergence %s, "
           "per-field first turns %s, slice attribution %s"
           % (cells_ok, b["mismatched_cells"], b["score"], b["score_pin"],
              b["first_divergence"], [b["fields"][f]["first_turn"] for f in FIELDS],
              sorted({b["fields"][f]["slice"] for f in FIELDS})))


def evaluate(turns=BOARD_TURNS, seed=sop.SEED, sav_path=None, map_path=sop.DEFAULT_MAP,
             rules_path=sop.DEFAULT_RULES):
    R = Report()
    R.say("B63  sim.board: the campaign board - turn x field sim vs golden, both modes")
    R.say("     comparator = sim.play.score (B45), no new scoring law; golden = evidence/%s"
          % os.path.basename(sop.GOLDEN))
    board, traces, gobs, g = build_board(turns=turns, seed=seed, sav_path=sav_path,
                                         map_path=map_path, rules_path=rules_path)
    R.say("")
    for ln in fmt_lines(board):
        R.say(ln)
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
    g0 = (not bad and paths_ok and len(g["rows"]) == 30 and g["seed"] == 137844099
          and g["turns"] == 30 and FIELDS == ("year", "n_bases", "bases_ours", "units_ours"))
    R.say("")
    R.say("G0  pins bad %s observed %s expected %s; golden %d rows seed %d turns %d; fields %s; "
          "run inputs ok %s (%s)"
          % (bad, obs16, sop.PINS, len(g["rows"]), g["seed"], g["turns"], list(FIELDS),
             paths_ok, ti))
    R.gate("G0 pins + golden parse", g0,
           "6 B45 inputs sha256[:16] observed == sim.play.PINS (bad %s); trace headers show the "
           "runs consumed map %s / rules %s / save %s and B41 digest 77d48caeb9fe3213; golden 30 "
           "rows seed 137844099; 4 compared fields == sim.play.FIELDS"
           % (bad, ti["new"]["map"], ti["new"]["rules"], ti["sav"]["save"]))
    # G1/G2: the two mode boards
    _check_mode(R, "G1 new board", "new", board["modes"]["new"], sop.SCORE_NEW,
                {"turn": 1, "field": "n_bases", "sim": 23, "golden": 18}, 43,
                {"year": (None, None, None, "B3"), "n_bases": (1, 23, 18, "P17/B58"),
                 "bases_ours": (None, None, None, "P19/B60"),
                 "units_ours": (18, 6, 5, "P19/B60")})
    _check_mode(R, "G2 sav board", "sav", board["modes"]["sav"], sop.SCORE_SAV,
                {"turn": 4, "field": "n_bases", "sim": 20, "golden": 18}, 34,
                {"year": (None, None, None, "B3"), "n_bases": (4, 20, 18, "P18/B59"),
                 "bases_ours": (None, None, None, "P19/B60"),
                 "units_ours": (18, 6, 5, "P19/B60")}, lead3=True)
    # G3: board == B45 comparator (no new scoring law) + self-test
    mism = []
    for m in MODES:
        obs = sop.trace_obs(traces[m]["snaps"])
        sc, dv = sop.score(obs, gobs)
        b = board["modes"][m]
        if (sc, dv) != PINS_DIV[m] or (sc, dv) != (b["score"], b["first_divergence"]):
            mism.append(m)
        for f in FIELDS:
            c, d = sop.score(obs, gobs, fields=(f,))
            fs = b["fields"][f]
            want = (c, d["turn"] if d else None, d["sim"] if d else None,
                    d["golden"] if d else None)
            if (fs["matches"], fs["first_turn"], fs["sim"], fs["golden"]) != want:
                mism.append("%s.%s" % (m, f))

    def pert(idx, f, delta):
        rows = [dict(x) for x in gobs]
        rows[idx][f] += delta
        return rows

    s0 = board_of("new", gobs, gobs)
    s1 = board_of("new", pert(10, "n_bases", 1), gobs)
    s2 = board_of("new", pert(5, "year", 1), gobs)
    s3 = board_of("new", pert(17, "units_ours", -1), gobs)
    selft = (s0["score"] == 30 and s0["first_divergence"] is None and s0["mismatched_cells"] == 0
             and s0["fields"]["n_bases"]["first_turn"] is None
             and s1["score"] == 10 and s1["first_divergence"] == {"turn": 11, "field": "n_bases",
                                                                  "sim": 21, "golden": 20}
             and s1["fields"]["n_bases"]["first_turn"] == 11
             and s2["score"] == 5 and s2["first_divergence"] == {"turn": 6, "field": "year",
                                                                 "sim": 2157, "golden": 2156}
             and s3["score"] == 17 and s3["first_divergence"] == {"turn": 18, "field": "units_ours",
                                                                  "sim": 4, "golden": 5})
    R.say("")
    R.say("G3  comparator identity mismatches %s (pinned divergences %s) | self-test: "
          "golden-vs-golden %d/%s/%d, "
          "nb@10 -> %d %s, year@5 -> %d %s, uo@17 -> %d %s"
          % (mism, PINS_DIV, s0["score"], s0["first_divergence"], s0["mismatched_cells"],
             s1["score"], s1["first_divergence"], s2["score"], s2["first_divergence"],
             s3["score"], s3["first_divergence"]))
    R.gate("G3 comparator-derived board", not mism and selft,
           "2 modes x (score, divergence) + 8 per-field summaries equal sim.play.score exactly; "
           "golden-vs-golden 30/None/0 cells; single-cell perturbations stop at turn 11 n_bases, "
           "turn 6 year, turn 18 units_ours")
    # G4: worklist
    wl = board["worklist"]
    wl_want = [("n_bases", "P17/B58", 1), ("n_bases", "P18/B59", 4), ("units_ours", "P19/B60", 18)]
    want_titles = ["golden start-state parity (--new begins at the 18-base m289 turn-0 state)",
                   "AI founding stream parity (--sav founds in the recorded m289 order)",
                   "human-slot no-orders parity (units_ours 6->3->5, bases_ours all 1)"]
    text_ok = (OWNER_TEXT == sop.OWNER and SLICE_TITLE["P17/B58"] == want_titles[0]
               and SLICE_TITLE["P18/B59"] == want_titles[1]
               and SLICE_TITLE["P19/B60"] == want_titles[2]
               and all(e["owner"] == OWNER_TEXT[e["field"]] for e in wl)
               and [e["title"] for e in wl] == want_titles)
    wl_ok = (len(wl) == 3 and [(e["field"], e["slice"], e["first_turn"]) for e in wl] == wl_want
             and [e["rank"] for e in wl] == [1, 2, 3]
             and wl[0]["by_mode"] == {"new": {"turn": 1, "sim": 23, "golden": 18}}
             and wl[1]["by_mode"] == {"sav": {"turn": 4, "sim": 20, "golden": 18}}
             and wl[2]["by_mode"] == {"new": {"turn": 18, "sim": 6, "golden": 5},
                                      "sav": {"turn": 18, "sim": 6, "golden": 5}}
             and build_worklist(board["modes"]) == wl
             and text_ok
             and wl == sorted(wl, key=lambda e: (e["first_turn"], e["field"], e["slice"])))
    R.say("")
    R.say("G4  worklist %s"
          % [(e["rank"], e["slice"], e["field"], e["first_turn"], sorted(e["by_mode"])) for e in wl])
    R.gate("G4 worklist generator", wl_ok,
           "3 entries ranked 1..3 = n_bases/P17/B58@1, n_bases/P18/B59@4, units_ours/P19/B60@18; "
           "by_mode divergence dicts equal the comparator; year/bases_ours (no divergence) absent; "
           "sorted ascending; owner text == sim.play.OWNER")
    # G5: JSON artifact (schema + round-trip + digest)
    blob = blob_of(board)
    digest = digest_of(board)
    want_digest = hashlib.sha256(blob.encode()).hexdigest()[:16]
    rt = json.loads(blob)
    j_ok = (rt == board and rt["schema"] == SCHEMA == "smac-board/1"
            and set(rt["modes"]) == {"new", "sav"}
            and rt["modes"]["new"]["score"] == sop.SCORE_NEW
            and rt["modes"]["sav"]["score"] == sop.SCORE_SAV
            and len(rt["worklist"]) == 3
            and rt["comparator"].startswith("sim.play.score")
            and sum(len(rt["modes"][m]["turns"]) for m in MODES) == 60
            and digest == want_digest == DIGEST_PIN and bool(re.fullmatch(r"[0-9a-f]{16}", digest))
            and hashlib.sha256(blob_of(board).encode()).hexdigest()[:16] == digest)
    R.say("")
    R.say("G5  JSON %s schema %s round-trip %s digest %s (%d B)"
          % (os.path.basename(EVID_JSON), SCHEMA, rt == board, digest, len(blob)))
    R.gate("G5 JSON artifact", j_ok,
           "canonical blob %d B parses back to the board; schema smac-board/1; both modes with "
           "pinned scores and 30-turn tables; 3 worklist entries; digest = sha256(blob)[:16]"
           % len(blob))
    # G6: determinism + table shape
    board2, _t2, _g2, _gg = build_board(turns=turns, seed=seed, sav_path=sav_path,
                                        map_path=map_path, rules_path=rules_path)
    txt = "\n".join(fmt_lines(board))
    rows = len(re.findall(r"(?m)^\s{2,5}\d{1,4}\s+\d{4}/", txt))
    parts = txt.split("MODE ")
    stars = {m: len(re.findall(r"\d+/\d+\*", next((x for x in parts if x.startswith(m + ":")), "")))
             for m in MODES}
    want_stars = {m: board["modes"][m]["mismatched_cells"] for m in MODES}
    det = (blob_of(board2) == blob and digest_of(board2) == digest == DIGEST_PIN
           and rows == 60 and stars == want_stars
           and txt.count("MODE ") == 2 and txt.count("first divergence:") == 2
           and txt.count("first turn ") == 3)
    R.say("")
    R.say("G6  determinism: blob identical %s digest %s / %s (pin %s); txt %d data rows, "
          "star cells %s, %d MODE headers, %d worklist lines"
          % (blob_of(board2) == blob, digest, digest_of(board2), DIGEST_PIN, rows, stars,
             txt.count("MODE "), txt.count("first turn ")))
    R.gate("G6 determinism + table shape", det,
           "two in-process builds of both modes give the identical blob and digest %s == pin %s; "
           "txt has 60 data rows, 2 MODE headers, 2 first-divergence lines, 3 worklist lines and "
           "the printed * cells equal the mismatch counts %s" % (digest, DIGEST_PIN, stars))
    return board, digest, R


def accept(out_path=EVID_TXT, json_path=EVID_JSON, turns=BOARD_TURNS, seed=sop.SEED,
           sav_path=None, map_path=sop.DEFAULT_MAP, rules_path=sop.DEFAULT_RULES):
    board, digest, R = evaluate(turns=turns, seed=seed, sav_path=sav_path,
                                map_path=map_path, rules_path=rules_path)
    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        R.say("FAIL B63: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc = 1
    else:
        R.say("PASS B63: %d/%d gates  digest %s" % (n_ok, n_all, digest))
        rc = 0
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    if json_path:
        with open(json_path, "w", encoding="utf-8") as fh:
            fh.write(blob_of(board) + "\n")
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

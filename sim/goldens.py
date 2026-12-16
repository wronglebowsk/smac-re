"""sim.goldens - rung B71 (slice P30): second golden runs (BUILD_SPINE.md §B71).

A GENERIC recorded-run loader/comparator for the other recorded `trace_*.jsonl` runs from the
same scenario (m54b_clean.SAV, human slot 3, `--no-orders`, `load: null`):

  * m294adv  evidence/trace_m294adv_20261110_154305.jsonl  37 turns, start 2151 / 18 bases / 1 / 6
  * m292     evidence/trace_m292_20261110_102754.jsonl     26 turns, start 2162 / 19 bases / 1 / 6
  * m294     evidence/trace_m294_20261110_155118.jsonl     24 turns, start 2188 / 26 bases / 1 / 6

No tag-specific parsing: `load_run(path)` reads any such trace (header + per-turn rows).
`compare(hdr, obs, models)` anchors a run's header start state to the MODELED timelines of
`sim.play` -- `--sav` (m54b_clean + B59 recorded expansion + B66 human slot) and `--new` (B58
start image + B65 recorded expansion + B66 human slot), both from the 2150 / 18 / 1 / 6 /
player-3 start and played to the horizon (62 turns -> year 2212).  The modeled state at the
run's header start year is the MATCHED MODELED START (mode preference: sav, the save-backed
modeled start; new is reported as the rival candidate).  The recorded window is scored against
that timeline with `sim.play.score` (B45 comparator; no new scoring law) over
(year, n_bases, bases_ours, units_ours), aligned by the recorded turn stamps and the recorded
row's `year_after`.  Start `n_bases` / `units_ours` deltas are PRINTED, never required to be 0:
total base count is the scored observable and these runs are windows of games that diverged
from the modeled policy before the window.  A run whose start year has no modeled state, or
whose window leaves the modeled horizon, prints `UNMODELED-START` and FAILS the table gate
(no silent 0, no unmeasured row).

  python3 -u -m sim.goldens  ->  PASS B71: <n>/<n> gates  digest <hex16>
  writes evidence/b71_goldens.txt.  Zero box, zero /proc, zero gdb, zero game-binary load.
"""
import argparse
import hashlib
import json
import os
import sys

from . import play as sop

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b71_goldens.txt")
SCHEMA = "smac-goldens/1"
FIELDS = sop.FIELDS                              # ("year","n_bases","bases_ours","units_ours")
STATE_FIELDS = FIELDS
START_FIELDS = ("year", "n_bases", "bases_ours", "units_ours", "player")
HORIZON = 62                                     # modeled turns: 2150 -> 2212 (m294 last row)
MODES = ("sav", "new")                           # match preference: save-backed modeled start first

RUNS = [
    {"tag": "m294adv", "path": os.path.join(ROOT, "evidence",
                                           "trace_m294adv_20261110_154305.jsonl"),
     "sha16": "d58f76dec2609890", "seed": 915003633, "turns": 37,
     "start": {"year": 2151, "n_bases": 18, "bases_ours": 1, "units_ours": 6, "player": 3},
     "final_year": 2188,
     "match": {"state": {"year": 2151, "n_bases": 18, "bases_ours": 1, "units_ours": 6,
                          "player": 3},
               "nb_delta": 0, "uo_delta": 0},
     "score": 5, "div": {"turn": 6, "field": "n_bases", "sim": 19, "golden": 18}},
    {"tag": "m292", "path": os.path.join(ROOT, "evidence",
                                        "trace_m292_20261110_102754.jsonl"),
     "sha16": "c4db56cf3ca9bb7f", "seed": 533343815, "turns": 26,
     "start": {"year": 2162, "n_bases": 19, "bases_ours": 1, "units_ours": 6, "player": 3},
     "final_year": 2188,
     "match": {"state": {"year": 2162, "n_bases": 20, "bases_ours": 1, "units_ours": 6,
                          "player": 3},
               "nb_delta": 1, "uo_delta": 0},
     "score": 0, "div": {"turn": 1, "field": "n_bases", "sim": 20, "golden": 21}},
    {"tag": "m294", "path": os.path.join(ROOT, "evidence",
                                        "trace_m294_20261110_155118.jsonl"),
     "sha16": "f2ee36fe5fabb6cf", "seed": 1230858161, "turns": 24,
     "start": {"year": 2188, "n_bases": 26, "bases_ours": 1, "units_ours": 6, "player": 3},
     "final_year": 2212,
     "match": {"state": {"year": 2188, "n_bases": 23, "bases_ours": 1, "units_ours": 7,
                          "player": 3},
               "nb_delta": -3, "uo_delta": 1},
     "score": 0, "div": {"turn": 1, "field": "n_bases", "sim": 23, "golden": 26}},
]
PROBE_MODES = ("sav", "new")


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def load_run(path):
    """Generic recorded-run loader: header (seed, turns, argv, start state) + per-turn rows."""
    raw = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    if not raw or raw[0].get("type") != "start":
        raise ValueError("not a recorded start trace: %s" % path)
    hdr = raw[0]
    rows = []
    for r in raw[1:]:
        sb, sa = r["state_before"], r["state_after"]
        rows.append({"turn": r["turn"], "year_before": r["year_before"],
                     "year_after": r["year_after"],
                     "state_before": {k: sb[k] for k in STATE_FIELDS},
                     "state_after": {k: sa[k] for k in STATE_FIELDS},
                     "delta": r.get("delta") or {}})
    return {"tag": hdr.get("tag"), "seed": hdr.get("seed"), "turns": hdr.get("turns"),
            "load": hdr.get("load"), "argv": hdr.get("argv"), "state": hdr["state"],
            "rows": rows}


def run_obs(g):
    """Recorded rows as comparator observables (state_after of each turn)."""
    return [{"turn": r["turn"], "year": r["year_after"], "n_bases": r["state_after"]["n_bases"],
             "bases_ours": r["state_after"]["bases_ours"],
             "units_ours": r["state_after"]["units_ours"]} for r in g["rows"]]


def check_rows(g):
    """G1 row-structure violations for one recorded run (empty list == clean)."""
    v, rows, st = [], g["rows"], g["state"]
    if len(rows) != g["turns"]:
        v.append("rows %d != header turns %r" % (len(rows), g["turns"]))
    h0 = {k: st[k] for k in STATE_FIELDS}
    for i, r in enumerate(rows):
        if r["turn"] != i:
            v.append("turn stamp %r at idx %d" % (r["turn"], i))
        if r["year_before"] != st["year"] + i:
            v.append("year_before %r at idx %d" % (r["year_before"], i))
        if r["year_after"] != r["year_before"] + 1:
            v.append("year_after %r at idx %d" % (r["year_after"], i))
        if r["state_after"]["year"] != r["year_after"]:
            v.append("state_after.year %r at idx %d" % (r["state_after"]["year"], i))
        want_before = h0 if i == 0 else rows[i - 1]["state_after"]
        if r["state_before"] != want_before:
            v.append("state_before continuity at idx %d" % i)
        changed = {k for k in STATE_FIELDS if r["state_before"][k] != r["state_after"][k]}
        dk = set(r["delta"]) & set(STATE_FIELDS)
        if dk != changed:
            v.append("delta keys %s != changed %s at idx %d" % (sorted(dk), sorted(changed), i))
    return v


def model_timeline(mode, turns=HORIZON):
    """One modeled timeline from sim.play: its 2150 start state + every state by year."""
    r = sop.play(mode, turns=turns)
    obs = sop.trace_obs(r["snaps"])
    tr = r["trace"]["start"]
    p = str(tr["own_player"])
    start = {"year": tr["year"], "n_bases": tr["n_bases"], "player": tr["own_player"],
             "bases_ours": tr["bases_by"][p], "units_ours": tr["units_by"][p]}
    states = {start["year"]: start}
    for o in obs:
        states[o["year"]] = {"year": o["year"], "n_bases": o["n_bases"],
                             "bases_ours": o["bases_ours"], "units_ours": o["units_ours"],
                             "player": start["player"]}
    return {"mode": mode, "start": start, "obs": obs, "states": states,
            "digest": r["digest"]}


def compare(hdr, obs, models):
    """Anchor the recorded header start state on every modeled timeline and score the window.
    Pure: (hdr dict, obs list, {mode: model_timeline}) -> result dict."""
    Y = hdr["year"]
    cands = {}
    for m in MODES:
        model = models[m]
        s = model["states"].get(Y)
        entry = {"state": s,
                 "nb_delta": None if s is None else s["n_bases"] - hdr["n_bases"],
                 "uo_delta": None if s is None else s["units_ours"] - hdr["units_ours"],
                 "score": None, "divergence": None}
        if s is not None and obs:
            sim, covered = [], True
            for o in obs:
                s2 = model["states"].get(o["year"])
                if s2 is None:
                    covered = False
                    break
                sim.append({"turn": o["turn"], "year": s2["year"], "n_bases": s2["n_bases"],
                            "bases_ours": s2["bases_ours"], "units_ours": s2["units_ours"]})
            if covered:
                sc, div = sop.score(sim, obs)
                entry["score"], entry["divergence"] = sc, div
        cands[m] = entry
    chosen = next((m for m in MODES
                   if cands[m]["state"] is not None and cands[m]["score"] is not None), None)
    res = {"status": "ok" if chosen else "UNMODELED-START", "matched_mode": chosen,
           "matched": None, "score": None, "divergence": None, "candidates": cands}
    if chosen:
        c = cands[chosen]
        res["matched"] = {"mode": chosen, "year": Y, "state": c["state"],
                          "nb_delta": c["nb_delta"], "uo_delta": c["uo_delta"]}
        res["score"], res["divergence"] = c["score"], c["divergence"]
    return res


def core_row(tag, hdr, obs, models):
    """Table row from a raw header state + recorded observables (no file access)."""
    res = compare(hdr, obs, models)
    return {"tag": tag, "trace": None, "sha16": None, "seed": None,
            "turns": len(obs),
            "window": {"turns": len(obs),
                       "from_year": obs[0]["year"] - 1 if obs else None,
                       "to_year": obs[-1]["year"] if obs else None},
            "start": {k: hdr.get(k) for k in START_FIELDS},
            "status": res["status"], "matched_mode": res["matched_mode"],
            "matched": res["matched"], "score": res["score"],
            "divergence": res["divergence"], "candidates": res["candidates"]}


def build_row(spec, models):
    """Load one pinned recorded run and build its table row."""
    g = load_run(spec["path"])
    row = core_row(spec["tag"], g["state"], run_obs(g), models)
    row.update({"trace": os.path.basename(spec["path"]), "sha16": spec["sha16"],
                "seed": g["seed"]})
    return row, g


def table_ok(rows):
    """The table gate: every listed row must be anchored AND measured (no silent 0)."""
    return all(r["status"] == "ok" and r["score"] is not None for r in rows)


def fmt_row(r):
    w = r["window"]
    win = "%2dt y%s->y%s" % (w["turns"], w["from_year"], w["to_year"])
    if r["status"] != "ok":
        return "    %-8s %-16s %-18s  %-46s %6s  %s" % (
            r["tag"], r.get("sha16") or "-", win, "UNMODELED-START", "-",
            "no modeled state at start year / window outside the modeled horizon")
    m = r["matched"]
    s = m["state"]
    anchor = "%s@%d %d/%d/%d (hdr %d/%d/%d; d nb %+d uo %+d)" % (
        m["mode"], m["year"], s["n_bases"], s["bases_ours"], s["units_ours"],
        r["start"]["n_bases"], r["start"]["bases_ours"], r["start"]["units_ours"],
        m["nb_delta"], m["uo_delta"])
    div = r["divergence"]
    dstr = ("none (all %d turns matched)" % r["turns"] if div is None
            else "turn %d %s sim %s != golden %s" % (div["turn"], div["field"], div["sim"],
                                                     div["golden"]))
    return "    %-8s %-16s %-18s  %-46s %6d  %s" % (
        r["tag"], r.get("sha16") or "-", win, anchor, r["score"], dstr)


def fmt_candidates(r):
    parts = []
    for m in MODES:
        c = r["candidates"][m]
        s = c["state"]
        st = "none" if s is None else "%d/%d/%d" % (s["n_bases"], s["bases_ours"],
                                                   s["units_ours"])
        nb = "-" if c["nb_delta"] is None else "%+d" % c["nb_delta"]
        uo = "-" if c["uo_delta"] is None else "%+d" % c["uo_delta"]
        sc = "-" if c["score"] is None else str(c["score"])
        parts.append("%s@%d %s match %s nb_delta %s uo_delta %s score %s"
                     % (m, r["start"]["year"], st, s is not None, nb, uo, sc))
    return "    %-8s candidates: %s" % (r["tag"], " | ".join(parts))


def blob_of(table):
    return json.dumps(table, sort_keys=True, separators=(",", ":"))


def digest_of(table):
    return hashlib.sha256(blob_of(table).encode()).hexdigest()[:16]


def table_of(rows, turns=HORIZON):
    return {"schema": SCHEMA, "comparator": "sim.play.score", "fields": list(FIELDS),
            "horizon_turns": turns, "modes": list(MODES), "runs": rows}


def probes(models, runs_loaded):
    """Three UNMODELED-START probes: start past the horizon, start before the modeled start,
    and a real window leaving a truncated modeled horizon."""
    out = []
    g0, g2 = runs_loaded[0][1], runs_loaded[2][1]
    h = dict(g0["state"])
    h["year"] = 2150 + HORIZON + 1
    out.append(("probe-start-after-horizon", core_row("probeA", h, run_obs(g0), models)))
    h = dict(g0["state"])
    h["year"] = 2149
    out.append(("probe-start-before-modeled", core_row("probeB", h, run_obs(g0), models)))
    short = {m: model_timeline(m, turns=40) for m in MODES}
    out.append(("probe-window-past-horizon", core_row("probeC", g2["state"], run_obs(g2),
                                                      short)))
    return out


def evaluate(turns=HORIZON):
    R = Report()
    R.say("B71  sim.goldens: generic recorded-run loader/comparator for the other trace_*.jsonl runs")
    R.say("     comparator = sim.play.score over %s; modeled starts = sim.play sav (m54b_clean + "
          "B59 expansion + B66 human slot, preferred) and new (B58 image + B65 expansion + B66), "
          "both 2150/18/1/6/player 3, horizon %d turns -> year %d"
          % (list(FIELDS), turns, 2150 + turns))
    R.say("     match = modeled state at the run's header start year (anchor); start nb/uo deltas "
          "printed, not required 0; no modeled state at that year or window past the horizon -> "
          "UNMODELED-START")

    models = {m: model_timeline(m, turns) for m in MODES}
    rows, runs_loaded = [], []
    for spec in RUNS:
        row, g = build_row(spec, models)
        rows.append(row)
        runs_loaded.append((spec, g))

    R.say("")
    R.say("TABLE  run      trace sha16      window             matched modeled start "
          "(mode@year state; hdr; deltas)  score  first divergence")
    for row in rows:
        R.say(fmt_row(row))
        R.say(fmt_candidates(row))

    # ---------------- G0: pins + headers ----------------
    obs_pins = {s["tag"]: sha16(s["path"]) for s in RUNS}
    bad = [s["tag"] for s in RUNS if obs_pins[s["tag"]] != s["sha16"]]
    hdr_ok, hdr_lines = True, []
    for spec, g in runs_loaded:
        h = g["state"]
        ok = (g["tag"] == spec["tag"] and g["seed"] == spec["seed"]
              and g["turns"] == spec["turns"] and len(g["rows"]) == spec["turns"]
              and g["load"] is None and "--no-orders" in (g["argv"] or [])
              and all(h[k] == spec["start"][k] for k in START_FIELDS)
              and g["rows"][-1]["year_after"] == spec["final_year"])
        hdr_ok = hdr_ok and ok
        hdr_lines.append("%s seed %d turns %d load %r start %d/%d/%d/%d p%d final y%d"
                         % (spec["tag"], g["seed"], g["turns"], g["load"], h["year"],
                            h["n_bases"], h["bases_ours"], h["units_ours"], h["player"],
                            g["rows"][-1]["year_after"]))
    R.say("")
    R.say("G0  pins observed %s expected %s bad %s | %s"
          % (obs_pins, {s["tag"]: s["sha16"] for s in RUNS}, bad, " ; ".join(hdr_lines)))
    R.gate("G0 pins + headers", not bad and hdr_ok,
           "3 recorded traces sha256[:16] observed == pins; every header: tag/seed/turns/load "
           "None/--no-orders/start state/final year == pinned literals (%s)" % "; ".join(hdr_lines))

    # ---------------- G1: header/row structure ----------------
    viol, g1_lines = 0, []
    for spec, g in runs_loaded:
        vs = check_rows(g)
        viol += len(vs)
        nbc = sum(1 for r in g["rows"]
                  if r["state_after"]["n_bases"] != r["state_before"]["n_bases"])
        g1_lines.append("%s rows %d turns 0..%d years %d..%d nb_change_turns %d violations %d %s"
                        % (spec["tag"], len(g["rows"]), len(g["rows"]) - 1,
                           g["rows"][0]["year_before"], g["rows"][-1]["year_after"], nbc, len(vs), vs))
    distinct = True
    for i in range(len(runs_loaded)):
        for j in range(i + 1, len(runs_loaded)):
            if run_obs(runs_loaded[i][1]) == run_obs(runs_loaded[j][1]):
                distinct = False
    R.say("")
    R.say("G1  %s | distinct %s" % (" ; ".join(g1_lines), distinct))
    R.gate("G1 header/row structure",
           viol == 0 and distinct and all(len(g["rows"]) == s["turns"]
                                          for s, g in runs_loaded),
           "every run: rows == header turns, turn stamps 0..n-1, year_before = start year + i, "
           "year_after +1 == state_after.year, row 0 state_before == header start state, "
           "state_before[i] == state_after[i-1] on %s, delta keys on those fields == changed "
           "fields (%d violations); the 3 recorded run row series are pairwise distinct"
           % (list(STATE_FIELDS), viol))

    # ---------------- G2: comparator identity per run ----------------
    id_ok, g2_lines = True, []
    for spec, g in runs_loaded:
        obs = run_obs(g)
        n = len(obs)
        sc, div = sop.score(obs, obs)
        ok1 = sc == n and div is None
        mid = n // 2
        badobs = [dict(o) for o in obs]
        badobs[mid]["n_bases"] += 1
        sc2, div2 = sop.score(badobs, obs)
        ok2 = (sc2 == mid and div2 == {"turn": mid + 1, "field": "n_bases",
                                       "sim": obs[mid]["n_bases"] + 1,
                                       "golden": obs[mid]["n_bases"]})
        sc3, div3 = sop.score(obs[1:], obs)
        ok3 = (sc3 == 0 and div3 is not None and div3["turn"] == 1 and div3["field"] == "turn")
        id_ok = id_ok and ok1 and ok2 and ok3
        g2_lines.append("%s self %d/%s nb@%d -> %s drop@1 -> %s"
                        % (spec["tag"], sc, div, mid + 1, div2, div3))
    cross = all(sop.score(run_obs(runs_loaded[i][1]), run_obs(runs_loaded[j][1]))[1] is not None
                for i in range(len(runs_loaded)) for j in range(len(runs_loaded)) if i != j)
    R.say("")
    R.say("G2  %s | cross-run divergences %s" % (" ; ".join(g2_lines), cross))
    R.gate("G2 comparator identity", id_ok and cross,
           "per run: score(obs, obs) == (turns, None); a mid-row n_bases +1 diverges at that "
           "turn/field with sim = golden+1; dropping the first row diverges at turn 1 field turn; "
           "every cross-run comparison diverges (%s)" % "; ".join(g2_lines))

    # ---------------- G3: modeled starts + UNMODELED probes ----------------
    tl_ok, tl_lines = True, []
    for m in MODES:
        obs = models[m]["obs"]
        yrs = [o["year"] for o in obs]
        st = models[m]["start"]
        ok = (len(obs) == turns and yrs == list(range(2151, 2151 + turns))
              and st["year"] == 2150 and st["n_bases"] == 18 and st["bases_ours"] == 1
              and st["units_ours"] == 6 and st["player"] == 3)
        tl_ok = tl_ok and ok
        tl_lines.append("%s start 2150/18/1/6 p3 turns %d years %d..%d digest %s"
                        % (m, len(obs), yrs[0], yrs[-1], models[m]["digest"]))
    modes_agree = models["sav"]["obs"] == models["new"]["obs"]
    matched_ok, m_lines = True, []
    for spec, row in zip(RUNS, rows):
        mt = row["matched"]
        ok = (row["status"] == "ok" and row["matched_mode"] in MODES and mt is not None
              and mt["year"] == spec["start"]["year"] and mt["state"] == spec["match"]["state"]
              and mt["nb_delta"] == spec["match"]["nb_delta"]
              and mt["uo_delta"] == spec["match"]["uo_delta"])
        matched_ok = matched_ok and ok
        m_lines.append("%s %s" % (spec["tag"],
                                  "UNMODELED-START" if mt is None else
                                  "%s@%d %d/%d/%d d nb %+d uo %+d"
                                  % (mt["mode"], mt["year"], mt["state"]["n_bases"],
                                     mt["state"]["bases_ours"], mt["state"]["units_ours"],
                                     mt["nb_delta"], mt["uo_delta"])))
    pr = probes(models, runs_loaded)
    pr_ok = True
    pr_lines = []
    for label, prow in pr:
        txt = fmt_row(prow)
        ok = (prow["status"] == "UNMODELED-START" and prow["score"] is None
              and "UNMODELED-START" in txt and not table_ok(rows + [prow]))
        pr_ok = pr_ok and ok
        pr_lines.append("%s -> %s score %s printed %s fails_table %s"
                        % (label, prow["status"], prow["score"],
                           "UNMODELED-START" in txt, not table_ok(rows + [prow])))
    R.say("")
    R.say("G3  timelines: %s | modes agree on every modeled year %s"
          % (" ; ".join(tl_lines), modes_agree))
    R.say("    matched modeled starts: %s" % " ; ".join(m_lines))
    for ln in pr_lines:
        R.say("    %s" % ln)
    R.gate("G3 modeled starts + UNMODELED-START", tl_ok and modes_agree and matched_ok
           and pr_ok and table_ok(rows),
           "both modeled timelines %s cover 2151..%d contiguously from the 2150/18/1/6/player-3 "
           "start and agree on every year; every listed run anchors (matched modeled start == "
           "pinned state + deltas: %s); 3 probes (%s) print UNMODELED-START with score None and "
           "fail the table gate" % (list(MODES), 2150 + turns, "; ".join(m_lines),
                                    ", ".join(l for l, _ in pr)))

    # ---------------- G4: score table ----------------
    sc_ok, g4_lines = True, []
    for spec, row in zip(RUNS, rows):
        c_sav, c_new = row["candidates"]["sav"], row["candidates"]["new"]
        ok = (row["score"] is not None and row["score"] == spec["score"]
              and row["divergence"] == spec["div"]
              and c_sav["score"] == spec["score"] and c_new["score"] == spec["score"]
              and c_sav["divergence"] == spec["div"] and c_new["divergence"] == spec["div"])
        sc_ok = sc_ok and ok
        g4_lines.append("%s score %s div %s" % (spec["tag"], row["score"], row["divergence"]))
    R.say("")
    R.say("G4  %s" % " ; ".join(g4_lines))
    R.gate("G4 score table", sc_ok and all(r["score"] is not None for r in rows),
           "measured comparator score/divergence per run == pins and both modeled starts agree: "
           "%s (0 is a measured divergence at turn 1, not an unmeasured run)" % "; ".join(g4_lines))

    # ---------------- G5: artifact blob ----------------
    table = table_of(rows, turns)
    blob = blob_of(table)
    digest = digest_of(table)
    rt = json.loads(blob)
    a_ok = (rt == table and rt["schema"] == SCHEMA and rt["comparator"] == "sim.play.score"
            and rt["fields"] == list(FIELDS) and rt["horizon_turns"] == turns
            and rt["modes"] == list(MODES)
            and [r["tag"] for r in rt["runs"]] == [s["tag"] for s in RUNS]
            and all(r["sha16"] == s["sha16"] for r, s in zip(rt["runs"], RUNS))
            and all(r["score"] == s["score"] for r, s in zip(rt["runs"], RUNS))
            and digest == hashlib.sha256(blob_of(table).encode()).hexdigest()[:16]
            and bool(digest))
    R.say("")
    R.say("G5  artifact %s round-trip %s digest %s (%d B)"
          % (SCHEMA, rt == table, digest, len(blob)))
    R.gate("G5 artifact blob", a_ok,
           "canonical JSON blob %d B (schema %s, comparator sim.play.score, fields %s, horizon "
           "%d) parses back equal to the table; run order, sha16 and scores match the pins; "
           "digest = sha256(blob)[:16] %s" % (len(blob), SCHEMA, list(FIELDS), turns, digest))

    # ---------------- G6: determinism + table shape ----------------
    models2 = {m: model_timeline(m, turns) for m in MODES}
    rows2 = [build_row(spec, models2)[0] for spec in RUNS]
    table2 = table_of(rows2, turns)
    txt = [fmt_row(r) for r in rows]
    shape = (len(txt) == len(RUNS)
             and all("UNMODELED-START" not in l for l in txt)
             and all(r["tag"] in l and str(r["score"]) in l for r, l in zip(RUNS, txt)))
    det = (blob_of(table2) == blob and digest_of(table2) == digest and shape
           and table_ok(rows2))
    R.say("")
    R.say("G6  determinism: second build blob identical %s digest %s / %s; table rows %d, "
          "UNMODELED-START in rows %s"
          % (blob_of(table2) == blob, digest, digest_of(table2), len(txt),
             any("UNMODELED-START" in l for l in txt)))
    R.gate("G6 determinism + table shape", det,
           "two in-process builds (fresh modeled timelines each) give the identical blob and "
           "digest %s; rendered table has %d run rows, each carries its tag and score, none "
           "UNMODELED-START" % (digest, len(txt)))
    return table, digest, R


def accept(out_path=EVID, turns=HORIZON):
    table, digest, R = evaluate(turns=turns)
    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        R.say("FAIL B71: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc = 1
    else:
        R.say("PASS B71: %d/%d gates  digest %s" % (n_ok, n_all, digest))
        rc = 0
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return rc


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.goldens")
    ap.add_argument("--turns", type=int, default=HORIZON)
    ap.add_argument("--out", default=EVID)
    a = ap.parse_args(argv)
    return accept(out_path=a.out, turns=a.turns)


if __name__ == "__main__":
    sys.exit(main())

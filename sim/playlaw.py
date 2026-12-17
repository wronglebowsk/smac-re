"""sim.playlaw - rung B118 (slice P74): honest-score re-measure with the B111 timing law.

  python3 -u -m sim.playlaw  ->  PASS B118: <n>/<n> gates  digest <hex16>
  writes evidence/b118_playlaw.txt.  Zero box, /proc, gdb or game-binary load.

The play loop starts from the golden turn-0 (--new start image / m54b_clean.SAV) and applies
the founding/destroy/transfer calendar derived SOLELY from the P58 captured production state
(evidence/p58_prod.txt pin 9e0f1a60694070c7 via the B113 calendar model) instead of the m289
fixture schedule, then scores with the B45 comparator against the forced-seed 30t and 50t
traces and reports the first divergence and the delta vs B94 (3/30, 3/50).
"""
import argparse
import hashlib
import inspect
import os
import re
import sys

from . import playlawcore as pl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b118_playlaw.txt")
DIGEST_PIN = pl.DIGEST_PIN
BLOB_PIN = pl.BLOB_PIN
EXPECTED_SERIES = ([18] * 12 + [19, 19, 19, 18, 19, 19, 19]
                   + [20] * 6 + [21] * 4 + [22])
FORBIDDEN = ("trace_b", ".jsonl", "forced30", "forced50", "n_bases",
             "load_forced", "score_obs", "trace_delta", "foundtime")
SYNTH_SNAPS = "\n".join([
    "BASESNAP y=2151 r=51 i=0 owner=1 pop=1 x=1 y2=1 head=0 min=0",
    "BASESNAP y=2152 r=52 i=0 owner=1 pop=1 x=1 y2=1 head=0 min=0",
    "BASESNAP y=2152 r=52 i=1 owner=2 pop=1 x=2 y2=2 head=0 min=0",
    "BASESNAP y=2153 r=53 i=1 owner=2 pop=1 x=2 y2=2 head=0 min=0",
    "BASESNAP y=2153 r=53 i=2 owner=2 pop=1 x=3 y2=3 head=0 min=0",
])
SYNTH_SCHED = {"founders": [[1, 2, 2, 2, 1], [2, 2, 3, 3, 2]],
               "destroys": [[2, 1, 1, 1]], "transfers": []}


class Report:
    def __init__(self):
        self.lines = []
        self.gates = []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def div_str(div):
    if div is None:
        return "none"
    return "turn %d (1-based; trace turn %d) %s sim %s != golden %s" % (
        div["turn"], div["turn"] - 1, div["field"], div["sim"], div["golden"])


def expected_events(sched):
    out = []
    for live, owner, x, y, _res in sched["founders"]:
        out.append((live, owner, "found", x, y))
    for live, src, dst, x, y in sched["transfers"]:
        out.append((live, dst, "transfer", x, y))
    for live, owner, x, y in sched["destroys"]:
        out.append((live, owner, "destroy", x, y))
    return sorted(out)


def expected_full(sched):
    out = []
    for live, owner, x, y, _res in sched["founders"]:
        out.append((live, owner, "found", x, y, None))
    for live, src, dst, x, y in sched["transfers"]:
        out.append((live, dst, "transfer", x, y, src))
    for live, owner, x, y in sched["destroys"]:
        out.append((live, owner, "destroy", x, y, None))
    return sorted(out)


def expected_series(sched):
    out = []
    for t in range(pl.TURNS30):
        n = 18
        n += sum(1 for f in sched["founders"] if f[0] <= t)
        n -= sum(1 for d in sched["destroys"] if d[0] <= t)
        out.append(n)
    return out


def indep_score(sim_obs, gold_obs, fields=None):
    """First divergence computed directly from the observable rows (not sim.play.score)."""
    fields = fields or ("year", "n_bases", "bases_ours", "units_ours")
    n = min(len(sim_obs), len(gold_obs))
    for i in range(n):
        s, g = sim_obs[i], gold_obs[i]
        if s["turn"] != g["turn"]:
            return i, {"turn": i + 1, "field": "turn", "sim": s["turn"],
                       "golden": g["turn"]}
        for f in fields:
            if s[f] != g[f]:
                return i, {"turn": i + 1, "field": f, "sim": s[f], "golden": g[f]}
    return n, None


def snap_slice(text, years):
    out = []
    for ln in text.splitlines():
        m = re.match(r"^BASESNAP y=(\d+) ", ln)
        if m and int(m.group(1)) in years:
            out.append(ln)
    return "\n".join(out)


def evaluate(out_path=EVID, write=True):
    R = Report()
    R.say("B118  sim.playlaw: honest-score re-measure with the B111 timing law")
    R.say("      sim from golden turn-0; foundings/destroys driven by the P58 captured")
    R.say("      production state (B113 calendar, pin 9e0f1a60694070c7), vs m289 fixture.")
    R.say("UNMODELED: production visit/governor choice and pod predicate; new-base pop/queue")
    R.say("      contents; owner transfer changes the live dict only; no RNG; human = B66 slot.")
    st = pl.build_all()
    pins, sched = st["pins"], st["sched_prod"]
    f30, f30b, f50, f50b = st["f30"], st["f30b"], st["f50"], st["f50b"]
    runs, scores, reg = st["runs"], st["scores"], st["reg"]
    bad = [k for k in pl.PINS if pins.get(k) != pl.PINS[k]]

    # ---------------- G0: pins + inputs + golden turn-0 start ----------------
    struct30 = (len(f30["obs"]) == 30 and [o["turn"] for o in f30["obs"]] == list(range(30))
                and [o["year"] for o in f30["obs"]] == list(range(2151, 2181))
                and f30["obs"] == f30b["obs"] and f30["nb"][0] == 18)
    struct50 = (len(f50["obs"]) == 50 and [o["turn"] for o in f50["obs"]] == list(range(50))
                and [o["year"] for o in f50["obs"]] == list(range(2151, 2201))
                and f50["obs"] == f50b["obs"] and f50["nb"][0] == 18)
    starts = {}
    for mode in pl.MODES:
        r30, r50 = runs[mode]["r30"], runs[mode]["r50"]
        starts[mode] = (r30["start_year"], r30["start_nb"], r30["start_own"],
                        len(r30["snaps"]), len(r50["snaps"]))
    start_ok = all(starts[m] == (2150, 18, 3, 30, 50) for m in pl.MODES)
    img_ok = (runs["new"]["r30"]["img_sha"] == pl.PINS["sav"]
              and runs["sav"]["r30"]["img_sha"] is None)
    start_shas = {m: runs[m]["r30"]["start_roster_sha"] for m in pl.MODES}
    roster_ok = (all(start_shas[m] == pl.START_ROSTER_PIN for m in pl.MODES)
                 and start_shas["new"] == start_shas["sav"])
    R.say("")
    R.say("G0  pins bad %s | forced30 rows %d nb0 %d years %d..%d | forced50 rows %d nb0 %d "
          "years %d..%d | start %s img_sha %s roster %s"
          % (bad, len(f30["obs"]), f30["nb"][0], f30["obs"][0]["year"],
             f30["obs"][-1]["year"], len(f50["obs"]), f50["nb"][0],
             f50["obs"][0]["year"], f50["obs"][-1]["year"],
             {m: starts[m][:3] for m in pl.MODES}, runs["new"]["r30"]["img_sha"],
             start_shas))
    R.gate("G0 pins + inputs + golden turn-0 start", not bad and struct30 and struct50
           and start_ok and img_ok and roster_ok,
           "9 sha256[:16] input pins match (p58_prod 9e0f1a60694070c7, gdb_a/gdb_b, "
           "forced30 A/B, forced50 A/B, m289, sav 74d0f44ab9b9290b); forced30 30 rows "
           "2151..2180 nb0 18, forced50 50 rows 2151..2200 nb0 18, A/B rows equal; both "
           "modes start year 2150 / 18 bases / player 3, --new start image sha == sav pin; "
           "both modes' independently observed start base-roster digest == pin %s; "
           "30/50 snapshots per mode" % (pl.START_ROSTER_PIN,))

    # ---------------- G1: schedule from captured production state (anti-copy) --------
    sched_snaps = st["sched_snaps"]
    eq = sched == sched_snaps == pl.EXPECTED_SCHED
    sdg = pl.sched_digest(sched)
    srcs = []
    for fn in (pl.schedule_from_prod, pl.schedule_from_snaps, pl.parse_snaps):
        try:
            srcs.append(inspect.getsource(fn).lower())
        except (OSError, TypeError):
            srcs.append("")
    forb = sorted({t for t in FORBIDDEN for s in srcs if t.lower() in s})
    td = pl.trace_delta_turns(pl.FORCED30)
    derived = pl.sched_turns(sched)
    anticopy = (derived["founders"] != td["founders"]
                and derived["destroys"] != td["destroys"]
                and td["founders"] == [12, 16, 19, 25, 28] and td["destroys"] == [14]
                and derived["founders"] == [12, 16, 19, 25, 29]
                and derived["destroys"] == [15])
    pert_text = st["prod_text"].replace("y=2162 r=62 ", "y=2161 r=62 ", 1)
    sched_pp = pl.schedule_from_prod(pert_text)
    reacts_prod = ([11, 6, 20, 48, 18] in sched_pp["founders"]
                   and [12, 6, 20, 48, 18] not in sched_pp["founders"])
    sched_syn = pl.schedule_from_snaps(SYNTH_SNAPS)
    reacts_snaps = sched_syn == SYNTH_SCHED
    sl2163 = pl.schedule_from_snaps(snap_slice(st["snap_text"], {2162, 2163}))
    sl2166 = pl.schedule_from_snaps(snap_slice(st["snap_text"], {2165, 2166}))
    sl2156 = pl.schedule_from_snaps(snap_slice(st["snap_text"], {2155, 2156}))
    real_ok = (sl2163 == {"founders": [[12, 6, 20, 48, 18]], "destroys": [],
                          "transfers": []}
               and sl2166 == {"founders": [], "destroys": [[15, 5, 16, 4]],
                              "transfers": []}
               and sl2156 == {"founders": [], "destroys": [],
                              "transfers": [[5, 1, 2, 15, 11]]})
    try:
        snaps_all = pl.parse_snaps(st["snap_text"])
        rows_n = sum(len(v) for v in snaps_all.values())
        tbidx = (len(snaps_all) == 30 and rows_n == 574
                 and all(snaps_all[2151 + tr[0]][(tr[3], tr[4])][0]
                         == snaps_all[2150 + tr[0]][(tr[3], tr[4])][0]
                         for tr in pl.EXPECTED_SCHED["transfers"]))
    except Exception:
        rows_n, tbidx = 0, False
    R.say("")
    R.say("G1  schedule founders %s | destroys %s | transfers %s | digest %s"
          % (sched["founders"], sched["destroys"], sched["transfers"], sdg))
    R.say("    trace deltas founders %s destroys %s | perturb prod %s snaps %s | real-slice %s "
          "| corpus rows %d tbidx %s | forbidden %s"
          % (td["founders"], td["destroys"], reacts_prod, reacts_snaps, real_ok,
             rows_n, tbidx, forb))
    R.gate("G1 schedule solely from captured production state (anti-copy)",
           eq and sdg == pl.SCHED_DIGEST and not forb and anticopy
           and reacts_prod and reacts_snaps and real_ok and tbidx,
           "primary B113-calendar schedule == independent BASESNAP snapshot-diff schedule "
           "== pinned literal (5 founders live 12,16,19,25,29 with owners/tiles/results; "
           "destroy live 15 (16,4) owner 5; 4 transfers live 5,13,16,23, each keeping the "
           "same base index before/after); 574 unique BASESNAP rows over 30 boundaries; "
           "schedule digest %s == pin; derivation sources carry none of the forbidden "
           "tokens (%s, incl. foundtime); trace-delta schedule (founders [12,16,19,25,28], "
           "destroy [14]) differs on both sets; perturbed prod text moves the r62 founder "
           "live 12->11; synthetic snapshot text yields its planted schedule; real corpus "
           "slices 2162->2163, 2165->2166, 2155->2156 yield exactly the planted founder, "
           "destroy and transfer rows" % (sdg, forb))

    # ---------------- G2: PlayLaw loop applies the law calendar ----------------
    exp_ev = expected_events(sched)
    exp_ser = expected_series(sched)
    exp_full = expected_full(sched)
    g2_bad = []
    for mode in pl.MODES:
        r30, r50 = runs[mode]["r30"], runs[mode]["r50"]
        got_ev = [(e["turn"], e["faction"], e["kind"], e["x"], e["y"])
                  for e in r30["events"]]
        got_full = sorted((e["turn"], e["faction"], e["kind"], e["x"], e["y"],
                           e.get("from")) for e in r30["events"])
        roster_ev = []
        for i, (b, a) in enumerate(zip(r30["rosters_before"], r30["rosters_after"])):
            for kind, fac, x, y, src in pl.roster_events(b, a):
                roster_ev.append((i, fac, kind, x, y, src))
        roster_ev = sorted(roster_ev)
        ok = (r30["series"] == pl.snap_nb(r30["snaps"]) == exp_ser == EXPECTED_SERIES
              and got_ev == exp_ev and got_full == roster_ev == exp_full
              and len(r30["rosters_before"]) == len(r30["rosters_after"]) == 30
              and len(r50["rosters_before"]) == len(r50["rosters_after"]) == 50
              and r30["series"][:30] == r50["series"][:30]
              and pl.snap_nb(r50["snaps"])[:30] == r30["series"]
              and r30["obs"] == r50["obs"][:30]
              and r30["calls"].get("found", 0) == 5
              and r30["calls"].get("destroy", 0) == 1
              and r30["calls"].get("transfer", 0) == 4
              and pl.first_nb_div(r30["series"], f30["nb"]) == pl.NB_DIV_TURN
              and r30["series"] != f30["nb"]
              and all(e.get("legal") for e in r30["events"] if e["kind"] == "found"))
        if not ok:
            g2_bad.append(mode)
    same_modes = (runs["new"]["r30"]["series"] == runs["sav"]["r30"]["series"]
                  and [(e["turn"], e["faction"], e["kind"], e["x"], e["y"])
                       for e in runs["new"]["r30"]["events"]]
                  == [(e["turn"], e["faction"], e["kind"], e["x"], e["y"])
                      for e in runs["sav"]["r30"]["events"]])
    R.say("")
    R.say("G2  series30 %s" % (runs["new"]["r30"]["series"],))
    R.say("    events %s" % (exp_ev,))
    R.say("    roster-diff events %s | first n_bases divergence vs forced30 %s | modes equal %s "
          "| calls %s"
          % (sorted(set(roster_ev)), pl.first_nb_div(runs["new"]["r30"]["series"], f30["nb"]),
             same_modes, runs["new"]["r30"]["calls"]))
    R.gate("G2 PlayLaw loop applies the derived calendar", not g2_bad and same_modes,
           "both modes: n_bases series == len(world.bases) == 18 + cumulative derived law "
           "events == pinned %s; applied events == independent roster-diff events observed "
           "from live w.bases BEFORE/AFTER each round (hooks.round_start/on_round) == "
           "derived schedule events (founders 12,16,19,25,29 legal, destroy 15, transfers "
           "5,13,16,23 with from-owner); calls found/destroy/transfer = 5/1/4; series "
           "first n_bases divergence vs forced30 at turn 15 (sim 19 vs golden 18); 30t obs "
           "== first 30 of 50t run; new==sav" % (EXPECTED_SERIES,))

    # ---------------- G3: m289 30/30 both modes intact via sim.play ----------------
    lit_ok = tuple(reg["literals"]) == pl.SCORE_LITERALS == (30, 30)
    reg_ok = (reg["new"]["score"] == 30 and reg["new"]["div"] is None
              and reg["sav"]["score"] == 30 and reg["sav"]["div"] is None
              and reg["new"]["nb"][:30] == reg["golden_nb"] == reg["sav"]["nb"][:30]
              and reg["new"]["digest"] == pl.PRIMARY_DIGESTS["new"]
              and reg["sav"]["digest"] == pl.PRIMARY_DIGESTS["sav"])
    no_score_writes = pl.write_primary_scores() == 0
    R.say("")
    R.say("G3  sim.play m289 new %s/%s sav %s/%s | literals %s == %s | digests new %s sav %s"
          % (reg["new"]["score"], reg["new"]["div"], reg["sav"]["score"], reg["sav"]["div"],
             tuple(reg["literals"]), pl.SCORE_LITERALS, reg["new"]["digest"],
             reg["sav"]["digest"]))
    R.gate("G3 m289 30/30 both modes via sim.play intact",
           lit_ok and reg_ok and no_score_writes,
           "sim.play re-measured in this accept: m289 exact SLICE SCORE 30/30 --new and "
           "--sav (divergence none), SCORE_NEW/SCORE_SAV literals == 30 read here, n_bases "
           "== GOLDEN_NB 30/30 both modes, trace digests pinned 60350ca38ad13e3d / "
           "dc80dd91bdec42ad; no SCORE_ literal assigned in the B118 modules")

    # ---------------- G4: honest score + first divergence + delta vs B94 ----------
    g4_bad = []
    ind = {}
    for mode in pl.MODES:
        r30, r50 = runs[mode]["r30"], runs[mode]["r50"]
        ind30 = indep_score(r30["obs"], f30["obs"])
        ind50 = indep_score(r50["obs"], f50["obs"])
        ind[mode] = (ind30, ind50)
        sc30, sc50 = scores[mode]["forced30"], scores[mode]["forced50"]
        ok = (sc30["score"] == pl.SCORE_FORCED30 == pl.SCORE_FORCED50 == sc50["score"]
              and sc30["div"] == pl.FIRST_DIV and sc50["div"] == pl.FIRST_DIV
              and (sc30["score"], sc30["div"]) == ind30 == (pl.SCORE_FORCED30, pl.FIRST_DIV)
              and (sc50["score"], sc50["div"]) == ind50 == (pl.SCORE_FORCED50, pl.FIRST_DIV)
              and sc30["score"] - pl.B94_SCORES["forced30"] == pl.DELTA_VS_B94["forced30"]
              and sc50["score"] - pl.B94_SCORES["forced50"] == pl.DELTA_VS_B94["forced50"])
        if not ok:
            g4_bad.append(mode)
    same_scores = scores["new"] == scores["sav"]
    R.say("")
    for mode in pl.MODES:
        R.say("G4  %s vs forced30 %d/30 (%s) | forced50 %d/50 (%s) | delta vs B94 (%d/%d) "
              "= %+d/%+d | indep %s/%s"
              % (mode, scores[mode]["forced30"]["score"], div_str(scores[mode]["forced30"]["div"]),
                 scores[mode]["forced50"]["score"], div_str(scores[mode]["forced50"]["div"]),
                 pl.B94_SCORES["forced30"], pl.B94_SCORES["forced50"],
                 scores[mode]["forced30"]["score"] - pl.B94_SCORES["forced30"],
                 scores[mode]["forced50"]["score"] - pl.B94_SCORES["forced50"],
                 ind[mode][0][0], ind[mode][1][0]))
    R.gate("G4 honest score vs forced30/50 + first divergence + delta vs B94",
           not g4_bad and same_scores,
           "both modes: honest SLICE SCORE vs forced30 = %d/30, vs forced50 = %d/50 "
           "(pinned literals); first divergence re-computed independently row-by-row from "
           "sim observables vs pinned forced trace rows (not sim.play.score) == the "
           "comparator result == pinned turn 10 (1-based; trace turn 9) units_ours sim 6 "
           "vs golden 7 for both traces; delta vs B94 (3/30, 3/50) is +6/30 and +6/50; "
           "--new and --sav scores identical; score-change (MU7) and FIRST_DIV-literal "
           "(MU13) mutants redden" % (pl.SCORE_FORCED30, pl.SCORE_FORCED50))

    # ---------------- G5: determinism x2 + artifact digest ----------------
    st_b = pl.build_all()
    b1, b2 = pl.canon(st["table"]), pl.canon(st_b["table"])
    dg, dg_b = st["digest"], st_b["digest"]
    g5 = (b1 == b2 and dg == dg_b == pl.sha16_text(b1) == pl.DIGEST_PIN == DIGEST_PIN
          and len(b1) == pl.BLOB_PIN == BLOB_PIN
          and st["table"].get("schema") == pl.SCHEMA
          and st["table"]["schedule"] == sched
          and st["table"]["regression"]["literals"] == [30, 30])
    R.say("")
    R.say("G5  determinism x2 digest %s [sha256(blob)[:16]] | len %d pin %s/%s"
          % (dg, len(b1), DIGEST_PIN, BLOB_PIN))
    R.gate("G5 determinism + smac-playlaw/1 digest", g5,
           "two independent builds give the identical canonical smac-playlaw/1 result-table "
           "digest %s == sha256(blob)[:16] == pin, %d B == pin (this digest is over the "
           "canonical result table, not over this evidence file); blob carries the "
           "schedule, both modes' start-roster sha + 30/50 series + events + digests, "
           "scores and m289 regression" % (dg, len(b1)))

    ng = sum(1 for _n, ok in R.gates if ok)
    nt = len(R.gates)
    R.say("")
    R.say("PASS B118: %d/%d gates  digest %s" % (ng, nt, dg)
          if ng == nt else "FAIL B118: %d/%d gates  digest %s" % (ng, nt, dg))
    if write:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return R, dg


def main(argv=None):
    ap = argparse.ArgumentParser(description="B118 sim.playlaw (slice P74)")
    ap.parse_args(argv)
    R, _dg = evaluate()
    return 0 if all(ok for _n, ok in R.gates) else 1


if __name__ == "__main__":
    sys.exit(main())

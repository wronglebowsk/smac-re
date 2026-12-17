"""sim.playai - rung B94 (slice P52): the B90 founding law wired into the play loop.

  python3 -u -m sim.playai            ->  PASS B94: <n>/<n> gates  digest <hex16>
  python3 -u -m sim.playai --new      ->  plays the law mode from the golden turn-0, prints scores
  python3 -u -m sim.playai --sav      ->  plays the law mode from m54b_clean.SAV, prints scores
  writes evidence/b94_playai.txt.  Zero box, /proc, gdb or game-binary load.

The law mode is the B44/B45 loop (`sim.ai.simulate`) with the recorded m289 expansion
stream replaced by `sim.playaicore.LawExpansion`: foundings are decided by the decoded
B90 hub predicate + 25-ring site chooser over the live loop's colony pods (no trace
n_bases column), scored with the B45 comparator against the forced-seed 30t traces
(trace_b82a/b) and the forced-seed 50t traces (trace_b88a/b).
"""
import argparse
import hashlib
import json
import os
import sys

from . import play as sop
from . import playaicore as pc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b94_playai.txt")
DIGEST_PIN = "08b19713d110adbf"
BLOB_BYTES_PIN = 2828
FIRST_DIV = {"turn": 4, "field": "n_bases", "sim": 20, "golden": 18}
LAW_EVENTS = [(3, 6, 24, 56, 0), (3, 6, 23, 55, 0), (4, 6, 12, 48, 0),
              (5, 6, 26, 52, 0), (5, 6, 25, 53, 0), (6, 6, 20, 48, 0)]
EXPECTED_SERIES_30 = [18, 18, 18, 20, 21, 23] + [24] * 24
LAW_KEYS = ("plan_load", "plan8_pred", "ring_loop", "ring_tables", "founder_call",
            "own_tile", "rand_mod3", "slot8", "score", "scan_420", "start_founder",
            "startup_tuple_ok", "hc_caps", "aa_ai_leg", "aa_crt", "aa_lcg", "aa_order")
STARTUP_PARSED = [[30, 6, 2, 3, 5], [60, 12, 3, 4, 6], [80, 16, 4, 5, 6]]


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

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


def report_mode(mode, turns=pc.TURNS50):
    r = pc.run_mode(mode, turns)
    print("%s mode (%d turns): law series %s" % (mode, turns, r["series"]))
    for key, path in (("forced30", pc.FORCED30), ("forced50", pc.FORCED50)):
        gold = pc.load_forced(path)
        n = min(turns, len(gold["obs"]))
        sc, dv = sop.score(r["obs"][:n], gold["obs"][:n], fields=sop.FIELDS)
        print("  vs %s: score %d/%d  first divergence %s" % (key, sc, n, div_str(dv)))
    return 0


def evaluate(out_path=EVID, write=True):
    R = Report()
    R.say("B94  sim.playai: B90 founding law wired into the play loop (law-decided foundings)")
    R.say("     from the golden turn-0 (B58 start image / m54b_clean), scored vs the forced-seed")
    R.say("     30t traces (b82a/b) and 50t traces (b88a/b); m289 golden and sim.play untouched.")
    R.say("UNMODELED: plan byte stood in for by design name Colony Pod; startup placement decoded")
    R.say("     but not run; no RNG; human slot = B66 model; no destroys in the law mode.")
    st = pc.build_all()
    pins, lt = st["pins"], st["lt"]
    f30, f30b, f50, f50b = st["f30"], st["f30b"], st["f50"], st["f50b"]
    runs, scores, reg = st["runs"], st["scores"], st["reg"]
    bad = [k for k in pc.PINS if pins.get(k) != pc.PINS[k]]

    # ---------------- G0: pins + trace structure + golden turn-0 start ----------------
    h30 = f30["hdr"]
    struct30 = (len(f30["obs"]) == 30 and [o["turn"] for o in f30["obs"]] == list(range(30))
                and [o["year"] for o in f30["obs"]] == list(range(2151, 2181))
                and f30["obs"] == f30b["obs"] and f30["nb"][0] == 18
                and h30["state"]["player"] == 3 and h30["state"]["n_bases"] == 18)
    struct50 = (len(f50["obs"]) == 50 and [o["turn"] for o in f50["obs"]] == list(range(50))
                and [o["year"] for o in f50["obs"]] == list(range(2151, 2201))
                and f50["obs"] == f50b["obs"] and f50["nb"][0] == 18
                and f50["hdr"]["state"]["player"] == 3)
    starts = {}
    for mode in pc.MODES:
        r30, r50 = runs[mode]["r30"], runs[mode]["r50"]
        snap_ok = (len(r30["snaps"]) == 30 and len(r50["snaps"]) == 50
                   and [s["turn"] for s in r30["snaps"]] == list(range(30))
                   and [s["year"] for s in r30["snaps"]] == list(range(2151, 2181))
                   and [s["year"] for s in r50["snaps"]] == list(range(2151, 2201)))
        starts[mode] = {"start_year": r30["start_year"], "start_nb": r30["start_nb"],
                        "start_own": r30["start_own"], "img_sha": r30["img_sha"],
                        "snap_ok": snap_ok, "r50_snap_ok": len(r50["snaps"]) == 50}
    start_ok = all(starts[m]["start_year"] == 2150 and starts[m]["start_nb"] == 18
                   and starts[m]["start_own"] == 3 and starts[m]["snap_ok"]
                   and starts[m]["r50_snap_ok"] for m in pc.MODES)
    img_ok = (runs["new"]["r30"]["img_sha"] == pc.PINS["sav"]
              and runs["sav"]["r30"]["img_sha"] is None)
    R.say("")
    R.say("G0  pins bad %s | forced30 rows %d nb0 %d years %d..%d | forced50 rows %d nb0 %d "
          "years %d..%d | start %s img_sha %s"
          % (bad, len(f30["obs"]), f30["nb"][0], f30["obs"][0]["year"], f30["obs"][-1]["year"],
             len(f50["obs"]), f50["nb"][0], f50["obs"][0]["year"], f50["obs"][-1]["year"],
             {m: (starts[m]["start_year"], starts[m]["start_nb"], starts[m]["start_own"])
              for m in pc.MODES}, runs["new"]["r30"]["img_sha"]))
    R.gate("G0 pins + trace structure + golden turn-0 start", not bad and struct30 and struct50
           and start_ok and img_ok,
           "8 input sha256[:16] pinned (forced30 A/B, forced50 A/B, m289, sav, shard14/15); "
           "forced30 30 rows years 2151..2180 nb0 18 traceB rows equal on all 4 fields; "
           "forced50 50 rows years 2151..2200 nb0 18 traceB rows equal on all 4 fields; both "
           "modes start year 2150 nb 18 player 3 (B58 start image sha == sav pin %s); snapshots "
           "30/50 turns" % pc.PINS["sav"])

    # ---------------- G1: decoded B90 law table ----------------
    false_keys = [k for k in LAW_KEYS if not lt.get(k)]
    pred_ok = (lt["predicate"] == {"8,0": True, "8,1": False, "2,0": False, "8,9": False}
               and lt["decision"] == {"8,0": ["found"], "8,1": ["continue"],
                                      "8,9": ["walk"], "2,0": ["non_colony"]})
    caps_ok = (lt["caps"] == [3, 4, 5] and lt["startup_parsed"] == STARTUP_PARSED
               and lt["b55_rng"] == [])
    ch = lt["chooser"]
    chooser_ok = ch["mism"] == [] and ch["diff"] is not None and ch["diff_ok"]
    R.say("")
    R.say("G1  law table false %s | b55 len %d rng %s | startup caps %s parsed %s | "
          "predicate %s | chooser sample %d mism %d diff %s ok %s"
          % (false_keys, lt["b55_len"], lt["b55_rng"], lt["caps"], lt["startup_parsed"],
             pred_ok, ch["sample"], len(ch["mism"]), ch["diff"], ch["diff_ok"]))
    R.gate("G1 decoded B90 law table", not false_keys and pred_ok and caps_ok and chooser_ok
           and lt["b55_len"] > 0 and lt["b59_len"] > 0 and lt["baa_len"] > 0,
           "FUN_0055f650 anchors (plan-byte load, (local_48==8), 0x19 ring loop, ring tables, "
           "founder call, own-tile) all true and scan_rng empty; FUN_0059ce10 _rand()%%3 tuple "
           "caps 3/4/5 == parsed %s; FUN_005aa030 AI leg CRT / human leg LCG order; executable "
           "predicate (8,0)->found, (8,1)->continue, (8,9)->walk, (2,0)->non_colony; chooser "
           "parity over %d samples with 0 mismatches (diff tile %s)"
           % (STARTUP_PARSED, ch["sample"], ch["diff"]))

    # ---------------- G2: law-computed founding schedule (anti-copy) ----------------
    g2_bad = []
    ev_rows = []
    for mode in pc.MODES:
        r30, r50 = runs[mode]["r30"], runs[mode]["r50"]
        series, snb = r30["series"], pc.snap_nb(r30["snaps"])
        evs = [(e["turn"], e["faction"], e["x"], e["y"], e["esi"]) for e in r30["events"]]
        ev_rows.append((mode, evs, series[:8]))
        cur = 18
        chain = True
        for e in r30["events"]:
            chain = chain and (e["count_before"] == cur) and e["predicate"] and e["legal"] \
                and e["esi"] == 0
            cur += 1
        ok = (series == snb == EXPECTED_SERIES_30 and evs == LAW_EVENTS and chain
              and series == [18 + sum(1 for e in r30["events"] if e["turn"] <= i)
                             for i in range(30)]
              and len(series) == 30 and series[-1] == cur == 24
              and r50["series"][:30] == series and pc.snap_nb(r50["snaps"])[:30] == snb
              and r30["calls"].get("chooser", 0) > 0
              and r30["calls"].get("predicate", 0) > 0
              and r30["calls"].get("decision", 0) > 0
              and pc.first_div(series, f30["nb"]) == FIRST_DIV
              and series != f30["nb"])
        if not ok:
            g2_bad.append(mode)
    R.say("")
    for mode, evs, head in ev_rows:
        R.say("G2  %s law series %s | events %s | calls %s"
              % (mode, head, evs, runs[mode]["r30"]["calls"]))
    R.say("    first divergence vs forced30 %s | anti-copy: the pinned divergence is the check "
          "(a fixture series == the trace is div none -> fails the pin)"
          % (pc.first_div(runs["new"]["r30"]["series"], f30["nb"]),))
    R.gate("G2 founding schedule computed by B90 law (anti-copy)", not g2_bad,
           "law n_bases series == snapshots' summed base counts == 18 + cumulative law found "
           "events for both modes, pinned %s; 6 law founds (faction 6, rounds 3,3,4,5,5,6, "
           "sites pinned, esi 0, predicate+legal true, count_before 18..23); decoded-law calls "
           "counter > 0 (chooser/predicate/decision); the series is NOT the forced trace "
           "series — pinned first divergence turn 4 (1-based; 0-based trace turn 3 = the "
           "round-3 founds) n_bases 20 vs 18; a fixture of the trace's n_bases column is the "
           "trace itself (div none) and cannot satisfy the pin (anti-copy mutant MU3)"
           % (EXPECTED_SERIES_30[:8],))

    # ---------------- G3: sim.play m289 30/30 both modes intact ----------------
    lit_ok = tuple(reg["literals"]) == pc.SCORE_LITERALS == (30, 30)
    reg_ok = (reg["new"]["score"] == 30 and reg["new"]["div"] is None
              and reg["sav"]["score"] == 30 and reg["sav"]["div"] is None
              and reg["new"]["nb"][:30] == reg["golden_nb"] == reg["sav"]["nb"][:30]
              and reg["new"]["digest"] == pc.PRIMARY_DIGESTS["new"]
              and reg["sav"]["digest"] == pc.PRIMARY_DIGESTS["sav"])
    no_score_writes = pc.write_primary_scores() == 0
    R.say("")
    R.say("G3  sim.play m289 new %s/%s sav %s/%s | literals %s == %s | digests new %s sav %s"
          % (reg["new"]["score"], reg["new"]["div"], reg["sav"]["score"], reg["sav"]["div"],
             tuple(reg["literals"]), pc.SCORE_LITERALS, reg["new"]["digest"], reg["sav"]["digest"]))
    R.gate("G3 m289 30/30 both modes via sim.play intact", lit_ok and reg_ok and no_score_writes,
           "sim.play re-measured in this accept: m289 exact SLICE SCORE 30/30 --new and --sav "
           "(divergence none), SCORE_NEW/SCORE_SAV literals == 30 read here, n_bases == "
           "GOLDEN_NB 30/30 both modes, trace digests pinned %s / %s; no SCORE_ literal "
           "assigned in the B94 modules"
           % (pc.PRIMARY_DIGESTS["new"], pc.PRIMARY_DIGESTS["sav"]))

    # ---------------- G4: scores vs forced30/forced50 with first divergence ----------------
    g4_bad = []
    for mode in pc.MODES:
        s = scores[mode]
        for key in ("forced30", "forced50", "m289"):
            want_sc = 3
            if not (s[key]["score"] == want_sc and s[key]["div"] == FIRST_DIV):
                g4_bad.append((mode, key, s[key]))
    obs_eq = all(runs[m]["r30"]["obs"] == runs["new"]["r30"]["obs"]
                 and runs[m]["r50"]["obs"] == runs["new"]["r50"]["obs"] for m in pc.MODES)
    obs_prefix = all(runs[m]["r30"]["obs"] == runs[m]["r50"]["obs"][:30] for m in pc.MODES)
    diff_ok = (all(runs[m]["r30"]["obs"][3]["n_bases"] == 20 and f30["nb"][3] == 18
                   for m in pc.MODES))
    R.say("")
    for mode in pc.MODES:
        s = scores[mode]
        R.say("G4  %s forced30 %d/%d %s | forced50 %d/%d %s | m289 %d %s"
              % (mode, s["forced30"]["score"], 30, div_str(s["forced30"]["div"]),
                 s["forced50"]["score"], 50, div_str(s["forced50"]["div"]),
                 s["m289"]["score"], div_str(s["m289"]["div"])))
    R.say("    new==sav observables %s | 30t obs == 50t obs[:30] %s" % (obs_eq, obs_prefix))
    R.gate("G4 scores vs forced30/forced50 with first divergence", not g4_bad and obs_eq
           and obs_prefix and diff_ok,
           "both modes: exact score vs forced30 = 3/30 and vs forced50 = 3/50, first divergence "
           "pinned turn 4 (1-based; 0-based trace turn 3) n_bases sim 20 vs golden 18 (reported, "
           "never ratcheted); law mode vs m289 golden also 3 with the same divergence; --new and "
           "--sav observables equal (start image == save); 30-turn obs == first 30 of the 50-turn "
           "run")

    # ---------------- G5: determinism + artifact digest ----------------
    st2 = pc.build_all()
    table = st["table"]
    blob = json.dumps(table, sort_keys=True, separators=(",", ":"), default=str)
    d_ok = (st["digest"] == st2["digest"] == pc.digest_of(table)[0]
            == hashlib.sha256(blob.encode()).hexdigest()[:16]
            and st["nbytes"] == st2["nbytes"] == len(blob))
    pin_ok = (st["digest"] == DIGEST_PIN and len(blob) == BLOB_BYTES_PIN)
    back = json.loads(blob)
    shape_ok = (back["schema"] == pc.SCHEMA and set(back["pins"]) == set(pc.PINS)
                and back["runs"]["new"]["series30"] == EXPECTED_SERIES_30
                and back["scores"]["new"]["forced30"]["score"] == 3
                and back["regression"]["new"]["score"] == 30)
    R.say("")
    R.say("G5  determinism x2 %s/%s digest %s == sha256 %s | len %d pin %s/%d shape %s"
          % (st["digest"], st2["digest"], st["digest"], pc.digest_of(table)[0], len(blob),
             DIGEST_PIN, BLOB_BYTES_PIN, shape_ok))
    R.gate("G5 determinism + smac-playai/1 digest", d_ok and pin_ok and shape_ok,
           "two independent builds give the same canonical smac-playai/1 blob digest %s == "
           "sha256(blob)[:16] == pin, %d B == pin; blob parses back with pinned schema, pins, "
           "law series and scores" % (st["digest"], len(blob)))

    ng = sum(1 for _n, ok in R.gates if ok)
    nt = len(R.gates)
    R.say("")
    R.say("%s B94: %d/%d gates  digest %s" % ("PASS" if ng == nt else "FAIL", ng, nt,
                                              st["digest"]))
    if write:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return R, st


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.playai")
    ap.add_argument("--new", action="store_true", help="law mode from the golden turn-0 new-game image")
    ap.add_argument("--sav", action="store_true", help="law mode from m54b_clean.SAV")
    ap.add_argument("--turns", type=int, default=pc.TURNS50)
    ap.add_argument("--out", default=EVID)
    args = ap.parse_args(argv)
    if args.new or args.sav:
        mode = "sav" if args.sav and not args.new else "new"
        return report_mode(mode, args.turns)
    R, _st = evaluate(out_path=args.out)
    return 0 if all(g for _n, g in R.gates) else 1


if __name__ == "__main__":
    sys.exit(main())

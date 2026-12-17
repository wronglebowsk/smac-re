"""sim.foundtime - rung B111 (slice P58): founding TIMING law from the P58-ANS
captured production state.

  python3 -u -m sim.foundtime  ->  PASS B111: <n>/<n> gates  digest <hex16>
  writes evidence/b111_foundtime.txt.  Zero box, /proc, gdb or game-binary load.

The law (sim/foundtimecore.py::timing_law) reads ONLY the 574 boundary
BASESNAP snapshots of the forced-seed capture and derives the complete
founding/destroy calendar (30 boundaries, years 2151..2180): a tile present at
boundary Y and absent at Y-1 is a founder at live turn Y-2151 (round Y-2101),
a missing tile is a destroy, a same-tile owner change is a transfer.

Anti-copy: the prediction never reads trace n_bases deltas and never reads the
p58_prod FOUND/FOUNDERS/founder-call rows; those are oracle checks only.
"""
import hashlib
import json
import os
import sys

from . import foundtimecore as fc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b111_foundtime.txt")
DIGEST_PIN = "123bf955e3225459"
BLOB_PIN = 1805

EXP_FOUNDERS = [
    # live, boundary, round, year, owner, xy, result
    (12, 2163, 62, 2162, 6, (20, 48), 18),
    (16, 2167, 66, 2166, 1, (48, 26), 18),
    (19, 2170, 69, 2169, 1, (43, 25), 19),
    (25, 2176, 75, 2175, 5, (27, 25), 20),
    (29, 2180, 79, 2179, 1, (46, 30), 21),
]
EXP_DESTROYS = [(15, 2166, 65, 2165, 5, (16, 4))]
EXP_TRANSFERS = [(5, 2156, (15, 11), 1, 2), (13, 2164, (20, 10), 1, 2),
                 (16, 2167, (12, 6), 5, 2), (23, 2174, (4, 4), 5, 2)]
EXP_SERIES = ([18] * 12 + [19, 19, 19, 18, 19, 19, 19] + [20] * 6
              + [21, 21, 21, 21, 22])
EXP_TRACE_DELTAS = [12, 14, 16, 19, 25, 28]
EXP_LIVE_FOUND_TURNS = [12, 16, 19, 25, 29]
EXP_LIVE_DESTROY_TURNS = [15]
FORBIDDEN = ("trace_b", "TRACE_", "FOUNDCALL", "FOUNDRES", "FOUNDERS",
             "founder", "gdb", "p58_prod", "jsonl")


class Report:
    def __init__(self):
        self.lines = []
        self.gates = []

    def say(self, s=""):
        self.lines.append(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.lines.append("%s   %s  %s\n" % ("ok" if ok else "FAIL", name, detail))


def build():
    ev = fc.parse_log(fc.GDB_A)
    evb = fc.parse_log(fc.GDB_B)
    snap = fc.snapshots(ev)
    rows = fc.snap_rows(snap)
    years = sorted(rows)
    law = fc.timing_law(rows, years)
    qs = fc.queue_events(ev)
    qc = fc.queue_calendar(qs)
    chn = fc.founder_chain(ev)
    prod = fc.parse_prod()
    ta, tb = fc.load_trace(fc.TRACE_A), fc.load_trace(fc.TRACE_B)
    adds = [e for e in law["events"] if e["kind"] == "add"]
    drops = [e for e in law["events"] if e["kind"] == "drop"]
    trans = [e for e in law["events"] if e["kind"] == "transfer"]
    tgt = fc.trace_target(ta[1:], law["series"])
    return {"ev": ev, "evb": evb, "snap": snap, "rows": rows, "years": years,
            "law": law, "qc": qc, "chn": chn, "prod": prod, "ta": ta, "tb": tb,
            "adds": adds, "drops": drops, "trans": trans, "tgt": tgt}


def artifact(st):
    law = st["law"]
    tam = [{"turn": r["turn"], "live": r["live"], "sign": r["sign"],
            "nb": r["nb"]} for r in st["tgt"]]
    return {
        "schema": "smac-foundtime/2",
        "pins": dict(fc.PINS),
        "snapshots": {"years": [st["years"][0], st["years"][-1]],
                      "boundaries": len(st["years"]),
                      "rows": sum(len(v) for v in st["snap"].values())},
        "queue": {"events": st["qc"]["events"], "chains": st["qc"]["chains"],
                  "item0": st["qc"]["item0_n"], "switches": st["qc"]["switch_n"],
                  "links": st["qc"]["links"], "links_bad": st["qc"]["links_bad"]},
        "chain": {"aipod": st["chn"]["aipod"], "podcall": st["chn"]["podcall"],
                  "foundcall": st["chn"]["foundcall"],
                  "foundres": st["chn"]["foundres"]},
        "law": {"founders": [{"live": e["live"], "boundary": e["boundary"],
                              "round": e["round"], "year": e["year"],
                              "owner": e["owner"], "xy": list(e["xy"]),
                              "result": e["result"]} for e in st["adds"]],
                "destroys": [{"live": e["live"], "boundary": e["boundary"],
                              "round": e["round"], "owner": e["owner"],
                              "xy": list(e["xy"])} for e in st["drops"]],
                "transfers": [{"live": e["live"], "boundary": e["boundary"],
                               "xy": list(e["xy"]), "owner": e["owner"]}
                              for e in st["trans"]],
                "series": list(law["series"])},
        "target": {"trace_rows": len(st["ta"]) - 1,
                   "raw_delta_turns": [r["turn"] for r in st["tgt"]],
                   "mapped": tam,
                   "live_founders": sorted(r["live"] for r in st["tgt"]
                                           if r["sign"] > 0),
                   "live_destroys": sorted(r["live"] for r in st["tgt"]
                                           if r["sign"] < 0)},
    }


def blob_of(art):
    return json.dumps(art, sort_keys=True, separators=(",", ":")).encode("utf-8")


def digest_of(art):
    return hashlib.sha256(blob_of(art)).hexdigest()[:16]


def evaluate(write=True):
    R = Report()
    st = build()
    years = st["years"]
    law = st["law"]
    R.say("B111 sim.foundtime: founding TIMING law from the P58-ANS captured production state")
    R.say("law: boundary base-presence diff -> founding/destroy calendar (live turn = boundary-2151)")
    R.say("")

    # G0 pins + capture shape
    pins = {k: fc.sha16({"p58_prod": fc.P58_PROD, "hook": fc.HOOK,
                         "gdb_a": fc.GDB_A, "gdb_b": fc.GDB_B,
                         "trace_b82a": fc.TRACE_A, "trace_b82b": fc.TRACE_B,
                         "shard_012.c": fc.SHARD12, "shard_013.c": fc.SHARD13,
                         "shard_014.c": fc.SHARD14, "shard_015.c": fc.SHARD15}[k])
            for k in fc.PINS}
    g0 = (pins == fc.PINS and len(st["snap"]) == 30
          and sum(len(v) for v in st["snap"].values()) == 574
          and years[0] == 2151 and years[-1] == 2180
          and st["qc"]["events"] == 216 and st["qc"]["item0_n"] == 21
          and st["chn"]["aipod"] == 149 and st["chn"]["podcall"] == 128
          and st["chn"]["foundcall"] == 5 and st["chn"]["foundres"] == 5
          and len(st["prod"]["cal"]) == 30 and len(st["prod"]["founders"]) == 5
          and st["prod"]["trans"] == {2163: 1, 2166: -1, 2167: 1, 2170: 1,
                                      2176: 1, 2180: 1}
          and st["prod"]["drops"] == [(2166, 16, 4, 5)])
    R.say("G0  pins %s | snapshots 574/30 | queue %d | chain %d/%d/%d/%d | prod cal %d"
          % (",".join("%s=%s" % (k.split()[0], v) for k, v in pins.items()),
             st["qc"]["events"], st["chn"]["aipod"], st["chn"]["podcall"],
             st["chn"]["foundcall"], st["chn"]["foundres"],
             len(st["prod"]["cal"])))
    R.gate("G0 pins + capture shape", g0,
           "p58_prod sha16 9e0f1a60694070c7 + hook/gdb/trace/shard pins match; 574 snapshots over 30 boundaries 2151..2180; QUEUE 216 (21 item0); AIPOD 149 PODCALL 128 FOUNDCALL 5 FOUNDRES 5; p58_prod calendar 30 years, 5 founder rows, transitions and destroy drop match")

    # G1 decoded law bytes
    lb = fc.law_bytes()
    f = lb["facts"]
    g1 = (all(f.values()) and lb["shards"] == 42 and lb["sites"] == 2
          and lb["site_list"] == ["shard_013.c:2170", "shard_014.c:13716"]
          and lb["cdf_call_lines"] == 1)
    R.say("G1  law bytes %s | sites %d cdf_calls %d shards %d"
          % (f, lb["sites"], lb["cdf_call_lines"], lb["shards"]))
    R.gate("G1 decoded founder-call law bytes", g1,
           "42 shards scanned; exactly 2 FUN_0055f650( call sites (excluding the definition): shard_013.c:2170 (FUN_0050d140) and shard_014.c:13716 (FUN_0056cdf0), the latter 1 line in the FUN_0056cdf0 body; FUN_0055f650 body anchors plan-load/plan==8/25-ring loop+ring tables/FUN_004cca50(param_1,0) after the plan-8 test/self-argmax own-tile/zero RNG refs")

    # G2 production calendar: QUEUE chains
    qc = st["qc"]
    prod = st["prod"]
    item0_prod = [(int(t[0]), int(t[1][1:]), int(t[2][1:]), (int(t[3]), int(t[4])),
                   int(t[5])) for t in prod["item0"]]
    item0_cap = [(e[0], e[1], e[2], e[3], e[4]) for e in qc["item0"]]
    cal_qe = sum(v["qe"] for v in prod["cal"].values())
    g2 = (qc["events"] == 216 and qc["item0_n"] == 21 and qc["switch_n"] == 14
          and qc["links_bad"] == 0 and len(item0_prod) == 21
          and sorted(item0_prod) == sorted(item0_cap)
          and cal_qe == 212
          and len(qc["item0_y2151"]) == 21)
    R.say("G2  queue events %d chains %d links %d bad %d item0 %d switches %d cal_qe %d"
          % (qc["events"], qc["chains"], qc["links"], qc["links_bad"],
             qc["item0_n"], qc["switch_n"], cal_qe))
    R.gate("G2 per-base per-turn QUEUE chains", g2,
           "216 QUEUE head_before->item events in %d (year,tile) chains, %d intra-year links all consistent (bad 0), 216-4=212 run events == p58_prod calendar queue_events sum; 21 Colony Pod (item 0) choices, 14 switches (item0 head_before != 0), 21 run choices; the capture item0 list equals the p58_prod ITEM0 summary"
           % (qc["chains"], qc["links"]))

    # G3 timing law calendar
    adds = [(e["live"], e["boundary"], e["round"], e["year"], e["owner"],
             e["xy"], e["result"]) for e in st["adds"]]
    drops = [(e["live"], e["boundary"], e["round"], e["year"], e["owner"],
              e["xy"]) for e in st["drops"]]
    trans = [(e["live"], e["boundary"], e["xy"], e["owner"][0], e["owner"][1])
             for e in st["trans"]]
    ser = law["series"]
    # cumulative cross-check over ALL 30 turns (complete, not a prefix)
    run = 18
    cum_ok = True
    for t in range(30):
        if t > 0:
            run += sum(1 for e in st["adds"] if e["live"] == t)
            run -= sum(1 for e in st["drops"] if e["live"] == t)
        if run != ser[t]:
            cum_ok = False
    chn_rows = [(r["r"], r["owner"], r["xy"], r["result"]) for r in st["chn"]["rows"]]
    law_rows = [(e["round"], e["owner"], e["xy"], e["result"]) for e in st["adds"]]
    g3 = (adds == EXP_FOUNDERS and drops == EXP_DESTROYS
          and trans == EXP_TRANSFERS and ser == EXP_SERIES and cum_ok
          and len(ser) == 30 and chn_rows == law_rows
          and all(r["aipod"] and r["podcall"] and r["order_ok"] and r["res_ok"]
                  and r["caller"] == "0x00563d8b" for r in st["chn"]["rows"]))
    R.say("G3  law founders %s" % [(e["live"], e["round"], e["owner"], e["xy"], e["result"]) for e in st["adds"]])
    R.say("    law destroys %s | transfers %s" % ([(e["live"], e["round"], e["owner"], e["xy"]) for e in st["drops"]], trans))
    R.say("    series %s" % ser)
    R.gate("G3 founding/destroy calendar law", g3,
           "timing_law over the 574 snapshots (30 boundaries, all 30 diffed, not a prefix) predicts 5 founders live 12,16,19,25,29 (rounds 62,66,69,75,79; years 2162,2166,2169,2175,2179; owners 6,1,1,5,1; tiles (20,48),(48,26),(43,25),(27,25),(46,30); results 18,18,19,20,21), 1 destroy live 15 (round 65, tile (16,4), owner 5), 4 owner transfers; n_bases series %s equals 18 + adds - drops at every one of the 30 live turns; founder rows equal the AIPOD->PODCALL->FOUNDCALL(0x563d8b)->FOUNDRES chain" % ser)

    # G4 trace target + live-label mapping
    ta, tb = st["ta"], st["tb"]
    rows_a = [int(r["state_after"]["n_bases"]) for r in ta[1:]]
    rows_b = [int(r["state_after"]["n_bases"]) for r in tb[1:]]
    yers = [int(r["year_after"]) for r in ta[1:]]
    tgt = st["tgt"]
    raw_turns = [r["turn"] for r in tgt]
    live_f = sorted(r["live"] for r in tgt if r["sign"] > 0)
    live_d = sorted(r["live"] for r in tgt if r["sign"] < 0)
    early = [(r["turn"], r["live"], r["state_after_year"]) for r in tgt
             if r["live"] != r["turn"]]
    g4 = (len(ta) - 1 == 30 and len(tb) - 1 == 30 and rows_a == rows_b
          and yers == [2151 + i for i in range(30)]
          and raw_turns == EXP_TRACE_DELTAS
          and live_f == EXP_LIVE_FOUND_TURNS and live_d == EXP_LIVE_DESTROY_TURNS
          and early == [(14, 15, 2165), (28, 29, 2179)]
          and [e["live"] for e in st["adds"]] == live_f
          and [e["live"] for e in st["drops"]] == live_d
          and len(live_f) == 5 and len(live_d) == 1)
    R.say("G4  trace deltas %s | early %s | live founders %s destroys %s"
          % (raw_turns, early, live_f, live_d))
    R.gate("G4 trace target complete over 30 live turns", g4,
           "trace_b82a/b 30 rows 2151..2180 with equal n_bases series; raw deltas [12,14,16,19,25,28]; live-label mapping (row matches L[t], early rows match L[t+1]) moves destroy turn 14->15 (state_after.year 2165 == event year) and founder turn 28->29 (state_after.year 2179 == event year) yielding live founders [12,16,19,25,29] and destroy [15] == the law's predicted sets, 0 missing / 0 extra over all 30 turns (last event live 29, not a prefix)")

    # G5 anti-copy
    import inspect
    src = inspect.getsource(fc.timing_law).lower()
    forb = [t for t in FORBIDDEN if t.lower() in src]
    rows_syn = {
        2151: [{"i": 0, "owner": 1, "xy": (1, 1)}],
        2152: [{"i": 0, "owner": 1, "xy": (1, 1)},
               {"i": 1, "owner": 2, "xy": (2, 2)}],
        2153: [{"i": 1, "owner": 2, "xy": (2, 2)}],
        2154: [{"i": 1, "owner": 2, "xy": (2, 2)},
               {"i": 2, "owner": 2, "xy": (3, 3)}],
    }
    lawsyn = fc.timing_law(rows_syn, sorted(rows_syn))
    syn_events = [(e["kind"], e["live"], e["xy"]) for e in lawsyn["events"]]
    syn_ok = (syn_events == [("add", 1, (2, 2)), ("drop", 2, (1, 1)),
                             ("add", 3, (3, 3))]
              and lawsyn["series"] == [1, 2, 1, 2])
    pert = {y: list(v) for y, v in st["rows"].items()}
    pert[2163] = [b for b in pert[2163] if b["xy"] != (20, 48)]
    lawp = fc.timing_law(pert, years)
    adds_p = [e for e in lawp["events"] if e["kind"] == "add"]
    reacts = (not any(e["live"] == 12 for e in adds_p)
              and any(e["live"] == 13 and e["xy"] == (20, 48) for e in adds_p))
    not_trace = sorted(set(live_f) | set(live_d)) != sorted(raw_turns)
    g5 = (not forb and syn_ok and reacts and not_trace
          and len(set(e["live"] for e in st["adds"])) == 5)
    R.say("G5  forbidden tokens %s | synthetic-rows law %s | perturbation reacts %s | live != raw deltas %s"
          % (forb, syn_ok, reacts, not_trace))
    R.gate("G5 anti-copy (predictor reads production state only)", g5,
           "timing_law source contains none of trace/FOUND*/founder/gdb/p58_prod tokens; a hand-built 4-boundary synthetic rows dict (no evidence at all) yields exactly the expected add/drop events and series [1,2,1,2]; removing base (20,48) from snapshot 2163 moves its founder from live 12 to live 13 so it derives from base-presence state; predicted live set [12,15,16,19,25,29] differs from the raw trace delta set [12,14,16,19,25,28]")

    # G6 determinism + digest
    art1 = artifact(st)
    st_b = build()
    art2 = artifact(st_b)
    b1, b2 = blob_of(art1), blob_of(art2)
    dg = hashlib.sha256(b1).hexdigest()[:16]
    g6 = (b1 == b2 and dg == hashlib.sha256(b2).hexdigest()[:16]
          and (DIGEST_PIN is None or dg == DIGEST_PIN)
          and (BLOB_PIN is None or len(b1) == BLOB_PIN))
    R.say("G6  determinism x2 digest %s [sha256(blob)[:16]] | len %d pin %s/%s"
          % (dg, len(b1), DIGEST_PIN, BLOB_PIN))
    R.gate("G6 determinism + smac-foundtime/2 digest", g6,
           "two independent parses/builds give the identical canonical smac-foundtime/2 blob digest %s == sha256(blob)[:16] == pin, %d B == pin" % (dg, len(b1)))

    ng = sum(1 for _n, ok in R.gates if ok)
    nt = len(R.gates)
    R.say("")
    R.say("PASS B111: %d/%d gates  digest %s" % (ng, nt, dg)
          if ng == nt else "FAIL B111: %d/%d gates  digest %s" % (ng, nt, dg))
    if write:
        with open(EVID, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return R, {"digest": dg, "len": len(b1), "artifact": art1}


def main(argv=None):
    R, st = evaluate(write=True)
    print("\n".join(R.lines))
    return 0 if all(ok for _n, ok in R.gates) else 1


if __name__ == "__main__":
    sys.exit(main())

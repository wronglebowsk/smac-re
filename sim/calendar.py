"""sim.calendar - rung B113 (slice P70): calendar model from the pinned P58-ANS text.

  python3 -u -m sim.calendar  ->  PASS B113: <n>/<n> gates  digest <hex16>
  writes evidence/b113_calendar.txt.  Zero box, /proc, gdb or game-binary load.

Parses evidence/p58_prod.txt (sha16 9e0f1a60694070c7) into per-boundary base
records, queue chains, the 5 founders and the r65 destroy; derives the live
turn<->year mapping and the live-label n_bases series; compares row-by-row
against the pinned forced-seed 30-turn traces evidence/trace_b82a.jsonl and
trace_b82b.jsonl, quantifying the trace misattribution at trace turns 14 and 28.
"""
import hashlib
import json
import os
import re
import sys

from . import calendarcore as cc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b113_calendar.txt")
PROD_PATH = os.path.join(ROOT, "evidence", "p58_prod.txt")
TRACE_A = os.path.join(ROOT, "evidence", "trace_b82a.jsonl")
TRACE_B = os.path.join(ROOT, "evidence", "trace_b82b.jsonl")

PROD_PIN = "9e0f1a60694070c7"
TRACE_A_PIN = "e4bf6767cc3168ec"
TRACE_B_PIN = "f31ddcfcd3f649be"
MAP_PIN = "51d086960e067434"
SERIES_PIN = "d301c514c4a1ab59"
DIGEST_PIN = "88f4713ae2b865af"
BLOB_BYTES_PIN = 3323

EXPECT_YEARS = list(range(2151, 2181))
EXPECT_COUNTS = [18] * 12 + [19, 19, 19] + [18] + [19, 19, 19] + [20] * 6 + [21] * 4 + [22]
EXPECT_FOUNDERS = [(2162, 62, 62, 6, 20, 48, 18),
                   (2166, 66, 61, 1, 48, 26, 18),
                   (2169, 69, 55, 1, 43, 25, 19),
                   (2175, 75, 75, 5, 27, 25, 20),
                   (2179, 79, 85, 1, 46, 30, 21)]
EXPECT_TRANS = {2163: 1, 2166: -1, 2167: 1, 2170: 1, 2176: 1, 2180: 1}
EXPECT_DROPS = [(2166, 16, 4, 5)]
EXPECT_TRANSFERS = [(2156, 15, 11, 1, 2), (2164, 20, 10, 1, 2),
                    (2167, 12, 6, 5, 2), (2174, 4, 4, 5, 2)]
EXPECT_FOUNDER_LIVE = [12, 16, 19, 25, 29]
EXPECT_DESTROY = {"kind": "destroy", "round": 65, "event_year": 2165,
                  "drop_boundary": 2166, "live_turn": 15,
                  "tile": [16, 4], "owner": 5}
EXPECT_MISMATCH = [[14, 2165, 18, 19], [28, 2179, 22, 21]]
EXPECT_TRACE_DELTAS = [12, 14, 16, 19, 25, 28]
EXPECT_LIVE_DELTAS = [12, 15, 16, 19, 25, 29]
EXPECT_EARLY = [[14, 2165, 18], [28, 2179, 22]]


def digest16(obj):
    return cc.sha16(cc.canon(obj))


def read_text(path):
    return open(path, "rb").read().decode("utf-8")


def load_policy_items():
    """Read sim/ai.py POLICY_ITEMS so the item-name check reads the policy table."""
    try:
        txt = read_text(os.path.join(ROOT, "sim", "ai.py"))
    except OSError:
        return None
    m = re.search(r"POLICY_ITEMS\s*=\s*\{([^}]*)\}", txt)
    if not m:
        return None
    out = {}
    for k, v in re.findall(r"(\d+)\s*:\s*(\"[^\"]*\"|'[^']*')", m.group(1)):
        out[int(k)] = v[1:-1]
    return out or None


def queue_events(parsed):
    """Flatten parsed chains into per-row event records."""
    out = []
    for b in parsed["blocks"]:
        for r in b["rows"]:
            for i, it in enumerate(r["chain"]):
                hb = r["head_before"] if i == 0 else r["chain"][i - 1]["item"]
                out.append({"year": b["year"], "base": r["base"],
                            "owner": r["owner"], "tile": r["tile"],
                            "head_before": hb, "item": it["item"],
                            "name": it["name"]})
    return out


def queue_stats(parsed):
    evs = queue_events(parsed)
    item0 = [e for e in evs if e["item"] == 0]
    pairs = sum(len(r["chain"]) - 1 for b in parsed["blocks"] for r in b["rows"])
    hist = {}
    for e in evs:
        hist[e["item"]] = hist.get(e["item"], 0) + 1
    return {"events": len(evs), "item0": len(item0),
            "item0_switch": sum(1 for e in item0 if e["head_before"] != 0),
            "item2": hist.get(2, 0), "hist": hist, "pairs": pairs}


def owner_history_ok(parsed, transfers, drops):
    """Listed (tile,owner) rows must never contradict the declared transitions."""
    by = {}
    for b in parsed["blocks"]:
        for r in b["rows"]:
            by.setdefault(tuple(r["tile"]), {})[b["year"]] = r["owner"]
    bad = []
    for tile, ym in sorted(by.items()):
        ys = sorted(ym)
        for y0, y1 in zip(ys, ys[1:]):
            o0, o1 = ym[y0], ym[y1]
            tf = [t for t in transfers if (t[1], t[2]) == tile and y0 <= t[0] < y1]
            if o0 == o1:
                if any(t[3] != o1 or t[4] != o1 for t in tf):
                    bad.append((tile, y0, o0, y1, o1, tf))
            elif len(tf) != 1 or (tf[0][3], tf[0][4]) != (o0, o1):
                bad.append((tile, y0, o0, y1, o1, tf))
    for dy, x, yy, o in drops:
        ym = by.get((x, yy), {})
        late = [y for y in ym if y >= dy]
        if late or (ym and ym[max(ym)] != o):
            bad.append(("drop", x, yy, o, dy, late))
    return bad


def build_artifact(prod_text, ta_text, tb_text):
    parsed = cc.parse_prod(prod_text)
    blocks = parsed["blocks"]
    footer = parsed["footer"]
    ev = cc.events(parsed)
    qs = queue_stats(parsed)
    series = cc.build_series(parsed)
    pure = [{"live_turn": s["live_turn"], "year": s["year"],
             "n_bases": s["n_bases"]} for s in series]
    mapping = cc.build_mapping(parsed)
    rows_a = cc.parse_trace(ta_text)
    rows_b = cc.parse_trace(tb_text)
    derived_by_year = {s["year"]: s["n_bases"] for s in pure}
    mismatches, early = [], []
    for t, r in enumerate(rows_a):
        d = derived_by_year.get(r["year_after"])
        if r["n_after"] != d:
            mismatches.append([t, r["year_after"], r["n_after"], d])
            if t + 1 < len(rows_a) and r["n_after"] == derived_by_year.get(rows_a[t + 1]["year_after"]):
                early.append([t, r["year_after"], r["n_after"]])
    trace_deltas = [r["turn"] for r in rows_a if r["n_after"] != r["n_before"]]
    live_deltas = [t for t in range(1, len(rows_a))
                   if derived_by_year.get(rows_a[t]["year_after"])
                   != derived_by_year.get(rows_a[t - 1]["year_after"])]
    counts = [b["bases"] for b in blocks]
    transitions = {y: counts[i] - counts[i - 1]
                   for i, y in enumerate([b["year"] for b in blocks])
                   if i and counts[i] != counts[i - 1]}
    return {
        "schema": cc.SCHEMA,
        "pins": {"prod": cc.sha16(prod_text.encode()),
                 "trace_a": cc.sha16(ta_text.encode()),
                 "trace_b": cc.sha16(tb_text.encode())},
        "boundaries": len(blocks),
        "boundary_years": [b["year"] for b in blocks],
        "base_count_sum": sum(counts),
        "listed_base_rows": sum(len(b["rows"]) for b in blocks),
        "n_bases_series": pure,
        "series_digest": digest16(pure),
        "mapping": mapping,
        "mapping_digest": digest16(mapping),
        "queue": {"run_events": qs["events"], "footer_total": sum(footer["item_counts"].values()),
                  "item0": qs["item0"], "item0_switch": qs["item0_switch"],
                  "item2_run": qs["item2"], "pairs": qs["pairs"]},
        "transitions": transitions,
        "owner_transfers": [list(t) for t in footer["owner_transfers"]],
        "drops": [list(t) for t in footer["drops"]],
        "founders": [[f["year"], f["round"], f["unit"], f["owner"],
                      f["tile"][0], f["tile"][1], f["result"]]
                     for f in parsed["founders"]],
        "destroy": ev["destroy"],
        "trace": {"rows": len(rows_a), "a_eq_b": rows_a == rows_b,
                  "matches": len(rows_a) - len(mismatches),
                  "mismatches": mismatches, "early": early,
                  "misattributed": len(early),
                  "trace_delta_turns": trace_deltas,
                  "derived_delta_turns": live_deltas},
    }


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def evaluate(out_path=EVID, write=True):
    R = Report()
    R.say("B113 sim.calendar: pinned P58-ANS calendar -> structured snapshots,"
          " queue chains, founders, r65 destroy; live-label n_bases series vs"
          " forced-seed 30t trace (evidence/p58_prod.txt pin %s)" % PROD_PIN)
    prod_text = read_text(PROD_PATH)
    ta_text = read_text(TRACE_A)
    tb_text = read_text(TRACE_B)
    parsed = cc.parse_prod(prod_text)
    footer = parsed["footer"]
    blocks = parsed["blocks"]
    qs = queue_stats(parsed)
    series = cc.build_series(parsed)
    pure = [{"live_turn": s["live_turn"], "year": s["year"],
             "n_bases": s["n_bases"]} for s in series]
    mapping = cc.build_mapping(parsed)
    rows_a = cc.parse_trace(ta_text)
    rows_b = cc.parse_trace(tb_text)

    # G0 pins + structure
    prod_sha = cc.sha16(prod_text.encode())
    ta_sha = cc.sha16(ta_text.encode())
    tb_sha = cc.sha16(tb_text.encode())
    years = [b["year"] for b in blocks]
    g0_ok = (prod_sha == PROD_PIN and ta_sha == TRACE_A_PIN and tb_sha == TRACE_B_PIN
             and not parsed["errors"] and years == EXPECT_YEARS
             and len(parsed["founders"]) == 5
             and footer.get("pass") == (6, 6, "5eca84b5e553b6ee")
             and sum(b["bases"] for b in blocks) == 574
             and sum(len(b["rows"]) for b in blocks) == 153
             and qs["events"] == 212 and bool(footer.get("item_counts")))
    R.say("G0  pins prod=%s trace_a=%s trace_b=%s | blocks=%d years=%d..%d | founders=%d"
          " | base_sum=%d listed_rows=%d run_events=%d | errors=%d | p58 gate %s"
          % (prod_sha, ta_sha, tb_sha, len(blocks), years[0], years[-1],
             len(parsed["founders"]), sum(b["bases"] for b in blocks),
             sum(len(b["rows"]) for b in blocks), qs["events"],
             len(parsed["errors"]), footer.get("pass")))
    R.gate("G0 pins + calendar text parse", g0_ok,
           "three sha16 pins match; 30 contiguous boundary blocks 2151..2180; 5 founder"
           " rows; 574 base-count sum; 153 listed base rows; 212 run queue events")

    # G1 boundaries
    counts = [b["bases"] for b in blocks]
    transitions = {y: counts[i] - counts[i - 1]
                   for i, y in enumerate(years) if i and counts[i] != counts[i - 1]}
    own_bad = owner_history_ok(parsed, footer["owner_transfers"], footer["drops"])
    g1_ok = (counts == EXPECT_COUNTS and transitions == EXPECT_TRANS
             and footer["transitions"] == EXPECT_TRANS
             and footer["drops"] == EXPECT_DROPS
             and footer["owner_transfers"] == EXPECT_TRANSFERS
             and not own_bad)
    R.say("")
    R.say("G1  boundary counts %s -> sum %d | transitions %s | drops %s | transfers %s"
          " | listed-owner contradictions %d"
          % (counts, sum(counts), transitions, footer["drops"],
             footer["owner_transfers"], len(own_bad)))
    R.gate("G1 boundary snapshots + transitions", g1_ok,
           "per-year bases=N series equals the expected 18..22 series; count transitions"
           " recomputed from headers equal the footer transitions; destroy drop and 4"
           " owner transfers parsed; every listed tile owner change agrees with them")

    # G2 queue chains
    hist_diff = {k: footer["item_counts"].get(k, 0) - qs["hist"].get(k, 0)
                 for k in set(footer["item_counts"]) | set(qs["hist"])}
    hist_diff = {k: v for k, v in hist_diff.items() if v}
    policy = load_policy_items()
    names_ok = policy is not None and all(
        (e["name"] == policy[e["item"]] if e["item"] in policy
         else e["name"] == "item#%d" % e["item"])
        for e in queue_events(parsed))
    per_year_ok = all(b["queue_events_decl"] == sum(len(r["chain"]) for r in b["rows"])
                      for b in blocks)
    g2_ok = (qs["events"] == 212 and per_year_ok and qs["item0"] == 21
             and qs["item0_switch"] == 14 and qs["item2"] == 17
             and sum(footer["item_counts"].values()) == 216
             and hist_diff == {2: 2, -3: 2}
             and all(qs["hist"].get(k, 0) <= footer["item_counts"].get(k, 0)
                     for k in qs["hist"])
             and qs["pairs"] == 59 and names_ok)
    R.say("")
    R.say("G2  run events %d (per-year decl ok %s) | item0 %d switch %d | item2 %d"
          " | footer total %d minus run = %s | intra-year continuations %d"
          " (events 212 - rows 153) | names_ok %s (sim/ai.py POLICY_ITEMS %s)"
          % (qs["events"], per_year_ok, qs["item0"], qs["item0_switch"], qs["item2"],
             sum(footer["item_counts"].values()), hist_diff, qs["pairs"], names_ok,
             policy))
    R.gate("G2 queue chains (212 run events)", g2_ok,
           "212 run events equal per-year header counts; 21 item0 Colony Pod choices,"
           " 14 switches (head_before != 0), 17 item2; footer 216 = run 212 + 4"
           " pre-boundary events (items 2 and -3, two each); 59 intra-year"
           " continuations (events - rows; chain tokens encode items only); item names"
           " match sim/ai.py POLICY_ITEMS (0 Colony Pod, 2 Scout Patrol)")

    # G3 founders + destroy
    f_tuples = [(f["year"], f["round"], f["unit"], f["owner"],
                 f["tile"][0], f["tile"][1], f["result"])
                for f in parsed["founders"]]
    next_ok = []
    for f in parsed["founders"]:
        nb = next((b for b in blocks if b["year"] == f["year"] + 1), None)
        hit = [r for r in (nb["rows"] if nb else [])
               if r["base"] == f["result"] and r["tile"] == f["tile"]
               and r["owner"] == f["owner"]]
        next_ok.append(bool(hit))
    annot_ok = []
    for f in parsed["founders"]:
        b = next((x for x in blocks if x["year"] == f["year"]), None)
        annot_ok.append(bool(b and b["found"] and b["found"]["result"] == f["result"]
                             and b["found"]["unit"] == f["unit"]
                             and b["found"]["owner"] == f["owner"]
                             and b["found"]["tile"] == f["tile"]))
    ev = cc.events(parsed)
    dest = ev["destroy"]
    dest_ok = (dest == EXPECT_DESTROY and dest["round"] == dest["event_year"] - 2100
               and dest["live_turn"] == dest["round"] - 50
               and dest["live_turn"] == dest["event_year"] - 2150)
    chain_ok = all(f["round"] == f["year"] - 2100 and f["aipod"] >= 1
                   and f["podcall"] >= 1 and f["caller"] == "0x00563d8b"
                   for f in parsed["founders"])
    g3_ok = (f_tuples == EXPECT_FOUNDERS and all(next_ok) and all(annot_ok)
             and chain_ok and dest_ok)
    R.say("")
    R.say("G3  founders %s | next-snapshot %d/%d | block FOUND annotation %d/%d"
          " | chain_ok %s | destroy %s" % (f_tuples, sum(next_ok), len(next_ok),
             sum(annot_ok), len(annot_ok), chain_ok, dest))
    R.gate("G3 founders (5) + r65 destroy", g3_ok,
           "5 founders (rounds 62,66,69,75,79 -> results 18,18,19,20,21); round==year-2100;"
           " AIPOD/PODCALL/FOUNDCALL 0x00563d8b chain; result == new base index/tile/owner"
           " in the next boundary block; destroy drop (2166,(16,4),owner 5) -> round 65,"
           " event year 2165, live turn 15")

    # G4 mapping + series digests
    map_dg = digest16(mapping)
    ser_dg = digest16(pure)
    m_ok = (map_dg == MAP_PIN
            and mapping["turns"] == [[k, 2150 + k] for k in range(1, 31)]
            and mapping["boundary_years"] == EXPECT_YEARS
            and mapping["founder_live_turns"] == EXPECT_FOUNDER_LIVE
            and mapping["destroy_live_turn"] == 15
            and all(e[2] == e[1] - 50 and e[2] == e[3] - 2150
                    for e in mapping["events"]))
    s_ok = (ser_dg == SERIES_PIN and len(pure) == 30
            and all(s["live_turn"] == i + 1 and s["year"] == 2150 + i + 1
                    and s["n_bases"] == c
                    for i, (s, c) in enumerate(zip(pure, EXPECT_COUNTS)))
            and [s["n_bases"] for s in pure] == [b["bases"] for b in blocks])
    g4_ok = m_ok and s_ok
    R.say("")
    R.say("G4  pin turn<->year mapping digest %s [derived sha16 of mapping json; pin %s]"
          % (map_dg, MAP_PIN))
    R.say("    mapping turns %d..%d | founder live turns %s | destroy live turn %s"
          % (mapping["turns"][0][0], mapping["turns"][-1][0],
             mapping["founder_live_turns"], mapping["destroy_live_turn"]))
    R.say("G4  derived live-label n_bases series digest %s [pin %s]"
          % (ser_dg, SERIES_PIN))
    R.say("    live turns %s" % [(s["live_turn"], s["year"], s["n_bases"]) for s in pure])
    R.gate("G4 pinned mapping + live-label n_bases series digests", g4_ok,
           "mapping digest == pin (30 turns k<->2150+k, founders at live turns"
           " 12,16,19,25,29, destroy 15; live_turn == round-50 == event_year-2150);"
           " series digest == pin (law-derived n_bases at boundary 2150+k equals the"
           " parsed header count for every turn)")

    # G5 trace comparison
    mismatches, early = [], []
    derived_by_year = {s["year"]: s["n_bases"] for s in pure}
    for t, r in enumerate(rows_a):
        d = derived_by_year.get(r["year_after"])
        if r["n_after"] != d:
            mismatches.append([t, r["year_after"], r["n_after"], d])
            if t + 1 < len(rows_a) and r["n_after"] == derived_by_year.get(rows_a[t + 1]["year_after"]):
                early.append([t, r["year_after"], r["n_after"]])
    trace_deltas = [r["turn"] for r in rows_a if r["n_after"] != r["n_before"]]
    live_deltas = [t for t in range(1, len(rows_a))
                   if derived_by_year.get(rows_a[t]["year_after"])
                   != derived_by_year.get(rows_a[t - 1]["year_after"])]
    shape_ok = (len(rows_a) == 30 and len(rows_b) == 30
                and [r["turn"] for r in rows_a] == list(range(30))
                and [r["year_after"] for r in rows_a] == EXPECT_YEARS
                and [r["year_before"] for r in rows_a] == [2150 + t for t in range(30)]
                and [r["n_after"] for r in rows_a] == [r["n_after"] for r in rows_b])
    g5_ok = (shape_ok and mismatches == EXPECT_MISMATCH
             and early == EXPECT_EARLY and len(mismatches) == 2
             and trace_deltas == EXPECT_TRACE_DELTAS
             and live_deltas == EXPECT_LIVE_DELTAS
             and len(rows_a) - len(mismatches) == 28)
    R.say("")
    R.say("G5  trace rows %d years %d..%d a==b %s | row-by-row matches %d/30"
          " | mismatches (turn,year,trace,derived) %s" % (len(rows_a),
             rows_a[0]["year_after"], rows_a[-1]["year_after"], rows_a == rows_b,
             len(rows_a) - len(mismatches), mismatches))
    R.say("    trace delta turns %s vs derived live delta turns %s"
          " | early rows (turn,year,trace) %s | misattributed %d"
          % (trace_deltas, live_deltas, early, len(early)))
    R.gate("G5 trace row-by-row n_bases + misattribution", g5_ok,
           "both pinned traces carry 30 rows years 2151..2180 with equal n_bases;"
           " 28/30 rows equal the live-label series; trace turns 14 (2165: 18 vs 19)"
           " and 28 (2179: 22 vs 21) carry the next turn's value one turn early ="
           " destroy r65 and founder r79; trace deltas [12,14,16,19,25,28] vs live"
           " [12,15,16,19,25,29]")

    # G6 determinism + artifact
    st = build_artifact(prod_text, ta_text, tb_text)
    st2 = build_artifact(prod_text, ta_text, tb_text)
    blob = cc.canon(st)
    dg = cc.sha16(blob)
    g6_ok = (digest16(st) == digest16(st2) and dg == DIGEST_PIN
             and len(blob) == BLOB_BYTES_PIN and st["schema"] == cc.SCHEMA)
    R.say("")
    R.say("G6  determinism x2 digest %s [sha256(blob)[:16]] | len %d pin %s/%d"
          " | schema %s" % (dg, len(blob), DIGEST_PIN, BLOB_BYTES_PIN, st["schema"]))
    R.gate("G6 determinism + smac-calendar/1 digest", g6_ok,
           "two independent builds give the identical canonical smac-calendar/1 digest"
           " %s; sha256(blob)[:16] == pin; %d B == pin" % (dg, len(blob)))

    ng = sum(1 for _n, ok in R.gates if ok)
    nt = len(R.gates)
    R.say("")
    R.say("%s B113: %d/%d gates  digest %s"
          % ("PASS" if ng == nt else "FAIL", ng, nt, dg))
    if write:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return R, st


def main(argv=None):
    R, _st = evaluate()
    return 0 if all(g for _n, g in R.gates) else 1


if __name__ == "__main__":
    sys.exit(main())

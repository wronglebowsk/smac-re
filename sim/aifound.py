"""sim.aifound - rung B90 (slice P48): the AI base-founding decision law.

  python3 -u -m sim.aifound  ->  PASS B90: <n>/<n> gates  digest <hex16>
  writes evidence/b90_aifound.txt.  Zero box, /proc, gdb or game-binary load.
"""
import hashlib
import json
import os
import sys

from . import aifoundcore as afc
from . import play as sop
from . import seedpincore as spc
from .aifoundcore import (LOG, PINS, SAV, SHARD14, SHARD15, STARTUP_TUPLES, TRACE_A,
                          TRACE_B, anchor_report, brute_chooser, chooser_probe, decision,
                          found_predicate, func_body, load_forced, m289_scan_fits, regression,
                          scan_rng, sha16, site_chooser, start_ledger, weighted_rng_leg)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b90_aifound.txt")
SCORE_LITERALS = (30, 30)
DIGEST_PIN = "ac9f2ef69a4b6e72"
BLOB_BYTES_PIN = 2240
TURNS = 30
EXPECTED_FOUND_ROUNDS = [12, 16, 19, 25, 28]
EXPECTED_DESTROY_ROUNDS = [14]


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def forced_replay(trace_nb, led):
    return afc.forced_replay(trace_nb, led)


def old_first_div(old_nb, gold_nb):
    """First index where the recorded-m289 fixture series != the forced trace."""
    for i in range(min(len(old_nb), len(gold_nb))):
        if old_nb[i] != gold_nb[i]:
            return i, {"turn": i + 1, "sim": old_nb[i], "golden": gold_nb[i]}
    return None, None


def digest_of(table):
    blob = json.dumps(table, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(blob.encode()).hexdigest()[:16], len(blob)


def build_all():
    pa, pb = sha16(TRACE_A), sha16(TRACE_B)
    pins = {"trace_a": pa, "trace_b": pb, "sav": sha16(SAV), "m289_log": sha16(LOG),
            "shard14": sha16(SHARD14), "shard15": sha16(SHARD15)}
    forced = load_forced(TRACE_A)
    forced_b = load_forced(TRACE_B)
    led = start_ledger(SAV)
    anchors = anchor_report()
    fits = m289_scan_fits(led)
    probe = chooser_probe(led)
    rep = forced_replay(forced["nb"], led)
    reg = regression()
    old = {}
    for m in ("new", "sav"):
        idx, d = old_first_div(reg[m]["nb"], forced["nb"])
        old[m] = {"idx": idx, "div": d}
    table = {
        "schema": "smac-aifound/1",
        "pins": pins,
        "forced_nb": forced["nb"],
        "forced_b_equal_nb": forced_b["nb"] == forced["nb"],
        "anchors": anchors,
        "scan": fits,
        "chooser_probe": probe,
        "replay": rep,
        "old": old,
        "regression": {"new": {"score": reg["new"]["score"], "div": reg["new"]["div"],
                               "digest": reg["new"]["digest"]},
                       "sav": {"score": reg["sav"]["score"], "div": reg["sav"]["div"],
                               "digest": reg["sav"]["digest"]},
                       "literals": list(reg["literals"]),
                       "golden_nb": reg["golden_nb"]},
        "score_literals": list(SCORE_LITERALS),
    }
    digest, nbytes = digest_of(table)
    return {"pins": pins, "forced": forced, "forced_b": forced_b, "led": led,
            "anchors": anchors, "fits": fits, "probe": probe, "rep": rep, "reg": reg,
            "old": old, "table": table, "digest": digest, "nbytes": nbytes}


def evaluate(out_path=EVID, write=True):
    R = Report()
    R.say("B90  sim.aifound: AI base-founding decision law (predicate + site chooser + RNG)")
    R.say("     decoded from ghidra_out shard_014.c (FUN_0055f650) / shard_015.c (FUN_0059ce10,")
    R.say("     FUN_005aa030); forced-seed trace evidence/trace_b82a.jsonl 30 turns.")
    R.say("UNMODELED: forced trace event TIMING from its recorded n_bases deltas; sites chosen")
    R.say("     by the decoded chooser; startup placement statically decoded, not run.")
    st = build_all()
    pins, forced, reg, rep, old = st["pins"], st["forced"], st["reg"], st["rep"], st["old"]
    p = st["anchors"]

    # ---------------- G0: pins ----------------
    bad = [k for k in PINS if pins.get(k) != PINS[k]]
    rows = forced["rows"]
    hdr_ok = (len(rows) == TURNS and [r["turn"] for r in rows] == list(range(TURNS))
              and [r["year_after"] for r in rows] == list(range(2151, 2181))
              and rows[0]["state_after"]["n_bases"] == 18
              and st["forced_b"]["nb"] == forced["nb"])
    led = st["led"]
    ledger_ok = (len(led["bases"]) == 18 and led["sv"].n_bases == 18
                 and led["human"] == 3 and len(set((b["x"], b["y"]) for b in led["bases"])) == 18)
    R.say("")
    R.say("G0  pins %s | trace_a %s trace_b %s sav %s shards %s/%s | rows %d years %d..%d start nb %d | "
          "m54b ledger %d bases human %d"
          % (bad, pins["trace_a"], pins["trace_b"], pins["sav"], pins["shard14"],
             pins["shard15"], len(rows), rows[0]["year_after"], rows[-1]["year_after"],
             rows[0]["state_after"]["n_bases"], len(led["bases"]), led["human"]))
    R.gate("G0 pins + forced trace structure", not bad and hdr_ok and ledger_ok,
           "6 input sha256[:16] pinned; trace A/B 30 rows, years 2151..2180, start n_bases 18, "
           "trace B n_bases series == trace A; m54b_clean ledger parses to 18 unique base tiles, "
           "human player 3")

    # ---------------- G1: decoded predicate/chooser bytes ----------------
    req = ("plan_load", "plan8_pred", "ring_loop", "ring_tables", "founder_call", "own_tile",
           "rand_mod3", "slot8", "score", "scan_420", "start_founder", "startup_tuples",
           "hc_caps", "aa_ai_leg", "aa_crt", "aa_lcg", "aa_order")
    false_keys = [k for k in req if not p.get(k)]
    g1_ok = (not false_keys and p["b55_rng"] == [] and p["startup_tuple_ok"]
             and tuple(tuple(x) for x in p["startup_parsed"]) == STARTUP_TUPLES
             and [t[3] for t in p["startup_parsed"]] == [3, 4, 5]
             and weighted_rng_leg(False) == "crt" and weighted_rng_leg(True) == "lcg"
             and p.get("aa_order")
             and scan_rng("body _rand( x") == ["_rand("]
             and scan_rng("body _rand (x)") == ["_rand ("]
             and scan_rng("FUN_00625af1(0,2)") == ["FUN_00625af1"]
             and scan_rng("clean body") == []
             and "uVar14 == 5 && (local_8 == 2)" in func_body(SHARD15, "FUN_0059ce10"))
    R.say("")
    R.say("G1  FUN_0055f650 len %d plan_load %s plan8 %s ring_loop %s tables %s founder %s own_tile %s rng_refs %s"
          % (p["b55_len"], p["plan_load"], p["plan8_pred"], p["ring_loop"], p["ring_tables"],
             p["founder_call"], p["own_tile"], p["b55_rng"]))
    R.say("    FUN_0059ce10 len %d _rand%%3 %s slot%%8 %s score %s loop420 %s founder %s parsed %s caps %s"
          % (p["b59_len"], p["rand_mod3"], p["slot8"], p["score"], p["scan_420"],
             p["start_founder"], p["startup_parsed"], p["hc_caps"]))
    R.say("    FUN_005aa030 len %d AI_leg(bit clear)->CRT %s/%s human_leg->LCG %s/%s order %s | false %s"
          % (p["baa_len"], p["aa_ai_leg"], p["aa_crt"], p["aa_lcg"],
             weighted_rng_leg(True), p["aa_order"], false_keys))
    R.gate("G1 decoded predicate/chooser bytes", g1_ok,
           "FUN_0055f650 has plan-byte load, case-8 predicate, 25-ring tables/loop, own-tile founder "
           "call and ZERO CRT/LCG refs (regex scanner, non-vacuous on spaced forms); FUN_0059ce10 "
           "bytes parse to tuples (0x1e,6,2,3,5)/(0x3c,c,3,4,6)/(0x50,10,4,5,6) with caps 3/4/5, "
           "%8 slot skip, score ((base+val)*0x20), 0x420 scan and founder call; FUN_005aa030 AI leg "
           "CRT before the else human leg LCG (order gated)")

    # ---------------- G2: executable predicate + site chooser ----------------
    fits, probe = st["fits"], st["probe"]
    pred_ok = (found_predicate(8, 0) and not found_predicate(8, 1)
               and not found_predicate(2, 0) and not found_predicate(8, 9)
               and decision(8, 0) == ("found",) and decision(8, 9) == ("walk",)
               and decision(8, 1) == ("continue",) and decision(2, 0) == ("non_colony",))
    g2_ok = (fits["hits"] == 7 and fits["total"] == 7 and fits["ungated_hits"] == 6
             and fits["ungated_misses"] == [(1, 27, 29)] and pred_ok
             and probe["mism"] == [] and probe["diff"] is not None
             and probe["diff_ok"])
    R.say("")
    R.say("G2  m289 scan self-argmax %d/%d ungated %d/7 (loses %s) | predicate tests %s | chooser parity "
          "(evolving occ) sample %d mism %d diff-tile %s ok %s"
          % (fits["hits"], fits["total"], fits["ungated_hits"], fits["ungated_misses"],
             pred_ok, probe["sample"], len(probe["mism"]), probe["diff"], probe["diff_ok"]))
    R.gate("G2 executable predicate + site chooser", g2_ok,
           "7/7 recorded m289 foundings self-argmax (own-tile esi==0) on the grown occupancy; owner-gate "
           "rival loses fac1(27,29) (6/7); predicate rejects non-colony case 2 and non-own esi; decoded "
           "chooser matches an independent brute argmax on %d tiles (base tiles at start occupancy + "
           "m289 sites on the grown occupancy + diff tile) AND differs from a first-better rival at %s"
           % (probe["sample"], probe["diff"]))
    # ---------------- G3: forced-seed n_bases series past turn 6 ----------------
    fnb = forced["nb"]
    ser_ok = (len(rep["series"]) == TURNS and rep["series"] == fnb
              and rep["series"][6:] == fnb[6:])
    rep_ok = (rep["found_rounds"] == EXPECTED_FOUND_ROUNDS
              and rep["destroy_rounds"] == EXPECTED_DESTROY_ROUNDS
              and rep["founds"] == 5 and rep["destroys"] == 1
              and rep["all_legal"] and rep["all_predicate"] and rep["complete"]
              and rep["end_bases"] == fnb[-1] == 22)
    old_ok = all(old[m]["idx"] == 6 and old[m]["div"] ==
                 {"turn": 7, "sim": 19, "golden": 18} for m in ("new", "sav"))
    probe_old = old_first_div([18, 18, 20, 19], [18, 18, 18, 18])
    old_probe_ok = probe_old == (2, {"turn": 3, "sim": 20, "golden": 18})
    R.say("")
    R.say("G3  forced nb %s" % fnb)
    R.say("    replay series %s | founds %s destroys %s legal %s predicate %s complete %s end %d"
          % (rep["series"], rep["found_rounds"], rep["destroy_rounds"], rep["all_legal"],
             rep["all_predicate"], rep["complete"], rep["end_bases"]))
    R.say("    old m289-fixture first divergence new %s sav %s | synthetic probe %s"
          % (old["new"], old["sav"], probe_old))
    R.gate("G3 forced-seed n_bases series past turn 6", ser_ok and rep_ok and old_ok
           and old_probe_ok,
           "decoded replay from the m54b_clean 18-base ledger follows forced trace n_bases 30/30 "
           "(turns 7..30 exact); founds at rounds 12,16,19,25,28 (5), destroy round 14 (1); every "
           "founding site passes the decoded predicate (case==8, esi==0 self-argmax) and legality via "
           "the decoded chooser (end 22); the old recorded-m289 fixture diverges at 1-based turn 7 "
           "n_bases 19 vs 18 (both modes), and the divergence probe bites")

    # ---------------- G4: sim.play m289 stays 30/30 both modes ----------------
    g4_ok = (tuple(reg["literals"]) == SCORE_LITERALS == (30, 30)
             and reg["new"]["score"] == 30 and reg["new"]["div"] is None
             and reg["sav"]["score"] == 30 and reg["sav"]["div"] is None
             and reg["new"]["nb"][:30] == reg["golden_nb"]
             and reg["sav"]["nb"][:30] == reg["golden_nb"])
    R.say("")
    R.say("G4  sim.play m289 scores new %s/%s sav %s/%s | literals %s == %s | golden_nb 30/30 %s"
          % (reg["new"]["score"], reg["new"]["div"], reg["sav"]["score"], reg["sav"]["div"],
             tuple(reg["literals"]), SCORE_LITERALS,
             reg["new"]["nb"][:30] == reg["golden_nb"] == reg["sav"]["nb"][:30]))
    R.say("    digests new %s sav %s" % (reg["new"]["digest"], reg["sav"]["digest"]))
    R.gate("G4 regression sim.play m289 30/30 both modes", g4_ok,
           "m289 exact SLICE SCORE 30/30 in --new and --sav (divergence none), SCORE_NEW/SCORE_SAV "
           "literals == 30 verified in this accept, n_bases == GOLDEN_NB 30/30 both modes")

    # ---------------- G5: determinism + artifact digest ----------------
    st2 = build_all()
    table = st["table"]
    blob = json.dumps(table, sort_keys=True, separators=(",", ":"), default=str)
    d_ok = (st["digest"] == st2["digest"] == digest_of(table)[0]
            == hashlib.sha256(blob.encode()).hexdigest()[:16]
            and st["nbytes"] == st2["nbytes"] == len(blob))
    pin_ok = (st["digest"] == DIGEST_PIN and len(blob) == BLOB_BYTES_PIN)
    R.say("")
    R.say("G5  determinism x2 %s/%s digest %s == sha256 %s | len %d pin %s/%d"
          % (st["digest"], st2["digest"], st["digest"], digest_of(table)[0], len(blob),
             DIGEST_PIN, BLOB_BYTES_PIN))
    R.gate("G5 determinism + smac-aifound/1 digest", d_ok and pin_ok,
           "two independent builds give the same canonical smac-aifound/1 blob digest %s == "
           "sha256(blob)[:16] == pin, %d B == pin" % (st["digest"], len(blob)))

    ng = sum(1 for _n, ok in R.gates if ok)
    nt = len(R.gates)
    R.say("")
    R.say("%s B90: %d/%d gates  digest %s" % ("PASS" if ng == nt else "FAIL", ng, nt,
                                              st["digest"]))
    if write:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return R, st


def main(argv=None):
    R, st = evaluate()
    ok = all(g for _n, g in R.gates)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

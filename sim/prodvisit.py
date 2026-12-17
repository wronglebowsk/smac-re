"""sim.prodvisit - rung B107 (slice P65): production-visit phase, statically decoded parts.

  python3 -u -m sim.prodvisit  ->  PASS B107: <n>/<n> gates  digest <hex16>
  writes evidence/b107_prodvisit.txt.  Zero box, /proc, gdb or game-binary load.

The model (sim/prodvisitcore.py) covers ONLY the B100-decoded statically known
parts of the production-visit phase: the within-turn visit order
(FUN_005208f0: FUN_00520540 -> FUN_00556690 -> FUN_005a1ad0), the visit call
chain FUN_004ef6d0 income add -> FUN_004e5ae0 -> FUN_004f6030/FUN_004e5560,
the pay gate, the founder plan caps 3/4/5 and the two FUN_0055f650 callers,
and emits a structured visit trace for synthetic bases.  The governor's item
choice (FUN_004f6030) and the founder-call capture are OUT OF SCOPE (P58-ANS/B111)
and are recorded UNMODELED.
"""
import hashlib
import json
import os
import sys

from . import prodvisitcore as pc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b107_prodvisit.txt")
DIGEST_PIN = "c58c2c752b8271fe"
BLOB_BYTES_PIN = 6403
EXPECT_PHASES = ["FUN_00520540", "FUN_00556690", "FUN_005a1ad0"]
EXPECT_ANCHOR_LINES = {k: v[4] for k, v in
                       {a[0]: a for a in pc.ANCHORS}.items()}
EXPECT_ORDER_TRUE = ("visit_before_strategy", "strategy_before_unit",
                     "production_loop_calls_visit", "visit_fn_calls_4ef6d0",
                     "c10_per_player_before_ai_turn",
                     "stage_per_player_before_ai_turn",
                     "ai_turn_calls_unit_order", "unit_loop_active_before_order")
EXPECT_CHAIN_TRUE = ("income_add", "income_guards", "governor_gate",
                     "governor_gate_full", "governor_call", "pay_loop",
                     "price_calls", "storage_gate", "colony_branch",
                     "5ae0_governor_then_store", "5ae0_calls_4f6030",
                     "5ae0_calls_4e5560", "head_store")
EXPECT_CASES = [
    {"id": "colony_affordable", "owner": 1, "is_human": False,
     "income_before": 40, "income_after": 47, "income_applied": True,
     "gov_uVar10": 0, "gov_A": True, "gov_B": True, "gov_called": True,
     "head_in": 8,
     "pay": [{"item": 8, "price": 25, "storage_before": 47,
              "storage_after": 22, "affordable": True, "colony_branch": True}],
     "colony_branch": True, "outcome": "complete_colony", "loop_iters": 1},
    {"id": "facility_unaffordable", "owner": 1, "is_human": False,
     "income_before": 10, "income_after": 13, "income_applied": True,
     "gov_uVar10": 0, "gov_A": True, "gov_B": True, "gov_called": True,
     "head_in": 70,
     "pay": [{"item": 70, "price": 24, "storage_before": 13,
              "storage_after": 13, "affordable": False, "colony_branch": False}],
     "colony_branch": False, "outcome": "abort_storage", "loop_iters": 1},
    {"id": "idle_no_queue", "owner": 1, "is_human": False,
     "income_before": 5, "income_after": 5, "income_applied": False,
     "gov_uVar10": 0, "gov_A": True, "gov_B": True, "gov_called": True,
     "head_in": pc.PAY_SENTINEL, "pay": [], "colony_branch": False,
     "outcome": "empty_queue", "loop_iters": 0},
    {"id": "human_gate_closed", "owner": 2, "is_human": True,
     "income_before": 20, "income_after": 24, "income_applied": True,
     "gov_uVar10": 1, "gov_A": False, "gov_B": False, "gov_called": False,
     "head_in": 70,
     "pay": [{"item": 70, "price": 24, "storage_before": 24,
              "storage_after": 0, "affordable": True, "colony_branch": False}],
     "colony_branch": False, "outcome": "complete", "loop_iters": 1},
    {"id": "income_flag_skip", "owner": 1, "is_human": False,
     "income_before": 30, "income_after": 30, "income_applied": False,
     "gov_uVar10": 0, "gov_A": True, "gov_B": True, "gov_called": True,
     "head_in": 70,
     "pay": [{"item": 70, "price": 20, "storage_before": 30,
              "storage_after": 10, "affordable": True, "colony_branch": False}],
     "colony_branch": False, "outcome": "complete", "loop_iters": 1},
]
EXPECT_COLONY_STEPS = ["income_add", "governor_gate", "governor_call",
                       "head_store", "pay", "colony_pod_branch"]


def trace_core(cases):
    keys = ("id", "owner", "is_human", "income_before", "income_after",
            "income_applied", "gov_uVar10", "gov_A", "gov_B", "gov_called",
            "head_in", "pay", "colony_branch", "outcome", "loop_iters")
    return [{k: c[k] for k in keys} for c in cases]


def digest_of(table):
    blob = json.dumps(table, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(blob.encode()).hexdigest()[:16], len(blob)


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
    R.say("B107 sim.prodvisit: production-visit phase - statically decoded parts only"
          " (order, call-chain shape, founder plan caps, FUN_0055f650 callers,"
          " synthetic visit trace)")
    R.say("OUT OF SCOPE: governor choice FUN_004f6030 (UNMODELED); founder-call capture"
          " (P58-ANS/B111)")
    st = pc.build_artifact()
    anchors = pc.anchor_report()
    pins_ok = st["pins"] == pc.PINS and all(
        st["pins"].get(k) == pc.PINS[k] for k in pc.SHA_TOKENS)
    anchor_ok = all(anchors[k]["ok"] for k in anchors)
    g0_ok = (pins_ok and st["shard_count"] == 42 and anchor_ok
             and {k: v["line"] for k, v in anchors.items()} == EXPECT_ANCHOR_LINES)
    R.say("")
    R.say("G0  pins %s | shards %d | anchors %d/%d | bad %s"
          % (st["pins"], st["shard_count"], sum(1 for v in anchors.values() if v["ok"]),
             len(anchors), [k for k, v in anchors.items() if not v["ok"]]))
    R.gate("G0 pins + function-anchor lines", g0_ok,
           "four shard sha16 pins match; 42 shards; all 17 decoded anchor lines equal"
           " their cited lines (20695,20707,20711,20715,20720,20722,14831,14832,14650,"
           "11659,11666,11668,11570,24182,13811,2663,2734")

    o = st["order"]
    g1_ok = (o["phase_order"] == EXPECT_PHASES
             and all(o.get(k) for k in EXPECT_ORDER_TRUE))
    R.say("")
    R.say("G1  phase_order %s | order %s" % (o["phase_order"],
          {k: o[k] for k in EXPECT_ORDER_TRUE}))
    R.gate("G1 within-turn visit order", g1_ok,
           "FUN_005208f0 runs FUN_00520540 then FUN_00556690 then FUN_005a1ad0;"
           " FUN_00520540 loops owned bases calling FUN_004f5a70 -> FUN_004ef6d0;"
           " FUN_00520c10/FUN_00521070 visit before AI turn; FUN_0056d0c0 calls"
           " FUN_0056cdf0; FUN_0050ef60 active before unit order")

    c = st["chain"]
    g2_ok = all(c.get(k) for k in EXPECT_CHAIN_TRUE)
    R.say("")
    R.say("G2  visit chain %s" % {k: c[k] for k in EXPECT_CHAIN_TRUE})
    R.gate("G2 production-visit call-chain shape", g2_ok,
           " FUN_004ef6d0: income add (+0x20 += +0x68) guarded, full governor-gate"
           " token set (uVar10 mask, flags1c/0x80000000, flags18 0x80000000/8,"
           " terrain clause) -> FUN_004e5ae0 -> FUN_004f6030 then FUN_004e5560 head"
           " store, pay loop while head != -0x26, price FUN_004e40a0*FUN_005ac950,"
           " storage gate, colony branch plan==8 && world_byte==1 && capacity>1")

    caps = pc.startup_caps()
    tuples = pc.parse_startup_tuples()
    caps_ok = (caps == pc.EXPECT_CAPS and tuples == pc.EXPECT_TUPLES
               and pc.startup_prelude_ok()
               and [pc.startup_cap(i) for i in (0, 1, 2, 3)] == [3, 4, 5, 3])
    R.say("")
    R.say("G3  startup caps %s | tuples %s | prelude_ok %s | cap_by_draw %s"
          % (caps, tuples, pc.startup_prelude_ok(),
             [pc.startup_cap(i) for i in (0, 1, 2, 3)]))
    R.gate("G3 founder plan caps 3/4/5", caps_ok,
           "FUN_0059ce10 _rand()%3 prelude parses to tuples (0x1e,6,2,3,5)/"
           "(0x3c,0xc,3,4,6)/(0x50,0x10,4,5,6), caps (3,4,5); startup_cap(draw)"
           " returns 3/4/5 for mod-3 draws")

    calls = [tuple(x) for x in pc.find_calls("FUN_0055f650")]
    plan8 = pc.colony_plan8_anchored()
    g4_ok = (calls == pc.EXPECT_CALLS_55 and plan8)
    R.say("")
    R.say("G4  FUN_0055f650 callers %s | plan8_anchored %s" % (calls, plan8))
    R.gate("G4 FUN_0055f650 callers (exactly two)", g4_ok,
           "all 42 shards scanned; exactly two direct call sites: shard_013.c:2170"
           " (FUN_0050d140) and shard_014.c:13716 (FUN_0056cdf0); colony plan-8"
           " predicate anchored in FUN_0055f650")

    tr = st["trace"]
    core = trace_core(tr["cases"])
    colony_steps = [s["op"] for s in tr["cases"][0]["steps"]]
    g5_ok = (tr["schema"] == "smac-prodvisit-trace/1"
             and tr["phase_order"] == EXPECT_PHASES
             and tr["executed_phase"] == "FUN_00520540"
             and core == EXPECT_CASES
             and colony_steps == EXPECT_COLONY_STEPS)
    R.say("")
    R.say("G5  trace cases %d | phase_order %s | colony steps %s"
          % (len(tr["cases"]), tr["phase_order"], colony_steps))
    for row in core:
        R.say("    %s: income %d->%d applied=%s gov=%s gate(uVar10=%d A=%s B=%s)"
              " pay=%d outcome=%s"
              % (row["id"], row["income_before"], row["income_after"],
                 row["income_applied"], row["gov_called"], row["gov_uVar10"],
                 row["gov_A"], row["gov_B"], len(row["pay"]), row["outcome"]))
    R.gate("G5 structured synthetic visit trace", g5_ok,
           "5 synthetic cases equal expected table (income applied/skipped, governor"
           " gate from flags/human bit, pay price gate + storage arithmetic, colony"
           " branch, outcomes) and phase_order == [visit, strategy, unit order]")

    scope_ok = (st["scope"] == {"governor_choice": "UNMODELED",
                                "founder_call_capture": "UNMODELED",
                                "p58_dependency": False})
    gov_ok = all(c["gov_choice"] is None and c["gov_status"] == "UNMODELED"
                 and c["head_source"] == "synthetic-input" for c in tr["cases"])
    steps_ok = True
    for c in tr["cases"]:
        for s in c["steps"]:
            if s.get("op") in ("governor_call",) and (
                    s.get("choice") is not None or s.get("status") != "UNMODELED"):
                steps_ok = False
            if s.get("op") == "head_store" and s.get("source") != "synthetic-input":
                steps_ok = False
            if "founder" in str(s.get("op", "")):
                steps_ok = False
    g7_ok = scope_ok and gov_ok and steps_ok
    R.say("")
    R.say("G7  scope %s | governor events UNMODELED %s | steps_ok %s"
          % (st["scope"], gov_ok, steps_ok))
    R.gate("G7 scope guard (governor choice / founder capture unmodeled)", g7_ok,
           "every governor event has choice None/status UNMODELED; no founder-call"
           " event claimed; head source synthetic-input; artifact scope governor_choice"
           "=UNMODELED, founder_call_capture=UNMODELED, p58_dependency=false")

    st2 = pc.build_artifact()
    blob = json.dumps(st, sort_keys=True, separators=(",", ":"), default=str)
    dg = hashlib.sha256(blob.encode()).hexdigest()[:16]
    g6_ok = (digest_of(st) == digest_of(st2)
             and dg == DIGEST_PIN and len(blob) == BLOB_BYTES_PIN)
    R.say("")
    R.say("G6  determinism x2 digest %s [sha256(blob)[:16]] | len %d pin %s/%d"
          % (dg, len(blob), DIGEST_PIN, BLOB_BYTES_PIN))
    R.gate("G6 determinism + smac-prodvisit/1 digest", g6_ok,
           "two independent builds give the identical canonical smac-prodvisit/1"
           " digest %s; sha256(blob)[:16] == pin; %d B == pin" % (dg, len(blob)))

    ng = sum(1 for _n, ok in R.gates if ok)
    nt = len(R.gates)
    R.say("")
    R.say("%s B107: %d/%d gates  digest %s"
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

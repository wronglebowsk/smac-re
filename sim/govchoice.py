"""sim.govchoice - rung B112 (slice P69): governor item-choice law probe (BLOCKED).

FUN_004f6030 @ 0x4f6030 (30,475 B, shard_012.c:24338-29064, called only from
FUN_004e5ae0; result stored to the queue head by FUN_004e5560 :14650) ranks the
production candidates and returns the chosen queue item.  This rung gates the
decoded scoring/choice terms from the function bytes, enumerates the FULL
216-event QUEUE corpus of evidence/p58_prod.txt (+ the 4 y=2150 lines of
evidence/p58_gdb_a.log), and attempts the per-event prediction from the captured
base snapshot fields (owner, pop, x, y, head_before, min).  The scoring reads
inputs the capture does not record (base buildings, faction tech/strategy/energy
tables, item/design/unit tables, player state DAT_008f0d60), so the verdict is
derived BLOCKED with one question; the reported 121/216 is the declared NULL
baseline (stay = head_before), NOT a law fit.

  python3 -u -m sim.govchoice  ->  PASS B112: <n>/<n> gates  digest <hex16>
                                   BLOCKED B112: <question>
  writes evidence/b112_govchoice.txt.  Zero box, /proc, gdb, binary load.
"""
import hashlib
import os
import sys

from . import govchoicecore as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b112_govchoice.txt")


class R:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say("%s %s  %s" % ("ok  " if ok else "FAIL", name, detail))


def _pins():
    paths = {"p58_prod.txt": C.PROD, "p58_gdb_a.log": C.GDB, "shard_012.c": C.SHARD}
    return {k: C.sha16(paths[k]) == v for k, v in C.PINS.items()}


def evaluate(write=True):
    Rr = R()
    art1, blob1, dg1, c, d = C.build()
    art2, blob2, dg2, _c2, _d2 = C.build()
    prod = c["prod"]

    # ---- G0 pins + function identity -------------------------------------
    pin_ok = _pins()
    pg = prod["pass_gates"] or (0, 0, "")
    pass_ok = (pg[0] == pg[1] and pg[0] > 0 and pg[2] == C.P58_PASS_PIN)
    g0 = (all(pin_ok.values()) and prod["pin_head"] and pass_ok and d["header_ok"]
          and d["end_ok"] and d["calls_ok"] and d["head_store_ok"] and d["index_ok"])
    Rr.say("B112 sim.govchoice: governor item-choice law probe (FUN_004f6030) - BLOCKED on missing inputs")
    Rr.say("pins %s | pass_p58 %s | header %s end %s calls %s head_store %s index %s"
           % (pin_ok, pass_ok, d["header_ok"], d["end_ok"], d["calls_ok"],
              d["head_store_ok"], d["index_ok"]))
    Rr.gate("G0 pins + function identity", g0,
            "pins %s; P58-ANS parsed PASS %r (ng==nt, digest pin); FUN_004f6030 @0x4f6030 size=30475 header/end; "
            "exactly %d call sites %r all inside FUN_004e5ae0; FUN_004e5560 head store :%d; "
            "index row" % (pin_ok, pg, len(d["calls"]), d["calls"], C.FUNC["head_store"]))
    Rr.say()

    # ---- G1 full 216-event corpus + core set ----------------------------
    heads_ok = prod["heads"] == (94, 118, 95, 121)
    g1 = (c["cal_years_ok"] and c["arrows_eq"] and c["n_cal"] == 212
          and c["n_y2150"] == 4 and c["n"] == 216 and c["hist_eq"] and c["cal_eq"]
          and c["keys_ok"] and c["joins"] == 212
          and c["baseline_stay"] == 121 and heads_ok
          and c["n_item0"] == 21 and c["n_switch"] == 14
          and len(c["item0_derived"]) == 21
          and sorted(c["item0_line"]) == sorted(c["item0_derived"])
          and c["events_item0_ok"]
          and c["core_baseline"] == 7 and c["policy_items_ok"])
    Rr.say("corpus n=%d calendar=%d y2150=%d years=%s..%s hist_eq=%s cal_eq=%s keys=%s joins=%d"
           % (c["n"], c["n_cal"], c["n_y2150"], prod["years"][0]["y"], prod["years"][-1]["y"],
              c["hist_eq"], c["cal_eq"], c["keys_ok"], c["joins"]))
    Rr.say("core item0=%d switches(hb!=0)=%d baseline_stay=%d/%d=%d heads=%r"
           % (c["n_item0"], c["n_switch"], c["baseline_stay"], c["n"], c["baseline_stay"],
              prod["heads"]))
    Rr.gate("G1 full 216-event QUEUE corpus + pinned core set", g1,
            "212 calendar events (y2151..2180, per-year arrows == printed queue_events) + 4 y=2150 "
            "(p58_gdb_a.log:51-54) = 216; item histogram == p58_prod.txt:198 (sum 216); calendar == "
            "non-2150 log multiset; 212/212 snapshot joins by (y,x,y); BASESNAP/QUEUE key sets exact; "
            "baseline stay 121/216 == HEADS :201; core item 0 (Colony Pod design id 0) = 21, "
            "switches (hb!=0) = 14; ITEM0 :199 21 tuples equal; item0 events set == calendar set; "
            "baseline core 7/21")
    Rr.say("ITEM0 core rows (y,b,owner,(x,y),hb): %r" % (c["item0_derived"],))
    Rr.say()

    # ---- G2 entry/base-state decode -------------------------------------
    g2 = (not d["fails"]["G2"]) and d["neg_param_count"] == 1
    Rr.gate("G2 entry + base-state decode anchors", g2,
            "param_1<0 => base = -1-param_1, mode local_c8=1 (1 occurrence); owner 0x95da14 stride "
            "0x130, x/y 0x95da10/0x95da12 stride 0x98, terrain 0x92ae14*0x2c, faction table 0x94eda8, "
            "site_score 0x94e5a8; %d anchors, fails %r"
            % (len(C.ANCHORS["G2"]), d["fails"]["G2"]))
    Rr.say()

    # ---- G3 item encoding loops -----------------------------------------
    enc_bad = [r[8] for r in art1["events"]
               if not ((r[8] >= 0 and r[8] < 512)
                       or (r[8] < 0 and 1 <= -r[8] <= C.FAC2_OFF + C.FAC2_BOUND - 1))]
    g3 = (not d["fails"]["G3"] and d.get("slot_values") == C.SLOT_VALUES
          and d["fac1"] == C.FAC1_BOUND and d["fac2_off"] == C.FAC2_OFF
          and d["fac2_bound"] == C.FAC2_BOUND and d["stride"] == C.DESIGN_STRIDE
          and not enc_bad)
    Rr.gate("G3 item encoding (unit design ids / negative facility records)", g3,
            "slots init %r; facility loop1 bound 0x%x store -local_1c; facility loop2 offset 0x%x "
            "bound 0x%x store -local_d4; unit design stride 0x%x priority (byte+2)*0x100 positive "
            "store; every corpus item within design 0..511 or facility -(1..%d) (bad %d); anchors "
            "%d fails %r" % (d.get("slot_values"), d["fac1"], d["fac2_off"], d["fac2_bound"],
                             d["stride"], C.FAC2_OFF + C.FAC2_BOUND - 1, len(enc_bad),
                             len(C.ANCHORS["G3"]), d["fails"]["G3"]))
    Rr.say()

    # ---- G4 scoring terms -----------------------------------------------
    g4 = (not d["fails"]["G4"] and d["formula"] == C.FORMULA and d["advisor_ok"]
          and d["dup_ok"])
    Rr.gate("G4 scoring/rank terms decoded from bytes", g4,
            "priority 0x100 + item-table columns 0x984d4c; tech switch bits 0x200/0x1000/0x400000/"
            "0x800000/0x80000 and mask check on DAT_008f0d60+0x1c; cost normalisation ((cost+c)*s)/c; "
            "duplicate bitmask 0x9c/4=39=0x27 + x2; formula 0x400/0x400/8/8 parsed %r; x3/4 bonus; "
            "x2 same-item penalty; advisor +100000; min-score tie rule; anchors %d fails %r"
            % (d["formula"], len(C.ANCHORS["G4"]), d["fails"]["G4"]))
    Rr.say()

    # ---- G5 fallback / outputs / no RNG ---------------------------------
    g5 = (not d["fails"]["G5"]) and d["rng_count"] == 0
    Rr.gate("G5 choice fallback, outputs, zero RNG", g5,
            "chosen<0 or unbuildable design-type -> cheapest unit design of type 1/2/3 (0x98adb2) "
            "with bit 4 (:29027-29055); return slot0 :29012; *param_2=:29016 *param_3=:29023 "
            "*param_4=local_124[0] :29059; RNG refs in 4,723-line body = %d; anchors %d fails %r"
            % (d["rng_count"], len(C.ANCHORS["G5"]), d["fails"]["G5"]))
    Rr.say()

    # ---- G6 input gap -> derived BLOCKED --------------------------------
    blocked = bool(d["missing_present"] and not d["missing_absent"]
                   and len(d["captured_present"]) == len(C.CAPTURED_ADDRS)
                   and c["keys_ok"] and art1["rates"]["law_evaluable"] == 0)
    g6 = (blocked and art1["verdict"] == "BLOCKED" and d["globals_count"] >= 150
          and d["missing_present"] == sorted(C.MISSING_REQUIRED)
          and c["keys_ok"])
    Rr.say("inputs: globals=%d captured_present=%s missing_present=%d missing_refs=%s"
           % (d["globals_count"], [hex(a) for a in d["captured_present"]],
              len(d["missing_present"]), {k: v for k, v in d["missing_refs"].items() if v}))
    Rr.gate("G6 input gap -> BLOCKED derived", g6,
            "163 distinct DAT globals read by FUN_004f6030; capture records exactly 6 base fields "
            "(0x95da10/12/14/16/50/60) and %d required scoring inputs are absent (buildings 0x95da9c, "
            "tech/attitude 0x94e7a8, strategy 0x927a68, faction records 0x94d828/0x94d650/0x94d434/"
            "0x94d448/0x94eda8/0x94e5a8, item/design/unit tables 0x984d4c/0x984d44/0x98adb2/0x933282, "
            "player state 0x8f0d60 x173, 0x94de84, 0x95daa4); evaluable events = 0 -> blocked=%s"
            % (len(d["missing_present"]), blocked))
    Rr.say()

    # ---- G7 per-event predictions + rates + determinism ------------------
    rows = art1["events"]
    law_preds = [r[9] for r in rows]
    base_ok = sum(r[11] for r in rows)
    det = (blob1 == blob2 and dg1 == dg2)
    sha_ok = hashlib.sha256(blob1).hexdigest()[:16] == dg1
    pin_ok2 = dg1 == C.DIGEST_PIN
    rts = art1["rates"]
    g7 = (det and sha_ok and pin_ok2 and art1["schema"] == "smac-govchoice/1"
          and len(rows) == 216 and all(p is None for p in law_preds)
          and base_ok == 121 and rts["law_denominator"] == 216
          and rts["baseline_denominator"] == 216 and rts["law_evaluable"] == 0
          and rts["law_match"] is None and rts["baseline_stay"] == 121
          and rts["core_item0"] == 21 and rts["core_switch"] == 14
          and rts["core_baseline"] == 7
          and rts["missing_fields"] and len(rts["missing_fields"]) == len(C.MISSING_REQUIRED)
          and all(r[10] == r[7] for r in rows))
    Rr.say("rates law=n/a (denominator %d, evaluable %d/%d, missing_fields %d) baseline_stay=%d/%d "
           "core_item0=%d core_switch=%d core_baseline=%d/%d"
           % (rts["law_denominator"], rts["law_evaluable"], rts["law_denominator"],
              len(rts["missing_fields"]), rts["baseline_stay"], rts["baseline_denominator"],
              rts["core_item0"], rts["core_switch"], rts["core_baseline"], rts["core_item0"]))
    Rr.say("artifact smac-govchoice/1 digest %s len %d x2 %s sha %s pin %s"
           % (dg1, len(blob1), det, sha_ok, pin_ok2))
    Rr.gate("G7 per-event predictions + match rates (xx/216) + determinism", g7,
            "216 rows: law predicted None (unevaluable: %d required inputs absent from capture keys), "
            "baseline predicted head_before; law match n/a 0/216 evaluable (denominator 216); "
            "baseline stay 121/216 (56.0%%), core item0 21 switches 14, core baseline 7/21; two builds "
            "identical digest %s == sha256(blob)[:16] == pin"
            % (len(rts["missing_fields"]), dg1))
    Rr.say()

    ng = sum(1 for _n, ok in Rr.gates if ok)
    nt = len(Rr.gates)
    verdict = "PASS" if ng == nt else "FAIL"
    Rr.say("%s B112: %d/%d gates  digest %s" % (verdict, ng, nt, dg1))
    Rr.say("BLOCKED B112: %s" % C.QUESTION)
    Rr.say()
    Rr.say("PER-EVENT PREDICTIONS (216 rows = 212 calendar + 4 y2150; pop from boundary snapshot, "
           "min live from QUEUE; law predicted None = missing inputs; baseline predicted head_before; "
           "match = predicted==item; denominators stated on every rate line)")
    Rr.say("  y base owner x y2 pop min hb item pred_law pred_base base_match")
    for r in rows:
        Rr.say("  %d %d %d %d %d %s %d %d %d %s %d %d"
               % (r[0], r[1], r[2], r[3], r[4], "-" if r[5] is None else str(r[5]),
                  r[6], r[7], r[8], "None" if r[9] is None else str(r[9]), r[10], r[11]))
    Rr.say()
    Rr.say("RATES: law=n/a (denominator 216, evaluable 0/216, 16 required inputs absent); "
           "baseline_stay=121/216 (56.0%, denominator 216); core_item0=21; core_switch=14; "
           "core_baseline=7/21")
    Rr.say("digest %s" % dg1)

    if write:
        with open(EVID, "w") as fh:
            fh.write("\n".join(Rr.lines) + "\n")
    return Rr, art1, dg1


def main():
    Rr, _art, _dg = evaluate(write=True)
    return 0 if all(g for _n, g in Rr.gates) else 1


if __name__ == "__main__":
    sys.exit(main())

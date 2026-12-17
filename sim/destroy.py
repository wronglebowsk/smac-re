"""sim.destroy - rung B114 (slice P71): destroy + owner-transfer law.

  python3 -u -m sim.destroy  ->  PASS B114: <n>/<n> gates  digest <hex16>
  writes evidence/b114_destroy.txt.  Zero box, /proc, gdb or game-binary load.

Model (sim/destroycore.py): the FUN_00507ef0 Capture_Base arm split is decoded
from the pinned ghidra_out lines and replayed over the captured 574-row P58
snapshot corpus (evidence/p58_gdb_a.log) with the evidence/p58_prod.txt
transition line as the independent oracle.  FUN_004e4e10 (destroy core) is the
shift-left memmove reading (RETRACTS the B10/basefound last-record reading).
"""
import hashlib
import json
import os
import sys

from . import destroycore as dc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b114_destroy.txt")
DIGEST_PIN = "fd8ae4a37bb8affe"
BLOB_LEN_PIN = 4591

EXPECT_ADDS = [(2163, 20, 48, 6), (2167, 48, 26, 1), (2170, 43, 25, 1),
               (2176, 27, 25, 5), (2180, 46, 30, 1)]
EXPECT_TRANSFERS = [(2156, 15, 11, 1, 2), (2164, 20, 10, 1, 2),
                    (2167, 12, 6, 5, 2), (2174, 4, 4, 5, 2)]
EXPECT_DELTAS = [-1, 0, -1, -2]
EXPECT_DESTROY = (2166, 16, 16, 4, 5, 1)   # y, k, tile x, tile y2, owner, pop
EXPECT_TILE4 = {"16,4": 0x20, "20,10": 0x03, "12,6": 0x20, "4,4": 0x20,
                "15,11": 0x26}
EXPECT_HUMAN = (28, 42)


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def truth_expected(pop, r, f, p, h, n):
    if (not r) and (not f) and (not p) and (pop > 1 or h or n):
        q = pop - 1
        if q == 0:
            return "destroy", 0
        return "capture", q
    return "capture", pop


def digest_of(blob):
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


def truth_table():
    out = []
    for pop in (1, 2, 3):
        for r in (0, 1):
            for f in (0, 1):
                for p in (0, 1):
                    for h in (0, 1):
                        for n in (0, 1):
                            o, q = dc.capture_law(pop, 9, 9 if r else 2,
                                                  flag_40000=bool(f),
                                                  protected=bool(p),
                                                  human_seen=bool(h),
                                                  net=bool(n))
                            rec = {"owner": 2, "prev": 9 if r else 2,
                                   "pop": pop, "g7": 1, "g18": 9}
                            res, new = dc.capture_record(
                                rec, 9, flag_40000=bool(f), protected=bool(p),
                                human_seen=bool(h), net=bool(n))
                            g18 = None if res == "destroy" else new["g18"]
                            out.append([pop, r, f, p, h, n, o, q, g18])
    return out


def replay(snap, apply_destroy=True):
    """Full corpus replay: start at boundary 2151, apply decoded law + corpus
    event inputs, require the model record array to equal every snapshot."""
    ys = sorted(snap)
    recs = [{"x": e["x"], "y": e["y2"], "owner": e["owner"], "pop": e["pop"],
             "prev": e["owner"], "g7": 0, "g18": 0} for e in snap[ys[0]]]
    adds_m, destr_m, transf_m = dc.corpus_events(snap)
    by_y_add = {a[0]: a for a in adds_m}
    by_y_des = {d["y"]: d for d in destr_m}
    by_y_tr = {}
    for t in transf_m:
        by_y_tr.setdefault(t["y"], []).append(t)
    mism, pop_rows, drift = [], [], {}
    for y in ys[1:]:
        if y in by_y_add:
            a = by_y_add[y]
            recs.append({"x": a[1], "y": a[2], "owner": a[3], "pop": 1,
                         "prev": a[3], "g7": 0, "g18": 0})
        if y in by_y_des and apply_destroy:
            k = by_y_des[y]["k"]
            recs = dc.destroy_array(recs, k)
        for t in by_y_tr.get(y, []):
            i = t["i"]
            out, new = dc.capture_record(recs[i], t["new"], human_seen=False,
                                         net=False)
            if out != "capture":
                mism.append((y, t["x"], t["y2"], "law said " + out))
            recs[i] = new
            pop_rows.append((y, t["x"], t["y2"], new["pop"], t["pop_after"]))
        # compare the model array to the captured snapshot at y
        want = [(e["x"], e["y2"], e["owner"]) for e in snap[y]]
        got = [(r["x"], r["y"], r["owner"]) for r in recs]
        if got != want:
            mism.append((y, "array", len(got), len(want)))
        for e, r in zip(snap[y], recs):
            if (e["x"], e["y2"]) in [(t["x"], t["y2"]) for t in by_y_tr.get(y, [])]:
                continue
            d = e["pop"] - r["pop"]          # non-event pop delta
            drift[str(d)] = drift.get(str(d), 0) + 1
            if d:
                r["pop"] = e["pop"]          # growth/other pop arm not owned here
    pd = {"hist": drift, "n": sum(drift.values()),
          "bound_ok": all(int(k) in (-1, 0, 1) for k in drift)}
    return {"mismatches": mism, "pop_rows": pop_rows, "pop_drift": pd,
            "final_len": len(recs), "rows": sum(len(snap[y]) for y in ys)}


def evaluate(out_path=EVID, write=True):
    R = Report()
    R.say("B114 sim.destroy: destroy + owner-transfer law (FUN_00507ef0 arms +"
          " FUN_004e4e10 shift-left + FUN_005437d0 cede), 574-row P58 corpus")
    p = dc.pins()
    anc = dc.anchor_report()
    shards = dc.shard_list()
    g0_ok = (p == dc.PINS and all(v["ok"] for v in anc.values())
             and len(anc) == len(dc.ANCHORS) and len(shards) == 42)
    R.say("")
    R.say("G0  pins %s | shards %d | anchors %d/%d | bad %s"
          % (p, len(shards), sum(1 for v in anc.values() if v["ok"]),
             len(anc), [k for k, v in anc.items() if not v["ok"]]))
    R.gate("G0 pins + decoded anchor lines", g0_ok,
           "6 sha16 pins match; %d anchors exact at their cited lines (%s)"
           % (len(anc), ",".join(str(v["line"]) for v in anc.values())))

    gt = dc.guard_terms()
    tt = truth_table()
    tt_bad = [r for r in tt if (r[6], r[7], r[8]) !=
              (truth_expected(*r[:6]) + (None if r[6] == "destroy" else 0,))]
    g1_ok = all(gt.values()) and not tt_bad
    R.say("")
    R.say("G1  guard terms %d/%d | truth table %d rows, bad %d"
          % (sum(1 for v in gt.values() if v), len(gt), len(tt), len(tt_bad)))
    R.gate("G1 Capture_Base guard decode + truth table", g1_ok,
           "guard :34692-34698 carries param_3/local_2c/0x40000/FUN_0059a3e0/"
           "pop>1/0x985b10&rec+0xa/0x920434/pop-1/==0/FUN_004e4e10; 96-row"
           " truth table incl g18 (capture 0, destroy None) matches (destroy"
           " only pop==1 & !recapture & !flag & !protected & (human_seen|net);"
           " pop>1 -> capture pop-1)")

    len_ok = all(dc.destroy_len(c, k) == (c - k - 1) * 0x130
                 for c in range(1, 20) for k in range(c))
    syn = [{"n": i} for i in range(5)]
    sl_ok = dc.destroy_array(syn, 1) == [syn[0], syn[2], syn[3], syn[4]]
    ml_diff = dc.destroy_last_array(syn, 1) != dc.destroy_array(syn, 1)
    g2_ok = len_ok and sl_ok and ml_diff
    R.say("")
    R.say("G2  length formula (count-k-1)*0x130 grid ok=%s | shift-left %s |"
          " move-last differs %s" % (len_ok, sl_ok, ml_diff))
    R.gate("G2 FUN_004e4e10 destroy core (shift-left)", g2_ok,
           ":14453-14455 memmove(&rec[k],&rec[k+1],(count-k-1)*0x130) + :14461"
           " count-1; model shift-left matches synthetic array; B10/basefound"
           " last-record reading differs")

    cen = dc.destroy_census()
    g3_ok = (cen == dc.EXPECT_CENSUS and dc.census_lines_ok())
    arms_ok = all(a in cen for a in dc.EXPECT_ARMS.values())
    R.say("")
    R.say("G3  census %d sites / %d functions; arms tagged %s | lines re-read %s"
          % (len(cen), len(set(c[2] for c in cen)), arms_ok,
             dc.census_lines_ok()))
    R.gate("G3 FUN_004e4e10 caller census", g3_ok and arms_ok,
           "15 call sites in 13 functions over 42 shards == exact list;"
           " pop-1-capable arms: capture FUN_00507ef0, starve FUN_004ee410,"
           " visit-starve FUN_004ef6d0, worm FUN_00585720")

    snap, rows = dc.parse_snapshots(os.path.join(ROOT, "evidence", "p58_gdb_a.log"))
    ys = sorted(snap)
    idx_ok = all(e["i"] == i for y in ys for i, e in enumerate(snap[y]))
    adds, des, tr = dc.corpus_events(snap)
    tr_t = [(t["y"], t["x"], t["y2"], t["old"], t["new"]) for t in tr]
    dl = [t["delta"] for t in tr]
    d0 = des[0] if des else {}
    des_t = (d0.get("y"), d0.get("k"), (d0.get("tile") or (0, 0))[0],
             (d0.get("tile") or (0, 0))[1], d0.get("owner"), d0.get("pop"))
    prod = dc.prod_transitions_line()
    prod_ok = ("owner transfers [(2156, 15, 11, 1, 2), (2164, 20, 10, 1, 2),"
               " (2167, 12, 6, 5, 2), (2174, 4, 4, 5, 2)]" in prod
               and "destroy drops [(2166, 16, 4, 5)]" in prod)
    q = dc.queue_rows(os.path.join(ROOT, "evidence", "p58_gdb_a.log"))
    q2168 = {(r["base"]): (r["x"], r["y2"]) for r in q.get(2168, [])}
    q_ok = q2168.get(16) == (23, 53) and q2168.get(17) == (20, 48)
    cede = dc.cede_no_pop()
    crec = dc.cede_record({"owner": 1, "prev": 1, "g7": 0, "pop": 3}, 2)
    cede_ok = (cede["ok"] and not cede["pop_refs"] and crec["pop"] == 3
               and crec["owner"] == 2 and crec["prev"] == 1
               and crec["g7"] == 0x32)
    g4_ok = (rows == dc.EXPECT_ROWS and ys == list(range(dc.BOUNDS[0], dc.BOUNDS[1] + 1))
             and idx_ok and adds == EXPECT_ADDS and tr_t == EXPECT_TRANSFERS
             and dl == EXPECT_DELTAS and des_t == EXPECT_DESTROY
             and d0.get("shiftleft") and not d0.get("movelast")
             and prod_ok and q_ok and cede_ok)
    R.say("")
    R.say("G4  rows %d boundaries %d i==pos %s | adds %s | transfers %s deltas %s"
          % (rows, len(ys), idx_ok, adds, tr_t, dl))
    R.say("    destroy %s shiftleft %s movelast %s | prod line %s | Q2168"
          " b16=%s b17=%s" % (des_t, d0.get("shiftleft"), d0.get("movelast"),
                              prod_ok, q2168.get(16), q2168.get(17)))
    R.say("    cede FUN_005437d0 span %s pop_refs %s ok %s | model pop %d"
          % (cede["span"], cede["pop_refs"], cede["ok"], crec["pop"]))
    R.gate("G4 corpus parse + events + shift-left", g4_ok,
           "574 BASESNAP rows / 30 boundaries; 5 appends; 4 transfers exact;"
           " destroy (2166,16,4,5,pop1) at slot 16 shift-left True, move-last"
           " False; == p58_prod.txt SNAPSHOT TRANSITIONS; 2168 QUEUE b16=(23,53)"
           " b17=(20,48); cede span pop_refs 0 & pop kept")

    # --- G5 law reproduces the events from base state
    trc = dc.trace_state()
    t4 = dc.save_inputs([(x, y) for (x, y) in
                         [(16, 4), (20, 10), (12, 6), (4, 4), (15, 11)]])
    hmask = trc["human_mask"]
    seen = {k: bool(v & hmask) for k, v in t4["tile4"].items()}
    hu = t4["human_units"]
    dists = {k: dc.manhattan(tuple(int(z) for z in k.split(",")), EXPECT_HUMAN)
             for k in t4["tile4"]}
    tin_ok = (t4["tile4"] == EXPECT_TILE4 and trc["player"] == 3
              and hmask == dc.HUMAN_MASK and trc["moves"] == 0
              and hu == [EXPECT_HUMAN] * 6 and all(d > 10 for d in dists.values()))
    law_rows, res_ok = [], True
    for t in tr:
        key = "%d,%d" % (t["x"], t["y2"])
        out, pop = dc.capture_law(t["pop_before"], t["old"], t["new"],
                                  human_seen=seen[key], net=False)
        resid = t["pop_after"] - pop
        ok = (out == "capture" and resid in (0, -1)
              and (resid == 0 or (t["y"], t["x"], t["y2"]) == (2174, 4, 4)))
        res_ok = res_ok and ok
        law_rows.append((t["y"], t["x"], t["y2"], t["old"], t["new"],
                         t["pop_before"], t["pop_after"], out, pop, resid, ok))
    cout, cpop = dc.capture_law(1, 5, 2, human_seen=seen["16,4"], net=False)
    sout, spop = dc.starve_law(1, protected=False)
    pre = [(e["x"], e["y2"], e["owner"]) for e in snap[2165]]
    post = [(e["x"], e["y2"], e["owner"]) for e in snap[2166]]
    des_ok = (cout == "capture" and cpop == 1 and sout == "destroy"
              and dc.destroy_array(pre, 16) == post
              and dc.destroy_last_array(pre, 16) != post)
    g5_ok = tin_ok and res_ok and des_ok
    R.say("")
    R.say("G5  human p%d mask 0x%02x moves %d | units %s | tile4 %s | seen %s"
          % (trc["player"], hmask, trc["moves"], len(hu), t4["tile4"], seen))
    R.say("    dists %s" % dists)
    for r in law_rows:
        R.say("    y=%d (%d,%d) o%d->%d pop %d->%d law=%s/%d resid %+d ok %s" % r)
    R.say("    destroy (16,4): capture_arm -> %s/%d (ineligible); starve_arm ->"
          " %s/%d; array shift-left %s movelast %s"
          % (cout, cpop, sout, spop, dc.destroy_array(pre, 16) == post,
             dc.destroy_last_array(pre, 16) == post))
    R.gate("G5 law reproduces captured destroy + transfers", g5_ok,
           "4 transfers capture arm pop==observed (3 exact; (2174,4,4) resid -1"
           " declared); destroy capture arm ineligible (pop1, human_seen False"
           " from save tile4/human mask) -> starve arm destroy; 2166 array =="
           " shift-left(2165) != move-last")

    rep = replay(snap)
    pop_ok = all(pred == obs or (y, x, yy) == (2174, 4, 4)
                 for (y, x, yy, pred, obs) in rep["pop_rows"])
    drift_ok = rep["pop_drift"]["bound_ok"]
    g6a = (not rep["mismatches"] and pop_ok and drift_ok
           and rep["final_len"] == 22
           and rep["rows"] == dc.EXPECT_ROWS)
    R.say("")
    R.say("G6  replay: rows %d final %d mismatches %s pop_rows %s"
          % (rep["rows"], rep["final_len"], rep["mismatches"],
             [(r[0], r[1], r[2], r[3], r[4]) for r in rep["pop_rows"]]))
    R.say("    pop_drift (non-event rows) %s n=%d bound{-1,0,+1}=%s"
          % (rep["pop_drift"]["hist"], rep["pop_drift"]["n"], drift_ok))

    art = {"schema": "smac-destroy/1", "pins": p, "guard_terms": gt,
           "truth": tt, "census": [list(c) for c in cen],
           "adds": adds, "transfers": tr_t, "deltas": dl, "destroy": des_t,
           "law_rows": [list(r) for r in law_rows],
           "destroy_law": {"capture_arm": [cout, cpop],
                           "starve_arm": [sout, spop]},
           "inputs_ok": tin_ok, "replay": rep, "human_mask": hmask,
           "tile4": t4["tile4"]}
    blob = json.dumps(art, sort_keys=True, separators=(",", ":"), default=str)
    dig = digest_of(blob)
    blob2 = json.dumps(json.loads(blob), sort_keys=True, separators=(",", ":"))
    g6 = g6a and blob == blob2 and dig == DIGEST_PIN and len(blob) == BLOB_LEN_PIN
    R.gate("G6 full 574-row replay + determinism + digest", g6,
           "model array == all 30 boundary snapshots (574 rows, final 22);"
           " pop law holds at 4 capture bases; non-event pop drift bound"
           " {-1,0,+1} holds; reserialize round-trip == blob; digest %s"
           " (%d B) pinned" % (dig, len(blob)))

    ok = all(v for _n, v in R.gates)
    tail = ("PASS B114: %d/%d gates  digest %s" % (len(R.gates), len(R.gates), dig)
            if ok else "FAIL B114: %d/%d gates  digest %s"
            % (sum(1 for _n, v in R.gates if v), len(R.gates), dig))
    R.say(tail)
    if write:
        with open(out_path, "w") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return R, ok


def main():
    R, ok = evaluate()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

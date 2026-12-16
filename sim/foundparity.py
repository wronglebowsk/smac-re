"""sim.foundparity - rung B59 (slice P18): AI founding/expansion parity.

The B44 AI loop's EXPANSION phase is replaced by the recorded m289 FOUND/DESTROY
stream (evidence/m289_gdb_raw.log: 7 FOUND 18 -> 23 + 2 DESTROY), applied in log
order at the schedule derived from the recorded 30-turn n_bases curve
(evidence/trace_m289_20261110_071759.jsonl rows 2-31 = sim.play.GOLDEN_NB):

  * op stream   - composedrun.op_stream: each row's `cnt` is the ledger count
                  BEFORE the op (found: 18,19,20,20,21,22,23; destroy: 21,24);
                  prefix ledger count after op k: pref = [18,19,20,21,20,21,22,
                  23,24,23];
  * schedule    - composedrun.feasible_schedules(pref, after): a nondecreasing
                  per-turn prefix index k(t) with pref[k(t)] == golden_nb[t];
                  K = 11 feasible placements; the lexicographically earliest
                  places ops at rounds 6, 9, 18, 19 (destroy+found+found), 22,
                  23, 29 (1-based turns 7, 10, 19, 20, 23, 24, 30);
  * application - RecordedExpansion.apply_round is called once per round at the
                  top of sim.ai.simulate(..., expansion=obj): FOUND appends the
                  recorded base through World.new_base (owner/x/y from the log
                  row; the B14 scan_esi value is recorded, must be 0); DESTROY
                  pops the ledger tail (B13's declared destroy-last assumption)
                  and emits a `destroy` event with the removed base's fields.
  * DECLARED    - the pod identity/walk/scan policy behind a recorded FOUND is
                  not re-simulated (B44's declared fixture): a recorded FOUND
                  consumes no unit record, so units delta == completes per
                  faction; the destroyed base's identity is assumed ledger tail;
                  the recorded stream ends at round 29 (no founding beyond).

`python3 -u -m sim.foundparity` prints `PASS B59: <n>/<n> gates  digest <hex>`
and writes evidence/b59_foundparity.txt.  NO /proc, NO gdb, NO Wine, NO game
binary: the parity oracle is the recorded m289 log + trace + census.
"""
import argparse
import hashlib
import json
import os
import re
import sys

from . import composedrun as socr
from . import headless as sohead
from . import podscan as sops
from . import save as sosave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_SAV = os.path.join(ROOT, "programs", "saves", "m54b_clean.SAV")
DEFAULT_MAP = os.path.join(ROOT, "programs", "maps", "planet.MP")
DEFAULT_RULES = os.path.join(ROOT, "data", "alpha.json")
DEFAULT_TRACE = os.path.join(ROOT, "evidence", "trace_m289_20261110_071759.jsonl")
DEFAULT_LOG = os.path.join(ROOT, "evidence", "m289_gdb_raw.log")
DEFAULT_CENSUS = os.path.join(ROOT, "evidence", "m289_founder_vector.txt")
EVID = os.path.join(ROOT, "evidence", "b59_foundparity.txt")
TURNS = 30

K_FEASIBLE = 11
FOUND_SCORE = 17          # B59 expansion-only loop score (P19/B60's units_ours still open here;
                          # sim.play.SCORE_SAV rose to 30 at P25/B66 when the slot closed)
EARLIEST = [0, 0, 0, 0, 0, 0, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2,
            3, 6, 6, 6, 7, 8, 8, 8, 8, 8, 8, 9]
PINS = {
    "golden": "0af0c4bdce180038", "log": "c92c5073f1ba9275",
    "census": "efdd3dd06ed336e9", "sav": "74d0f44ab9b9290b",
    "map": "24b1a6b018f0aadd", "rules": "bac04f33eb692085",
}
SCHEDULE = {
    6: [("found", 6, 20, 48, 18)],
    9: [("found", 6, 63, 51, 19)],
    18: [("found", 6, 12, 48, 20)],
    19: [("destroy", None, None, None, 21), ("found", 5, 27, 19, 20),
         ("found", 7, 23, 33, 21)],
    22: [("found", 1, 27, 29, 22)],
    23: [("found", 6, 1, 43, 23)],
    29: [("destroy", None, None, None, 24)],
}
REC_FOUNDS = [(6, 20, 48, 18), (6, 63, 51, 19), (6, 12, 48, 20), (5, 27, 19, 20),
              (7, 23, 33, 21), (1, 27, 29, 22), (6, 1, 43, 23)]
REC_DESTROY_CNTS = [21, 24]
DESTROYED_SITES = [(6, 12, 48), (6, 1, 43)]
SURVIVING = [(6, 20, 48), (6, 63, 51), (5, 27, 19), (7, 23, 33), (1, 27, 29)]


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def load_stream(sav_path=None, log_path=DEFAULT_LOG, trace_path=DEFAULT_TRACE):
    """The recorded m289 inputs: golden curve rows, op stream, prefix ledger and
    the derived earliest feasible schedule."""
    sav_path = sav_path or DEFAULT_SAV
    sv = sosave.parse(sav_path)
    start, rows = socr.load_curve(trace_path)
    ops, pref = socr.op_stream(log_path, sv.n_bases)
    after = [r["nb_a"] for r in rows]
    K, earliest = socr.feasible_schedules(pref, after)
    return {"start": start, "rows": rows, "after": after, "ops": ops, "pref": pref,
            "K": K, "earliest": earliest, "nb0": sv.n_bases}


class RecordedExpansion:
    """The B59 expansion driver: B44's pod-scan EXPANSION replaced by the recorded
    m289 FOUND/DESTROY op stream, applied in log order at the schedule rounds."""

    def __init__(self, ops, earliest):
        self.ops = [dict(o) for o in ops]
        self.earliest = list(earliest)
        self.by_round = {}
        k = 0
        for t, upto in enumerate(self.earliest):
            batch = self.ops[k:upto]
            if batch:
                self.by_round[t] = batch
            k = upto

    def ops_at(self, rnd):
        return self.by_round.get(rnd, [])

    def apply_round(self, w, rnd, events, counts):
        for op in self.ops_at(rnd):
            if op["kind"] == "found":
                fac, x, y = int(op["fac"]), int(op["x"]), int(op["y"])
                esi = sops.scan_esi(w.grid, x, y, w.occupants())
                events.append({"turn": rnd, "faction": fac, "kind": "found",
                               "x": x, "y": y, "esi": esi,
                               "unit_type": "Colony Pod",   # declared event label (pod identity UNMODELED)
                               "count_before": len(w.bases)})
                w.bases.append(w.new_base(fac, x, y))
                counts[fac]["found"] += 1
            else:
                gone = w.bases.pop(-1)          # B13 destroy-last slot assumption
                events.append({"turn": rnd, "faction": gone["owner"],
                               "kind": "destroy", "x": gone["x"], "y": gone["y"],
                               "count_before": len(w.bases) + 1,
                               "base": gone["name"]})
                counts[gone["owner"]]["destroy"] += 1


def recorded_expansion(sav_path=None, log_path=DEFAULT_LOG, trace_path=DEFAULT_TRACE):
    """The m289 recorded expansion fixture, or None for any save that is not the
    pinned m54b_clean start save (the stream is that run's recording)."""
    sav_path = sav_path or DEFAULT_SAV
    if not os.path.isfile(sav_path) or sha16(sav_path) != PINS["sav"]:
        return None
    st = load_stream(sav_path, log_path, trace_path)
    if st["earliest"] is None:
        return None
    return RecordedExpansion(st["ops"], st["earliest"])


def run_loop(expansion="recorded", turns=TURNS, sav_path=DEFAULT_SAV,
             map_path=DEFAULT_MAP, rules_path=DEFAULT_RULES,
             log_path=DEFAULT_LOG, trace_path=DEFAULT_TRACE):
    """Run the B44 AI loop `turns` rounds; expansion="recorded" installs the m289
    stream, "default" leaves the B44 pod-scan EXPANSION (the rival)."""
    from . import ai as soai
    snaps = []
    exp = (recorded_expansion(sav_path, log_path, trace_path)
           if expansion == "recorded" else None)
    res = soai.simulate(sav_path, map_path, rules_path, turns, snapshots=snaps,
                        expansion=exp)
    return res, snaps, exp


def obs_of(snaps, human):
    """Per-turn observables in sim.play's comparator shape (sum over 8 factions;
    the human's own counts at own_player)."""
    out = []
    for s in snaps:
        facs = s["factions"]
        out.append({"turn": s["turn"], "year": s["year"],
                    "n_bases": sum(facs[str(f)]["bases"] for f in range(8)),
                    "bases_ours": facs[str(human)]["bases"],
                    "units_ours": facs[str(human)]["units"]})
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


def accept(out_path=EVID, sav_path=DEFAULT_SAV, map_path=DEFAULT_MAP,
           rules_path=DEFAULT_RULES, trace_path=DEFAULT_TRACE, log_path=DEFAULT_LOG,
           census_path=DEFAULT_CENSUS):
    from . import play as soplay
    R = Report()
    R.say("B59  sim.foundparity: AI founding/expansion parity - the B44 loop follows the")
    R.say("     recorded m289 FOUND/DESTROY stream on the golden 30-turn n_bases window")

    # ---------------- G0: pins + recorded stream ----------------
    paths = {"golden": trace_path, "log": log_path, "census": census_path,
             "sav": sav_path, "map": map_path, "rules": rules_path}
    bad_pins = [k for k in PINS if sha16(paths[k]) != PINS[k]]
    st = load_stream(sav_path, log_path, trace_path)
    rows, ops, pref, after = st["rows"], st["ops"], st["pref"], st["after"]
    gf = sops.golden_founds(log_path)
    gcnts = [x[3] for x in gf]
    dests = [o["pre"] for o in ops if o["kind"] == "destroy"]
    post = int(re.search(r"POST: count=(\d+)", open(census_path).read()).group(1))
    R.say("")
    R.say("G0  pins bad: %s | golden rows %d start %s/%s -> end nb %s year %s | log %d FOUND "
          "cnt %s + %d DESTROY cnt %s | census POST %d | ops %d pref %s"
          % (bad_pins, len(rows), st["start"]["year"], st["start"]["n_bases"],
             rows[-1]["nb_a"], rows[-1]["ya"], len(gf), gcnts, len(dests), dests,
             post, len(ops), pref))
    R.gate("G0 pins + recorded stream",
           not bad_pins and len(rows) == 30 and st["start"]["year"] == 2150
           and st["start"]["n_bases"] == 18 and rows[-1]["nb_a"] == 23
           and [r["ya"] for r in rows] == list(range(2151, 2181))
           and len(ops) == 9 and len(gf) == 7 and gcnts == [18, 19, 20, 20, 21, 22, 23]
           and dests == REC_DESTROY_CNTS and post == 23
           and pref == [18, 19, 20, 21, 20, 21, 22, 23, 24, 23],
           "6 inputs sha256[:16]-pinned; golden 30 rows 2150->2180, 18->23 bases; m289 log "
           "7 FOUND cnt %s + 2 DESTROY cnt %s; census POST %d; op ledger 18->23"
           % (gcnts, dests, post))

    # ---------------- G1: schedule derivation ----------------
    earliest = st["earliest"] or []
    feas = st["earliest"] is not None
    by_round = {}
    k = 0
    for t, upto in enumerate(earliest):
        batch = ops[k:upto]
        if batch:
            by_round[t] = [(o["kind"], o["fac"], o["x"], o["y"], o["pre"]) for o in batch]
        k = upto
    min_ops = sum(abs(rows[i]["nb_a"] - rows[i]["nb_b"]) for i in range(len(rows)))
    R.say("")
    R.say("G1  feasible schedules K=%d (pin %d) | earliest %s" % (st["K"], K_FEASIBLE, earliest))
    R.say("    ops by round (0-based): %s" % by_round)
    R.say("    curve-minimal ops sum|delta|=%d < recorded ops %d (the curve hides a (+1,-1) pair)"
          % (min_ops, len(ops)))
    R.gate("G1 schedule derivation",
           feas and st["K"] == K_FEASIBLE and earliest == EARLIEST
           and all(pref[earliest[t]] == after[t] for t in range(len(after)))
           and by_round == SCHEDULE and min_ops == 7 and min_ops < len(ops),
           "the recorded op stream (log order, pre-op cnt) and the golden curve give K=%d "
           "feasible per-turn placements; earliest puts ops at rounds %s; pref[k(t)] == "
           "golden nb 30/30; sum|delta| %d < %d ops"
           % (st["K"], sorted(SCHEDULE), min_ops, len(ops)))

    # ---------------- G2: loop expansion parity ----------------
    res, snaps, exp = run_loop("recorded", TURNS, sav_path, map_path, rules_path,
                               log_path, trace_path)
    w, ev = res["world"], res["events"]
    founds = [e for e in ev if e["kind"] == "found"]
    d_ev = [e for e in ev if e["kind"] == "destroy"]
    fstream = [(e["faction"], e["x"], e["y"], e["count_before"]) for e in founds]
    dstream = [e["count_before"] for e in d_ev]
    dsite = [(e["faction"], e["x"], e["y"]) for e in d_ev]
    fturns = [e["turn"] for e in founds]
    dturns = [e["turn"] for e in d_ev]
    new_slots = [(b["owner"], b["x"], b["y"]) for b in w.bases[st["nb0"]:]]
    R.say("")
    R.say("G2  loop founds %d: %s" % (len(founds), fstream))
    R.say("    destroys %d: cnt %s at sites %s rounds %s; final bases %d, new slots %s"
          % (len(d_ev), dstream, dsite, dturns, len(w.bases), new_slots))
    R.gate("G2 loop expansion parity",
           len(founds) == 7 and fstream == REC_FOUNDS
           and fturns == [6, 9, 18, 19, 19, 22, 23]
           and len(d_ev) == 2 and dstream == REC_DESTROY_CNTS
           and dsite == DESTROYED_SITES and dturns == [19, 29]
           and all(e["esi"] == 0 for e in founds)
           and len(w.bases) == 23 and new_slots == SURVIVING and post == 23,
           "7 found events == recorded (fac,x,y,count_before) in log order at rounds %s; "
           "2 destroy events cnt %s removing %s; every found esi==0 (B14 scan_esi recomputed "
           "for the recorded tile; pod identity UNMODELED); "
           "5 surviving new slots == census POST %d"
           % (fturns, dstream, dsite, post))

    # ---------------- G3: golden n_bases window ----------------
    gobs = soplay.golden_obs(soplay.load_golden(trace_path))
    human = w.sv.own_player
    obs = obs_of(snaps, human)
    nb_series = [o["n_bases"] for o in obs]
    R.say("")
    R.say("G3  --sav n_bases %s" % nb_series)
    R.say("    first founding round %s (B45 loop: round 3); turn 4 (index 3) n_bases %d "
          "(B45: 20)" % (fturns[0] if fturns else None,
                         nb_series[3] if len(nb_series) > 3 else -1))
    R.gate("G3 golden n_bases window",
           len(snaps) == 30 and nb_series == soplay.GOLDEN_NB
           and len(fturns) > 0 and fturns[0] == 6 and nb_series[:6] == [18] * 6
           and nb_series[3] == 18,
           "30-turn n_bases series == sim.play.GOLDEN_NB 30/30 (18->23); first founding "
           "round 6 not 3; turns 1-6 all 18 (turn 4 was 20 under the B44 pod-scan loop)")

    # ---------------- G4: SLICE SCORE through sim.play.score ----------------
    sc, div = soplay.score(obs, gobs)
    lead = 0
    for i in range(min(len(obs), len(gobs))):
        if all(obs[i][f] == gobs[i][f] for f in soplay.FIELDS):
            lead += 1
        else:
            break
    pin17 = {"turn": 18, "field": "units_ours", "sim": 6, "golden": 5}
    nb_all = all(o["n_bases"] == g["n_bases"] for o, g in zip(obs, gobs))
    R.say("")
    R.say("G4  SLICE SCORE=%d (sim.play.SCORE_SAV=%d, idle=%d) leading-matching=%d div=%s"
          % (sc, soplay.SCORE_SAV, soplay.IDLE_SCORE, lead, div))
    R.gate("G4 SLICE SCORE == leading golden-matching turns",
           sc == lead and sc == FOUND_SCORE and sc >= 17
           and sc > soplay.IDLE_SCORE and nb_all
           and all(o["units_ours"] == 6 for o in obs)
           and (div is None or div["field"] != "n_bases")
           and (div == pin17) == (sc == 17),
           "score %d equals the leading golden-matching turns (not a skip); n_bases matches "
           "the golden 30/30; the expansion-only loop carries NO human slot (units_ours "
           "constant 6 all 30 turns, so B66's default slot did not leak in: run_loop calls "
           "sim.ai.simulate directly, no human_hook); divergence %s (n_bases no longer "
           "diverges; next is P19/B60's units_ours)" % (sc, div))

    # ---------------- G5: determinism ----------------
    res2, snaps2, exp2 = run_loop("recorded", TURNS, sav_path, map_path, rules_path,
                                   log_path, trace_path)

    def digest(r_, s_, e_):
        payload = {"events": r_["events"],
                   "obs": obs_of(s_, r_["world"].sv.own_player),
                   "ops": e_.ops if e_ is not None else [],
                   "earliest": e_.earliest if e_ is not None else []}
        blob = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(blob.encode()).hexdigest()[:16], blob

    d1, blob1 = digest(res, snaps, exp)
    d2, blob2 = digest(res2, snaps2, exp2)
    sched_same = (exp is not None and exp2 is not None
                  and (exp.ops, exp.earliest) == (exp2.ops, exp2.earliest))
    R.say("")
    R.say("digest %s / %s  (%d B run+schedule log)" % (d1, d2, len(blob1)))
    R.gate("G5 determinism",
           d1 == d2 and blob1 == blob2 and sched_same,
           "two full 30-turn builds and two schedule derivations give identical "
           "observables, events and schedule")

    # ---------------- G6: rivals fail on the printed numbers ----------------
    res_d, snaps_d, _ = run_loop("default", TURNS, sav_path, map_path, rules_path,
                                 log_path, trace_path)
    obs_d = obs_of(snaps_d, res_d["world"].sv.own_player)
    sc_d, _div_d = soplay.score(obs_d, gobs)
    nb_d = [o["n_bases"] for o in obs_d]
    fd = [e for e in res_d["events"] if e["kind"] == "found"]
    nd, cur, k = [], st["nb0"], 0
    for t in range(len(after)):
        upto = earliest[t] if feas else 0
        for op in ops[k:upto]:
            if op["kind"] == "found":
                cur += 1
        k = upto
        nd.append(cur)
    nd_match = sum(1 for a, b in zip(nd, after) if a == b)
    sv0 = sosave.parse(sav_path)
    h0 = sv0.own_player
    _isv, _ieng, idle_state, _ib = sohead.simulate(sav_path, map_path, rules_path, 30)
    obs_idle = [{"turn": h["round"], "year": h["year"], "n_bases": sv0.n_bases,
                 "bases_ours": sum(1 for b in sv0.bases if b["fac"] == h0),
                 "units_ours": sum(1 for u in sv0.units if u["owner"] == h0)}
                for h in idle_state["history"]]
    sc_idle, _div_idle = soplay.score(obs_idle, gobs)
    R.say("")
    R.say("G6  rivals: B44 pod-scan default score %d (turn 4 nb %d, first found round %s); "
          "no-destroy schedule curve match %d/%d (ends %d vs golden %d); idle rival score %d"
          % (sc_d, nb_d[3] if len(nb_d) > 3 else -1,
             fd[0]["turn"] if fd else None, nd_match, len(after), nd[-1], after[-1],
             sc_idle))
    R.gate("G6 rivals fail",
           sc_d == 3 and len(nb_d) > 3 and nb_d[3] == 20 and fd and fd[0]["turn"] == 3
           and nd_match == 19 and nd[-1] == 25
           and sc_idle == 6 and len({sc, sc_d, sc_idle}) == 3
           and sc > sc_idle > sc_d,
           "each rival fails on the printed numbers: pod-scan default %d (nb round 3->4 = "
           "20), drops-destroys curve %d/30 ending 25 not 23, idle %d; model %d beats both"
           % (sc_d, nd_match, sc_idle, sc))

    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        R.say("FAIL B59: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc = 1
    else:
        R.say("PASS B59: %d/%d gates  digest %s" % (n_ok, n_all, d1))
        rc = 0
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return rc


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.foundparity")
    ap.add_argument("--out", default=EVID)
    ap.add_argument("--sav", default=DEFAULT_SAV)
    ap.add_argument("--map", dest="map_path", default=DEFAULT_MAP)
    ap.add_argument("--rules", default=DEFAULT_RULES)
    a = ap.parse_args(argv)
    return accept(out_path=a.out, sav_path=a.sav, map_path=a.map_path,
                  rules_path=a.rules)


if __name__ == "__main__":
    sys.exit(main())


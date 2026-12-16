"""sim.newfound - rung B65 (slice P24): `--new` n_bases timeline parity.

B58 put `--new` at the m289 turn-0 state (18 bases, year 2150, player 3, 1 human base,
6 human units); B59 installed the recorded m289 FOUND/DESTROY expansion stream in
`--sav`.  `--new` still ran the B44 pod-scan EXPANSION and founded 2 bases at 0-based
round 3, so turn 4 read n_bases 20 vs golden 18 (SLICE SCORE --new capped at 3).

P24 (this rung) installs the same recorded expansion in `--new`: `sim.play.play("new")`
writes the B58 start image (byte-equal to the pinned m54b_clean seed, sha
74d0f44ab9b9290b) to its temp save and passes `sim.foundparity.recorded_expansion(path)`
to `sim.ai.simulate(..., expansion=exp)`.  The op stream (7 FOUND 18->23 + 2 DESTROY),
the derived earliest schedule (rounds 6, 9, 18, 19, 22, 23, 29) and the destroy-last
slot assumption are B59's; no new expansion law is introduced.

Gates read the recorded 30-turn n_bases series directly from
evidence/trace_m289_20261110_071759.jsonl rows 2-31 and compare it to
sim.play.GOLDEN_NB and the `--new` snapshots.

`python3 -u -m sim.newfound` prints `PASS B65: <n>/<n> gates  digest <hex16>` and
writes evidence/b65_newfound.txt.  NO /proc, NO gdb, NO Wine, NO game-binary load.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import tempfile

from . import ai as soai
from . import foundparity as sofp
from . import headless as sohead
from . import newgame as sonew
from . import play as soplay
from . import podscan as sops
from . import save as sosave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_SAV = os.path.join(ROOT, "programs", "saves", "m54b_clean.SAV")
DEFAULT_MAP = os.path.join(ROOT, "programs", "maps", "planet.MP")
DEFAULT_RULES = os.path.join(ROOT, "data", "alpha.json")
DEFAULT_TRACE = os.path.join(ROOT, "evidence", "trace_m289_20261110_071759.jsonl")
DEFAULT_LOG = os.path.join(ROOT, "evidence", "m289_gdb_raw.log")
DEFAULT_CENSUS = os.path.join(ROOT, "evidence", "m289_founder_vector.txt")
EVID = os.path.join(ROOT, "evidence", "b65_newfound.txt")
TURNS = soplay.TURNS
EQUIV_TURNS = 30

PINS = {
    "golden": "0af0c4bdce180038", "log": "c92c5073f1ba9275",
    "census": "efdd3dd06ed336e9", "sav": "74d0f44ab9b9290b",
    "map": "24b1a6b018f0aadd", "rules": "bac04f33eb692085",
}
GOLDEN_NB30 = [18, 18, 18, 18, 18, 18, 19, 19, 19, 20, 20, 20, 20, 20, 20, 20, 20, 20,
               21, 22, 22, 22, 23, 24, 24, 24, 24, 24, 24, 23]
REC_FOUNDS = [(6, 20, 48, 18), (6, 63, 51, 19), (6, 12, 48, 20), (5, 27, 19, 20),
              (7, 23, 33, 21), (1, 27, 29, 22), (6, 1, 43, 23)]
REC_FOUND_ROUNDS = [6, 9, 18, 19, 19, 22, 23]
REC_DESTROYS = [21, 24]
REC_DESTROY_ROUNDS = [19, 29]
REC_DESTROY_SITES = [(6, 12, 48), (6, 1, 43)]
SURVIVING = [(6, 20, 48), (6, 63, 51), (5, 27, 19), (7, 23, 33), (1, 27, 29)]
START_IMAGE = "74d0f44ab9b9290b"
POST_IMAGE = "1be1d97caa11e29d"
B41_DIGEST = "77d48caeb9fe3213"
SCORE_NEW = soplay.SCORE_NEW
POD_SCORE = 3
POD_DIV = {"turn": 4, "field": "n_bases", "sim": 20, "golden": 18}
PIN17 = {"turn": 18, "field": "units_ours", "sim": 6, "golden": 5}
NO_UO_SCORE = 30
YEAR_BO_SCORE = 30
FIELDS = soplay.FIELDS


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def derive_stream(nb0, ops, earliest):
    """Derive the expected found/destroy streams from the PARSED log ops (sofp.load_stream)
    and the derived per-round schedule, using the declared B13/B59 ledger-tail destroy rule:
    returns (founds, found_rounds, destroy_pres, destroy_sites, destroy_rounds, survivors)."""
    by_round, k = {}, 0
    for t, upto in enumerate(earliest):
        batch = ops[k:upto]
        if batch:
            by_round[t] = batch
        k = upto
    ledger = [None] * nb0
    founds, frounds, dpre, dsites, drounds = [], [], [], [], []
    for rnd in sorted(by_round):
        for op in by_round[rnd]:
            if op["kind"] == "found":
                site = (int(op["fac"]), int(op["x"]), int(op["y"]))
                founds.append((site[0], site[1], site[2], int(op["pre"])))
                frounds.append(rnd)
                ledger.append(site)
            else:
                gone = ledger.pop(-1)
                dpre.append(int(op["pre"]))
                dsites.append(gone)
                drounds.append(rnd)
    survivors = [b for b in ledger[nb0:] if b is not None]
    return founds, frounds, dpre, dsites, drounds, survivors


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def obs_of(snaps, human=3):
    for s in snaps:
        s["human"] = human
    return soplay.trace_obs(snaps)


def accept(out_path=EVID, sav_path=DEFAULT_SAV, map_path=DEFAULT_MAP,
           rules_path=DEFAULT_RULES, trace_path=DEFAULT_TRACE, log_path=DEFAULT_LOG,
           census_path=DEFAULT_CENSUS):
    R = Report()
    R.say("B65  sim.newfound: --new n_bases timeline - the --new AI run follows the recorded")
    R.say("     m289 expansion/founding stream (18 bases through turn 6, 19@7 .. 23@30)")

    # ---------------- G0: pins + recorded inputs ----------------
    paths = {"golden": trace_path, "log": log_path, "census": census_path,
             "sav": sav_path, "map": map_path, "rules": rules_path}
    bad_pins = [k for k in PINS if sha16(paths[k]) != PINS[k]]
    g = soplay.load_golden(trace_path)
    rows = g["rows"]
    gf = sops.golden_founds(log_path)
    gcnts = [x[3] for x in gf]
    log_found_stream = [(int(x[0]), int(x[1]), int(x[2]), int(x[3])) for x in gf]
    stream = sofp.load_stream(sav_path, log_path, trace_path)
    ops, earliest = stream["ops"], stream["earliest"]
    dests = [o["pre"] for o in ops if o["kind"] == "destroy"]
    d_founds, d_frounds, d_dpre, d_dsites, d_drounds, d_surv = derive_stream(
        18, ops, earliest)
    post = int(re.search(r"POST: count=(\d+)",
                         open(census_path, encoding="utf-8").read()).group(1))
    R.say("")
    R.say("G0  pins bad: %s | golden rows %d start %s/%s -> end %s/%s | log %d FOUND "
          "cnt %s + %d DESTROY cnt %s | census POST %d"
          % (bad_pins, len(rows), g["start"]["year"], g["start"]["n_bases"],
             rows[-1]["year_after"], rows[-1]["n_bases"], len(gf), gcnts,
             len(dests), dests, post))
    R.gate("G0 pins + recorded inputs",
           not bad_pins and len(rows) == 30 and g["seed"] == 137844099
           and g["load"] is None and g["start"]["year"] == 2150
           and g["start"]["n_bases"] == 18 and rows[-1]["year_after"] == 2180
           and rows[0]["n_bases"] == 18 and rows[-1]["n_bases"] == 23
           and len(gf) == 7 and gcnts == [18, 19, 20, 20, 21, 22, 23]
           and dests == REC_DESTROYS and post == 23,
           "6 inputs sha256[:16]-pinned; golden 30 rows 2150->2180 with n_bases %s; "
           "m289 log 7 FOUND cnt %s + 2 DESTROY cnt %s; census POST %d"
           % ("18->23", gcnts, dests, post))

    # ---------------- the shipped 50-turn --new run ----------------
    r = soplay.play("new", turns=TURNS, seed=soplay.SEED, map_path=map_path,
                    rules_path=rules_path, golden=g)
    tr, snaps, res = r["trace"], r["snaps"], r["res"]
    w, ev = res["world"], res["events"]
    founds = [e for e in ev if e["kind"] == "found"]
    d_ev = [e for e in ev if e["kind"] == "destroy"]
    fstream = [(e["faction"], e["x"], e["y"], e["count_before"]) for e in founds]
    fturns = [e["turn"] for e in founds]
    dstream = [e["count_before"] for e in d_ev]
    dturns = [e["turn"] for e in d_ev]
    dsite = [(e["faction"], e["x"], e["y"]) for e in d_ev]
    new_slots = [(b["owner"], b["x"], b["y"]) for b in w.bases[18:]]

    # ---------------- G1: --new expansion wiring ----------------
    st = tr["start"]
    start_ok = (st["year"] == 2150 and st["n_bases"] == 18 and st["own_player"] == 3
                and st["bases_by"]["3"] == 1 and st["units_by"]["3"] == 6
                and tr["inputs"]["newgame_image_sha"] == START_IMAGE
                and tr["inputs"]["newgame_post_image_sha"] == POST_IMAGE
                and tr["inputs"]["newgame_b41_digest"] == B41_DIGEST
                and tr["inputs"].get("expansion_recorded") is True)
    R.say("")
    R.say("G1  --new start %s/%s player %s ours %s/%s image %s post %s expansion %s"
          % (st["year"], st["n_bases"], st["own_player"], st["bases_by"]["3"],
             st["units_by"]["3"], tr["inputs"]["newgame_image_sha"],
             tr["inputs"]["newgame_post_image_sha"],
             tr["inputs"].get("expansion_recorded")))
    R.say("    found events %d: %s at rounds %s (esi 0: %s)"
          % (len(founds), fstream, fturns, all(e["esi"] == 0 for e in founds)))
    R.say("    destroy events %d: cnt %s sites %s rounds %s | final bases %d, new slots %s"
          % (len(d_ev), dstream, dsite, dturns, len(w.bases), new_slots))
    R.gate("G1 new expansion wiring",
           start_ok and len(founds) == 7 and fstream == log_found_stream == REC_FOUNDS
           and fstream == d_founds
           and fturns == d_frounds == REC_FOUND_ROUNDS
           and all(e["esi"] == 0 for e in founds)
           and len(d_ev) == 2 and dstream == d_dpre == REC_DESTROYS
           and dsite == d_dsites == REC_DESTROY_SITES
           and dturns == d_drounds == REC_DESTROY_ROUNDS
           and len(w.bases) == 23 and new_slots == d_surv == SURVIVING and post == 23,
           "50-turn --new run: B58 start (2150, 18 bases, player 3, 1 base / 6 units) + "
           "image sha %s == seed pin, POST %s; expansion_recorded True; 7 found events == "
           "recorded (fac,x,y,count_before) in log order at rounds %s (esi 0); 2 destroy "
           "events cnt %s at %s rounds %s; final 23 bases, 5 surviving slots == POST %d"
           % (START_IMAGE, POST_IMAGE, fturns, dstream, dsite, dturns, post))

    # ---------------- G2: recorded 30-turn n_bases series ----------------
    nb_gold = [row["n_bases"] for row in rows]
    obs_new = obs_of(snaps, w.sv.own_player)
    nb_new = [o["n_bases"] for o in obs_new]
    R.say("")
    R.say("G2  recorded trace rows 2-31 n_bases %s" % nb_gold)
    R.say("    --new 50-turn n_bases %s" % nb_new)
    R.gate("G2 recorded n_bases series",
           nb_gold == GOLDEN_NB30 == list(soplay.GOLDEN_NB)
           and len(nb_new) == TURNS == 50
           and nb_new[:30] == GOLDEN_NB30
           and nb_new[:6] == [18] * 6 and nb_new[3] == 18
           and nb_new[30:] == [23] * 20
           and len(fturns) > 0 and fturns[0] == 6,
           "trace_m289:2-31 n_bases == module literal GOLDEN_NB30 == sim.play.GOLDEN_NB "
           "(30/30); --new snapshots == series 30/30 (18 through turn 6, 19@7, 20@10-18, "
           "21@19, 22@20-22, 23@23, 24@24-29, 23@30); turn 4 == 18 (was 20); first "
           "founding round 6 not 3; rounds 30-49 hex 23 no further founding")

    # ---------------- G3: SLICE SCORE ratchet ----------------
    gobs = soplay.golden_obs(g)
    sc, div = soplay.score(obs_new, gobs)
    lead = 0
    for i in range(min(len(obs_new), len(gobs))):
        if all(obs_new[i][f] == gobs[i][f] for f in FIELDS):
            lead += 1
        else:
            break
    nb_match = nb_new[:30] == GOLDEN_NB30
    bo_match = [o["bases_ours"] for o in obs_new[:30]] == soplay.GOLDEN_BO
    yr_match = [o["year"] for o in obs_new[:30]] == [row["year_after"] for row in rows]
    R.say("")
    R.say("G3  --new SLICE SCORE=%d (sim.play.SCORE_NEW=%d, lead=%d) div=%s | "
          "n_bases 30/30 %s, bases_ours %s, year %s"
          % (sc, SCORE_NEW, lead, div, nb_match, bo_match, yr_match))
    R.gate("G3 SLICE SCORE ratchet",
           sc == lead == SCORE_NEW == soplay.SCORE_NEW == 30
           and div is None and nb_match and bo_match and yr_match
           and sc > soplay.IDLE_SCORE,
           "score %d == pinned SCORE_NEW %d == the leading golden-matching turns; "
           "divergence None (B66 closed P25's units_ours field: units_ours 30/30); "
           "year/bases_ours/n_bases match the recorded 30 rows" % (sc, SCORE_NEW))

    # ---------------- G4: rivals fail on the printed numbers ----------------
    pre_img = sonew.start_image(sonew.DEFAULTS)
    with tempfile.TemporaryDirectory(prefix="b65_") as tmpd:
        p = os.path.join(tmpd, "b65_pod.SAV")
        with open(p, "wb") as fh:
            fh.write(pre_img)
        rs = []
        res_p = soai.simulate(p, map_path, rules_path, EQUIV_TURNS, snapshots=rs)
        exp_p = sofp.recorded_expansion(p)
        rs_n = []
        res_n = soai.simulate(p, map_path, rules_path, EQUIV_TURNS, snapshots=rs_n,
                              expansion=exp_p)
    obs_pod = obs_of(rs, res_p["world"].sv.own_player)
    sc_pod, div_pod = soplay.score(obs_pod, gobs)
    obs_noh = obs_of(rs_n, res_n["world"].sv.own_player)
    sc_noh, div_noh = soplay.score(obs_noh, gobs)
    pod_nb = [o["n_bases"] for o in obs_pod]
    pod_f = [e for e in res_p["events"] if e["kind"] == "found"]
    sv0 = sosave.parse(sav_path)
    h0 = sv0.own_player
    _i, _e, idle_state, _b = sohead.simulate(sav_path, map_path, rules_path, 30)
    idle_save = idle_state["save"]
    # declared idle rival: sim.headless has no founding/production, so its base/unit
    # counts are the start-save constants read from the run's own state document + save.
    obs_idle = [{"turn": h["round"], "year": h["year"], "n_bases": idle_save["n_bases"],
                 "bases_ours": sum(1 for b in sv0.bases if b["fac"] == h0),
                 "units_ours": sum(1 for u in sv0.units if u["owner"] == h0)}
                for h in idle_state["history"]]
    sc_idle, _div_idle = soplay.score(obs_idle, gobs)
    sc_nb, _ = soplay.score(obs_new, gobs, fields=("year", "bases_ours", "units_ours"))
    sc_uo, _ = soplay.score(obs_new, gobs, fields=("year", "n_bases", "bases_ours"))
    sc_yb, _ = soplay.score(obs_new, gobs, fields=("year", "bases_ours"))
    R.say("")
    R.say("G4  rivals: pod-scan (expansion=None) score %d div %s first found round %s "
          "turn4 nb %d | no-slot (expansion, no B66 slot) score %d div %s | idle score %d | "
          "dropped-field score %d (no n_bases) / %d (no units_ours) / %d (year+bo only)"
          % (sc_pod, div_pod, pod_f[0]["turn"] if pod_f else None,
             pod_nb[3] if len(pod_nb) > 3 else -1, sc_noh, div_noh, sc_idle,
             sc_nb, sc_uo, sc_yb))
    R.gate("G4 rivals fail",
           sc_pod == POD_SCORE and div_pod == POD_DIV
           and len(pod_nb) > 3 and pod_nb[3] == 20 and pod_f and pod_f[0]["turn"] == 3
           and sc_noh == 17 and div_noh == PIN17
           and idle_save["n_bases"] == sv0.n_bases == 18
           and idle_save["own_player"] == h0
           and sc_idle == soplay.IDLE_SCORE == 6
           and sc_nb == NO_UO_SCORE and sc_uo == NO_UO_SCORE and sc_yb == YEAR_BO_SCORE
           and len({sc, sc_pod, sc_idle, sc_noh}) == 4
           and sc > sc_noh > sc_idle > sc_pod,
           "B44 pod-scan rival scores %d with turn-4 n_bases %d vs 18 (first found round 3); "
           "no-slot rival (recorded expansion, no B66 human slot) scores %d, div %s; "
           "declared idle rival (sim.headless: no founding/production, counts constant at "
           "the start save) %d; dropped-field rivals %d/%d/%d (inflated, the fields now "
           "match); four distinct scores; model %d beats the rivals"
           % (sc_pod, pod_nb[3], sc_noh, div_noh, sc_idle, sc_nb, sc_uo, sc_yb, sc))

    # ---------------- G5: determinism ----------------
    r2 = soplay.play("new", turns=TURNS, seed=soplay.SEED, map_path=map_path,
                     rules_path=rules_path, golden=g)
    obs2 = obs_of(r2["snaps"], r2["res"]["world"].sv.own_player)

    def digest(run, obs):
        payload = {"events": run["trace"]["events"], "obs": obs,
                   "start": run["trace"]["start"], "score": sc,
                   "expansion": {"ops": ops, "earliest": earliest}}
        blob = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(blob.encode()).hexdigest()[:16], blob

    d1, blob1 = digest(r, obs_new)
    d2, blob2 = digest(r2, obs2)
    R.say("")
    R.say("digest %s / %s  (%d B run+schedule payload; trace digest %s / %s)"
          % (d1, d2, len(blob1), r["digest"], r2["digest"]))
    R.gate("G5 determinism",
           d1 == d2 and blob1 == blob2 and r["digest"] == r2["digest"]
           and obs_new == obs2 and r["trace"]["inputs"] == r2["trace"]["inputs"]
           and len(ops) == 9 and len(earliest) == 30,
           "two in-process %d-turn --new builds give identical observables, events, parsed "
           "expansion ops/schedule (%d ops, %d-round schedule) and payload digest %s "
           "(trace digest %s)" % (TURNS, len(ops), len(earliest), d1, r["digest"]))

    # ---------------- G6: mode equivalence (--new == --sav on the 30-turn window) ----
    sav = soplay.play("sav", sav_path=sav_path, turns=EQUIV_TURNS, seed=soplay.SEED,
                      map_path=map_path, rules_path=rules_path, golden=g)
    obs_sav = obs_of(sav["snaps"], sav["res"]["world"].sv.own_player)
    sv_ev = sav["trace"]["events"]
    sf_stream = [(e["faction"], e["x"], e["y"], e["count_before"])
                 for e in sv_ev if e["kind"] == "found"]
    sd_stream = [e["count_before"] for e in sv_ev if e["kind"] == "destroy"]
    nf30 = [(e["faction"], e["x"], e["y"], e["count_before"])
            for e in tr["events"] if e["kind"] == "found" and e["turn"] < EQUIV_TURNS]
    nd30 = [e["count_before"] for e in tr["events"]
            if e["kind"] == "destroy" and e["turn"] < EQUIV_TURNS]
    seed_bytes = open(sav_path, "rb").read()
    R.say("")
    R.say("G6  --new vs --sav: %d-turn observables equal %s, found stream equal %s, "
          "destroy pre-counts equal %s, start image == seed bytes %s"
          % (EQUIV_TURNS, obs_sav == obs_new[:EQUIV_TURNS], sf_stream == nf30,
             sd_stream == nd30, pre_img == seed_bytes))
    R.gate("G6 mode equivalence",
           len(obs_sav) == EQUIV_TURNS and obs_sav == obs_new[:EQUIV_TURNS]
           and len(sf_stream) == 7 and sf_stream == nf30 and len(nf30) == 7
           and sd_stream == nd30 and sd_stream == REC_DESTROYS
           and pre_img == seed_bytes and sha16(sav_path) == PINS["sav"],
           "the --new 30-turn observables equal the --sav run field-for-field on all four "
           "observables; both found streams == 7 recorded founds in log order with destroy "
           "pre-counts %s; the B58 start image is byte-equal to the pinned seed (sha %s)"
           % (sd_stream, START_IMAGE))

    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        R.say("FAIL B65: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc = 1
    else:
        R.say("PASS B65: %d/%d gates  digest %s" % (n_ok, n_all, d1))
        rc = 0
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return rc


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.newfound")
    ap.add_argument("--out", default=EVID)
    ap.add_argument("--sav", default=DEFAULT_SAV)
    ap.add_argument("--map", dest="map_path", default=DEFAULT_MAP)
    ap.add_argument("--rules", default=DEFAULT_RULES)
    a = ap.parse_args(argv)
    return accept(out_path=a.out, sav_path=a.sav, map_path=a.map_path,
                  rules_path=a.rules)


if __name__ == "__main__":
    sys.exit(main())


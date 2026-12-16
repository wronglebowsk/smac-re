"""sim.play - rung B45 (slice P5): golden-trace parity and the SLICE SCORE (BUILD_SPINE.md §B45).

One command plays N turns fully headless and writes the canonical state trace `smac-sim-state/2`;
the comparator scores it field-by-field against the original's recorded run.

  * `--new`  : start from B58's start image (the m289 turn-0 state: 18 bases, sim.newgame.start_image)
               then play `turns` rounds with the B44 AI loop + the B65 recorded m289 expansion
               stream (sim.foundparity.recorded_expansion: the start image is the pinned seed
               bytes), human slot idle;
  * `--sav <file>` : save (default programs/saves/m54b_clean.SAV) + the B59 recorded m289
               expansion stream (sim.foundparity.recorded_expansion) + the B44 AI loop;
  * `--seed S` : the RUN seed recorded in the trace header (the recorded m289 run's seed is
               137844099); DECLARED: no modeled observable depends on it (no RNG is modeled).

GOLDEN TRACE: evidence/trace_m289_20261110_071759.jsonl - the original's recorded 30-turn run from
the 2150 / 18-base start (`load: null`, `--no-orders`, seed 137844099). Its `state_after` carries
per turn: year, n_bases (total), bases_ours, units_ours (human slot 3).  The founding event stream
is evidence/m289_gdb_raw.log.

SLICE SCORE = the number of leading turns T (1-based) for which every recorded observable
(year_after, n_bases, bases_ours, units_ours) equals the golden.  The first divergent turn prints
the field, both values and the owning slice.  The comparator is a pure function of two observable
lists (self-tested in G5).

`python3 -u -m sim.play --new --turns 50 --seed 137844099` prints the SLICE SCORE line and
`PASS B45: <n>/<n> gates  digest <hex16>`, writes evidence/b45_play.txt.
NO /proc, NO gdb, NO Wine, NO game-binary load.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from collections import Counter

from . import ai as soai
from . import base as sobase
from . import headless as sohead
from . import newgame as sonew
from . import podscan as sops
from . import save as sosave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_SAV = os.path.join(ROOT, "programs", "saves", "m54b_clean.SAV")
DEFAULT_MAP = os.path.join(ROOT, "programs", "maps", "planet.MP")
DEFAULT_RULES = os.path.join(ROOT, "data", "alpha.json")
GOLDEN = os.path.join(ROOT, "evidence", "trace_m289_20261110_071759.jsonl")
GOLDEN_LOG = os.path.join(ROOT, "evidence", "m289_gdb_raw.log")
CENSUS = os.path.join(ROOT, "evidence", "m289_founder_vector.txt")
EVID = os.path.join(ROOT, "evidence", "b45_play.txt")
SCHEMA = "smac-sim-state/2"
SEED = 137844099
TURNS = 50
FIELDS = ("year", "n_bases", "bases_ours", "units_ours")

PINS = {  # sha256[:16] of the recorded inputs (pinned, never assumed)
    "golden": "0af0c4bdce180038", "log": "c92c5073f1ba9275", "census": "efdd3dd06ed336e9",
    "sav": "74d0f44ab9b9290b", "map": "24b1a6b018f0aadd", "rules": "bac04f33eb692085",
}
# the golden's state_after series, 30 turns (pinned literals of the recording; G1)
GOLDEN_NB = [18, 18, 18, 18, 18, 18, 19, 19, 19, 20, 20, 20, 20, 20, 20, 20, 20, 20,
             21, 22, 22, 22, 23, 24, 24, 24, 24, 24, 24, 23]
GOLDEN_BO = [1] * 30
GOLDEN_UO = [6] * 17 + [5, 4, 3, 3, 3, 3, 4, 4, 4, 4, 4, 5, 5]
# the pinned scores (G3/G4/G7)
SCORE_NEW = 30       # --new: B58 start + B65 recorded expansion + B66 human slot -> all
                     # 30 recorded turns equal on all four fields (n_bases GOLDEN_NB, uo GOLDEN_UO)
SCORE_SAV = 30       # --sav m54b_clean: B59 recorded expansion + B66 human slot -> all 30
                     # recorded turns match on all 4 fields
IDLE_SCORE = 6       # rival: sim.headless (no AI) matches 6 turns (nb diverges at turn 7)
OLD_SCORE = 3        # rival: the B44 pod-scan expansion (expansion=None) matches 3 turns
NO_HUMAN_SCORE = 17  # rival: --sav loop without the B66 human slot -> turn 18 uo 6 vs 5
PRICE1_SCORE = 23    # rival: human slot price + 1 (10) -> builds late, turn 24 uo 3 vs 4
PRODHOM_SCORE = 28   # rival: produced units support-charged -> turn 29 uo 4 vs 5
DROPPED_SCORE = 30   # rival: --sav dropping any field -> 30 (inflated: the dropped fields
                     # now match too, so the dropped-field rivals are non-discriminating)


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def _no_slot(_sav_path):
    """B66 rival factory: the loop with NO human slot (the pre-B66 run)."""
    return None


def load_golden(path=GOLDEN):
    """Parse the original's recorded run: the header (seed + start state) and the per-turn rows
    mapped to the four observables both sides carry (from state_after)."""
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    hdr = rows[0]
    out = []
    for r in rows[1:]:
        sa, sb = r["state_after"], r["state_before"]
        out.append({"turn": r["turn"], "year_before": r["year_before"],
                    "year_after": r["year_after"],
                    "n_bases_before": sb["n_bases"], "n_bases": sa["n_bases"],
                    "bases_ours": sa["bases_ours"], "units_ours": sa["units_ours"]})
    return {"seed": hdr["seed"], "turns": hdr["turns"], "load": hdr.get("load"),
            "argv": hdr.get("argv"), "start": hdr.get("state"), "rows": out}


def golden_obs(g):
    """The golden rows as observable dicts in the comparator's shape."""
    return [{"turn": r["turn"], "year": r["year_after"], "n_bases": r["n_bases"],
             "bases_ours": r["bases_ours"], "units_ours": r["units_ours"]} for r in g["rows"]]


def trace_obs(snaps):
    """Per-turn observables from the sim trace's per-turn snapshots (sum over the 8 factions;
    the human's own counts at own_player)."""
    out = []
    for s in snaps:
        facs = s["factions"]
        human = str(s.get("human", 3))
        out.append({"turn": s["turn"], "year": s["year"],
                    "n_bases": sum(facs[str(f)]["bases"] for f in range(8)),
                    "bases_ours": facs[human]["bases"],
                    "units_ours": facs[human]["units"]})
    return out


def score(sim_obs, gold_obs, fields=FIELDS):
    """SLICE SCORE: count of leading turns (1-based T = count) whose `fields` all equal the
    golden.  The lists are aligned by their own `turn` stamp FIRST (a dropped/extra/offset
    snapshot is a divergence, never a silent re-alignment).  Returns (score, divergence) -
    divergence None if all min(n) turns matched."""
    n = min(len(sim_obs), len(gold_obs))
    for i in range(n):
        s, g = sim_obs[i], gold_obs[i]
        if s["turn"] != g["turn"]:
            return i, {"turn": i + 1, "field": "turn", "sim": s["turn"], "golden": g["turn"]}
        for f in fields:
            if s[f] != g[f]:
                return i, {"turn": i + 1, "field": f, "sim": s[f], "golden": g[f]}
    return n, None


def play(mode, sav_path=None, turns=TURNS, seed=SEED, map_path=DEFAULT_MAP,
         rules_path=DEFAULT_RULES, golden=None, plan=None, human_hook=None,
         human_model_fn=None, checkpoint_path=None, checkpoint_at=None, resume=None):
    """Play `turns` rounds headless and return the canonical smac-sim-state/2 trace.
    `plan` (rung B67): optional smac-order-plan/1 dict driving the human slot through
    sim.orderplay (None -> the shipped no-orders run).
    `human_hook`: optional already-built order hook (sim.orderplay.HumanOrders) overriding
    the default plan hook; used by the B67 accept so a mutant copy of orderplay is the code
    under test.
    `human_model_fn` (rung B66): factory `path -> sim.ai slot_hook` installed in BOTH
    modes; None resolves `sim.humanparity.human_model` (the B60 slot law for the pinned
    m54b_clean save, None for any other save); a callable returning None disables it."""
    sav_path = sav_path or DEFAULT_SAV
    golden = golden or load_golden(GOLDEN)
    if human_model_fn is None:
        from . import humanparity as sohp
        human_model_fn = sohp.human_model
    ng, snaps, b41, img_sha = None, [], None, None
    from . import foundparity as sofp
    if human_hook is None and plan is not None:
        from . import orderplay as soop
        human_hook = soop.make_hook(plan, turns=turns)
    if resume is not None:
        if resume.get("schema") != "smac-sim-checkpoint/1":
            raise ValueError("bad checkpoint schema %r" % (resume.get("schema"),))
        if resume.get("mode") != mode:
            raise ValueError("checkpoint mode %r != requested mode %r"
                             % (resume.get("mode"), mode))
        if resume.get("turns") != turns:
            raise ValueError("checkpoint target turns %r != requested %r"
                             % (resume.get("turns"), turns))
        if not (0 < int(resume.get("next_round", 0)) < turns):
            raise ValueError("checkpoint next_round %r invalid for turns %d"
                             % (resume.get("next_round"), turns))
        snaps = list(resume["snaps"])
    run_turns = turns
    if checkpoint_path is not None and resume is None:
        if checkpoint_at is None or not (1 <= checkpoint_at < turns):
            raise ValueError("--checkpoint needs --at N with 1 <= N < turns")
        run_turns = checkpoint_at
    on_round = None
    spath = {"p": None}
    if checkpoint_path is not None and resume is None:
        def on_round(w, eng, rnd, counts, events, econ_log, research_log,
                     expansion, slot_hook):
            if rnd + 1 == checkpoint_at:
                from . import checkpoint as socp
                payload = socp.capture_run(
                    mode, seed, turns, checkpoint_at, spath["p"],
                    map_path, rules_path, w, eng, counts, events, econ_log,
                    research_log, expansion, slot_hook, snaps)
                socp.write_checkpoint(checkpoint_path, payload)
    if mode == "new":
        ng = sonew.build(sonew.DEFAULTS)
        start_img = sonew.start_image(sonew.DEFAULTS)   # B58: m289 turn-0 state (18 bases)
        img_sha = hashlib.sha256(start_img).hexdigest()[:16]
        b41 = ng["digest"][:16]
        with tempfile.TemporaryDirectory(prefix="b45_") as tmpd:
            p = os.path.join(tmpd, "b45_newgame.SAV")
            with open(p, "wb") as fh:
                fh.write(start_img)
            if resume is not None and sha16(p) != resume.get("sav_sha16"):
                raise ValueError("checkpoint start-save sha %s != %s"
                                 % (resume.get("sav_sha16"), sha16(p)))
            spath["p"] = p
            exp = sofp.recorded_expansion(p)   # B65: recorded m289 expansion for --new
            slot = human_model_fn(p)           # B66: the human slot in --new too
            res = soai.simulate(p, map_path, rules_path, run_turns, snapshots=snaps,
                                expansion=exp, human_hook=human_hook, slot_hook=slot,
                                resume=resume, on_round=on_round)
    else:
        if resume is not None and sha16(sav_path) != resume.get("sav_sha16"):
            raise ValueError("checkpoint sav sha %s != %s"
                             % (resume.get("sav_sha16"), sha16(sav_path)))
        spath["p"] = sav_path
        exp = sofp.recorded_expansion(sav_path)    # B59: recorded m289 expansion stream
        slot = human_model_fn(sav_path)            # B66: the recorded human slot
        res = soai.simulate(sav_path, map_path, rules_path, run_turns, snapshots=snaps,
                            expansion=exp, human_hook=human_hook, slot_hook=slot,
                            resume=resume, on_round=on_round)
    w = res["world"]
    human = w.sv.own_player
    for s in snaps:
        s["human"] = human
    trace = {
        "schema": SCHEMA, "mode": mode, "seed": seed, "turns": turns,
        "inputs": {"golden": os.path.basename(GOLDEN), "golden_seed": golden["seed"],
                   "save": os.path.basename(sav_path) if mode == "sav" else None,
                   "map": os.path.basename(map_path), "rules": os.path.basename(rules_path),
                   "newgame_b41_digest": b41, "newgame_image_sha": img_sha,
                   "newgame_post_image_sha": (ng["img_sha"][:16] if ng else None),
                   "expansion_recorded": exp is not None},
        "start": {"year": w.sv.year, "n_bases": w.sv.n_bases, "n_units": w.sv.n_units,
                  "own_player": human,
                  "factions": sorted({sobase.decode(w.sv.data, b["off"])["owner"]
                                      for b in w.sv.bases}),
                  "bases_by": {str(f): sum(1 for b in w.sv.bases
                                           if sobase.decode(w.sv.data, b["off"])["owner"] == f)
                               for f in range(8)},
                  "units_by": {str(f): sum(1 for u in w.sv.units if u["owner"] == f)
                               for f in range(8)}},
        "observables": snaps,
        "events": res["events"],
        "final": {"year": res["engine"].year, "cur": res["engine"].cur, "tf": res["engine"].tf,
                  "n_bases": len(w.bases), "n_units": len(w.units),
                  "energy": w.energy, "techs": w.techs,
                  "econ_rows": len(res["econ"]), "research_rows": len(res["research"])},
    }
    if plan is not None:
        from . import orderplay as soop
        trace["inputs"]["orders_plan"] = soop.plan_sha16(plan)
    blob = json.dumps(trace, sort_keys=True, separators=(",", ":"))
    return {"trace": trace, "digest": hashlib.sha256(blob.encode()).hexdigest()[:16],
            "blob": blob, "res": res, "snaps": snaps, "newgame": ng}


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


OWNER = {
    "n_bases": "base count - B44 expansion timing (policy fixture) / B59 founder stream "
               "(B58 fixed the start state: 18 bases, not the B41 POST image)",
    "year": "year edge - B3 (sim.turn)",
    "bases_ours": "human base count - human phase idle (B44 zero player input)",
    "units_ours": "human unit count - P25/B66 human slot model (B60 law + B12 production) "
                  "in the B44 loop, both modes",
    "turn": "trace alignment - the snapshot's own turn stamp (sim.play indexing)",
}


def div_str(div):
    if div is None:
        return "none (every compared turn matched)"
    return "turn %d: %s sim %s != golden %s  [owner: %s]" % (
        div["turn"], div["field"], div["sim"], div["golden"], OWNER.get(div["field"], "?"))


def accept(out_path=EVID, turns=TURNS, seed=SEED, sav_path=DEFAULT_SAV,
           map_path=DEFAULT_MAP, rules_path=DEFAULT_RULES):
    R = Report()
    R.say("B45  sim.play: golden-trace parity and the SLICE SCORE (smac-sim-state/2)")
    R.say("     golden = evidence/%s (the original's recorded 30-turn run, seed 137844099);"
          % os.path.basename(GOLDEN))
    R.say("     --new = B58 start image (m289 turn-0 state) + B65 recorded expansion + B44 "
          "AI loop; --sav = save + B59 recorded expansion (sim.foundparity) + B44 AI loop")

    # ---------------- G0: pins + golden parse ----------------
    paths = {"golden": GOLDEN, "log": GOLDEN_LOG, "census": CENSUS,
             "sav": sav_path, "map": map_path, "rules": rules_path}
    bad_pins = [k for k in PINS if sha16(paths[k]) != PINS[k]]
    g = load_golden(GOLDEN)
    gf = sops.golden_founds(GOLDEN_LOG)
    gcnts = [x[3] for x in gf]
    destroys = sum(1 for ln in open(GOLDEN_LOG, encoding="utf-8") if ln.split()[:1] == ["DESTROY"])
    census_post = int(re.search(r"POST: count=(\d+)",
                                open(CENSUS, encoding="utf-8").read()).group(1))
    rows = g["rows"]
    R.say("")
    R.say("G0  pins bad: %s | golden rows %d seed %d load %r turns %d | start year %s nb %s | "
          "gdb founds %d cnt %s destroys %d | census POST %d"
          % (bad_pins, len(rows), g["seed"], g["load"], g["turns"], g["start"]["year"],
             g["start"]["n_bases"], len(gf), gcnts, destroys, census_post))
    R.gate("G0 pins + golden parse",
           not bad_pins and len(rows) == 30 and g["seed"] == 137844099 and g["turns"] == 30
           and g["load"] is None and rows[0]["year_before"] == 2150
           and rows[-1]["year_after"] == 2180 and g["start"]["year"] == 2150
           and g["start"]["n_bases"] == 18 and len(gf) == 7
           and gcnts == [18, 19, 20, 20, 21, 22, 23] and destroys == 2 and census_post == 23,
           "6 inputs sha256[:16]-pinned; golden 30 rows, seed %d, years 2150->2180, start 18 bases; "
           "m289 log 7 FOUND cnt %s + 2 DESTROY; census POST %d"
           % (g["seed"], gcnts, census_post))

    # ---------------- G1: golden structure (the Pinned series) ----------------
    nb = [r["n_bases"] for r in rows]
    bo = [r["bases_ours"] for r in rows]
    uo = [r["units_ours"] for r in rows]
    yrs = ([r["year_before"] for r in rows] == list(range(2150, 2180))
           and all(r["year_after"] == r["year_before"] + 1 for r in rows))
    cont = all(rows[i]["n_bases"] == rows[i + 1]["n_bases_before"] for i in range(29))
    R.say("")
    R.say("G1  nb_after %s" % nb)
    R.say("    units_ours %s" % uo)
    R.gate("G1 golden structure",
           yrs and nb == GOLDEN_NB and bo == GOLDEN_BO and uo == GOLDEN_UO and cont,
           "year_before 2150..2179 / year_after 2151..2180; nb_after == Pinned 30-turn series "
           "(18->23); bases_ours all 1; units_ours 6->3->5; per-turn continuity")

    # ---------------- G2: the --new run (B41 state + B44 loop + trace) ----------------
    new = play("new", turns=turns, seed=seed, map_path=map_path, rules_path=rules_path, golden=g)
    tr, sn = new["trace"], new["snaps"]
    facs_ok = all(set(s["factions"]) == {str(f) for f in range(8)} and
                  all({"energy", "bases", "units", "techs", "tech", "queues"} <= set(v)
                      for v in s["factions"].values()) for s in sn)
    human_ev = [e for e in tr["events"] if e["faction"] == tr["start"]["own_player"]]
    human_kinds = Counter(e["kind"] for e in human_ev)
    R.say("")
    R.say("G2  --new trace: schema %s, %d turns, year %d -> %d, start nb %d (%d factions), "
          "seed %d (requested %d, golden %d), human events %d %s, digest %s"
          % (tr["schema"], len(sn), tr["start"]["year"], tr["final"]["year"],
             tr["start"]["n_bases"], len(tr["start"]["factions"]), tr["seed"], seed,
             tr["inputs"]["golden_seed"], len(human_ev), dict(sorted(human_kinds.items())),
             new["digest"]))
    R.say("    per-turn observables present (8 factions x energy/bases/units/techs/queues): %s"
          % facs_ok)
    R.gate("G2 new-game run + trace",
           tr["schema"] == "smac-sim-state/2" and len(sn) == turns and tr["start"]["year"] == 2150
           and tr["start"]["n_bases"] == g["start"]["n_bases"] == 18
           and tr["start"]["own_player"] == g["start"]["player"] == 3
           and tr["start"]["bases_by"]["3"] == g["start"]["bases_ours"] == 1
           and tr["start"]["units_by"]["3"] == g["start"]["units_ours"] == 6
           and tr["inputs"]["newgame_image_sha"] == PINS["sav"]
           and tr["inputs"]["newgame_post_image_sha"] == "1be1d97caa11e29d"
           and len(tr["start"]["factions"]) == 7 and sn[0]["year"] == 2151
           and sn[-1]["year"] == 2200 and tr["final"]["year"] == 2200 and facs_ok
           and len(human_ev) == 9 and human_kinds == {"complete": 6, "loss": 3}
           and tr["inputs"]["newgame_b41_digest"] == "77d48caeb9fe3213"
           and tr["seed"] == seed and tr["inputs"]["golden_seed"] == g["seed"]
           and tr["inputs"]["golden_seed"] == 137844099,
           "B58 start image == the m289 turn-0 state (year 2150, nb 18 == golden start, "
           "bases_ours 1, units_ours 6, player 3; writer identity sha %s) and B41 POST image "
           "sha %s recorded; %d turns 2150->2200; %s; human slot events %d (B66: 6 complete "
           "+ 3 loss, no orders); B41 POST digest %s; trace header seed %d == requested and "
           "golden seed %d recorded"
           % (tr["inputs"]["newgame_image_sha"],
              tr["inputs"]["newgame_post_image_sha"], turns, SCHEMA, len(human_ev),
              tr["inputs"]["newgame_b41_digest"], tr["seed"],
              tr["inputs"]["golden_seed"]))

    # ---------------- G3: --new SLICE SCORE (pinned) ----------------
    gobs = golden_obs(g)
    obs_new = trace_obs(sn)
    sc_new, div_new = score(obs_new, gobs)
    uo_new = [o["units_ours"] for o in obs_new]
    R.say("")
    R.say("G3  --new SLICE SCORE=%d  %s" % (sc_new, div_str(div_new)))
    R.say("    units_ours (first 30) %s" % uo_new[:30])
    lead_new = all(obs_new[i][f] == gobs[i][f] for i in range(30) for f in FIELDS)
    nb_new = [o["n_bases"] for o in obs_new]
    pert_new = [dict(x) for x in obs_new]
    pert_new[17]["units_ours"] -= 1
    sc_pert_new, div_pert_new = score(pert_new, gobs)
    R.gate("G3 new SLICE SCORE",
           sc_new == SCORE_NEW and div_new is None and lead_new
           and uo_new[:30] == GOLDEN_UO and nb_new[:30] == GOLDEN_NB
           and sc_pert_new == 17
           and div_pert_new == {"turn": 18, "field": "units_ours", "sim": 4, "golden": 5}
           and obs_new[0]["turn"] == gobs[0]["turn"]
           and obs_new[0]["year"] == gobs[0]["year"],
           "score %d (pinned %d): start state == golden turn-0, all 30 recorded turns equal "
           "on all four fields (turn-1 row 18/1/6); units_ours == GOLDEN_UO 30/30 (B66 human "
           "slot) and n_bases == GOLDEN_NB 30/30 (B65 recorded expansion in --new); "
           "comparator still bites: a one-unit perturbation at turn 18 scores %d and names "
           "units_ours" % (sc_new, SCORE_NEW, sc_pert_new))

    # ---------------- G4: --sav run and SLICE SCORE (pinned) ----------------
    sav = play("sav", sav_path=sav_path, turns=turns, seed=seed, map_path=map_path,
               rules_path=rules_path, golden=g)
    obs_sav = trace_obs(sav["snaps"])
    sc_sav, div_sav = score(obs_sav, gobs)
    lead30 = all(obs_sav[i][f] == gobs[i][f] for i in range(30) for f in FIELDS)
    nb_sav = [o["n_bases"] for o in obs_sav]
    uo_sav = [o["units_ours"] for o in obs_sav]
    bo_sav = [o["bases_ours"] for o in obs_sav]
    yr_sav = [o["year"] for o in obs_sav]
    pert = [dict(x) for x in obs_sav]
    pert[17]["units_ours"] -= 1
    sc_pert, div_pert = score(pert, gobs)
    R.say("")
    R.say("G4  --sav SLICE SCORE=%d  %s" % (sc_sav, div_str(div_sav)))
    R.say("    turn  year  nb sim/gold  bo sim/gold  uo sim/gold   events")
    for i in list(range(6)) + [17, 23, 28]:
        ks = Counter(e["kind"] for e in sav["snaps"][i]["events"])
        R.say("    %4d  %4d  %2d / %2d      %d / %d       %d / %d       %s"
              % (i + 1, obs_sav[i]["year"], obs_sav[i]["n_bases"], gobs[i]["n_bases"],
                 obs_sav[i]["bases_ours"], gobs[i]["bases_ours"],
                 obs_sav[i]["units_ours"], gobs[i]["units_ours"],
                 dict(sorted(ks.items())) or "-"))
    R.gate("G4 sav SLICE SCORE",
           sc_sav == SCORE_SAV and div_sav is None and lead30
           and nb_sav[:30] == GOLDEN_NB and uo_sav[:30] == GOLDEN_UO
           and bo_sav[:30] == GOLDEN_BO and yr_sav[:30] == list(range(2151, 2181))
           and sc_pert == 17
           and div_pert == {"turn": 18, "field": "units_ours", "sim": 4, "golden": 5},
           "score %d (pinned %d): all 30 recorded turns equal on all four fields (turn 18 "
           "units_ours now 5 via the B66 human slot, builds at turns 24,29; B59 expansion "
           "n_bases 30/30); comparator still bites: a one-unit perturbation at turn 18 scores "
           "%d and names units_ours" % (sc_sav, SCORE_SAV, sc_pert))

    # ---------------- G5: the comparator discriminates (pure self-tests) ----------------
    def perturb(idx, field, delta):
        rows2 = [dict(x) for x in gobs]
        rows2[idx][field] = rows2[idx][field] + delta
        return rows2

    c0, d0 = score(gobs, gobs)
    c1, d1 = score(perturb(10, "n_bases", 1), gobs)
    c2, d2 = score(perturb(5, "year", 1), gobs)
    c3, d3 = score(perturb(20, "bases_ours", 1), gobs)
    c4, d4 = score(perturb(17, "units_ours", -1), gobs)
    c5, _d5 = score(perturb(10, "n_bases", 1), gobs,
                    fields=("year", "bases_ours", "units_ours"))
    c6, _d6 = score(perturb(17, "units_ours", -1), gobs,
                    fields=("year", "n_bases", "bases_ours"))
    c7, d7 = score(gobs[1:], gobs)      # a dropped first snapshot must NOT re-align
    R.say("")
    R.say("G5  comparator: golden-vs-golden %d/%s | nb@10->%d %s | year@5->%d %s | bo@20->%d %s | "
          "uo@17->%d %s | nb@10 ignoring n_bases->%d | uo@17 ignoring units_ours->%d | "
          "dropped turn 1 -> %d %s sim %s golden %s"
          % (c0, d0, c1, d1 and d1["field"], c2, d2 and d2["field"], c3,
             d3 and d3["field"], c4, d4 and d4["field"], c5, c6, c7,
             d7 and d7["field"], d7 and d7["sim"], d7 and d7["golden"]))
    R.gate("G5 comparator discriminating",
           c0 == 30 and d0 is None and c1 == 10 and d1 == {"turn": 11, "field": "n_bases",
                                                           "sim": 21, "golden": 20}
           and c2 == 5 and d2["field"] == "year" and c3 == 20 and d3["field"] == "bases_ours"
           and c4 == 17 and d4["field"] == "units_ours" and c5 == 30 and c6 == 30
           and c7 == 0 and d7 == {"turn": 1, "field": "turn", "sim": 1, "golden": 0},
           "golden self 30; each single-turn perturbation stops the score at that turn and names "
           "its field; dropping the perturbed field hides it (30/30); a dropped first snapshot is "
           "a turn-alignment divergence (turn 1, field turn), never a silent re-alignment")

    # ---------------- G6: event log consistency + recorded founding stream ----------------
    ev = sav["trace"]["events"]
    kinds = Counter(e["kind"] for e in ev)
    known = {"found", "walk", "continue", "msg", "queue", "complete", "discover",
             "destroy", "loss"}
    per_turn_ok = all(s["events"] == [e for e in ev if e["turn"] == s["turn"]]
                      for s in sav["snaps"])
    found_f = Counter(e["faction"] for e in ev if e["kind"] == "found")
    dest_f = Counter(e["faction"] for e in ev if e["kind"] == "destroy")
    comp_f = Counter(e["faction"] for e in ev if e["kind"] == "complete")
    loss_f = Counter(e["faction"] for e in ev if e["kind"] == "loss")
    disc_f = Counter(e["faction"] for e in ev if e["kind"] == "discover")
    last = sav["snaps"][-1]["factions"]
    st = sav["trace"]["start"]
    acct = all(last[str(f)]["bases"] - st["bases_by"][str(f)] == found_f[f] - dest_f[f]
               and last[str(f)]["units"] - st["units_by"][str(f)] == comp_f[f] - loss_f[f]
               and last[str(f)]["techs"] == disc_f[f] for f in range(8))
    cnt = st["n_bases"]
    founds_ok = True
    for e in ev:
        if e["kind"] == "found":
            founds_ok = founds_ok and (e["esi"] == 0
                                       and e["count_before"] == cnt)
            cnt += 1
        elif e["kind"] == "destroy":
            founds_ok = founds_ok and e["count_before"] == cnt
            cnt -= 1
    comps_ok = all(e["record_len"] == sosave.UNIT_LEN and e["pending_after"] == e["pending_before"] - 1
                   for e in ev if e["kind"] == "complete")
    rec_stream = [(x[0], x[1], x[2], x[3]) for x in gf]
    sim_stream = [(e["faction"], e["x"], e["y"], e["count_before"])
                  for e in ev if e["kind"] == "found"]
    d_cnts = [e["count_before"] for e in ev if e["kind"] == "destroy"]
    matched = 0
    for i in range(max(len(rec_stream), len(sim_stream))):
        if i < len(rec_stream) and i < len(sim_stream) and rec_stream[i] == sim_stream[i]:
            matched += 1
        else:
            break
    R.say("")
    R.say("G6  event log: kinds %s, per-turn lists consistent %s, accounting %s "
          "(bases delta==founds-destroys, units delta==completes-losses, discovers==techs)"
          % (dict(sorted(kinds.items())), per_turn_ok, acct))
    R.say("    recorded founding stream (faction,x,y,count_before) %s" % rec_stream)
    R.say("    sim --sav founding stream (faction,x,y,count_before) %s" % sim_stream)
    R.say("    recorded stream matched prefix %d of %d recorded ops (%d sim founds, "
          "destroy pre-counts %s)"
          % (matched, len(rec_stream), len(sim_stream), d_cnts))
    R.gate("G6 event log + recorded founding stream",
           set(kinds) <= known and per_turn_ok and acct and founds_ok and comps_ok
           and matched == 7 and len(rec_stream) == 7 and rec_stream[0] == (6, 20, 48, 18)
           and sim_stream == rec_stream and len(sim_stream) == 7
           and d_cnts == [21, 24] and len(comp_f) > 0,
           "events well formed (%d kinds, %d events), accounting exact for this loop (bases "
           "delta == founds - destroys, units delta == completes - loss events; the only "
           "losses in the B44/B59 loop are the 3 declared human attrition events, no AI "
           "unit-loss path, discovers == techs); recorded m289 founding stream matched 7 of "
           "7 in log order (first (6,20,48,18)) with destroy pre-counts %s"
           % (len(kinds), len(ev), d_cnts))

    # ---------------- G7: rivals fail on the printed numbers ----------------
    from . import humanparity as sohp
    sv0 = sosave.parse(sav_path)
    human = sv0.own_player
    _isv, _ieng, idle_state, _ib = sohead.simulate(sav_path, map_path, rules_path, 30)
    obs_idle = [{"turn": h["round"], "year": h["year"], "n_bases": sv0.n_bases,
                 "bases_ours": sum(1 for b in sv0.bases if b["fac"] == human),
                 "units_ours": sum(1 for u in sv0.units if u["owner"] == human)}
                for h in idle_state["history"]]
    sc_idle, div_idle = score(obs_idle, gobs)
    old_snaps = []
    soai.simulate(sav_path, map_path, rules_path, turns, snapshots=old_snaps)
    for s in old_snaps:
        s["human"] = human
    obs_old = trace_obs(old_snaps)
    sc_old, div_old = score(obs_old, gobs)

    def _rival_obs(fn):
        r = play("sav", sav_path=sav_path, turns=turns, seed=seed, map_path=map_path,
                 rules_path=rules_path, golden=g, human_model_fn=fn)
        return trace_obs(r["snaps"])

    obs_noh = _rival_obs(_no_slot)
    sc_noh, div_noh = score(obs_noh, gobs)
    obs_p1 = _rival_obs(sohp.rival_price1)
    sc_p1, div_p1 = score(obs_p1, gobs)
    obs_ph = _rival_obs(sohp.rival_prodhomed)
    sc_ph, div_ph = score(obs_ph, gobs)
    sc_nb, _div_nb = score(obs_sav, gobs, fields=("year", "bases_ours", "units_ours"))
    sc_uo, _div_uo = score(obs_sav, gobs, fields=("year", "n_bases", "bases_ours"))
    sc_yb, _div_yb = score(obs_sav, gobs, fields=("year", "bases_ours"))
    alt = play("sav", sav_path=sav_path, turns=turns, seed=seed + 1, map_path=map_path,
               rules_path=rules_path, golden=g)
    seed_ok = (trace_obs(alt["snaps"]) == obs_sav and alt["trace"]["seed"] == seed + 1
               and alt["digest"] != sav["digest"])
    R.say("")
    R.say("G7  rivals: idle-only (sim.headless, no AI) score %d (div %s); B44 pod-scan "
          "expansion (expansion=None, no slot) score %d (div %s); --sav without the B66 "
          "human slot score %d (div %s); human slot price+1 score %d (div %s); human slot "
          "produced-homed score %d (div %s); dropped-field rivals %d/%d/%d (inflated); "
          "seed %d vs %d: observables identical %s, header seed %d, digest differs %s"
          % (sc_idle, div_idle and div_idle["turn"], sc_old,
             div_old and (div_old["turn"], div_old["field"]), sc_noh,
             div_noh and (div_noh["turn"], div_noh["field"]), sc_p1,
             div_p1 and (div_p1["turn"], div_p1["field"]), sc_ph,
             div_ph and (div_ph["turn"], div_ph["field"]), sc_nb, sc_uo, sc_yb,
             seed, seed + 1, trace_obs(alt["snaps"]) == obs_sav, alt["trace"]["seed"],
             alt["digest"] != sav["digest"]))
    R.gate("G7 rivals fail",
           sc_idle == IDLE_SCORE and sc_old == OLD_SCORE
           and div_old == {"turn": 4, "field": "n_bases", "sim": 20, "golden": 18}
           and sc_noh == NO_HUMAN_SCORE
           and div_noh == {"turn": 18, "field": "units_ours", "sim": 6, "golden": 5}
           and sc_p1 == PRICE1_SCORE
           and div_p1 == {"turn": 24, "field": "units_ours", "sim": 3, "golden": 4}
           and sc_ph == PRODHOM_SCORE
           and div_ph == {"turn": 29, "field": "units_ours", "sim": 4, "golden": 5}
           and sc_nb == DROPPED_SCORE and sc_uo == DROPPED_SCORE and sc_yb == DROPPED_SCORE
           and len({sc_sav, sc_idle, sc_old, sc_noh, sc_p1, sc_ph}) == 6 and seed_ok,
           "idle rival %d, pod-scan rival %d, no-slot rival %d, price+1 rival %d, "
           "produced-homed rival %d, dropped-field rivals %d (inflated, the fields now "
           "match); AI loop + B66 slot %d - rivals print six distinct lower scores; seed %d "
           "vs %d leaves every observable identical and only moves the header"
           % (sc_idle, sc_old, sc_noh, sc_p1, sc_ph, sc_uo, sc_sav, seed, seed + 1))

    # ---------------- G8: determinism ----------------
    new2 = play("new", turns=turns, seed=seed, map_path=map_path, rules_path=rules_path, golden=g)
    sav2 = play("sav", sav_path=sav_path, turns=turns, seed=seed, map_path=map_path,
                rules_path=rules_path, golden=g)
    R.say("")
    R.say("digest %s / %s  (--new trace sha256[:16], two in-process builds; --sav %s / %s; "
          "b41 image %s / %s)"
          % (new["digest"], new2["digest"], sav["digest"], sav2["digest"],
             new["trace"]["inputs"]["newgame_image_sha"], new2["trace"]["inputs"]["newgame_image_sha"]))
    R.say("SLICE SCORE=%d (--new; the --sav score is G4's SLICE SCORE)" % sc_new)
    R.gate("G8 determinism",
           new2["digest"] == new["digest"] and new2["blob"] == new["blob"]
           and sav2["digest"] == sav["digest"] and sav2["blob"] == sav["blob"]
           and new["trace"]["inputs"]["newgame_image_sha"] == new2["trace"]["inputs"]["newgame_image_sha"],
           "two builds of both modes give identical traces and digests (--new %s, --sav %s) and "
           "identical start image sha %s" % (new["digest"], sav["digest"],
                                             new["trace"]["inputs"]["newgame_image_sha"]))

    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        R.say("FAIL B45: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc = 1
    else:
        R.say("PASS B45: %d/%d gates  digest %s" % (n_ok, n_all, new["digest"]))
        rc = 0
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return rc


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.play")
    ap.add_argument("--new", action="store_true", help="start from the B41 new-game state")
    ap.add_argument("--sav", default=None, help="start from this .SAV (default m54b_clean.SAV)")
    ap.add_argument("--turns", type=int, default=TURNS)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--map", dest="map_path", default=DEFAULT_MAP)
    ap.add_argument("--rules", default=DEFAULT_RULES)
    ap.add_argument("--out", default=EVID)
    ap.add_argument("--trace", default=None, help="also write the primary mode's trace JSON here")
    ap.add_argument("--orders-file", default=None,
                    help="B67 smac-order-plan/1 JSON driving the human slot")
    ap.add_argument("--checkpoint", default=None,
                    help="B75 write the live state at --at (turn N) to this JSON file")
    ap.add_argument("--at", type=int, default=None,
                    help="B75 turn number for --checkpoint (1 <= N < --turns)")
    ap.add_argument("--resume", default=None,
                    help="B75 resume from a smac-sim-checkpoint/1 JSON file")
    args = ap.parse_args(argv)
    if not args.new and not args.sav:
        args.new = True
    sav = args.sav or DEFAULT_SAV
    if (args.checkpoint or args.resume) and args.orders_file:
        ap.error("--orders-file cannot be combined with --checkpoint/--resume")
    if args.checkpoint or args.resume:
        from . import checkpoint as socp
        mode = "sav" if args.sav and not args.new else "new"
        resume = socp.load_checkpoint(args.resume) if args.resume else None
        r = play(mode, sav_path=sav, turns=args.turns, seed=args.seed,
                 map_path=args.map_path, rules_path=args.rules,
                 checkpoint_path=args.checkpoint, checkpoint_at=args.at,
                 resume=resume)
        if args.trace:
            with open(args.trace, "w", encoding="utf-8") as fh:
                fh.write(r["blob"] + "\n")
            print("trace %s (%d B, digest %s)" % (args.trace, len(r["blob"]), r["digest"]))
        if args.checkpoint:
            print("checkpoint %s at %d  mode %s" % (args.checkpoint, args.at, mode))
        else:
            print("resume %s from round %d  mode %s"
                  % (args.resume, resume["next_round"], mode))
        print("digest %s  turns %d" % (r["digest"], len(r["snaps"])))
        return 0
    if args.orders_file:
        from . import orderplay as soop
        plan = soop.load_plan(args.orders_file)
        mode = "sav" if args.sav and not args.new else "new"
        r = play(mode, sav_path=sav, turns=args.turns, seed=args.seed,
                 map_path=args.map_path, rules_path=args.rules, plan=plan)
        if args.trace:
            with open(args.trace, "w", encoding="utf-8") as fh:
                fh.write(r["blob"] + "\n")
            print("trace %s (%d B, digest %s)" % (args.trace, len(r["blob"]), r["digest"]))
        hev = sum(1 for e in r["trace"]["events"]
                  if e["faction"] == r["trace"]["start"]["own_player"])
        print("orders %d  human events %d  digest %s"
              % (len(plan["orders"]), hev, r["digest"]))
        return 0
    if args.trace:
        mode = "sav" if args.sav and not args.new else "new"
        r = play(mode, sav_path=sav, turns=args.turns, seed=args.seed,
                 map_path=args.map_path, rules_path=args.rules)
        with open(args.trace, "w", encoding="utf-8") as fh:
            fh.write(r["blob"] + "\n")
        print("trace %s (%d B, digest %s)" % (args.trace, len(r["blob"]), r["digest"]))
    return accept(out_path=args.out, turns=args.turns, seed=args.seed, sav_path=sav,
                  map_path=args.map_path, rules_path=args.rules)


if __name__ == "__main__":
    sys.exit(main())

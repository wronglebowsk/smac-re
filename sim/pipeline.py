"""sim.pipeline - rung B53 (slice P12): the INTEGRATED TURN PIPELINE.

Wires the s346 slices into one headless 50-turn run over the B58 m289 turn-0 state (the
m54b_clean seed composed through sim.newgame.start_image: 18 bases, 7 factions, year 2150;
B41's 23-base POST image is the reconciled end-of-window state):
  * terrain  (sim.terrain.yields on the base tile of the save's 64x64 grid with the base-square
    bit set and the base facility bitmap) -> energy +0xfc gross, mineral +0xd0 income, nutrient cc;
  * growth   (sim.growth.step / growth_factor / threshold; human rate 10, AI rate 9, SE 0):
    pop/box carried per base, a `grow` event per increment;
  * support/morale (sim.support.round_upkeep rating 0 + morale_for base level 1): minerals debit
    base storage, per-base morale level;
  * research (B44 M99 accrual): `discover` events named through sim.research.load_rows();
  * AI (B44): expansion, build policy, B3/B4 round walk and economy unchanged.

`python3 -u -m sim.pipeline --new --turns 50 --seed 137844099` prints per-turn observables and
`PASS B53: <n>/<n> gates  digest <hex16>`, writes evidence/b53_pipeline.txt.
NO /proc, NO gdb, NO Wine, NO game-binary load.
"""
import argparse
import hashlib
import json
import os
import struct
import sys
import tempfile

from . import ai as soai
from . import foundparity as sofp
from . import growth as sg
from . import newgame as sonew
from . import play as soplay
from . import research as sres
from . import support as ssup
from . import terrain as ster

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_MAP = os.path.join(ROOT, "programs", "maps", "planet.MP")
DEFAULT_RULES = os.path.join(ROOT, "data", "alpha.json")
GOLDEN = soplay.GOLDEN
OUT = os.environ.get("B53_OUT") or os.path.join(ROOT, "evidence", "b53_pipeline.txt")
SCHEMA = "smac-pipeline/1"
SEED = 137844099
TURNS = 50
PINS = {"rules": "bac04f33eb692085", "newgame_digest": "77d48caeb9fe3213",
        "newgame_image": "74d0f44ab9b9290b", "map": "24b1a6b018f0aadd"}
BASELINE = 17                            # pipeline loop score pin (no human slot in this run;
                                         # B65: 17; B66 raised sim.play.SCORE_NEW to 30)
REC_BASES = 5                            # bases at the recycling-bonus yields (3,2,2), pinned
DISC_COUNT, DISC_FACTIONS = 6, 6        # discoveries / factions discovering, pinned
SUP_ROWS, SUP_CHARGED, SUP_CHARGE = 350, 842, 2579   # support gate readings, pinned (B65)
SUP_DEBITED = 62                         # actual storage reduction (pinned run)
SUPPORT_RATING = 0                       # recorded default (sim.support UNMODELED SE rating)
BASE_LEVEL = 1                           # recorded HUD "Green" (sim.support DEFAULT_BASE_LEVEL)


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def tile_of(sv, x, y, owner):
    """The base tile as a sim.terrain.Tile from the save's own 22-B grid cell."""
    c = sv.tile(x, y)
    return ster.Tile(elev=c[0] >> 5, rain=(c[0] & 0x18) >> 3, class5=c[5] >> 6,
                     mask=struct.unpack_from("<I", c, 8)[0] | 0x1,
                     features=struct.unpack_from("<I", c, 12)[0], owner=owner)


def yields_of(sv, b):
    """The base tile's (nutrient, mineral, energy) yield triple incl. the facility bitmap."""
    t = tile_of(sv, b["x"], b["y"], b["owner"])
    y = ster.yields(t, special=0, extra=0, base=tuple(b.get("facilities", ())),
                    cap=True, mirrors=0, adv_eco=False)
    return [int(y[0]), int(y[1]), int(y[2])]


def init_bases(w, state):
    """Carry each base's growth box (base+0x3c from the image; 0 for pipeline-founded bases)."""
    for b in w.bases:
        if b["i"] in state["bases"]:
            continue
        box = 0
        if b.get("off", -1) >= 0:
            box = struct.unpack_from("<i", w.sv.data, b["off"] + 0x3C)[0]
        state["bases"].setdefault(b["i"], {"box": box})


def round_start(w, rnd, events, counts, state):
    """Terrain stage: base tile yields -> gross (+0xfc), income (+0xd0), growth cc."""
    init_bases(w, state)
    for b in w.bases:
        y = yields_of(w.sv, b)
        b["yields"] = list(y)
        b["cc"] = y[0]
        b["gross"] = y[2]
        b["d0"] = y[1]


def round_end(w, rnd, events, counts, state):
    """Growth + support/morale stage for every faction (the human included)."""
    human = w.sv.own_player
    tables = state["tables"]
    for b in w.bases:
        if "yields" not in b:                      # founded during the AI phase this round
            y = yields_of(w.sv, b)
            b["yields"], b["cc"], b["gross"], b["d0"] = list(y), y[0], y[2], y[1]
    for f in sorted({b["owner"] for b in w.bases}):
        fb = [b for b in w.bases if b["owner"] == f]
        factor = sg.growth_factor(growth_se=0, f30_byte0=0, facility_bonus=False,
                                  human=(f == human))
        for b in fb:
            rec = state["bases"].setdefault(b["i"], {"box": 0})
            pop0 = b["pop"]
            kind, pop2, box2 = sg.step(pop0, rec["box"], b.get("cc", 0), factor,
                                       tuple(b.get("facilities", ())))
            rec["box"] = box2
            b["box"] = box2
            if kind == "grow":
                b["pop"] = pop2
                events.append({"turn": rnd, "faction": f, "kind": "grow",
                               "base": b["name"], "pop_before": pop0,
                               "pop_after": pop2, "box_after": box2,
                               "factor": factor, "cc": b.get("cc", 0)})
            elif kind in ("cap", "starve", "destroy"):
                b["pop"] = pop2
                if kind != "cap":
                    events.append({"turn": rnd, "faction": f, "kind": kind,
                                   "base": b["name"], "pop_before": pop0,
                                   "pop_after": pop2})
        occ = {(b["x"], b["y"]): b for b in fb}
        units_arg = []
        for u in w.units:
            if u["owner"] != f:
                continue
            hb = occ.get((u["x"], u["y"]))
            home = hb["i"] if hb else (fb[0]["i"] if fb else None)
            units_arg.append({"home": home})
        bases_arg = [{"i": b["i"], "pop": b["pop"]} for b in fb]
        up = ssup.round_upkeep(tables, SUPPORT_RATING, bases_arg, units_arg)
        sup_deb = {}
        for b in fb:
            c = up["support_by_base"].get(b["i"], 0)
            deb = 0
            if c > 0:
                before = b["storage"]
                b["storage"] = max(0, before - c)
                deb = before - b["storage"]
                state["support_total"] += c
                state["support_debited"] += deb
            sup_deb[b["i"]] = deb
        events.append({"turn": rnd, "faction": f, "kind": "support",
                       "minerals": up["support_minerals"],
                       "debited": sum(sup_deb.values()),
                       "by_base": {str(k): v for k, v in sorted(up["support_by_base"].items())},
                       "debited_by_base": {str(k): v for k, v in sorted(sup_deb.items())}})
        for b in fb:
            m = ssup.morale_for(tables, SUPPORT_RATING, base_level=BASE_LEVEL)
            b["morale"] = m["name"]
            b["morale_level"] = m["level"]
    state["round_bases"][rnd] = {
        str(b["i"]): {"owner": b["owner"], "name": b["name"], "pop": b["pop"],
                      "box": b.get("box", 0), "storage": b.get("storage", 0),
                      "morale": b.get("morale", ""), "morale_level": b.get("morale_level", -1),
                      "yields": list(b.get("yields", []))}
        for b in w.bases}


def run_pipeline(turns=TURNS, seed=SEED, map_path=DEFAULT_MAP, rules_path=DEFAULT_RULES):
    ng = sonew.build(sonew.DEFAULTS)
    img = sonew.start_image(sonew.DEFAULTS)    # B58: the m289 turn-0 state (18 bases)
    img_sha = hashlib.sha256(img).hexdigest()[:16]
    b41 = ng["digest"][:16]
    rows = sres.load_rows()[1]
    tables = ssup.tables(ssup.load_doc())
    state = {"bases": {}, "round_bases": {}, "tables": tables, "support_total": 0,
             "support_debited": 0}

    def _rs(w, rnd, events, counts):
        if rnd == 0:
            state["start"] = {"year": w.sv.year, "n_bases": len(w.bases),
                              "n_units": len(w.units), "own_player": w.sv.own_player,
                              "factions": sorted({b["owner"] for b in w.bases}),
                              "pop": sum(b["pop"] for b in w.bases)}
        round_start(w, rnd, events, counts, state)

    snaps = []
    with tempfile.TemporaryDirectory(prefix="b53_") as tmpd:
        p = os.path.join(tmpd, "b53_newgame.SAV")
        with open(p, "wb") as fh:
            fh.write(img)
        hooks = {"round_start": _rs,
                 "round_end": lambda w, r, e, c: round_end(w, r, e, c, state)}
        exp = sofp.recorded_expansion(p)   # B65: recorded m289 expansion for the --new pipeline
        res = soai.simulate(p, map_path, rules_path, turns, snapshots=snaps, hooks=hooks,
                            expansion=exp)
    w = res["world"]
    human = w.sv.own_player
    for e in res["events"]:
        if e["kind"] == "discover":
            ti = e["tech_index"]
            e["tech_name"] = rows[ti]["name"] if 0 <= ti < len(rows) else None
            e["tech_valid"] = bool(0 <= ti < len(rows))
    obs = []
    for s in snaps:
        rnd = s["turn"]
        rb = state["round_bases"][rnd]
        facs = {}
        for f in range(8):
            fb = [v for v in rb.values() if v["owner"] == f]
            sf = s["factions"][str(f)]
            facs[str(f)] = {"energy": sf["energy"], "pop": sum(v["pop"] for v in fb),
                            "techs": sf["techs"], "tech": sf["tech"],
                            "bases": sf["bases"], "units": sf["units"]}
        obs.append({"turn": rnd, "year": s["year"], "cur": s["cur"], "factions": facs,
                    "bases": [dict(v, i=int(k)) for k, v in
                              sorted(rb.items(), key=lambda kv: int(kv[0]))],
                    "events": s["events"]})
    trace = {"schema": SCHEMA, "seed": seed, "turns": turns,
             "inputs": {"newgame_b41_digest": b41, "newgame_image": img_sha,
                        "rules": os.path.basename(rules_path),
                        "map": os.path.basename(map_path),
                        "golden": os.path.basename(GOLDEN)},
             "start": state["start"], "observables": obs, "events": res["events"],
             "final": {"year": res["engine"].year, "bases": len(w.bases),
                       "units": len(w.units), "energy": list(w.energy),
                       "techs": list(w.techs), "support_total": state["support_total"],
                       "support_debited": state["support_debited"],
                       "pop": {str(f): sum(b["pop"] for b in w.bases if b["owner"] == f)
                               for f in range(8)}}}
    blob = json.dumps(trace, sort_keys=True, separators=(",", ":"))
    return {"trace": trace, "digest": hashlib.sha256(blob.encode()).hexdigest()[:16],
            "blob": blob, "res": res, "obs": obs, "state": state, "world": w,
            "human": human, "rows": rows, "b41": b41, "img_sha": img_sha}


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def pipe_obs(obs, human):
    out = []
    for o in obs:
        facs = o["factions"]
        out.append({"turn": o["turn"], "year": o["year"],
                    "n_bases": sum(facs[str(f)]["bases"] for f in range(8)),
                    "bases_ours": facs[str(human)]["bases"],
                    "units_ours": facs[str(human)]["units"]})
    return out


def accept(out_path=OUT, turns=TURNS, seed=SEED, map_path=DEFAULT_MAP,
           rules_path=DEFAULT_RULES):
    R = Report()
    R.say("B53  sim.pipeline: integrated turn pipeline (terrain + growth + support/morale "
          "+ research + AI)")
    R.say("     python3 -u -m sim.pipeline --new --turns %d --seed %d" % (turns, seed))
    r = run_pipeline(turns=turns, seed=seed, map_path=map_path, rules_path=rules_path)
    tr, obs, w, rows, human = r["trace"], r["obs"], r["world"], r["rows"], r["human"]
    events = tr["events"]
    st = tr["start"]

    # ---------------- G0: pins + start state ----------------
    pins_ok = (sha16(DEFAULT_RULES) == PINS["rules"] and r["b41"] == PINS["newgame_digest"]
               and r["img_sha"] == PINS["newgame_image"]
               and sha16(DEFAULT_MAP) == PINS["map"] and seed == SEED and turns == TURNS)
    R.say("")
    R.say("G0  pins rules=%s map=%s b41=%s image=%s seed=%d turns=%d | start year=%s "
          "bases=%s units=%s human=%s factions=%s"
          % (sha16(DEFAULT_RULES), sha16(DEFAULT_MAP), r["b41"], r["img_sha"], seed, turns,
             st["year"], st["n_bases"], st["n_units"], st["own_player"], st["factions"]))
    R.gate("G0 pins + start", pins_ok and st["year"] == 2150 and st["n_bases"] == 18
           and st["n_units"] == 67 and st["own_player"] == 3
           and st["factions"] == [1, 2, 3, 4, 5, 6, 7] and tr["schema"] == SCHEMA,
           "alpha sha256[:16] %s and map sha256[:16] %s pinned; B41 digest %s and B58 start "
           "image sha %s pinned; 2150 / 18 bases (m289 turn-0) / 67 units / human 3 / 7 factions"
           % (PINS["rules"], PINS["map"], r["b41"], r["img_sha"]))

    # ---------------- G1: 50-turn observable shape + table ----------------
    yrs_ok = (len(obs) == turns and [o["year"] for o in obs] ==
              list(range(st["year"] + 1, st["year"] + turns + 1)))
    keys = ("energy", "pop", "techs", "tech", "bases", "units")
    shape_ok = True
    for o in obs:
        if set(o["factions"]) != {str(f) for f in range(8)}:
            shape_ok = False
        for f in range(8):
            sf = o["factions"][str(f)]
            if not all(k in sf for k in keys):
                shape_ok = False
            fb = [b for b in o["bases"] if b["owner"] == f]
            if sf["bases"] != len(fb) or sf["pop"] != sum(b["pop"] for b in fb):
                shape_ok = False
        for b in o["bases"]:
            if not all(k in b for k in ("pop", "box", "storage", "morale",
                                        "morale_level", "yields")):
                shape_ok = False
    R.say("")
    R.say("G1  per-turn observables (f:e/p/t/b/u = energy/pop/techs/bases/units; events):")
    for o in obs:
        facs = o["factions"]
        parts = ["%d:%d/%d/%d/%d/%d" % (f, facs[str(f)]["energy"], facs[str(f)]["pop"],
                                        facs[str(f)]["techs"], facs[str(f)]["bases"],
                                        facs[str(f)]["units"]) for f in range(1, 8)]
        ev = {}
        for e in o["events"]:
            ev[e["kind"]] = ev.get(e["kind"], 0) + 1
        R.say("  t=%02d y=%d  %s  ev=%s"
              % (o["turn"] + 1, o["year"], " ".join(parts),
                 {k: v for k, v in sorted(ev.items()) if k in
                  ("grow", "discover", "found", "complete", "queue", "support")}))
    R.gate("G1 50-turn observable shape", yrs_ok and shape_ok and tr["final"]["year"] == 2200,
           "%d turns %d -> %d; 8 factions x (energy/pop/techs/bases/units) every turn; "
           "per-base pop/box/storage/morale/yields present; faction pop is the sum of its "
           "base pops (derived observable consistency, not an engine field)"
           % (len(obs), st["year"], tr["final"]["year"]))

    # ---------------- G2: terrain wiring ----------------
    def _expected(b):
        """Independent recomputation of the base tile's yields from the save's grid cell
        (does NOT call pipeline.yields_of, so a bug in that helper is caught here)."""
        c = w.sv.tile(b["x"], b["y"])
        t = ster.Tile(elev=c[0] >> 5, rain=(c[0] & 0x18) >> 3, class5=c[5] >> 6,
                      mask=struct.unpack_from("<I", c, 8)[0] | 0x1,
                      features=struct.unpack_from("<I", c, 12)[0], owner=b["owner"])
        y = ster.yields(t, special=0, extra=0, base=tuple(b.get("facilities", ())),
                        cap=True, mirrors=0, adv_eco=False)
        return [int(y[0]), int(y[1]), int(y[2])]

    mism = [b["name"] for b in w.bases
            if _expected(b) != b.get("yields") or b.get("gross") != b["yields"][2]
            or b.get("d0") != b["yields"][1] or b.get("cc") != b["yields"][0]]
    rec_b = [b for b in w.bases if tuple(b.get("yields", ())) == (3, 2, 2)]
    rival_y = None
    if rec_b:
        t = tile_of(w.sv, rec_b[0]["x"], rec_b[0]["y"], rec_b[0]["owner"])
        rival_y = tuple(ster.yields(t, special=0, extra=0, base=None, cap=True,
                                    mirrors=0, adv_eco=False)[:3])
    R.say("")
    R.say("G2  terrain: %d bases, %d at the recycling-bonus yields (3,2,2), mismatches %s; "
          "same tile without the facility bitmap -> %s"
          % (len(w.bases), len(rec_b), mism, rival_y))
    R.gate("G2 terrain yields wiring", not mism and len(rec_b) == REC_BASES
           and rival_y == (2, 1, 1),
           "every base's yields/gross(+0xfc)/income(+0xd0)/cc equal an independent "
           "sim.terrain.yields recomputation on its save tile; exactly %d recycling bases "
           "(3,2,2) vs (2,1,1) with the same parameters and base=None" % REC_BASES)

    # ---------------- G3: growth events ----------------
    grow = [e for e in events if e["kind"] == "grow"]
    founds = [e for e in events if e["kind"] == "found"]
    losses = [e for e in events if e["kind"] in ("starve", "destroy")]
    starves = [e for e in events if e["kind"] == "starve"]
    grow_ok = all(e["pop_after"] == e["pop_before"] + 1 and e["box_after"] == e["cc"]
                  and e["factor"] == (10 if e["faction"] == human else 9)
                  for e in grow)
    human_grow = sum(1 for e in grow if e["faction"] == human)
    pop_delta = sum(e["pop_after"] - e["pop_before"] for e in grow)
    pop_final = sum(tr["final"]["pop"].values())
    pop_acct = pop_final - st["pop"] == pop_delta + len(founds) - len(losses)
    R.say("")
    R.say("G3  growth: %d grow events (%d human, factor 10), pop total %d -> %d "
          "(grow delta %d + %d founds), step law holds on all %s; first: %s"
          % (len(grow), human_grow, st["pop"], pop_final, pop_delta, len(founds), grow_ok,
             {k: grow[0][k] for k in ("turn", "faction", "base", "pop_before",
                                      "pop_after", "factor", "cc")} if grow else None))
    R.gate("G3 growth events", len(grow) >= 1 and human_grow >= 1 and grow_ok
           and pop_acct and not starves,
           "%d pop increments via sim.growth.step (human factor 10 on %d events, AI factor 9; "
           "box_after == cc); pop accounting final-start %d == grow delta %d + %d founds "
           "- %d destroys; zero starve events"
           % (len(grow), human_grow, pop_final - st["pop"], pop_delta, len(founds),
              len(losses)))

    # ---------------- G4: research discoveries ----------------
    disc = [e for e in events if e["kind"] == "discover"]
    name_ok = all(e.get("tech_valid") and 0 <= e["tech_index"] < len(rows)
                  and e["tech_name"] == rows[e["tech_index"]]["name"] for e in disc)
    disc_by_f = {f: sum(1 for e in disc if e["faction"] == f) for f in range(8)}
    disc_facs = sum(1 for f in range(8) if disc_by_f[f] > 0)
    techs_ok = all(disc_by_f[f] == tr["final"]["techs"][f] for f in range(8))
    R.say("")
    R.say("G4  research: %d discoveries %s; per-faction %s == final techs %s; "
          "names valid %s"
          % (len(disc), [(e["faction"], e["turn"], e.get("tech_name")) for e in disc[:6]],
             disc_by_f, tr["final"]["techs"], name_ok))
    R.gate("G4 research discoveries", len(disc) == DISC_COUNT and disc_facs == DISC_FACTIONS
           and name_ok and techs_ok,
           "exactly %d discover events across %d factions, every tech_index named from "
           "sim.research.load_rows() and equal to the techs advanced"
           % (DISC_COUNT, DISC_FACTIONS))

    # ---------------- G5: support/morale ----------------
    sup = [e for e in events if e["kind"] == "support"]
    sup_total = sum(e["minerals"] for e in sup)
    sup_debited = sum(e["debited"] for e in sup)
    sup_sum_ok = all(e["minerals"] == sum(e["by_base"].values())
                     and e["debited"] == sum(e["debited_by_base"].values())
                     and e["debited"] <= e["minerals"] for e in sup)
    charged = sum(1 for e in sup for v in e["by_base"].values() if v > 0)
    stor_ok = all(b["storage"] >= 0 for o in obs for b in o["bases"])
    mor_ok = all(b["morale"] == "Green" and b["morale_level"] == 1
                 for o in obs for b in o["bases"])
    R.say("")
    R.say("G5  support/morale: %d support rows, %d charged base-rounds, minerals charged %d, "
          "storage actually debited %d, storage >= 0 %s, morale all Green(level 1) %s"
          % (len(sup), charged, sup_total, sup_debited, stor_ok, mor_ok))
    R.gate("G5 support/morale", len(sup) == SUP_ROWS and charged == SUP_CHARGED
           and sup_total == SUP_CHARGE and sup_debited == SUP_DEBITED
           and sup_debited > 0 and sup_debited <= sup_total
           and sup_sum_ok and stor_ok and mor_ok,
           "#SOCSUPPORT rating 0: %d rows, %d charged base-rounds, %d minerals charged, "
           "%d actually debited from storage (floor 0), morale_for(level 1) == Green everywhere"
           % (len(sup), charged, sup_total, sup_debited))

    # ---------------- G6: SLICE SCORE vs B45 baseline ----------------
    golden = soplay.load_golden(GOLDEN)
    gobs = soplay.golden_obs(golden)
    pobs = pipe_obs(obs, human)
    sc, div = soplay.score(pobs, gobs)
    rival = [dict(x) for x in pobs]
    ridx = sc                                    # first divergent turn (0-based) -> golden
    if ridx < len(rival):
        for k in ("n_bases", "bases_ours", "units_ours"):
            rival[ridx][k] = gobs[ridx][k]
    sc_r, _ = soplay.score(rival, gobs)
    R.say("")
    R.say("G6  SLICE SCORE=%d (pipeline loop baseline %d; no human slot)  %s  | first-divergent-turn golden-"
          "aligned rival -> %d"
          % (sc, BASELINE, soplay.div_str(div), sc_r))
    R.gate("G6 SLICE SCORE >= B45 baseline", sc == BASELINE and sc == 17
           and div == {"turn": 18, "field": "units_ours", "sim": 6, "golden": 5}
           and sc_r > sc,
           "score %d == baseline %d (%s); the comparator is live: lifting turn %d to the "
           "loaded golden row %s raises the score to %d (a one-turn regression still fails)"
           % (sc, BASELINE, soplay.div_str(div), sc + 1,
              (gobs[sc]["n_bases"], gobs[sc]["bases_ours"], gobs[sc]["units_ours"]), sc_r))

    # ---------------- G7: determinism ----------------
    r2 = run_pipeline(turns=turns, seed=seed, map_path=map_path,
                      rules_path=rules_path)
    R.say("")
    R.say("digest %s / %s  (%d B trace blob; image sha %s / %s)"
          % (r["digest"], r2["digest"], len(r["blob"]), r["img_sha"], r2["img_sha"]))
    R.gate("G7 determinism", r2["digest"] == r["digest"] and r2["blob"] == r["blob"]
           and r2["img_sha"] == r["img_sha"],
           "two in-process builds give identical trace digest %s (%d B) and image sha %s"
           % (r["digest"], len(r["blob"]), r["img_sha"]))

    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        R.say("FAIL B53: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc = 1
    else:
        R.say("PASS B53: %d/%d gates  digest %s" % (n_ok, n_all, r["digest"]))
        rc = 0
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return rc


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.pipeline")
    ap.add_argument("--new", action="store_true", help="start from the B41 new-game state")
    ap.add_argument("--turns", type=int, default=TURNS)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--map", dest="map_path", default=DEFAULT_MAP)
    ap.add_argument("--rules", default=DEFAULT_RULES)
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args(argv)
    return accept(out_path=args.out, turns=args.turns, seed=args.seed,
                  map_path=args.map_path, rules_path=args.rules)


if __name__ == "__main__":
    sys.exit(main())

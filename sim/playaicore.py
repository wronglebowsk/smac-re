"""sim.playaicore - rung B94 (slice P52): the B90 founding law wired into the play loop.

`LawExpansion` is a drop-in `sim.ai.simulate(..., expansion=...)` object (the
B59 hook) that replaces the recorded m289 FOUND/DESTROY stream with the decoded
B90 hub founding law applied to the LIVE loop state every round, before the AI
phases:

  * a Colony Pod (design-table name `Colony Pod`, standing for the decoded plan
    byte local_48 == 8, shard_014.c:7200) at its own tile asks the decoded
    B90 25-ring site chooser (`aifoundcore.site_chooser` = podscan.scan_esi);
  * `aifoundcore.found_predicate(8, esi)` (colony plan AND esi == 0, own tile)
    -> founder at the pod's own tile (World.new_base + B35 founder signature,
    pod removed, event carries esi/predicate/legal/count_before);
  * esi 1..8 -> continue; esi >= 9 -> walk (B14 walk_target + declared 2-tile
    _step_pod); esi None -> no dispatch (the B44 loop's shape).

The per-round n_bases series is `len(w.bases)` read from the live world — it is
COMPUTED by the law run and is never read from a trace's n_bases column.

DECLARED UNMODELED: plan byte stood in for by the design name; startup
placement (FUN_0059ce10 caps 3/4/5) decoded but not run; no RNG is modeled
(B90: FUN_0055f650 has zero CRT/LCG references); the human slot is the B66
human model; no destroys are produced by the law mode.  No box, /proc, gdb or
game-binary load.
"""
import hashlib
import json
import os
import tempfile
from collections import Counter

from . import ai as soai
from . import aifoundcore as afc
from . import humanparity as sohp
from . import newgame as sonew
from . import play as sop
from . import podscan as sops

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FORCED30 = os.path.join(ROOT, "evidence", "trace_b82a.jsonl")
FORCED30B = os.path.join(ROOT, "evidence", "trace_b82b.jsonl")
FORCED50 = os.path.join(ROOT, "evidence", "trace_b88a.jsonl")
FORCED50B = os.path.join(ROOT, "evidence", "trace_b88b.jsonl")
GOLDEN = sop.GOLDEN
SAV = sop.DEFAULT_SAV
SHARD14 = afc.SHARD14
SHARD15 = afc.SHARD15
SCHEMA = "smac-playai/1"
MODES = ("new", "sav")
TURNS30, TURNS50 = 30, 50
PINS = {
    "forced30": "e4bf6767cc3168ec", "forced30b": "f31ddcfcd3f649be",
    "forced50": "53605b446190f342", "forced50b": "812c486a6280db34",
    "m289": "0af0c4bdce180038", "sav": "74d0f44ab9b9290b",
    "shard14": "f2d37c1231a38f1b", "shard15": "fcfcc641560d1d64",
}
PRIMARY_DIGESTS = {"new": "60350ca38ad13e3d", "sav": "dc80dd91bdec42ad"}  # sim.play 30-turn m289
SCORE_LITERALS = (30, 30)
TRACE_PATHS = {"forced30": FORCED30, "forced30b": FORCED30B,
               "forced50": FORCED50, "forced50b": FORCED50B,
               "m289": GOLDEN, "sav": SAV, "shard14": SHARD14, "shard15": SHARD15}


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def load_forced(path):
    """Recorded forced-seed trace -> (rows, obs) where obs is the B45 comparator shape."""
    raw = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    if not raw or raw[0].get("type") != "start":
        raise ValueError("not a recorded start trace: %s" % path)
    hdr, obs = raw[0], []
    for r in raw[1:]:
        sa = r["state_after"]
        obs.append({"turn": r["turn"], "year": r["year_after"],
                    "n_bases": sa["n_bases"], "bases_ours": sa["bases_ours"],
                    "units_ours": sa["units_ours"]})
    return {"hdr": hdr, "rows": raw[1:], "obs": obs,
            "nb": [o["n_bases"] for o in obs]}


def _legal(g, x, y, occ):
    return (0 <= x < g.W and 0 <= y < g.H and g.catflag(x, y) == 0
            and not g.blocked(x, y) and (x, y) not in occ and g.val(x, y) > 0)


class LawExpansion:
    """B90 hub founding law applied to the live loop's colony pods each round."""

    def __init__(self):
        self.series = []          # n_bases after each round (len(w.bases))
        self.events = []          # law founding events (round, faction, x, y, esi, ...)
        self.calls = Counter()    # decoded-law telemetry: chooser / predicate / decision

    def apply_round(self, w, rnd, events, counts):
        occ = w.occupants()
        for f in range(8):
            if f == w.sv.own_player:
                continue
            pods = [u for u in w.units if u["owner"] == f
                    and w.type_name(u["type"]) == "Colony Pod"]
            for u in pods:
                if u.get("target") is not None and (u["x"], u["y"]) == u["target"]:
                    u["target"] = None
                case = 8 if w.type_name(u["type"]) == "Colony Pod" else 0
                esi = afc.site_chooser(w.grid, u["x"], u["y"], occ)
                self.calls["chooser"] += 1
                pred = afc.found_predicate(case, esi) if esi is not None else False
                self.calls["predicate"] += 1
                dec = afc.decision(case, esi) if esi is not None else None
                if esi is not None:
                    self.calls["decision"] += 1
                if dec is not None and dec[0] == "found":
                    fac, x, y = f, u["x"], u["y"]
                    legal = _legal(w.grid, x, y, occ)
                    ev = {"turn": rnd, "faction": fac, "kind": "found", "x": x, "y": y,
                          "esi": esi, "case": case, "predicate": bool(pred),
                          "legal": bool(legal), "count_before": len(w.bases),
                          "unit_type": w.type_name(u["type"])}
                    events.append(ev)
                    self.events.append(ev)
                    w.bases.append(w.new_base(fac, x, y))
                    occ.add((x, y))
                    w.units.remove(u)
                    counts[f]["found"] += 1
                    continue
                if dec is not None and dec[0] == "walk":
                    u["target"] = sops.walk_target(u["x"], u["y"], esi, w.W, w.H)
                    counts[f]["walk"] += 1
                elif dec is not None and dec[0] == "continue":
                    counts[f]["continue"] += 1
                elif dec is not None:
                    counts[f]["msg"] += 1
                if u.get("target") is not None:
                    tx, ty = u["target"]
                    soai._step_pod(u, tx, ty, w.W, w.H)
                    if (u["x"], u["y"]) == (tx, ty):
                        u["target"] = None
        self.series.append(len(w.bases))


def run_mode(mode, turns=TURNS50):
    """Play the loop in one mode with LawExpansion; returns obs/series/events/trace digest."""
    exp = LawExpansion()
    snaps = []
    if mode == "new":
        ng = sonew.build(sonew.DEFAULTS)
        img = sonew.start_image(sonew.DEFAULTS)
        img_sha = hashlib.sha256(img).hexdigest()[:16]
        with tempfile.TemporaryDirectory(prefix="b94_") as tmpd:
            p = os.path.join(tmpd, "b94_newgame.SAV")
            with open(p, "wb") as fh:
                fh.write(img)
            slot = sohp.human_model(p)
            res = soai.simulate(p, sop.DEFAULT_MAP, sop.DEFAULT_RULES, turns,
                                snapshots=snaps, expansion=exp, slot_hook=slot)
    else:
        img_sha = None
        slot = sohp.human_model(SAV)
        res = soai.simulate(SAV, sop.DEFAULT_MAP, sop.DEFAULT_RULES, turns,
                            snapshots=snaps, expansion=exp, slot_hook=slot)
    w = res["world"]
    for s in snaps:
        s["human"] = w.sv.own_player
    obs = sop.trace_obs(snaps)
    trace = {"schema": sop.SCHEMA, "mode": mode, "turns": turns,
             "expansion": "b90-law", "observables": snaps, "events": res["events"],
             "start": {"year": w.sv.year, "n_bases": w.sv.n_bases, "own_player": w.sv.own_player}}
    blob = json.dumps(trace, sort_keys=True, separators=(",", ":"))
    start = snaps[0] if snaps else None
    return {"mode": mode, "turns": turns, "snaps": snaps, "obs": obs, "exp": exp,
            "series": list(exp.series), "events": list(exp.events),
            "calls": dict(exp.calls), "img_sha": img_sha,
            "start_year": w.sv.year, "start_nb": w.sv.n_bases,
            "start_own": w.sv.own_player,
            "digest": hashlib.sha256(blob.encode()).hexdigest()[:16],
            "snap0": start}


def score_obs(sim_obs, gold_obs):
    """Direct B45 comparator call (binding for the G4 mutant)."""
    return sop.score(sim_obs, gold_obs, fields=sop.FIELDS)


def snap_nb(snaps):
    return [sum(s["factions"][str(f)]["bases"] for f in range(8)) for s in snaps]


def first_div(series, gold_nb):
    """First index where a computed n_bases series differs from a golden series."""
    for i in range(min(len(series), len(gold_nb))):
        if series[i] != gold_nb[i]:
            return {"turn": i + 1, "field": "n_bases", "sim": series[i],
                    "golden": gold_nb[i]}
    return None


def law_table(led):
    """The decoded B90 law table: byte anchors + executable predicate/chooser parity."""
    a = afc.anchor_report()
    keys = ("plan_load", "plan8_pred", "ring_loop", "ring_tables", "founder_call",
            "own_tile", "rand_mod3", "slot8", "score", "scan_420", "start_founder",
            "startup_tuple_ok", "hc_caps", "aa_ai_leg", "aa_crt", "aa_lcg", "aa_order")
    lt: dict = {k: bool(a.get(k)) for k in keys}
    lt["b55_rng"] = a["b55_rng"]
    lt["b55_len"] = a["b55_len"]
    lt["b59_len"] = a["b59_len"]
    lt["baa_len"] = a["baa_len"]
    lt["startup_parsed"] = [list(t) for t in a["startup_parsed"]]
    lt["caps"] = [t[3] for t in a["startup_parsed"]]
    lt["predicate"] = {"8,0": afc.found_predicate(8, 0), "8,1": afc.found_predicate(8, 1),
                       "2,0": afc.found_predicate(2, 0), "8,9": afc.found_predicate(8, 9)}
    lt["decision"] = {"8,0": list(afc.decision(8, 0)), "8,1": list(afc.decision(8, 1)),
                      "8,9": list(afc.decision(8, 9)), "2,0": list(afc.decision(2, 0))}
    probe = afc.chooser_probe(led)
    lt["chooser"] = {"sample": probe["sample"], "mism": probe["mism"],
                     "diff": probe["diff"], "diff_ok": probe["diff_ok"]}
    return lt


def regression():
    """B45/B66 m289 primary scoreboard re-measured in both modes."""
    out = {}
    for mode in MODES:
        r = sop.play(mode, turns=TURNS30)
        obs = sop.trace_obs(r["snaps"])
        g = sop.load_golden(sop.GOLDEN)
        sc, dv = sop.score(obs, sop.golden_obs(g))
        out[mode] = {"score": sc, "div": dv, "digest": r["digest"],
                     "nb": [o["n_bases"] for o in obs]}
    out["literals"] = (sop.SCORE_NEW, sop.SCORE_SAV)
    out["golden_nb"] = list(sop.GOLDEN_NB)
    return out


def build_all():
    """One independent build: pins, law table, law runs (30/50 both modes), scores, regression."""
    pins = {k: sha16(TRACE_PATHS[k]) for k in PINS}
    f30, f30b = load_forced(FORCED30), load_forced(FORCED30B)
    f50, f50b = load_forced(FORCED50), load_forced(FORCED50B)
    g289 = sop.load_golden(GOLDEN)
    obs289 = sop.golden_obs(g289)
    led = afc.start_ledger(SAV)
    lt = law_table(led)
    runs = {}
    for mode in MODES:
        r30 = run_mode(mode, TURNS30)
        r50 = run_mode(mode, TURNS50)
        runs[mode] = {"r30": r30, "r50": r50}
    scores = {}
    for mode in MODES:
        r30, r50 = runs[mode]["r30"], runs[mode]["r50"]
        s30, d30 = score_obs(r30["obs"], f30["obs"])
        s50, d50 = score_obs(r50["obs"], f50["obs"])
        sm, dm = score_obs(r30["obs"], obs289)
        scores[mode] = {"forced30": {"score": s30, "div": d30},
                        "forced50": {"score": s50, "div": d50},
                        "m289": {"score": sm, "div": dm}}
    reg = regression()
    table = {
        "schema": SCHEMA,
        "pins": pins,
        "law": lt,
        "runs": {m: {"new30_digest": runs[m]["r30"]["digest"],
                     "new50_digest": runs[m]["r50"]["digest"],
                     "series30": runs[m]["r30"]["series"],
                     "series50": runs[m]["r50"]["series"],
                     "events": [[e["turn"], e["faction"], e["x"], e["y"], e["esi"],
                                 e["predicate"], e["legal"], e["count_before"]]
                                for e in runs[m]["r30"]["events"]],
                     "calls": runs[m]["r30"]["calls"],
                     "img_sha": runs[m]["r30"]["img_sha"]} for m in MODES},
        "scores": scores,
        "regression": {"new": {"score": reg["new"]["score"], "digest": reg["new"]["digest"]},
                       "sav": {"score": reg["sav"]["score"], "digest": reg["sav"]["digest"]},
                       "literals": list(reg["literals"]),
                       "golden_nb": reg["golden_nb"]},
    }
    dg, nb = digest_of(table)
    return {"pins": pins, "f30": f30, "f30b": f30b, "f50": f50, "f50b": f50b,
            "g289": g289, "obs289": obs289, "lt": lt, "runs": runs, "scores": scores,
            "reg": reg, "table": table, "digest": dg, "nbytes": nb}


def write_primary_scores(src_paths=None):
    """Static guard: the B94 modules never assign the primary scoreboard pins."""
    import re
    here = os.path.dirname(os.path.abspath(__file__))
    paths = src_paths or [os.path.join(here, "playai.py"),
                          os.path.join(here, "playaicore.py")]
    hits = 0
    for p in paths:
        src = open(p, encoding="utf-8").read()
        hits += len(re.findall(r"\bSCORE_(?:NEW|SAV)\s*=(?!=)", src))
    return hits


def digest_of(table):
    blob = json.dumps(table, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(blob.encode()).hexdigest()[:16], len(blob)

"""sim.board2core - rung B91 (slice P49): pure pieces of campaign board v2.

Loads the four pinned recorded traces, runs the modeled sim.play timeline once per mode
(50 turns), scores each golden through the B45 comparator (sim.play.score), and recomputes
the B84 band summary live through sim.bandwork.  No new scoring law, no new golden.
"""
import hashlib
import json
import os

from . import bandwork as bw
from . import play as sop
from .golden50core import check_rows, load_trace50, obs_of, sha16

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA = "smac-board2/1"
FIELDS = sop.FIELDS
MODES = ("new", "sav")
TURNS = 50
START = {"year": 2150, "n_bases": 18, "bases_ours": 1, "units_ours": 6, "player": 3}

GOLDENS = (
    {"id": "m289", "label": "m289 30t", "path": "evidence/trace_m289_20261110_071759.jsonl",
     "sha16": "0af0c4bdce180038", "tag": "m289", "seed": 137844099, "turns": 30,
     "role": "primary", "ratchet": True},
    {"id": "b70_50t", "label": "trace_b70_50t 50t", "path": "evidence/trace_b70_50t.jsonl",
     "sha16": "7e9a0c60b2b30c43", "tag": "b70", "seed": 1610377107, "turns": 50,
     "role": "secondary", "ratchet": False},
    {"id": "b82a", "label": "b82a forced-seed 30t", "path": "evidence/trace_b82a.jsonl",
     "sha16": "e4bf6767cc3168ec", "tag": "b82a", "seed": 1018183755, "turns": 30,
     "role": "forced-seed", "ratchet": False},
    {"id": "b82b", "label": "b82b forced-seed 30t", "path": "evidence/trace_b82b.jsonl",
     "sha16": "f31ddcfcd3f649be", "tag": "b82b", "seed": 327814152, "turns": 30,
     "role": "forced-seed", "ratchet": False},
)

_NDIV = {"turn": 6, "field": "n_bases", "sim": 18, "golden": 19}
_FDIV = {"turn": 7, "field": "n_bases", "sim": 19, "golden": 18}
EXPECT = {
    "m289": {"new": {"score": 30, "div": None}, "sav": {"score": 30, "div": None}},
    "b70_50t": {"new": {"score": 5, "div": dict(_NDIV)},
                "sav": {"score": 5, "div": dict(_NDIV)}},
    "b82a": {"new": {"score": 6, "div": dict(_FDIV)},
             "sav": {"score": 6, "div": dict(_FDIV)}},
    "b82b": {"new": {"score": 6, "div": dict(_FDIV)},
             "sav": {"score": 6, "div": dict(_FDIV)}},
}
BAND_DIGEST = "858fc50b0870dd2b"
BAND_PIN = {
    "counts": {"agreement": 129, "in_band": 31, "out_of_band": 40},
    "leading_in_band_turns": 30,
    "first_out": {"turn": 31, "field": "n_bases", "value": 23, "lo": 24, "hi": 24,
                  "n": 1, "direction": "below", "gap": 1, "boundary": 24},
    "last_out": {"turn": 50, "field": "units_ours", "value": 9, "lo": 5, "hi": 5,
                 "n": 1, "direction": "above", "gap": 4, "boundary": 5},
    "out_turns": list(range(31, 51)),
}
WORK_PIN = [
    {"rank": 1, "field": "n_bases", "first_turn": 31, "last_turn": 50, "cells": 20,
     "direction": "below", "max_gap": 9, "total_gap": 79},
    {"rank": 2, "field": "units_ours", "first_turn": 31, "last_turn": 50, "cells": 20,
     "direction": "above", "max_gap": 4, "total_gap": 57},
]
DIGEST_PIN = "4bf04dc2a609cf41"


def load_traces():
    """Read + pin all four recorded traces -> list of dicts with header, obs, violations."""
    out = []
    for g in GOLDENS:
        p = os.path.join(ROOT, g["path"])
        tr = load_trace50(p)
        out.append({
            "id": g["id"], "sha16": sha16(p), "tag": tr["tag"], "seed": tr["seed"],
            "turns": tr["turns"], "load": tr["load"],
            "start": {k: tr["state"][k] for k in START},
            "rows": len(tr["rows"]), "obs": obs_of(tr), "violations": check_rows(tr),
            "years": [r["year_after"] for r in tr["rows"]],
        })
    return out


def measure(sim_obs, gold_obs):
    """Exact score/divergence of a modeled timeline against a golden: the B45 comparator."""
    return sop.score(sim_obs, gold_obs, fields=FIELDS)


def div_str(div):
    if div is None:
        return "none"
    return "turn %d: %s sim %s != golden %s" % (div["turn"], div["field"],
                                                div["sim"], div["golden"])


def model_obs():
    """One modeled sim.play timeline per mode (50 turns, fresh run)."""
    out = {}
    for m in MODES:
        r = sop.play(m, turns=TURNS)
        out[m] = {"obs": sop.trace_obs(r["snaps"]), "digest": r["digest"]}
    return out


def band_summary():
    """Recompute the B84 band classification live from the B79 same-start band artifact."""
    b79 = bw.build_b79()
    parsed = json.loads(b79["blob"])
    modes = {}
    for m in MODES:
        c = bw.classify(b79["obs"][m], parsed)
        modes[m] = {
            "counts": c["counts"], "leading_in_band_turns": c["leading_in_band_turns"],
            "out_turns": c["out_turns"], "in_band_clean": c["in_band_clean"],
            "first_out": c["out_of_band_cells"][0] if c["out_turns"] else None,
            "last_out": c["out_of_band_cells"][-1] if c["out_turns"] else None,
        }
    work = bw.worklist(bw.classify(b79["obs"]["new"], parsed)["out_of_band_cells"])
    wl = [{k: g[k] for k in ("rank", "field", "first_turn", "last_turn", "cells",
                             "direction", "max_gap", "total_gap")} for g in work]
    return {
        "b79_digest": b79["digest"], "b79_schema": parsed["schema"],
        "fields": parsed["fields"], "n_turns": len(parsed["band"]),
        "cells": len(parsed["band"]) * len(parsed["fields"]),
        "modes": modes, "worklist": wl,
    }


def policy_of():
    """Scoreboard policy: m289 primary ratcheted 30/30; 50t and forced-seed reported."""
    return {"primary": "m289", "primary_score_new": 30, "primary_score_sav": 30,
            "ratchet": ["m289"], "reported": ["b70_50t", "b82a", "b82b"],
            "reported_not_ratcheted": True,
            "goldens_sha": {g["id"]: g["sha16"] for g in GOLDENS}}


def build_board():
    """One independent build: fresh trace loads + fresh sim runs + fresh band summary."""
    traces = load_traces()
    sims = model_obs()
    band = band_summary()
    entries = []
    for g, tr in zip(GOLDENS, traces):
        scores = {}
        for m in MODES:
            sc, div = measure(sims[m]["obs"], tr["obs"])
            scores[m] = {"score": sc, "div": div, "div_str": div_str(div)}
        entries.append({
            "id": g["id"], "label": g["label"], "path": g["path"], "sha16": g["sha16"],
            "tag": g["tag"], "seed": g["seed"], "turns": g["turns"],
            "role": g["role"], "ratchet": g["ratchet"], "scores": scores,
        })
    return {
        "schema": SCHEMA, "comparator": "sim.play.score (B45) - no new scoring law",
        "fields": list(FIELDS), "modes": list(MODES), "turns_run": TURNS,
        "sim_digests": {m: sims[m]["digest"] for m in MODES},
        "modes_obs_equal": sims["new"]["obs"] == sims["sav"]["obs"],
        "goldens": entries, "band": band, "policy": policy_of(),
    }


def blob_of(board):
    return json.dumps(board, sort_keys=True, separators=(",", ":"))


def text_digest(lines):
    """sha256[:16] of the rendered board block (the bytes persisted in the evidence file)."""
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()[:16]

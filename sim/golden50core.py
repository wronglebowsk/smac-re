"""sim.golden50core - rung B81 (slice P29): pure pieces of the 50-turn golden mode.

P29-ANS (docs/golden-policy.md) measured that the original's two RNGs are re-seeded from
timeGetTime() at every scene load and neither state is in the .SAV, so a fresh 50-turn run is
an independent sample, not an extension of m289.  B81 pins evidence/trace_b70_50t.jsonl as the
SECONDARY golden (reported, never ratcheted) beside the primary m289 30-turn scoreboard.
No new scoring law: every score is sim.play.score (B45 comparator) over the four fields.
"""
import hashlib
import json

from . import play as sop

FIELDS = sop.FIELDS
FIELDS_PIN = ("year", "n_bases", "bases_ours", "units_ours")
SHA50 = "7e9a0c60b2b30c43"
SEED50 = 1610377107
TURNS50 = 50
TAIL_FROM, TAIL_TO = 31, 50                    # recorded new-ground turns (no separate target)
START50 = {"year": 2150, "n_bases": 18, "bases_ours": 1, "units_ours": 6, "player": 3}
GOLDEN50 = {"tag": "b70", "sha16": SHA50, "seed": SEED50, "turns": TURNS50, "load": None,
            "start_year": 2150, "final_year": 2200}
M289 = {"sha16": "0af0c4bdce180038", "turns": 30, "seed": 137844099, "start_year": 2150,
        "final_year": 2180, "score_new": 30, "score_sav": 30}
SIM50 = {"new": {"score": 5, "div": {"turn": 6, "field": "n_bases", "sim": 18, "golden": 19}},
         "sav": {"score": 5, "div": {"turn": 6, "field": "n_bases", "sim": 18, "golden": 19}}}
M289_VS_50T = {"score": 5, "div": {"turn": 6, "field": "n_bases", "sim": 18, "golden": 19},
               "equal_rows": 10, "rows": 30, "first_mismatch": 6, "prefix_superset": False}
PRIMARY_DIGESTS = {"new": "953df090e2ab3b41", "sav": "cacf0e33cf43875d"}  # sim.play(default) traces
DIGEST_PIN = "37f295086f36d554"                 # sha256(blob)[:16] of the measured artifact
BLOB_BYTES_PIN = 15914                         # len(blob) of the measured artifact
START_FIELDS = ("year", "n_bases", "bases_ours", "units_ours", "player")
ROW_FIELDS = ("n_bases", "bases_ours", "units_ours")
SCHEMA = "smac-golden50/1"


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def load_trace50(path):
    """Generic recorded-run loader: header + per-turn rows (state_before/state_after subset)."""
    raw = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    if not raw or raw[0].get("type") != "start":
        raise ValueError("not a recorded start trace: %s" % path)
    hdr = raw[0]
    rows = []
    for r in raw[1:]:
        sb, sa = r["state_before"], r["state_after"]
        rows.append({"turn": r["turn"], "year_before": r["year_before"],
                     "year_after": r["year_after"],
                     "state_before": {k: sb[k] for k in FIELDS},
                     "state_after": {k: sa[k] for k in FIELDS},
                     "delta": r.get("delta") or {}})
    return {"tag": hdr.get("tag"), "seed": hdr.get("seed"), "turns": hdr.get("turns"),
            "load": hdr.get("load"), "argv": hdr.get("argv"), "state": hdr["state"],
            "rows": rows}


def obs_of(g):
    """Recorded rows as comparator observables (state_after of each turn)."""
    return [{"turn": r["turn"], "year": r["year_after"],
             "n_bases": r["state_after"]["n_bases"],
             "bases_ours": r["state_after"]["bases_ours"],
             "units_ours": r["state_after"]["units_ours"]} for r in g["rows"]]


def check_rows(g):
    """Row-structure violations for one recorded trace (empty list == clean)."""
    v, rows, st = [], g["rows"], g["state"]
    if len(rows) != g["turns"]:
        v.append("rows %d != header turns %r" % (len(rows), g["turns"]))
    h0 = {k: st[k] for k in FIELDS}
    for i, r in enumerate(rows):
        if r["turn"] != i:
            v.append("turn stamp %r at idx %d" % (r["turn"], i))
        if r["year_before"] != st["year"] + i:
            v.append("year_before %r at idx %d" % (r["year_before"], i))
        if r["year_after"] != r["year_before"] + 1:
            v.append("year_after %r at idx %d" % (r["year_after"], i))
        if r["state_after"]["year"] != r["year_after"]:
            v.append("state_after.year %r at idx %d" % (r["state_after"]["year"], i))
        want_before = h0 if i == 0 else rows[i - 1]["state_after"]
        if r["state_before"] != want_before:
            v.append("state_before continuity at idx %d" % i)
        changed = {k for k in FIELDS if r["state_before"][k] != r["state_after"][k]}
        dk = set(r["delta"]) & set(FIELDS)
        if dk != changed:
            v.append("delta keys %s != changed %s at idx %d"
                     % (sorted(dk), sorted(changed), i))
    return v


def perturb(obs, idx, field, delta=1):
    """One-cell perturbation of an observable list (G1 comparator-identity probes)."""
    out = [dict(o) for o in obs]
    out[idx][field] = out[idx][field] + delta
    return out


def sim_score(sim_obs, gold_obs):
    """(score, div) of a modeled timeline against the 50-turn golden (sim.play.score)."""
    return sop.score(sim_obs, gold_obs, fields=FIELDS)


def primary_score(sim_obs, m289_obs):
    """(score, div) of a modeled timeline against the primary m289 30-turn golden."""
    return sop.score(sim_obs, m289_obs, fields=FIELDS)


def m289_vs_50t(m289_obs, obs50):
    """The m289 prefix vs the same 50-turn trace: leading score, equal rows, first mismatch,
    and whether m289 is a prefix superset of the 50-turn trace."""
    sc, div = sop.score(m289_obs, obs50, fields=FIELDS)
    n = min(len(m289_obs), len(obs50))
    eq = sum(1 for i in range(n)
             if all(m289_obs[i][f] == obs50[i][f] for f in FIELDS))
    fm = None
    for i in range(n):
        if any(m289_obs[i][f] != obs50[i][f] for f in FIELDS):
            fm = i + 1
            break
    superset = (len(m289_obs) == 30 and n == 30
                and all(m289_obs[i][f] == obs50[i][f]
                        for i in range(30) for f in FIELDS))
    return {"score": sc, "div": div, "equal_rows": eq, "rows": len(m289_obs),
            "first_mismatch": fm, "prefix_superset": bool(superset)}


def per_turn_rows(obs50, sims, obs289):
    """Join the 50-turn golden row, the m289 prefix row (first 30) and both modeled timelines."""
    rows = []
    for i, g in enumerate(obs50):
        row = {"turn": g["turn"], "year": g["year"],
               "golden": {k: g[k] for k in ROW_FIELDS},
               "m289": ({k: obs289[i][k] for k in ROW_FIELDS} if i < len(obs289) else None),
               "modes": {}}
        for m in sorted(sims):
            s = sims[m][i] if i < len(sims[m]) else None
            row["modes"][m] = (None if s is None
                               else {k: s[k] for k in ROW_FIELDS})
        rows.append(row)
    return rows


def build_table(g50, obs50, obs289, sims, measures):
    """The smac-golden50/1 artifact: pins, policy (ratchet null), scores, per-turn table."""
    st = {k: g50["state"][k] for k in START_FIELDS}
    return {
        "schema": SCHEMA,
        "policy": {"primary": "m289", "primary_turns": 30, "secondary": g50["tag"],
                   "secondary_turns": len(obs50), "ratchet": None,
                   "reported_not_ratcheted": True,
                   "new_ground": "turns %d-%d of the 50-turn trace are recorded new ground: "
                                 "included in the reported leading score, no separate target, "
                                 "never ratcheted" % (TAIL_FROM, TAIL_TO)},
        "window": {"golden_rows": len(obs50), "scored_rows": len(obs50),
                   "tail_from_turn": TAIL_FROM, "tail_to_turn": TAIL_TO,
                   "tail_rows": max(0, len(obs50) - 30)},
        "pins": {"golden50": {"tag": GOLDEN50["tag"], "sha16": GOLDEN50["sha16"],
                              "seed": GOLDEN50["seed"], "turns": GOLDEN50["turns"]},
                 "m289": dict(M289)},
        "fields": list(FIELDS),
        "secondary": {"trace": "trace_b70_50t.jsonl", "sha16": GOLDEN50["sha16"],
                      "turns": len(obs50), "start": st,
                      "years": [obs50[0]["year"], obs50[-1]["year"]], "rows": obs50},
        "scores": measures,
        "table": per_turn_rows(obs50, sims, obs289),
    }


def blob_of(table):
    return json.dumps(table, sort_keys=True, separators=(",", ":"))


def digest_of(table):
    return hashlib.sha256(blob_of(table).encode()).hexdigest()[:16]

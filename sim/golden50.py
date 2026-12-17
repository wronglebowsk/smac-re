"""sim.golden50 - rung B81 (slice P29): the 50-turn golden mode (BUILD_SPINE.md B81).

P29-ANS (docs/golden-policy.md) measured that the original's RNGs are re-seeded from
timeGetTime() at every scene load and neither state is in the .SAV: a fresh 50-turn run is an
independent sample, not an extension of m289.  B81 pins evidence/trace_b70_50t.jsonl (sha16
7e9a0c60b2b30c43, 50 rows, start 2150/18/pl3/1/6) as the SECONDARY golden and keeps the
primary m289 30-turn scoreboard (sim/play.py SCORE_NEW and SCORE_SAV stay 30) untouched.  Prints the
per-turn table (golden vs both modeled modes), the measured scores and the 5 gates; writes a
canonical smac-golden50/1 artifact + digest (ratchet: null - the 50-turn score is reported,
never ratcheted; turns 31-50 are recorded new ground).

  python3 -u -m sim.golden50  ->  PASS B81: <n>/<n> gates  digest <hex16>
  writes evidence/b81_golden50.txt.  Zero box, zero /proc, zero gdb, zero game-binary load.
"""
import argparse
import hashlib
import json
import os
import re
import sys

from . import play as sop
from .golden50core import (BLOB_BYTES_PIN, DIGEST_PIN, FIELDS, FIELDS_PIN, GOLDEN50, M289,
                           M289_VS_50T, PRIMARY_DIGESTS, SCHEMA, SIM50, START50, START_FIELDS,
                           TAIL_FROM, TAIL_TO, TURNS50, blob_of, build_table, check_rows,
                           digest_of, load_trace50, m289_vs_50t, obs_of, perturb,
                           primary_score, sha16, sim_score)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b81_golden50.txt")
TRACE50 = os.path.join(ROOT, "evidence", "trace_b70_50t.jsonl")
MODES = ("new", "sav")
PERTURB = (("year", 12), ("n_bases", 25), ("bases_ours", 33), ("units_ours", 40))


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def model_obs(mode, turns=TURNS50):
    """One modeled sim.play timeline: per-turn observables + trace digest."""
    r = sop.play(mode, turns=turns)
    return {"mode": mode, "obs": sop.trace_obs(r["snaps"]), "digest": r["digest"]}


def primary_run(mode):
    """A fresh run through the PRIMARY default sim.play entry (no turns override, B45 path)."""
    r = sop.play(mode)
    return {"mode": mode, "obs": sop.trace_obs(r["snaps"]), "digest": r["digest"]}


def measure(obs50, obs289, sim_obs):
    """All measured scores (pure: observables in -> numbers out; no new scoring law)."""
    out = {}
    for m in MODES:
        sc, div = sim_score(sim_obs[m], obs50)
        out["%s_vs_50t" % m] = {"score": sc, "div": div}
        psc, pdiv = primary_score(sim_obs[m], obs289)
        out["%s_vs_m289" % m] = {"score": psc, "div": pdiv}
    out["m289_prefix_vs_50t"] = m289_vs_50t(obs289, obs50)
    return out


def writes_primary_scores(src_paths=None):
    """Static guard: the B81 modules never assign the primary scoreboard pins."""
    here = os.path.dirname(os.path.abspath(__file__))
    paths = src_paths or [os.path.join(here, "golden50.py"),
                          os.path.join(here, "golden50core.py")]
    hits = 0
    for p in paths:
        src = open(p, encoding="utf-8").read()
        hits += len(re.findall(r"\bSCORE_(?:NEW|SAV)\s*=(?!=)", src))
    return hits


def build_all():
    """One independent build: fresh trace loads + fresh sim runs -> all measured state."""
    g50 = load_trace50(TRACE50)
    obs50 = obs_of(g50)
    g289 = sop.load_golden(sop.GOLDEN)
    obs289 = sop.golden_obs(g289)
    sims = {m: model_obs(m) for m in MODES}
    sim_obs = {m: sims[m]["obs"] for m in MODES}
    measures = measure(obs50, obs289, sim_obs)
    table = build_table(g50, obs50, obs289, sim_obs, measures)
    return {"g50": g50, "obs50": obs50, "g289": g289, "obs289": obs289, "sims": sims,
            "measures": measures, "table": table, "blob": blob_of(table),
            "digest": digest_of(table)}


def _rowtxt(d):
    return "%2d/%d/%d" % (d["n_bases"], d["bases_ours"], d["units_ours"])


def _eq3(a, b):
    return a is not None and b is not None and all(a[k] == b[k] for k in
                                                  ("n_bases", "bases_ours", "units_ours"))


def evaluate():
    R = Report()
    R.say("B81  sim.golden50: 50-turn golden mode - pinned fresh independent 50-turn trace as the")
    R.say("     SECONDARY golden beside the primary m289 30-turn scoreboard (comparator = "
          "sim.play.score over %s;" % (list(FIELDS),))
    R.say("     no new scoring law; the 50-turn score is reported, never ratcheted; turns 31-50 "
          "are recorded new ground).")
    R.say("UNMODELED: seed-controlled replay (timeGetTime clock seeds); distribution band (B79); "
          "no exact target beyond the 50-turn trace's turns 31-50.")

    st = build_all()
    g50, obs50, g289, obs289 = st["g50"], st["obs50"], st["g289"], st["obs289"]
    sims, measures = st["sims"], st["measures"]
    table, blob, digest = st["table"], st["blob"], st["digest"]

    R.say("")
    R.say("TABLE  turn  year   golden nb/bo/uo   new nb/bo/uo   sav nb/bo/uo   match(new/sav)  m289")
    for row in table["table"]:
        t, g, mn, md = row["turn"], row["golden"], row["m289"], row["modes"]
        marks = "%s/%s" % ("=" if _eq3(g, md["new"]) else "!",
                           "=" if _eq3(g, md["sav"]) else "!")
        m289s = "-" if mn is None else _rowtxt(mn)
        tag = "  <- new ground (31-50)" if t >= 30 else ""
        R.say("    %4d  %4d   %9s     %9s     %9s   %-14s  %s%s"
              % (t + 1, row["year"], _rowtxt(g), _rowtxt(md["new"]),
                 _rowtxt(md["sav"]), marks, m289s, tag))

    # ---------------- G0: pins + 50-turn trace header ----------------
    pin50, pin289 = sha16(TRACE50), sha16(sop.GOLDEN)
    h = g50["state"]
    rowsv = check_rows(g50)
    hdr_ok = (g50["tag"] == GOLDEN50["tag"] and g50["seed"] == GOLDEN50["seed"]
              and g50["turns"] == GOLDEN50["turns"] and g50["load"] is None
              and "--no-orders" in (g50["argv"] or [])
              and all(h[k] == START50[k] for k in START_FIELDS)
              and len(g50["rows"]) == GOLDEN50["turns"]
              and [r["year_before"] for r in g50["rows"]] == list(range(2150, 2200))
              and [r["year_after"] for r in g50["rows"]] == list(range(2151, 2201)))
    m289_years = [o["year"] for o in obs289]
    m289_ok = (pin289 == M289["sha16"] and len(g289["rows"]) == M289["turns"]
               and g289["seed"] == M289["seed"]
               and [r["turn"] for r in g289["rows"]] == list(range(M289["turns"]))
               and [r["year_before"] for r in g289["rows"]] == list(range(2150, 2180))
               and [r["year_after"] for r in g289["rows"]] == list(range(2151, 2181))
               and m289_years == list(range(2151, 2181))
               and all(g289["rows"][i]["n_bases_before"] == g289["rows"][i - 1]["n_bases"]
                       for i in range(1, M289["turns"])))
    fields_ok = tuple(FIELDS) == FIELDS_PIN and tuple(sop.FIELDS) == FIELDS_PIN
    R.say("")
    R.say("G0  trace50 sha16 %s (pin %s) rows %d turn 0..%d years %d..%d hdr tag %s seed %d turns "
          "%d load %r start %d/%d/pl%d/%d/%d violations %d | m289 sha16 %s (pin %s) rows %d "
          "seed %d years %d..%d continuity %s | fields %s"
          % (pin50, GOLDEN50["sha16"], len(g50["rows"]), len(g50["rows"]) - 1,
             g50["rows"][0]["year_before"], g50["rows"][-1]["year_after"], g50["tag"],
             g50["seed"], g50["turns"], g50["load"], h["year"], h["n_bases"],
             h["player"], h["bases_ours"], h["units_ours"], len(rowsv), pin289,
             M289["sha16"], len(g289["rows"]), g289["seed"], m289_years[0], m289_years[-1],
             m289_ok, list(FIELDS)))
    R.gate("G0 pins + 50-turn trace header",
           pin50 == GOLDEN50["sha16"] and hdr_ok and m289_ok and not rowsv and fields_ok,
           "trace_b70_50t sha16 == pin 7e9a0c60b2b30c43; header tag b70 / seed 1610377107 / "
           "turns 50 / load None / --no-orders / start 2150/18/pl3/1/6; 50 rows years "
           "2150->2200, structure violations %d; m289 pin 0af0c4bdce180038 unchanged (30 rows, "
           "turns 0..29, years 2150->2180, n_bases continuity); comparator fields == pinned "
           "four-field window %s" % (len(rowsv), list(FIELDS_PIN)))

    # ---------------- G1: comparator identity ----------------
    n = len(obs50)
    sc0, div0 = sop.score(obs50, obs50, fields=FIELDS)
    self_ok = (sc0 == n and div0 is None)
    pert_ok, pert_lines = True, []
    for field, idx in PERTURB:
        bad = perturb(obs50, idx, field)
        sc, div = sop.score(bad, obs50, fields=FIELDS)
        want = {"turn": idx + 1, "field": field, "sim": obs50[idx][field] + 1,
                "golden": obs50[idx][field]}
        ok = (sc == idx and div == want)
        pert_ok = pert_ok and ok
        pert_lines.append("%s@%d -> %d %s" % (field, idx + 1, sc, div and div["field"]))
    drop = sop.score(obs50[1:], obs50, fields=FIELDS)
    drop_ok = (drop[0] == 0 and drop[1] == {"turn": 1, "field": "turn", "sim": 1, "golden": 0})
    extra = sop.score(obs50 + [dict(obs50[-1], turn=n, year=2201)], obs50, fields=FIELDS)
    extra_ok = (extra[0] == n and extra[1] is None)
    R.say("")
    R.say("G1  self %d/%s | %s | dropped turn 1 -> %d %s | extra trailing row -> %d/%s"
          % (sc0, div0, " | ".join(pert_lines), drop[0], drop[1], extra[0], extra[1]))
    R.gate("G1 comparator identity",
           self_ok and pert_ok and drop_ok and extra_ok,
           "score(50t, 50t) == 50 (%d/%s); one-cell +1 at year, n_bases, bases_ours and "
           "units_ours each stops the score at that turn and names the field (%s); dropping "
           "row 0 is a turn-1 field-turn divergence; an extra trailing row cannot raise the "
           "score past %d" % (sc0, div0, "; ".join(pert_lines), n))

    # ---------------- G2: measured secondary scores ----------------
    s_new, s_sav = measures["new_vs_50t"], measures["sav_vs_50t"]
    m589 = measures["m289_prefix_vs_50t"]
    tail = obs50[30:]
    tail_ok = (len(tail) == TAIL_TO - TAIL_FROM + 1
               and [o["turn"] for o in tail] == list(range(TAIL_FROM - 1, TAIL_TO))
               and [o["year"] for o in tail] == list(range(2181, 2201)))
    g2_ok = (s_new == SIM50["new"] and s_sav == SIM50["sav"]
             and sims["new"]["obs"] == sims["sav"]["obs"]
             and m589 == M289_VS_50T and m589["prefix_superset"] is False
             and len(obs50) == TURNS50 and len(obs289) == M289["turns"] and tail_ok)
    R.say("")
    R.say("G2  new vs 50t %s | sav vs 50t %s | m289 prefix vs 50t score %s div %s equal_rows "
          "%d/%d first_mismatch %s prefix_superset %s | tail rows %d turns %d..%d years "
          "%d..%d"
          % (s_new, s_sav, m589["score"], m589["div"], m589["equal_rows"], m589["rows"],
             m589["first_mismatch"], m589["prefix_superset"], len(tail),
             tail[0]["turn"] + 1, tail[-1]["turn"] + 1, tail[0]["year"], tail[-1]["year"]))
    R.gate("G2 secondary scores",
           g2_ok,
           "sim --new and --sav vs the 50-turn golden == 5 both modes, divergence turn 6 "
           "n_bases sim 18 golden 19 (year 2156), modes agree on all four comparator fields "
           "at every turn; m289 prefix vs the same trace: leading score 5, 10/30 rows equal, "
           "first mismatch turn 6, prefix_superset false (NOT an extension); the 20 tail rows "
           "(turns 31-50, years 2181..2200) are recorded new ground: included in the reported "
           "leading score, no separate target pin")

    # ---------------- G3: primary anchors + no ratchet ----------------
    before_new, before_sav = sop.SCORE_NEW, sop.SCORE_SAV
    prim = {m: primary_run(m) for m in MODES}
    prim_obs = {m: prim[m]["obs"] for m in MODES}
    pn_sc, pn_div = primary_score(prim_obs["new"], obs289)
    ps_sc, ps_div = primary_score(prim_obs["sav"], obs289)
    p_new, p_sav = {"score": pn_sc, "div": pn_div}, {"score": ps_sc, "div": ps_div}
    dig_ok = all(prim[m]["digest"] == PRIMARY_DIGESTS[m] for m in MODES)
    pn_ok = (p_new == {"score": M289["score_new"], "div": None}
             and p_sav == {"score": M289["score_sav"], "div": None}
             and dig_ok and measures["new_vs_m289"] == p_new
             and measures["sav_vs_m289"] == p_sav)
    after_ok = (before_new == sop.SCORE_NEW == M289["score_new"]
                and before_sav == sop.SCORE_SAV == M289["score_sav"])
    writes = writes_primary_scores()
    pol = table["policy"]
    policy_ok = (pol["ratchet"] is None and pol["reported_not_ratcheted"] is True
                 and pol["primary"] == "m289")
    R.say("")
    R.say("G3  fresh sim.play(default) new vs m289 %s digest %s | sav vs m289 %s digest %s | "
          "SCORE_NEW %d -> %d (pin %d) SCORE_SAV %d -> %d (pin %d) | B81 SCORE_ pin text hits "
          "%d | policy ratchet %r"
          % (p_new, prim["new"]["digest"], p_sav, prim["sav"]["digest"], before_new,
             sop.SCORE_NEW, M289["score_new"], before_sav, sop.SCORE_SAV, M289["score_sav"],
             writes, pol["ratchet"]))
    R.gate("G3 primary anchors + no ratchet",
           pn_ok and after_ok and writes == 0 and policy_ok,
           "fresh `sim.play --new/--sav` through the primary default entry (trace digests %s / "
           "%s) score 30/30 vs m289 (div None); SCORE_NEW/SCORE_SAV == 30 before and after the "
           "report; the two B81 modules contain %d textual SCORE_ pin assignments (static guard) "
           "and the runtime pins are unchanged; artifact policy ratchet null (50-turn score "
           "reported, never ratcheted)"
           % (PRIMARY_DIGESTS["new"], PRIMARY_DIGESTS["sav"], writes))

    # ---------------- G4: determinism + artifact ----------------
    st2 = build_all()
    rt = json.loads(blob)
    dec = hashlib.sha256(blob.encode()).hexdigest()[:16]
    sha_ok = (digest == dec == DIGEST_PIN and len(blob) == BLOB_BYTES_PIN)
    det_ok = (st2["blob"] == blob and st2["digest"] == digest)
    rows50 = rt.get("table", [])
    shape_ok = (
        rt == table
        and rt.get("schema") == SCHEMA
        and rt.get("fields") == list(FIELDS_PIN)
        and rt.get("pins") == {"golden50": {"tag": GOLDEN50["tag"], "sha16": GOLDEN50["sha16"],
                                            "seed": GOLDEN50["seed"], "turns": GOLDEN50["turns"]},
                               "m289": dict(M289)}
        and rt.get("secondary", {}).get("sha16") == GOLDEN50["sha16"]
        and rt.get("secondary", {}).get("turns") == TURNS50
        and rt.get("secondary", {}).get("years") == [2151, 2200]
        and rt.get("secondary", {}).get("rows") == obs50
        and rt.get("scores") == measures
        and rt.get("window") == {"golden_rows": 50, "scored_rows": 50, "tail_from_turn": 31,
                                 "tail_to_turn": 50, "tail_rows": 20}
        and len(rows50) == TURNS50
        and all(set(r) == {"turn", "year", "golden", "m289", "modes"}
                and set(r["modes"]) == {"new", "sav"} for r in rows50)
        and rows50[0]["golden"] == {"n_bases": 18, "bases_ours": 1, "units_ours": 6}
        and rows50[-1]["golden"] == {"n_bases": 32, "bases_ours": 1, "units_ours": 5}
        and rows50[29]["m289"] is not None and rows50[30]["m289"] is None
        and rt.get("policy", {}).get("ratchet") is None
        and rt["policy"].get("reported_not_ratcheted") is True
        and rt["policy"].get("new_ground", "").startswith("turns 31-50")
    )
    R.say("")
    R.say("G4  build1 digest %s build2 digest %s blob identical %s | sha256(blob)[:16] %s pin "
          "%s | artifact %s %d B (pin %d) rows %d shape %s"
          % (digest, st2["digest"], st2["blob"] == blob, dec, DIGEST_PIN, rt.get("schema"),
             len(blob), BLOB_BYTES_PIN, len(rows50), shape_ok))
    R.gate("G4 determinism + artifact",
           det_ok and sha_ok and shape_ok,
           "two independent builds (fresh trace loads + fresh sim runs) give the identical "
           "canonical blob: digest %s == sha256(blob)[:16] == pin %s, %d B == pin %d; blob "
           "parses back to the table with pinned shape (schema %s, fields, pins, 50 golden "
           "rows, scores, window tail 20, row 0 golden 18/1/6, row 50 32/1/5, m289 prefix "
           "rows 1-30 only, ratchet null)"
           % (digest, DIGEST_PIN, len(blob), BLOB_BYTES_PIN, SCHEMA))
    return table, digest, R


def accept(out_path=EVID):
    table, digest, R = evaluate()
    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        R.say("FAIL B81: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc = 1
    else:
        R.say("PASS B81: %d/%d gates  digest %s" % (n_ok, n_all, digest))
        rc = 0
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return rc


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.golden50")
    ap.add_argument("--out", default=EVID)
    a = ap.parse_args(argv)
    return accept(out_path=a.out)


if __name__ == "__main__":
    sys.exit(main())

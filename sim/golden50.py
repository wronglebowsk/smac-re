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
from .golden50core import (FIELDS, GOLDEN50, M289, M289_VS_50T, SCHEMA, SIM50, START50,
                           START_FIELDS, TURNS50, blob_of, build_table, check_rows,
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
    m289_ok = (pin289 == M289["sha16"] and len(g289["rows"]) == M289["turns"]
               and g289["seed"] == M289["seed"]
               and g289["rows"][0]["year_before"] == M289["start_year"]
               and g289["rows"][-1]["year_after"] == M289["final_year"])
    R.say("")
    R.say("G0  trace50 sha16 %s (pin %s) rows %d turn 0..%d years %d..%d hdr tag %s seed %d turns "
          "%d load %r start %d/%d/pl%d/%d/%d violations %d | m289 sha16 %s (pin %s) rows %d "
          "seed %d"
          % (pin50, GOLDEN50["sha16"], len(g50["rows"]), len(g50["rows"]) - 1,
             g50["rows"][0]["year_before"], g50["rows"][-1]["year_after"], g50["tag"],
             g50["seed"], g50["turns"], g50["load"], h["year"], h["n_bases"],
             h["player"], h["bases_ours"], h["units_ours"], len(rowsv), pin289,
             M289["sha16"], len(g289["rows"]), g289["seed"]))
    R.gate("G0 pins + 50-turn trace header",
           pin50 == GOLDEN50["sha16"] and hdr_ok and m289_ok and not rowsv,
           "trace_b70_50t sha16 == pin 7e9a0c60b2b30c43; header tag b70 / seed 1610377107 / "
           "turns 50 / load None / --no-orders / start 2150/18/pl3/1/6; 50 rows years "
           "2150->2200, structure violations %d; m289 trace pin 0af0c4bdce180038 unchanged "
           "(30 rows, seed 137844099, years 2150->2180)" % len(rowsv))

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
    g2_ok = (s_new == SIM50["new"] and s_sav == SIM50["sav"]
             and sims["new"]["obs"] == sims["sav"]["obs"]
             and m589 == M289_VS_50T and m589["prefix_superset"] is False
             and len(obs50) == TURNS50 and len(obs289) == M289["turns"])
    R.say("")
    R.say("G2  new vs 50t %s | sav vs 50t %s | m289 prefix vs 50t score %s div %s equal_rows "
          "%d/%d first_mismatch %s prefix_superset %s"
          % (s_new, s_sav, m589["score"], m589["div"], m589["equal_rows"], m589["rows"],
             m589["first_mismatch"], m589["prefix_superset"]))
    R.gate("G2 secondary scores",
           g2_ok,
           "sim --new and --sav vs the 50-turn golden == 5 both modes, divergence turn 6 "
           "n_bases sim 18 golden 19 (year 2156), modes agree on every observable; m289 "
           "prefix vs the same trace: leading score 5, 10/30 rows equal, first mismatch turn 6, "
           "prefix_superset false (NOT an extension); turns 31-50 (20 rows) reported as new "
           "ground, not scored")

    # ---------------- G3: primary anchors + no ratchet ----------------
    before_new, before_sav = sop.SCORE_NEW, sop.SCORE_SAV
    p_new, p_sav = measures["new_vs_m289"], measures["sav_vs_m289"]
    pn_ok = (p_new == {"score": M289["score_new"], "div": None}
             and p_sav == {"score": M289["score_sav"], "div": None})
    after_ok = (before_new == sop.SCORE_NEW == M289["score_new"]
                and before_sav == sop.SCORE_SAV == M289["score_sav"])
    writes = writes_primary_scores()
    pol = table["policy"]
    policy_ok = (pol["ratchet"] is None and pol["reported_not_ratcheted"] is True
                 and pol["primary"] == "m289")
    R.say("")
    R.say("G3  new vs m289 %s | sav vs m289 %s | SCORE_NEW %d -> %d (pin %d) SCORE_SAV %d -> %d "
          "(pin %d) | module SCORE_ pin writes %d | policy ratchet %r"
          % (p_new, p_sav, before_new, sop.SCORE_NEW, M289["score_new"], before_sav,
             sop.SCORE_SAV, M289["score_sav"], writes, pol["ratchet"]))
    R.gate("G3 primary anchors + no ratchet",
           pn_ok and after_ok and writes == 0 and policy_ok,
           "fresh sim.play --new/--sav vs m289 stay 30/30 (div None) and SCORE_NEW/SCORE_SAV "
           "== 30 before and after the report; the B81 modules assign no SCORE_ pin (%d hits); "
           "artifact policy ratchet null (50-turn score reported, never ratcheted)" % writes)

    # ---------------- G4: determinism + artifact ----------------
    st2 = build_all()
    rt = json.loads(blob)
    sha_ok = (digest == hashlib.sha256(blob.encode()).hexdigest()[:16])
    det_ok = (st2["blob"] == blob and st2["digest"] == digest)
    shape_ok = (rt == table and rt["schema"] == SCHEMA and rt["fields"] == list(FIELDS)
                and rt["pins"]["golden50"]["sha16"] == GOLDEN50["sha16"]
                and rt["pins"]["m289"]["sha16"] == M289["sha16"]
                and rt["secondary"]["turns"] == TURNS50 and len(rt["table"]) == TURNS50
                and rt["scores"]["m289_prefix_vs_50t"]["prefix_superset"] is False
                and rt["policy"]["ratchet"] is None and bool(digest))
    R.say("")
    R.say("G4  build1 digest %s build2 digest %s blob identical %s | sha256(blob)[:16] %s | "
          "artifact %s %d B rows %d round-trip %s"
          % (digest, st2["digest"], st2["blob"] == blob,
             hashlib.sha256(blob.encode()).hexdigest()[:16], rt.get("schema"), len(blob),
             len(rt.get("table", [])), rt == table))
    R.gate("G4 determinism + artifact",
           det_ok and sha_ok and shape_ok,
           "two independent builds (fresh trace loads + fresh sim runs) give the identical "
           "canonical blob (digest %s == sha256(blob)[:16]); blob parses back equal to the "
           "table (%s, %d B, 50 per-turn rows, pins and 10/30 m289-prefix record intact) x2"
           % (digest, SCHEMA, len(blob)))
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

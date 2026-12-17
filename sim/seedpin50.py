"""sim.seedpin50 - rung B88 (slice P46): gate the forced-seed 50-turn recordings.

Two fresh 50-turn recordings from m54b_clean with the original's clock seeds forced to
0x12345678 (same gdb hook as B82: break at the five named timeGetTime seed sites on n100)
are compared row-for-row over the canonical B82 G1 row projection (NORM_KEYS, the key set
itself asserted) and each trace file is pinned by sha16; the box-read RNG states (CRT srand
+ LCG 0x999fa0) are printed and gated from the committed gdb logs; and sim.play's exact
score against the pinned 50-turn forced-seed trace is reported in both modes (never
ratcheted - the primary m289 30/30 scoreboard stays untouched).

  python3 -u -m sim.seedpin50  ->  PASS B88: <n>/<n> gates  digest <hex16>
  writes evidence/b88_seedpin50.txt.  Zero box, zero /proc, zero gdb, zero game-binary load.
"""
import hashlib
import json
import os
import re
import sys

from . import play as sop
from .golden50core import perturb, sha16
from . import seedpincore as b82core
from .seedpin50core import (BLOB_BYTES_PIN, DIGEST_PIN, FIELDS, FIELDS_PIN, FORCED_CLOCK,
                            FORCED_HEX, GDB_A, GDB_B, HARNESS_KEYS, HOOK_BPS, HOOK_GDB,
                            HOOK_MEM_READS, M289, MODES, NORM_KEYS, NORM_PIN, PERTURB,
                            PRIMARY_DIGESTS, SCHEMA, SEED_SITES, SHA_A, SHA_B, SHA_GDB_A,
                            SHA_GDB_B, SHA_HOOK, SITES, START, START_FIELDS, START_FULL,
                            STATE_KEYS, TRACE_A, TRACE_B, TURNS, blob_of, build_table,
                            compare_rows, digest_of, harness_diffs, load_raw, norm_rows,
                            parse_gdb, primary_score, score_obs, sim_score, trace_structure)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b88_seedpin50.txt")
SIM50 = {"new": {"score": 6, "div": {"turn": 7, "field": "n_bases", "sim": 19,
                                     "golden": 18}},
         "sav": {"score": 6, "div": {"turn": 7, "field": "n_bases", "sim": 19,
                                     "golden": 18}}}


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def model_obs(mode, turns=TURNS):
    r = sop.play(mode, turns=turns)
    return {"mode": mode, "obs": sop.trace_obs(r["snaps"]), "digest": r["digest"]}


def primary_run(mode):
    r = sop.play(mode)
    return {"mode": mode, "obs": sop.trace_obs(r["snaps"]), "digest": r["digest"]}


def writes_primary_scores(src_paths=None):
    """Static guard: the B88 modules never assign the primary scoreboard pins."""
    here = os.path.dirname(os.path.abspath(__file__))
    paths = src_paths or [os.path.join(here, "seedpin50.py"),
                          os.path.join(here, "seedpin50core.py")]
    hits = 0
    for p in paths:
        src = open(p, encoding="utf-8").read()
        hits += len(re.findall(r"\bSCORE_(?:NEW|SAV)\s*=(?!=)", src))
    return hits


def per_turn_rows(obs_f, sims):
    rows = []
    for i, g in enumerate(obs_f):
        row = {"turn": g["turn"], "year": g["year"],
               "golden": {k: g[k] for k in ("n_bases", "bases_ours", "units_ours")},
               "modes": {}}
        for m in sorted(sims):
            s = sims[m][i] if i < len(sims[m]) else None
            row["modes"][m] = (None if s is None else
                               {k: s[k] for k in ("n_bases", "bases_ours", "units_ours")})
        rows.append(row)
    return rows


def build_all():
    """One independent build: fresh gdb-log/trace loads + fresh sim runs -> measured state."""
    ga, gb = parse_gdb(GDB_A), parse_gdb(GDB_B)
    raw_a, raw_b = load_raw(TRACE_A), load_raw(TRACE_B)
    g_a, viol_a = trace_structure(TRACE_A)
    g_b, viol_b = trace_structure(TRACE_B)
    na, nb = norm_rows(raw_a["raw"]), norm_rows(raw_b["raw"])
    mism = compare_rows(na, nb)
    hd = harness_diffs(raw_a["raw"], raw_b["raw"])
    from .golden50core import obs_of
    obs_a, obs_b = obs_of(g_a), obs_of(g_b)
    g289 = sop.load_golden(sop.GOLDEN)
    obs289 = sop.golden_obs(g289)
    sims = {m: model_obs(m) for m in MODES}
    scores = {}
    for m in MODES:
        sc, dv = sim_score(sims[m]["obs"], obs_a)
        scores["%s_vs_forced" % m] = {"score": sc, "div": dv}
        psc, pdv = primary_score(sims[m]["obs"], obs289)
        scores["%s_vs_m289" % m] = {"score": psc, "div": pdv}
    rows = per_turn_rows(obs_a, {m: sims[m]["obs"] for m in MODES})
    pga, pgb = sha16(GDB_A), sha16(GDB_B)
    table = build_table(ga, gb, g_a, g_b, mism, hd, scores, rows,
                        obs_gdb={"a": pga, "b": pgb})
    return {"ga": ga, "gb": gb, "raw_a": raw_a, "raw_b": raw_b, "g_a": g_a, "g_b": g_b,
            "viol_a": viol_a, "viol_b": viol_b, "na": na, "nb": nb, "mism": mism,
            "hd": hd, "obs_a": obs_a, "obs_b": obs_b, "g289": g289, "obs289": obs289,
            "sims": sims, "scores": scores, "rows": rows, "table": table,
            "pga": pga, "pgb": pgb,
            "blob": blob_of(table), "digest": digest_of(table)}


def evaluate():
    R = Report()
    R.say("B88  sim.seedpin50: forced-seed 50-turn recording harness - clock seeds forced at the")
    R.say("     original's timeGetTime seed sites (same gdb hook as B82, 0x12345678); two fresh")
    R.say("     50-turn recordings from m54b_clean equal row-for-row on the B82 G1 key projection;")
    R.say("     pinned traces by sha16; sim's exact score reported in both modes.")
    R.say("UNMODELED: forced 50t traces are a new deterministic sample (not m289 / not b70 50t /")
    R.say("     not the B82 30t sample); wall clock + OCR harness fields (t/dt/handled/screens)")
    R.say("     excluded from row equality; conditional shard_015.c:11109 srand path not forced.")
    st = build_all()
    ga, gb, g_a, g_b = st["ga"], st["gb"], st["g_a"], st["g_b"]
    obs_a, obs289, scores = st["obs_a"], st["obs289"], st["scores"]
    sims, rows, blob, digest = st["sims"], st["rows"], st["blob"], st["digest"]
    raw_expect = set(NORM_PIN) | set(HARNESS_KEYS)
    keys_ok = (tuple(NORM_KEYS) == NORM_PIN == tuple(b82core.NORM_KEYS)
               and all(set(r) == raw_expect for r in st["raw_a"]["raw"] + st["raw_b"]["raw"])
               and all(set(r["state_before"]) == set(STATE_KEYS)
                       and set(r["state_after"]) == set(STATE_KEYS)
                       for r in st["raw_a"]["raw"] + st["raw_b"]["raw"]))

    # ---------------- G0: forced clock + box-read seeded states + pins ----------------
    pa, pb = sha16(TRACE_A), sha16(TRACE_B)
    pga, pgb = sha16(GDB_A), sha16(GDB_B)
    phook = sha16(HOOK_GDB)
    p289 = sha16(sop.GOLDEN)
    hook_src = open(os.path.join(ROOT, HOOK_GDB), encoding="utf-8").read()
    hook_ok = (phook == SHA_HOOK
               and all(("break *%s" % a) in hook_src for a in HOOK_BPS)
               and all(x in hook_src for x in HOOK_MEM_READS)
               and "set $eax = 0x12345678" in hook_src)
    box_ok = hook_ok and all(
        len(g["bps"]) == len(HOOK_BPS) and set(g["bps"]) == set(HOOK_BPS)
        and set(SITES) <= set(g["sites"]) <= set(SEED_SITES)
        and g["forced"] and all(v == FORCED_CLOCK for v in g["forced"])
        and g["crt"] and all(v == FORCED_CLOCK for v in g["crt"])
        and g["lcg_init"] and all(v == FORCED_CLOCK for v in g["lcg_init"])
        and g["lcg_climate"] and all(v == FORCED_CLOCK for v in g["lcg_climate"])
        for g in (ga, gb))

    def hdr_ok(g, v):
        h = g["state"]
        av = g["argv"] or []
        av_ok = ("--no-orders" in av and "--no-verify" in av and "--turns" in av
                 and av[av.index("--turns") + 1] == str(TURNS) and "--tag" in av)
        return (g["turns"] == TURNS and g["load"] is None and av_ok
                and all(h[k] == START_FULL[k] for k in START_FULL) and len(g["rows"]) == TURNS
                and [r["year_before"] for r in g["rows"]] == list(range(2150, 2150 + TURNS))
                and [r["year_after"] for r in g["rows"]] == list(range(2151, 2151 + TURNS))
                and not v)
    m289_ok = (p289 == M289["sha16"] and len(st["g289"]["rows"]) == M289["turns"]
               and st["g289"]["seed"] == M289["seed"])
    fields_ok = tuple(sop.FIELDS) == FIELDS_PIN and tuple(FIELDS) == FIELDS_PIN
    R.say("")
    R.say("G0  FORCED clock 0x%s (%d) | hook %s sha16 %s (pin %s) bps %d mem-reads %s | "
          "gdb A bps %s sites %s crt %s lcg_init %s lcg_climate %s | gdb B bps %s sites %s "
          "crt %s lcg_init %s lcg_climate %s"
          % (FORCED_HEX[2:], FORCED_CLOCK, HOOK_GDB, phook, SHA_HOOK, len(ga["bps"]),
             list(HOOK_MEM_READS), [a for a in ga["bps"]], ga["sites"], ga["crt"],
             ga["lcg_init"], ga["lcg_climate"], [a for a in gb["bps"]], gb["sites"],
             gb["crt"], gb["lcg_init"], gb["lcg_climate"]))
    R.say("    trace A sha16 %s (pin %s) B %s (pin %s) | gdb logs A %s (pin %s) B %s (pin %s) | "
          "rows %d/%d yrs %d..%d viol %d/%d | m289 pin %s"
          % (pa, SHA_A, pb, SHA_B, pga, SHA_GDB_A, pgb, SHA_GDB_B, len(g_a["rows"]),
             len(g_b["rows"]), g_a["rows"][0]["year_before"], g_a["rows"][-1]["year_after"],
             len(st["viol_a"]), len(st["viol_b"]), p289))
    R.say("    key projection: NORM_KEYS == B82 %s (pin match %s), raw rows carry %d keys "
          "(NORM %d + harness %d), state keys %d -> keys_ok %s"
          % (list(b82core.NORM_KEYS), tuple(NORM_KEYS) == tuple(b82core.NORM_KEYS),
             len(raw_expect), len(NORM_PIN), len(HARNESS_KEYS), len(STATE_KEYS), keys_ok))
    R.gate("G0 forced seed + box-read RNG states + pins",
           box_ok and pa == SHA_A and pb == SHA_B and pga == SHA_GDB_A and pgb == SHA_GDB_B
           and hdr_ok(g_a, st["viol_a"]) and hdr_ok(g_b, st["viol_b"]) and m289_ok
           and fields_ok and keys_ok,
           "hook evidence/b88_hook.gdb sha16 %s pinned: breaks at all %d addresses %s and the "
           "state prints dereference process memory (%s), not the forced $eax; both logs bind "
           "the 8 breakpoint addresses, hit seed sites %s (subset of %s), and print box-read CRT "
           "srand state == 305419896 and LCG 0x999fa0 state == 305419896 (INIT + CLIMATE); trace "
           "sha16 %s / %s == pins; 50 rows each, full header start 2150/18/pl3/1/6 (year_start "
           "2100, limit 2600, turn_no 0, mask 65288, flags 0), argv --no-orders --no-verify "
           "--turns 50, years 2151..2200, 0 structure violations; m289 pin unchanged; NORM_KEYS "
           "== B82 NORM_KEYS and the raw row key set == NORM_KEYS + HARNESS_KEYS (13 keys) on "
           "all 100 rows with 9-key state dicts"
           % (phook, len(HOOK_BPS), list(HOOK_BPS), list(HOOK_MEM_READS), list(SITES),
              list(SEED_SITES), SHA_A, SHA_B))

    # ---------------- G1: normalized row equality ----------------
    seed_a, seed_b = st["raw_a"]["hdr"]["seed"], st["raw_b"]["hdr"]["seed"]
    pid_a, pid_b = st["raw_a"]["hdr"]["state"]["pid"], st["raw_b"]["hdr"]["state"]["pid"]
    indep = (seed_a != seed_b and pid_a != pid_b)
    syn = [dict(r) for r in st["na"]]
    syn[0] = dict(syn[0], state_after=dict(syn[0]["state_after"],
                                           n_bases=syn[0]["state_after"]["n_bases"] + 1))
    syn_mism = compare_rows(st["na"], syn)
    syn_ok = (syn_mism == [(0, "state_after")]
              and compare_rows(st["na"], st["na"]) == [])
    keyset_norm = all(set(r) == set(NORM_PIN) for r in st["na"] + st["nb"])
    g1_ok = (len(st["na"]) == TURNS and len(st["nb"]) == TURNS and not st["mism"]
             and indep and syn_ok and keyset_norm)
    R.say("")
    R.say("G1  rows A %d B %d mismatches %d %s | independent sessions seed %d vs %d pid %d vs %d "
          "| synthetic state_after probe %s | norm row key sets == NORM_PIN %s"
          % (len(st["na"]), len(st["nb"]), len(st["mism"]), st["mism"][:4], seed_a, seed_b,
             pid_a, pid_b, syn_mism, keyset_norm))
    R.say("    compared keys %s | harness diffs (declared unmodeled) %s"
          % (list(NORM_KEYS), st["hd"]))
    R.gate("G1 two forced-seed 50-turn recordings equal row-for-row",
           g1_ok,
           "50/50 normalized rows equal between two independent fresh launches (harness seeds "
           "%d vs %d, pids %d vs %d; game-state keys %s, 0 mismatches; every normalized row "
           "key set == NORM_KEYS) and the same comparator flags a synthetic state_after one-cell "
           "perturbation (%s); wall-clock/OCR fields t/dt/handled/screens excluded as declared "
           "harness artifacts (diff counts %s)"
           % (seed_a, seed_b, pid_a, pid_b, list(NORM_KEYS), syn_mism, st["hd"]))

    # ---------------- G2: comparator identity ----------------
    n = len(obs_a)
    sc0, div0 = score_obs(obs_a, obs_a)
    pert_ok, pert_lines = True, []
    for field, idx in PERTURB:
        bad = perturb(obs_a, idx, field)
        sc, div = score_obs(bad, obs_a)
        want = {"turn": idx + 1, "field": field, "sim": obs_a[idx][field] + 1,
                "golden": obs_a[idx][field]}
        ok = (sc == idx and div == want)
        pert_ok = pert_ok and ok
        pert_lines.append("%s@%d->%d" % (field, idx + 1, sc))
    drop = score_obs(obs_a[1:], obs_a)
    drop_ok = (drop[0] == 0 and drop[1] == {"turn": 1, "field": "turn", "sim": 1, "golden": 0})
    extra = score_obs(obs_a + [dict(obs_a[-1], turn=n, year=2150 + n + 1)], obs_a)
    extra_ok = (extra[0] == n and extra[1] is None)
    R.say("")
    R.say("G2  self %d/%s | %s | dropped turn 1 -> %d %s | extra trailing row -> %d/%s"
          % (sc0, div0, " ".join(pert_lines), drop[0], drop[1], extra[0], extra[1]))
    R.gate("G2 comparator identity",
           sc0 == n and div0 is None and pert_ok and drop_ok and extra_ok,
           "score(forcedA50, forcedA50) == 50; one-cell +1 at year/n_bases/bases_ours/"
           "units_ours stops the score at that turn and names the field (%s); dropping row 0 "
           "is a turn-1 turn-field divergence; an extra trailing row cannot raise the score "
           "past 50" % ", ".join(pert_lines))

    # ---------------- G3: measured sim score (reported, not ratcheted) ----------------
    before_new, before_sav = sop.SCORE_NEW, sop.SCORE_SAV
    prim = {m: primary_run(m) for m in MODES}
    prim_ok, prim_lines = True, []
    for m in MODES:
        psc, pdiv = primary_score(prim[m]["obs"], obs289)
        ok = (psc == M289["score_%s" % m] and pdiv is None
              and prim[m]["digest"] == PRIMARY_DIGESTS[m]
              and scores["%s_vs_m289" % m] == {"score": psc, "div": pdiv})
        prim_ok = prim_ok and ok
        prim_lines.append("%s %s dig %s" % (m, (psc, pdiv), prim[m]["digest"]))
    after_ok = (before_new == sop.SCORE_NEW == 30 and before_sav == sop.SCORE_SAV == 30)
    writes = writes_primary_scores()
    pol = st["table"]["policy"]
    g3_ok = (scores["new_vs_forced"] == SIM50["new"]
             and scores["sav_vs_forced"] == SIM50["sav"]
             and sims["new"]["obs"] == sims["sav"]["obs"]
             and prim_ok and after_ok and writes == 0 and pol["ratchet"] is None)
    R.say("")
    R.say("G3  sim vs forced50 trace new %s sav %s | primary fresh %s | SCORE pins %d/%d -> "
          "%d/%d | B88 SCORE_ pin text hits %d | policy ratchet %r"
          % (scores["new_vs_forced"], scores["sav_vs_forced"], "; ".join(prim_lines),
             before_new, before_sav, sop.SCORE_NEW, sop.SCORE_SAV, writes, pol["ratchet"]))
    R.gate("G3 measured sim score vs forced-seed 50-turn trace",
           g3_ok,
           "sim --new and --sav exact score vs the pinned 50-turn forced-seed trace are "
           "reported (new %s sav %s), modes agree on all four comparator fields; primary "
           "sim.play default entry digests %s / %s score 30/30 vs m289; SCORE_NEW/SCORE_SAV "
           "stay 30 and 0 textual SCORE_ pin assignments in the B88 modules; forced trace "
           "score is reported, never ratcheted (ratchet null)"
           % (scores["new_vs_forced"], scores["sav_vs_forced"], PRIMARY_DIGESTS["new"],
              PRIMARY_DIGESTS["sav"]))

    # ---------------- G4: determinism + artifact ----------------
    st2 = build_all()
    rt = json.loads(blob)
    dec = hashlib.sha256(blob.encode()).hexdigest()[:16]
    det_ok = (st2["blob"] == blob and st2["digest"] == digest)
    sha_ok = (digest == dec == DIGEST_PIN and len(blob) == BLOB_BYTES_PIN)
    g50_a = rows[0]["golden"]
    g50_z = rows[-1]["golden"]
    shape_ok = (
        rt == st["table"] and rt.get("schema") == SCHEMA
        and rt.get("fields") == list(FIELDS_PIN) and rt.get("start") == START_FULL
        and rt.get("turns") == TURNS
        and rt.get("forced_clock") == {"value": FORCED_CLOCK, "hex": FORCED_HEX}
        and rt.get("hook") == {"path": HOOK_GDB, "sha16": SHA_HOOK, "bps": list(HOOK_BPS),
                               "seed_sites": list(SEED_SITES),
                               "mem_reads": list(HOOK_MEM_READS)}
        and rt.get("pins", {}).get("trace_a", {}).get("sha16") == SHA_A
        and rt.get("pins", {}).get("trace_b", {}).get("sha16") == SHA_B
        and rt.get("pins", {}).get("trace_a", {}).get("turns") == TURNS
        and rt.get("pins", {}).get("trace_b", {}).get("turns") == TURNS
        and rt.get("pins", {}).get("gdb_a", {}).get("sha16") == SHA_GDB_A
        and rt.get("pins", {}).get("gdb_b", {}).get("sha16") == SHA_GDB_B
        and rt.get("pins", {}).get("gdb_a", {}).get("observed") == st["pga"]
        and rt.get("pins", {}).get("gdb_b", {}).get("observed") == st["pgb"]
        and rt.get("pins", {}).get("m289", {}).get("sha16") == M289["sha16"]
        and rt.get("rows_equal", {}).get("mismatches") == 0
        and rt.get("rows_equal", {}).get("rows") == TURNS
        and rt.get("rows_equal", {}).get("compared_keys") == list(NORM_PIN)
        and rt.get("rows_equal", {}).get("keyset_asserted") is True
        and rt.get("scores") == scores
        and rt.get("policy", {}).get("ratchet") is None
        and len(rows) == TURNS
        and g50_a == ROW0_GOLDEN and g50_z == ROW50_GOLDEN
    )
    R.say("")
    R.say("G4  build1 %s build2 %s blob equal %s | sha256(blob)[:16] %s pin %s | %d B (pin %d) "
          "rows %d shape %s"
          % (digest, st2["digest"], st2["blob"] == blob, dec, DIGEST_PIN, len(blob),
             BLOB_BYTES_PIN, len(rows), shape_ok))
    R.gate("G4 determinism + artifact",
           det_ok and sha_ok and shape_ok,
           "two independent builds (fresh gdb/trace loads + fresh sim runs) give the identical "
           "canonical smac-seedpin50/1 blob: digest %s == sha256(blob)[:16] == pin %s, %d B == "
           "pin %d; blob parses back with pinned shape (50 turns, forced clock, seeded states, "
           "hook, pins incl. observed gdb-log digests, 50 equal rows with the NORM_KEYS "
           "projection, scores, row 0 %s, row 50 %s, ratchet null)"
           % (digest, DIGEST_PIN, len(blob), BLOB_BYTES_PIN, g50_a, g50_z))
    return st["table"], digest, R


ROW0_GOLDEN = {"n_bases": 18, "bases_ours": 1, "units_ours": 6}
ROW50_GOLDEN = {"n_bases": 27, "bases_ours": 1, "units_ours": 7}


def accept(out_path=EVID):
    table, digest, R = evaluate()
    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        R.say("FAIL B88: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc = 1
    else:
        R.say("PASS B88: %d/%d gates  digest %s" % (n_ok, n_all, digest))
        rc = 0
    header = ["B88  forced-seed 50-turn recording (seedpin50) - evidence",
              "accept: python3 -u -m sim.seedpin50",
              "box capture: evidence/b88_gdb_a.log + evidence/b88_gdb_b.log (gdb hook on n100, "
              "n100 Wine terran.exe); traces evidence/trace_b88a.jsonl + trace_b88b.jsonl",
              "forced clock 0x12345678 (305419896); CRT srand state 305419896; "
              "LCG 0x999fa0 state 305419896"]
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(header + [""] + R.lines) + "\n")
    return rc


if __name__ == "__main__":
    sys.exit(accept())

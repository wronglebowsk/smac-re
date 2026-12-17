"""sim.drawsched - rung B95 (slice P53): per-turn RNG draw schedule on the box.

With the forced clock 0x12345678 (B82/B88 seed sites forced by evidence/b95_hook.gdb) two
independent fresh gdb runs from m54b_clean record the CRT srand state (TLS ptd+0x14) and
the game LCG state (ds:0x999fa0) at turn boundaries t=0..12 (t=0 = the seeded start state,
t=k = right after the new-turn year store at 0x51f54f / break 0x51f554; 13 states, 12
intervals, includes the required 0..10); the gate prints the per-turn (crt_steps, lcg_steps)
table, asserts the two box runs are equal and re-derives every count from the recorded
states with sim.rng (B83 law).

  python3 -u -m sim.drawsched  ->  PASS B95: <n>/<n> gates  digest <hex16>
  writes evidence/b95_draws.txt.  Zero box, zero /proc, zero gdb, zero game-binary load.
"""
import argparse
import hashlib
import json
import os
import sys

from . import rngcore as rc
from .drawschedcore import (BOUNDARIES, BOUNDARY_BP, BOUNDARY_PINS, CAP, DAT_92A380,
                            FORCED_CLOCK, FORCED_HEX, GDB_A, GDB_B, HOOK_BPS, HOOK_GDB,
                            HOOK_MEM_READS, RESEED_MIN_ROUND, RESEED_MUL, SCHEMA, SEED_BPS,
                            SITES, TURNS, TRACE_A, TRACE_B, YEAR0, YEAR_STORE, ZERO, blob_of,
                            compare_boundaries, digest_of, forward, intervals, load_trace,
                            parse_log, walk_back)
from . import drawschedcore as c

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b95_draws.txt")

# Commit-time pins (measured from the committed box capture below).
SHA_HOOK = "bd3e8ac8332019ce"
SHA_GDB_A = "b16b8b2d44b1348a"
SHA_GDB_B = "f35dcbda1800b887"
SHA_TRACE_A = "dc9fea0436b09f97"
SHA_TRACE_B = "81f3801123f2cbd5"
DIGEST_PIN = "4969e47eb6ed5dd7"
BLOB_BYTES_PIN = 8264
ROWS_PIN = ((2151, 171, 9), (2152, 449, 6), (2153, 529, 12), (2154, 583, 11),
            (2155, 579, 7), (2156, 745, 11), (2157, 572, 5), (2158, 663, 14),
            (2159, 620, 7), (2160, 709, 5), (2161, 656, 16), (2162, 816, 4))


def sha16(rel):
    with open(os.path.join(ROOT, rel), "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def build_all():
    ga, gb = parse_log(GDB_A), parse_log(GDB_B)
    ta, tb = load_trace(TRACE_A), load_trace(TRACE_B)
    ba, bb = ga["boundaries"], gb["boundaries"]
    mism = compare_boundaries(ba, bb)
    iv = intervals(ba)
    totals = {"crt_steps": sum(r["crt_steps"] or 0 for r in iv),
              "lcg_steps": sum(r["lcg_steps"] or 0 for r in iv)}
    art = {
        "schema": SCHEMA,
        "forced_clock": {"value": FORCED_CLOCK, "hex": FORCED_HEX},
        "start_state": {"crt": ZERO, "lcg": ZERO},
        "hook": {"path": HOOK_GDB, "bps": list(HOOK_BPS), "seed_bps": list(SEED_BPS),
                 "mem_reads": list(HOOK_MEM_READS), "boundary_bp": BOUNDARY_BP,
                 "year_store": YEAR_STORE},
        "runs": {"a": {"log": GDB_A, "trace": TRACE_A, "boundaries": ba,
                       "pid": ta["state"].get("pid"), "seed": ta["seed"]},
                 "b": {"log": GDB_B, "trace": TRACE_B, "boundaries": bb,
                       "pid": tb["state"].get("pid"), "seed": tb["seed"]}},
        "equal": {"boundaries": BOUNDARIES, "mismatches": len(mism), "mism": mism[:8]},
        "intervals": iv,
        "totals": totals,
    }
    return {"ga": ga, "gb": gb, "ta": ta, "tb": tb, "ba": ba, "bb": bb, "mism": mism,
            "iv": iv, "totals": totals, "art": art, "blob": blob_of(art),
            "digest": digest_of(art)}


def gate_g0(st):
    ga, gb, ta, tb = st["ga"], st["gb"], st["ta"], st["tb"]
    phook, pga, pgb, pta, ptb = sha16(HOOK_GDB), sha16(GDB_A), sha16(GDB_B), sha16(TRACE_A), sha16(TRACE_B)
    hook_src = open(os.path.join(ROOT, HOOK_GDB), encoding="utf-8").read()
    hook_ok = (phook == SHA_HOOK
               and all(("break *%s" % a) in hook_src for a in HOOK_BPS)
               and all(x in hook_src for x in HOOK_MEM_READS)
               and "set $eax = 0x12345678" in hook_src
               and "set $ptd = $eax" in hook_src
               and BOUNDARY_BP in hook_src
               and "0x6259da" not in hook_src)      # generic XOR-swap helper: NOT an LCG seed

    logs_ok = True
    for g in (ga, gb):
        logs_ok = logs_ok and (
            len(g["bps"]) == len(HOOK_BPS) and set(g["bps"]) == set(HOOK_BPS)
            and set(s for s, _ in g["timehook"]) == set(SITES)
            and all(v == FORCED_CLOCK for _, v in g["timehook"])
            and g["crt"] and all(v == FORCED_CLOCK for v in g["crt"])
            and g["lcg_init"] and all(v == FORCED_CLOCK for v in g["lcg_init"])
            and all(v == FORCED_CLOCK for v in g["lcg_climate"]))
    seed_row_ok = True
    for g in (ga, gb):
        b = g["boundaries"]
        seed_row_ok = seed_row_ok and (
            bool(b) and b[0]["t"] == 0 and b[0]["src"] == "seed"
            and b[0]["crt"] == ZERO and b[0]["lcg"] == ZERO
            and b[0]["year"] == 0 and b[0]["round"] == 0)   # boot: year global still 0
    years_ok = True
    for g in (ga, gb):
        b = g["boundaries"]
        ys = b[1:]
        r1 = ys[0]["round"] if ys else 0
        years_ok = years_ok and (
            len(ys) >= TURNS and [x["year"] for x in ys[:TURNS]] == list(range(YEAR0 + 1, YEAR0 + 1 + TURNS))
            and r1 > 0 and [x["round"] for x in ys[:TURNS]] == list(range(r1, r1 + TURNS))
            and all(x["t"] == i + 1 and x["src"] == "yearstore" and x["ptd"] != 0
                    for i, x in enumerate(ys[:TURNS]))
            and len({x["crt"] for x in b}) > 2 and len({x["lcg"] for x in b}) > 2)

    def trace_ok(t):
        av = t["argv"]
        return (t["type"] == "start" and t["turns"] == TURNS and len(t["rows"]) == TURNS
                and "--no-orders" in av and "--no-verify" in av
                and "--turns" in av and av[av.index("--turns") + 1] == str(TURNS)
                and [r["year_before"] for r in t["rows"]] == list(range(YEAR0, YEAR0 + TURNS))
                and [r["year_after"] for r in t["rows"]] == list(range(YEAR0 + 1, YEAR0 + 1 + TURNS))
                and t["state"].get("year") == YEAR0)
    indep = (ta["seed"] != tb["seed"] and ta["state"].get("pid") != tb["state"].get("pid"))
    trace_rows_ok = trace_ok(ta) and trace_ok(tb)
    # the trace's year_after series must agree with the gdb boundary years (indep cross-check)
    cross_ok = ([r["year_after"] for r in ta["rows"]] == [x["year"] for x in st["ba"][1:TURNS + 1]]
                and [r["year_after"] for r in tb["rows"]] == [x["year"] for x in st["bb"][1:TURNS + 1]])
    m289 = sha16("evidence/trace_m289.jsonl") if os.path.exists(
        os.path.join(ROOT, "evidence/trace_m289.jsonl")) else "n/a"
    ok = (hook_ok and logs_ok and seed_row_ok and years_ok and pga == SHA_GDB_A
          and pgb == SHA_GDB_B and pta == SHA_TRACE_A and ptb == SHA_TRACE_B
          and trace_rows_ok and indep and cross_ok)
    detail = ("hook %s sha16 %s pin %s breaks %d bps (8 B88 + %s + 0x625ad4; no 0x6259da); "
              "logs A %s/%s B %s/%s == pins; forced clock %d at sites %s in both; CRT_SRAND/"
              "LCG_INIT states == %d; boundary bp %s after year store %s; boundaries %d/%d "
              "(t0 seed %d/%d year 0 round 0; t1..%d years %d..%d rounds %d..%d); traces %d/%d "
              "rows %d..%d distinct pid %s/%s seed %s/%s; trace years == gdb boundary years %s"
              % (HOOK_GDB, phook, SHA_HOOK, len(HOOK_BPS), BOUNDARY_BP, pga, SHA_GDB_A, pgb,
                 SHA_GDB_B, FORCED_CLOCK, [s for s, _ in ga["timehook"]], ZERO, BOUNDARY_BP,
                 YEAR_STORE, len(st["ba"]), len(st["bb"]), ZERO, ZERO, TURNS, YEAR0 + 1,
                 YEAR0 + TURNS, st["ba"][1]["round"], st["bb"][TURNS]["round"], len(ta["rows"]),
                 len(tb["rows"]), YEAR0, YEAR0 + TURNS, ta["state"].get("pid"),
                 tb["state"].get("pid"), ta["seed"], tb["seed"], cross_ok))
    detail += ("; trace sha16 A %s pin %s B %s pin %s; boundary bp fired both %s; TIMEHOOK "
               "sites %s of %d hook seed bps (%d bps bound, rest not hit in this run)"
               % (pta, SHA_TRACE_A, ptb, SHA_TRACE_B,
                  all(BOUNDARY_BP in g["bps"] for g in (ga, gb)),
                  [s for s, _ in ga["timehook"]], len(SEED_BPS), len(HOOK_BPS)))
    return ok, detail


def _seed_key(e):
    return (e["call"], e["arg"], e["ret"], e["year"], e["round"], e["lcg_before"])


def gate_g1(st):
    ba, bb = st["ba"], st["bb"]
    keyset_ok = (all(set(x) == {"t", "year", "round", "crt", "lcg", "ptd", "src", "seeds"}
                     for x in ba + bb)
                 and len(ba) == BOUNDARIES and len(bb) == BOUNDARIES)
    sa = [_seed_key(e) for e in st["ga"]["seeds"]]
    sb = [_seed_key(e) for e in st["gb"]["seeds"]]
    bsa = [[_seed_key(e) for e in x["seeds"]] for x in ba]
    bsb = [[_seed_key(e) for e in x["seeds"]] for x in bb]
    seeds_ok = sa == sb and bsa == bsb
    syn_seed = [dict(x) for x in st["gb"]["seeds"]]
    seed_probe_ok = True
    if syn_seed:
        syn_seed[0] = dict(syn_seed[0], arg=syn_seed[0]["arg"] ^ 1)
        seed_probe_ok = [_seed_key(e) for e in syn_seed] != sa
    # synthetic probe: a one-step LCG perturbation of boundary 3 must be flagged
    syn = [dict(x) for x in bb]
    syn[3]["lcg"] = rc.lcg_step(syn[3]["lcg"])
    syn_mism = compare_boundaries(ba, syn)
    syn_ok = syn_mism == [(3, "lcg")] and compare_boundaries(ba, ba) == []
    # and a multi-step divergence must be flagged too
    syn2 = [dict(x) for x in bb]
    syn2[7]["crt"] = rc.crt_step(syn2[7]["crt"])[0]
    syn2_ok = compare_boundaries(ba, syn2) == [(7, "crt")]
    ok = (len(st["mism"]) == 0 and keyset_ok and syn_ok and syn2_ok and seeds_ok and seed_probe_ok
          and all(a["crt"] == b["crt"] and a["lcg"] == b["lcg"] for a, b in zip(ba, bb)))
    detail = ("boundaries A %d B %d mismatches %d %s; keysets pinned %s; synthetic one-step "
              "lcg@3 probe %s; synthetic one-step crt@7 probe %s; LCG_SEED events A %d B %d equal "
              "(%s) per-boundary equal (%s) with a one-bit arg probe (%s); independent sessions "
              "pid %s/%s seed %s/%s"
              % (len(ba), len(bb), len(st["mism"]), st["mism"][:4], keyset_ok, syn_mism,
                 compare_boundaries(ba, syn2), len(sa), len(sb), seeds_ok, bsa == bsb,
                 seed_probe_ok, st["ta"]["state"].get("pid"), st["tb"]["state"].get("pid"),
                 st["ta"]["seed"], st["tb"]["seed"]))
    return ok, detail


def gate_g2(st):
    iv = st["iv"]
    seed_years_ok = all(e["year"] == r_prev["year"] for r in iv
                        for e in r["lcg_seeds"] if r["turn"] > 0 for r_prev in [st["ba"][r["turn"]]])
    seed_law_ok = all(e["arg"] == (DAT_92A380 + e["round"] * RESEED_MUL) & 0xffffffff
                      and e["round"] >= RESEED_MIN_ROUND and e["call"] == "625ad4"
                      and e["ret"] == "0x00519d3a"
                      for r in iv for e in r["lcg_seeds"])

    def _any_law(e):
        if e["round"] == 0:      # boot seed: arg == forced clock, LCG_INIT confirms the global
            return e["call"] == "625ad4" and e["arg"] == FORCED_CLOCK and e["ret"] == "0x005804c7"
        return (e["call"] == "625ad4" and e["round"] >= RESEED_MIN_ROUND
                and e["arg"] == (DAT_92A380 + e["round"] * RESEED_MUL) & 0xffffffff
                and e["ret"] == "0x00519d3a")

    gsa, gsb = st["ga"]["seeds"], st["gb"]["seeds"]
    n_seed = sum(len(r["lcg_seeds"]) for r in iv)
    seed_set_ok = (len(gsa) == n_seed + 2 and len(gsb) == n_seed + 2
                   and sum(1 for e in gsa if e["round"] == 0) == 1
                   and sum(1 for e in gsb if e["round"] == 0) == 1)
    all_seed_law_ok = all(_any_law(e) for e in gsa) and all(_any_law(e) for e in gsb)
    n_boot = sum(1 for e in gsa if e["round"] == 0)
    n_trail = len(gsa) - n_boot - n_seed
    ok = (len(iv) == TURNS
          and all(r["crt_ok"] and r["lcg_ok"] for r in iv)
          and all(isinstance(r["crt_steps"], int) and 0 < r["crt_steps"] < CAP
                  and isinstance(r["lcg_steps"], int) and 0 < r["lcg_steps"] < 100 * CAP
                  and all(isinstance(x, int) and 0 <= x < CAP for x in r["lcg_legs"])
                  for r in iv)
          and all(len(r["lcg_legs"]) == len(r["lcg_seeds"]) + 1 for r in iv)
          and all(r["year"] == YEAR0 + 1 + r["turn"] for r in iv)
          and seed_years_ok and seed_law_ok and seed_set_ok and all_seed_law_ok)
    # independent recomputation of the counts with explicit inverse loops (no helper reuse)
    rc_ok, n_crt_tot, n_lcg_tot = True, 0, 0
    for r in iv:
        s, n = r["crt_state"], 0
        while s != r["prev_crt"] and n <= 2000000:
            s = ((s - 0x269ec3) * pow(0x343fd, -1, 1 << 32)) & 0xffffffff
            n += 1
        rc_ok = rc_ok and s == r["prev_crt"] and n == r["crt_steps"]
        state, m = r["prev_lcg"], 0
        for e in r["lcg_seeds"]:
            s, k = e["lcg_before"], 0
            while s != state and k <= 2000000:
                s = ((s - 0x3c6ef35f) * pow(0x19660d, -1, 1 << 32)) & 0xffffffff
                k += 1
            rc_ok = rc_ok and s == state
            m += k
            state = e["arg"]
        s, k = r["lcg_state"], 0
        while s != state and k <= 2000000:
            s = ((s - 0x3c6ef35f) * pow(0x19660d, -1, 1 << 32)) & 0xffffffff
            k += 1
        rc_ok = rc_ok and s == state
        m += k
        rc_ok = rc_ok and m == r["lcg_steps"]
        n_crt_tot += n
        n_lcg_tot += m
    totals_ok = (st["totals"]["crt_steps"] == n_crt_tot and st["totals"]["lcg_steps"] == n_lcg_tot)
    ok = ok and rc_ok and totals_ok
    detail = ("%d/%d intervals reconcile both ways (crt_inverse/lcg_inverse walk + forward "
              "crt_step/lcg_forward_n; %d LCG_SEED reseed events chained into the legs); "
              "independent recompute %s; counts > 0 and < cap %d %s; seed years == interval year "
              "%s; reseed law arg==%d+round*%d round>=%d ret=0x519d3a %s; all %d LCG_SEED events "
              "law-checked %s (boot %d arg=clock ret=0x5804c7; chained %d + trailing %d reseed "
              "round law); seed set %s; totals crt %d lcg %d == sums %s"
              % (sum(1 for r in iv if r["crt_ok"] and r["lcg_ok"]), len(iv), n_seed, rc_ok, CAP,
                 all(isinstance(r["crt_steps"], int) and isinstance(r["lcg_steps"], int)
                     and r["crt_steps"] > 0 and r["lcg_steps"] > 0 for r in iv), seed_years_ok,
                 DAT_92A380, RESEED_MUL, RESEED_MIN_ROUND, seed_law_ok, len(gsa),
                 all_seed_law_ok, n_boot, n_seed, n_trail, seed_set_ok,
                 st["totals"]["crt_steps"], st["totals"]["lcg_steps"], totals_ok))
    return ok, detail


def gate_g3(st):
    iv = st["iv"]
    rows = tuple((r["year"], r["crt_steps"], r["lcg_steps"]) for r in iv)
    ok = rows == ROWS_PIN and len(iv) == TURNS
    detail = ("table rows %d == pinned rows %d %s; totals crt %d lcg %d; table sha16 %s"
              % (len(rows), len(ROWS_PIN), rows == ROWS_PIN, st["totals"]["crt_steps"],
                 st["totals"]["lcg_steps"], rc.sha16(json.dumps(rows))))
    return ok, detail


def gate_g4(st, st2):
    blob, digest, art = st["blob"], st["digest"], st["art"]
    dec = hashlib.sha256(blob.encode()).hexdigest()[:16]
    sha_ok = (digest == dec == DIGEST_PIN and len(blob) == BLOB_BYTES_PIN)
    det_ok = (st2["blob"] == blob and st2["digest"] == digest)
    rt = json.loads(blob)
    shape_ok = (
        rt == art and rt.get("schema") == SCHEMA
        and rt.get("forced_clock") == {"value": FORCED_CLOCK, "hex": FORCED_HEX}
        and rt.get("start_state") == {"crt": ZERO, "lcg": ZERO}
        and rt.get("hook") == {"path": HOOK_GDB, "bps": list(HOOK_BPS),
                               "seed_bps": list(SEED_BPS), "mem_reads": list(HOOK_MEM_READS),
                               "boundary_bp": BOUNDARY_BP, "year_store": YEAR_STORE}
        and set(rt.get("runs", {})) == {"a", "b"}
        and all(len(rt["runs"][k]["boundaries"]) == BOUNDARIES for k in ("a", "b"))
        and rt.get("equal") == {"boundaries": BOUNDARIES, "mismatches": 0, "mism": []}
        and len(rt.get("intervals", [])) == TURNS
        and all(set(r) == {"turn", "year", "prev_crt", "prev_lcg", "crt_state", "lcg_state",
                           "crt_steps", "lcg_steps", "crt_ok", "lcg_ok", "lcg_seeds",
                           "lcg_legs"} for r in rt["intervals"])
        and all(r["crt_ok"] and r["lcg_ok"] for r in rt["intervals"])
        and all(len(r["lcg_legs"]) == len(r["lcg_seeds"]) + 1 for r in rt["intervals"])
        and rt.get("totals") == st["totals"]
    )
    ok = det_ok and sha_ok and shape_ok
    detail = ("build1 %s build2 %s blob equal %s | sha256(blob)[:16] %s pin %s | %d B (pin %d) "
              "shape %s"
              % (digest, st2["digest"], st2["blob"] == blob, dec, DIGEST_PIN, len(blob),
                 BLOB_BYTES_PIN, shape_ok))
    return ok, detail


def table_lines(st):
    out = ["", "G3  per-turn RNG draw schedule (forced clock 0x%s), boundary -> boundary+1:" % FORCED_HEX[2:],
           "turn year  prev_crt    prev_lcg    crt_state   lcg_state   crt_steps lcg_steps",
           ]
    for r in st["iv"]:
        out.append("%4d %d  0x%08x  0x%08x  0x%08x  0x%08x  %9s %9s%s"
                   % (r["turn"], r["year"], r["prev_crt"], r["prev_lcg"], r["crt_state"],
                      r["lcg_state"], r["crt_steps"], r["lcg_steps"],
                      ("  lcg_seeds=" + ";".join("ret=%s arg=0x%08x" % (e["ret"], e["arg"])
                                                 for e in r["lcg_seeds"])) if r["lcg_seeds"] else ""))
    out.append("totals: crt_steps %d  lcg_steps %d over %d turns"
               % (st["totals"]["crt_steps"], st["totals"]["lcg_steps"], len(st["iv"])))
    out.append("boundary states (both runs equal): " + " | ".join(
        "t%d y%d crt=0x%08x lcg=0x%08x" % (x["t"], x["year"], x["crt"], x["lcg"])
        for x in st["ba"]))
    return out


def evaluate():
    R = Report()
    R.say("B95  sim.drawsched: per-turn RNG draw schedule on the box - forced clock 0x12345678, "
          "CRT srand state +")
    R.say("     game LCG 0x999fa0 state at turn boundaries 0..12 (13 states, 12 intervals; 0..10 "
          "required; two fresh gdb runs from")
    R.say("     m54b_clean), inverted and re-derived with sim.rng (B83 law) to "
          "(crt_steps, lcg_steps) per turn.")
    R.say("Decoded reseed: LCG re-seeded every round from round 55: FUN_00625ad4(9661 + round*13) "
          "(shard_013.c:8179, call 0x519d35).")
    R.say("UNMODELED: boundary states only (no call attribution - B96); ptd captured at startup "
          "CRT_SRAND; a state change not explained by the recorded LCG_SEED events is a FAIL; "
          "round LCG reseeds: post-seed global not re-read (boot seed confirmed by LCG_INIT, "
          "round seeds by the next boundary orbit); TIMEHOOK fires at 5804b6/5804c1 only "
          "(5b0a01/5b0a07/5907f5/591051 seed bps are in the hook but not hit in this 12-turn "
          "run); harness trace fields; no replay.")
    st = build_all()
    for ln in table_lines(st):
        R.say(ln)
    R.say("")
    st2 = build_all()
    checks = [
        ("G0 pins + forced seed states + boundaries", gate_g0(st)),
        ("G1 two box runs equal", gate_g1(st)),
        ("G2 inverse counts + forward re-derivation", gate_g2(st)),
        ("G3 per-turn table + pinned rows", gate_g3(st)),
        ("G4 determinism + artifact", gate_g4(st, st2)),
    ]
    for name, (ok, detail) in checks:
        R.gate(name, ok, detail)
    return st["art"], st["digest"], R, st


def accept(out_path=EVID):
    art, digest, R, st = evaluate()
    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        R.say("FAIL B95: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc_ = 1
    else:
        R.say("PASS B95: %d/%d gates  digest %s" % (n_ok, n_all, digest))
        rc_ = 0
    header = ["B95  per-turn RNG draw schedule (drawsched) - evidence",
              "accept: python3 -u -m sim.drawsched",
              "box capture: evidence/b95_gdb_a.log + evidence/b95_gdb_b.log (gdb hook "
              "evidence/b95_hook.gdb on n100 Wine terran.exe), traces evidence/trace_b95a.jsonl "
              "+ trace_b95b.jsonl",
              "forced clock 0x12345678 (305419896); boundary 0 = seeded state; boundary k = "
              "post year-store 0x985b00"]
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(header + [""] + R.lines) + "\n")
    return rc_


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.drawsched")
    ap.add_argument("--out", default=EVID)
    a = ap.parse_args(argv)
    return accept(out_path=a.out)


if __name__ == "__main__":
    sys.exit(main())

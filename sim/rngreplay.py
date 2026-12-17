"""sim.rngreplay - rung B102 (slice P60): replay the game-LCG draws from the B95
per-turn boundary states (BUILD_SPINE.md B102).

B95 (evidence/b95_draws.txt:13-25 table, :27 boundary states) pins the game LCG
state at 13 turn boundaries under the forced clock.  Interval k = trace turn index
k (k=0..11) = boundary k -> k+1.  This rung reconstructs with sim.rng
(rngcore.GameLcg / lcg_step / lcg_inverse) the exact output value of every draw:
the range-collapse value v = state & 0xffff (identity range (0, 0x10000)), from
which every bounded draw follows by collapse(v, lo, hi) = lo + ((v*(hi-lo)) >> 16).
Counts are asserted equal to B95 lcg_steps per interval (total 107).

  python3 -u -m sim.rngreplay  ->  PASS B102: <n>/<n> gates  digest <hex16>
  writes evidence/b102_rngreplay.txt.  Pure text reads; no box, no /proc, no gdb,
  no game-binary load, no dependency on P59/B101.
"""
import argparse
import hashlib
import json
import os
import re
import sys

from . import rngcore as rc
from . import rngreplaycore as c

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b102_rngreplay.txt")
B95 = "evidence/b95_draws.txt"
SCHEMA = "smac-rngreplay/1"

# Commit-time pins (measured from the committed B95 evidence and ghidra_out scan).
SHA_B95_PIN = "32e1a29713db9966"
RANGES_N_PIN = 15
RANGE_SITES_PIN = 46
RANGES_DIGEST_PIN = "fb55ba245c37dd8a"
TABLE_DIGEST_PIN = "c7723491282380c1"
DIGEST_PIN = "9a6a9efdeb249dbd"
BLOB_BYTES_PIN = 2828
SEED_TURNS = (5, 6, 7, 8, 9, 10, 11)
TOTAL_CRT = 7092
TOTAL_Lcg = 107
FIRST_PINS = ((0, 10103), (1, 35666), (2, 35016), (3, 13220), (4, 30885), (5, 12871),
              (6, 24816), (7, 36761), (8, 48706), (9, 60651), (10, 7060), (11, 19005))
LAST_PINS = ((0, 30207), (1, 4557), (2, 11545), (3, 40670), (4, 6083), (5, 65497),
             (6, 52004), (7, 43584), (8, 47160), (9, 37199), (10, 13145), (11, 36458))

# Gate-local byte constants (independent of the module under test).
B_LCG_MUL, B_LCG_ADD = 0x19660d, 0x3c6ef35f
B_SEED_BASE, B_SEED_MUL, B_SEED_RET = 9661, 13, 0x519d3a


def sha16(rel):
    with open(os.path.join(ROOT, rel), "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def rd(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace") as fh:
        return fh.read()


def lines_of(rel, a, b):
    ls = rd(rel).splitlines()
    return "\n".join(ls[a - 1:b])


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
    text = rd(B95)
    rows = c.parse_rows(text)
    bounds = c.parse_boundaries(text)
    ranges = c.literal_ranges(ROOT)
    chains = [c.chain(r, rc.lcg_step) for r in rows]
    table = [c.table_row(ch) for ch in chains]
    art = {
        "schema": SCHEMA,
        "b95_sha16": c.sha16_bytes(text.encode("utf-8")),
        "boundaries": [{"t": b["t"], "y": b["y"], "crt": b["crt"], "lcg": b["lcg"]}
                       for b in bounds],
        "ranges": [[r["lo"], r["hi"], r["count"], r["first"]] for r in ranges],
        "intervals": [{"turn": ch["turn"], "year": ch["year"], "seed": ch["seed"],
                       "start": ch["start"], "end": ch["end"],
                       "values": list(ch["values"])} for ch in chains],
        "table_digest": c.table_digest(table),
        "totals": {"draws": sum(len(ch["values"]) for ch in chains),
                   "lcg_steps": sum(r["lcg_steps"] for r in rows)},
    }
    st = {"text": text, "rows": rows, "bounds": bounds, "ranges": ranges,
          "chains": chains, "table": table, "art": art,
          "blob": c.blob_of(art), "digest": c.digest_of(art)}
    return st


def gate_g0(st):
    text, rows, bounds, ranges = st["text"], st["rows"], st["bounds"], st["ranges"]
    sha_ok = sha16(B95) == SHA_B95_PIN
    rows_ok = (len(rows) == 12 and [r["turn"] for r in rows] == list(range(12))
               and [r["year"] for r in rows] == list(range(2151, 2163))
               and rows[0]["prev_crt"] == 0x12345678 and rows[0]["prev_lcg"] == 0x12345678
               and all(rows[i]["prev_crt"] == rows[i - 1]["crt_state"]
                       and rows[i]["prev_lcg"] == rows[i - 1]["lcg_state"]
                       for i in range(1, 12))
               and all(r["crt_steps"] > 0 and r["lcg_steps"] > 0 for r in rows))
    bnd_ok = (len(bounds) == 13 and [b["t"] for b in bounds] == list(range(13))
              and bounds[0]["y"] == 0 and bounds[0]["crt"] == 0x12345678
              and bounds[0]["lcg"] == 0x12345678
              and all(bounds[i]["y"] == 2150 + i and bounds[i]["lcg"] == rows[i - 1]["lcg_state"]
                      and bounds[i]["crt"] == rows[i - 1]["crt_state"] for i in range(1, 13)))
    tcrt, tlcg = c.parse_totals(text)
    tot_ok = (tcrt == sum(r["crt_steps"] for r in rows) == TOTAL_CRT
              and tlcg == sum(r["lcg_steps"] for r in rows) == TOTAL_Lcg)
    seed_turns = [r["turn"] for r in rows if r["seed"]]
    seed_ok = (seed_turns == list(SEED_TURNS)
               and all(r["seed"]["ret"] == B_SEED_RET
                       and r["seed"]["arg"] == B_SEED_BASE + (B_SEED_MUL * (50 + r["turn"]))
                       for r in rows if r["seed"])
               and rows[5]["seed"]["arg"] == 10376 and rows[11]["seed"]["arg"] == 10454)
    d = lines_of("ghidra_out/shard_020.c", 15694, 15708)
    w = lines_of("ghidra_out/shard_021.c", 31, 38)
    rs = lines_of("ghidra_out/shard_013.c", 8179, 8179)
    anchors_ok = ("*in_ECX = *in_ECX * 0x19660d + 0x3c6ef35f;" in d
                  and "return ((*in_ECX & 0xffff) * (param_2 - param_1) >> 0x10) + param_1;" in d
                  and "FUN_00625af1(undefined4 param_1,undefined4 param_2)" in w
                  and "FUN_00625a0f(param_1,param_2);" in w
                  and "FUN_00625ad4(DAT_0092a380 + DAT_00985afc * 0xd);" in rs)
    rng_ok = (len(ranges) == RANGES_N_PIN
              and sum(r["count"] for r in ranges) == RANGE_SITES_PIN
              and c.ranges_digest(ranges) == RANGES_DIGEST_PIN
              and all(r["lo"] == 0 for r in ranges)
              and [r["hi"] for r in ranges] == [1, 2, 3, 4, 5, 7, 8, 0xb, 0x10, 0x14,
                                                0x16, 0x20, 100, 0x7fff, 0xffff])
    ok = sha_ok and rows_ok and bnd_ok and tot_ok and seed_ok and anchors_ok and rng_ok
    detail = ("b95 sha16 %s pin %s; rows 12 %s; boundaries 13 %s; totals crt %s lcg %s %s; "
              "seeds %s ret/arg law %s; byte anchors shard_020:15694-15707 shard_021:31-38 "
              "shard_013:8179 %s; literal ranges %d/%d sites %d %s"
              % (sha16(B95), SHA_B95_PIN, rows_ok, bnd_ok, tcrt, tlcg, tot_ok,
                 seed_turns, seed_ok, anchors_ok, len(ranges), RANGES_N_PIN,
                 sum(r["count"] for r in ranges), rng_ok))
    return ok, detail


def gate_g1(st):
    rows, chains, bounds = st["rows"], st["chains"], st["bounds"]
    walk_ok, inv_ok, indep_ok, seed_ok, count_ok = True, True, True, True, True
    total = 0
    for i, (r, ch) in enumerate(zip(rows, chains)):
        start = r["seed"]["arg"] if r["seed"] else r["prev_lcg"]
        if (len(ch["values"]) != r["lcg_steps"] or ch["end"] != r["lcg_state"]
                or ch["start"] != start or ch["states"][-1] != r["lcg_state"]):
            walk_ok = False
        if ch["start"] != (r["seed"]["arg"] if r["seed"] else bounds[i]["lcg"]):
            walk_ok = False
        s = r["lcg_state"]
        for _ in range(r["lcg_steps"]):
            s = rc.lcg_inverse(s)
        if s != start:
            inv_ok = False
        s = start
        for _ in range(r["lcg_steps"]):
            s = (s * B_LCG_MUL + B_LCG_ADD) & 0xffffffff
        if s != r["lcg_state"]:
            indep_ok = False
        if r["seed"]:
            s = r["prev_lcg"]
            for _ in range(r["lcg_steps"]):
                s = rc.lcg_step(s)
            if s == r["lcg_state"]:
                seed_ok = False
        if len(ch["values"]) != r["lcg_steps"]:
            count_ok = False
        total += len(ch["values"])
    counts = [len(ch["values"]) == r["lcg_steps"] for r, ch in zip(rows, chains)]
    ok = (walk_ok and inv_ok and indep_ok and seed_ok and count_ok
          and all(counts) and total == TOTAL_Lcg
          and total == sum(r["lcg_steps"] for r in rows))
    detail = ("12 intervals forward-walk to B95 lcg_state in lcg_steps %s; inverse walk to start "
              "%s; independent inline-constant loop %s; unseeded prev_lcg walk misses the "
              "boundary for all 7 seeded intervals %s; counts %d/12 == B95 lcg_steps %s; "
              "total %d == %d"
              % (walk_ok, inv_ok, indep_ok, seed_ok, sum(counts), count_ok, total, TOTAL_Lcg))
    return ok, detail


def gate_g2(st):
    chains, ranges = st["chains"], st["ranges"]
    rngs = [(r["lo"], r["hi"]) for r in ranges] + [c.IDENTITY]
    checked, bad = 0, 0
    ident_ok, bounds_ok, swap_ok = True, True, True
    raw, buckets2, buckets1 = [], set(), set()
    for ch in chains:
        prev = ch["start"]
        for s in ch["states"]:
            v = s & c.MASK16
            raw.append(v)
            if c.collapse(v, 0, 0x10000) != v:
                ident_ok = False
            tgt_s, tgt_out = rc.lcg_draw(prev, 0, 0x10000)
            if tgt_s != s or tgt_out != v:
                ident_ok = False
            for lo, hi in rngs:
                got_s, got_out = rc.lcg_draw(prev, lo, hi)
                exp = c.collapse(v, lo, hi)
                checked += 1
                if got_s != s or got_out != exp:
                    bad += 1
                if hi > lo and not (lo <= got_out < hi):
                    bounds_ok = False
                if hi != lo and rc.lcg_draw(prev, hi, lo)[1] != exp:
                    swap_ok = False
                if (lo, hi) == (0, 2):
                    buckets2.add(got_out)
                if (lo, hi) == (0, 1):
                    buckets1.add(got_out)
            prev = s
    ok = (bad == 0 and checked == len(raw) * len(rngs) and ident_ok and bounds_ok
          and swap_ok and buckets2 == {0, 1} and buckets1 == {0}
          and len(set(raw)) == len(raw) and len(set(raw)) > len(buckets2))
    detail = ("draws %d x %d ranges (15 literal + identity) = %d checks, %d mismatches; "
              "identity collapse(v,0,0x10000)==v %s; bounds [lo,hi) %s; swapped args %s; "
              "(0,2) buckets %s; (0,1) buckets %s; distinct raw %d -> 2 buckets (collapse)"
              % (len(raw), len(rngs), checked, bad, ident_ok, bounds_ok, swap_ok,
                 sorted(buckets2), sorted(buckets1), len(set(raw))))
    return ok, detail


def gate_g3(st):
    table, rows = st["table"], st["rows"]
    count_ok = (len(table) == 12 and all(t["n"] == r["lcg_steps"]
                                         for t, r in zip(table, rows)))
    firsts = {t["turn"]: t["first"] for t in table}
    lasts = {t["turn"]: t["last"] for t in table}
    pin_ok = (all(firsts[k] == v for k, v in FIRST_PINS)
              and all(lasts[k] == v for k, v in LAST_PINS))
    s0 = (0x12345678 * B_LCG_MUL + B_LCG_ADD) & 0xffffffff
    derived_ok = firsts.get(0) == (s0 & 0xffff)
    dist_ok = all(t["distinct"] == t["n"] for t in table)
    td = c.table_digest(table)
    ok = count_ok and pin_ok and derived_ok and dist_ok and td == TABLE_DIGEST_PIN
    detail = ("table rows 12 counts == B95 lcg_steps %s; first/last pins %s; first of "
              "interval 0 == (%#x*%#x+%#x)&0xffff = %d %s; distinct==n %s; table sha16 %s pin %s"
              % (count_ok, pin_ok, 0x12345678, B_LCG_MUL, B_LCG_ADD, s0 & 0xffff,
                 derived_ok, dist_ok, td, TABLE_DIGEST_PIN))
    return ok, detail


def gate_g4(st, st2):
    blob, digest = st["blob"], st["digest"]
    dec = hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]
    sha_ok = (digest == dec == DIGEST_PIN and len(blob) == BLOB_BYTES_PIN)
    det_ok = st2["blob"] == blob and st2["digest"] == digest
    rt = json.loads(blob)
    shape_ok = (
        rt == st["art"] and rt.get("schema") == SCHEMA
        and set(rt) == {"schema", "b95_sha16", "boundaries", "ranges", "intervals",
                        "table_digest", "totals"}
        and rt["b95_sha16"] == SHA_B95_PIN and rt["table_digest"] == TABLE_DIGEST_PIN
        and len(rt["boundaries"]) == 13 and len(rt["ranges"]) == 15
        and len(rt["intervals"]) == 12
        and all(set(iv) == {"turn", "year", "seed", "start", "end", "values"}
                for iv in rt["intervals"])
        and sum(len(iv["values"]) for iv in rt["intervals"]) == TOTAL_Lcg
        and rt["totals"] == {"draws": TOTAL_Lcg, "lcg_steps": TOTAL_Lcg}
        and rt["intervals"][0]["values"][0] == 10103
        and rt["intervals"][11]["values"][-1] == 36458
    )
    ok = det_ok and sha_ok and shape_ok
    detail = ("build1 digest %s build2 digest %s blob identical %s | sha256(blob)[:16] %s pin %s | "
              "artifact %s %d B (pin %d) intervals %d boundaries %d ranges %d shape %s"
              % (digest, st2["digest"], det_ok, dec, DIGEST_PIN, rt.get("schema"), len(blob),
                 BLOB_BYTES_PIN, len(rt.get("intervals", [])), len(rt.get("boundaries", [])),
                 len(rt.get("ranges", [])), shape_ok))
    return ok, detail


def b101_join(st, say):
    """Optional B101 join (never a gate, never in the digest): pair each
    interval's reconstructed draw values with B101's per-turn call-site rows."""
    p = os.path.join(ROOT, "evidence", "b101_drawcalls.txt")
    if not os.path.isfile(p):
        say("optional B101 join: evidence/b101_drawcalls.txt not on origin/main - skipped (never a gate)")
        return
    rows = {}
    in_g3 = False
    for ln in rd("evidence/b101_drawcalls.txt").splitlines():
        if ln.startswith("G3  per-turn LCG call-site histogram"):
            in_g3 = True
            continue
        if in_g3 and ln.startswith("per-turn advances"):
            break
        if in_g3:
            m = re.match(r"\s*(\d+)\s+(0x[0-9a-f]+)\s+\S+\s+draw\s+(\S+)\s+(\d+)\s*$", ln)
            if m:
                rows.setdefault(int(m.group(1)), []).append(
                    (m.group(2), m.group(3), int(m.group(4))))
    say("optional B101 join (never a gate): per-turn call-site rows vs reconstructed values")
    ok = True
    for ch in st["chains"]:
        sites = rows.get(ch["turn"], [])
        tot = sum(c for _s, _f, c in sites)
        if tot != len(ch["values"]):
            ok = False
        say("turn %2d: n=%2d first=%5d last=%5d | %s (sum %d) match=%s"
            % (ch["turn"], len(ch["values"]), ch["values"][0], ch["values"][-1],
               ", ".join("%s %s x%d" % r for r in sites), tot, tot == len(ch["values"])))
    say("optional B101 join per-turn totals match reconstructed n: %s" % ok)


def evaluate():
    R = Report()
    R.say("B102  sim.rngreplay: replay the game-LCG draws from the B95 boundary states -")
    R.say("      v = state & 0xffff (range-collapse identity value); counts == B95 lcg_steps.")
    R.say("UNMODELED: per-call (lo,hi) args / call-site attribution (B101-B96); CRT stream; "
          "step-only calls; trailing round-62 seed; no box, no /proc, no gdb, no game binary.")
    st = build_all()
    st2 = build_all()
    b101_join(st, R.say)
    R.say("")
    R.say("per-interval draw values (range-collapse identity v), B95 evidence/b95_draws.txt:13-25")
    R.say("turn year  seed   n  first  last  distinct  sha16(values)")
    for t in st["table"]:
        R.say("%4d %4d %5s %3d %6d %5d %6d    %s"
              % (t["turn"], t["year"], t["seed"] if t["seed"] is not None else "-", t["n"],
                 t["first"], t["last"], t["distinct"], t["sha16"]))
    R.say("")
    checks = [
        ("G0 pins + B95 parse", gate_g0(st)),
        ("G1 chain reconstruction + counts", gate_g1(st)),
        ("G2 range-collapse mapping", gate_g2(st)),
        ("G3 per-interval table + pins", gate_g3(st)),
        ("G4 determinism + artifact", gate_g4(st, st2)),
    ]
    for name, (ok, detail) in checks:
        R.gate(name, ok, detail)
    return st["art"], st["digest"], R, st


def accept(out_path=EVID):
    art, digest, R, _st = evaluate()
    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        R.say("FAIL B102: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc_ = 1
    else:
        R.say("PASS B102: %d/%d gates  digest %s" % (n_ok, n_all, digest))
        rc_ = 0
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return rc_


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.rngreplay")
    ap.add_argument("--out", default=EVID)
    a = ap.parse_args(argv)
    return accept(out_path=a.out)


if __name__ == "__main__":
    sys.exit(main())

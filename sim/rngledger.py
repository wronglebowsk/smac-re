"""sim.rngledger - rung B108 (slice P66): the forced-seed per-turn RNG ledger.

Joins the three pinned sources of the forced-clock (0x12345678) 12-interval run:
B95 boundary states + lcg_steps, B101 per-turn per-site call-site histogram,
B102 reconstructed draw values -> one per-interval event list, 107 events:
  (interval, position, site, caller fn, raw value).

RECONSTRUCTION RULE R-ORD1 (stated, NOT a hook fact): B101 pins per-interval
site COUNTS only; each interval's sites are taken in ascending site-address
order, each site occupying `count` consecutive positions, and the interval's
B102 values fill positions 0..n-1 in B102 draw order.  This ordering is a
deterministic reconstruction, NOT the literal hook-log order.

  python3 -u -m sim.rngledger  ->  PASS B108: <n>/<n> gates  digest <hex16>
  writes evidence/b108_rngledger.txt.  Pure text reads; no box, /proc, gdb,
  game-binary load.
"""
import argparse
import hashlib
import json
import os
import sys

from . import rngreplay as b102
from . import rngreplaycore as rc
from . import rngledgercore as c

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b108_rngledger.txt")
B95 = "evidence/b95_draws.txt"
B101 = "evidence/b101_drawcalls.txt"
B102 = "evidence/b102_rngreplay.txt"
SCHEMA = "smac-rngledger/1"

# Commit-time pins (measured from committed evidence).
SHA_B95_PIN = "32e1a29713db9966"
HIST_SHA16_PIN = "3ceab8711f8105d7"
B102_DIGEST_PIN = "9a6a9efdeb249dbd"
VALUES_DIGEST_PIN = "3b4ecbbdf8a73101"
N_HIST_ROWS = 23
N_SITES = 6
N_INTERVALS = 12
TOTAL_EVENTS = 107
TOTAL_LCG = 107
TOTAL_CRT = 7092
SITE_FN_PIN = {0x519d54: "FUN_00519b00", 0x519dbe: "FUN_00519b00",
               0x51a6fc: "FUN_00519b00", 0x588577: "FUN_00585720",
               0x5aa212: "FUN_005aa030", 0x5ebb62: "FUN_005ebb36"}
DIGEST_PIN = "e7b72ac44cf32bde"
BLOB_BYTES_PIN = 10116


def sha16(rel):
    with open(os.path.join(ROOT, rel), "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def rd(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace") as fh:
        return fh.read()


def blocks_for(hist, turn):
    """R-ORD1 block order for one interval (owner: rngledgercore.r_ord1_blocks)."""
    return c.r_ord1_blocks(hist, turn)


def values_of(ch):
    """The interval's B102 draw values in draw order."""
    return list(ch["values"])


def build_all():
    t95, t101, t102 = rd(B95), rd(B101), rd(B102)
    rows95 = rc.parse_rows(t95)
    bounds = rc.parse_boundaries(t95)
    hist = c.parse_b101_hist(t101)
    tab102 = c.parse_b102_table(t102)
    rr = b102.build_all()
    intervals = [{"turn": ch["turn"], "year": ch["year"], "seed": ch["seed"],
                  "start": ch["start"], "end": ch["end"],
                  "values": list(ch["values"])} for ch in rr["chains"]]
    events = []
    for iv in intervals:
        blocks = [{"turn": iv["turn"], "site": s, "caller": fn, "count": n}
                  for s, fn, n in blocks_for(hist, iv["turn"])]
        events.extend(c.build_events(blocks, values_of(iv), iv["turn"]))
    art = {
        "schema": SCHEMA,
        "order_rule": c.R_ORD1,
        "sources": {"b95_sha16": sha16(B95),
                    "b101_hist_sha16": c.hist_sha16(hist),
                    "b102_digest": rr["digest"]},
        "intervals": [{"turn": iv["turn"], "year": iv["year"], "n": len(iv["values"]),
                       "values_sha16": c.value_sha16(iv["values"])} for iv in intervals],
        "events": events,
    }
    st = {"t95": t95, "t101": t101, "t102": t102, "rows95": rows95, "bounds": bounds,
          "hist": hist, "tab102": tab102, "rr": rr, "intervals": intervals,
          "events": events, "art": art, "blob": c.blob_of(art), "digest": c.digest_of(art)}
    return st


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def gate_g0(st):
    rows, bounds, hist, tab102, rr = (st["rows95"], st["bounds"], st["hist"],
                                      st["tab102"], st["rr"])
    sha_ok = sha16(B95) == SHA_B95_PIN
    rows_ok = (len(rows) == 12 and [r["turn"] for r in rows] == list(range(12))
               and [r["year"] for r in rows] == list(range(2151, 2163))
               and all(r["lcg_steps"] > 0 for r in rows))
    bnd_ok = (len(bounds) == 13 and [b["t"] for b in bounds] == list(range(13))
              and bounds[0]["lcg"] == 0x12345678)
    tcrt, tlcg = rc.parse_totals(st["t95"])
    tot_ok = tcrt == TOTAL_CRT and tlcg == TOTAL_LCG
    hist_ok = len(hist) == N_HIST_ROWS and c.hist_sha16(hist) == HIST_SHA16_PIN
    callers = c.site_callers(hist)
    map_ok = (len(callers) == N_SITES and callers == SITE_FN_PIN
              and all(r["kind"] == "draw" and r["via"] == "625af1" for r in hist))
    per_ok = True
    for r in rows:
        if sum(h["count"] for h in hist if h["turn"] == r["turn"]) != r["lcg_steps"]:
            per_ok = False
    b102_ok = (rr["digest"] == B102_DIGEST_PIN and len(tab102) == N_INTERVALS
               and all(tab102.get(ch["turn"], {}).get("sha16") == c.value_sha16(ch["values"])
                       and tab102.get(ch["turn"], {}).get("n") == len(ch["values"])
                       for ch in rr["chains"]))
    ok = (sha_ok and rows_ok and bnd_ok and tot_ok and hist_ok and map_ok
          and per_ok and b102_ok)
    detail = ("b95 sha16 %s pin %s; rows 12 %s; boundaries 13 %s; totals crt %s lcg %s %s; "
              "B101 hist rows %d %s; sites %d mapped to ghidra_out fns %s; per-turn hist "
              "counts == B95 lcg_steps %s; B102 digest %s pin %s + 12 values sha16 rows %s"
              % (sha16(B95), SHA_B95_PIN, rows_ok, bnd_ok, tcrt, tlcg, tot_ok,
                 len(hist), hist_ok, len(callers), map_ok, per_ok, rr["digest"],
                 B102_DIGEST_PIN, b102_ok))
    return ok, detail


def gate_g1(st):
    """Per-interval per-site counts == B101 histogram pin."""
    hist, events = st["hist"], st["events"]
    led = {}
    for e in events:
        key = (e["interval"], e["site"], e["caller"])
        led[key] = led.get(key, 0) + 1
    exp = {(r["turn"], "0x%x" % r["site"], r["caller"]): r["count"] for r in hist}
    counts_ok = led == exp
    total = sum(led.values())
    tot_ok = total == TOTAL_EVENTS == len(events)
    hd = c.hist_sha16(hist)
    pin_ok = hd == HIST_SHA16_PIN
    blocks = len(exp)
    turns = sorted(set(k[0] for k in led))
    turns_ok = turns == list(range(N_INTERVALS))
    ok = counts_ok and tot_ok and pin_ok and blocks == N_HIST_ROWS and turns_ok
    detail = ("per-interval per-site counts == B101 hist rows %s; blocks %d (pin %d); "
              "total %d == %d == events %d %s; intervals %d %s; recomputed hist sha16 %s "
              "pin %s %s"
              % (counts_ok, blocks, N_HIST_ROWS, total, TOTAL_EVENTS, len(events),
                 tot_ok, len(turns), turns_ok, hd, HIST_SHA16_PIN, pin_ok))
    return ok, detail


def gate_g2(st):
    """Values == B102 pin: ledger values at (interval, position) == B102 values."""
    chains = {ch["turn"]: ch["values"] for ch in st["rr"]["chains"]}
    bad, checked = 0, 0
    for e in st["events"]:
        vals = chains.get(e["interval"], [])
        p = e["position"]
        checked += 1
        if p >= len(vals) or e["value"] != vals[p]:
            bad += 1
    tab = st["tab102"]
    sha_ok = (len(tab) == N_INTERVALS
              and all(c.value_sha16(chains[ch["turn"]]) == tab.get(ch["turn"], {}).get("sha16")
                      for ch in st["rr"]["chains"]))
    pin_ok = st["rr"]["digest"] == B102_DIGEST_PIN
    vd = c.values_digest([{"turn": ch["turn"], "values": chains[ch["turn"]]}
                          for ch in st["rr"]["chains"]])
    vd_ok = vd == VALUES_DIGEST_PIN
    ev_ok = (all(e["value"] == chains[e["interval"]][e["position"]]
                 for e in st["events"]) and checked == TOTAL_EVENTS)
    ok = bad == 0 and checked == TOTAL_EVENTS and sha_ok and pin_ok and vd_ok and ev_ok
    detail = ("ledger events checked %d, value mismatches vs B102 %d; per-interval values "
              "sha16 == B102 evidence rows %s; B102 build digest == pin %s %s; values digest "
              "%s pin %s %s"
              % (checked, bad, sha_ok, st["rr"]["digest"], pin_ok, vd, VALUES_DIGEST_PIN,
                 vd_ok))
    return ok, detail


def gate_g3(st):
    """Ledger structure + R-ORD1 reconstruction rule."""
    events, hist, art = st["events"], st["hist"], st["art"]
    order_ok = art.get("order_rule") == c.R_ORD1
    keys = [(e["interval"], e["position"]) for e in events]
    uniq_ok = len(set(keys)) == len(keys) and sorted(keys) == keys
    struct_ok, contig_ok, blocks_ok = True, True, True
    for t in range(N_INTERVALS):
        evs = [e for e in events if e["interval"] == t]
        if [e["position"] for e in evs] != list(range(len(evs))):
            contig_ok = False
        # R-ORD1 expected site sequence: ascending sites, counts from B101 hist
        exp_sites = []
        for r in sorted((r for r in hist if r["turn"] == t),
                        key=lambda r: r["site"]):
            exp_sites.extend(["0x%x" % r["site"]] * r["count"])
        if [e["site"] for e in evs] != exp_sites:
            blocks_ok = False
        for e in evs:
            if set(e) != {"interval", "position", "site", "caller", "value"}:
                struct_ok = False
    counts = [len([e for e in events if e["interval"] == t]) for t in range(N_INTERVALS)]
    tot_ok = len(events) == TOTAL_EVENTS and sum(counts) == TOTAL_EVENTS
    ok = order_ok and uniq_ok and struct_ok and contig_ok and blocks_ok and tot_ok
    detail = ("12 intervals, %d events; (interval, position) unique sorted %s; fields %s; "
              "positions contiguous 0..n-1 %s; site blocks == ascending-site R-ORD1 %s; "
              "order rule declared %s; counts %s"
              % (len(events), uniq_ok, struct_ok, contig_ok, blocks_ok, order_ok, counts))
    return ok, detail


def gate_g4(st, st2):
    blob, digest = st["blob"], st["digest"]
    dec = hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]
    sha_ok = (digest == dec == DIGEST_PIN and len(blob) == BLOB_BYTES_PIN)
    det_ok = st2["blob"] == blob and st2["digest"] == digest
    rt = json.loads(blob)
    shape_ok = (
        rt == st["art"] and rt.get("schema") == SCHEMA
        and set(rt) == {"schema", "order_rule", "sources", "intervals", "events"}
        and rt["order_rule"] == c.R_ORD1
        and rt["sources"]["b95_sha16"] == SHA_B95_PIN
        and rt["sources"]["b102_digest"] == B102_DIGEST_PIN
        and rt["sources"]["b101_hist_sha16"] == HIST_SHA16_PIN
        and len(rt["intervals"]) == N_INTERVALS
        and sum(iv["n"] for iv in rt["intervals"]) == TOTAL_EVENTS
        and len(rt["events"]) == TOTAL_EVENTS
        and all(set(e) == {"interval", "position", "site", "caller", "value"}
                for e in rt["events"])
    )
    ok = det_ok and sha_ok and shape_ok
    detail = ("build1 digest %s build2 digest %s blob identical %s | sha256(blob)[:16] %s "
              "pin %s | artifact %s %d B (pin %d) intervals %d events %d shape %s"
              % (digest, st2["digest"], det_ok, dec, DIGEST_PIN, rt.get("schema"),
                 len(blob), BLOB_BYTES_PIN, len(rt.get("intervals", [])),
                 len(rt.get("events", [])), shape_ok))
    return ok, detail


def evaluate():
    R = Report()
    R.say("B108  sim.rngledger: forced-seed per-turn RNG ledger - join B95 boundary states,")
    R.say("      B101 call-site histogram and B102 values into one per-interval event list")
    R.say("      (interval, position, site, caller fn, raw value), 107 events.")
    R.say("UNMODELED: literal hook-log within-interval order (B101 pins counts only; R-ORD1 is a")
    R.say("deterministic reconstruction); per-call (lo,hi) args; CRT stream; reseed events; no box.")
    R.say("order rule: " + c.R_ORD1)
    st = build_all()
    st2 = build_all()
    R.say("")
    R.say("per-interval event ledger (R-ORD1 reconstruction; 107 events)")
    R.say("int year pos site       caller          value")
    for e in st["events"]:
        R.say("%3d %4d %3d %-10s %-14s %5d"
              % (e["interval"], st["intervals"][e["interval"]]["year"], e["position"],
                 e["site"], e["caller"], e["value"]))
    R.say("")
    checks = [
        ("G0 pins + three-source parse", gate_g0(st)),
        ("G1 per-interval per-site counts == B101", gate_g1(st)),
        ("G2 values == B102 pin", gate_g2(st)),
        ("G3 ledger structure + R-ORD1", gate_g3(st)),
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
        R.say("FAIL B108: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        code = 1
    else:
        R.say("PASS B108: %d/%d gates  digest %s" % (n_ok, n_all, digest))
        code = 0
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return code


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.rngledger")
    ap.add_argument("--out", default=EVID)
    a = ap.parse_args(argv)
    return accept(out_path=a.out)


if __name__ == "__main__":
    sys.exit(main())

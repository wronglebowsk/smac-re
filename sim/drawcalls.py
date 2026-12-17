"""sim.drawcalls - rung B101 (slice P59): draw-call attribution on the box.

With the forced clock 0x12345678 (hook evidence/b101_hook.gdb) two independent fresh
gdb runs from m54b_clean record every advance of the game LCG (ds:0x999fa0): the draw
body FUN_00625a0f @ 0x625a0f and the step-only body FUN_00625a89 @ 0x625a89, guarded
by ECX == 0x999fa0, with the caller return address, args, year/round and lcg_before.
Events are resolved through the one-frame wrappers (FUN_00625af1 ret 0x625b06,
FUN_00625b08 ret 0x625b15) to the call site, mapped to its enclosing ghidra_out
function, and tabulated per turn (call-site histogram).  Per-turn totals MUST equal
B95's pinned lcg_steps for the same 12 intervals (evidence/b95_draws.txt:14-25).

  python3 -u -m sim.drawcalls  ->  PASS B101: <n>/<n> gates  digest <hex16>
  writes evidence/b101_drawcalls.txt.  Zero box, zero /proc, zero gdb, zero binary load.
"""
import argparse
import hashlib
import json
import os
import sys
from collections import Counter

from . import drawcallscore as C
from . import drawschedcore as ds

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b101_drawcalls.txt")
TARGET_OF = {("draw", "625af1"): 0x625af1, ("draw", "direct"): 0x625a0f,
             ("step", "625b08"): 0x625b08, ("step", "direct"): 0x625a89}


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def _evlist(log):
    return [C.event_tuple(e) for e in log["events"]]


def _seedlist(log):
    return [C.seed_tuple(s) for s in log["seeds"]]


def build_all():
    la, lb = C.parse_log(C.GDB_A), C.parse_log(C.GDB_B)
    ta, tb = ds.load_trace(C.TRACE_A), ds.load_trace(C.TRACE_B)
    ranges = C.func_ranges()
    ha, hb = C.hist_rows(la, ranges), C.hist_rows(lb, ranges)
    rows, unmapped = C.site_fn_rows(ranges, [la, lb])
    b95 = C.b95_rows()
    ch_a, ch_b = C.chain_check(la), C.chain_check(lb)
    counts_a, counts_b = C.per_turn_counts(la), C.per_turn_counts(lb)

    def per_turn(hist):
        d = {}
        for (turn, site, via, kind, fn), n in hist:
            d.setdefault(turn, []).append({"site": site, "fn": fn, "via": via,
                                           "kind": kind, "count": n})
        return d

    pa, pb = per_turn(ha), per_turn(hb)
    per_turn_rows = []
    for k in range(C.TURNS):
        per_turn_rows.append({
            "turn": k, "year": la["boundaries"][k + 1]["year"],
            "advances": counts_a[k], "b95_year": b95[k][1], "b95_crt_steps": b95[k][2],
            "b95_lcg_steps": b95[k][3], "ok": counts_a[k] == b95[k][3],
            "hist": pa.get(k, []),
        })

    def run_obj(log, trace, rel):
        return {"log": rel, "trace": None, "sha16_log": C.sha16_file(rel),
                "pid": trace["state"].get("pid"), "seed": trace["seed"],
                "boundaries": log["boundaries"], "seeds": log["seeds"],
                "events": log["events"],
                "pre_events": sum(1 for e in log["events"] if e["turn"] < 0),
                "post_events": sum(1 for e in log["events"] if e["turn"] >= C.TURNS)}

    ra = run_obj(la, ta, C.GDB_A)
    ra["trace"] = C.TRACE_A
    ra["sha16_trace"] = C.sha16_file(C.TRACE_A)
    rb = run_obj(lb, tb, C.GDB_B)
    rb["trace"] = C.TRACE_B
    rb["sha16_trace"] = C.sha16_file(C.TRACE_B)

    art = {
        "schema": C.SCHEMA,
        "forced_clock": {"value": C.FORCED_CLOCK, "hex": C.FORCED_HEX},
        "game_lcg": {"addr": "0x%08x" % C.GAME_LCG, "draw_body": "0x625a0f",
                     "draw_wrapper": "0x625af1", "step_body": "0x625a89",
                     "step_wrapper": "0x625b08", "seed_setter": "0x625ad4",
                     "wrap_draw_ret": "0x%06x" % C.WRAP_DRAW_RET,
                     "wrap_step_ret": "0x%06x" % C.WRAP_STEP_RET},
        "hook": {"path": C.HOOK_GDB, "bps": list(C.HOOK_BPS), "ecx_guard": C.ECX_GUARD,
                 "mem_reads": list(C.HOOK_MEM_READS), "boundary_bp": C.BOUNDARY_BP,
                 "year_store": C.YEAR_STORE},
        "runs": {"a": ra, "b": rb},
        "equal": {"events": _evlist(la) == _evlist(lb), "seeds": _seedlist(la) == _seedlist(lb),
                  "boundaries": ds.compare_boundaries(la["boundaries"], lb["boundaries"]) == [],
                  "hist": ha == hb},
        "per_turn": per_turn_rows,
        "totals": {"advances": sum(counts_a), "b95_lcg": sum(r[3] for r in b95),
                   "b95_pin": list(C.B95_LCG_PIN), "pre_events": ra["pre_events"],
                   "post_events": ra["post_events"]},
        "mapping": [{"site": s, "fn": fn, "file": f, "line": ln} for s, fn, f, ln in rows],
        "unmapped": [hex(s) for s in unmapped],
        "site_fn_sha16": C.site_fn_sha16(rows),
        "chain": {"bad_a": ch_a[0], "ok_a": all(ch_a[1]), "bad_b": ch_b[0],
                  "ok_b": all(ch_b[1])},
    }
    blob = C.blob_of(art)
    return {"la": la, "lb": lb, "ta": ta, "tb": tb, "ranges": ranges, "ha": ha, "hb": hb,
            "rows": rows, "unmapped": unmapped, "b95": b95, "ch_a": ch_a, "ch_b": ch_b,
            "counts_a": counts_a, "counts_b": counts_b, "art": art, "blob": blob,
            "digest": C.digest_of(art)}


def table_lines(st):
    out = ["",
           "G3  per-turn LCG call-site histogram (forced clock 0x12345678), interval turn = "
           "boundary turn -> turn+1:",
           "turn site       via     kind  caller          count",
           ]
    for (turn, site, via, kind, fn), n in st["ha"]:
        out.append("%4d 0x%06x %-7s %-5s %-14s %5d" % (turn, site, via, kind, fn or "UNMAPPED", n))
    out.append("per-turn advances (A==B=%s): %s" % (st["counts_a"] == st["counts_b"], st["counts_a"]))
    out.append("B95 pinned lcg_steps (evidence/b95_draws.txt:14-25): %s"
               % [r[3] for r in st["b95"]])
    out.append("site -> caller fn (ghidra_out): " + " | ".join(
        "0x%x %s (%s:%d)" % (s, fn, f, ln) for s, fn, f, ln in st["rows"]))
    b = st["la"]["boundaries"]
    ev = sum(1 for x in st["la"]["stream"] if x.get("kind") in ("draw", "step")
             and 0 <= x["turn"] < C.TURNS)
    sd = sum(1 for x in st["la"]["stream"] if x.get("kind") == "seed"
             and 0 <= x["turn"] < C.TURNS)
    out.append("G4 chain: per-turn ok %s; walked %d events + %d seed resets per run, boundary "
               "closes %d; first interval 0x%08x->0x%08x, last 0x%08x->0x%08x"
               % (st["ch_a"][1], ev, sd, sum(1 for x in st["ch_a"][1] if x),
                  b[0]["lcg"], b[1]["lcg"], b[C.TURNS - 1]["lcg"], b[C.TURNS]["lcg"]))
    out.append("static call-site census evidence/b101_callsites.txt sha16 %s: 115 calls to the "
               "family (625af1 96, 625a0f 9, 625ad4 9, 625a89 1 inside 625b08, 625b08 0); live "
               "sites 6/6 are call+5 -> 625af1"
               % C.sha16_file(C.CALLSITES_EVID))
    out.append("outside the 12 intervals: pre-boundary-t0 boot draws %d, post-boundary-12 draws %d"
               % (st["art"]["totals"]["pre_events"], st["art"]["totals"]["post_events"]))
    return out


def gate_g0(st):
    la, lb, ta, tb = st["la"], st["lb"], st["ta"], st["tb"]
    src = C.cens.rd(C.HOOK_GDB)
    ph = C.sha16(src)
    hook_ok = (ph == C.SHA_HOOK
               and all(("break *%s" % a) in src for a in C.HOOK_BPS)
               and src.count(C.ECX_GUARD) >= 2
               and all(x in src for x in C.HOOK_MEM_READS)
               and "set $eax = 0x12345678" in src
               and "set $ptd = $eax" in src
               and C.BOUNDARY_BP in src
               and "0x6259da" not in src)
    logs_ok = True
    for g in (la, lb):
        logs_ok = logs_ok and (
            len(g["bps"]) == len(C.HOOK_BPS) and set(g["bps"]) == set(C.HOOK_BPS)
            and set(s for s, _ in g["timehook"]) == set(C.SITES)
            and all(v == C.FORCED_CLOCK for _, v in g["timehook"])
            and g["crt"] and all(v == C.FORCED_CLOCK for v in g["crt"])
            and g["lcg_init"] and all(v == C.FORCED_CLOCK for v in g["lcg_init"])
            and all(v == C.FORCED_CLOCK for v in g["lcg_climate"]))
    bounds_ok = True
    for g in (la, lb):
        b = g["boundaries"]
        ys = b[1:]
        r1 = ys[0]["round"] if ys else 0
        bounds_ok = bounds_ok and (
            len(b) == C.BOUNDARIES and b[0]["t"] == 0 and b[0]["src"] == "seed"
            and b[0]["crt"] == C.FORCED_CLOCK and b[0]["lcg"] == C.FORCED_CLOCK
            and b[0]["year"] == 0 and b[0]["round"] == 0
            and [x["year"] for x in ys] == list(range(C.YEAR0 + 1, C.YEAR0 + 1 + C.TURNS))
            and r1 > 0 and [x["round"] for x in ys] == list(range(r1, r1 + C.TURNS))
            and all(x["t"] == i + 1 and x["src"] == "yearstore" and x["ptd"] != 0
                    for i, x in enumerate(ys))
            and len({x["crt"] for x in b}) > 2 and len({x["lcg"] for x in b}) > 2)

    def trace_ok(t):
        av = t["argv"]
        return (t["type"] == "start" and t["turns"] == C.TURNS and len(t["rows"]) == C.TURNS
                and "--no-orders" in av and "--no-verify" in av
                and "--turns" in av and av[av.index("--turns") + 1] == str(C.TURNS)
                and [r["year_before"] for r in t["rows"]] == list(range(C.YEAR0, C.YEAR0 + C.TURNS))
                and [r["year_after"] for r in t["rows"]]
                == list(range(C.YEAR0 + 1, C.YEAR0 + 1 + C.TURNS))
                and t["state"].get("year") == C.YEAR0)
    indep = (ta["seed"] != tb["seed"] and ta["state"].get("pid") != tb["state"].get("pid"))
    cross_ok = ([r["year_after"] for r in ta["rows"]]
                == [x["year"] for x in la["boundaries"][1:C.TURNS + 1]]
                and [r["year_after"] for r in tb["rows"]]
                == [x["year"] for x in lb["boundaries"][1:C.TURNS + 1]])
    ok = (hook_ok and logs_ok and bounds_ok and trace_ok(ta) and trace_ok(tb) and indep
          and cross_ok and C.sha16_file(C.GDB_A) == C.SHA_GDB_A
          and C.sha16_file(C.GDB_B) == C.SHA_GDB_B
          and C.sha16_file(C.TRACE_A) == C.SHA_TRACE_A
          and C.sha16_file(C.TRACE_B) == C.SHA_TRACE_B)
    detail = ("hook %s sha16 %s pin %s breaks %d bps (B95 10 + 0x625a0f + 0x625a89), ecx "
              "guard x%d; logs A %s pin %s B %s pin %s; forced clock %d at sites %s both; "
              "CRT_SRAND/LCG_INIT == %d; boundaries %d/%d (t0 seed year 0 round 0; years "
              "%d..%d rounds %d..%d); traces %d/%d rows 12 pid %s/%s seed %s/%s; trace sha16 "
              "A %s pin %s B %s pin %s; trace years == gdb boundary years %s"
              % (C.HOOK_GDB, ph, C.SHA_HOOK, len(C.HOOK_BPS), src.count(C.ECX_GUARD),
                 C.sha16_file(C.GDB_A), C.SHA_GDB_A, C.sha16_file(C.GDB_B), C.SHA_GDB_B,
                 C.FORCED_CLOCK, [s for s, _ in la["timehook"]], C.FORCED_CLOCK,
                 len(la["boundaries"]), len(lb["boundaries"]), C.YEAR0 + 1,
                 C.YEAR0 + C.TURNS, la["boundaries"][1]["round"], lb["boundaries"][C.TURNS]["round"],
                 len(ta["rows"]), len(tb["rows"]), ta["state"].get("pid"),
                 tb["state"].get("pid"), ta["seed"], tb["seed"],
                 C.sha16_file(C.TRACE_A), C.SHA_TRACE_A,
                 C.sha16_file(C.TRACE_B), C.SHA_TRACE_B, cross_ok))
    return ok, detail


def gate_g1(st):
    la, lb = st["la"], st["lb"]
    ea, eb = _evlist(la), _evlist(lb)
    sa, sb = _seedlist(la), _seedlist(lb)
    eq_ev, eq_sd = ea == eb, sa == sb
    eq_b = ds.compare_boundaries(la["boundaries"], lb["boundaries"]) == []
    eq_h = st["ha"] == st["hb"]
    ecx_ok = all(e["ecx"] == C.GAME_LCG for e in la["events"] + lb["events"])
    i = next(i for i, e in enumerate(lb["events"]) if e["turn"] == 3)
    syn = [dict(e) for e in lb["events"]]
    syn[i]["lcg_before"] ^= 1
    p1 = [C.event_tuple(e) for e in syn] != ea
    syn = [dict(e) for e in lb["events"]]
    syn[i]["site"] ^= 0x10
    p2 = [C.event_tuple(e) for e in syn] != ea
    syns = [dict(s) for s in lb["seeds"]]
    syns[0]["arg"] ^= 1
    p3 = [C.seed_tuple(s) for s in syns] != sa
    synb = [dict(x) for x in lb["boundaries"]]
    synb[4]["crt"] ^= 1
    p4 = ds.compare_boundaries(la["boundaries"], synb) != []
    ok = eq_ev and eq_sd and eq_b and eq_h and ecx_ok and p1 and p2 and p3 and p4
    detail = ("events A %d B %d equal %s; seeds %d/%d equal %s; boundaries equal %s; hist "
              "equal %s; ecx==0x999fa0 all %s; probes flip lcg_before %s flip site %s flip "
              "seed arg %s flip boundary crt %s; outside intervals pre %d post %d"
              % (len(ea), len(eb), eq_ev, len(sa), len(sb), eq_sd, eq_b, eq_h, ecx_ok,
                 p1, p2, p3, p4, st["art"]["totals"]["pre_events"],
                 st["art"]["totals"]["post_events"]))
    return ok, detail


def gate_g2(st):
    b95 = st["b95"]
    pin = list(C.B95_LCG_PIN)
    rows_ok = (len(b95) == C.TURNS and [r[0] for r in b95] == list(range(C.TURNS))
               and [r[1] for r in b95] == list(range(C.YEAR0 + 1, C.YEAR0 + 1 + C.TURNS))
               and [r[3] for r in b95] == pin and sum(pin) == C.B95_LCG_TOTAL)
    ca, cb = st["counts_a"], st["counts_b"]
    tot = sum(ca)
    eq = ca == pin and cb == pin and tot == C.B95_LCG_TOTAL
    rng_ok = all(4 <= x <= 16 for x in ca)

    def _counts(evs):
        c = Counter(e["turn"] for e in evs)
        return [c.get(k, 0) for k in range(C.TURNS)]
    ev = C.interval_events(st["la"])
    drop_ok = _counts(ev[:1] + ev[2:]) != pin
    extra_ok = _counts(ev + [dict(ev[0], turn=5)]) != pin
    ok = rows_ok and eq and rng_ok and drop_ok and extra_ok
    detail = ("B95 rows %d turns 0..11 years 2151..2162 pin==parse %s sum %d; counts A %s "
              "B %s == pin %s; each in 4..16 %s; total %d == B95 %d; probes drop-one %s "
              "extra-one %s"
              % (len(b95), [r[3] for r in b95] == pin, sum(r[3] for r in b95), ca, cb, eq,
                 rng_ok, tot, C.B95_LCG_TOTAL, drop_ok, extra_ok))
    return ok, detail


def gate_g3(st):
    la, lb = st["la"], st["lb"]
    rows, unmapped = st["rows"], st["unmapped"]
    sha = C.site_fn_sha16(rows)
    census = C.static_census()
    ranges = st["ranges"]
    cs = C.load_callsites()
    cs_sha_ok = C.sha16_file(C.CALLSITES_EVID) == C.CALLSITES_SHA16
    bad, site_bad = [], []
    for log in (la, lb):
        for e in C.interval_events(log):
            r = C.map_fn(ranges, e["site"])
            callee = C.CALLEE[e["kind"]][e["via"]]
            if r is None or r["fn"] not in census[callee]:
                bad.append((e["turn"], hex(e["site"]), callee, r["fn"] if r else None))
            c = cs.get(e["site"])
            if c is None or c[1] != TARGET_OF[(e["kind"], e["via"])]:
                site_bad.append((e["turn"], hex(e["site"]), hex(c[1]) if c else None))
    syn = ("DRAWCALL call=625a0f ecx=0x00999fa0 w0=0x004abcde w1=0x00000001 w2=0x00000005 "
           "w4=0x00000000 lo=1 hi=5 year=2150 round=50 lcg_before=0x12345678\n"
           "DRAWCALL call=625a0f ecx=0x00999fa0 w0=0x00625b06 w1=0x00000000 w2=0x00000003 "
           "w4=0x004def00 lo=0 hi=3 year=2150 round=50 lcg_before=0x12345678\n"
           "LCGSTEP call=625a89 ecx=0x00999fa0 w0=0x00412345 w1=0x00000000 w2=0x00000000 "
           "year=2150 round=50 lcg_before=0x12345678\n"
           "LCGSTEP call=625a89 ecx=0x00999fa0 w0=0x00625b15 w1=0x00000000 w2=0x00456789 "
           "year=2150 round=50 lcg_before=0x12345678\n")
    se = C.parse_log_text(syn)["events"]
    wrap_probe_ok = ([(e["kind"], e["via"], e["site"]) for e in se]
                     == [("draw", "direct", 0x4abcde), ("draw", "625af1", 0x4def00),
                         ("step", "direct", 0x412345), ("step", "625b08", 0x456789)])
    sums = sum(n for _k, n in st["ha"]), sum(n for _k, n in st["hb"])
    nev = len(C.interval_events(la)), len(C.interval_events(lb))
    hsha = C.hist_sha16(st["ha"])
    hok = hsha == C.HIST_SHA16 and st["ha"] == st["hb"]
    ok = (not unmapped and not bad and not site_bad and cs_sha_ok and wrap_probe_ok
          and sha == C.SITE_FN_SHA16 and sums == nev and hok and len(rows) > 0)
    detail = ("sites %d mapped %d unmapped %d; site->fn sha16 %s pin %s; hist rows %d sha16 "
              "%s pin %s equal A==B %s; census callers %s; callers not in static census %d "
              "%s; callsite census %s sha16 %s pin %s calls %d, live sites not call+5 to the "
              "expected callee %d %s; wrapper/direct parser probe %s; hist total A %d B %d == "
              "interval events %d/%d"
              % (len(rows), len(rows), len(unmapped), sha, C.SITE_FN_SHA16, len(st["ha"]),
                 hsha, C.HIST_SHA16, st["ha"] == st["hb"],
                 {k: len(v) for k, v in sorted(census.items())}, len(bad), bad[:4],
                 C.CALLSITES_EVID, C.sha16_file(C.CALLSITES_EVID), C.CALLSITES_SHA16,
                 len(cs), len(site_bad), site_bad[:4], wrap_probe_ok,
                 sums[0], sums[1], nev[0], nev[1]))
    return ok, detail


def gate_g4(st):
    la, lb = st["la"], st["lb"]
    ba, oka = st["ch_a"]
    bb, okb = st["ch_b"]
    idx = next(i for i, x in enumerate(lb["stream"])
               if x.get("kind") == "draw" and x.get("turn") == 2)

    def _ch(stream):
        return C.chain_check({"boundaries": lb["boundaries"], "stream": stream})[0]
    s0 = lb["stream"]
    p1 = _ch(s0[:idx] + s0[idx + 1:]) != []
    p2 = _ch(s0[:idx + 1] + [dict(s0[idx])] + s0[idx + 1:]) != []
    s3 = [dict(x) for x in s0]
    s3[idx]["lcg_before"] ^= 1
    p3 = _ch(s3) != []
    closes = sum(1 for x in lb["stream"] if x.get("kind") == "draw" and x.get("turn") == 2)
    ok = (not ba and not bb and all(oka) and all(okb) and p1 and p2 and p3 and closes > 0)
    wa = sum(1 for x in la["stream"] if x.get("kind") in ("draw", "step")
             and 0 <= x["turn"] < C.TURNS)
    sa_ = sum(1 for x in la["stream"] if x.get("kind") == "seed" and 0 <= x["turn"] < C.TURNS)
    detail = ("intervals ok A %d/%d B %d/%d; bad A %d B %d; walked %d events + %d seed resets "
              "per run with boundary closes 12; chain prev_lcg->events/seeds->next_lcg every "
              "event one lcg_step; probes drop-event %s dup-event %s flip-before %s; probes at "
              "turn 2 events %d"
              % (sum(oka), len(oka), sum(okb), len(okb), len(ba), len(bb), wa, sa_,
                 p1, p2, p3, closes))
    return ok, detail


def gate_g5(st, st2):
    blob, digest, art = st["blob"], st["digest"], st["art"]
    dec = hashlib.sha256(blob.encode()).hexdigest()[:16]
    sha_ok = (digest == dec == C.DIGEST_PIN and len(blob) == C.BLOB_BYTES_PIN)
    det_ok = (st2["blob"] == blob and st2["digest"] == digest)
    rt = json.loads(blob)
    shape_ok = (
        rt == art and rt.get("schema") == C.SCHEMA
        and rt.get("forced_clock") == {"value": C.FORCED_CLOCK, "hex": C.FORCED_HEX}
        and rt.get("hook") == {"path": C.HOOK_GDB, "bps": list(C.HOOK_BPS),
                               "ecx_guard": C.ECX_GUARD, "mem_reads": list(C.HOOK_MEM_READS),
                               "boundary_bp": C.BOUNDARY_BP, "year_store": C.YEAR_STORE}
        and set(rt.get("runs", {})) == {"a", "b"}
        and all(len(rt["runs"][k]["boundaries"]) == C.BOUNDARIES for k in ("a", "b"))
        and all(len(rt["runs"][k]["events"]) > 0 for k in ("a", "b"))
        and rt.get("equal") == {"events": True, "seeds": True, "boundaries": True,
                                "hist": True}
        and len(rt.get("per_turn", [])) == C.TURNS
        and all(r["ok"] and r["advances"] == r["b95_lcg_steps"] for r in rt["per_turn"])
        and rt.get("totals", {}).get("advances") == C.B95_LCG_TOTAL
        and rt.get("totals", {}).get("b95_lcg") == C.B95_LCG_TOTAL
        and rt.get("unmapped") == []
        and rt.get("chain", {}).get("ok_a") is True and rt.get("chain", {}).get("ok_b") is True)
    ok = det_ok and sha_ok and shape_ok
    detail = ("build1 %s build2 %s blob equal %s | sha256(blob)[:16] %s pin %s | %d B (pin %d) "
              "shape %s" % (digest, st2["digest"], st2["blob"] == blob, dec, C.DIGEST_PIN,
                            len(blob), C.BLOB_BYTES_PIN, shape_ok))
    return ok, detail


def evaluate():
    R = Report()
    R.say("B101  sim.drawcalls: draw-call attribution on the box - forced clock 0x12345678, "
          "game LCG 0x999fa0")
    R.say("      advances hooked at 0x625a0f (draw body) and 0x625a89 (step-only body), ECX ==")
    R.say("      0x999fa0 guard, caller return address + args + turn; wrapped sites resolved")
    R.say("      through FUN_00625af1 (ret 0x625b06) / FUN_00625b08 (ret 0x625b15); 13")
    R.say("      boundaries, 12 intervals; per-turn totals == B95 pinned lcg_steps.")
    R.say("UNMODELED: only calls into 0x625a0f/0x625a89 are attributed (a state write outside "
          "that family would fail completeness); pre-boundary-t0 boot draws and post-boundary-"
          "12 draws are logged but outside the 12 intervals; caller return address resolved at "
          "two stack levels only (one wrapper frame, static census says no deeper); CRT _rand "
          "draws are B95 counts only; single-threaded as in B95; save-load draws land in turn "
          "0's interval; harness trace wall-clock/OCR fields excluded; no replay; no box in "
          "the accept.")
    st = build_all()
    for ln in table_lines(st):
        R.say(ln)
    R.say("")
    st2 = build_all()
    checks = [
        ("G0 pins + capture shape", gate_g0(st)),
        ("G1 two box runs equal", gate_g1(st)),
        ("G2 completeness vs B95 lcg_steps", gate_g2(st)),
        ("G3 call-site histogram + caller names", gate_g3(st)),
        ("G4 LCG chain law", gate_g4(st)),
        ("G5 determinism + artifact", gate_g5(st, st2)),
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
        R.say("FAIL B101: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc_ = 1
    else:
        R.say("PASS B101: %d/%d gates  digest %s" % (n_ok, n_all, digest))
        rc_ = 0
    header = ["B101  draw-call attribution (drawcalls) - evidence",
              "accept: python3 -u -m sim.drawcalls",
              "box capture: evidence/b101_gdb_a.log + evidence/b101_gdb_b.log (gdb hook "
              "evidence/b101_hook.gdb on n100 Wine terran.exe), traces evidence/trace_b101a.jsonl "
              "+ trace_b101b.jsonl",
              "forced clock 0x12345678 (305419896); game LCG 0x999fa0; event interval = "
              "between boundary turn and turn+1"]
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(header + [""] + R.lines) + "\n")
    return rc_


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.drawcalls")
    ap.add_argument("--out", default=EVID)
    a = ap.parse_args(argv)
    return accept(out_path=a.out)


if __name__ == "__main__":
    sys.exit(main())

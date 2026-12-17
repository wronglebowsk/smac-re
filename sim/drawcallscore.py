"""sim.drawcallscore - parsing + call-site law for rung B101 (slice P59).

Reads the two committed gdb draw-call logs (evidence/b101_gdb_a.log / b101_gdb_b.log),
the driver traces and B95's pinned per-turn LCG schedule (evidence/b95_draws.txt) and
maps every game-LCG advance event to its call site + enclosing ghidra_out function.
Pure text reads; no /proc, no gdb, no game binary.
"""
import json
import os
import re
from collections import Counter

from . import drawschedcore as ds
from . import rngattr_graph as G
from . import rngcensus as cens
from . import rngcore as rc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCHEMA = "smac-drawcalls/1"
FORCED_CLOCK = 0x12345678
FORCED_HEX = "0x12345678"
HOOK_GDB = "evidence/b101_hook.gdb"
GDB_A = "evidence/b101_gdb_a.log"
GDB_B = "evidence/b101_gdb_b.log"
TRACE_A = "evidence/trace_b101a.jsonl"
TRACE_B = "evidence/trace_b101b.jsonl"
B95_EVID = "evidence/b95_draws.txt"
CALLSITES_EVID = "evidence/b101_callsites.txt"
B95_TABLE_LINES = (14, 25)      # the 12 per-turn rows of the B95 G3 table
YEAR0 = 2150
TURNS = 12
BOUNDARIES = 13
BOUNDARY_BP = "0x51f554"
YEAR_STORE = "0x51f54f"
GAME_LCG = 0x999fa0
WRAP_DRAW_RET = 0x625b06        # return into FUN_00625af1 after call 0x625a0f
WRAP_STEP_RET = 0x625b15        # return into FUN_00625b08 after call 0x625a89
HOOK_BPS = ds.HOOK_BPS + ("0x625a0f", "0x625a89")
SITES = ds.SITES
ECX_GUARD = "if $ecx == 0x999fa0"
HOOK_MEM_READS = ("*(unsigned int*)($eax+0x14)", "*(unsigned int*)0x999fa0",
                  "*(unsigned int*)($ptd+0x14)", "*(unsigned int*)($esp+4)",
                  "*(unsigned int*)($esp+8)", "*(unsigned int*)($esp+0x10)")
FAMILY = {0x625a0f: "draw_body", 0x625af1: "draw_wrapper", 0x625a89: "step_body",
          0x625b08: "step_wrapper", 0x625ad4: "seed_setter"}
CALLEE = {"draw": {"625af1": "FUN_00625af1", "direct": "FUN_00625a0f"},
          "step": {"625b08": "FUN_00625b08", "direct": "FUN_00625a89"}}
CENSUS_FNS = ("FUN_00625a0f", "FUN_00625af1", "FUN_00625a89", "FUN_00625b08",
              "FUN_00625ad4")

# Commit-time pins (filled from the committed box capture; see sim/drawcalls.py).
SHA_HOOK = "4a3d7aecc1492fac"
SHA_GDB_A = "0d2321a77799e753"
SHA_GDB_B = "24a2bdd5e8dabb2b"
SHA_TRACE_A = "5ffb745b1496aaa2"
SHA_TRACE_B = "29c819beff47bdb6"
SITE_FN_SHA16 = "110ab5cfdb97733a"
HIST_SHA16 = "3ceab8711f8105d7"
CALLSITES_SHA16 = "b26089e9ec5534f9"
DIGEST_PIN = "c57ca2bad13f76be"
BLOB_BYTES_PIN = 51017
B95_LCG_PIN = (9, 6, 12, 11, 7, 11, 5, 14, 7, 5, 16, 4)
B95_LCG_TOTAL = 107


def sha16(text):
    return rc.sha16(text)


def sha16_file(rel):
    with open(os.path.join(ROOT, rel), "rb") as fh:
        return sha16(fh.read().decode("utf-8", "replace"))


def _kv(s):
    return dict(t.split("=", 1) for t in s.split()[1:] if "=" in t)


def _hex(v):
    return int(v, 16) if v.startswith("0x") else int(v)


def parse_log(path):
    """Parse one B101 gdb log file via cens.rd."""
    return parse_log_text(cens.rd(path))


def parse_log_text(text):
    """Parse one B101 gdb log text -> bps, hooks, boundaries, seeds, events + ordered stream."""
    out = {"bps": [], "timehook": [], "crt": [], "lcg_init": [], "lcg_climate": [],
           "boundaries": [], "seeds": [], "events": [], "stream": [],
           "raw_bytes": len(text.encode("utf-8"))}
    bi = -1
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("Breakpoint ") and " at 0x" in s:
            out["bps"].append("0x" + s.split(" at 0x", 1)[1].strip())
        elif s.startswith("TIMEHOOK "):
            p = _kv(s)
            out["timehook"].append((p.get("site"), int(p.get("forced", "-1"), 0)))
        elif s.startswith("CRT_SRAND "):
            out["crt"].append(ds._paren_state(s))
        elif s.startswith("LCG_INIT "):
            out["lcg_init"].append(ds._paren_state(s))
        elif s.startswith("LCG_CLIMATE "):
            out["lcg_climate"].append(ds._paren_state(s))
        elif s.startswith("LCG_SEED "):
            d = _kv(s)
            e = {"kind": "seed", "turn": bi, "call": d.get("call", ""), "arg": _hex(d["arg"]),
                 "ret": d.get("ret", ""), "year": int(d["year"]), "round": int(d["round"]),
                 "lcg_before": _hex(d["lcg_before"])}
            out["seeds"].append(e)
            out["stream"].append(e)
        elif s.startswith("BOUNDARY "):
            bi += 1
            b = ds._boundary(s)
            b["t"] = bi
            out["boundaries"].append(b)
        elif s.startswith("DRAWCALL ") or s.startswith("LCGSTEP "):
            d = _kv(s)
            kind = "draw" if s.startswith("DRAWCALL") else "step"
            w0 = _hex(d["w0"])
            if kind == "draw":
                via = "625af1" if w0 == WRAP_DRAW_RET else "direct"
                site = _hex(d["w4"]) if via == "625af1" else w0
                lo, hi = int(d.get("lo", "-1")), int(d.get("hi", "-1"))
            else:
                via = "625b08" if w0 == WRAP_STEP_RET else "direct"
                site = _hex(d["w2"]) if via == "625b08" else w0
                lo, hi = None, None
            e = {"kind": kind, "turn": bi, "call": d.get("call", ""), "ecx": _hex(d["ecx"]),
                 "w0": w0, "via": via, "site": site, "lo": lo, "hi": hi,
                 "year": int(d["year"]), "round": int(d["round"]),
                 "lcg_before": _hex(d["lcg_before"])}
            out["events"].append(e)
            out["stream"].append(e)
    return out


def load_callsites(path=CALLSITES_EVID):
    """Static objdump call-site census: {site: (call_addr, target, bytes)}."""
    ls = cens.rd(path).splitlines()
    out = {}
    for ln in ls[3:]:
        t = ln.split()
        if len(t) >= 4:
            out[int(t[0], 16)] = (int(t[1], 16), int(t[2], 16), " ".join(t[3:]))
    return out


def event_tuple(e):
    return (e["turn"], e["kind"], e["call"], e["ecx"], e["w0"], e["via"], e["site"],
            e["lo"], e["hi"], e["year"], e["round"], e["lcg_before"])


def seed_tuple(s):
    return (s["turn"], s["call"], s["arg"], s["ret"], s["year"], s["round"],
            s["lcg_before"])


def func_ranges():
    """All ghidra_out function extents from the shard headers."""
    out = []
    for name in cens.shard_files():
        for ln, line in enumerate(cens.rd("ghidra_out/" + name).splitlines(), 1):
            m = G.HEADER_RE.match(line)
            if m:
                out.append({"fn": m.group(1), "addr": int(m.group(2), 16),
                            "size": int(m.group(3)), "file": name, "line": ln})
    return out


def map_fn(ranges, addr):
    for r in ranges:
        if r["addr"] <= addr < r["addr"] + r["size"]:
            return r
    return None


def static_census(entries=None):
    """callee fn -> set of ghidra_out functions whose body calls it (self excluded)."""
    if entries is None:
        entries = G.parse_corpus()
    rxs = {fn: re.compile(r"(?<![A-Za-z0-9_])" + fn + r"\s*\(") for fn in CENSUS_FNS}
    out = {fn: set() for fn in CENSUS_FNS}
    for e in entries:
        for fn, rx in rxs.items():
            if e["fn"] != fn and rx.search(e["body"]):
                out[fn].add(e["fn"])
    return out


def interval_events(log):
    return [e for e in log["events"] if 0 <= e["turn"] < TURNS]


def hist_rows(log, ranges):
    """Sorted per-turn per-site histogram rows -> [((turn, site, via, kind, fn), count)]."""
    c = Counter()
    for e in interval_events(log):
        r = map_fn(ranges, e["site"])
        c[(e["turn"], e["site"], e["via"], e["kind"], r["fn"] if r else None)] += 1
    return sorted(c.items())


def per_turn_counts(log):
    c = Counter(e["turn"] for e in interval_events(log))
    return [c.get(k, 0) for k in range(TURNS)]


def site_fn_rows(ranges, logs):
    """Sorted unique (site, fn, file, line) for every interval event site; + unmapped."""
    seen, unmapped = {}, []
    for log in logs:
        for e in interval_events(log):
            if e["site"] in seen:
                continue
            r = map_fn(ranges, e["site"])
            if r is None:
                unmapped.append(e["site"])
            else:
                seen[e["site"]] = (r["fn"], r["file"], r["line"])
    rows = [(s, seen[s][0], seen[s][1], seen[s][2]) for s in sorted(seen)]
    return rows, sorted(set(unmapped))


def site_fn_sha16(rows):
    return sha16("\n".join("0x%x:%s" % (s, fn) for s, fn, _f, _l in rows))


def hist_sha16(hist):
    return sha16("\n".join("%d|0x%x|%s|%s|%s|%d" % (k[0], k[1], k[2], k[3], k[4], n)
                           for k, n in hist))


def b95_rows():
    """The 12 per-turn rows of B95's G3 table: (turn, year, crt_steps, lcg_steps)."""
    ls = cens.rd(B95_EVID).splitlines()
    a, b = B95_TABLE_LINES
    rows = []
    for ln in ls[a - 1:b]:
        t = ln.split()
        rows.append((int(t[0]), int(t[1]), int(t[6]), int(t[7])))
    return rows


def chain_check(log):
    """Walk each interval prev_lcg -> seeds/events -> next_lcg. Returns (bad, per_turn_ok)."""
    b = log["boundaries"]
    if len(b) < BOUNDARIES:
        return [("count", len(b))], [False] * TURNS
    by = {}
    for it in log["stream"]:
        k = it["turn"]
        if 0 <= k < TURNS:
            by.setdefault(k, []).append(it)
    bad, per = [], []
    for k in range(TURNS):
        cur = b[k]["lcg"]
        ok = True
        for it in by.get(k, []):
            if it["kind"] == "seed":
                if it["lcg_before"] != cur:
                    ok = False
                    bad.append((k, "seed_before", hex(cur), hex(it["lcg_before"])))
                cur = it["arg"] & 0xffffffff
            else:
                if it["lcg_before"] != cur:
                    ok = False
                    bad.append((k, "ev_before", hex(cur), hex(it["lcg_before"])))
                if it.get("ecx") != GAME_LCG:
                    ok = False
                    bad.append((k, "ecx", hex(it.get("ecx", 0))))
                cur = rc.lcg_step(cur)
        if cur != b[k + 1]["lcg"]:
            ok = False
            bad.append((k, "close", hex(cur), hex(b[k + 1]["lcg"])))
        per.append(ok)
    return bad, per


def blob_of(art):
    return json.dumps(art, sort_keys=True, separators=(",", ":"))


def digest_of(art):
    return sha16(blob_of(art))

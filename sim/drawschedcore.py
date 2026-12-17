"""sim.drawschedcore - parsing + inversion law for rung B95 (slice P53).

Pure stdlib text reads + the B83 law (sim.rngcore); no /proc, no gdb, no game binary.
Parses the two committed gdb logs (evidence/b95_gdb_a.log / b95_gdb_b.log) and the
driver traces, and provides the boundary table + inverse/forward step counts.
"""
import json
import os

from . import rngcore as rc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCHEMA = "smac-drawsched/1"
FORCED_CLOCK = 0x12345678
FORCED_HEX = "0x12345678"
HOOK_GDB = "evidence/b95_hook.gdb"
GDB_A = "evidence/b95_gdb_a.log"
GDB_B = "evidence/b95_gdb_b.log"
TRACE_A = "evidence/trace_b95a.jsonl"
TRACE_B = "evidence/trace_b95b.jsonl"
YEAR0 = 2150
BOUNDARY_BP = "0x51f554"
YEAR_STORE = "0x51f54f"
HOOK_BPS = ("0x5804b6", "0x5804c7", "0x5804c1", "0x5b0a01", "0x5b0a07",
            "0x5907f5", "0x591051", "0x64c6ee", "0x51f554", "0x625ad4")
SEED_BPS = ("0x5804b6", "0x5804c1", "0x5b0a01", "0x5907f5", "0x591051")
SITES = ("5804b6", "5804c1")
SEED_SITES = ("5804b6", "5804c1", "5b0a01", "5907f5", "591051")
HOOK_MEM_READS = ("*(unsigned int*)($eax+0x14)", "*(unsigned int*)0x999fa0",
                  "*(unsigned int*)($ptd+0x14)")
BOUNDARIES = 13          # 13 boundary lines: t=0 (seed) + years 2151..2162
TURNS = 12               # intervals 0..11 (boundaries 0..10 required; 11..12 extra)
ZERO = 0x12345678        # the seeded start state of both RNGs (forced clock)
DAT_92A380 = 9661        # startup LCG draw (evidence/p29_rng.txt:50); round reseed base
RESEED_MUL = 0x0d        # shard_013.c:8179: FUN_00625ad4(DAT_0092a380 + round * 0xd)
RESEED_MIN_ROUND = 55    # round >= 55 (DAT_00985aec=2 -> condition 0x4b - 10*2 = 55)
CAP = 1000000            # inverse-walk cap per interval

# Commit-time pins (filled from the committed box capture; see sim/drawsched.py).
SHA_HOOK = "bd3e8ac8332019ce"
SHA_GDB_A = "b16b8b2d44b1348a"
SHA_GDB_B = "f35dcbda1800b887"
SHA_TRACE_A = "dc9fea0436b09f97"
SHA_TRACE_B = "81f3801123f2cbd5"
BOUNDARY_PINS = ()


def _u32(x):
    return x & 0xffffffff


def parse_log(path):
    """Parse one raw gdb log -> breakpoint set, forced sites, seed reads, boundaries."""
    with open(os.path.join(ROOT, path), encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    out = {"bps": [], "timehook": [], "crt": [], "lcg_init": [], "lcg_climate": [],
           "boundaries": [], "seeds": [], "raw_bytes": len(text.encode("utf-8"))}
    pending = []
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("Breakpoint ") and " at 0x" in s:
            out["bps"].append("0x" + s.split(" at 0x", 1)[1].strip())
        elif s.startswith("TIMEHOOK "):
            parts = dict(p.split("=", 1) for p in s.split()[1:] if "=" in p)
            out["timehook"].append((parts.get("site"), int(parts.get("forced", "-1"), 0)))
        elif s.startswith("CRT_SRAND "):
            out["crt"].append(_paren_state(s))
        elif s.startswith("LCG_INIT "):
            out["lcg_init"].append(_paren_state(s))
        elif s.startswith("LCG_CLIMATE "):
            out["lcg_climate"].append(_paren_state(s))
        elif s.startswith("LCG_SEED "):
            d = _kv(s)
            e = {"call": d.get("call", ""), "arg": _hex(d["arg"]), "ret": d.get("ret", ""),
                 "year": int(d["year"]), "round": int(d["round"]),
                 "lcg_before": _hex(d["lcg_before"])}
            out["seeds"].append(e)
            pending.append(e)
        elif s.startswith("BOUNDARY "):
            b = _boundary(s)
            b["seeds"] = pending
            pending = []
            out["boundaries"].append(b)
    for i, b in enumerate(out["boundaries"]):
        b["t"] = i                       # t = order of boundary lines (0 seed, then yearstore)
    return out


def _paren_state(s):
    # "CRT_SRAND state=0x12345678 (305419896)" -> the decimal in parentheses
    i = s.rfind("(")
    j = s.rfind(")")
    return int(s[i + 1:j]) if i >= 0 and j > i else -1


def _kv(s):
    d = {}
    for tok in s.split():
        if "=" in tok:
            k, v = tok.split("=", 1)
            d[k] = v
    return d


def _hex(v):
    return int(v, 16) if v.startswith("0x") else int(v)


def _boundary(s):
    d = _kv(s)
    return {"t": int(d.get("t", "-1")), "year": int(d["year"]), "round": int(d["round"]),
            "crt": _hex(d["crt"]), "lcg": _hex(d["lcg"]), "ptd": _hex(d["ptd"]),
            "src": d.get("src", "")}


def load_trace(path):
    """Parse a committed driver trace -> header dict + rows."""
    with open(os.path.join(ROOT, path), encoding="utf-8") as fh:
        lines = [x for x in fh.read().splitlines() if x.strip()]
    hdr = json.loads(lines[0])
    rows = [json.loads(x) for x in lines[1:]]
    return {"type": hdr.get("type"), "seed": hdr.get("seed"), "tag": hdr.get("tag"),
            "turns": hdr.get("turns"), "argv": hdr.get("argv") or [],
            "state": hdr.get("state") or {}, "rows": rows}


def walk_back(prev_state, next_state, inverse, cap=CAP):
    """Inverse-walk `inverse` from next_state until prev_state is hit; None if not."""
    s, n = next_state, 0
    while n < cap:
        if s == prev_state:
            return n
        s = inverse(s)
        n += 1
    return n if s == prev_state else None


def crt_step_state(s):
    return rc.crt_step(s)[0]


def forward(state, n, step):
    for _ in range(n):
        state = step(state)
    return state


def intervals(bounds):
    """Per-turn (crt_steps, lcg_steps) for turns 0..len(bounds)-2, reconciled both ways.

    An LCG reseed recorded by the hook (LCG_SEED between two boundaries) breaks the orbit:
    the turn's chain is prev -> seed1.arg -> ... -> next, each leg inverse-walked and
    forward-re-derived; the count is the sum of legs (draws consumed, seed assignment not a draw).
    """
    rows = []
    for k in range(len(bounds) - 1):
        a, b = bounds[k], bounds[k + 1]
        n_crt = walk_back(a["crt"], b["crt"], rc.crt_inverse)
        crt_ok = (n_crt is not None and forward(a["crt"], n_crt, crt_step_state) == b["crt"])
        # LCG chain: prev --steps--> seed1.lcg_before (RESET to seed1.arg) --steps--> ... -> next
        state, legs, lcg_ok = a["lcg"], [], True
        for e in b["seeds"]:
            n = walk_back(state, e["lcg_before"], rc.lcg_inverse)
            f = (n is not None and forward(state, n, rc.lcg_step) == e["lcg_before"])
            legs.append(n)
            lcg_ok = lcg_ok and f
            state = e["arg"]
        n = walk_back(state, b["lcg"], rc.lcg_inverse)
        f = (n is not None and forward(state, n, rc.lcg_step) == b["lcg"])
        legs.append(n)
        lcg_ok = lcg_ok and f
        n_lcg = sum(legs) if lcg_ok else None
        rows.append({"turn": k, "year": b["year"], "prev_crt": a["crt"], "prev_lcg": a["lcg"],
                     "crt_state": b["crt"], "lcg_state": b["lcg"],
                     "crt_steps": n_crt, "lcg_steps": n_lcg,
                     "crt_ok": bool(crt_ok), "lcg_ok": bool(lcg_ok),
                     "lcg_seeds": [{"call": e["call"], "arg": e["arg"], "ret": e["ret"],
                                    "year": e["year"], "round": e["round"],
                                    "lcg_before": e["lcg_before"]}
                                   for e in b["seeds"]],
                     "lcg_legs": legs})
    return rows


def compare_boundaries(a, b):
    """Mismatch list between two boundary lists (index, field)."""
    out = []
    for i in range(max(len(a), len(b))):
        if i >= len(a) or i >= len(b):
            out.append((i, "row"))
            continue
        for f in ("t", "year", "round", "crt", "lcg", "ptd", "src"):
            if a[i][f] != b[i][f]:
                out.append((i, f))
    return out


def blob_of(art):
    return json.dumps(art, sort_keys=True, separators=(",", ":"))


def digest_of(art):
    return rc.sha16(blob_of(art))

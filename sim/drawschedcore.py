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
            "0x5907f5", "0x591051", "0x64c6ee", "0x51f554")
SEED_BPS = ("0x5804b6", "0x5804c1", "0x5b0a01", "0x5907f5", "0x591051")
SITES = ("5804b6", "5804c1", "5b0a01")
SEED_SITES = ("5804b6", "5804c1", "5b0a01", "5907f5", "591051")
HOOK_MEM_READS = ("*(unsigned int*)($eax+0x14)", "*(unsigned int*)0x999fa0",
                  "*(unsigned int*)($ptd+0x14)")
BOUNDARIES = 11          # t = 0..10
TURNS = 10               # intervals 0..9
ZERO = 0x12345678        # the seeded start state of both RNGs (forced clock)
CAP = 1000000            # inverse-walk cap per interval

# Commit-time pins (filled from the committed box capture; see sim/drawsched.py).
SHA_HOOK = "0" * 16
SHA_GDB_A = "0" * 16
SHA_GDB_B = "0" * 16
SHA_TRACE_A = "0" * 16
SHA_TRACE_B = "0" * 16
BOUNDARY_PINS = ()


def _u32(x):
    return x & 0xffffffff


def parse_log(path):
    """Parse one raw gdb log -> breakpoint set, forced sites, seed reads, boundaries."""
    with open(os.path.join(ROOT, path), encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    out = {"bps": [], "timehook": [], "crt": [], "lcg_init": [], "lcg_climate": [],
           "boundaries": [], "raw_bytes": len(text.encode("utf-8"))}
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("Breakpoint ") and " at 0x" in s:
            out["bps"].append("0x" + s.split(" at 0x", 1)[1].strip())
        elif s.startswith("TIMEHOOK "):
            parts = dict(p.split("=", 1) for p in s.split()[1:] if "=" in p)
            out["timehook"].append((parts.get("site"), int(parts.get("forced", "-1"))))
        elif s.startswith("CRT_SRAND "):
            out["crt"].append(_paren_state(s))
        elif s.startswith("LCG_INIT "):
            out["lcg_init"].append(_paren_state(s))
        elif s.startswith("LCG_CLIMATE "):
            out["lcg_climate"].append(_paren_state(s))
        elif s.startswith("BOUNDARY "):
            out["boundaries"].append(_boundary(s))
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


def forward(state, n, step):
    for _ in range(n):
        state = step(state)
    return state


def intervals(bounds):
    """Per-turn (crt_steps, lcg_steps) for turns 0..len(bounds)-2, reconciled both ways."""
    rows = []
    for k in range(len(bounds) - 1):
        a, b = bounds[k], bounds[k + 1]
        n_crt = walk_back(a["crt"], b["crt"], rc.crt_inverse)
        n_lcg = walk_back(a["lcg"], b["lcg"], rc.lcg_inverse)
        crt_ok = (n_crt is not None and forward(a["crt"], n_crt, rc.crt_step) == b["crt"])
        lcg_ok = (n_lcg is not None and forward(a["lcg"], n_lcg, rc.lcg_step) == b["lcg"])
        rows.append({"turn": k, "year": b["year"], "prev_crt": a["crt"], "prev_lcg": a["lcg"],
                     "crt_state": b["crt"], "lcg_state": b["lcg"],
                     "crt_steps": n_crt, "lcg_steps": n_lcg,
                     "crt_ok": bool(crt_ok), "lcg_ok": bool(lcg_ok)})
    return rows


def compare_boundaries(a, b):
    """Mismatch list between two boundary lists (index, field)."""
    out = []
    for i in range(max(len(a), len(b))):
        if i >= len(a) or i >= len(b):
            out.append((i, "row"))
            continue
        for f in ("t", "year", "round", "crt", "lcg"):
            if a[i][f] != b[i][f]:
                out.append((i, f))
    return out


def blob_of(art):
    return json.dumps(art, sort_keys=True, separators=(",", ":"))


def digest_of(art):
    return rc.sha16(blob_of(art))

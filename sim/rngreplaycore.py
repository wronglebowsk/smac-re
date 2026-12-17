"""sim.rngreplaycore - pure law for rung B102 (slice P60): replay the game-LCG draws
from the B95 per-turn boundary states.

B95 (evidence/b95_draws.txt:13-25 table, :27 boundary states) records the game LCG
state (ds:0x999fa0) at 13 turn boundaries under the forced clock plus the round
reseed events (arg = 9661 + round*13).  Interval k (trace turn index k, k=0..11) is
boundary k -> boundary k+1; its chain starts at the seed arg when the row records a
reseed, else at the boundary k state, and takes `lcg_steps` forward steps of
FUN_00625a0f (ghidra_out/shard_020.c:15694-15707):

    state = state * 0x19660d + 0x3c6ef35f
    out   = ((state & 0xffff) * (hi - lo) >> 16) + lo      (hi < lo swaps the args)

Range-collapse mapping: v = state & 0xffff collapses into any bounded range as
lo + ((v * (hi - lo)) >> 16); the identity range (0, 0x10000) gives out == v
exactly, so v is the exact per-draw value reconstructed from the pinned states and
every game draw output follows from it.

Pure text/arithmetic, stdlib only; no box, no /proc, no gdb, no game binary.
"""
import glob
import hashlib
import json
import os
import re

MASK16 = 0xffff
IDENTITY = (0, 0x10000)
RESEED_RET = 0x00519D3A
RESEED_BASE = 9661
RESEED_MUL = 13
RESEED_MIN_ROUND = 55
YEAR0 = 2100

ROW_RE = re.compile(r"^\s*(\d+)\s+(\d+)\s+(0x[0-9a-fA-F]+)\s+(0x[0-9a-fA-F]+)\s+"
                    r"(0x[0-9a-fA-F]+)\s+(0x[0-9a-fA-F]+)\s+(\d+)\s+(\d+)(.*)$")
SEED_RE = re.compile(r"lcg_seeds=ret=(0x[0-9a-fA-F]+)\s+arg=(0x[0-9a-fA-F]+)")
BND_RE = re.compile(r"t(\d+)\s+y(\d+)\s+crt=(0x[0-9a-fA-F]+)\s+lcg=(0x[0-9a-fA-F]+)")
TOT_RE = re.compile(r"^totals:\s+crt_steps\s+(\d+)\s+lcg_steps\s+(\d+)")
RANGE_RE = re.compile(r"FUN_00625a(?:f1|0f)\(\s*(0x[0-9a-fA-F]+|\d+)\s*,\s*"
                      r"(0x[0-9a-fA-F]+|\d+)\s*\)")


def hexint(tok):
    return int(tok, 0)


def collapse(v, lo, hi):
    """Range-collapse mapping: low-16 raw value -> bounded draw output."""
    if hi < lo:
        lo, hi = hi, lo
    return (((v & MASK16) * (hi - lo)) >> 16) + lo


def parse_rows(text):
    """The 12 table rows of evidence/b95_draws.txt:14-25."""
    rows = []
    for ln in text.splitlines():
        m = ROW_RE.match(ln)
        if not m:
            continue
        row = {"turn": int(m.group(1)), "year": int(m.group(2)),
               "prev_crt": hexint(m.group(3)), "prev_lcg": hexint(m.group(4)),
               "crt_state": hexint(m.group(5)), "lcg_state": hexint(m.group(6)),
               "crt_steps": int(m.group(7)), "lcg_steps": int(m.group(8)),
               "seed": None}
        ms = SEED_RE.search(m.group(9))
        if ms:
            row["seed"] = {"ret": hexint(ms.group(1)), "arg": hexint(ms.group(2))}
        rows.append(row)
    return rows


def parse_boundaries(text):
    """The 13 boundary states on line 27: t<k> y<year> crt=.. lcg=.."""
    out = []
    for ln in text.splitlines():
        if "boundary states" not in ln:
            continue
        got = [{"t": int(m.group(1)), "y": int(m.group(2)),
                "crt": hexint(m.group(3)), "lcg": hexint(m.group(4))}
               for m in BND_RE.finditer(ln)]
        if len(got) > len(out):
            out = got
    return out


def parse_totals(text):
    for ln in text.splitlines():
        m = TOT_RE.match(ln)
        if m:
            return int(m.group(1)), int(m.group(2))
    return None, None


def literal_ranges(root):
    """Re-scan ghidra_out/shard_*.c for two-numeric-literal draw calls."""
    sites = {}
    pat = RANGE_RE
    for path in sorted(glob.glob(os.path.join(root, "ghidra_out", "shard_*.c"))):
        name = os.path.basename(path)
        with open(path, encoding="utf-8", errors="replace") as fh:
            for lineno, ln in enumerate(fh, 1):
                for m in pat.finditer(ln):
                    lo, hi = hexint(m.group(1)), hexint(m.group(2))
                    rec = sites.setdefault((lo, hi), {"lo": lo, "hi": hi, "count": 0,
                                                      "first": name + ":%d" % lineno})
                    rec["count"] += 1
    pairs = sorted(sites)
    return [sites[p] for p in pairs]


def ranges_digest(ranges):
    blob = json.dumps([[r["lo"], r["hi"], r["count"], r["first"]] for r in ranges],
                      sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


def chain(row, stepfn):
    """Walk one interval's draw chain from its B95 start state.

    Returns {"start", "seed", "states": [post-step states], "values": [state & 0xffff]}.
    """
    seed = row["seed"]["arg"] if row["seed"] else None
    start = seed if seed is not None else row["prev_lcg"]
    s = start
    states, values = [], []
    for _ in range(row["lcg_steps"]):
        s = stepfn(s)
        states.append(s)
        values.append(s & MASK16)
    return {"turn": row["turn"], "year": row["year"], "seed": seed, "start": start,
            "states": states, "values": values, "end": s}


def table_row(ch):
    vals = ch["values"]
    digest = hashlib.sha256(",".join(str(v) for v in vals).encode()).hexdigest()[:16]
    return {"turn": ch["turn"], "year": ch["year"], "n": len(vals),
            "seed": ch["seed"], "start": ch["start"], "end": ch["end"],
            "first": vals[0] if vals else None, "last": vals[-1] if vals else None,
            "distinct": len(set(vals)), "sha16": digest}


def table_digest(table):
    blob = json.dumps(table, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


def sha16_bytes(data):
    return hashlib.sha256(data).hexdigest()[:16]


def blob_of(art):
    return json.dumps(art, sort_keys=True, separators=(",", ":"))


def digest_of(art):
    return sha16_bytes(blob_of(art).encode("utf-8"))

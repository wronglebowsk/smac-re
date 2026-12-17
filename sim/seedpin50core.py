"""sim.seedpin50core - rung B88 (slice P46): pure pieces of the forced-seed 50-turn harness.

B82 pinned the original's timeGetTime seed sites to 0x12345678 and proved two 30-turn
recordings from m54b_clean equal row-for-row (evidence/trace_b82a.jsonl, trace_b82b.jsonl).
B88 extends the same gdb hook to a 50-turn run: two independent fresh sessions (n100, Wine
+ gdb, forced clock 0x12345678) record evidence/trace_b88a.jsonl and trace_b88b.jsonl with
gdb logs evidence/b88_gdb_a.log / b88_gdb_b.log.  The two 50-row traces are compared
row-for-row over the canonical B82 G1 row projection NORM_KEYS (the key set itself is
asserted: every raw row carries NORM_KEYS + HARNESS_KEYS, every normalized row carries
exactly NORM_KEYS), each trace file is pinned by sha16, and sim.play's exact score against
the 50-turn forced-seed trace is reported in both modes (reported, never ratcheted).
No new scoring law: scores are sim.play.score over the four-field window.
"""
import hashlib
import json
import re

from . import play as sop
from .golden50core import check_rows, load_trace50, obs_of, perturb, sha16

FIELDS = sop.FIELDS
FIELDS_PIN = ("year", "n_bases", "bases_ours", "units_ours")
SCHEMA = "smac-seedpin50/1"
FORCED_CLOCK = 305419896            # 0x12345678, the fixed timeGetTime() value forced in gdb
FORCED_HEX = "0x12345678"
SITES = ("5804b6", "5804c1", "5b0a01")   # sites observed firing in both B82 sessions
SEED_SITES = ("5804b6", "5804c1", "5b0a01", "5907f5", "591051")
HOOK_BPS = ("0x5804b6", "0x5804c7", "0x5804c1", "0x5b0a01", "0x5b0a07", "0x5907f5",
            "0x591051", "0x64c6ee")     # 5 seed-post-call + 3 memory-read breakpoints
HOOK_GDB = "evidence/b88_hook.gdb"
TRACE_A, TRACE_B = "evidence/trace_b88a.jsonl", "evidence/trace_b88b.jsonl"
GDB_A, GDB_B = "evidence/b88_gdb_a.log", "evidence/b88_gdb_b.log"
SHA_A = "53605b446190f342"
SHA_B = "812c486a6280db34"
SHA_GDB_A = "8d7d0732a09e72ae"
SHA_GDB_B = "95183eccfeb2e578"
SHA_HOOK = "6ed3e3bffa37d518"
TURNS = 50
START = {"year": 2150, "n_bases": 18, "bases_ours": 1, "units_ours": 6, "player": 3}
START_FIELDS = ("year", "n_bases", "bases_ours", "units_ours", "player")
START_FULL = {"year": 2150, "year_start": 2100, "year_limit": 2600, "turn_no": 0,
              "player": 3, "cur_player": 3, "player_mask": 65288, "mode_flags": 0,
              "turn_flags": 0, "sema_done": 0, "sema_mp": 0, "n_bases": 18,
              "bases_ours": 1, "units_ours": 6}
# the committed gdb hook must contain these memory-read expressions (not the $eax echo)
HOOK_MEM_READS = ("*(unsigned int*)($eax+0x14)", "*(unsigned int*)0x999fa0")
M289 = {"sha16": "0af0c4bdce180038", "turns": 30, "seed": 137844099, "score_new": 30,
        "score_sav": 30}
PRIMARY_DIGESTS = {"new": "953df090e2ab3b41", "sav": "cacf0e33cf43875d"}
# canonical B82 G1 row projection: game state keys equal across the two forced-seed runs
NORM_KEYS = ("turn", "year_before", "year_after", "state_before", "state_after", "delta",
             "advanced", "moves", "moves_verified")
NORM_PIN = ("turn", "year_before", "year_after", "state_before", "state_after", "delta",
            "advanced", "moves", "moves_verified")
STATE_KEYS = ("year", "turn_no", "player", "cur_player", "turn_flags", "mode_flags",
              "n_bases", "bases_ours", "units_ours")
HARNESS_KEYS = ("t", "dt", "handled", "screens")
MODES = ("new", "sav")
PERTURB = (("year", 3), ("n_bases", 9), ("bases_ours", 14), ("units_ours", 20))
DIGEST_PIN = "86125120165cd9c7"
BLOB_BYTES_PIN = 11586

RE_TIMEHOOK = re.compile(r"TIMEHOOK site=([0-9a-f]+) forced=0x([0-9a-f]+) \((\d+)\)")
RE_CRT = re.compile(r"CRT_SRAND state=0x([0-9a-f]+) \((\d+)\)")
RE_LCG = re.compile(r"LCG_(INIT|CLIMATE) state0x999fa0=0x([0-9a-f]+) \((\d+)\)")


def _path(rel):
    import os
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(root, rel)


def parse_gdb(path):
    """Parse one gdb raw log: breakpoint addresses installed, forced site hits, box reads."""
    out = {"breakpoints": 0, "bps": [], "sites": [], "forced": [], "crt": [], "lcg_init": [],
           "lcg_climate": [], "lines": []}
    with open(path, encoding="utf-8") as fh:
        for ln in fh:
            out["lines"].append(ln.rstrip("\n"))
            m = re.match(r"Breakpoint \d+ at (0x[0-9a-fA-F]+)", ln)
            if m:
                out["breakpoints"] += 1
                out["bps"].append(m.group(1).lower())
            m = RE_TIMEHOOK.search(ln)
            if m:
                out["sites"].append(m.group(1))
                out["forced"].append(int(m.group(3)))
            m = RE_CRT.search(ln)
            if m:
                out["crt"].append(int(m.group(2)))
            m = RE_LCG.search(ln)
            if m:
                out["lcg_" + m.group(1).lower()].append(int(m.group(3)))
    return out


def load_raw(path):
    """Raw recorded trace: header dict + raw per-turn rows (keeps harness/timing fields)."""
    raw = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    if not raw or raw[0].get("type") != "start":
        raise ValueError("not a recorded start trace: %s" % path)
    return {"hdr": raw[0], "raw": raw[1:]}


def norm_rows(raw_rows):
    """Game-state rows only (NORM_KEYS): wall-clock + OCR/timing fields dropped."""
    return [{k: r.get(k) for k in NORM_KEYS} for r in raw_rows]


def compare_rows(a, b):
    """Row-for-row mismatch list between two normalized row lists: [(idx, key), ...]."""
    out = []
    if len(a) != len(b):
        out.append(("len", "%d!=%d" % (len(a), len(b))))
    for i, (x, y) in enumerate(zip(a, b)):
        for k in NORM_KEYS:
            if x.get(k) != y.get(k):
                out.append((i, k))
    return out


def harness_diffs(raw_a, raw_b):
    """Turns where wall-clock/OCR harness fields differ (declared unmodeled, reported only)."""
    out = {}
    for k in HARNESS_KEYS:
        out[k] = sum(1 for a, b in zip(raw_a, raw_b) if a.get(k) != b.get(k))
    return out


def trace_structure(path):
    """Load through the B81 generic loader + its row-structure check."""
    g = load_trace50(path)
    return g, check_rows(g)


def sim_score(sim_obs, gold_obs):
    return sop.score(sim_obs, gold_obs, fields=FIELDS)


def score_obs(sim_obs, gold_obs):
    """Direct comparator call (G2 identity probes use this binding so a mutant can target it)."""
    return sop.score(sim_obs, gold_obs, fields=FIELDS)


def primary_score(sim_obs, gold_obs):
    return sop.score(sim_obs, gold_obs, fields=FIELDS)


def blob_of(table):
    return json.dumps(table, sort_keys=True, separators=(",", ":"))


def digest_of(table):
    return hashlib.sha256(blob_of(table).encode()).hexdigest()[:16]


def build_table(gdb_a, gdb_b, g_a, g_b, mism, hdiffs, scores, rows, obs_gdb=None):
    """The smac-seedpin50/1 canonical artifact (observed gdb digests included, not just pins)."""
    obs_gdb = obs_gdb or {}
    return {
        "schema": SCHEMA,
        "fields": list(FIELDS_PIN),
        "turns": TURNS,
        "start": dict(START_FULL),
        "forced_clock": {"value": FORCED_CLOCK, "hex": FORCED_HEX},
        "seeded_states": {"crt_srand": gdb_a["crt"], "lcg_init": gdb_a["lcg_init"],
                          "lcg_climate": gdb_a["lcg_climate"],
                          "b_crt_srand": gdb_b["crt"], "b_lcg_init": gdb_b["lcg_init"],
                          "b_lcg_climate": gdb_b["lcg_climate"],
                          "sites": gdb_a["sites"], "b_sites": gdb_b["sites"]},
        "hook": {"path": HOOK_GDB, "sha16": SHA_HOOK, "bps": list(HOOK_BPS),
                 "seed_sites": list(SEED_SITES), "mem_reads": list(HOOK_MEM_READS)},
        "pins": {"trace_a": {"path": TRACE_A, "sha16": SHA_A, "turns": TURNS},
                 "trace_b": {"path": TRACE_B, "sha16": SHA_B, "turns": TURNS},
                 "gdb_a": {"path": GDB_A, "sha16": SHA_GDB_A,
                           "observed": obs_gdb.get("a")},
                 "gdb_b": {"path": GDB_B, "sha16": SHA_GDB_B,
                           "observed": obs_gdb.get("b")},
                 "m289": dict(M289)},
        "rows_equal": {"rows": len(g_a["rows"]), "mismatches": len(mism),
                       "compared_keys": list(NORM_KEYS),
                       "keyset_asserted": True,
                       "harness_diffs": hdiffs,
                       "excluded_declared": ["t", "dt", "handled", "screens"]},
        "scores": scores,
        "policy": {"primary": "m289", "forced_trace": "scored, never ratcheted",
                   "ratchet": None},
        "rows": rows,
    }

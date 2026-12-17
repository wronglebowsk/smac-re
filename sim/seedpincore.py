"""sim.seedpincore - rung B82 (slice P40): pure pieces of the seed-controlled recording harness.

P29-ANS/B81 measured that the original's RNGs are seeded from timeGetTime() at scene load /
the seed sites and neither state is in the .SAV.  B82 pins those seeds on the live box with a
gdb hook (evidence/b82_gdb_a.log, evidence/b82_gdb_b.log: TIMEHOOK forced 0x12345678, CRT_SRAND
state 305419896, LCG_INIT/LCG_CLIMATE state 0x999fa0 305419896), records two fresh 30-turn
traces from m54b_clean (evidence/trace_b82a.jsonl, evidence/trace_b82b.jsonl), and gates them:
the two recordings are equal row-for-row on the game-state row keys and each trace file is
pinned by sha16; sim.play's exact score against the pinned forced-seed trace is reported (not
ratcheted).  No new scoring law: scores are sim.play.score over the four-field window.
"""
import hashlib
import json
import re

from . import play as sop
from .golden50core import check_rows, load_trace50, obs_of, perturb, sha16

FIELDS = sop.FIELDS
FIELDS_PIN = ("year", "n_bases", "bases_ours", "units_ours")
SCHEMA = "smac-seedpin/1"
FORCED_CLOCK = 305419896            # 0x12345678, the fixed timeGetTime() value forced in gdb
FORCED_HEX = "0x12345678"
SITES = ("5804b6", "5804c1", "5b0a01")   # FUN_005804a0 x2 + FUN_005b09b0 climate reseed
TRACE_A, TRACE_B = "evidence/trace_b82a.jsonl", "evidence/trace_b82b.jsonl"
GDB_A, GDB_B = "evidence/b82_gdb_a.log", "evidence/b82_gdb_b.log"
SHA_A = "e4bf6767cc3168ec"
SHA_B = "f31ddcfcd3f649be"
SHA_GDB_A = "e3a4acf31ec331f1"
SHA_GDB_B = "fbc3b6fe44978641"
TURNS = 30
START = {"year": 2150, "n_bases": 18, "bases_ours": 1, "units_ours": 6, "player": 3}
START_FIELDS = ("year", "n_bases", "bases_ours", "units_ours", "player")
M289 = {"sha16": "0af0c4bdce180038", "turns": 30, "seed": 137844099, "score_new": 30,
        "score_sav": 30}
PRIMARY_DIGESTS = {"new": "953df090e2ab3b41", "sav": "cacf0e33cf43875d"}
# bottom bits of a recorded row that are GAME STATE (equal across the two forced-seed runs);
# `t`, `dt` are wall clock and `handled`/`screens` are OCR/timing harness artifacts (declared
# unmodeled - they differ between two runs of the same deterministic trajectory).
NORM_KEYS = ("turn", "year_before", "year_after", "state_before", "state_after", "delta",
             "advanced", "moves", "moves_verified")
HARNESS_KEYS = ("t", "dt", "handled", "screens")
MODES = ("new", "sav")
PERTURB = (("year", 3), ("n_bases", 9), ("bases_ours", 14), ("units_ours", 20))
DIGEST_PIN = "01ea0fbe9a01b242"
BLOB_BYTES_PIN = 7159

RE_TIMEHOOK = re.compile(r"TIMEHOOK site=([0-9a-f]+) forced=0x([0-9a-f]+) \((\d+)\)")
RE_CRT = re.compile(r"CRT_SRAND state=0x([0-9a-f]+) \((\d+)\)")
RE_LCG = re.compile(r"LCG_(INIT|CLIMATE) state0x999fa0=0x([0-9a-f]+) \((\d+)\)")


def _path(rel):
    import os
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(root, rel)


def parse_gdb(path):
    """Parse one gdb raw log: breakpoint count, forced site hits, CRT + LCG states read."""
    out = {"breakpoints": 0, "sites": [], "forced": [], "crt": [], "lcg_init": [],
           "lcg_climate": [], "lines": []}
    with open(path, encoding="utf-8") as fh:
        for ln in fh:
            out["lines"].append(ln.rstrip("\n"))
            if ln.startswith("Breakpoint ") and " at " in ln:
                out["breakpoints"] += 1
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


def primary_score(sim_obs, gold_obs):
    return sop.score(sim_obs, gold_obs, fields=FIELDS)


def blob_of(table):
    return json.dumps(table, sort_keys=True, separators=(",", ":"))


def digest_of(table):
    return hashlib.sha256(blob_of(table).encode()).hexdigest()[:16]


def build_table(gdb_a, gdb_b, g_a, g_b, mism, hdiffs, scores, rows):
    """The smac-seedpin/1 canonical artifact."""
    return {
        "schema": SCHEMA,
        "fields": list(FIELDS_PIN),
        "start": dict(START),
        "forced_clock": {"value": FORCED_CLOCK, "hex": FORCED_HEX},
        "seeded_states": {"crt_srand": gdb_a["crt"], "lcg_init": gdb_a["lcg_init"],
                          "lcg_climate": gdb_a["lcg_climate"],
                          "b_crt_srand": gdb_b["crt"], "b_lcg_init": gdb_b["lcg_init"],
                          "b_lcg_climate": gdb_b["lcg_climate"],
                          "sites": gdb_a["sites"], "b_sites": gdb_b["sites"]},
        "pins": {"trace_a": {"path": TRACE_A, "sha16": SHA_A},
                 "trace_b": {"path": TRACE_B, "sha16": SHA_B},
                 "gdb_a": {"path": GDB_A, "sha16": SHA_GDB_A},
                 "gdb_b": {"path": GDB_B, "sha16": SHA_GDB_B},
                 "m289": dict(M289)},
        "rows_equal": {"rows": len(g_a["rows"]), "mismatches": len(mism),
                       "compared_keys": list(NORM_KEYS),
                       "harness_diffs": hdiffs,
                       "excluded_declared": ["t", "dt", "handled", "screens"]},
        "scores": scores,
        "policy": {"primary": "m289", "forced_trace": "scored, never ratcheted",
                   "ratchet": None},
        "rows": rows,
    }

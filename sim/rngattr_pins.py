"""B96 rng attribution pins (generated from the shard call graph; see sim/rngattr.py)."""

# --- B89 census pins (re-verified live by G0) ---
CENSUS_SHARDS = 42
CENSUS_FUNCTIONS = 10284
CENSUS_SITES = 272
CENSUS_DISTINCT_FNS = 91
CENSUS_ROLE_COUNTS = {"lcg_seed": 9, "lcg_draw": 92, "crt_rand": 170, "lcg_state": 1}
CENSUS_DIGEST_PIN = "ae0194d0912143e7"

# --- static caller graph over ghidra_out call-site bytes ---
GRAPH_HEADERS = 10284
GRAPH_NAMES = 10268
GRAPH_DUPLICATE_GROUPS = 6
GRAPH_EDGES = 25645
GRAPH_NODES_OUT = 8927
EDGE_DIGEST_PIN = "44da037321a3e574"

ROOTS_PIN = {
    "FUN_00522240": ("shard_013.c", 12521, "0x522240", 1497, "turn_loop"),
    "FUN_00522850": ("shard_013.c", 12751, "0x522850", 494, "main"),
    "FUN_0055f650": ("shard_014.c", 7075, "0x55f650", 54483, "ai_hub"),
    "FUN_00556690": ("shard_014.c", 2372, "0x556690", 14349, "ai_strategy"),
}

REACH_PIN = {
    "reach_functions": 2666, "max_dist": 11,
    "consumers": 91, "reach_consumers": 84, "unreach_consumers": 7,
    "root_functions": {"FUN_00522240": 2436, "FUN_00522850": 2666,
                       "FUN_0055f650": 2371, "FUN_00556690": 2358},
    "root_consumers": {"FUN_00522240": 77, "FUN_00522850": 84,
                       "FUN_0055f650": 69, "FUN_00556690": 67},
    "dist_hist": {1: 10, 2: 19, 3: 27, 4: 14, 5: 13, 6: 1},
}

UNREACHABLE_PIN = ("FUN_004da2c0", "FUN_004e1280", "FUN_004e12f0",
                   "FUN_00583c70", "FUN_005aa310", "FUN_005b1f80",
                   "FUN_00625ae7")

ROLE_PIN = {
    "crt_rand": {"sites": 170, "fns": 60, "reach_sites": 168, "reach_fns": 59,
                 "unreach_sites": 2, "unreach_fns": 1},
    "lcg_draw": {"sites": 92, "fns": 32, "reach_sites": 84, "reach_fns": 27,
                 "unreach_sites": 8, "unreach_fns": 5},
    "lcg_seed": {"sites": 9, "fns": 6, "reach_sites": 9, "reach_fns": 6,
                 "unreach_sites": 0, "unreach_fns": 0},
    "lcg_state": {"sites": 1, "fns": 1, "reach_sites": 0, "reach_fns": 0,
                  "unreach_sites": 1, "unreach_fns": 1},
}

TOP_PIN = {"crt": (("FUN_0056df40", 22), ("FUN_0059ec90", 19)),
           "lcg": (("FUN_00546800", 22), ("FUN_00519b00", 11))}

# --- artifact pins (filled from the canonical build) ---
DIGEST_PIN = "9a4ac988e66311e2"
BLOB_BYTES_PIN = 24917

"""sim.orders2 - rung B72 (slice P31): ORDERS BATCH 2 - construction/founding/crawler
orders applied to map + base records (BUILD_SPINE.md **B72**).

Accept: python3 -u -m sim.orders2 -> PASS B72: <n>/<n> gates  digest <hex16>
        writes evidence/b72_orders2.txt

Three record laws, each cited to alpha rows and recorded evidence:
  * construction: alpha #TERRAIN 20 rows (work/cost column fields[4], tech, hotkey), byte
    = mode+4, B47 ladder (+2 work/round, threshold 2*work_units, SET/CLR template,
    elev +/-1 for modes 16/17); issue gates: class 9 Former, alpha tech capability,
    setter remaps; issue pay block ONLY for Raise/Lower (modes 16/17), cost
    FUN_004cc7b0 = (|elev-3|+2)^2 (x3 fungal, /2 trait) - recorded 9@elev4, 16@elev5.
  * founding (key b): alpha #UNITS row 1 Colony Pod (type 0, plan 8, class 8); no order
    byte, pod consumed, 304-B base record appended at the pod tile; tile gates mirror
    the live scripts/smac_play.py founding_gate.
  * supply crawler Convoy: alpha #ORDERS row 3 Convoy byte 3 on #UNITS row 6 Supply
    Crawler (type 5, plan 10 == #PLANS row 10 Convoy) homed to base b on b's tile:
    base record +0xbc and +0xc0 each +1 (m53m 0x8f0c6c/0x8f0c70 -> M53l 4e92c0/4e93f0).

NO /proc, NO gdb, NO Wine, NO game-binary load.
"""
import hashlib
import json
import os
import struct

from . import save as sosave
from . import terrain as T
from . import units as U

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence")
ALPHA = os.path.join(ROOT, "data", "alpha.json")
SAV = os.path.join(ROOT, "programs", "saves", "m54b_clean.SAV")

_ALPHA = json.load(open(ALPHA, encoding="utf-8"))


def _fields(sec):
    return [r["fields"] if isinstance(r, dict) else r for r in _ALPHA[sec]]


TERRAIN = _fields("TERRAIN")        # 20 rows: name, landtech, seaname, seatech, work, op, hk, shk
ORDERS = _fields("ORDERS")          # 9 rows: name, hotkey
UNITS_RAW = _fields("UNITS")        # 15 rows: row 0 = ['14'] count, type t = row t+1
UNITS = UNITS_RAW[1:]
PLANS = _fields("PLANS")            # 13 rows: name, desc

TERRAIN_NAMES = ["Farm", "Soil Enricher", "Mine", "Solar Collector", "Forest", "Road",
                 "Mag Tube", "Bunker", "Airbase", "Sensor Array", "Fungus", "Fungus",
                 "Condenser", "Echelon Mirror", "Thermal Borehole", "Aquifer", "Raise Land",
                 "Lower Land", "Level Terrain", "Monolith"]
ORDER_NAMES = ["No Orders", "Sentry/Board Transport", "Hold", "Convoy", "Move to", "Move",
               "Explore", "Road to", "Tube to"]
ORDER_KEYS = ["-", "L", "H", "O", "G", ">", "/", "r", "t"]
PLAN_INDEX = {0: 8, 5: 10, 1: 9}     # game type -> alpha UNITS plan column (type 0/1/5)
TYPE_CLASS = {0: 8, 1: 9, 2: 3}      # recorded type classes (Colony Pod 8, Formers 9, Scout 3)
PAY_MODES = (16, 17)
CONVOY_BYTE = 3
CRAWLER_TYPE = 5
CRAWLER_PLAN = int(UNITS[5][4])      # alpha #UNITS row 6 (type 5) plan column == 10
FOUND_REC_LEN = 304

PIN_SHA = {
    "data/alpha.json": "bac04f33eb692085",
    "programs/saves/m54b_clean.SAV": "74d0f44ab9b9290b",
    "evidence/trace_m54g_20261025_084554.jsonl": "f01dae57f0292b59",
    "evidence/m35v2_paypicker.json": "3223b7ca86bd01ee",
    "evidence/m38a_issue.json": "13651fa98a61d5c4",
    "evidence/m39a_issue.json": "ec0ae82a072fecbf",
    "evidence/m41a_gdb.log": "776c787ef66e11db",
    "evidence/m41b_gdb.log": "a1b8dd3fa45cf97a",
    "evidence/m39a_gdb.log": "e4e2f5dcfd671adc",
    "evidence/m53m_watch.log": "24533b57d5d3f70e",
    "evidence/m54g/prep.json": "3699c5c8b9adde1b",
    "evidence/m40a_gdb.log": "41762e769557e095",
    "evidence/m42n_gdb.log": "72f91e102bf1eb24",
    "evidence/m38run2_exec41.json": "69b6e6ea7ffcc076",
    "evidence/m41b_exec41.json": "d8f262223daa7427",
    "evidence/b47_table.txt": "a4efe84f10269a43",
}
PIN_MASK_DIGEST = "1890ca381a49456c"
PIN_WORK_DIGEST = "3ac8261247753863"
PIN_EFF_DIGEST = "b360b3fa608de168"
PIN_HEADS_DIGEST = "4f917df60d346ba3"


def _digest(rows):
    h = hashlib.sha256()
    for r in rows:
        h.update(str(r).encode("utf-8"))
        h.update(b"\n")
    return h.hexdigest()[:16]


def _line(ok, g, text):
    return "%s   %s %s" % ("ok" if ok else "BAD", g, text)


def sha16(rel):
    return hashlib.sha256(open(os.path.join(ROOT, rel), "rb").read()).hexdigest()[:16]


def alpha_row(table, index):
    rows = {"#TERRAIN": TERRAIN, "#ORDERS": ORDERS, "#UNITS": UNITS_RAW,
            "#PLANS": PLANS}[table]
    f = rows[index]
    return {"table": table, "index": index, "name": f[0]}


class World:
    """Tile map + 304-B base records + unit records + per-faction energy + tech set."""

    def __init__(self, width=64, height=64, energy=None, techs=()):
        self.width, self.height = width, height
        self.tiles = {}
        self.bases = []
        self.units = []
        self.energy = dict(energy or {})
        self.techs = set(techs)

    def tile(self, x, y):
        return self.tiles.get((x, y), T.Tile(elev=4, class5=0, mask=0, owner=0xF))

    def set_tile(self, x, y, tile):
        self.tiles[(x, y)] = tile


def seed_world(techs=(), energy=69):
    """m54b_clean seed: 18 base records + the 6 human (owner 3) unit records."""
    sv = sosave.parse(SAV)
    w = World(sv.width, sv.height, energy={sv.own_player: energy}, techs=techs)
    for i in range(sv.n_bases):
        rec = bytearray(sv.data[sv.bases_off + FOUND_REC_LEN * i:
                                sv.bases_off + FOUND_REC_LEN * (i + 1)])
        w.bases.append(rec)
        x, y = struct.unpack_from("<HH", rec, 0)
        t = w.tile(x, y)
        w.tiles[(x, y)] = T.Tile(elev=t.elev, class5=t.class5, mask=t.mask | 1,
                                 owner=rec[4] & 0xF)
    for j in range(sv.n_units):
        u = sv.data[sv.units_off + sosave.UNIT_LEN * j:sv.units_off + sosave.UNIT_LEN * (j + 1)]
        if u[14] == sv.own_player:
            ut = u[10]
            w.units.append({"cid": j, "owner": u[14],
                            "x": struct.unpack_from("<H", u, 0)[0],
                            "y": struct.unpack_from("<H", u, 2)[0],
                            "type": ut, "order": u[17], "class_": TYPE_CLASS.get(ut, None),
                            "plan": PLAN_INDEX.get(ut), "homed": 0})
    return sv, w


def make_pod(w, cid=None, x=29, y=42):
    """The m54g prep poke: human unit 0 -> Colony Pod (type 0) at (x,y), order 0."""
    u = (w.units[0] if cid is None else
         [q for q in w.units if q["cid"] == cid][0])
    u.update({"type": 0, "class_": 8, "plan": 8, "x": x, "y": y, "order": 0})
    return u


def terra_cost(tile, trait=False):
    """FUN_004cc7b0 for player 3 (base-distance branch inert, M38): (|elev-3|+2)^2."""
    term = (abs(tile.elev - 3) + 2) ** 2
    if (tile.mask & 0x20) and tile.elev > 3:
        term *= 3
    if trait:
        term //= 2
    return max(1, min(30000, term))


class WorkOrder:
    """A terraform order: alpha row, byte = mode+4, B47 ladder accumulator."""

    def __init__(self, mode, x, y, tile):
        self.mode = int(mode)
        self.row = alpha_row("#TERRAIN", self.mode)
        self.issued_byte = (self.mode + 4) & 0xFF
        self.byte = self.issued_byte
        self.x, self.y = x, y
        self.accum = 0
        self.rounds = 0
        self.threshold = T.threshold(self.mode, tile)
        self.done = False
        self.mask_before, self.elev_before = tile.mask, tile.elev

    def step(self, world):
        t = world.tile(self.x, self.y)
        self.accum, done, t2 = T.step(self.accum, self.mode, t, 2)
        self.rounds += 1
        if done:
            world.tiles[(self.x, self.y)] = t2
            self.done = True
            self.byte = 0
        return done


def issue_terraform(world, unit, mode, trait=False):
    """Issue a terraform order from the alpha #TERRAIN menu.  Returns (order|None, rec)."""
    tile = world.tile(unit["x"], unit["y"])
    res = {"kind": "terraform", "alpha_row": alpha_row("#TERRAIN", mode), "mode": mode,
           "name": TERRAIN[mode][0], "unit": unit["cid"], "tile": [unit["x"], unit["y"]],
           "byte_before": unit.get("order", 0), "refused": None}
    if unit.get("class_") != 9:
        res["refused"] = "NEEDTERRAFORMERS"
        return None, res
    m = T.remap_issue(mode, tile, tuple(world.techs))
    res["issue_row"] = alpha_row("#TERRAIN", mode)
    res["alpha_row"] = alpha_row("#TERRAIN", m)
    res["name"] = TERRAIN[m][0]
    if m != mode:
        res["remapped"] = m
    req = TERRAIN[m][1] if not tile.sea else TERRAIN[m][3]
    if req != "None" and (req == "Disable" or req not in world.techs):
        res["refused"] = "NOTUNTILTECH %s" % req
        res["remapped"] = m
        return None, res
    order = WorkOrder(m, unit["x"], unit["y"], tile)
    res["mode_after_remap"] = m
    res["byte"] = order.issued_byte
    res["threshold"] = order.threshold
    e0 = world.energy.get(unit["owner"], 0)
    if m in PAY_MODES:
        cost = terra_cost(tile, trait)
        res["cost"] = cost
        if e0 < cost:
            res["refused"] = "NOPAY cost %d > energy %d" % (cost, e0)
            return None, res
        world.energy[unit["owner"]] = e0 - cost
        res["energy"] = [e0, e0 - cost]
    else:
        res["cost"] = 0
        res["energy"] = [e0, e0]
    unit["order"] = order.issued_byte
    res["order"] = order
    return order, res


def run_order(world, order, max_rounds=200):
    """Execute the ladder to completion; returns the applied record's diff fields."""
    while not order.done and order.rounds < max_rounds:
        order.step(world)
    t = world.tile(order.x, order.y)
    return {"tile": [order.x, order.y], "mask": [order.mask_before, t.mask],
            "elev": [order.elev_before, t.elev], "rounds": order.rounds,
            "threshold": order.threshold, "byte": [order.issued_byte, order.byte]}


def ring_neighbors(world, x, y):
    """The 8 parity-ring neighbours the game's BASETOONEAR scan walks (0x6784a0/c4)."""
    out = []
    for dx, dy in zip(U.DIR_DX, U.DIR_DY):
        nx, ny = U.wrap_x(x + dx, world.width), y + dy
        if U.y_in_bounds(ny, world.height):
            out.append((nx, ny))
    return out


def founding_gates(world, x, y, unit):
    """Mirror of the live scripts/smac_play.py founding_gate (FUN_004d1280 tile gates)."""
    if unit.get("class_") != 8:
        return ["NEEDCOLONISTS"]
    t = world.tile(x, y)
    reasons = []
    hi = (t.elev & 7) << 5
    b5 = (t.class5 & 3) << 6
    if t.sea:
        reasons.append("NOTINTRIAD")
    if (t.mask & 0x20) and hi > 0x3F:
        reasons.append("FUNGUSDANGUS")
    if t.mask & 0x2000:
        reasons.append("NOTONMONOLITH")
    if (b5 & 0xC0) > 0x40 and hi > 0x5F:
        reasons.append("NOTONROCKY")
    for nx, ny in ring_neighbors(world, x, y):
        nt = world.tiles.get((nx, ny))
        if nt is not None and (nt.mask & 1) and (nt.owner & 0xF) < 8:
            reasons.append("BASETOONEAR via (%d,%d)" % (nx, ny))
            break
    return reasons


def issue_founding(world, unit):
    """Key b on a class-8 Colony Pod: gates, then append a 304-B base record."""
    res = {"kind": "founding",
           "alpha_row": [alpha_row("#UNITS", 1), alpha_row("#PLANS", 8)],
           "unit": unit["cid"], "tile": [unit["x"], unit["y"]], "refused": None}
    reasons = founding_gates(world, unit["x"], unit["y"], unit)
    if reasons:
        res["refused"] = "+".join(reasons)
        return None, res
    idx = len(world.bases)
    rec = bytearray(FOUND_REC_LEN)
    struct.pack_into("<H", rec, 0, unit["x"])
    struct.pack_into("<H", rec, 2, unit["y"])
    rec[4] = rec[5] = unit["owner"] % 256
    world.bases.append(rec)
    ours = [sum(1 for b in world.bases[:idx] if (b[4] & 0xF) == unit["owner"] and b[5] == unit["owner"]),
            sum(1 for b in world.bases if (b[4] & 0xF) == unit["owner"] and b[5] == unit["owner"])]
    n0 = len(world.units)
    world.units = [u for u in world.units if u["cid"] != unit["cid"]]
    e = world.energy.get(unit["owner"], 0)
    res.update({"base_count": [idx, idx + 1], "bases_ours": ours, "record_index": idx,
                "record": [unit["x"], unit["y"], rec[4], rec[5]],
                "record_head": rec[:6].hex(), "units": [n0, len(world.units)],
                "unit_removed": unit["cid"], "energy": [e, e]})
    return rec, res


def crawler_visit(world, unit, base_idx):
    """m53m crawler filter + base record diff (+0xbc, +0xc0 each +1)."""
    rec = world.bases[base_idx]
    bx, by = struct.unpack_from("<HH", rec, 0)
    owner_b = rec[4] & 0xF
    res = {"kind": "crawler",
           "alpha_row": [alpha_row("#UNITS", 6), alpha_row("#PLANS", 10),
                         alpha_row("#ORDERS", 3)],
           "unit": unit["cid"], "base": base_idx, "refused": None}
    checks = (("type", unit.get("type") == CRAWLER_TYPE),
              ("plan", unit.get("plan") == CRAWLER_PLAN == 10),
              ("order", unit.get("order") == CONVOY_BYTE),
              ("owner", unit["owner"] == owner_b),
              ("tile", (unit["x"], unit["y"]) == (bx, by)))
    bad = [n for n, ok in checks if not ok]
    if bad:
        res["refused"] = "FILTER " + "+".join(bad)
        return None, res
    b_bc = struct.unpack_from("<I", rec, 0xBC)[0]
    b_c0 = struct.unpack_from("<I", rec, 0xC0)[0]
    struct.pack_into("<I", rec, 0xBC, b_bc + 1)
    struct.pack_into("<I", rec, 0xC0, b_c0 + 1)
    res["diff"] = {"+0xbc": [b_bc, b_bc + 1], "+0xc0": [b_c0, b_c0 + 1]}
    return res["diff"], res


# --- gates -------------------------------------------------------------------
EFF_PINS = (
    "0|Farm|4|8|4|4|0x0|0x8000|4|4",
    "1|Soil Enricher|5|16|8|8|0x0|0x80000|4|4",
    "2|Mine|6|16|8|8|0x0|0x10|4|4",
    "3|Solar Collector|7|12|4|6|0x0|0x40|4|4",
    "4|Forest|8|8|4|4|0x0|0x200000|4|4",
    "5|Road|9|4|1|2|0x0|0x4|4|4",
    "6|Mag Tube|10|4|3|2|0x0|0x8|4|4",
    "7|Bunker|11|10|5|5|0x0|0x800|4|4",
    "8|Airbase|12|20|10|10|0x0|0x40000|4|4",
    "9|Sensor Array|13|8|4|4|0x0|0x80000000|4|4",
    "10|Fungus|14|12|6|6|0x0|0x0|4|4",
    "11|Fungus|15|12|6|6|0x0|0x20|4|4",
    "12|Condenser|16|24|12|12|0x0|0x400000|4|4",
    "13|Echelon Mirror|17|24|12|12|0x0|0x800000|4|4",
    "14|Thermal Borehole|18|48|24|24|0x0|0x1000000|4|4",
    "15|Aquifer|19|36|18|18|0x0|0x0|4|4",
    "16|Raise Land|20|24|12|12|0x0|0x0|4|5",
    "17|Lower Land|21|24|12|12|0x0|0x0|4|3",
    "18|Level Terrain|22|16|8|8|0x0|0x0|4|4",
    "19|Monolith|23|16|8|8|0x0|0x2000|4|4",
)


def _load_json(rel):
    return json.load(open(os.path.join(ROOT, rel), encoding="utf-8"))


def gate_g0():
    t_names = [r[0] for r in TERRAIN]
    t_work = [int(r[4]) for r in TERRAIN]
    o_names = [r[0] for r in ORDERS]
    o_keys = [r[1] for r in ORDERS]
    pod, former, crawler = UNITS_RAW[1], UNITS_RAW[2], UNITS_RAW[6]
    tbl_ok = (len(TERRAIN) == 20 and t_names == TERRAIN_NAMES and t_work == T.WORK_PINNED
              and len(ORDERS) == 9 and o_names == ORDER_NAMES and o_keys == ORDER_KEYS
              and len(UNITS) == 14 and pod[0] == "Colony Pod" and pod[4] == "8"
              and former[0] == "Formers" and former[4] == "9"
              and crawler[0] == "Supply Crawler" and crawler[4] == "10"
              and crawler[7] == "IndAuto" and PLANS[10][0] == "Convoy")
    plan_ok = (PLANS[8][0] == "Colonize" and PLAN_INDEX[0] == int(pod[4]) == 8
               and PLAN_INDEX[5] == int(crawler[4]) == 10)
    tech_ok = (TERRAIN[1][1] == "EcoEng2" and TERRAIN[6][1] == "Magnets"
               and TERRAIN[12][1] == "EcoEng" and TERRAIN[16][1] == "EnvEcon"
               and all(TERRAIN[m][1] == "None" for m in (0, 2, 3, 4, 5, 9)))
    mask_d = _digest(["%08x %08x" % (s, c) for s, c in zip(T.MASK_SET, T.MASK_CLR)])
    work_d = _digest([str(w) for w in T.WORK])
    b47_ok = mask_d == PIN_MASK_DIGEST and work_d == PIN_WORK_DIGEST and T.WORK == T.WORK_PINNED
    shas = {k: sha16(k) for k in PIN_SHA}
    sha_ok = shas == PIN_SHA
    m35 = _load_json("evidence/m35v2_paypicker.json")
    m38 = _load_json("evidence/m38a_issue.json")
    m39 = _load_json("evidence/m39a_issue.json")
    m41 = _load_json("evidence/m41a_issue.json")
    m35_ok = ("COST idx=41 cost=9" in m35["log"] and "DEBIT idx=41 new_energy=31" in m35["log"]
              and m35["pre"]["energy"] == 40 and m35["post"]["energy"] == 31
              and m35["pre"]["tile_elev"] == 4 and m35["post"]["tile_elev"] == 4)
    m38_ok = ("COST idx=39 cost=16" in m38["log"] and "DEBIT idx=39 new_energy=15" in m38["log"]
              and m38["pre"]["energy"] == 31 and m38["post"]["energy"] == 15
              and m38["pre"]["tile"]["elev"] == 5 and m38["pre"]["tile"]["mask"] == 0x108002)
    m39_ok = (m39["pre"]["energy"] == 15 and m39["post"]["energy"] == 15
              and "STORE idx=36 order=0x9" in m39["log"]
              and not any(x.startswith(("COST", "DEBIT")) for x in m39["log"])
              and m39["post"]["tile_mask"] == "0x108006" and m39["post"]["tile_elev"] == 6)
    m41_ok = (m41["pre"]["energy"] == 15 and m41["post"]["energy"] == 15
              and "STORE idx=36 order=0xa" in m41["log"])
    m40_log = open(os.path.join(ROOT, "evidence/m40a_gdb.log"), encoding="latin-1").read()
    m42_log = open(os.path.join(ROOT, "evidence/m42n_gdb.log"), encoding="latin-1").read()
    gates_ok = ("TECHCHK idx=36 mode=0x6 unlocked=0" in m40_log and "TECHFAIL idx=36" in m40_log
                and "TECHCHK idx=36 mode=0xc unlocked=0" in m42_log and "TECHFAIL idx=36" in m42_log)
    m41b_tiles = T._tile_states("evidence/m41b_exec41.json")
    m38_tiles = T._tile_states("evidence/m38run2_exec41.json")
    lad_ok = (m41b_tiles[-1] == (6, 0x10800e) and m38_tiles[-1] == (6, 0x108002))
    tr = None
    for line in open(os.path.join(ROOT, "evidence/trace_m54g_20261025_084554.jsonl"),
                     encoding="utf-8"):
        o = json.loads(line)
        if o.get("type") != "start" and o.get("turn") == 0:
            tr = o
            break
    f0 = tr["founds"][0] if tr and tr.get("founds") else {}
    found_ok = (f0.get("ux") == 29 and f0.get("uy") == 42 and f0.get("bases_before") == 1
                and f0.get("bases_after") == 2 and f0.get("energy_before") == 69
                and f0.get("energy_after") == 69 and f0.get("verified") is True
                and tr["delta"]["n_bases"] == [18, 19]
                and tr["state_before"]["n_bases"] == 18 and tr["state_after"]["n_bases"] == 19)
    prep = _load_json("evidence/m54g/prep.json")
    prep_ok = (prep["unit_after"]["x"] == 29 and prep["unit_after"]["y"] == 42
               and prep["unit_after"]["type"] == 0 and prep["gate_after"] == []
               and prep["own_tiles_after"] == [[28, 42]] and prep["energy"] == 69
               and prep["cls_after"] == 8)
    w53 = open(os.path.join(ROOT, "evidence/m53m_watch.log"), encoding="latin-1").read()
    watch_ok = (w53.count("new=1 eip=0x4e8f3c") == 10 and w53.count("new=1 eip=0x4e8e89") == 10
                and w53.count("new=0 eip=0x4e8d79") == 9 and w53.count("new=0 eip=0x4e8d80") == 9
                and w53.count("WP ") == 54)
    ok = (tbl_ok and plan_ok and tech_ok and b47_ok and sha_ok and m35_ok and m38_ok
          and m39_ok and m41_ok and gates_ok and lad_ok and found_ok and prep_ok and watch_ok)
    rows = [
        "    alpha #TERRAIN 20 names/work=%s; #ORDERS 9 names/keys=%s; #UNITS 14 (row1 Colony Pod plan %s, row2 Formers plan %s, row6 Supply Crawler plan %s preq %s); #PLANS[10]=%s #PLANS[8]=%s plan-map=%s; terrain tech cols=%s %s"
        % (tbl_ok, len(ORDERS) == 9, pod[4], former[4], crawler[4], crawler[7], PLANS[10][0],
           PLANS[8][0], plan_ok, tech_ok, [(m, TERRAIN[m][1]) for m in (1, 6, 12, 16)]),
        "    B47 pins mask-digest %s work-digest %s == pinned %s/%s; input sha16 pins all=%s (%d files)"
        % (mask_d, work_d, PIN_MASK_DIGEST, PIN_WORK_DIGEST, sha_ok, len(PIN_SHA)),
        "    recorded cost 9@elev4 (m35v2 COST idx=41 / DEBIT new_energy=31 40->31) %s; 16@elev5 (m38a COST idx=39 / DEBIT new_energy=15 31->15) %s; road no-pay energy 15->15 mask 0x108006 (m39a) %s; magtube STORE 0xa energy 15->15 (m41a) %s; TECHFAIL m40a mode=0x6 %s / m42n mode=0xc %s; ladder ends m41b (6,0x10800e) / m38run2 (6,0x108002) %s"
        % (m35_ok, m38_ok, m39_ok, m41_ok, "TECHCHK idx=36 mode=0x6 unlocked=0" in m40_log, "TECHCHK idx=36 mode=0xc unlocked=0" in m42_log, lad_ok),
        "    trace_m54g turn0 found (29,42) bases 1->2 n_bases 18->19 energy 69->69 verified %s; prep.json gate_after [] own (28,42) energy 69 class 8 %s; m53m_watch new=1 x10 each at 4e8f3c/4e8e89 + new=0 zeroing pair 4e8d79/4e8d80 x9 + 54 WP rows %s"
        % (found_ok, prep_ok, watch_ok),
        _line(ok, "G0", "alpha #TERRAIN/#ORDERS/#UNITS/#PLANS rows + B47 template/work pins + "
              "recorded cost/tech/ladder/founding/crawler facts + sha16 input pins all agree"),
    ]
    return ok, rows


def _eff_table():
    t0 = T.Tile(elev=4, class5=1, mask=0)
    rows, oks = [], []
    for m in range(20):
        w = World(64, 64)
        w.set_tile(91, 91, t0)
        order = WorkOrder(m, 91, 91, t0)
        oks.append(order.issued_byte == ((m + 4) & 0xFF)
                   and order.row == alpha_row("#TERRAIN", m)
                   and order.threshold == 2 * T.work_units(m, t0))
        while not order.done and order.rounds < 500:
            order.step(w)
        t = w.tile(91, 91)
        oks.append(order.rounds == order.threshold // 2)
        rows.append("%d|%s|%d|%d|%d|%d|0x%x|0x%x|%d|%d"
                    % (m, TERRAIN[m][0], order.issued_byte, order.threshold, T.WORK[m],
                       order.rounds, t0.mask, t.mask, t0.elev, t.elev))
    return rows, all(oks)


def _th_pins():
    pins = ((3, T.Tile(elev=4, class5=0), 8), (3, T.Tile(elev=4, class5=1), 12),
            (3, T.Tile(elev=4, class5=2), 16), (5, T.Tile(elev=6, class5=1, mask=0x108002), 4),
            (6, T.Tile(elev=6, class5=1, mask=0x108006), 8), (2, T.Tile(elev=4, class5=1), 16),
            (0, T.Tile(elev=4, class5=1), 8), (5, T.Tile(elev=3, class5=0, mask=0x200000), 6),
            (5, T.Tile(elev=3, class5=0, mask=0x20), 6))
    return all(T.threshold(m, tile) == w for m, tile, w in pins), [
        (m, tile.elev, tile.class5, tile.mask, T.threshold(m, tile)) for m, tile, _ in pins]


def gate_g1():
    rows, oks = _eff_table()
    rows2, oks2 = _eff_table()
    th_ok, th_rows = _th_pins()
    d = _digest(rows)
    ok = (rows == list(EFF_PINS) and oks and oks2 and rows2 == rows
          and d == PIN_EFF_DIGEST and len(rows) == 20 and th_ok)
    rows_out = [
        "    alpha #TERRAIN 20-row effect table on canonical tile (elev 4, class5 1, mask 0x0): "
        "mode|name|byte|threshold|work|rounds|mask0|mask1|elev0|elev1",
        "    " + " ; ".join("%s" % r for r in rows[:5]),
        "    " + " ; ".join("%s" % r for r in rows[5:10]),
        "    " + " ; ".join("%s" % r for r in rows[10:15]),
        "    " + " ; ".join("%s" % r for r in rows[15:]),
        "    table digest %s / %s pinned %s; exact 20/20 rows == pinned literals %s; tile-dependent thresholds (mode,elev,class5,mask,thr) %s ok=%s"
        % (d, _digest(rows2), PIN_EFF_DIGEST, rows == list(EFF_PINS), th_rows, th_ok),
        _line(ok, "G1", "all 20 alpha #TERRAIN rows: byte==mode+4, alpha row named, "
              "threshold==2*work_units, +2 work/round completion diff (mask/elev) equals the "
              "pinned per-row table and twice-run digest %s" % d),
    ]
    return ok, rows_out


def gate_g2():
    rows = []
    c4 = terra_cost(T.Tile(elev=4))
    c5 = terra_cost(T.Tile(elev=5))
    c6 = terra_cost(T.Tile(elev=6))
    cfung = terra_cost(T.Tile(elev=5, mask=0x20))
    ctrait = terra_cost(T.Tile(elev=4), trait=True)
    cost_ok = (c4, c5, c6, cfung, ctrait) == (9, 16, 25, 48, 4)
    rows.append("    terra_cost points elev4/5/6 = %d/%d/%d (recorded 9/16/25), fungal elev5 "
                "mask&0x20 = %d (x3), trait /2 = %d" % (c4, c5, c6, cfung, ctrait))
    w = World(64, 64, energy={3: 31}, techs={"EnvEcon"})
    w.set_tile(45, 7, T.Tile(elev=5, class5=1, mask=0x108002))
    former = {"cid": 200, "owner": 3, "x": 45, "y": 7, "type": 1, "class_": 9, "plan": 9,
              "order": 0, "homed": None}
    o, r = issue_terraform(w, former, 16)
    raise_ok = (o is not None and r["byte"] == 0x14 and r["cost"] == 16
                and r["energy"] == [31, 15] and w.energy[3] == 15
                and r["alpha_row"] == alpha_row("#TERRAIN", 16)
                and r["issue_row"] == alpha_row("#TERRAIN", 16))
    d = run_order(w, o) if o is not None else None
    raise_ok = raise_ok and d is not None and d["elev"] == [5, 6] \
        and d["mask"] == [0x108002, 0x108002] \
        and d["rounds"] == 12 and d["threshold"] == 24 and d["byte"] == [0x14, 0]
    former["order"] = 0
    o2, r2 = issue_terraform(w, former, 16)
    refuse_ok = (o2 is None and r2["refused"] == "NOPAY cost 25 > energy 15"
                 and w.energy[3] == 15 and former["order"] == 0)
    former["order"] = 0
    o3, r3 = issue_terraform(w, former, 5)
    road_ok = (o3 is not None and r3["byte"] == 9 and r3["cost"] == 0
               and r3["energy"] == [15, 15] and w.energy[3] == 15
               and r3["alpha_row"] == alpha_row("#TERRAIN", 5))
    _none = {"mask": [0, 0], "elev": [0, 0], "rounds": 0, "threshold": 0, "byte": [0, 0]}
    d3 = run_order(w, o3) if o3 is not None else _none
    road_ok = road_ok and d3["mask"] == [0x108002, 0x108006] and d3["rounds"] == 2 \
        and d3["threshold"] == 4 and d3["elev"] == [6, 6]
    former["order"] = 0
    o4, r4 = issue_terraform(w, former, 5)
    mt_ref = (o4 is None and r4["refused"] == "NOTUNTILTECH Magnets"
              and r4.get("remapped") == 6 and w.energy[3] == 15 and former["order"] == 0)
    w.techs.add("Magnets")
    o5, r5 = issue_terraform(w, former, 5)
    mt_ok = (o5 is not None and r5["byte"] == 0xa and r5["mode_after_remap"] == 6
             and r5["cost"] == 0 and w.energy[3] == 15
             and r5["alpha_row"] == alpha_row("#TERRAIN", 6))
    d5 = run_order(w, o5) if o5 is not None else _none
    mt_ok = mt_ok and d5["mask"] == [0x108006, 0x10800e] and d5["rounds"] == 4 \
        and d5["threshold"] == 8 and d5["elev"] == [6, 6]
    w2 = World(64, 64, energy={3: 50}, techs=set())
    w2.set_tile(10, 10, T.Tile(elev=4, class5=1, mask=0))
    u2 = {"cid": 201, "owner": 3, "x": 10, "y": 10, "type": 1, "class_": 9, "plan": 9,
          "order": 0, "homed": None}
    oc, rc = issue_terraform(w2, u2, 12)
    orr, rr = issue_terraform(w2, u2, 16)
    tech_ok = (oc is None and rc["refused"] == "NOTUNTILTECH EcoEng"
               and orr is None and rr["refused"] == "NOTUNTILTECH EnvEcon"
               and w2.energy[3] == 50 and u2["order"] == 0)
    w3 = World(64, 64, energy={3: 50}, techs={"EcoEng2", "Magnets"})
    u3 = {"cid": 202, "owner": 3, "x": 10, "y": 10, "type": 1, "class_": 9, "plan": 9,
          "order": 0, "homed": None}
    w3.set_tile(10, 10, T.Tile(elev=4, class5=1, mask=0x8000))
    of, rf = issue_terraform(w3, u3, 0)
    remap1 = (of is not None and rf["mode_after_remap"] == 1 and rf["byte"] == 5
              and rf["alpha_row"] == alpha_row("#TERRAIN", 1)
              and rf["issue_row"] == alpha_row("#TERRAIN", 0))
    w3.set_tile(10, 10, T.Tile(elev=4, class5=1, mask=0x20))
    u3["order"] = 0
    of2, rf2 = issue_terraform(w3, u3, 0)
    remap10 = (of2 is not None and rf2["mode_after_remap"] == 10 and rf2["byte"] == 14
               and rf2["alpha_row"] == alpha_row("#TERRAIN", 10))
    w3.set_tile(10, 10, T.Tile(elev=4, class5=1, mask=0x4))
    u3["order"] = 0
    or6, rr6 = issue_terraform(w3, u3, 5)
    remap6 = (or6 is not None and rr6["mode_after_remap"] == 6 and rr6["byte"] == 0xa)
    w4 = World(64, 64, energy={3: 31})
    w4.set_tile(10, 10, T.Tile(elev=4, class5=1, mask=0))
    scout = {"cid": 203, "owner": 3, "x": 10, "y": 10, "type": 2, "class_": 3, "plan": 2,
             "order": 0, "homed": None}
    osco, rsco = issue_terraform(w4, scout, 0)
    class_ok = (osco is None and rsco["refused"] == "NEEDTERRAFORMERS"
                and w4.energy[3] == 31 and scout["order"] == 0)
    nonpay_oks = []
    for m in (0, 2, 3, 4, 9):
        wn = World(64, 64, energy={3: 50}, techs=set())
        wn.set_tile(30, 30, T.Tile(elev=4, class5=1, mask=0))
        un = {"cid": 300 + m, "owner": 3, "x": 30, "y": 30, "type": 1, "class_": 9,
              "plan": 9, "order": 0, "homed": None}
        on, rn = issue_terraform(wn, un, m)
        nonpay_oks.append(on is not None and rn["cost"] == 0 and wn.energy[3] == 50
                          and rn["energy"] == [50, 50] and rn["refused"] is None)
    nonpay_ok = all(nonpay_oks) and len(nonpay_oks) == 5
    w5 = World(64, 64, energy={3: 50}, techs={"Magnets"})
    u5 = {"cid": 301, "owner": 3, "x": 10, "y": 10, "type": 1, "class_": 9, "plan": 9,
          "order": 0, "homed": None}
    w5.set_tile(10, 10, T.Tile(elev=4, class5=1, mask=0x8000))
    on1, rn1 = issue_terraform(w5, u5, 0)
    w5.set_tile(10, 10, T.Tile(elev=3, class5=1, mask=0x20))
    u5["order"] = 0
    on2, rn2 = issue_terraform(w5, u5, 0)
    neg_remap = (on1 is not None and rn1["mode_after_remap"] == 0 and rn1["byte"] == 4
                 and on2 is not None and rn2["mode_after_remap"] == 0 and rn2["byte"] == 4)
    ok = (cost_ok and raise_ok and refuse_ok and road_ok and mt_ref and mt_ok
          and tech_ok and remap1 and remap10 and remap6 and class_ok
          and nonpay_ok and neg_remap)
    rows.extend([
        "    raise tile (45,7) elev5 mask 0x108002 EnvEcon: byte 0x14 cost %s energy %s -> "
        "12 rounds elev 5->6 mask stays 0x108002 %s; 2nd raise refused %s energy stays 15 %s"
        % (r.get("cost"), r.get("energy"), raise_ok, r2.get("refused"), refuse_ok),
        "    road (45,7): byte %s cost %s energy %s mask %s rounds %s thr %s %s; magtube w/o "
        "Magnets refused %s %s; with Magnets byte 0x%x mask %s rounds %s thr %s %s"
        % (r3.get("byte"), r3.get("cost"), r3.get("energy"), d3["mask"], d3["rounds"],
           d3["threshold"], road_ok, r4.get("refused"), mt_ref, r5.get("byte", 0),
           d5["mask"], d5["rounds"], d5["threshold"], mt_ok),
        "    tech gates condenser %s raise %s %s; remaps farm->soil mode %s byte 0x%x %s, "
        "farm->remove-fungus mode %s byte 0x%x %s, road->magtube mode %s byte 0x%x %s; "
        "class gate Scout Patrol %s %s"
        % (rc.get("refused"), rr.get("refused"), tech_ok, rf.get("mode_after_remap", -1),
           rf.get("byte", 0), remap1, rf2.get("mode_after_remap", -1), rf2.get("byte", 0),
           remap10, rr6.get("mode_after_remap", -1), rr6.get("byte", 0), remap6,
           rsco.get("refused"), class_ok),
        "    non-pay modes 0/2/3/4/9 each cost 0 energy stays 50 %s; no-remap negatives: "
        "farm 0x8000 w/o EcoEng2 stays mode %s byte %s, farm 0x20 elev3 stays mode %s byte %s %s"
        % (nonpay_ok, rn1.get("mode_after_remap", -1), rn1.get("byte", 0),
           rn2.get("mode_after_remap", -1), rn2.get("byte", 0), neg_remap),
        _line(ok, "G2", "issue law: cost formula 9/16/25 (fungal x3, trait /2); raise debits "
              "31->15 @elev5 and refuses 25>15 @elev6; non-pay modes debit 0; tech gates "
              "refuse Magtube/Condenser/Raise without their alpha tech; setter remaps road->"
              "magtube(0xa), farm->soil(5), farm->remove-fungus(0xe); class 9 gate NEEDTERRAFORMERS"),
    ])
    return ok, rows


def _fresh_founding_world():
    sv, w = seed_world(techs=(), energy=69)
    pod = make_pod(w)
    return w, pod


def gate_g3():
    rows = []
    w, pod = _fresh_founding_world()
    svx = sosave.parse(SAV)
    heads = [svx.data[svx.bases_off + FOUND_REC_LEN * i:svx.bases_off + FOUND_REC_LEN * i + 6]
             for i in range(svx.n_bases)]
    hd = _digest([h.hex() for h in heads])
    layout_ok = (svx.n_bases == 18 and hd == PIN_HEADS_DIGEST
                 and all(struct.unpack_from("<HH", svx.data, svx.bases_off + FOUND_REC_LEN * i)
                         == (svx.bases[i]["x"], svx.bases[i]["y"])
                         and heads[i][4] == svx.bases[i]["own4"]
                         and heads[i][5] == svx.bases[i]["fac"]
                         for i in range(svx.n_bases)))
    ring = [(dx, dy) for dx, dy in zip(U.DIR_DX, U.DIR_DY)]
    ring_ok = (len(ring) == 8 and (1, 0) not in ring and (2, 0) in ring
               and founding_gates(w, 29, 42, pod) == [])
    rec, res = issue_founding(w, pod)
    app_ok = (rec is not None and res["refused"] is None
              and res["base_count"] == [18, 19] and res["bases_ours"] == [1, 2]
              and res["record_index"] == 18 and res["record"] == [29, 42, 3, 3]
              and res["record_head"] == "1d002a000303" and res["units"] == [6, 5]
              and res["unit_removed"] == pod["cid"] == 0 and res["energy"] == [69, 69]
              and len(rec) == FOUND_REC_LEN and all(b == 0 for b in rec[6:])
              and len(w.bases) == 19 and len(w.units) == 5 and w.energy[3] == 69
              and all(u["cid"] != pod["cid"] for u in w.units))
    rows.append("    save-array layout: m54b_clean 18/18 base rec heads digest %s == pinned %s, "
                "x/y/own4/fac decode == sim.save bases %s (head0 1c002a000303; tails are loaded-record "
                "data, founder tail is B10 model); ring 8 dirs=%s: (29,42) vs base (28,42) offset "
                "(1,0) not in ring -> legal %s; apply founding -> base_count %s bases_ours %s "
                "record #%s %s head %s units %s energy %s rec-zero-tail %s %s"
                % (hd, PIN_HEADS_DIGEST, layout_ok, ring[:3] + ring[3:], ring_ok,
                   res["base_count"], res["bases_ours"], res["record_index"], res["record"],
                   res["record_head"], res["units"], res["energy"],
                   rec is not None and all(b == 0 for b in rec[6:]), app_ok))
    cases = (
        ("NOTONROCKY", 29, 42, T.Tile(elev=6, class5=2, mask=0), None),
        ("FUNGUSDANGUS", 29, 42, T.Tile(elev=6, class5=0, mask=0x20), None),
        ("NOTONMONOLITH", 29, 42, T.Tile(elev=4, class5=0, mask=0x2000), None),
        ("NOTINTRIAD", 29, 42, T.Tile(elev=2, class5=0, mask=0), None),
        ("BASETOONEAR via (28,42)", 30, 42, T.Tile(elev=4, class5=0, mask=0), None),
        ("NEEDCOLONISTS", 29, 42, T.Tile(elev=4, class5=0, mask=0), 9),
    )
    ref_oks = []
    for want, x, y, tile, cls in cases:
        wc, podc = _fresh_founding_world()
        wc.set_tile(x, y, tile)
        podc["x"], podc["y"] = x, y
        if cls is not None:
            podc["class_"] = cls
        gates = founding_gates(wc, x, y, podc)
        rec2, res2 = issue_founding(wc, podc)
        good = (rec2 is None and "+".join(gates) == want and res2["refused"] == want
                and len(wc.bases) == 18 and len(wc.units) == 6 and wc.energy[3] == 69
                and podc["order"] == 0)
        ref_oks.append(good)
        rows.append("    refusal %-24s at (%d,%d) tile elev=%d class5=%d mask=0x%x -> gates %s "
                    "refused=%s bases=%d units=%d energy=%d %s"
                    % (want, x, y, tile.elev, tile.class5, tile.mask, gates,
                       res2["refused"], len(wc.bases), len(wc.units), wc.energy[3], good))
    ok = ring_ok and app_ok and layout_ok and all(ref_oks) and len(ref_oks) == 6
    rows.append(_line(ok, "G3", "founding on map/base records: alpha #UNITS row 1 Colony Pod "
                    "(type 0, plan 8, class 8) at (29,42): 304-B base record appended x=29 y=42 "
                    "own4=fac=3 (head 1d002a000303), count 18->19, bases_ours 1->2, pod consumed "
                    "6->5, energy 69->69 (trace m54g); 5 tile-gate refusals + class gate leave "
                    "records untouched"))
    return ok, rows


def gate_g4():
    rows = []
    _, w = seed_world(techs=(), energy=69)
    base = w.bases[0]
    seed_ok = (struct.unpack_from("<HH", base, 0) == (28, 42) and base[4] == 3 and base[5] == 3
               and struct.unpack_from("<I", base, 0xBC)[0] == 6
               and struct.unpack_from("<I", base, 0xC0)[0] == 3)
    crawler = {"cid": 900, "owner": 3, "x": 28, "y": 42, "type": 5, "class_": None,
               "plan": 10, "order": 3, "homed": 0}
    w.units.append(crawler)
    diff, res = crawler_visit(w, crawler, 0)
    app_ok = (res["refused"] is None and diff == {"+0xbc": [6, 7], "+0xc0": [3, 4]}
              and struct.unpack_from("<I", base, 0xBC)[0] == 7
              and struct.unpack_from("<I", base, 0xC0)[0] == 4
              and res["alpha_row"] == [alpha_row("#UNITS", 6), alpha_row("#PLANS", 10),
                                       alpha_row("#ORDERS", 3)]
              and crawler in w.units and len(w.bases) == 18)
    rows.append("    base0 (28,42) owner3 seed +0xbc=%d +0xc0=%d %s; crawler cid 900 type5 plan10 "
                "order3 owner3 on base tile -> diff %s, record now +0xbc=%d +0xc0=%d, crawler "
                "survives %s, alpha rows #UNITS[6]=%s #PLANS[10]=%s #ORDERS[3]=%s"
                % (6, 3, seed_ok, diff, struct.unpack_from("<I", base, 0xBC)[0],
                   struct.unpack_from("<I", base, 0xC0)[0], crawler in w.units,
                   UNITS_RAW[6][0], PLANS[10][0], ORDERS[3][0]))
    negs = (
        ("FILTER order", {"type": 5, "plan": 10, "order": 0, "owner": 3, "x": 28, "y": 42}),
        ("FILTER tile", {"type": 5, "plan": 10, "order": 3, "owner": 3, "x": 29, "y": 42}),
        ("FILTER type+plan", {"type": 2, "plan": 2, "order": 3, "owner": 3, "x": 28, "y": 42}),
        ("FILTER owner", {"type": 5, "plan": 10, "order": 3, "owner": 2, "x": 28, "y": 42}),
    )
    neg_oks = []
    for want, spec in negs:
        _, wn = seed_world(techs=(), energy=69)
        u = {"cid": 901, "class_": None, "homed": 0}
        u.update(spec)
        wn.units.append(u)
        b = wn.bases[0]
        d2, r2 = crawler_visit(wn, u, 0)
        good = (d2 is None and r2["refused"] == want
                and struct.unpack_from("<I", b, 0xBC)[0] == 6
                and struct.unpack_from("<I", b, 0xC0)[0] == 3)
        neg_oks.append(good)
        rows.append("    negative %-18s -> refused %s, record +0xbc=%d +0xc0=%d %s"
                    % (want, r2["refused"], struct.unpack_from("<I", b, 0xBC)[0],
                       struct.unpack_from("<I", b, 0xC0)[0], good))
    ok = seed_ok and app_ok and all(neg_oks) and len(neg_oks) == 4
    rows.append(_line(ok, "G4", "supply crawler Convoy (alpha #UNITS row 6 plan 10, #PLANS row "
                    "10 Convoy, #ORDERS row 3 byte 3): plan/order/owner/tile filter feeds base "
                    "record +0xbc and +0xc0 each +1 (6->7, 3->4), crawler survives; order 0, "
                    "off-base tile, Scout Patrol and foreign-owner cases leave the record unchanged"))
    return ok, rows


PIN_BATCH_DIGEST = "e8a6c613b23b7d8d"


def _terra_diff(res, d, e0, e1):
    return ["byte %d->%d" % (res["byte_before"], d["byte"][0]),
            "mask 0x%x->0x%x" % (d["mask"][0], d["mask"][1]),
            "elev %d->%d" % (d["elev"][0], d["elev"][1]),
            "rounds %d thr %d" % (d["rounds"], d["threshold"]),
            "energy %d->%d" % (e0, e1)]


def _act(res, diff_list):
    return {"kind": res["kind"], "alpha_row": res["alpha_row"],
            "refused": res["refused"], "diff": diff_list,
            "unit": res.get("unit"), "tile": res.get("tile")}


def run_batch():
    """The applied-order batch: recorded (45,7) chain + 5 construction orders + founding +
    crawler.  Returns the ordered action ledger and the final world."""
    sv, w = seed_world(techs={"EnvEcon"}, energy=31)
    acts = []
    former = {"cid": 200, "owner": 3, "x": 45, "y": 7, "type": 1, "class_": 9, "plan": 9,
              "order": 0, "homed": None}
    w.units.append(former)
    w.set_tile(45, 7, T.Tile(elev=5, class5=1, mask=0x108002))
    o, r = issue_terraform(w, former, 16)
    e1 = w.energy[3]
    d = run_order(w, o) if o is not None else None
    acts.append(_act(r, _terra_diff(r, d, 31, e1) if d else []))
    former["order"] = 0
    o2, r2 = issue_terraform(w, former, 16)
    acts.append(_act(r2, []))
    former["order"] = 0
    o3, r3 = issue_terraform(w, former, 5)
    d3 = run_order(w, o3) if o3 is not None else None
    acts.append(_act(r3, _terra_diff(r3, d3, w.energy[3], w.energy[3]) if d3 else []))
    former["order"] = 0
    o4, r4 = issue_terraform(w, former, 5)
    acts.append(_act(r4, []))
    w.techs.add("Magnets")
    o5, r5 = issue_terraform(w, former, 5)
    d5 = run_order(w, o5) if o5 is not None else None
    acts.append(_act(r5, _terra_diff(r5, d5, w.energy[3], w.energy[3]) if d5 else []))
    for mode, x, y, tile in (
            (0, 16, 45, T.Tile(elev=4, class5=1, mask=0)),
            (2, 18, 45, T.Tile(elev=4, class5=1, mask=0)),
            (9, 20, 45, T.Tile(elev=4, class5=0, mask=0)),
            (4, 22, 45, T.Tile(elev=4, class5=1, mask=0)),
            (3, 24, 45, T.Tile(elev=4, class5=1, mask=0))):
        former.update({"x": x, "y": y, "order": 0})
        w.set_tile(x, y, tile)
        oo, rr = issue_terraform(w, former, mode)
        dd = run_order(w, oo) if oo is not None else None
        acts.append(_act(rr, _terra_diff(rr, dd, w.energy[3], w.energy[3]) if dd else []))
    pod = make_pod(w)
    rec, rf = issue_founding(w, pod)
    acts.append(_act(rf, [
        "base_count %d->%d" % tuple(rf["base_count"]),
        "bases_ours %d->%d" % tuple(rf["bases_ours"]),
        "record %d at (%d,%d) own4=%d fac=%d" % (rf["record_index"], rf["record"][0],
                                                 rf["record"][1], rf["record"][2], rf["record"][3]),
        "record_head %s" % rf["record_head"],
        "units %d->%d" % tuple(rf["units"]),
        "energy %d->%d" % tuple(rf["energy"])]))
    crawler = {"cid": 900, "owner": 3, "x": 28, "y": 42, "type": 5, "class_": None,
               "plan": 10, "order": 3, "homed": 0}
    w.units.append(crawler)
    diffc, rc = crawler_visit(w, crawler, 0)
    acts.append(_act(rc, ["+0xbc %d->%d" % tuple(diffc["+0xbc"]),
                          "+0xc0 %d->%d" % tuple(diffc["+0xc0"])]))
    return acts, w


BATCH_PINS = (
    ("terraform", ["byte 0->20", "mask 0x108002->0x108002", "elev 5->6", "rounds 12 thr 24",
                   "energy 31->15"], None),
    ("terraform", [], "NOPAY cost 25 > energy 15"),
    ("terraform", ["byte 0->9", "mask 0x108002->0x108006", "elev 6->6", "rounds 2 thr 4",
                   "energy 15->15"], None),
    ("terraform", [], "NOTUNTILTECH Magnets"),
    ("terraform", ["byte 0->10", "mask 0x108006->0x10800e", "elev 6->6", "rounds 4 thr 8",
                   "energy 15->15"], None),
    ("terraform", ["byte 0->4", "mask 0x0->0x8000", "elev 4->4", "rounds 4 thr 8",
                   "energy 15->15"], None),
    ("terraform", ["byte 0->6", "mask 0x0->0x10", "elev 4->4", "rounds 8 thr 16",
                   "energy 15->15"], None),
    ("terraform", ["byte 0->13", "mask 0x0->0x80000000", "elev 4->4", "rounds 4 thr 8",
                   "energy 15->15"], None),
    ("terraform", ["byte 0->8", "mask 0x0->0x200000", "elev 4->4", "rounds 4 thr 8",
                   "energy 15->15"], None),
    ("terraform", ["byte 0->7", "mask 0x0->0x40", "elev 4->4", "rounds 6 thr 12",
                   "energy 15->15"], None),
    ("founding", ["base_count 18->19", "bases_ours 1->2", "record 18 at (29,42) own4=3 fac=3",
                  "record_head 1d002a000303", "units 7->6", "energy 15->15"], None),
    ("crawler", ["+0xbc 6->7", "+0xc0 3->4"], None),
)


def _alpha_resolves(ar):
    if isinstance(ar, list):
        return all(_alpha_resolves(x) for x in ar)
    table = {"#TERRAIN": TERRAIN, "#ORDERS": ORDERS, "#UNITS": UNITS_RAW, "#PLANS": PLANS}
    return (isinstance(ar, dict) and ar.get("table") in table
            and ar["name"] == table[ar["table"]][ar["index"]][0])


def _batch_rows(acts):
    out = []
    for a in acts:
        out.append("%s|%s|%s|%s" % (a["kind"],
                                    json.dumps(a["alpha_row"], sort_keys=True),
                                    a["refused"], " ; ".join(a["diff"])))
    return out


def gate_g5():
    a1, _ = run_batch()
    a2, wfin = run_batch()
    rows1, rows2 = _batch_rows(a1), _batch_rows(a2)
    d1, d2 = _digest(rows1), _digest(rows2)
    fin_ok = (struct.unpack_from("<I", wfin.bases[0], 0xBC)[0] == 7
              and struct.unpack_from("<I", wfin.bases[0], 0xC0)[0] == 4
              and wfin.tile(45, 7).elev == 6 and wfin.tile(45, 7).mask == 0x10800e
              and wfin.tile(16, 45).mask == 0x8000 and wfin.tile(18, 45).mask == 0x10
              and len(wfin.bases) == 19 and wfin.energy[3] == 15)
    applied = [a for a in a1 if a["refused"] is None]
    refused = [a for a in a1 if a["refused"] is not None]
    alpha_ok = all(_alpha_resolves(a["alpha_row"]) for a in a1)
    applied_diff = all(a["diff"] and all(s for s in a["diff"]) for a in applied)
    refused_diff = all(a["diff"] == [] and a["refused"] for a in refused)
    pins_ok = (len(a1) == len(BATCH_PINS)
               and all(a["kind"] == k and a["diff"] == d and a["refused"] == rf
                       for a, (k, d, rf) in zip(a1, BATCH_PINS)))
    rival = [{"kind": a["kind"], "alpha_row": a["alpha_row"], "refused": a["refused"],
              "diff": []} for a in a1]
    rd = _digest(_batch_rows(rival))
    rival_ok = (rd != d1 and all(a["diff"] == [] for a in rival)
                and _alpha_resolves(rival[0]["alpha_row"]))
    ok = (rows1 == rows2 and d1 == d2 == PIN_BATCH_DIGEST and alpha_ok and applied_diff
          and refused_diff and pins_ok and rival_ok and fin_ok
          and len(applied) == 10 and len(refused) == 2)
    out = ["    batch actions=%d applied=%d refused=%d alpha-row-resolves=%s applied-diff-"
           "nonempty=%s refused-empty-diff=%s pinned-diffs=%s final-world=%s rival-noop-digest "
           "%s != %s"
           % (len(a1), len(applied), len(refused), alpha_ok, applied_diff, refused_diff,
              pins_ok, fin_ok, rd, d1)]
    for i, a in enumerate(a1):
        ar = a["alpha_row"]
        if ar is None:
            names = "MISSING"
        else:
            names = "+".join("%s[%d]%s" % (x["table"], x["index"], x["name"])
                             for x in (ar if isinstance(ar, list) else [ar]))
        out.append("    %02d %-9s alpha=%s refused=%s diff=%s"
                   % (i, a["kind"], names, a["refused"], a["diff"]))
    out.append("    batch digest %s / %s pinned %s over %d action rows"
               % (d1, d2, PIN_BATCH_DIGEST, len(rows1)))
    out.append(_line(ok, "G5", "applied-order ledger: every applied action names its alpha row "
                    "(resolves in alpha.json) and has a pinned non-empty diff (%d applied, %d "
                    "refusals with reason + empty diff); twice-run rows+digest %s identical and "
                    "pinned; no-op rival empty-diff digest differs" % (len(applied), len(refused), d1)))
    return ok, out


HEAD = ["B72  orders batch 2 - construction/founding/crawler orders applied to map + base records"]
DECLARED = ("DECLARED UNMODELED: road-to/tube-to execution (0x1b/0x1c), crawler branch A tile-yield "
            "magnitude beyond recorded +1 / per-visit vs per-round folding, founder record tail is "
            "B10's zero-record model (save-loaded bases carry tails), cost base-distance and "
            "foreign-owner branch (inert for player 3, M38), faction trait bit 0x2000 measured only "
            "as /2, raise/lower 5x5/7x7 footprint + neighbour erosion, unit classes beyond "
            "type 0/1/2, AI order choice, full-turn counters from trace_m54g, RNG/seed")
GATES = (("G0", gate_g0), ("G1", gate_g1), ("G2", gate_g2), ("G3", gate_g3),
         ("G4", gate_g4), ("G5", gate_g5))


def measure():
    gates, all_rows = [], []
    for name, fn in GATES:
        ok, rows = fn()
        gates.append((name, ok))
        all_rows.extend(rows)
    return gates, all_rows


def main(argv=None):
    g1, rows1 = measure()
    d1 = _digest(rows1)
    g2, rows2 = measure()
    d2 = _digest(rows2)
    same = (g1 == g2 and rows1 == rows2 and d1 == d2)
    n_ok = sum(1 for _, o in g1 if o)
    n_all = len(GATES)
    pass_ok = same and n_ok == n_all
    out = list(HEAD) + rows1 + [
        "DIGEST %s" % d1,
        "PREVIOUS DIGEST %s" % d2,
        ("PASS B72: %d/%d gates  digest %s" if pass_ok else "FAIL B72: %d/%d gates  digest %s")
        % (n_ok if same else 0, n_all, d1),
        DECLARED,
    ]
    if not os.environ.get("B72_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "b72_orders2.txt"), "w") as fh:
            fh.write("\n".join(out) + "\n")
    print("\n".join(out))
    return 0 if pass_ok else 1


if __name__ == "__main__":
    import sys
    sys.exit(main(sys.argv[1:]))

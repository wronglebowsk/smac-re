"""sim.orders3 - rung B77 (slice P36): ORDERS BATCH 3 - road-to/tube-to execution
(0x1b/0x1c) and the crawler branch-A tile-yield magnitude + per-visit folding law
(BUILD_SPINE.md **B77**).

Accept: python3 -u -m sim.orders3 -> PASS B77: <n>/<n> gates  digest <hex16>
        writes evidence/b77_orders3.txt

Laws (each cited to alpha rows + ghidra_out/shard_012.c):
  * road-to/tube-to (alpha #ORDERS rows 7 'r' / 8 't'): issue gates Former class 9,
    land triad, land tile; 0x1c needs tech 18 Monopole Magnets (DAT_006939a8); then
    +17 = 0x1b|0x1c, +20 = base index (ORDERS.md section 4).  Execution FUN_004ce710:
    sea/nobase clears; on base tile -> clear + ROADTODONE/TUBETODONE; no road bit
    (mask&4==0) -> B47 Road ladder step (alpha #TERRAIN row 5); order 0x1c + road +
    no tube bit + Magnets -> B47 Mag Tube ladder step (row 6, remap 5->6, order kept);
    else one ring step toward the base, order cleared when none.
  * crawler branch A (FUN_004e8d60): sweep zeroes scratch[4] (0x8f0c6c..); crawler
    (type 5 plan 10) owner==base owner, bidx(+46)==cur base, order 3, yield-OK tile ->
    scratch[unit+38] += yield fn magnitude for slot 0 nutrient / 1 mineral / 2 energy
    (3 -> 0, clears 0x8f0cc8); bidx!=cur on the base tile -> +1 (branch B 0x4e8e82).
    Folding: 4e78e0 rebuilds bc/c0/c4/c8 before 4e92c0 (+0xbc += c6c), 4e93f0
    (+0xc0 += c70), 4eaa10 (+0xc4 += c74); two passes per visit rebuild before each
    add -> the crawler adds its yield ONCE PER VISIT, not per pass.

NO /proc, NO gdb, NO Wine, NO game-binary load.
"""
import hashlib
import json
import os
import struct

from . import orders2 as O2
from . import terrain as T
from . import units as U

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence")
ALPHA = os.path.join(ROOT, "data", "alpha.json")
SHARD12 = os.path.join(ROOT, "ghidra_out", "shard_012.c")
SHARD15 = os.path.join(ROOT, "ghidra_out", "shard_015.c")
SHARD11 = os.path.join(ROOT, "ghidra_out", "shard_011.c")

_ALPHA = json.load(open(ALPHA, encoding="utf-8"))


def _fields(sec):
    return [r["fields"] if isinstance(r, dict) else r for r in _ALPHA[sec]]


ORDERS = _fields("ORDERS")
TERRAIN = _fields("TERRAIN")
RESOURCEINFO = _fields("RESOURCEINFO")
TECH = _fields("TECHNOLOGY")

ROAD_TO, TUBE_TO = 0x1B, 0x1C
ROAD_MODE, TUBE_MODE = 5, 6
ROAD_BIT, TUBE_BIT, FUNGUS_MASK = 0x4, 0x8, 0x20
TECH_MAGNETS = "Magnets"
MAGNETS_ID = 18
CRAWLER_TYPE, CRAWLER_PLAN, CONVOY_BYTE = 5, 10, 3
SLOT_N, SLOT_M, SLOT_E = 0, 1, 2
WORK_PER_ROUND = 2      # B47: the executor applies +2 work per round (alpha work col sets the threshold)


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
    rows = {"#ORDERS": ORDERS, "#TERRAIN": TERRAIN, "#RESOURCEINFO": RESOURCEINFO}
    return {"table": table, "index": index, "name": rows[table][index][0]}


def _fn_body(src, addr):
    lines = src.splitlines()
    on, out = False, []
    for ln in lines:
        if ln.startswith("// ==== "):
            if on:
                return "\n".join(out)
            on = ("@ 0x%x " % addr) in ln
        if on:
            out.append(ln)
    return "\n".join(out)


# --- road-to / tube-to (FUN_004d8920 issue, FUN_004ce710 execution) ----------
def land_cat(tile):
    """*tile & 0xe0: the shard's land test is (byte0 & 0xe0) >= 0x60 (elev >= 3)."""
    return 0x60 if tile.elev >= 3 else 0x00


def tile_yield_ok(tile):
    """(tile.mask & 1) == 0 or (tile byte2 & 0xf) > 7 (not an owned base square)."""
    return (tile.mask & 1) == 0 or (tile.owner & 0xF) > 7


def route_issue(world, unit, kind, base_idx, base_rec=None):
    """FUN_004d8920 gates + FUN_004d6fb0 write: +17 = 0x1b|0x1c, +20 = base index."""
    res = {"kind": "route_issue", "unit": unit.get("cid"), "base": base_idx,
           "alpha_row": alpha_row("#ORDERS", 7 if kind == ROAD_TO else 8),
           "byte": kind, "target": base_idx, "refused": None}
    if kind not in (ROAD_TO, TUBE_TO):
        res["refused"] = "BADKIND"
        return None, res
    if unit.get("class_") != 9:
        res["refused"] = "NEEDTERRAFORMERS"
        return None, res
    # triad domain from the unit type record (0x92ae81[domain]); recorded types 0/1/2 are land
    if unit.get("domain", "land") != "land":
        res["refused"] = "NOTINTRIAD"
        return None, res
    if land_cat(world.tile(unit["x"], unit["y"])) < 0x60:
        res["refused"] = "NOTINOCEAN"
        return None, res
    if kind == TUBE_TO and TECH_MAGNETS not in world.techs:
        res["refused"] = "TUBETOTECH"
        return None, res
    unit["order"], unit["target"], unit["accum"] = kind, base_idx, 0
    return unit, res


def _dist(world, x, y, tx, ty):
    dx = abs(x - tx)
    dx = min(dx, world.width - dx)
    return dx + abs(y - ty)


def next_dir(world, x, y, tx, ty):
    """Greedy 8-dir ring step toward (tx,ty); None when no step shortens the distance."""
    cur = _dist(world, x, y, tx, ty)
    best = None
    for d in range(8):
        nx = U.wrap_x(x + U.DIR_DX[d], world.width)
        ny = y + U.DIR_DY[d]
        if not U.y_in_bounds(ny, world.height):
            continue
        dd = _dist(world, nx, ny, tx, ty)
        if dd < cur and (best is None or dd < best[0]):
            best = (dd, d)
    return None if best is None else best[1]


def _terraform_step(world, unit, mode, work=None):
    work = WORK_PER_ROUND if work is None else work
    tile = world.tile(unit["x"], unit["y"])
    eff = T.remap_exec(mode, tile, tuple(world.techs))
    na, done, t2 = T.step(unit.get("accum", 0), eff, tile, work)
    if done:
        world.set_tile(unit["x"], unit["y"], t2)
        unit["accum"] = 0
    else:
        unit["accum"] = na
    return {"action": "terraform", "mode": mode, "mode_exec": eff, "done": done,
            "accum": unit["accum"], "mask": [tile.mask, world.tile(unit["x"], unit["y"]).mask]}


def route_round(world, unit, tech_a=False, tech_b=False):
    """One round of FUN_004ce710; returns the action event."""
    order, b = unit.get("order"), unit.get("target", -1)
    if order not in (ROAD_TO, TUBE_TO):
        return {"action": "noop"}
    x, y = unit["x"], unit["y"]
    tile = world.tile(x, y)
    if tile.sea or b is None or b < 0 or b >= len(world.bases):
        unit["order"] = 0
        return {"action": "clear", "reason": "seabase"}
    rec = world.bases[b]
    bx, by = struct.unpack_from("<HH", rec, 0)
    if (x, y) == (bx, by):
        unit["order"] = 0
        return {"action": "done", "msg": "ROADTODONE" if order == ROAD_TO else "TUBETODONE"}
    fung = bool(tile.mask & FUNGUS_MASK) and tile.elev >= 2
    yok = tile_yield_ok(tile)
    if fung and yok and (not tech_a) and tech_b:
        ev = _terraform_step(world, unit, 10)
        ev.update({"action": "remove_fungus", "order_kept": order})
        return ev
    if (not fung or tech_a) and yok:
        if not (tile.mask & ROAD_BIT):
            ev = _terraform_step(world, unit, ROAD_MODE)
            ev["order_kept"] = order
            return ev
        if order == TUBE_TO and not (tile.mask & TUBE_BIT) and TECH_MAGNETS in world.techs:
            ev = _terraform_step(world, unit, ROAD_MODE)     # executor remap 5 -> 6
            unit["order"] = TUBE_TO
            ev["order_kept"] = TUBE_TO
            return ev
    d = next_dir(world, x, y, bx, by)
    if d is None:
        unit["order"] = 0
        return {"action": "stop", "reason": "nostep"}
    unit["x"] = U.wrap_x(x + U.DIR_DX[d], world.width)
    unit["y"] = y + U.DIR_DY[d]
    unit["spent"] = unit.get("spent", 0) + U.STEP_MP
    return {"action": "move", "dir": d, "to": [unit["x"], unit["y"]]}


# --- supply crawler branch-A magnitude + per-visit folding (FUN_004e8d60) ----
def crawler_yield(tile, slot, special=0):
    """Yield-function magnitude for the unit+38 slot: 0 nutrient, 1 mineral, 2 energy."""
    if slot == SLOT_N:
        return T.nutrient_y(tile, special=special, base=None)[0]
    if slot == SLOT_M:
        return T.mineral_y(tile, special=special, base=None)[0]
    if slot == SLOT_E:
        return T.energy_y(tile, special=special, base=None)[0]
    return 0


def crawler_row(world, base_idx):
    """One FUN_004e8d60 sweep for the visit to base base_idx -> scratch[4]."""
    scratch = [0, 0, 0, 0]
    rec = world.bases[base_idx]
    bx, by = struct.unpack_from("<HH", rec, 0)
    owner = rec[4] & 0xF
    for u in world.units:
        if u.get("owner") != owner:
            continue
        if u.get("type") != CRAWLER_TYPE or u.get("plan") != CRAWLER_PLAN:
            continue
        slot = u.get("b38", 0) & 3
        bidx = u.get("bidx", -1)
        if bidx == base_idx:
            if u.get("order") == CONVOY_BYTE and tile_yield_ok(world.tile(u["x"], u["y"])):
                if slot == 3:
                    u["flag_cc8_cleared"] = True
                scratch[slot] += crawler_yield(world.tile(u["x"], u["y"]), slot)
        elif (u["x"], u["y"]) == (bx, by) and u.get("order") == CONVOY_BYTE and bidx >= 0:
            scratch[slot] += 1
    return scratch


def fold_visit(world, base_idx, rebuilt, passes=1):
    """FUN_004f5a70 visit: each pass = sweep -> 4e78e0 rebuild -> 4e92c0/4e93f0/4eaa10.

    Returns (final (bc,c0,c4), per-pass shots).  Rebuilt baseline supplied (4e78e0's
    production-vector item scan is declared UNMODELED); the adds are the recorded
    ungated stores.
    """
    bc, c0, c4 = rebuilt
    shots = []
    for _ in range(passes):
        scratch = crawler_row(world, base_idx)
        bc, c0, c4 = rebuilt
        bc += scratch[0]
        c0 += scratch[1]
        c4 += scratch[2]
        shots.append([bc, c0, c4])
    return (bc, c0, c4), shots


# --- gates -------------------------------------------------------------------
PIN_SHA = {"data/alpha.json": "bac04f33eb692085",
           "evidence/m53m_watch.log": "24533b57d5d3f70e",
           "evidence/m53n_watch.log": "339b32ac07dc1729",
           "evidence/b47_terrain.txt": "b312c924182f347c"}
PINS = dict(PIN_SHA)
PINS_G3 = ("ocean|1|0|0", "forest|1|2|1", "monolith|2|2|2", "borehole|0|6|6",
           "impsea|1|1|0", "plain|0|1|0", "baseowned|0|0|0")
PIN_G3_DIGEST = "d1b9719fe45ad4eb"
PIN_BATCH = "d4e51cc09cb27291"


def gate_g0():
    tc = {"mag": TECH[MAGNETS_ID][0] == "Monopole Magnets",
          "ri0": [int(x) for x in RESOURCEINFO[0][1:4]] == [1, 0, 0] if RESOURCEINFO[0][1:4] !=
          ["*", "*", "*"] else False}
    ord_ok = (len(ORDERS) == 9 and ORDERS[7][0] == "Road to" and ORDERS[7][1] == "r"
              and ORDERS[8][0] == "Tube to" and ORDERS[8][1] == "t")
    terr_ok = (TERRAIN[5][0] == "Road" and TERRAIN[5][4] == "1"
               and TERRAIN[6][0] == "Mag Tube" and TERRAIN[6][4] == "3"
               and TERRAIN[6][1] == "Magnets")
    src12 = open(SHARD12, encoding="utf-8", errors="replace").read()
    src15 = open(SHARD15, encoding="utf-8", errors="replace").read()
    b_exec = _fn_body(src12, 0x4ce710)
    b_issue = _fn_body(src12, 0x4d8920)
    b_sweep = _fn_body(src12, 0x4e8d60)
    b_rate = _fn_body(src12, 0x4e92c0)
    b_c0 = _fn_body(src12, 0x4e93f0)
    b_c4 = _fn_body(src12, 0x4eaa10)
    anchors = {
        "fn exec 0x4ce710 size 1253": "FUN_004ce710 @ 0x4ce710 size=1253" in src12,
        "ROADTODONE": "s_ROADTODONE_0068bc20" in b_exec,
        "TUBETODONE": "s_TUBETODONE_0068bc2c" in b_exec,
        "order 0x1b/0x1c drawer": "(&DAT_00933289)[param_2 * 0x34] == '\\x1b') || ((&DAT_00933289)[param_2 * 0x34] == '\\x1c')" in
                              _fn_body(open(SHARD11, encoding="utf-8", errors="replace").read(), 0x4bd3d0),
        "tile land cat": "(0x3f < bVar4)" in b_exec,
        "road no-road mode 5": "FUN_004cce50(param_1,5,1);" in b_exec,
        "tube remap set 0x1c": "(&DAT_00933289)[param_1 * 0x34] = 0x1c;" in b_exec,
        "fungus mode 10": "FUN_004cce50(param_1,10,1);" in b_exec,
        "walk call": "FUN_0058b1b0(iVar10,iVar9,(int)(short)(&DAT_0095da10)[iVar6 * 0x98]" in b_exec,
        "fn issue 0x4d8920 size 268": "FUN_004d8920 @ 0x4d8920 size=268" in src12,
        "NEEDTERRAFORMERS": "s_NEEDTERRAFORMERS_0068c698" in b_issue,
        "NOTINTRIAD": "s_NOTINTRIAD_0068c6ac" in b_issue,
        "NOTINOCEAN": "s_NOTINOCEAN_0068c6b8" in b_issue,
        "magtube tech": "FUN_005a6cd0(DAT_006939a8" in b_issue,
        "fn sweep 0x4e8d60 size 1331": "FUN_004e8d60 @ 0x4e8d60 size=1331" in src12,
        "scratch zero": "DAT_008f0c6c = 0;" in b_sweep and "DAT_008f0c70 = 0;" in b_sweep,
        "branchA yields": "FUN_004e6960(uVar8,0xffffffff,iVar7,iVar6,0)" in b_sweep
                          and "FUN_004e6d40(uVar8,0xffffffff,iVar7,iVar6,0)" in b_sweep
                          and "FUN_004e7070(uVar8,0xffffffff,iVar7,iVar6,0)" in b_sweep,
        "slot3 zero+cc8": "DAT_008f0cc8 = 0;" in b_sweep,
        "branchA add": "(&DAT_008f0c6c)[*pbVar9] = (&DAT_008f0c6c)[*pbVar9] + iVar4;" in b_sweep,
        "branchB +1": "(&DAT_008f0c6c)[*pbVar9] = (&DAT_008f0c6c)[*pbVar9] + 1;" in b_sweep,
        "fold bc": "*(int *)(DAT_008f0d60 + 0xbc) = *(int *)(DAT_008f0d60 + 0xbc) + DAT_008f0c6c;" in b_rate,
        "fold c0": "*(int *)(DAT_008f0d60 + 0xc0) = *(int *)(DAT_008f0d60 + 0xc0) + DAT_008f0c70;" in b_c0,
        "fold c4": "*(int *)(DAT_008f0d60 + 0xc4) = *(int *)(DAT_008f0d60 + 0xc4) + DAT_008f0c74;" in b_c4,
        "fn techcheck 0x5a6cd0": "FUN_005a6cd0 @ 0x5a6cd0 size=105" in src15,
    }
    m53m = open(os.path.join(ROOT, "evidence/m53m_watch.log"), encoding="latin-1").read()
    m53n = open(os.path.join(ROOT, "evidence/m53n_watch.log"), encoding="latin-1").read()
    m53m_ok = (m53m.count("new=1 eip=0x4e8f3c") == 10 and m53m.count("new=1 eip=0x4e8e89") == 10
               and m53m.count("new=0 eip=0x4e8d79") == 9 and m53m.count("new=0 eip=0x4e8d80") == 9)
    m53n_ok = all(s in m53n for s in (
        "VISIT n=905 idx=70", "SWEEPIN n=907 cur=70 d64=0 c6c0pre=0 c70pre=0",
        "BCCHG n=908 new=0 eip=0x4e79a8 cur=70 d64=0 c6c0=1 c70=0",
        "BCCHG n=922 new=11 eip=0x4e7c19 cur=70 d64=0 c6c0=1 c70=0",
        "RATEIN n=924 cur=70 d64=0 c6c0=1 bc=11 ret=0x4f5ad2",
        "BCADD n=925 cur=70 d64=0 c6c0=1 bc_old=11",
        "BCCHG n=926 new=12 eip=0x4e934a cur=70 d64=0 c6c0=1 c70=0",
        "SWEEPIN n=927 cur=70 d64=1 c6c0pre=1 c70pre=0",
        "RATEIN n=944 cur=70 d64=1 c6c0=1 bc=11 ret=0x4f5b46",
        "BCADD n=945 cur=70 d64=1 c6c0=1 bc_old=11",
        "BCCHG n=946 new=12 eip=0x4e934a cur=70 d64=1 c6c0=1 c70=0"))
    shas = {k: sha16(k) for k in PINS}
    sha_ok = shas == PIN_SHA
    ok = (tc["mag"] and tc["ri0"] and ord_ok and terr_ok and all(anchors.values())
          and m53m_ok and m53n_ok and sha_ok and len(anchors) == 24)
    rows = [
        "    alpha #ORDERS[7]=%s(%s) [8]=%s(%s) %s; #TERRAIN[5] Road work %s, [6] Mag Tube work %s tech %s %s; TECHNOLOGY[18]=%s %s; #RESOURCEINFO[0] %s %s"
        % (ORDERS[7][0], ORDERS[7][1], ORDERS[8][0], ORDERS[8][1], ord_ok, TERRAIN[5][4],
           TERRAIN[6][4], TERRAIN[6][1], terr_ok, TECH[MAGNETS_ID][0], tc["mag"],
           RESOURCEINFO[0][1:4], tc["ri0"]),
        "    shard anchors %d/24: %s" % (sum(1 for v in anchors.values() if v),
                                        " ".join(k for k, v in anchors.items() if not v) or "all"),
        "    recorded m53m branchA %d x10 branchB %d x10 zero-pair %d/%d %s; m53n visit70 pass1 (c6c0=1 rebuild 0->11 BCADD 11 -> 12 4e934a) + pass2 (11->12) %s; input sha16 pins all=%s (%d files) computed %s"
        % (m53m.count("new=1 eip=0x4e8f3c"), m53m.count("new=1 eip=0x4e8e89"),
           m53m.count("new=0 eip=0x4e8d79"), m53m.count("new=0 eip=0x4e8d80"), m53m_ok, m53n_ok,
           sha_ok, len(PINS), " ".join("%s=%s" % (os.path.basename(k), v) for k, v in sorted(shas.items()))),
        _line(ok, "G0", "alpha rows + tech id 18 + RESOURCEINFO ocean; 24 shard anchors of the issuer/executor/sweep/fold clauses; recorded m53m/m53n literal counts; sha16 pins"),
    ]
    return ok, rows


def _route_world(techs=(), basexy=(6, 12), tile_xy=(4, 12), tile=None):
    w = O2.World(64, 64, energy={3: 50}, techs=set(techs))
    rec = bytearray(O2.FOUND_REC_LEN)
    struct.pack_into("<HH", rec, 0, basexy[0], basexy[1])
    rec[4] = rec[5] = 3
    w.bases.append(rec)
    w.set_tile(tile_xy[0], tile_xy[1],
               tile if tile is not None else T.Tile(elev=4, class5=1, mask=0))
    return w


def _former(cid=400, x=4, y=12, **kw):
    u = {"cid": cid, "owner": 3, "x": x, "y": y, "type": 1, "class_": 9, "plan": 9,
         "order": 0, "domain": "land", "accum": 0, "target": -1}
    u.update(kw)
    return u


def gate_g1():
    w = _route_world()
    u = _former()
    o, r = route_issue(w, u, ROAD_TO, 0)
    iss_ok = (o is not None and r["refused"] is None and r["byte"] == 0x1B
              and r["target"] == 0 and u["order"] == 0x1B and u["target"] == 0
              and r["alpha_row"] == alpha_row("#ORDERS", 7))
    evs = []
    for _ in range(4):
        ev = route_round(w, u)
        evs.append(ev)
        ev["order_after"] = u["order"]
    r1 = evs[0]["action"] == "terraform" and evs[0]["mode"] == 5 and not evs[0]["done"] \
        and evs[0]["accum"] == 2 and evs[0]["order_after"] == 0x1B
    r2 = evs[1]["action"] == "terraform" and evs[1]["done"] and evs[1]["mask"] == [0, 0x4] \
        and evs[1]["order_after"] == 0x1B
    r3 = evs[2]["action"] == "move" and evs[2]["dir"] == 1 and evs[2]["to"] == [6, 12]
    r4 = evs[3]["action"] == "done" and evs[3]["msg"] == "ROADTODONE" and u["order"] == 0
    road_ok = iss_ok and r1 and r2 and r3 and r4 and w.tile(4, 12).mask == 0x4
    rows = [
        "    road-to (4,12)->base(6,12): issue byte 0x%x target %d refused %s alpha %s %s; "
        "r1 %s %s; r2 %s %s; r3 %s %s; r4 %s %s; tile(4,12) mask 0x%x"
        % (r["byte"], r["target"], r["refused"], r["alpha_row"], iss_ok,
           evs[0]["action"], evs[0], evs[1]["action"], evs[1]["mask"],
           evs[2]["action"], evs[2].get("to"), evs[3]["action"], evs[3].get("msg"), w.tile(4, 12).mask),
    ]
    # sea tile -> clear
    ws = _route_world(tile=T.Tile(elev=1, class5=0, mask=0))
    us = _former(cid=410)
    o, rs = route_issue(ws, us, ROAD_TO, 0)
    sea_issue = rs["refused"] == "NOTINOCEAN" and us["order"] == 0
    us.update({"order": ROAD_TO, "target": 0})
    evs2 = route_round(ws, us)
    sea_ok = sea_issue and evs2["action"] == "clear" and us["order"] == 0
    # issue gates leave the unit untouched
    wg = _route_world()
    u1 = _former(cid=411); u1["class_"] = 3
    o1b, r1b = route_issue(wg, u1, ROAD_TO, 0)
    u2 = _former(cid=412); u2["domain"] = "sea"; o2, r2g = route_issue(wg, u2, ROAD_TO, 0)
    gate_ok = (r1b["refused"] == "NEEDTERRAFORMERS" and r2g["refused"] == "NOTINTRIAD"
               and u1["order"] == 0 and u2["order"] == 0 and not o2)
    # owned tile (mask&1, owner<=7) is not yield-OK -> walks instead of roading
    wo = _route_world(tile=T.Tile(elev=4, class5=1, mask=1, owner=2))
    uo = _former(cid=413)
    o, _ = route_issue(wo, uo, ROAD_TO, 0)
    evo = route_round(wo, uo)
    own_ok = (evo["action"] == "move" and evo["to"] == [6, 12]
              and wo.tile(4, 12).mask == 1 and uo["order"] == 0x1B)
    # fungus pre-branch: fungus tile, lacks tech_a, has tech_b -> mode 10 Remove Fungus, order kept
    def fcase(ta, tb):
        wf = _route_world(tile=T.Tile(elev=4, class5=1, mask=0x20))
        uf = _former(cid=414)
        route_issue(wf, uf, ROAD_TO, 0)
        return route_round(wf, uf, tech_a=ta, tech_b=tb), uf

    eva, ufa = fcase(False, True)
    evb, ufb = fcase(True, True)
    evc, ufc = fcase(False, False)
    fung_ok = (eva.get("action") == "remove_fungus" and eva.get("mode") == 10
               and eva.get("done") is False and eva.get("accum") == 2 and ufa["order"] == 0x1B
               and evb.get("action") == "terraform" and evb.get("mode") == 5
               and evb.get("mode_exec") == 5
               and evc.get("action") == "move" and ufc["order"] == 0x1B)
    ok = road_ok and sea_ok and gate_ok and own_ok and fung_ok
    rows.append("    sea: issue refused %s order %d; forced sea round %s order %d %s; "
                "gates Scout class %s, sea domain %s order 0 both %s; owned tile (mask 1 owner 2) "
                "round %s to %s mask 0x%x order 0x%x %s"
                % (rs["refused"], 0 if sea_issue else 9, evs2["action"] if sea_ok else "?", us["order"],
                   sea_ok, r1b["refused"], r2g["refused"], gate_ok, evo["action"], evo.get("to"),
                   wo.tile(4, 12).mask if own_ok else -1, uo["order"] if own_ok else -1, own_ok))
    rows.append("    fungus tile (elev4 mask 0x20): lacks tech_a + has tech_b -> %s mode %s accum %s order 0x%x; tech_a -> %s mode %s->%s; no tech_b -> %s; all %s"
                % (eva.get("action"), eva.get("mode"), eva.get("accum"), ufa["order"],
                   evb.get("action"), evb.get("mode"), evb.get("mode_exec"), evc.get("action"), fung_ok))
    rows.append(_line(ok, "G1", "road-to execution FUN_004ce710: 2 Road ladder rounds (alpha #TERRAIN row 5, work 1 -> thr 4, +2/round, mask 0->0x4) with the order byte kept, one ring step, arrival clears with ROADTODONE; sea clears; issue gates NEEDTERRAFORMERS/NOTINTRIAD/NOTINOCEAN; owned tile walks; fungus pre-branch: lacks tech_a + has tech_b -> mode 10 Remove Fungus, tech_a -> Road, else walks"))
    return ok, rows


def gate_g2():
    w0 = _route_world(tile=T.Tile(elev=4, class5=1, mask=0x4))
    u0 = _former(cid=420)
    o0, r0 = route_issue(w0, u0, TUBE_TO, 0)
    ref_ok = (o0 is None and r0["refused"] == "TUBETOTECH" and u0["order"] == 0)
    w = _route_world(techs=("Magnets",), tile=T.Tile(elev=4, class5=1, mask=0x4))
    u = _former(cid=421)
    o, r = route_issue(w, u, TUBE_TO, 0)
    iss_ok = (o is not None and r["refused"] is None and r["byte"] == 0x1C
              and u["order"] == 0x1C and r["alpha_row"] == alpha_row("#ORDERS", 8))
    evs = []
    for _ in range(6):
        ev = route_round(w, u)
        evs.append(ev)
        ev["order_after"] = u["order"]
    t1 = (evs[0].get("action") == "terraform" and evs[0].get("mode") == 5
          and evs[0].get("mode_exec") == 6 and not evs[0].get("done")
          and evs[0].get("accum") == 2 and evs[0].get("order_after") == 0x1C)
    t4 = (evs[3].get("done") and evs[3].get("mask") == [0x4, 0xC]
          and evs[3].get("order_after") == 0x1C)
    t5 = evs[4].get("action") == "move" and evs[4].get("to") == [6, 12]
    t6 = evs[5].get("action") == "done" and evs[5].get("msg") == "TUBETODONE" and u["order"] == 0
    tube_ok = iss_ok and t1 and t4 and t5 and t6
    # tube-to on a roadless tile: builds Road first (mode 5, no remap), then the tube
    wr = _route_world(techs=("Magnets",), tile=T.Tile(elev=4, class5=1, mask=0))
    ur = _former(cid=422)
    route_issue(wr, ur, TUBE_TO, 0)
    seq = []
    for _ in range(7):
        ev = route_round(wr, ur)
        seq.append((ev["action"], ev.get("mode_exec"), ev.get("done"), tuple(ev.get("mask", ())),
                    ur["order"]))
    chain_ok = (seq[0][:3] == ("terraform", 5, False) and seq[1][:4] == ("terraform", 5, True, (0, 4))
                and seq[2][:2] == ("terraform", 6) and seq[5][:4] == ("terraform", 6, True, (4, 0xC))
                and ur["order"] == 0x1C and seq[6][0] == "move" and ur["x"] == 6)
    # order 0x1c forced on a roaded tile without Magnets: no tube block -> walks
    wn = _route_world(tile=T.Tile(elev=4, class5=1, mask=0x4))
    un = _former(cid=423, order=TUBE_TO, target=0)
    evn = route_round(wn, un)
    nm_ok = (evn["action"] == "move" and evn["to"] == [6, 12] and un["order"] == 0x1C
             and wn.tile(4, 12).mask == 0x4)
    ok = ref_ok and tube_ok and chain_ok and nm_ok
    rows = [
        "    tube issue w/o Magnets refused %s order %d %s; with Magnets byte 0x%x alpha %s %s; "
        "roaded tile (mask 0x4) r1 %s mode 5->%s accum %s; r4 done mask %s order 0x%x; r5 %s %s; "
        "r6 %s %s"
        % (r0["refused"], u0["order"], ref_ok, r["byte"], r["alpha_row"], iss_ok,
           evs[0].get("action"), evs[0].get("mode_exec"), evs[0].get("accum"), evs[3].get("mask"),
           evs[3].get("order_after"), evs[4].get("action"), evs[4].get("to"),
           evs[5].get("action"), evs[5].get("msg")),
        "    roadless tile 0x1c chain: r1 %s r2 done mask %s r3 %s r6 done mask %s final order 0x%x r7 %s x=%d %s; "
        "roaded w/o Magnets r1 %s to %s order 0x%x mask 0x%x %s"
        % (seq[0][:3], seq[1][3], seq[2][:2], seq[5][3], ur["order"], seq[6][0], ur["x"], chain_ok,
           evn["action"], evn.get("to"), un["order"], wn.tile(4, 12).mask, nm_ok),
        _line(ok, "G2", "tube-to: issuer needs tech 18 Monopole Magnets (silent without); on a roaded tile the executor remaps mode 5->6 (alpha #TERRAIN row 6, work 3, thr 8, 4 rounds, mask 0x4->0xc, order kept 0x1c), then walks and clears TUBETODONE; roadless tile builds Road then tube; forced 0x1c without Magnets walks"),
    ]
    return ok, rows


G3_TILES = (
    ("ocean", T.Tile(elev=1, class5=0, mask=0), (1, 0, 0)),
    ("forest", T.Tile(elev=4, class5=1, mask=0x200000), (1, 2, 1)),
    ("monolith", T.Tile(elev=4, class5=1, mask=0x2000), (2, 2, 2)),
    ("borehole", T.Tile(elev=4, class5=1, mask=0x1000000), (0, 6, 6)),
    ("impsea", T.Tile(elev=2, class5=0, mask=0x10), (1, 1, 0)),
    ("plain", T.Tile(elev=4, class5=1, mask=0), (0, 1, 0)),
    ("baseowned", T.Tile(elev=4, class5=1, mask=1, owner=3), (0, 0, 0)),
)


def _crawl_world(tile, basexy=(6, 12), tile_xy=(10, 20)):
    w = O2.World(64, 64, energy={3: 50}, techs=())
    rec = bytearray(O2.FOUND_REC_LEN)
    struct.pack_into("<HH", rec, 0, basexy[0], basexy[1])
    rec[4] = rec[5] = 3
    w.bases.append(rec)
    w.set_tile(tile_xy[0], tile_xy[1], tile)
    return w


def _crawler(cid=500, x=10, y=20, slot=0, bidx=0, order=3, typ=5, plan=10, owner=3):
    return {"cid": cid, "owner": owner, "x": x, "y": y, "type": typ, "plan": plan,
            "order": order, "bidx": bidx, "b38": slot}


def gate_g3():
    rows, oks = [], []
    tbl = []
    for name, tile, want in G3_TILES:
        yok = tile_yield_ok(tile)
        vals = []
        for slot in range(3):
            w = _crawl_world(tile)
            w.units.append(_crawler(cid=500 + slot, slot=slot))
            sc = crawler_row(w, 0)
            vals.append(sc[slot])
            exp = T.yields(tile)[slot] if yok else 0
            oks.append(sc[slot] == exp == want[slot] and sum(sc) == sc[slot])
        w3 = _crawl_world(tile)
        uc = _crawler(cid=510, slot=3)
        w3.units.append(uc)
        sc3 = crawler_row(w3, 0)
        oks.append(sc3 == [0, 0, 0, 0] and (uc.get("flag_cc8_cleared") is True if yok
                                            else uc.get("flag_cc8_cleared") is None))
        tbl.append("%s|%d|%d|%d" % (name, vals[0], vals[1], vals[2]))
    d = _digest(tbl)
    tbl_ok = (d == PIN_G3_DIGEST and all(r in tbl for r in PINS_G3))
    # negatives: order 0, plan 9, type 2, foreign owner, bidx -1 off base
    negs = (("order0", dict(order=0)), ("plan9", dict(plan=9)), ("type2", dict(typ=2)),
            ("owner2", dict(owner=2)), ("bidx-1", dict(bidx=-1, x=30, y=30)))
    neg_oks = []
    for nm, kw in negs:
        wn = _crawl_world(T.Tile(elev=4, class5=1, mask=0x200000))
        wn.units.append(_crawler(cid=520, **kw))
        neg_oks.append(crawler_row(wn, 0) == [0, 0, 0, 0])
    # branch B: home base 1, unit standing on base 0's tile, slot 1 -> +1
    wb = _crawl_world(T.Tile(elev=4, class5=1, mask=0))
    wb.units.append(_crawler(cid=530, x=6, y=12, slot=1, bidx=1, order=3))
    scb = crawler_row(wb, 0)
    wb2 = _crawl_world(T.Tile(elev=4, class5=1, mask=0))
    wb2.units.append(_crawler(cid=531, x=6, y=12, slot=1, bidx=-1, order=3))
    scb2 = crawler_row(wb2, 0)
    b_ok = (scb == [0, 1, 0, 0] and scb2 == [0, 0, 0, 0])
    ok = all(oks) and tbl_ok and all(neg_oks) and b_ok
    rows = [
        "    branch-A magnitude table (slot0 nutrient/slot1 mineral/slot2 energy): %s; digest %s == pinned %s; "
        "all match sim.terrain yields and pins %s; slot3 -> 0 + cc8 cleared %s" % (
            " ; ".join(tbl), d, PIN_G3_DIGEST, tbl_ok, all(oks)),
        "    negatives (order0, plan9, type2, foreign owner, bidx -1 off base) all scratch 0 %s; "
        "branch B on-base bidx=1 slot1 -> %s %s; bidx=-1 on-base -> %s %s"
        % (all(neg_oks), scb, scb == [0, 1, 0, 0], scb2, scb2 == [0, 0, 0, 0]),
        _line(ok, "G3", "crawler branch-A magnitude = B47 yield fn for unit+38 slot (0 nutrient/1 mineral/2 energy, 3 -> 0) on a yield-OK tile; alpha #RESOURCEINFO rows; predicate negatives leave scratch 0; branch B on base tile gives +1"),
    ]
    return ok, rows


def gate_g4():
    w = _crawl_world(T.Tile(elev=1, class5=0, mask=0))          # ocean nutrient 1
    w.units.append(_crawler(cid=540, slot=0))
    fin1, sh1 = fold_visit(w, 0, (11, 7, 4), passes=1)
    fin2, sh2 = fold_visit(w, 0, (11, 7, 4), passes=2)
    one_ok = fin1 == (12, 7, 4) and sh1 == [[12, 7, 4]]
    pervisit_ok = fin2 == (12, 7, 4) and sh2 == [[12, 7, 4], [12, 7, 4]]
    perpass_val = 11 + 2 * 1
    disc_ok = perpass_val == 13 and fin2[0] != perpass_val
    we = _crawl_world(T.Tile(elev=4, class5=1, mask=0x200000))   # forest energy 1
    we.units.append(_crawler(cid=541, slot=2))
    fine, _ = fold_visit(we, 0, (11, 7, 4), passes=2)
    e_ok = fine == (11, 7, 5)
    wb = _crawl_world(T.Tile(elev=4, class5=1, mask=0))
    wb.units.append(_crawler(cid=542, x=6, y=12, slot=1, bidx=1))
    finb, _ = fold_visit(wb, 0, (11, 7, 4), passes=2)
    b_ok = finb == (11, 8, 4)
    # two crawlers in one visit (branch A ocean nutrient 1 + branch B +1) -> scratch 2, folded once
    wm = _crawl_world(T.Tile(elev=1, class5=0, mask=0))
    wm.units.append(_crawler(cid=543, slot=0))
    wm.units.append(_crawler(cid=544, x=6, y=12, slot=0, bidx=1))
    finm, shm = fold_visit(wm, 0, (11, 7, 4), passes=2)
    m_ok = finm == (13, 7, 4) and shm == [[13, 7, 4], [13, 7, 4]] and crawler_row(wm, 0) == [2, 0, 0, 0]
    ok = one_ok and pervisit_ok and disc_ok and e_ok and b_ok and m_ok
    rows = [
        "    rebuilt (11,7,4) + ocean crawler slot0 (nutrient 1): 1 pass -> %s shots %s %s; 2 passes -> %s shots %s %s; "
        "per-pass accumulation would be 11+2*1=%d != %d %s"
        % (fin1, sh1, one_ok, fin2, sh2, pervisit_ok, perpass_val, fin2[0], disc_ok),
        "    forest slot2 energy 1: 2 passes -> %s (c4 4->5 via 4eaa10) %s; branch-B c0 slot1 2 passes -> %s (c0 7->8 as recorded) %s; "
        "two crawlers (branchA 1 + branchB 1 -> scratch [2,0,0]) 2 passes -> %s shots %s %s"
        % (fine, e_ok, finb, b_ok, finm, shm, m_ok),
        _line(ok, "G4", "per-visit folding: 4e78e0 rebuilds bc/c0/c4 before 4e92c0/4e93f0/4eaa10 add scratch; two passes (d64 0->1) rebuild each time so the crawler yields +1 ONCE per visit (11->12), not per pass (would be 13); +0xc4 energy folds via 4eaa10; c0 7->8 branch-B case matches the recorded base70 values"),
    ]
    return ok, rows


def _batch_rows():
    rows = []
    w = _route_world()
    u = _former()
    o, r = route_issue(w, u, ROAD_TO, 0)
    rows.append("road-issue|refused %s|byte 0x%x|target %d" % (r["refused"], r["byte"], r["target"]))
    for i in range(4):
        ev = route_round(w, u)
        rows.append("road-r%d|%s|order 0x%x|xy %d,%d" % (i, json.dumps(ev, sort_keys=True),
                                                        u["order"], u["x"], u["y"]))
    rows.append("road-final|mask 0x%x|order %d" % (w.tile(4, 12).mask, u["order"]))
    w2 = _route_world(techs=("Magnets",), tile=T.Tile(elev=4, class5=1, mask=0x4))
    u2 = _former(cid=401)
    o, r = route_issue(w2, u2, TUBE_TO, 0)
    rows.append("tube-issue|refused %s|byte 0x%x|target %d" % (r["refused"], r["byte"], r["target"]))
    for i in range(6):
        ev = route_round(w2, u2)
        rows.append("tube-r%d|%s|order 0x%x|xy %d,%d" % (i, json.dumps(ev, sort_keys=True),
                                                        u2["order"], u2["x"], u2["y"]))
    rows.append("tube-final|mask 0x%x|order %d" % (w2.tile(4, 12).mask, u2["order"]))
    w3 = _route_world()
    u3 = _former(cid=402)
    o, r = route_issue(w3, u3, TUBE_TO, 0)
    rows.append("tube-refused|%s|order %d" % (r["refused"], u3["order"]))
    wc = _crawl_world(T.Tile(elev=1, class5=0, mask=0))
    wc.units.append(_crawler(cid=500, slot=0))
    fin, shots = fold_visit(wc, 0, (11, 7, 4), passes=2)
    rows.append("crawler-visit|final %s|shots %s" % (fin, shots))
    wb = _crawl_world(T.Tile(elev=4, class5=1, mask=0))
    wb.units.append(_crawler(cid=501, x=6, y=12, slot=1, bidx=1))
    finb, _ = fold_visit(wb, 0, (11, 7, 4), passes=1)
    rows.append("crawler-branchB|final %s" % (finb,))
    return rows


def gate_g5():
    r1, r2 = _batch_rows(), _batch_rows()
    d1, d2 = _digest(r1), _digest(r2)
    rival = [r.split("|")[0] for r in r1]
    rd = _digest(rival)
    ok = (r1 == r2 and d1 == d2 == PIN_BATCH and rd != d1 and len(r1) == 17
          and any("ROADTODONE" in r for r in r1) and any("TUBETODONE" in r for r in r1)
          and any("final (12, 7, 4)" in r for r in r1) and any("(11, 8, 4)" in r for r in r1))
    rows = ["    batch rows %d (road-to 4 rounds + issue, tube-to 6 + issue, refuse, crawler 2-pass visit, branch-B); "
            "digest %s / %s pinned %s; rival kind-only digest %s differs %s"
            % (len(r1), d1, d2, PIN_BATCH, rd, rd != d1)]
    for r in r1:
        rows.append("      " + r)
    rows.append(_line(ok, "G5", "applied-order batch: route-to + tube-to rounds, the silent 0x1c refusal, a 2-pass crawler visit and a branch-B fold; run twice identical rows + digest pinned; kind-only rival differs"))
    return ok, rows


HEAD = ["B77  orders batch 3 - road-to/tube-to execution (0x1b/0x1c) + crawler branch-A tile-yield magnitude and per-visit folding"]
DECLARED = ("DECLARED UNMODELED: fungus-branch tech ids 0x92a2bc / 0x693a28 (booleans); FUN_0058b1b0 pathfinder "
            "reduced to the greedy 8-dir ring step (one step/round, no MP multi-step, no cost weights); "
            "issue UI chooser #ROADTO/#TUBETO pane and the DAT_0091b5b4 DONE-message gate; non-live "
            "DAT_00920434/0x91c62c executor branches; FUN_004cce50 side effects beyond B47; crawler "
            "special-resource helper FUN_005831a0 (special=0) and faction-record modifiers; production "
            "vector item scan 4e78e0 supplied as a rebuilt baseline; two-pass gate [0x985afc]>1 caller-supplied; "
            "AI/UI order choice; RNG/seed")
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
        ("PASS B77: %d/%d gates  digest %s" if pass_ok else "FAIL B77: %d/%d gates  digest %s")
        % (n_ok if same else 0, n_all, d1),
        DECLARED,
    ]
    if not os.environ.get("B77_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "b77_orders3.txt"), "w") as fh:
            fh.write("\n".join(out) + "\n")
    print("\n".join(out))
    return 0 if pass_ok else 1


if __name__ == "__main__":
    import sys
    sys.exit(main(sys.argv[1:]))

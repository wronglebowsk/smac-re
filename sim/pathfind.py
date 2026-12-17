"""sim.pathfind - rung B86 (slice P44): movement pathfinder law FUN_0058b1b0.

Accept: python3 -u -m sim.pathfind -> PASS B86: <n>/<n> gates  digest <hex16>
        writes evidence/b86_pathfind.txt

Model: sim/pathfindcore ports the decoded cost-field pathfinder + helpers (terrain
MP costs, multi-step rounds, ZOC/base-entry weights).  No /proc, no gdb, no game
binary load; the oracle is the decoded shard bodies + alpha rows + m54b_clean.SAV.
"""
import hashlib
import json
import os
import sys

from . import pathfindcore as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence")
ALPHA = os.path.join(ROOT, "data", "alpha.json")
SAV = os.path.join(ROOT, "programs", "saves", "m54b_clean.SAV")
S15 = os.path.join(ROOT, "ghidra_out", "shard_015.c")
S14 = os.path.join(ROOT, "ghidra_out", "shard_014.c")

ALPHA_DOC = json.load(open(ALPHA, encoding="utf-8"))
RULES = [r["fields"] if isinstance(r, dict) else r for r in ALPHA_DOC["RULES"]]
TERRAIN = [r["fields"] if isinstance(r, dict) else r for r in ALPHA_DOC["TERRAIN"]]

PIN_SAV = "74d0f44ab9b9290b"
PIN_G1 = "17fbc1631cbbb90a"
PIN_G2 = "17405fa298411e95"
PIN_G3 = "728c40cbc9156e66"
PIN_G4 = "41075c21b2e10c40"


def _digest(rows):
    h = hashlib.sha256()
    for r in rows:
        h.update(str(r).encode("utf-8"))
        h.update(b"\n")
    return h.hexdigest()[:16]


def _line(ok, g, text):
    return "%s   %s %s" % ("ok" if ok else "BAD", g, text)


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


def sha16(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


def _fn_range(src, addr):
    lines = src.splitlines()
    start = None
    for i, ln in enumerate(lines):
        if ln.startswith("// ==== ") and ("@ 0x%x " % addr) in ln:
            start = i
            break
    if start is None:
        return None
    j = start + 1
    while j < len(lines) and not lines[j].startswith("// ==== FUN_"):
        j += 1
    k = j - 1
    while k > start and not lines[k].strip():
        k -= 1
    return start + 1, k + 1


def gate_g0():
    s15 = open(S15, encoding="utf-8", errors="replace").read()
    s14 = open(S14, encoding="utf-8", errors="replace").read()
    b_path = _fn_body(s15, 0x58b1b0)
    b_mc = _fn_body(s14, 0x584640)
    b_road = _fn_body(s14, 0x5832b0)
    b_near = _fn_body(s15, 0x58aff0)
    b_call = _fn_body(s15, 0x58c890)
    b_mp = _fn_body(s15, 0x5ac550)
    rng = {
        "FUN_0058b1b0": _fn_range(s15, 0x58b1b0) == (3710, 4496),
        "FUN_00584640": _fn_range(s14, 0x584640) == (29127, 29217),
        "FUN_005832b0": _fn_range(s14, 0x5832b0) == (28046, 28080),
        "FUN_0058aff0": _fn_range(s15, 0x58aff0) == (3652, 3707),
        "FUN_0058c890": _fn_range(s15, 0x58c890) == (4499, 4687),
        "FUN_005ac550": _fn_range(s15, 0x5ac550) == (23519, 23565),
    }
    anchors = {
        "path fn": "FUN_0058b1b0 @ 0x58b1b0 size=5844" in s15,
        "mc fn": "FUN_00584640 @ 0x584640 size=786" in s14,
        "road fn": "FUN_005832b0 @ 0x5832b0 size=264" in s14,
        "near fn": "FUN_0058aff0 @ 0x58aff0 size=443" in s15,
        "caller fn": "FUN_0058c890 @ 0x58c890 size=1384" in s15,
        "mp fn": "FUN_005ac550 @ 0x5ac550 size=241" in s15,
        "cost shift": "iVar6 * 0x10 + 8 + iVar4" in b_path,
        "downhill": "local_c = local_c + -1;" in b_path,
        "road add": "local_c = local_c + DAT_0092a278;" in b_path,
        "fungus add": "local_c = local_c + DAT_0092a278 * 6;" in b_path,
        "zoc 2500": "local_c = local_c + 0x9c4;" in b_path,
        "zoc 100": "local_c = local_c + 100;" in b_path,
        "zoc 500": "local_c = local_c + 500;" in b_path,
        "base 1000": "local_c + 1000" in b_path,
        "base 3000": "local_c + 3000" in b_path,
        "reverse guard": "(local_1c == (param_8 ^ 4))" in b_path,
        "reverse add": "local_8 = local_8 + DAT_0092a278 * 0x14;" in b_path,
        "tail key": "iVar4 = (local_1c & 1) + local_8 * 2;" in b_path,
        "ring x": "(&DAT_006784a0)" in b_path,
        "ring y": "(&DAT_006784c4)" in b_path,
        "center x": "(&DAT_0067850c)" in b_path,
        "center y": "(&DAT_00678990)" in b_path,
        "stride": "* 0x2c" in b_path and "DAT_00692184" in b_path,
        "monotone": "if (local_c < iVar4 + 1)" in b_path,
        "relax": "if ((iVar6 == 0) || (local_c < iVar6))" in b_path,
        "mc call": "FUN_00584640(param_5,param_6,iVar8,iVar9,iVar18,iVar15,bVar23)" in b_path,
        "road call": "FUN_005832b0(iVar8,iVar9)" in b_path,
        "near call": "FUN_0058aff0(iVar8,iVar9,param_6)" in b_path,
        "queue cap": "DAT_0092a38c" in b_path,
        "mc water3": "DAT_0092a278 * 3" in b_mc,
        "mc sea triad": "== '\\x01'" in b_mc,
        "mc tube/base": "if ((((uVar2 & 9) != 0) && ((uVar3 & 9) != 0)) && (param_2 != 0))" in b_mc,
        "mc road/base": "if ((((uVar2 & 5) != 0)" in b_mc,
        "mc rough": "if ((0x40 < (*(byte *)(iVar6 + 5) & 0xc0)) && (param_7 == 0))" in b_mc,
        "mc rough2": "iVar7 = DAT_0092a278 * 2;" in b_mc,
        "mc forest": "if (((uVar3 & 0x200000) != 0) && (param_7 == 0))" in b_mc,
        "mc fungus": "return iVar7 + DAT_0092a278 * 2;" in b_mc,
        "mc zero": "return 0;" in b_mc,
        "mc one": "return 1;" in b_mc,
        "road bits": "if ((uVar2 & 0x102000) != 0)" in b_road,
        "road 0x10": "if ((uVar2 & 0x10000000) != 0)" in b_road,
        "near arm": "if (((pbVar1[8] & 1) == 0) || (7 < (pbVar1[2] & 0xf)))" in b_near,
        "near ret": "return uVar5 + 1;" in b_near,
        "caller call": "uVar8 = FUN_0058b1b0(iVar12,iVar13,iVar5,iVar16" in b_call,
        "mp ret": "return DAT_0092a278 * uVar3;" in b_mp,
    }
    bad = [k for k, v in anchors.items() if not v]
    alpha_ok = (len(TERRAIN) == 20 and RULES[0][0] == "3"
                and TERRAIN[5][0] == "Road" and TERRAIN[5][4] == "1"
                and TERRAIN[6][0] == "Mag Tube" and TERRAIN[6][4] == "3"
                and TERRAIN[6][1] == "Magnets"
                and TERRAIN[10][0] == "Fungus" and TERRAIN[11][0] == "Fungus")
    sav_ok = sha16(SAV) == PIN_SAV
    ok = alpha_ok and sav_ok and not bad and len(anchors) == 45 and all(rng.values())
    rows = [
        "    alpha RULES[0]=%s Terrain rows=20 Road[5]=work %s MagTube[6]=work %s tech %s Fungus[10,11] %s; save sha16 %s==%s; ranges shard_015.c:3710-4496,3652-3707,4499-4687,23519-23565 shard_014.c:29127-29217,28046-28080 %s; anchors %d/%d %s"
        % (RULES[0][0], TERRAIN[5][4], TERRAIN[6][4], TERRAIN[6][1], alpha_ok,
           sha16(SAV), PIN_SAV, all(rng.values()),
           sum(1 for v in anchors.values() if v), len(anchors),
           ",".join(bad) or "all"),
        _line(ok, "G0", "alpha #RULES[0]=3 + #TERRAIN Road/MagTube/Fungus rows; %d decoded-body anchors inside pinned shard line ranges of FUN_0058b1b0/584640/5832b0/58aff0/58c890/5ac550; m54b_clean sha16 pin"
              % len(anchors)),
    ]
    return ok, rows


def _tbl_grid(src_mask=0, dst_mask=0, src_cat=0x60, dst_cat=0x60, cls5=0, dst_cls5=0):
    g = C.Grid(12, 3)
    s, d = g.rec(2, 1), g.rec(4, 1)
    s.cat, d.cat = src_cat, dst_cat
    s.mask, d.mask = src_mask, dst_mask
    s.cls5, d.cls5 = cls5, dst_cls5
    return g


def gate_g1():
    cases = [
        ("plain", dict(), dict(triad=0, plan=1, type=1), 3, 3),
        ("water_src", dict(src_cat=0x40), dict(triad=0), 3, 3),
        ("land_to_water", dict(dst_cat=0x40), dict(triad=0), 3, 3),
        ("sea_special", dict(src_cat=0x40, src_mask=0x20), dict(triad=1, type=1), 1, 7, 9),
        ("road", dict(src_mask=4, dst_mask=4), dict(triad=0), 3, 6, 1),
        ("tube", dict(src_mask=8, dst_mask=8), dict(triad=0), 3, 6, 0),
        ("base", dict(src_mask=1, dst_mask=1), dict(triad=0), 3, 6, 0),
        ("forest", dict(src_mask=0x200000), dict(triad=0), 3, 6, 6),
        ("rough", dict(cls5=0x80), dict(triad=0), 3, 6, 6),
        ("forest_rough", dict(src_mask=0x200000, cls5=0x80), dict(triad=0), 3, 6, 9),
        ("fungus_ai", dict(dst_mask=0x20), dict(triad=0, plan=1), 1, 7, 9),
        ("fungus_human", dict(dst_mask=0x20), dict(triad=0, plan=1), 3, 3, 1),
        ("fungus_terraform", dict(dst_mask=0x20), dict(triad=0, plan=9, mp_total=6), 1, 7, 6),
    ]
    rows, oks = [], []
    for c in cases:
        name = c[0]
        g = _tbl_grid(**c[1])
        u = C.Unit(**c[2])
        if len(c) == 6:
            fac, hum, want = c[3], c[4], c[5]
        else:
            fac, hum, want = c[3], c[3], c[4]
        got = C.move_cost(g, u, fac, 2, 1, 4, 1, human_faction=hum)
        oks.append(got == want)
        rows.append("%s|%d" % (name, got))
    dig = _digest(rows)
    ok = all(oks) and dig == PIN_G1 and len(cases) == 13
    out = [
        "    FUN_00584640 table: %s; digest %s == pin %s; cases %d/%d"
        % (" ".join(rows), dig, PIN_G1, sum(oks), len(cases)),
        _line(ok, "G1", "terrain movement-cost law: plain/water 3, land->water 3, sea special 9, road 1, tube/base 0, forest/rough 6, forest+rough 9, fungus (AI 9, human 1, terraform max(cost,mp)=6)"),
    ]
    return ok, out


def _open_grid(w, h, road_row=None, tube_row=None):
    g = C.Grid(w, h)
    if road_row is not None:
        for x in range(0, w, 2):
            g.rec(x, road_row).mask |= C.ROAD_BIT
    if tube_row is not None:
        for x in range(0, w, 2):
            g.rec(x, tube_row).mask |= C.TUBE_BIT
    return g


def _field_diff(g, u, s, d, flags=0, **kw):
    _dir, c, b = C.cost_field(g, u, 3, s, d, flags=flags, **kw)
    h = C.field_heap(g, u, 3, s, d, flags=flags, **kw)
    bad = sum(1 for i in range(g.cap) if 0 < h[i] <= b and c[i] != h[i])
    miss = sum(1 for i in range(g.cap) if c[i] == 0 and 0 < h[i] <= b)
    return bad, miss, b


def gate_g2():
    u = C.Unit()
    rows = []
    g = _open_grid(24, 4)
    bad, miss, b = _field_diff(g, u, (2, 1), (10, 1))
    w = C.round_walk(g, u, 3, (2, 1), (10, 1))
    path = [(x, y) for _d, x, y in w["steps"]]
    ok1 = (bad == 0 and miss == 0 and w["arrived"] and path == [(4, 1), (6, 1), (8, 1), (10, 1)]
           and len(w["rounds"]) == 2 and [len(r) for r in w["rounds"]] == [2, 2])
    rows.append("flat|%d,%d,%d|%s|%s" % (bad, miss, b, path, [len(r) for r in w["rounds"]]))
    ww = C.round_walk(g, u, 3, (20, 1), (2, 1))
    wpath = [(x, y) for _d, x, y in ww["steps"]]
    ok2 = ww["arrived"] and wpath == [(22, 1), (0, 1), (2, 1)] and len(ww["rounds"]) == 2
    rows.append("wrap|%s|%s" % (wpath, [len(r) for r in ww["rounds"]]))
    gp = _open_grid(24, 5)
    gr = _open_grid(24, 5, road_row=3)
    _dp, cp, bp = C.cost_field(gp, u, 3, (2, 1), (14, 1))
    dr, cr, br = C.cost_field(gr, u, 3, (2, 1), (14, 1))
    wr = C.round_walk(gr, u, 3, (2, 1), (14, 1))
    ok3 = wr["arrived"] and br < bp and any(y == 3 for _d, x, y in wr["steps"])
    rows.append("road_pref|plain %d|road %d|%s" % (bp, br, [(x, y) for _d, x, y in wr["steps"]]))
    gs = _open_grid(8, 3)
    d0 = C.cost_field(gs, u, 3, (4, 1), (0, 1))[0]
    d1 = C.cost_field(gs, u, 3, (4, 1), (0, 1), last_dir=1)[0]
    ok4 = d0 == 5 and d1 == 1
    rows.append("reverse|no_last %d|last1 %d" % (d0, d1))
    gm = C.round_walk(g, u, 3, (2, 1), (11, 1), max_rounds=6)
    gsteps = [(x, y) for _d, x, y in gm["steps"]]
    ok5 = (not gm["arrived"]) and (11, 1) not in gsteps and len(gsteps) > 0
    rows.append("parity_mismatch|arrived %s|steps %d|end %s|reached_dest %s"
                % (gm["arrived"], len(gsteps), gm["end"], (11, 1) in gsteps))
    gt = _open_grid(32, 4, tube_row=1)
    b_t0 = C.cost_field(gt, u, 3, (2, 1), (10, 1))[2]
    b_t8 = C.cost_field(gt, u, 3, (2, 1), (10, 1), flags=C.FLAG_CLAMP)[2]
    b_tu = C.cost_field(gt, u, 3, (2, 1), (10, 1), flags=C.FLAG_UNIFORM)[2]
    ok6 = (b_t0, b_t8, b_tu) == (33, 161, 5)
    rows.append("flags|tube %d|clamp8 %d|uniform %d" % (b_t0, b_t8, b_tu))
    dig = _digest(rows)
    ok = all((ok1, ok2, ok3, ok4, ok5, ok6)) and dig == PIN_G2
    out = [
        "    parity rows: %s; digest %s == pin %s" % (" ; ".join(rows), dig, PIN_G2),
        _line(ok, "G2", "cost-field parity FIFO port vs independent priority-queue reference over the same step law (0 mismatches); multi-step 2 steps/round; wrap seam 20->2; road corridor cheaper than plain; reverse last_dir penalty; parity-mismatch dest never arrives (steps>0, never reaches dest); flags 0x1/0x8"),
    ]
    return ok, out


def gate_g3():
    g = C.Grid.from_save(SAV)
    u = C.Unit()
    s = (28, 42)
    dests = [(36, 42), (24, 42), (40, 44), (28, 46)]
    rows, oks = [], []
    for d in dests:
        bad, miss, b = _field_diff(g, u, s, d)
        w = C.round_walk(g, u, 3, s, d, max_rounds=80)
        steps = [(dd, x, y) for dd, x, y in w["steps"]]
        parity_ok = all((x + y) % 2 == (s[0] + s[1]) % 2 for dd, x, y in steps)
        round_ok = all(1 <= len(r) <= 2 for r in w["rounds"])
        ok = (bad == 0 and miss == 0 and w["arrived"] and parity_ok and round_ok)
        oks.append(ok)
        rows.append("%s|bad %d,%d|b %d|rounds %d|steps %d|end %s|%s"
                    % (d, bad, miss, b, len(w["rounds"]), len(steps), w["end"],
                       [(x, y) for _dd, x, y in steps]))
    dig = _digest(rows)
    w36 = C.round_walk(g, u, 3, s, (36, 42), max_rounds=80)
    route36 = [(x, y) for _dd, x, y in w36["steps"]]
    ok36 = route36 == [(30, 42), (32, 42), (32, 44), (34, 44), (36, 44), (36, 42)]
    ok = all(oks) and ok36 and dig == PIN_G3
    out = [
        "    real grid w=%d h=%d tiles=%d; %s; route (28,42)->(36,42) %s %s; digest %s == pin %s"
        % (g.width, g.height, g.cap, " ; ".join(rows), route36, ok36, dig, PIN_G3),
        _line(ok, "G3", "m54b_clean terrain grid: FIFO field == priority-queue reference on 4 destinations (0 mismatches), multi-step routes arrive with 2 steps/round, parity preserved, pinned (28,42)->(36,42) route"),
    ]
    return ok, out


def gate_g4():
    relmap = {2: 0, 4: 2, 5: 0x16}
    rel = lambda a, b: relmap.get(b, 1) if a == 3 else 1
    sets = C.zoc_sets(3, rel, faction_present=1 << 5)
    rows = []
    ok1 = sets == (1 << 2, 1 << 4, 1 << 5)
    rows.append("sets|%s" % ([bin(x) for x in sets],))
    p_war = C.zoc_owner_penalty(2, 3, sets)
    p_war0 = C.zoc_owner_penalty(2, 3, sets, dat_985dac=0)
    p_tr_h = C.zoc_owner_penalty(4, 3, sets)
    p_tr_n = C.zoc_owner_penalty(4, 3, sets, human_mask=0)
    p_own = C.zoc_owner_penalty(3, 3, sets)
    ok2 = (p_war, p_war0, p_tr_h, p_tr_n, p_own) == (2500, 1000, 1, 100, 0)
    rows.append("zoc_owner|%d,%d,%d,%d,%d" % (p_war, p_war0, p_tr_h, p_tr_n, p_own))
    gb = C.Grid(24, 8)
    for (bx, by) in [(10, 4), (12, 4)]:
        t = gb.rec(bx, by)
        t.mask = C.BASE_BIT | C.BASE_OWNED_BIT
        t.owner = 2
        t.b7 = 2
    m1 = C.owner_adj_mult(gb, 10, 2, 3, rel)
    m0 = C.owner_adj_mult(C.Grid(24, 8), 10, 2, 3, rel)
    ok3 = m1 == 2 and m0 == 1
    rows.append("adj_mult|%d,%d" % (m1, m0))
    fr_rel = lambda a, b: 0 if (a == 3 and b == 2) else 1
    g = C.Grid(48, 8)
    g.rec(16, 4).mask = C.BASE_BIT | C.BASE_OWNED_BIT
    g.rec(16, 4).owner = 2
    g.rec(16, 4).b7 = 2
    near = C.base_near(g, 16, 2, 3, fr_rel)
    far = C.base_near(g, 14, 2, 3, fr_rel)
    u = C.Unit()
    sets0 = (0, 0, 0)
    cls = (14, 2, 0)
    a0 = C._step_add(g, u, 3, 14, 2, 16, 2, 0, fr_rel, sets0, 3, 0xFF, 1, cls, (20, 2))
    a1000 = C._step_add(g, u, 3, 14, 2, 16, 2, C.FLAG_BASEENTRY, fr_rel, sets0, 3, 0xFF, 1, cls, (20, 2))
    g.rec(14, 4).mask = C.BASE_BIT | C.BASE_OWNED_BIT
    g.rec(14, 4).owner = 2
    g.rec(14, 4).b7 = 2
    a3000 = C._step_add(g, u, 3, 14, 2, 16, 2, C.FLAG_BASEENTRY, fr_rel, sets0, 3, 0xFF, 1, cls, (20, 2))
    ok4 = near == 3 and far == 0 and a1000 - a0 == 1000 and a3000 - a0 == 3000
    rows.append("base_entry|near %d far %d|d1000 %d|d3000 %d" % (near, far, a1000 - a0, a3000 - a0))
    # friendly ring classes: centre 1, odd ring 2, none 0
    gf = C.Grid(16, 5)
    gf.rec(8, 2).presence = 1 << 5
    c1 = C.friendly_class(gf, 8, 2, 1 << 5)
    c2 = C.friendly_class(gf, 7, 1, 1 << 5)
    c0 = C.friendly_class(gf, 4, 4, 1 << 5)
    ok5 = (c1, c2, c0) == (1, 2, 0)
    rows.append("friendly_cls|%d,%d,%d" % (c1, c2, c0))
    # friendly penalties via _step_add: centre 2500, odd 500, even-nonzero 100
    l24 = 1 << 5
    setsf = (0, 0, l24)
    up = C.Unit(plan=9)
    g1 = C.Grid(16, 5)
    g1.rec(8, 2).presence = l24                     # centre hit at neighbour (8,2) from (6,2)? use cur (8,2)
    sf = C._step_add(g1, up, 3, 6, 2, 8, 2, C.FLAG_ZOC, rel, setsf, 3, 0xFF, 1, (4, 2, 0), (14, 2))
    g1.rec(8, 2).presence = 0
    s0 = C._step_add(g1, up, 3, 6, 2, 8, 2, C.FLAG_ZOC, rel, setsf, 3, 0xFF, 1, (4, 2, 0), (14, 2))
    g1.rec(7, 1).presence = l24                     # odd ring offset (1,-1) from (8,2)
    sodd = C._step_add(g1, up, 3, 6, 2, 8, 2, C.FLAG_ZOC, rel, setsf, 3, 0xFF, 1, (4, 2, 0), (14, 2))
    g1.rec(7, 1).presence = 0
    g1.rec(10, 2).presence = l24                    # center ring index 2 = (2,0) even nonzero
    seven = C._step_add(g1, up, 3, 6, 2, 8, 2, C.FLAG_ZOC, rel, setsf, 3, 0xFF, 1, (4, 2, 0), (14, 2))
    ok6 = (sf - s0, sodd - s0, seven - s0) == (2500, 500, 100)
    rows.append("friendly_pen|%d,%d,%d" % (sf - s0, sodd - s0, seven - s0))
    gbe = C.Grid(48, 8)
    gbe.rec(16, 4).mask = C.BASE_BIT | C.BASE_OWNED_BIT
    gbe.rec(16, 4).owner = 2
    gbe.rec(16, 4).b7 = 2
    d0 = C.cost_field(gbe, u, 3, (4, 2), (20, 2), flags=0, relations=fr_rel)
    d1 = C.cost_field(gbe, u, 3, (4, 2), (20, 2), flags=C.FLAG_BASEENTRY, relations=fr_rel)
    ok7 = d0[2] == 449 and d1[2] == 505 and d1[0] != d0[0]
    rows.append("endtoend_baseentry|flag0 %d dir %d|flag40 %d dir %d"
                % (d0[2], d0[0], d1[2], d1[0]))
    dig = _digest(rows)
    ok = all((ok1, ok2, ok3, ok4, ok5, ok6, ok7)) and dig == PIN_G4
    out = [
        "    weights: %s; digest %s == pin %s" % (" ; ".join(rows), dig, PIN_G4),
        _line(ok, "G4", "ZOC owner classes 2500/1000/100/1/0, adjacent-base doubling x2, base-entry +1000/+3000 with flag-off control, friendly-ring 2500/500/100"),
    ]
    return ok, out


def gate_g5():
    g = C.Grid.from_save(SAV)
    u = C.Unit()
    def snap():
        a = C.round_walk(g, u, 3, (28, 42), (36, 42), max_rounds=80)
        b = C.cost_field(g, u, 3, (28, 42), (36, 42))[2]
        return _digest([str(a["rounds"]), b])
    s1, s2 = snap(), snap()
    ok = s1 == s2 and len(s1) == 16
    out = [
        "    two in-process snapshots %s / %s equal %s" % (s1, s2, s1 == s2),
        _line(ok, "G5", "determinism: route+field snapshot identical x2"),
    ]
    return ok, out


def gate_g6():
    try:
        from . import orders3
        g, rows = orders3.measure()
        dig = orders3._digest(rows)
        art = open(os.path.join(EVID, "b77_orders3.txt"), encoding="utf-8").read()
        art_line = [ln for ln in art.splitlines() if ln.startswith("PASS B77:")][0]
        art_dig = art_line.split("digest ")[1].split()[0]
        ok = all(o for _, o in g) and dig == art_dig == "603e23280967a1e3"
        extra = "artifact %s live %s" % (art_dig, dig)
    except Exception as e:                              # pragma: no cover
        ok, extra, g = False, "ERR:" + str(e)[:40], []
    out = [
        "    sim.orders3 measure gates %s; artifact evidence/b77_orders3.txt:40 digest %s; %s; B47 terrain rows Alpha Road/MagTube %s"
        % (all(o for _, o in g), extra, ok, (TERRAIN[5][0], TERRAIN[6][0])),
        _line(ok, "G6", "regression: B77 orders3 all-green, shipped artifact digest == live digest == 603e23280967a1e3; B47 alpha terrain rows still parse"),
    ]
    return ok, out


HEAD = ["B86  movement pathfinder law - FUN_0058b1b0 cost field, MP multi-step rounds, ZOC/base entry, alpha terrain costs"]
DECLARED = ("DECLARED UNMODELED: plan-specific colonize/terraform friendly-zone flag matrix beyond the explicit 100/500/2500 "
            "constants; flags 0x200/0x400/0x800/0x1000/0x2000 and param_5 type-0 rewrite; passability flags 0x2/0x4 "
            "not exercised; per-terrain MP spend in execution (round_walk spends B25 3 MP/step 6 MP/round; terrain cost is "
            "the pathfinder route weight); FIFO queue wrap beyond the start bound cutoff; relation-bit derivation beyond "
            "caller-supplied relation table; AI/UI order choice; RNG/seed")
GATES = (("G0", gate_g0), ("G1", gate_g1), ("G2", gate_g2), ("G3", gate_g3),
         ("G4", gate_g4), ("G5", gate_g5), ("G6", gate_g6))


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
        ("PASS B86: %d/%d gates  digest %s" if pass_ok else "FAIL B86: %d/%d gates  digest %s")
        % (n_ok if same else 0, n_all, d1),
        DECLARED,
    ]
    if not os.environ.get("B86_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "b86_pathfind.txt"), "w") as fh:
            fh.write("\n".join(out) + "\n")
    print("\n".join(out))
    return 0 if pass_ok else 1


if __name__ == "__main__":
    sys.exit(main())

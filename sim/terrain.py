"""sim.terrain — B47: terrain yields + the terraforming ladder.

Accept: python3 -u -m sim.terrain
        -> PASS B47: n/n gates  digest <hex>, writes evidence/b47_terrain.txt

Model (every number carries its source; see BUILD_SPINE.md **B47**):
  * alpha tables: data/alpha.json #TERRAIN (20 rows; fields[4] = work base) and
    #RESOURCEINFO (9 rows: nutrient/mineral/energy/psi increments, '*' ignored);
  * the 20x32-byte runtime terrain table template in terran.exe .data at VA 0x6938e0
    (dword +0x10 maskSET, +0x14 maskCLR; +0x18 work filled from alpha at load,
    shard_014.c:21588): oracle evidence/b47_table.txt (scripts/b47_table_extract.py);
  * terraform accumulator FUN_004cce50 (shard_012.c:690-857): threshold = 2*work,
    per-mode adjustments (solar elev-class, road/mag-tube swap, forest/fungus, ...),
    COMPLETE = clear CLR bits, set SET bits, raise/lower elev +/-1;
  * yields FUN_004e6960/004e6d40/004e7070 (shard_012.c:15298-15835), wild tile branch.
"""
from dataclasses import dataclass, replace
import hashlib
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALPHA = os.path.join(ROOT, "data", "alpha.json")
EVID = os.path.join(ROOT, "evidence")

# --- static template: terran.exe .data VA 0x6938E0 + k*32 [+0x10, +0x14] ---
MASK_SET = [0x8000, 0x80000, 0x10, 0x40, 0x200000, 0x4, 0x8, 0x800, 0x40000,
            0x80000000, 0x0, 0x20, 0x400000, 0x800000, 0x1000000, 0, 0, 0, 0,
            0x2000]
MASK_CLR = [0x200000, 0x200000, 0x81E00050, 0x81E00050, 0x01E88070, 0, 0,
            0x40000, 0x800, 0x01C00050, 0x20, 0x00288050, 0x81E00050,
            0x81E00050, 0x81E08050, 0, 0, 0, 0, 0x30000400]

WORK_PINNED = [4, 8, 8, 4, 4, 1, 3, 5, 10, 4, 6, 6, 12, 12, 24, 18, 12, 12, 8, 8]
RI_PINNED = [(1, 0, 0, 0), (2, 1, 1, 0), (2, 2, 2, 0), (1, 2, 1, 0),
             (1, 1, 1, 0), (1, None, None, 0), (2, 1, 3, 0), (2, 2, 2, 0),
             (0, 6, 6, 0)]
RI_NAMES = ["Ocean", "Base", "Bonus", "Forest", "Recycling", "ImprovedLand",
            "ImprovedSea", "Monolith", "Borehole"]
# facility-bit ids the yield code tests for the Recycling Tanks row
RECYCLING_BITS = (3, 0x1A)
RANGE_ROW = 6       # alpha FACILITIES row name 'Recycling Tanks' == index 2; code bit 3/0x1a
MAX_MINE_CAP = 2    # DAT_0092a29c assumed 2 (declared UNMODELED exact value)


def _load():
    a = json.load(open(ALPHA))
    terr, ri = a["TERRAIN"], a["RESOURCEINFO"]
    work = [int(r["fields"][4]) for r in terr]
    vals = []
    for r in ri:
        vals.append(tuple(None if v == "*" else int(v) for v in r["fields"][1:5]))
    return terr, work, ri, vals


TERRAIN, WORK, RESOURCEINFO, RI = _load()
NAMES = [r["fields"][0] for r in TERRAIN]


@dataclass(frozen=True)
class Tile:
    elev: int = 3        # byte0>>5 (0..2 sea, 3..7 land)
    rain: int = 0        # (byte0 & 0x18) >> 3
    class5: int = 0      # byte5 >> 6 (0..2)
    mask: int = 0        # record +8 improvement mask
    features: int = 0    # record +0xc feature/landmark dword
    owner: int = 0xF     # byte2 low nibble

    @property
    def sea(self):
        return self.elev < 3


# --- terraforming ladder (FUN_004cce50) --------------------------------------
def remap_issue(mode, tile, techs=("Magnets", "EcoEng2")):
    """Setter FUN_004d44d0 mode rewrites before validation (M40/M41, ORDERS.md)."""
    if mode == 5 and (tile.mask & 0x4):
        return 6
    if mode == 0:
        if (tile.mask & 0x8000) and "EcoEng2" in techs:
            return 1
        if (tile.mask & 0x20) and tile.elev >= 4:
            return 10
    return 0 if mode == 0 else mode


def remap_exec(mode, tile, techs=("Magnets", "EcoEng2")):
    """Executor FUN_004cce50 remaps (tech-gated; shard_012.c:728-737)."""
    if mode == 5 and (tile.mask & 0x4) and "Magnets" in techs:
        return 6
    if mode == 0 and (tile.mask & 0x8000) and "EcoEng2" in techs:
        return 1
    return mode


def work_units(mode, tile, unit_ability=False, ai_difficulty=False):
    """FUN_004cce50 iVar16 before the x2 completion threshold."""
    w = WORK[mode]
    ec = tile.class5
    if mode == 3:                    # solar: + class5*w/2
        w += (ec * w) // 2
    elif mode in (5, 6):             # road / mag tube
        w = WORK[6] if (tile.mask & 0x4) else WORK[5]
        if tile.mask & 0x80:
            w += 1
        if (tile.mask & 0x20) and not tile.sea:
            w += 2
        if tile.mask & 0x200000:
            w += 2
        else:
            w += ec
    elif mode == 10:                 # remove fungus /2 with unit ability 0x2000
        if unit_ability:
            w //= 2
    if ai_difficulty and w > 3:      # AI at difficulty >3: -1
        w -= 1
    return w


def threshold(mode, tile, **kw):
    return 2 * work_units(mode, tile, **kw)


def step(accum, mode, tile, work=2, **kw):
    """One turn execution. Returns (new_accum, completed, new_tile)."""
    th = threshold(mode, tile, **kw)
    new = accum + work
    if new < th:
        return new, False, tile
    m2 = (tile.mask & ~MASK_CLR[mode]) | MASK_SET[mode]
    t2 = replace(tile, mask=m2)
    if mode == 16:
        t2 = replace(t2, elev=t2.elev + 1)
    elif mode == 17:
        t2 = replace(t2, elev=t2.elev - 1)
    return 0, True, t2


# --- yields (FUN_004e6960 / 004e6d40 / 004e7070), wild tile ------------------
def _fac(base, bits):
    return base is not None and any(b in base for b in bits)


def nutrient_y(t, special=0, extra=0, base=None, cap=True):
    R = RI
    sea, m = t.sea, t.mask
    b8 = special == 1
    feat = ((t.features & 0x80000004) == 4 and not sea) or \
           ((t.features & 0x80) != 0 and sea)
    ov = 0
    if not ((m & 1) and t.owner <= 7):
        if m & 0x1000000:
            u = R[8][0]
            if u and b8:
                u += R[2][0]
        elif m & 0x2000:
            u = R[7][0] + (R[2][0] if b8 else 0)
        elif (m & 0x20) and extra == 0 and t.elev >= 2:
            raise ValueError("fungus faction yield branch UNMODELED")
        else:
            if not sea:
                if not (m & 0x200000):
                    u = t.rain
                    if t.class5 > 1:
                        u = 0
                    if b8:
                        u += R[2][0]
                    if feat:
                        u += 1
                    if u < 0:
                        u = 0
                    if (m & 0x8000) and t.class5 < 2:
                        u += R[5][0]
                    if (m & 0x10) and u > 1:
                        u += 0          # DAT_0092a2a0 treated 0 (declared)
                else:
                    u = (R[2][0] if b8 else 0) + R[3][0]
                    if _fac(base, RECYCLING_BITS):
                        u += R[4][0]
                    if feat:
                        u += 1
            else:
                u = R[0][0]
                if b8:
                    u += R[2][0]
                if feat:
                    u += 1
                if t.elev == 2:
                    if m & 0x8000:
                        u += R[6][0]
                    if (m & 0x10) and u > 1:
                        u += 0
            if m & 0x80000:          # soil enricher +50%
                u += u // 2
            if m & 0x400000:         # condenser +50%
                u += u // 2
            if u > 2 and not cap and not b8 and not (m & 0x400000):
                ov = u - 2
                u = 2
    else:
        u = R[1][0]
        if b8:
            u = R[1][0] * 2
        if feat:
            u += 1
        if _fac(base, RECYCLING_BITS):
            u += R[4][0]
    return u, ov


def mineral_y(t, special=0, extra=0, base=None, cap=True, adv_eco=False):
    R = RI
    sea, m = t.sea, t.mask
    ov = 0
    top = (t.features >> 24) & 0xFF
    p3 = 1 if (((t.features & 0x80000002) == 2 and top < 9) or
               ((t.features & 0x80000001) == 1 and top < 9) or
               ((t.features & 0x80000200) == 0x200)) else 0
    b9 = special == 2
    v = (R[2][1] if b9 else 0) + (1 if p3 else 0)
    if (m & 1) and t.owner <= 7:
        v += R[1][1]
        if base is None:
            return v, ov
        if _fac(base, RECYCLING_BITS):
            v += R[4][1]
        return v, ov
    if m & 0x2000:
        return R[7][1] + (R[2][1] if b9 else 0), ov
    if m & 0x1000000:
        return R[8][1] + (R[2][1] if b9 else 0), ov
    if (m & 0x20) and t.elev >= 2:
        raise ValueError("fungus faction yield branch UNMODELED")
    if sea:
        v += R[0][1]
        if t.elev == 2 and ((m & 0x10) or extra):
            v += R[6][1]
            if adv_eco:
                v += 1
    else:
        ec = t.class5
        if not (m & 0x200000):
            if ((m & 0x1000010) == 0) and extra == 0:
                if ec != 0:
                    v += 1
            else:
                v += ec
                if ec == 0:
                    ec = 1
                if b9 or p3:
                    ec += 1
                f = ec
                if (m & 4) == 0 and extra == 0 and f > MAX_MINE_CAP:
                    f = MAX_MINE_CAP
                v += f
        else:
            v += R[3][1]
    if v > 2 and not cap and not b9:
        ov = v - 2
        v = 2
    return v, ov


def energy_y(t, special=0, extra=0, base=None, cap=True, mirrors=0):
    R = RI
    sea, m = t.sea, t.mask
    ov = 0
    base_sq = bool(m & 1) and t.owner <= 7
    f = t.features
    b3 = (((f & 0x80000002) == 2 and (f >> 24) < 9) or
          ((f & 0x80000008) == 8) or ((f & 0x80000400) == 0x400) or
          ((f & 0x80000800) == 0x800))
    if not base_sq:
        if not (m & 0x2000):
            if not (m & 0x1000000):
                if (m & 0x20) and t.elev >= 2:
                    raise ValueError("fungus faction yield branch UNMODELED")
                if sea:
                    u = 0
                    if t.elev == 2 and ((m & 0x40) or extra):
                        u = R[6][2]
                    if m & 0x200000:
                        u -= 1
                else:
                    if not (m & 0x200000):
                        if (m & 0x1800040) or extra:
                            u = max(t.elev - 2, 0)
                            if m & 0x40:
                                u += mirrors
                        else:
                            u = 0
                    else:
                        u = R[3][2]
                        if _fac(base, (0xE,)):
                            u += 1
            else:
                u = R[8][2]
        else:
            u = R[7][2]
    else:
        u = R[1][2]
        if base is not None:
            if 1 in base:
                u += 1
            if _fac(base, RECYCLING_BITS):
                u += R[4][2]
    if (m & 0x80) and not sea:
        u += 1
    if special == 3:
        u += R[2][2]
    if b3:
        u += 1
    if not base_sq:
        if u > 2 and not cap and special != 3:
            ov = u - 2
            u = 2
    else:
        u = max(0, min(99, u))
    return u, ov


def yields(t, special=0, extra=0, base=None, cap=True, mirrors=0, adv_eco=False):
    """Returns (nutrient, mineral, energy, psi_overflow)."""
    n, o1 = nutrient_y(t, special, extra, base, cap)
    mi, o2 = mineral_y(t, special, extra, base, cap, adv_eco)
    e, o3 = energy_y(t, special, extra, base, cap, mirrors)
    return n, mi, e, o1 + o2 + o3


# --- gates -------------------------------------------------------------------
def _digest(rows):
    return hashlib.sha256("\n".join(rows).encode()).hexdigest()[:16]


def gate_g0(work=None, ri=None):
    rows = []
    wk = WORK if work is None else work
    rv = RI if ri is None else ri
    ok = len(TERRAIN) == 20 and len(RESOURCEINFO) == 9
    ok = ok and wk == WORK_PINNED and rv == RI_PINNED
    rows.append("g0 alpha TERRAIN rows=%d work=%s" % (len(TERRAIN), wk))
    rows.append("g0 alpha RESOURCEINFO rows=%d ri=%s" % (len(RESOURCEINFO), rv))
    return ok, rows


def _evidence_table():
    out = []
    path = os.path.join(EVID, "b47_table.txt")
    for line in open(path):
        if "SET=0x" not in line:
            continue
        s = int(line.split("SET=")[1].split()[0], 16)
        c = int(line.split("CLR=")[1].split()[0], 16)
        out.append((s, c))
    return out


def gate_g1(mask_set=None, mask_clr=None):
    S = MASK_SET if mask_set is None else mask_set
    C = MASK_CLR if mask_clr is None else mask_clr
    ev = _evidence_table()
    rows = []
    got = list(zip(S, C))
    ok = len(ev) == 20 and got == ev
    rows.append("g1 template 20/20 rows vs evidence/b47_table.txt equal=%s digest=%s"
                % (ok, _digest(["%08x %08x" % (s, c) for s, c in got])))
    rows.append("g1 named bits road SET=0x%x forest SET=0x%x borehole SET=0x%x monolith SET=0x%x"
                % (S[5], S[4], S[14], S[19]))
    ok = ok and S[5] == 0x4 and C[5] == 0 and S[6] == 0x8 and S[4] == 0x200000
    return ok, rows


def _stored_order(mode):
    return (mode + 4) & 0xFF


def gate_g2():
    rows = []
    bare = Tile(elev=6, class5=1, mask=0x108002)
    road = Tile(elev=6, class5=1, mask=0x108006)
    ok = remap_issue(5, bare) == 5 and remap_issue(5, road) == 6
    ok = ok and remap_exec(5, road) == 6 and remap_exec(5, road, techs=()) == 5
    ok = ok and remap_issue(0, Tile(elev=4, mask=0x8000)) == 1
    ok = ok and remap_issue(0, Tile(elev=4, mask=0x8001)) == 1
    ok = ok and remap_issue(0, Tile(elev=3, mask=0x20)) == 0
    ok = ok and remap_issue(0, Tile(elev=5, mask=0x20)) == 10
    ok = ok and remap_exec(0, Tile(elev=5, mask=0x8000)) == 1
    ok = ok and _stored_order(5) == 0x9 and _stored_order(6) == 0xA
    ok = ok and _stored_order(16) == 0x14 and _stored_order(10) == 0xE
    rows.append("g2 remap 5->6 on road bit=%s, exec tech gate=%s, farm->soil=%s farm->remfungus=%s"
                % (remap_issue(5, road) == 6, remap_exec(5, road, techs=()) == 5,
                   remap_issue(0, Tile(elev=4, mask=0x8000)) == 1,
                   remap_issue(0, Tile(elev=5, mask=0x20)) == 10))
    rows.append("g2 order bytes 5->0x9 (evidence/m39a_gdb.log:74) 6->0xa (m41a_gdb.log:74)"
                " 16->0x14 10->0xe")
    return ok, rows


def gate_g3(th=None):
    t = threshold if th is None else th
    rows = []
    plain = Tile(elev=3, class5=0)
    base = {}
    for k in range(20):
        tile = Tile(elev=3, class5=0, mask=0x4) if k == 6 else plain
        base[k] = t(k, tile)
    ok = all(base[k] == 2 * WORK[k] for k in range(20))
    ok = ok and base[3] == 8 and base[7] == 10 and base[9] == 8 and base[12] == 24
    ok = ok and base[5] == 2 and base[6] == 6 and base[16] == 24
    solar = [t(3, Tile(elev=3, class5=c)) for c in (0, 1, 2)]
    ok = ok and solar == [8, 12, 16]
    t6 = Tile(elev=6, class5=1, mask=0x108002)
    rt6 = Tile(elev=6, class5=1, mask=0x108006)
    ok = ok and t(5, t6) == 4 and t(6, rt6) == 8
    ok = ok and t(5, Tile(elev=3, class5=0, mask=0x200000)) == 6
    ok = ok and t(5, Tile(elev=3, class5=0, mask=0x20)) == 6
    rows.append("g3 plain thresholds (2*work) %s" % base)
    rows.append("g3 solar class5 0/1/2 = %s (recorded set 8/12/16)" % solar)
    rows.append("g3 road elev6 class5=1 mask=0x108002 -> %d ; magtube on 0x108006 -> %d"
                % (t(5, t6), t(6, rt6)))
    rows.append("g3 road forest -> %d ; road fungus land -> %d"
                % (t(5, Tile(elev=3, mask=0x200000)), t(5, Tile(elev=3, mask=0x20))))
    return ok, rows


def _recorded_checks():
    """(mode, threshold) pairs recorded in the M37-M41 CHECK lines."""
    import re
    pat = re.compile(r"CHECK unit=\d+ mode=(\d+) accum_new=\d+ threshold=(\d+)")
    files = ["evidence/m37a_exec41.json", "evidence/m37a_gdb.log",
             "evidence/m37b_gdb.log", "evidence/m37c_gdb.log",
             "evidence/m37c2_exec41.json", "evidence/m38run2_exec41.json",
             "evidence/m39a_gdb.log", "evidence/m41a_gdb.log",
             "evidence/m41a_issue.json", "evidence/m41b_gdb.log"]
    pairs = set()
    for fn in files:
        for line in open(os.path.join(ROOT, fn), "rb").read().split(b"\n"):
            m = pat.search(line.decode("latin1"))
            if m:
                pairs.add((int(m.group(1)), int(m.group(2))))
    return pairs


def _attainable(mode):
    out = set()
    for ec in (0, 1, 2):
        for mask in (0, 0x4, 0x20, 0x200000, 0x4 | 0x20, 0x4 | 0x200000,
                     0x4 | 0x200000 | 0x20, 0x4 | 0x80, 0x80):
            for elev in (3, 5, 6):
                out.add(threshold(mode, Tile(elev=elev, class5=ec, mask=mask)))
    out.add(threshold(mode, Tile(elev=3, class5=0), unit_ability=True))
    return out


def gate_g4(th=None):
    t = threshold if th is None else th
    rows = []
    pairs = _recorded_checks()
    bad = []
    for mode, rec in sorted(pairs):
        att = {t(mode, Tile(elev=e, class5=c, mask=mk))
               for e in (3, 5, 6) for c in (0, 1, 2)
               for mk in (0, 0x4, 0x20, 0x200000, 0x4 | 0x20,
                          0x4 | 0x200000, 0x4 | 0x200000 | 0x20, 0x4 | 0x80, 0x80)}
        att.add(t(mode, Tile(elev=3, class5=0), unit_ability=True))
        if rec not in att:
            bad.append((mode, rec))
    ok = not bad and len(pairs) >= 12
    rows.append("g4 recorded CHECK pairs=%d modes=%s all in attainable=%s bad=%s"
                % (len(pairs), sorted({m for m, _ in pairs}), not bad, bad))
    lm = []
    lm.append(("raise", t(16, Tile(elev=4, class5=0, mask=0x108002)), 24))
    lm.append(("raise5", t(16, Tile(elev=5, class5=0, mask=0x108002)), 24))
    lm.append(("road6", t(5, Tile(elev=6, class5=1, mask=0x108002)), 4))
    lm.append(("mag6", t(6, Tile(elev=6, class5=1, mask=0x108006)), 8))
    for nm, got, want in lm:
        if got != want:
            ok = False
    rows.append("g4 landmarks %s" % [(n, g, w) for n, g, w in lm])
    return ok, rows


def gate_g5():
    rows = []
    # raise replay (m38run2_exec41.json:645,1551-1554): accum 4 -> 6..24
    t = Tile(elev=5, mask=0x108002)
    acc = 4
    seq = []
    done = False
    for _ in range(12):
        acc, done, t = step(acc, 16, t, 2)
        seq.append(acc if not done else "C")
        if done:
            break
    ok = done and seq[:-1] == list(range(6, 24, 2)) and t.elev == 6 and t.mask == 0x108002
    rows.append("g5 raise replay seq=%s elev=%d mask=0x%x" % (seq, t.elev, t.mask))
    # raise replay from 0 over 12 turns: elev 4 -> 5
    t = Tile(elev=4, mask=0x108002)
    acc = 0
    done = False
    for _ in range(12):
        acc, done, t = step(acc, 16, t, 2)
    ok = ok and done and acc == 0 and t.elev == 5
    # road replay (m39a_gdb.log:79,485,486; m39a_issue.json:116)
    t = Tile(elev=6, class5=1, mask=0x108002)
    a1, d1, t = step(0, 5, t, 2)
    a2, d2, t = step(a1, 5, t, 2)
    ok = ok and (a1, d1) == (2, False) and (a2, d2) == (0, True)
    ok = ok and t.mask == 0x108006 and t.elev == 6
    rows.append("g5 road replay 2/4 -> complete mask=0x%x elev=%d" % (t.mask, t.elev))
    # mag tube replay (m41a_gdb.log:79,488; m41b_gdb.log:447,555,556; m41b_exec41.json:80)
    t = Tile(elev=6, class5=1, mask=0x108006)
    seq, done = [], False
    acc = 0
    for _ in range(4):
        acc, done, t = step(acc, 6, t, 2)
        seq.append(acc if not done else "C")
    ok = ok and seq == [2, 4, 6, "C"] and t.mask == 0x10800E and t.elev == 6
    rows.append("g5 magtube replay seq=%s mask=0x%x elev=%d" % (seq, t.mask, t.elev))
    rows.append("g5 raise 4->5 from 0 in 12 turns=%s" % done)
    return ok, rows


def gate_g6(yf=None):
    y = yields if yf is None else yf
    rows = []
    cases = [
        ("ocean", Tile(elev=0), 0, (1, 0, 0)),
        ("base", Tile(elev=4, mask=0x1, owner=0), 0, (2, 1, 1)),
        ("forest", Tile(elev=4, mask=0x200000), 0, (1, 2, 1)),
        ("monolith", Tile(elev=4, mask=0x2000), 0, (2, 2, 2)),
        ("borehole", Tile(elev=4, mask=0x1000000), 0, (0, 6, 6)),
    ]
    ok = True
    for nm, tile, sp, want in cases:
        got = y(tile, special=sp)[:3]
        rows.append("g6 %s yields=%s want=%s" % (nm, got, want))
        if got != want:
            ok = False
    neg = y(Tile(elev=4, mask=0x1000000), cap=False)
    ok = ok and neg[:3] == (0, 6, 2) and neg[3] == 4
    rows.append("g6 borehole without cap tech yields=%s psi=%d (mineral returns early 6; energy clamps 2, +4 psi)"
                % (neg[:3], neg[3]))
    return ok, rows


def gate_g7():
    rows = []
    ocean = Tile(elev=0)
    ok = True
    # bonus +2 per special resource type
    b = [yields(ocean, special=1)[0] - yields(ocean)[0],
         yields(Tile(elev=4), special=2)[1] - yields(Tile(elev=4))[1],
         yields(Tile(elev=4), special=3)[2] - yields(Tile(elev=4))[2]]
    rows.append("g7 bonus increments=%s want=(2,2,2) alpha row=%s" % (b, RI_PINNED[2][:3]))
    ok = ok and tuple(b) == RI_PINNED[2][:3]
    # farm +1 nutrient (class5<2); masked at class5=2
    f0 = yields(Tile(elev=3, rain=0))[0]
    f1 = yields(Tile(elev=3, rain=0, mask=0x8000))[0]
    f2 = yields(Tile(elev=3, rain=0, class5=2, mask=0x8000))[0]
    rows.append("g7 farm nutrient plain=%d farm=%d class5=2=%d alpha row=%s"
                % (f0, f1, f2, RI_PINNED[5][0]))
    ok = ok and f1 - f0 == RI_PINNED[5][0] and f2 == 0
    # improved sea deltas (+2,+1,+3)
    imp = yields(Tile(elev=2, mask=0x8000 | 0x10 | 0x40))[:3]
    d = (imp[0] - 1, imp[1] - 0, imp[2] - 0)
    adv = yields(Tile(elev=2, mask=0x8000 | 0x10 | 0x40), adv_eco=True)[1]
    rows.append("g7 improved sea=%s deltas=%s alpha row=%s adv_eco mineral=%d"
                % (imp, d, RI_PINNED[6][:3], adv))
    ok = ok and d == RI_PINNED[6][:3] and adv == RI_PINNED[6][1] + 1
    # recycling facility bits 3/0x1a add (+1,+1,+1) on a base square
    b0 = yields(Tile(elev=4, mask=0x1, owner=0), base=())[:3]
    b1 = yields(Tile(elev=4, mask=0x1, owner=0), base=(3,))[:3]
    b2 = yields(Tile(elev=4, mask=0x1, owner=0), base=(0x1A,))[:3]
    dd = tuple(b1[i] - b0[i] for i in range(3))
    rows.append("g7 recycling base=%s with bit3=%s bit0x1a=%s delta=%s alpha row=%s"
                % (b0, b1, b2, dd, RI_PINNED[4][:3]))
    ok = ok and dd == RI_PINNED[4][:3] and b2 == b1
    return ok, rows


def core_digest():
    rows = []
    for k in range(20):
        t = Tile(elev=3, class5=0, mask=0x4) if k == 6 else Tile(elev=3, class5=0)
        rows.append("t%d %d" % (k, threshold(k, t)))
    for t in (Tile(elev=0), Tile(elev=4, mask=0x1, owner=0),
              Tile(elev=4, mask=0x200000), Tile(elev=4, mask=0x1000000)):
        rows.append("y %s" % (yields(t),))
    rows.append("s %s" % (step(0, 5, Tile(elev=6, class5=1, mask=0x108002), 2),))
    return _digest(rows)


PINNED_CORE = "9bf605c8d96ffca9"


def gate_g8(core=None):
    cf = core_digest if core is None else core
    a = cf()
    b = cf()
    rows = ["g8 core digest=%s twice_equal=%s pinned=%s" % (a, a == b, PINNED_CORE)]
    ok = a == b and PINNED_CORE is not None and a == PINNED_CORE
    return ok, rows


def main(argv=None):
    gates, all_rows = [], []
    for name, fn in [("G0", gate_g0), ("G1", gate_g1), ("G2", gate_g2),
                     ("G3", gate_g3), ("G4", gate_g4), ("G5", gate_g5),
                     ("G6", gate_g6), ("G7", gate_g7), ("G8", gate_g8)]:
        ok, rows = fn()
        gates.append((name, ok))
        all_rows += rows
    digest = _digest(all_rows)
    os.makedirs(EVID, exist_ok=True)
    with open(os.path.join(EVID, "b47_terrain.txt"), "w") as f:
        for g, o in gates:
            f.write("%s %s\n" % (g, "PASS" if o else "FAIL"))
        f.write("\n".join(all_rows) + "\ndigest %s\n" % digest)
    n_ok = sum(1 for _, o in gates if o)
    print("\n".join(all_rows))
    print(("PASS B47: %d/%d gates  digest %s" if n_ok == len(gates)
           else "FAIL B47: %d/%d gates  digest %s") % (n_ok, len(gates), digest))
    return 0 if n_ok == len(gates) else 1


if __name__ == "__main__":
    import sys
    sys.exit(main())

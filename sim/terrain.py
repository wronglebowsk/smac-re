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
import re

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


_TABLE_ROW_RE = re.compile(r"^\s*(\d+)\s+(.*?)\s+SET=0x([0-9a-fA-F]+)\s+CLR=0x([0-9a-fA-F]+)\s*$")

# named template bits pinned independently (forest, road, magtube, borehole, monolith)
NAMED_BITS = {4: ("forest", 0x200000), 5: ("road", 0x4), 6: ("magtube", 0x8),
              14: ("borehole", 0x1000000), 19: ("monolith", 0x2000)}


def _evidence_table(text=None):
    """Parse evidence/b47_table.txt rows and validate its rows=20 digest summary.

    Returns (rows [(SET,CLR)], summary_line or None, computed_row_digest).
    The row digest is over the canonical b47_table_extract.py row format.
    """
    if text is None:
        text = open(os.path.join(EVID, "b47_table.txt")).read()
    parsed, summary = [], None
    for line in text.splitlines():
        m = _TABLE_ROW_RE.match(line)
        if m:
            k = int(m.group(1))
            parsed.append((k, m.group(2).strip(), int(m.group(3), 16), int(m.group(4), 16)))
        elif line.startswith("rows="):
            summary = line.strip()
    canon = ["%2d %-18s SET=0x%08x CLR=0x%08x" % (k, nm, s, c) for k, nm, s, c in parsed]
    return [(s, c) for _, _, s, c in parsed], summary, _digest(canon)


def gate_g1(mask_set=None, mask_clr=None, table_text=None):
    S = MASK_SET if mask_set is None else mask_set
    C = MASK_CLR if mask_clr is None else mask_clr
    ev, summary, odig = _evidence_table(table_text)
    rows = []
    got = list(zip(S, C))
    eq = len(ev) == 20 and got == ev
    # RETRACTION: CLR is NOT disjoint from SET — modes 2,3,4,12,13,14 clear their own
    # SET bit (clear-then-set in step()); the recorded byte structure is the pinned
    # self-overlap set below, with every overlapping row clearing exactly its own bit.
    exp_ov = [2, 3, 4, 12, 13, 14]
    mov = [i for i in range(len(got)) if (got[i][0] & got[i][1])]
    eov = [i for i in range(len(ev)) if (ev[i][0] & ev[i][1])]
    ov_ok = (mov == exp_ov and eov == exp_ov and
             all((got[i][0] & got[i][1]) == got[i][0] for i in exp_ov))
    summary_ok = summary == "rows=20 digest=%s" % odig
    named_ok = all(S[k] == bit and ev[k][0] == bit and C[k] == ev[k][1]
                   for k, (_, bit) in NAMED_BITS.items())
    named_ok = named_ok and C[5] == 0 and C[6] == 0
    ok = eq and ov_ok and summary_ok and named_ok
    rows.append("g1 template 20/20 rows vs evidence/b47_table.txt equal=%s oracle_summary=%s "
                "oracle_digest=%s tempo_digest=%s"
                % (eq, summary_ok, odig, _digest(["%08x %08x" % (s, c) for s, c in got])))
    rows.append("g1 SET&CLR self-overlap rows=%s expected=%s self-clear-then-set=%s "
                "(CLR-disjoint claim retracted)" % (mov, exp_ov, ov_ok))

    rows.append("g1 named bits " + " ".join(
        "%s SET=0x%x CLR=0x%x" % (nm, S[k], C[k]) for k, (nm, _) in sorted(NAMED_BITS.items())))
    return ok, rows


def _read_lines(rel):
    return open(os.path.join(ROOT, rel), "rb").read().decode("latin1").split("\n")


def _stored_order(mode):
    return (mode + 4) & 0xFF


# recorded STORE records: (file, idx, expected order hex) — the mode is read from the
# contiguous AFTERLATCH/TECHCHK/PANERET line with the same idx; modes 10's order byte is
# read from the recorded ORDEREXEC -> TERRAFEXEC adjacency.
ORDER_RECORDS = [("evidence/m39a_gdb.log", 36, 0x9),
                 ("evidence/m41a_gdb.log", 36, 0xA),
                 ("evidence/m38a_gdb.log", 39, 0x14)]
PINNED_ORDER_BYTES = {5: 0x9, 6: 0xA, 10: 0xE, 16: 0x14}


def _recorded_order_bytes():
    out = {}
    for fn, idx, want in ORDER_RECORDS:
        lines = _read_lines(fn)
        for i, line in enumerate(lines):
            if line.startswith("STORE idx=%d order=0x%x" % (idx, want)):
                for j in range(i - 1, max(-1, i - 8), -1):
                    m = re.search(r"idx=%d .*mode=0x([0-9a-fA-F]+)" % idx, lines[j])
                    if m:
                        out[int(m.group(1), 16)] = want
                        break
                break
    for fn in ("evidence/m37b_gdb.log", "evidence/m37c_gdb.log"):
        lines = _read_lines(fn)
        for i in range(len(lines) - 1):
            m = re.match(r"ORDEREXEC unit=\d+ order=0x([0-9a-fA-F]+)$", lines[i])
            if not m:
                continue
            m2 = re.match(r"TERRAFEXEC unit=\d+ mode=(\d+) ", lines[i + 1])
            if m2:
                out.setdefault(int(m2.group(1)), int(m.group(1), 16))
    return out


def gate_g2(rec_orders=None):
    rows = []
    rec = _recorded_order_bytes() if rec_orders is None else rec_orders
    bare = Tile(elev=6, class5=1, mask=0x108002)
    road = Tile(elev=6, class5=1, mask=0x108006)
    ok = remap_issue(5, bare) == 5 and remap_issue(5, road) == 6
    ok = ok and remap_exec(5, road) == 6 and remap_exec(5, road, techs=()) == 5
    ok = ok and remap_issue(0, Tile(elev=4, mask=0x8000)) == 1
    ok = ok and remap_issue(0, Tile(elev=4, mask=0x8001)) == 1
    ok = ok and remap_issue(0, Tile(elev=3, mask=0x20)) == 0
    ok = ok and remap_issue(0, Tile(elev=5, mask=0x20)) == 10
    ok = ok and remap_exec(0, Tile(elev=5, mask=0x8000)) == 1
    read_ok = all(rec.get(m) == b for m, b in PINNED_ORDER_BYTES.items())
    formula_ok = all(_stored_order(m) == b for m, b in PINNED_ORDER_BYTES.items())
    ok = ok and read_ok and formula_ok
    rows.append("g2 remap 5->6 on road bit=%s, exec tech gate=%s, farm->soil=%s farm->remfungus=%s"
                % (remap_issue(5, road) == 6, remap_exec(5, road, techs=()) == 5,
                   remap_issue(0, Tile(elev=4, mask=0x8000)) == 1,
                   remap_issue(0, Tile(elev=5, mask=0x20)) == 10))
    rows.append("g2 recorded order bytes read=%s (m39a:74 m41a:74 m38a:75 m37b:391) "
                "formula (mode+4)&0xff match=%s" % (read_ok, formula_ok))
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


_CHECK_FILES = ["evidence/m37a_exec41.json", "evidence/m37a_gdb.log",
                "evidence/m37b_gdb.log", "evidence/m37c_gdb.log",
                "evidence/m37c2_exec41.json", "evidence/m38run2_exec41.json",
                "evidence/m39a_gdb.log", "evidence/m41a_gdb.log",
                "evidence/m41a_issue.json", "evidence/m41b_gdb.log"]
_CHECK_RE = re.compile(r"CHECK unit=\d+ mode=(\d+) accum_new=\d+ threshold=(\d+)")
PINNED_CHECK_COUNTS = {
    "evidence/m37a_exec41.json": 28, "evidence/m37a_gdb.log": 28,
    "evidence/m37b_gdb.log": 31, "evidence/m37c_gdb.log": 34,
    "evidence/m37c2_exec41.json": 143, "evidence/m38run2_exec41.json": 235,
    "evidence/m39a_gdb.log": 26, "evidence/m41a_gdb.log": 28,
    "evidence/m41a_issue.json": 28, "evidence/m41b_gdb.log": 52}
PINNED_CHECK_SET_DIGEST = "e01537ba6924ba27"
ATTAIN_MASKS = (0, 0x4, 0x20, 0x200000, 0x4 | 0x20, 0x4 | 0x200000,
                0x4 | 0x200000 | 0x20, 0x4 | 0x80, 0x80)
ATTAIN_ELEVS = (3, 5, 6)
ATTAIN_CLASS5 = (0, 1, 2)
LANDMARK_LINES = [
    ("evidence/m38run2_exec41.json:645", "CHECK unit=2028 mode=16 accum_new=6 threshold=24"),
    ("evidence/m38run2_exec41.json:1551", "CHECK unit=1872 mode=16 accum_new=24 threshold=24"),
    ("evidence/m38run2_exec41.json:1552", "COMPLETE unit=1872 x=45 y=7 mode=16"),
    ("evidence/m39a_gdb.log:79", "CHECK unit=1872 mode=5 accum_new=2 threshold=4"),
    ("evidence/m39a_gdb.log:485", "CHECK unit=1872 mode=5 accum_new=4 threshold=4"),
    ("evidence/m39a_gdb.log:486", "COMPLETE unit=1872 x=45 y=7 mode=5"),
    ("evidence/m41a_gdb.log:79", "CHECK unit=1872 mode=6 accum_new=2 threshold=8"),
    ("evidence/m41b_gdb.log:447", "CHECK unit=1872 mode=6 accum_new=6 threshold=8"),
    ("evidence/m41b_gdb.log:555", "CHECK unit=1872 mode=6 accum_new=8 threshold=8"),
    ("evidence/m41b_gdb.log:556", "COMPLETE unit=1872 x=45 y=7 mode=6"),
]


def _recorded_checks(files=None):
    """(mode, threshold) pairs recorded in the M37-M41 CHECK lines, with per-file counts."""
    pairs, counts = set(), {}
    for fn in (_CHECK_FILES if files is None else files):
        n = 0
        for line in _read_lines(fn):
            m = _CHECK_RE.search(line)
            if m:
                pairs.add((int(m.group(1)), int(m.group(2))))
                n += 1
        counts[fn] = n
    return pairs, counts


def _attainable(mode, th=None, masks=None):
    t = threshold if th is None else th
    masks = ATTAIN_MASKS if masks is None else masks
    out = set()
    for ec in ATTAIN_CLASS5:
        for mask in masks:
            for elev in ATTAIN_ELEVS:
                out.add(t(mode, Tile(elev=elev, class5=ec, mask=mask)))
    out.add(t(mode, Tile(elev=3, class5=0), unit_ability=True))
    return out


def _line_at(ref):
    fn, ln = ref.rsplit(":", 1)
    lines = _read_lines(fn)
    n = int(ln)
    return lines[n - 1] if 0 < n <= len(lines) else ""


def gate_g4(th=None, pairs=None, counts=None, masks=None):
    t = threshold if th is None else th
    rows = []
    if pairs is None:
        pairs, rc = _recorded_checks()
        if counts is None:
            counts = rc
    elif counts is None:
        counts = dict(PINNED_CHECK_COUNTS)
    pdig = _digest(["%d:%d" % p for p in sorted(pairs)])
    bad = []
    for mode, rec in sorted(pairs):
        if rec not in _attainable(mode, t, masks):
            bad.append((mode, rec))
    missing = [ref for ref, want in LANDMARK_LINES if want not in _line_at(ref)]
    cnt_ok = counts == PINNED_CHECK_COUNTS
    ok = (len(pairs) == 17 and pdig == PINNED_CHECK_SET_DIGEST and cnt_ok
          and not bad and not missing)
    rows.append("g4 recorded CHECK pairs=%d expected=17 set_digest=%s pinned=%s "
                "per_file_counts_pinned=%s modes=%s all_in_attainable=%s bad=%s"
                % (len(pairs), pdig, pdig == PINNED_CHECK_SET_DIGEST, cnt_ok,
                   sorted({m for m, _ in pairs}), not bad, bad))
    rows.append("g4 recorded landmark lines present=%s missing=%s" % (not missing, missing))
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


def _parse_ladders(fn):
    """Parse recorded TERRAFEXEC -> CHECK -> NOTYET/COMPLETE chains keyed by (mode, x, y)."""
    out, cur = {}, {}
    for line in _read_lines(fn):
        mt = re.search(r"TERRAFEXEC unit=(\d+) mode=(\d+) accum_old=(\d+)", line)
        if mt:
            u, m, o = map(int, mt.groups())
            cur[(u, m)] = {"old": o, "new": None, "thr": None, "complete": False}
            continue
        mc = re.search(r"CHECK unit=(\d+) mode=(\d+) accum_new=(\d+) threshold=(\d+)", line)
        if mc:
            u, m, n, th = map(int, mc.groups())
            ev = cur.get((u, m))
            if ev is not None and ev["new"] is None:
                ev["new"], ev["thr"] = n, th
            continue
        mn = re.search(r"NOTYET unit=(\d+) x=(\d+) y=(\d+)", line)
        if mn:
            u, x, y = map(int, mn.groups())
            for key in [k for k in cur if k[0] == u and cur[k]["new"] is not None]:
                ev = cur.pop(key)
                out.setdefault((key[1], x, y), []).append(ev)
            continue
        mp = re.search(r"COMPLETE unit=(\d+) x=(\d+) y=(\d+) mode=(\d+)", line)
        if mp:
            u, x, y, m = map(int, mp.groups())
            ev = cur.pop((u, m), None)
            if ev is not None and ev["new"] is not None:
                ev["complete"] = True
                out.setdefault((m, x, y), []).append(ev)
    return out


_TILE_BLOCK_RE = re.compile(
    r'"tile":\s*\{\s*"addr":\s*"[^"]+",\s*"elev":\s*(\d+),\s*"mask":\s*(\d+)\s*\}')


def _tile_states(fn):
    s = open(os.path.join(ROOT, fn)).read()
    return [(int(e), int(m)) for e, m in _TILE_BLOCK_RE.findall(s)]


def _tile_mask_hex(fn):
    s = open(os.path.join(ROOT, fn)).read()
    m = re.search(r'"tile_mask":\s*"0x([0-9a-fA-F]+)"', s)
    return int(m.group(1), 16) if m else None


def _replay(events, tile, mode, want=None):
    ok = True
    t = tile
    acc = events[0]["old"] if events else 0
    for ev in events:
        if ev["old"] != acc:
            ok = False
        th = threshold(mode, t)
        new, done, t2 = step(ev["old"], mode, t, 2)
        if th != ev["thr"]:
            ok = False
        if done:
            if not ev["complete"] or ev["new"] != ev["thr"]:
                ok = False
        else:
            if ev["complete"] or new != ev["new"]:
                ok = False
        acc = new if not done else 0
        t = t2
    if want is not None and (t.elev, t.mask) != want:
        ok = False
    return ok, t


_LADDER_FILES = ("evidence/m37c2_exec41.json", "evidence/m38run2_exec41.json",
                 "evidence/m39a_gdb.log", "evidence/m41a_gdb.log", "evidence/m41b_gdb.log")
_TILE_FILES = ("evidence/m38run2_exec41.json", "evidence/m37c2_exec41.json",
               "evidence/m39a_issue.json", "evidence/m41a_issue.json",
               "evidence/m41b_exec41.json")


def gate_g5(ladders=None, tiles=None):
    if ladders is None:
        ladders = {fn: _parse_ladders(fn) for fn in _LADDER_FILES}
    if tiles is None:
        tiles = {fn: _tile_states(fn) for fn in _TILE_FILES}
    rows = []
    ok = True

    def seq_of(evs):
        return [e["new"] if not e["complete"] else "C" for e in evs]

    # 1) raise 5->6: recorded m38run2 tile (45,7)
    m38 = ladders["evidence/m38run2_exec41.json"].get((16, 45, 7), [])
    ts38 = tiles["evidence/m38run2_exec41.json"]
    r1, t1 = _replay(m38, Tile(elev=ts38[0][0], mask=ts38[0][1]), 16, want=ts38[-1])
    c1 = (bool(m38) and len(m38) == 10 and m38[0]["old"] == 4 and m38[-1]["complete"]
          and m38[-1]["new"] == 24 and m38[-1]["thr"] == 24)
    ok = ok and r1 and c1
    rows.append("g5 raise replay m38run2 (16,45,7) events=%d recorded_seq=%s start=%d "
                "want_elev=%d replay_ok=%s chain_ok=%s final=%s"
                % (len(m38), seq_of(m38), ts38[0][0], ts38[-1][0], r1, c1, (t1.elev, hex(t1.mask))))

    # 2) raise 4->5: recorded m37c2 tile (45,7)
    m37 = ladders["evidence/m37c2_exec41.json"].get((16, 45, 7), [])
    ts37 = tiles["evidence/m37c2_exec41.json"]
    r2, t2 = _replay(m37, Tile(elev=ts37[0][0], mask=ts37[0][1]), 16, want=ts37[-1])
    c2 = (bool(m37) and m37[-1]["complete"] and m37[-1]["new"] == 24
          and m37[-1]["thr"] == 24 and "SETELEV x=45 y=7 new=5" in _line_at(
              "evidence/m37c2_exec41.json:3715"))
    ok = ok and r2 and c2
    rows.append("g5 raise replay m37c2 (16,45,7) events=%d recorded_seq=%s start=%d "
                "want_elev=%d replay_ok=%s chain_ok=%s final=%s"
                % (len(m37), seq_of(m37), ts37[0][0], ts37[-1][0], r2, c2, (t2.elev, hex(t2.mask))))

    # class5 is not in the tile snapshot (elev/mask only): infer it uniquely from the
    # two recorded road/mag thresholds at (45,7) — mask 0x108002 -> 4, 0x108006 -> 8.
    cls_cands = [c for c in (0, 1, 2)
                 if threshold(5, Tile(elev=6, class5=c, mask=0x108002)) == 4
                 and threshold(6, Tile(elev=6, class5=c, mask=0x108006)) == 8]
    cls = cls_cands[0] if len(cls_cands) == 1 else 0

    # 3) road: recorded m39a tile (45,7)
    road = ladders["evidence/m39a_gdb.log"].get((5, 45, 7), [])
    ts39 = tiles["evidence/m39a_issue.json"]
    want39 = (ts39[-1][0], _tile_mask_hex("evidence/m39a_issue.json"))
    r3, t3 = _replay(road, Tile(elev=ts39[0][0], class5=cls, mask=ts39[0][1]), 5, want=want39)
    c3 = (cls_cands == [1] and len(road) == 2 and road[-1]["complete"]
          and road[-1]["new"] == 4 and road[-1]["thr"] == 4 and want39[1] == 0x108006)
    ok = ok and r3 and c3
    rows.append("g5 road replay m39a (5,45,7) events=%d recorded_seq=%s replay_ok=%s "
                "class5_candidates=%s mask 0x%x->0x%x elev=%d (tile_mask 0x%x)"
                % (len(road), seq_of(road), r3, cls_cands, ts39[0][1], t3.mask, t3.elev,
                   want39[1]))

    # 4) mag tube: recorded m41a + m41b tile (45,7)
    mag = (ladders["evidence/m41a_gdb.log"].get((6, 45, 7), [])
           + ladders["evidence/m41b_gdb.log"].get((6, 45, 7), []))
    ts41a = tiles["evidence/m41a_issue.json"]
    want41 = tiles["evidence/m41b_exec41.json"][-1]
    r4, t4 = _replay(mag, Tile(elev=ts41a[0][0], class5=cls, mask=ts41a[0][1]), 6, want=want41)
    c4 = (cls_cands == [1] and len(mag) == 4 and mag[-1]["complete"]
          and mag[-1]["new"] == 8 and mag[-1]["thr"] == 8 and want41[1] == 0x10800e)
    ok = ok and r4 and c4
    rows.append("g5 magtube replay m41a+m41b (6,45,7) events=%d recorded_seq=%s "
                "replay_ok=%s mask 0x%x->0x%x elev=%d (recorded final 0x%x)"
                % (len(mag), seq_of(mag), r4, ts41a[0][1], t4.mask, t4.elev, want41[1]))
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
    land = Tile(elev=4)
    ok = True
    # bonus: special resource type k adds 2 to resource k only (off-diagonal must be 0)
    bonus_row = RI[2][:3]
    ok = ok and bonus_row == RI_PINNED[2][:3]
    mat = {}
    for sp in (1, 2, 3):
        want = tuple(RI_PINNED[2][i] if sp == i + 1 else 0 for i in range(3))
        for tn, tile in (("ocean", ocean), ("land", land), ("forest", Tile(elev=4, mask=0x200000))):
            d = tuple(yields(tile, special=sp)[i] - yields(tile)[i] for i in range(3))
            mat["%s/s%d" % (tn, sp)] = d
            if d != want:
                ok = False
    rows.append("g7 bonus alpha row=%s full delta matrix=%s" % (bonus_row, mat))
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


def suite_digest():
    """Digest of all gate verdicts + rows, used by the mutant harness NO-OP control."""
    out = []
    for name, fn in [("G0", gate_g0), ("G1", gate_g1), ("G2", gate_g2),
                     ("G3", gate_g3), ("G4", gate_g4), ("G5", gate_g5),
                     ("G6", gate_g6), ("G7", gate_g7), ("G8", gate_g8)]:
        ok, rows = fn()
        out.append("%s=%s" % (name, ok))
        out += rows
    return _digest(out)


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

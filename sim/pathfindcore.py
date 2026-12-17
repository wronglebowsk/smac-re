"""sim.pathfindcore - B86 movement pathfinder law (FUN_0058b1b0 + helpers).

Decoded clauses: shard_015.c:3710-4496 (FUN_0058b1b0), :3652-3707 (FUN_0058aff0),
:4499-4620 (FUN_0058c890), shard_014.c:28046-28107 (FUN_005832b0),
shard_014.c:29127-29265 (FUN_00584640).  A 44-B terrain record is indexed
(w/2)*y + (x>>1); x wraps mod w, y is bounds-checked only.  Costs are integer
1/16-move units: step = 16*mp + 8 (+downhill -1, road +scale, flag 0x10 fungus
+6*scale), tail key = 2*cost + (dir&1).  No /proc, no gdb, no game binary.
"""
import heapq

SCALE = 3                   # alpha #RULES[0] = 3 MP per tile
STEP_MP = 3                 # B25 measured step spend
MP_PER_TURN = 6             # B25 measured round budget
COST_SHIFT = 4              # iVar6*0x10
STEP_FLAT = 8               # + 8 per relaxed step
DOWNHILL = -1
FUNGUS_ADD = 6 * SCALE      # flag 0x10: DAT_0092a278 * 6
ZOC_100, ZOC_500, ZOC_2500 = 100, 500, 0x9C4
BASE_ENTRY_1000, BASE_ENTRY_3000 = 1000, 3000
REVERSE_PENALTY = 20 * SCALE
ROAD_BIT, TUBE_BIT, FUNGUS_BIT, FOREST_BIT, BASE_BIT = 0x4, 0x8, 0x20, 0x200000, 0x1
BASE_OWNED_BIT = 0x2
RING = ((1, -1), (2, 0), (1, 1), (0, 2), (-1, 1), (-2, 0), (-1, -1), (0, -2))
CENTER_RING = ((0, 0), (1, -1), (2, 0), (1, 1), (0, 2), (-1, 1), (-2, 0), (-1, -1), (0, -2))
FLAG_UNIFORM, FLAG_PASS, FLAG_NOFUNGUS, FLAG_CLAMP, FLAG_FUNGUS = 0x1, 0x2, 0x4, 0x8, 0x10
FLAG_BASEENTRY, FLAG_ZOC, FLAG_NOZOC = 0x40, 0x80, 0x200


class Rec(object):
    __slots__ = ("cat", "owner", "region", "presence", "cls5", "b7", "mask")

    def __init__(self, cat=0x60, owner=0xF, region=0, presence=0, cls5=0, b7=0xFF,
                 mask=0):
        self.cat, self.owner, self.region = cat & 0xE0, owner & 0xF, region & 0xFF
        self.presence, self.cls5, self.b7, self.mask = presence & 0xFF, cls5 & 0xFF, b7 & 0xFF, mask & 0xFFFFFFFF


class Grid(object):
    def __init__(self, width, height, recs=None):
        self.width, self.height = width, height
        self.ncols, self.cap = width // 2, (width // 2) * height
        self.recs = recs if recs is not None else [Rec() for _ in range(self.cap)]

    def idx(self, x, y):
        return self.ncols * y + ((x % self.width) >> 1)

    def rec(self, x, y):
        return self.recs[self.idx(x, y)]

    @classmethod
    def from_save(cls, path):
        from . import save as S
        sv = S.parse(path)
        recs = []
        for i in range((sv.width // 2) * sv.height):
            o = sv.grid_off + 44 * i
            d = sv.data
            recs.append(Rec(d[o] & 0xE0, d[o + 2] & 0xF, d[o + 3], d[o + 4], d[o + 5],
                            d[o + 7], int.from_bytes(d[o + 8:o + 12], "little")))
        return cls(sv.width, sv.height, recs)


def wrap_x(x, w):
    if x < 0:
        x += w
    elif w <= x:
        x -= w
    return x


class Unit(object):
    """Only the design fields the pathfinder reads: triad 0 land/1 sea/2 air."""

    def __init__(self, triad=0, plan=0, type=0, chassis=0, flags=0, mp_total=MP_PER_TURN,
                 facility_ok=False):
        self.triad, self.plan, self.type, self.chassis = triad, plan, type, chassis
        self.flags, self.mp_total, self.facility_ok = flags, mp_total, facility_ok

    @property
    def moves1(self):
        return self.mp_total == SCALE


def _rel(relations, a, b):
    if relations is None:
        return 0x1
    return relations(a, b)


def move_cost(grid, unit, faction, cx, cy, nx, ny, ignore_terrain=False, human_faction=3):
    """FUN_00584640: MP cost into (nx,ny) from (cx,cy)."""
    cur, nb = grid.rec(cx, cy), grid.rec(nx, ny)
    if cur.cat < 0x60:                                   # water source
        if (cur.mask & FUNGUS_BIT) and cur.cat == 0x40 and unit.triad == 1 and unit.type != 9 \
                and not (human_faction == faction):
            return 3 * SCALE
        return SCALE
    if nb.cat < 0x60:                                    # land -> water
        return SCALE
    if unit.triad == 0:                                  # land unit over land
        if (nb.mask & 9) and (cur.mask & 9) and faction != 0:
            return 0
        if ((cur.mask & 5) or ((cur.mask & FUNGUS_BIT) and faction > 0 and human_faction == faction)) \
                and (nb.mask & 5) and faction != 0:
            return 1
        if faction >= 0 and (human_faction == faction or faction == 0 or unit.type == 8) \
                and (nb.mask & FUNGUS_BIT):
            return 1
        if (cur.mask & 0x80) and (nb.mask & 0x80) and faction != 0:
            dx = abs(wrap_x(nx - cx, grid.width))
            if dx == 1 and abs(ny - cy) == 1:
                return 1
        c = SCALE
        if unit.chassis != 2 and not (unit.flags & 0x400):
            if ((cur.cls5 & 0xC0) > 0x40) and not ignore_terrain:
                c = 2 * SCALE
            if (cur.mask & FOREST_BIT) and not ignore_terrain:
                c += SCALE
            if faction != 0 and (nb.mask & FUNGUS_BIT) and not unit.facility_ok:
                if unit.plan not in (9, 12):
                    return c + 2 * SCALE
                return max(c, unit.mp_total)
        return c
    return SCALE


def road_bonus(grid, x, y):
    """FUN_005832b0: nonzero when the tile carries a road/magtube-style bonus."""
    t = grid.rec(x, y)
    if t.mask & 0x102000:
        return False
    if t.mask & 0x2000:
        return bool(t.mask & 0xC000000)
    if t.mask & 0x10000000:
        return True
    return False


def base_near(grid, x, y, faction, relations=None):
    """FUN_0058aff0: nonzero when (x,y) lacks a base and ring-neighbours a foreign base."""
    t = grid.rec(x, y)
    if (t.mask & BASE_BIT) == 0 or t.owner > 7:
        for ox, oy in RING:
            nx, ny = wrap_x(x + ox, grid.width), y + oy
            if not (0 <= ny < grid.height):
                continue
            nb = grid.rec(nx, ny)
            if nb.mask & BASE_OWNED_BIT:
                own = nb.owner
                if own < 8 and own != faction and ((nb.cat < 0x60) == (t.cat < 0x60)) \
                        and (_rel(relations, faction, own) & 0x11) == 0:
                    return own + 1
    return 0


def friendly_class(grid, x, y, mask):
    """Local_38/local_34: first centre-first ring hit of a presence bit; 1 centre, 2 ring."""
    for d, (ox, oy) in enumerate(CENTER_RING):
        if not (d == 0 or (d & 1)):
            continue
        nx, ny = wrap_x(x + ox, grid.width), y + oy
        if not (0 <= ny < grid.height):
            continue
        if grid.rec(nx, ny).presence & mask:
            return 1 if d == 0 else 2
    return 0


def zoc_sets(faction, relations, faction_present=None, human_faction=3):
    """Setup masks from the param_7&0x80 relation loop (shard_015.c:3778-3808)."""
    l40 = l3c = l24 = 0
    for f in range(1, 8):
        bits = _rel(relations, faction, f)
        if bits & 0xC00:
            continue
        b = 1 << f
        if (bits & 2) == 0:
            if (bits & 1) == 0:
                l40 |= b
        elif (bits & 4) == 0:
            l3c |= b
        elif bits & 0x10:
            if faction_present is None or (faction_present & b):
                l24 |= b
    return l40, l3c, l24


def zoc_owner_penalty(tile_b7, faction, sets, human_mask=0xFF, dat_985dac=1):
    """Owner-class penalty (shard_015.c:4061-4130): 100/500/2500/1000 classes."""
    l40, l3c, _l24 = sets
    bit = 1 << (tile_b7 & 0x1F)
    if (1 << faction) & bit:
        return 0
    if l40 & bit:
        pen = 2500 if dat_985dac >= 1 else 1000
    elif l3c & bit:
        pen = 1 if (human_mask & bit) else 100
    else:
        return 0
    return pen


def owner_adj_mult(grid, x, y, faction, relations=None):
    """Adjacent foreign-base multiplier (double per adjacent owned base)."""
    mult = 1
    for ox, oy in RING:
        nx, ny = wrap_x(x + ox, grid.width), y + oy
        if 0 <= ny < grid.height:
            t = grid.rec(nx, ny)
            if (t.mask & BASE_BIT) and (t.owner & 0xF) != 0 and t.owner != faction:
                mult *= 2
    return mult


def _can_pass(grid, unit, faction, x, y, flags, relations, start, dest):
    t = grid.rec(x, y)
    if flags & FLAG_PASS:
        if (t.mask & ROAD_BIT) == 0 and ((t.mask & BASE_BIT) == 0 or t.owner > 7):
            return False
    if (flags & FLAG_NOFUNGUS) and (t.mask & FUNGUS_BIT) and t.cat >= 0x40:
        return False
    if (x, y) in (start, dest):
        allowed = True
    elif unit.triad == 2:
        allowed = True
    elif unit.triad == 1:
        water = t.cat < 0x60
        allowed = water or ((t.mask & BASE_BIT) and t.owner < 8
                            and (t.owner == faction or (_rel(relations, faction, t.owner) & 1)))
    else:
        allowed = t.cat >= 0x60
    if not allowed:
        return False
    if faction >= 0 and not (flags & FLAG_NOZOC):
        if t.mask & BASE_OWNED_BIT:
            own = t.owner
            if own < 8 and own != faction and (_rel(relations, faction, own) & 1) == 0:
                return False
    return True


def _friendly_hit_d(grid, x, y, mask):
    for d, (ox, oy) in enumerate(CENTER_RING):
        nx, ny = wrap_x(x + ox, grid.width), y + oy
        if 0 <= ny < grid.height and (grid.rec(nx, ny).presence & mask):
            return d
    return None


def _step_add(grid, unit, faction, cx, cy, nx, ny, flags, relations, sets,
              human_faction, human_mask, dat_985dac, start_cls, dest, in_tail=False):
    if flags & FLAG_UNIFORM:
        return 1
    mc = move_cost(grid, unit, faction, cx, cy, nx, ny)
    if flags & FLAG_CLAMP and mc <= SCALE - 1:
        mc = SCALE - 1
    add = mc * (1 << COST_SHIFT) + STEP_FLAT
    cur, nb = grid.rec(cx, cy), grid.rec(nx, ny)
    if cur.cat < nb.cat:
        add += DOWNHILL
    if road_bonus(grid, nx, ny):
        add += SCALE
    if (not in_tail) and (flags & FLAG_FUNGUS) and (nb.mask & FUNGUS_BIT) and nb.cat > 0x3F:
        add += FUNGUS_ADD
    if (flags & FLAG_BASEENTRY) and faction > 0 and (nb.mask & BASE_OWNED_BIT) == 0:
        dx = abs(wrap_x(nx - dest[0], grid.width))
        dy = abs(ny - dest[1])
        if ((dx + dy) & 0xFFFFFFFE) >= 3:
            if base_near(grid, nx, ny, faction, relations):
                add += BASE_ENTRY_3000 if base_near(grid, cx, cy, faction, relations) \
                    else BASE_ENTRY_1000
    if (flags & FLAG_ZOC) and faction > 0:
        if (nb.mask & BASE_OWNED_BIT) == 0:
            pen = zoc_owner_penalty(nb.b7, faction, sets, human_mask, dat_985dac)
            if pen:
                add += pen * owner_adj_mult(grid, nx, ny, faction, relations)
        l40, l3c, l24 = sets
        if l24 and unit.plan in (9, 8):
            hit_d = _friendly_hit_d(grid, nx, ny, l24)
            if hit_d is not None:
                cur_cls = friendly_class(grid, cx, cy, l24)
                if hit_d == 0:
                    if start_cls[2] != 1:
                        add += ZOC_2500
                elif (hit_d & 1) == 0:
                    if cur_cls == 0 and start_cls[2] == 0:
                        add += ZOC_100
                else:
                    if start_cls[2] == 0 and cur_cls != 1:
                        add += ZOC_500
    return add


def cost_field(grid, unit, faction, start, dest, flags=0, relations=None,
               human_faction=3, human_mask=0xFF, dat_985dac=1, faction_present=None,
               last_dir=-1):
    """Port of FUN_0058b1b0 -> (direction 0..7 or -1, cost array, start bound)."""
    sx, sy = start
    dx_, dy_ = dest
    w, h, cap = grid.width, grid.height, grid.cap
    cost = [0] * cap
    qx, qy = [], []
    cost[grid.idx(dx_, dy_)] = 1
    qx.append(dx_)
    qy.append(dy_)
    count = 1
    head = 0
    bound = 2000000000
    sets = zoc_sets(faction, relations, faction_present, human_faction) \
        if (flags & FLAG_ZOC) and faction > 0 else (0, 0, 0)
    start_cls = (sx, sy, friendly_class(grid, sx, sy, sets[2]) if sets[2] else 0)
    while head < count and head < cap:
        x, y = qx[head], qy[head]
        head += 1
        c = cost[grid.idx(x, y)]
        if x == sx and y == sy:
            bound = c
            continue
        if c > bound:
            continue
        for ox, oy in RING:
            nx = wrap_x(x + ox, w)
            ny = y + oy
            if not (0 <= ny < h):
                continue
            if not _can_pass(grid, unit, faction, nx, ny, flags, relations, start, dest):
                continue
            add = _step_add(grid, unit, faction, x, y, nx, ny, flags, relations, sets,
                            human_faction, human_mask, dat_985dac, start_cls, dest)
            nc = c + add
            if nc < c + 1:
                nc = c + 1
            i = grid.idx(nx, ny)
            if cost[i] == 0 or nc < cost[i]:
                cost[i] = nc
                found = False
                for j in range(head, count):
                    if qx[j] == nx and qy[j] == ny and j < cap:
                        found = True
                        break
                if not found and count < cap:
                    qx.append(nx)
                    qy.append(ny)
                    count += 1
    best_dir, best = -1, 2000000000
    for d, (ox, oy) in enumerate(RING):
        nx, ny = wrap_x(sx + ox, w), sy + oy
        if not (0 <= ny < h):
            continue
        if (nx, ny) == (dx_, dy_):
            return d, cost, bound
        c = cost[grid.idx(nx, ny)]
        if c == 0:
            continue
        if not _can_pass(grid, unit, faction, nx, ny, flags, relations, start, dest):
            continue
        add = _step_add(grid, unit, faction, sx, sy, nx, ny, flags, relations, sets,
                        human_faction, human_mask, dat_985dac, start_cls, dest, in_tail=True)
        total = c + add
        if last_dir is not None and last_dir >= 0 and d == (last_dir ^ 4):
            total += REVERSE_PENALTY
        key = total * 2 + (d & 1)
        if key <= best:
            best, best_dir = key, d
    return best_dir, cost, bound


def field_heap(grid, unit, faction, start, dest, flags=0, relations=None,
               human_faction=3, human_mask=0xFF, dat_985dac=1, faction_present=None):
    """Independent reference: standard priority-queue Dijkstra over the same step law."""
    w, h, cap = grid.width, grid.height, grid.cap
    cost = [0] * cap
    sets = zoc_sets(faction, relations, faction_present, human_faction) \
        if (flags & FLAG_ZOC) and faction > 0 else (0, 0, 0)
    start_cls = (start[0], start[1],
                 friendly_class(grid, start[0], start[1], sets[2]) if sets[2] else 0)
    cost[grid.idx(*dest)] = 1
    pq = [(1, dest[0], dest[1])]
    while pq:
        c, x, y = heapq.heappop(pq)
        if c != cost[grid.idx(x, y)]:
            continue
        for ox, oy in RING:
            nx, ny = wrap_x(x + ox, w), y + oy
            if not (0 <= ny < h):
                continue
            if not _can_pass(grid, unit, faction, nx, ny, flags, relations, start, dest):
                continue
            add = _step_add(grid, unit, faction, x, y, nx, ny, flags, relations, sets,
                            human_faction, human_mask, dat_985dac, start_cls, dest)
            nc = max(c + add, c + 1)
            i = grid.idx(nx, ny)
            if cost[i] == 0 or nc < cost[i]:
                cost[i] = nc
                heapq.heappush(pq, (nc, nx, ny))
    return cost


def round_walk(grid, unit, faction, start, dest, flags=0, relations=None, last_dir=-1,
               human_faction=3, human_mask=0xFF, dat_985dac=1, faction_present=None,
               mp_budget=MP_PER_TURN, step_mp=STEP_MP, max_rounds=64):
    """Multi-step rounds: resolve a direction per step, spend step_mp, <= budget/round."""
    x, y = start
    rounds, steps, ld = [], [], last_dir
    for _ in range(max_rounds):
        if (x, y) == tuple(dest):
            break
        rsteps = []
        while len(rsteps) * step_mp + step_mp <= mp_budget:
            d, _cost, _b = cost_field(grid, unit, faction, (x, y), dest, flags, relations,
                                      human_faction, human_mask, dat_985dac,
                                      faction_present, ld)
            if d < 0:
                break
            ox, oy = RING[d]
            nx, ny = wrap_x(x + ox, grid.width), y + oy
            if not (0 <= ny < grid.height):
                break
            x, y, ld = nx, ny, d
            rsteps.append((d, x, y))
            steps.append((d, x, y))
            if (x, y) == tuple(dest):
                break
        if not rsteps:
            break
        rounds.append(rsteps)
    return {"start": tuple(start), "dest": tuple(dest), "rounds": rounds, "steps": steps,
            "end": (x, y), "arrived": (x, y) == tuple(dest)}

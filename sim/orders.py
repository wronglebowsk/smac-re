"""sim.orders - rung B54 (slice P13): unit orders - the alpha `#ORDERS` set applied by the
turn loop on top of B25 move + B43 order bytes (BUILD_SPINE.md **B54**).

Accept: python3 -u -m sim.orders -> PASS B54: n/n gates  digest <hex>
        writes evidence/b54_orders.txt

The alpha `#ORDERS` table (9 rows) is the MENU/hotkey table, NOT the unit-record +17 enum
(ORDERS.md section 4): every row maps to its issuer law and order byte(s).  The terraform
family is bytes 4..0x17 = #TERRAIN index + 4.  The turn loop applies each byte per round:
hold/sentry/convoy stay put, Move/Explore walk with the B7/B25 MP economy (3 MP/step,
6 MP/round, parity-preserving table steps, x wrap), terraform orders accumulate +2 work/round
through the B47 ladder.

NO /proc, NO gdb, NO Wine, NO game-binary load.
"""
import glob
import hashlib
import json
import os
import re
from collections import Counter

from . import save as sosave
from . import terrain as T
from . import units as U

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALPHA = os.path.join(ROOT, "data", "alpha.json")
EVID = os.path.join(ROOT, "evidence")
TRACES = os.path.join(ROOT, "evidence", "trace_*.jsonl")
SAVES = os.path.join(ROOT, "programs", "saves", "*.SAV")

# alpha #ORDERS row -> (name, hotkey, model kind, order byte).  Row index is the menu index.
ROWS = (
    ("No Orders", "-", "none", 0),
    ("Sentry/Board Transport", "L", "sentry", 1),
    ("Hold", "H", "hold", 2),
    ("Convoy", "O", "convoy", 3),
    ("Move to", "G", "move_to", 0x18),
    ("Move", ">", "move", 0x19),
    ("Explore", "/", "explore", 0),
    ("Road to", "r", "road_to", 0x1b),
    ("Tube to", "t", "tube_to", 0x1c),
)
ORDER_BYTE = {"none": 0, "sentry": 1, "hold": 2, "convoy": 3, "move_to": 0x18,
              "move": 0x19, "explore": 0, "road_to": 0x1b, "tube_to": 0x1c}
EXPLORE_FLAG = 0x4000
TERRAFORM_BASE = 4
# recorded live transitions: alpha hotkey (lowercased) -> verified trace key, name
LIVE = (("sentry", "l", "sentry"), ("hold", "h", "hold"), ("move_to", "g", "move-to-base"))
# ORDERS.md section 12: the 21 dx/dy pairs at 0x67850c/0x678990 (centre (0,0) dropped: every
# pair preserves (x+y) parity, so a queued MOVE can only arrive at its start tile's parity).
STEP_TABLE = ((1, -1), (2, 0), (1, 1), (0, 2), (-1, 1), (-2, 0), (-1, -1), (0, -2),
              (2, -2), (2, 2), (-2, 2), (-2, -2), (1, -3), (3, -1), (3, 1), (1, 3),
              (-1, 3), (-3, 1), (-3, -1), (-1, -3))
RECORDED_ORDER_BYTES = {5: 0x9, 6: 0xA, 10: 0xE, 16: 0x14}
LEGAL_BYTE = set((0, 1, 2, 3, 0x18, 0x19, 0x1B, 0x1C)) | set(range(4, 0x18))
EXTRA_BYTE = 0x58          # 0x18 | 0x40, observed on a move-ordered native-life unit (UNMODELED)
SAVE_UNITS = 269           # measured +17 census: 68+67+67+67 unit records over the 4 tracked saves


def _digest(rows):
    h = hashlib.sha256()
    for r in rows:
        h.update(r.encode("utf-8"))
        h.update(b"\n")
    return h.hexdigest()[:16]


def _line(ok, g, text):
    return "%s   %s %s" % ("ok" if ok else "BAD", g, text)


class OrderUnit(U.Unit):
    """A unit with B25/B7 movement + the +17 order byte, legs, flags and terraform accum."""

    def __init__(self, i, x, y, width=80, height=80, byte=0, flags=0, legs=None, tile=None):
        U.Unit.__init__(self, i, x, y, spent=0)
        self.width, self.height = width, height
        self.byte, self.flags = byte, flags
        self.legs = list(legs or [])
        self.accum = 0
        self.dir = 1
        self.last = None
        self.tile = tile if tile is not None else T.Tile()

    def issue(self, kind, **kw):
        """Issue an order from the alpha menu: sets the byte/flags/legs the live key writes.

        An explicit order replaces the previous order state, so the explore flag (0x4000)
        does not survive a new issue (model: byte-clearing on arrival must not re-enter
        explore; DECLARED in the rung)."""
        self.flags = 0
        if kind == "terraform":
            tile = kw.get("tile", self.tile)
            mode = T.remap_issue(kw["mode"], tile, kw.get("techs", ("Magnets", "EcoEng2")))
            self.byte = (mode + TERRAFORM_BASE) & 0xFF
            self.tile, self.accum, self.last = tile, 0, mode
            return self.byte
        if kind == "explore":
            self.byte, self.flags = 0, EXPLORE_FLAG
        elif kind == "move_to":
            self.byte, self.legs = ORDER_BYTE["move_to"], [tuple(kw["dest"])]
        elif kind == "move":
            self.byte, self.dir = ORDER_BYTE["move"], kw.get("dir", 1)
        else:
            self.byte = ORDER_BYTE[kind]
        return self.byte

    def _dist(self, x, y, tx, ty):
        """Wrapped-x Manhattan distance (the map's x axis is cyclic; y is not)."""
        dx = abs(x - tx)
        dx = min(dx, self.width - dx)
        return dx + abs(y - ty)

    def _walk(self, dest):
        tx, ty = dest
        moved = []
        while self.can_act():
            if (self.x, self.y) == (tx, ty):
                break
            cur = self._dist(self.x, self.y, tx, ty)
            best = None
            for dx, dy in STEP_TABLE:
                nx = U.wrap_x(self.x + dx, self.width)
                ny = self.y + dy
                if not U.y_in_bounds(ny, self.height):
                    continue
                d = self._dist(nx, ny, tx, ty)
                if best is None or d < best[0]:
                    best = (d, nx, ny)
            if best is None or best[0] >= cur:
                break
            self.x, self.y = best[1], best[2]
            self.spent += U.STEP_MP
            moved.append((self.x, self.y))
        return moved

    def apply_round(self, unexplored=None):
        """Execute one round of the current order. Returns a small event dict."""
        b = self.byte
        if b == 0:
            if self.flags & EXPLORE_FLAG and unexplored:
                tgt = min(unexplored, key=lambda t: (abs(t[0] - self.x) + abs(t[1] - self.y), t))
                moved = self._walk(tgt)
                hit = (self.x, self.y) == tuple(tgt)
                if hit or (self.x, self.y) in unexplored:
                    self.flags &= ~EXPLORE_FLAG
                return {"moved": moved, "explored": hit}
            return {"moved": []}
        if b in (1, 2, 3):
            return {"moved": []}                 # sentry / hold / convoy stay put (model)
        if b == ORDER_BYTE["move_to"]:
            dest = self.legs[-1] if self.legs else None
            if dest is None:
                return {"moved": []}
            moved = self._walk(dest)
            arrived = (self.x, self.y) == tuple(dest)
            if arrived:
                self.byte = 0
            return {"moved": moved, "arrived": arrived}
        if b == ORDER_BYTE["move"]:
            moved = []
            while self.can_act():
                dx, dy = U.delta(self.dir)
                ny = self.y + dy
                if not U.y_in_bounds(ny, self.height):
                    break
                self.x, self.y = U.wrap_x(self.x + dx, self.width), ny
                self.spent += U.STEP_MP
                moved.append((self.x, self.y))
            return {"moved": moved}
        if TERRAFORM_BASE <= b <= 0x17:
            mode = b - TERRAFORM_BASE
            self.accum, done, self.tile = T.step(self.accum, mode, self.tile, 2)
            if done:
                self.byte = 0
            return {"completed": done, "accum": self.accum}
        return {"moved": []}                     # road_to/tube_to execution UNMODELED


def run_turns(units, rounds, unexplored=None):
    """A turn loop: refresh MP (0x51f730), then execute each unit's order for the round."""
    trace = []
    for r in range(rounds):
        for u in units:
            u.spent = 0
        snaps = []
        for u in units:
            ev = u.apply_round(unexplored=unexplored)
            snaps.append((u.i, u.x, u.y, u.byte, u.flags, u.accum, u.spent,
                          bool(ev.get("arrived")), bool(ev.get("completed"))))
        trace.append(snaps)
    return trace


def gate_g0():
    tbl = json.load(open(ALPHA, encoding="utf-8"))["ORDERS"]
    mapped, bad = 0, []
    for i, (nm, hk, kind, by) in enumerate(ROWS):
        f = tbl[i]["fields"] if i < len(tbl) else []
        if (len(tbl) == 9 and len(f) >= 2 and f[0] == nm and f[1] == hk
                and kind in ORDER_BYTE and ORDER_BYTE[kind] == by):
            mapped += 1
        else:
            bad.append(i)
    # rows 4..8 are NOT their own byte (the menu index is not the enum)
    naive = [i for i in range(4, 9) if ROWS[i][3] == i]
    enc = set((r[3], EXPLORE_FLAG if r[2] == "explore" else 0) for r in ROWS)
    ok = (mapped == 9 and not bad and not naive and len(enc) == 9)
    d = _digest([repr(r) for r in ROWS])
    rows = [
        "    mapped %d/9 alpha rows: %s" % (mapped, " ".join(
            "%d:%s=%s(0x%x)" % (i, r[0], r[2], r[3]) for i, r in enumerate(ROWS))),
        "    rows 4..8 byte!=row-index: %s; distinct encodings %d/9; mapping digest %s" % (
            not naive, len(enc), d),
        _line(ok, "G0", "every alpha #ORDERS row mapped to its issuer law + order byte "
              "(rows 0-3 bytes 0/1/2/3; 4->0x18,5->0x19,6->byte0|0x4000,7->0x1b,8->0x1c; "
              "row index != byte for 4..8)"),
    ]
    return ok, rows


def _load_transitions():
    out = []
    for p in sorted(glob.glob(TRACES)):
        rel = os.path.relpath(p, ROOT)
        with open(p, encoding="utf-8", errors="replace") as fh:
            for ln, line in enumerate(fh, 1):
                if "order_name" not in line or '"verified": true' not in line:
                    continue
                try:
                    obj = json.loads(line)
                except ValueError:
                    continue
                for o in obj.get("orders") or []:
                    if (o.get("verified") is True
                            and o.get("order_name") in ("sentry", "hold", "move-to-base")):
                        out.append((rel, ln, o.get("key"), o.get("order_before"),
                                    o.get("order_after"), o.get("order_name")))
    return out


def gate_g1():
    tr = _load_transitions()
    want = {"sentry": (1, 291), "hold": (2, 3), "move_to": (24, 37)}
    rev = {"sentry": "sentry", "hold": "hold", "move-to-base": "move_to"}
    bad, counts = [], Counter()
    for rel, ln, key, before, after, name in tr:
        kind = rev[name]
        counts[kind] += 1
        exp_key = [k for kd, k, nm in LIVE if kd == kind][0]
        u = OrderUnit(0, 0, 0)
        issued = u.issue(kind, dest=(0, 0)) if kind == "move_to" else u.issue(kind)
        if not (key == exp_key and before == 0 and after == ORDER_BYTE[kind] == issued):
            bad.append((rel, ln, key, before, after, name))
    ok = (not bad and all(counts[k] == v[1] and ORDER_BYTE[k] == v[0]
                          for k, v in want.items()) and sum(counts.values()) == len(tr))
    rows = [
        "    recorded verified transitions %d: %s; mismatches %d" % (
            len(tr), dict(sorted(counts.items())), len(bad)),
        _line(ok, "G1", "all %d recorded verified live transitions match model issue(): "
              "sentry key l 0->1 (%d), hold key h 0->2 (%d), move-to-base key g 0->0x18 (%d)" % (
                  len(tr), counts["sentry"], counts["hold"], counts["move_to"])),
    ]
    return ok, rows


def gate_g2():
    modes = [m + TERRAFORM_BASE for m in range(20)]
    formula = all((m + TERRAFORM_BASE) & 0xFF == b for m, b in enumerate(modes)) and \
        min(modes) == 4 and max(modes) == 0x17
    rec = T._recorded_order_bytes()
    rec_ok = all(rec.get(m) == b for m, b in RECORDED_ORDER_BYTES.items()) and \
        all(v == (k + TERRAFORM_BASE) & 0xFF for k, v in rec.items())
    issued_ok = all(OrderUnit(0, 0, 0).issue("terraform", mode=m, tile=T.Tile()) == (m + TERRAFORM_BASE) & 0xFF
                    for m in range(20))
    census, tot_units, tot_bytes = {}, 0, 0
    bad_vals = Counter()
    for p in sorted(glob.glob(SAVES)):
        sv = sosave.parse(p)
        vals = Counter(sv.data[sv.units_off + i * 52 + 17] for i in range(sv.n_units))
        census[os.path.basename(p)] = {str(k): v for k, v in sorted(vals.items())}
        tot_units += sv.n_units
        tot_bytes += sum(vals.values())
        for v in vals:
            if v not in LEGAL_BYTE:
                bad_vals[v] += vals[v]
    unknown_ok = set(bad_vals) <= {EXTRA_BYTE}
    census_ok = (len(census) == 4 and tot_units == SAVE_UNITS and tot_bytes == SAVE_UNITS)
    ok = formula and rec_ok and issued_ok and unknown_ok and census_ok
    rows = [
        "    terraform modes 0..19 bytes %s..0x%x (mode+4=%s); recorded %s; saves %s; units %d bytes %d (want %d); unknown %s (0x58==0x18|0x40 %s)" % (
            hex(min(modes)), max(modes), [hex(b) for b in modes[:4]] + ["..."], rec,
            census, tot_units, tot_bytes, SAVE_UNITS, dict(bad_vals), EXTRA_BYTE == (0x18 | 0x40)),
        _line(ok, "G2", "order-byte enum: terraform family 4..0x17 == #TERRAIN index+4 (issue() 20/20=%s), "
              "recorded bytes m39a 0x9/m41a 0xa/m38a 0x14/m37b 0xe equal mode+4, save +17 census "
              "%d bytes from %d units over 4 saves legal (0x58 DECLARED)" % (issued_ok, tot_bytes, tot_units)),
    ]
    return ok, rows


def _replay_ladder(events, tile, mode, want):
    """Execute one recorded m37-m41 ladder through the ORDER executor (byte = mode+4)."""
    u = OrderUnit(0, 0, 0, tile=tile)
    issued = u.issue("terraform", mode=mode, tile=tile)
    ok = issued == (mode + TERRAFORM_BASE) & 0xFF
    if events:
        u.accum = events[0]["old"]
    for ev in events:
        if ev["old"] != u.accum:
            ok = False
        if T.threshold(mode, u.tile) != ev["thr"]:
            ok = False
        res = u.apply_round()
        if res.get("completed"):
            if not ev["complete"] or ev.get("new") != ev["thr"]:
                ok = False
        else:
            if ev["complete"] or res.get("accum") != ev["new"]:
                ok = False
    if (u.tile.elev, u.tile.mask) != want:
        ok = False
    return ok, u, issued


def gate_g3():
    lad = {fn: T._parse_ladders(fn) for fn in T._LADDER_FILES}
    tiles = {fn: T._tile_states(fn) for fn in T._TILE_FILES}
    rows, oks = [], []
    # raise 5->6: m38run2 (16,45,7) 10 events; raise 4->5: m37c2 (16,45,7) 5 events
    for fn, key, n_exp, old_exp in (
            ("evidence/m38run2_exec41.json", (16, 45, 7), 10, 4),
            ("evidence/m37c2_exec41.json", (16, 45, 7), 5, 14)):
        evs = lad[fn].get(key, [])
        ts = tiles[fn]
        want = ts[-1]
        ok, u, issued = _replay_ladder(evs, T.Tile(elev=ts[0][0], mask=ts[0][1]), 16, want)
        chain_ok = (len(evs) == n_exp and evs[0]["old"] == old_exp and evs[-1]["new"] == 24
                    and evs[-1]["thr"] == 24 and evs[-1]["complete"] is True)
        ok = ok and chain_ok
        oks.append(ok)
        rows.append("    %s mode 16 events=%d old->new=%s..%s issued=0x%x chain_ok=%s ok=%s final elev=%d mask=0x%x" % (
            fn, len(evs), evs[0]["old"] if evs else "-", evs[-1]["new"] if evs else "-",
            issued, chain_ok, ok, u.tile.elev, u.tile.mask))
    # road m39a (5,45,7) 2 events
    road = lad["evidence/m39a_gdb.log"].get((5, 45, 7), [])
    ts39 = tiles["evidence/m39a_issue.json"]
    want39 = (ts39[-1][0], T._tile_mask_hex("evidence/m39a_issue.json"))
    ok3, u3, i3 = _replay_ladder(road, T.Tile(elev=ts39[0][0], class5=1, mask=ts39[0][1]), 5, want39)
    chain3 = (len(road) == 2 and road[-1]["new"] == 4 and road[-1]["thr"] == 4 and road[-1]["complete"] is True)
    ok3 = ok3 and chain3
    oks.append(ok3)
    rows.append("    road m39a mode 5 events=%d issued=0x%x chain_ok=%s ok=%s mask 0x%x->0x%x (want 0x%x)" % (
        len(road), i3, chain3, ok3, ts39[0][1], u3.tile.mask, want39[1]))
    # mag tube m41a + m41b (6,45,7) 4 events
    mag = lad["evidence/m41a_gdb.log"].get((6, 45, 7), []) + lad["evidence/m41b_gdb.log"].get((6, 45, 7), [])
    ts41 = tiles["evidence/m41a_issue.json"]
    want41 = tiles["evidence/m41b_exec41.json"][-1]
    ok4, u4, i4 = _replay_ladder(mag, T.Tile(elev=ts41[0][0], class5=1, mask=ts41[0][1]), 6, want41)
    chain4 = (len(mag) == 4 and mag[-1]["new"] == 8 and mag[-1]["thr"] == 8 and mag[-1]["complete"] is True)
    ok4 = ok4 and chain4
    oks.append(ok4)
    rows.append("    magtube m41a+m41b mode 6 events=%d issued=0x%x chain_ok=%s ok=%s mask 0x%x->0x%x (want 0x%x)" % (
        len(mag), i4, chain4, ok4, ts41[0][1], u4.tile.mask, want41[1]))
    ok = all(oks) and len(road) == 2 and len(mag) == 4
    rows.append(_line(ok, "G3", "m37-m41 terraform ladder parity through the order executor: "
                      "mode+4 byte issued, +2 work/round, threshold and final tile equal the records"))
    return ok, rows


def _loop_setup():
    us = [OrderUnit(0, 10, 10)]
    for i, kind in ((1, "sentry"), (2, "hold"), (3, "convoy")):
        u = OrderUnit(i, 20 + 2 * (i - 1), 42)
        u.issue(kind)
        us.append(u)
    u = OrderUnit(4, 22, 42); u.issue("move_to", dest=(28, 42)); us.append(u)
    u = OrderUnit(5, 28, 43); u.issue("move_to", dest=(28, 42)); us.append(u)
    u = OrderUnit(6, 26, 42); u.issue("explore"); us.append(u)
    u = OrderUnit(7, 30, 42, tile=T.Tile(elev=6, class5=1, mask=0x108002))
    u.issue("terraform", mode=5, tile=u.tile); us.append(u)
    u = OrderUnit(8, 0, 42); u.issue("move_to", dest=(78, 42)); us.append(u)
    u = OrderUnit(9, 10, 42); u.issue("move", dir=1); us.append(u)
    # cross-seam route: wrapped shortest path 76->78->0->2->4 needs 4 steps; direct path 36 steps
    u = OrderUnit(10, 76, 42); u.issue("move_to", dest=(4, 42)); us.append(u)
    # explore then move_to: the explore flag must not survive the new issue and re-activate on arrival
    u = OrderUnit(11, 30, 44); u.issue("explore"); u.issue("move_to", dest=(32, 44)); us.append(u)
    return us


def gate_g4():
    us = _loop_setup()
    start = {u.i: (u.x, u.y, u.byte) for u in us}
    tr = run_turns(us, 4, unexplored={(28, 42)})
    # per-unit series: (x, y, byte, flags, accum, spent, arrived, completed) by round
    pos = {u.i: idx for idx, u in enumerate(us)}
    s = {u.i: [tr[r][pos[u.i]][1:] for r in range(len(tr))] for u in us}
    ok = True
    # idle/sentry/hold/convoy never move and keep their byte
    for i in (0, 1, 2, 3):
        if any((row[0], row[1], row[2]) != start[i] for row in s[i]):
            ok = False
    # move_to 3-step route: two steps round 0 (6 MP), arrives round 1 and clears
    if not (s[4][0][0:2] == (26, 42) and s[4][0][2] == 0x18 and s[4][0][5] == 6 and not s[4][0][6]
            and s[4][1][0:2] == (28, 42) and s[4][1][2] == 0 and s[4][1][6]
            and all(s[4][r][0:2] == (28, 42) for r in (2, 3))):
        ok = False
    # parity mismatch never arrives
    if any(r[6] for r in s[5]) or any((r[0], r[1]) != (28, 43) for r in s[5]):
        ok = False
    # explore reaches the unexplored tile in round 0 and clears the flag
    if not (s[6][0][0:2] == (28, 42) and s[6][0][3] == 0 and s[6][1][0:2] == (28, 42)):
        ok = False
    # terraform road: r0 accum 2 mask 0x108002 byte 9; r1 completes mask 0x108006 byte 0
    u7 = [u for u in us if u.i == 7][0]
    if not (s[7][0][4] == 2 and not s[7][0][7] and u7.tile.mask == 0x108006 and u7.byte == 0):
        ok = False
    # wrap move to x=78 in one step; dir move 2 steps/round; budget <= 6
    if not (s[8][0][0:2] == (78, 42) and s[8][0][6] and s[8][0][2] == 0):
        ok = False
    if not ([tuple(r[0:2]) for r in s[9]] == [(14, 42), (18, 42), (22, 42), (26, 42)]
            and all(r[5] == 6 for r in s[9])):
        ok = False
    # cross-seam wrapped route: round 0 ends at (0,42) (2 steps), round 1 arrives at (4,42)
    if not (s[10][0][0:2] == (0, 42) and s[10][0][2] == 0x18 and s[10][0][5] == 6 and not s[10][0][6]
            and s[10][1][0:2] == (4, 42) and s[10][1][2] == 0 and s[10][1][6]
            and all(s[10][r][0:2] == (4, 42) for r in (2, 3))):
        ok = False
    # explore flag cleared by a new issue: move_to arrives (32,44), later rounds stay there
    if not (s[11][0][0:2] == (32, 44) and s[11][0][2] == 0 and s[11][0][3] == 0
            and all(s[11][r][0:2] == (32, 44) and s[11][r][3] == 0 for r in (1, 2, 3))):
        ok = False
    if any(r[5] > U.MP_PER_TURN for i in s for r in s[i]):
        ok = False
    for i in s:
        par = (s[i][0][0] + s[i][0][1]) % 2
        if any((r[0] + r[1]) % 2 != par for r in s[i]):
            ok = False
    d = _digest(["%d:%s" % (i, s[i]) for i in sorted(s)])
    rows = [
        "    units=%d rounds=%d move3-step=%s parity-unit=%s explore=%s terr-mask=0x%x dir=%s seam=%s stale=%s trace-digest=%s" % (
            len(us), len(tr), [(s[4][r][0:2], s[4][r][5], s[4][r][6]) for r in range(2)],
            [(s[5][r][0:2], s[5][r][6]) for r in (0, 3)], s[6][0][0:2], u7.tile.mask,
            [tuple(s[9][r][0:2]) for r in range(4)],
            [tuple(s[10][r][0:2]) for r in range(2)],
            [(s[11][r][0:2], s[11][r][3]) for r in (0, 1)], d),
        _line(ok, "G4", "turn loop: idle/sentry/hold/convoy stay; move-to-base 2 steps/round (6 MP) "
              "arrives round 2 clears; odd-parity dest never arrives; wrap x 0->78 and seam route 76->4 "
              "round 2; explore reaches+clears; new issue clears the explore flag; terraform road "
              "2 work/round completes at 4 work -> mask 0x108006; parity + budget held"),
    ]
    return ok, rows


G5_ANCHOR = "75c70f4ec74e58a7"  # pinned digest of the raw recorded ladder events + tile states (see _raw_anchor)


def _raw_anchor():
    """Independent anchor: raw recorded ladder events + tile states, parsed straight from evidence."""
    lad = {fn: T._parse_ladders(fn) for fn in T._LADDER_FILES}
    tiles = {fn: T._tile_states(fn) for fn in T._TILE_FILES}
    items = []
    for fn, key in (("evidence/m38run2_exec41.json", (16, 45, 7)),
                    ("evidence/m37c2_exec41.json", (16, 45, 7)),
                    ("evidence/m39a_gdb.log", (5, 45, 7)),
                    ("evidence/m41a_gdb.log", (6, 45, 7)),
                    ("evidence/m41b_gdb.log", (6, 45, 7))):
        evs = lad.get(fn, {}).get(key, [])
        items.append("%s|%s|%s" % (fn, key, [(e["old"], e["new"], e["thr"], e["complete"]) for e in evs]))
    for fn in T._TILE_FILES:
        items.append("%s|%s" % (fn, tiles.get(fn)))
    return _digest(items), items


def gate_g5():
    ok_a, rows_a = gate_g3()
    rows_b = gate_g3()[1]
    a1, items = _raw_anchor()
    a2, _ = _raw_anchor()
    da, db = _digest(rows_a), _digest(rows_b)
    ok = ok_a and rows_a == rows_b and da == db and a1 == a2 == G5_ANCHOR
    rows = [
        "    raw anchor digest %s / %s pinned %s items=%d (recorded events + tile states)" % (
            a1, a2, G5_ANCHOR, len(items)),
        "    anchors digest %s / %s rows=%d" % (da, db, len(rows_a)),
        _line(ok, "G5", "raw recorded ladder anchor %s == pinned literal (read twice) and gate rows "
              "digest %s reproduced on a second fresh replay" % (a1, da)),
    ]
    return ok, rows


HEAD = ["B54  unit orders - alpha #ORDERS set applied by the turn loop (B25 move + B43 order bytes)"]
DECLARED = ("DECLARED UNMODELED: sentry patrol, convoy/road-to/tube-to execution beyond issue, "
            "explore target policy, 0x40 order bit (0x58), +28 hold sub-mode, flags reset on issue, "
            "AI/UI order choice")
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
        ("PASS B54: %d/%d gates  digest %s" if pass_ok else "FAIL B54: %d/%d gates  digest %s")
        % (n_ok if same else 0, n_all, d1),
        DECLARED,
    ]
    if not os.environ.get("B54_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "b54_orders.txt"), "w") as fh:
            fh.write("\n".join(out) + "\n")
    print("\n".join(out))
    return 0 if pass_ok else 1


if __name__ == "__main__":
    import sys
    sys.exit(main(sys.argv[1:]))

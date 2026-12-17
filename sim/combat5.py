"""B98 combat batch 5 - the 0x6784a0-ring air-drop landing + damage-calc tail
of FUN_004cf4c0 and the full FUN_004fe310 base-factor 2/3/4 arms.

All arms are ported from ghidra_out/shard_012.c: FUN_004fe310 (29462-29516),
FUN_004cf4c0 (1879-2200), FUN_004e34f0 (13250-13296), and the FUN_004febe0
call at 29997 ((&DAT_00933286)[iVar7], local_1c, local_18, param_2, param_1).
No box, no /proc, no gdb, no game-binary load.
"""
import hashlib
import os

from sim import combat4 as C4
from sim import combat as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence")
OUT = os.path.join(EVID, "b98_combat5.txt")

RING_DX = (1, 2, 1, 0, -1, -2, -1, 0)     # 0x6784a0, m248_region_values.txt:3
RING_DY = (-1, 0, 1, 2, 1, 0, -1, -2)     # 0x6784c4
REGRESS = {"b52": "2269ba678d88a622", "b69": "5867277359c94474",
           "b76": "e7b2e22816a2750a", "b85": "6bf7ba511743b5ee",
           "b92": "ca850e1e579de04b"}
TYPE_OFF = {"chassis": 0x24, "weapon": 0x25, "armor": 0x26,
            "reactor": 0x27, "cls": 0x2a}
RING_OWN = 100
RING_ALLIED = 0x44c
RING_ENEMY = 0x2b5c
DMG_ADD_MULT = 2
BASE_FACTOR4 = C4.base_factor


class World5(C4.World):
    """Combat world with the B98 supplied globals."""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.own_player = 0         # DAT_0091b5b4
        self.diplo_985ab8 = 0       # DAT_00985ab8
        self.bits_985b10 = 0        # DAT_00985b10
        self.allow_985ae8 = 0       # DAT_00985ae8 (0x80 bit)
        self.att_owner = -1         # param_1 when the attacker unit is absent


def ut5(cls=0, **kw):
    d = C4.ut(**kw)
    d["cls"] = cls
    return d


def psi_weapon(u):
    """Weapon record byte0 (0x92b950[weapon_idx*0x10]) < 0: alpha Psi -1."""
    return C4.wstr(u) < 0


def bf5_detail(att, defn, w):
    """FUN_004fe310 exact decode; returns (factor 2/3/4, arm tag)."""
    t = w.tile(defn["x"], defn["y"])
    if (t["b0"] & 0xe0) < 0x60:
        return 2, "sea"
    if (t["flags"] & 1) and (t["b2"] & 0xf) < 8:
        return 2, "base-nibble"
    b7c = w.base_985b7c_owner
    att_owner = att["owner"] if att is not None else w.att_owner
    if (t["flags"] & 0x20) and (t["b0"] & 0xe0) > 0x3f and att is not None:
        if att["owner"] == 0 or (b7c >= 0 and b7c == att["owner"]) \
                or (att["ut"]["tid"] < 0x40 and psi_weapon(att)):
            return 2, "clauseA"
    c = 1 if (t["b5"] & 0xc0) > 0x40 else 0
    if (t["flags"] & 0x20) and (t["b0"] & 0xe0) > 0x3f and c == 0:
        if C4.tri(defn) != 2 and (att is None or (
                (not psi_weapon(att) or att["ut"]["tid"] > 0x3f)
                and (b7c < 0 or b7c != att["owner"]))):
            if (b7c >= 0 and b7c == att_owner) or (
                    defn["ut"]["tid"] < 0x40 and psi_weapon(defn)):
                c = 2
            else:
                c = 1
    if (t["flags"] & 0x200000) and c == 0 and (att is None
                                               or C4.tri(att) == 0):
        c = 1
    return 2 + c, "c=%d" % c


def base_factor5(att, defn, w):
    return bf5_detail(att, defn, w)[0]


def febe0_5(att, defn, w, param_5=0):
    """combat4.febe0 with local_20 = FUN_004fe310 (B92 base_factor swapped)."""
    orig = C4.base_factor
    C4.base_factor = base_factor5
    try:
        return C4.febe0(att, defn, w, param_5)
    finally:
        C4.base_factor = orig


def _rand_stream(rng):
    if rng is None:
        return lambda: 0
    if callable(rng):
        return rng
    it = iter(rng)
    return lambda: next(it)


def _better(v, best):
    """FUN_004cf4c0 2129: strict `<` keeps the earlier ring index on ties."""
    return v < best


def _scan_own_ring(w, tx, ty, own):
    """FUN_004cf4c0 2044-2061: 8-ring scan for a tile with flags&3 and
    owner nibble == own_player."""
    for i in range(8):
        rx = _wrapx(RING_DX[i] + tx, w)
        ry = RING_DY[i] + ty
        if not (0 <= ry < w.map_h and 0 <= rx < w.map_w):
            continue
        rt = w.tile(rx, ry)
        if (rt["flags"] & 3) != 0 and (rt["b2"] & 0xf) < 8 \
                and (rt["b2"] & 0xf) == own:
            return True
    return False


def _is_foreign_base(b, u, w):
    """FUN_004cf4c0 2166: base exists, owner != dropper and not allied."""
    return b["owner"] != u["owner"] and not w.allied(u["owner"], b["owner"])


def _wrapx(x, w):
    if w.wrap:
        if x < 0:
            x += w.map_w
        elif x >= w.map_w:
            x -= w.map_w
    return x


def airdrop5(u, tx, ty, w, rng=None, marks=3):
    """FUN_004cf4c0 full tail: legality, friendly/allied predicates, the
    0x6784a0 8-ring arrival choice (_rand per in-bounds tile), flag 0x20,
    MP consume, target move and the post-landing damage/capture tail."""
    out = {"ok": False, "msg": None, "flags": u["uflags"], "mp": 0,
           "damage": u["damage"], "x": u["x"], "y": u["y"],
           "ring_index": None, "ring_scores": [], "captured": None,
           "drew": 0, "local_8": None, "local_14": None}
    dr = w.drop_range.get(u["owner"], 0)
    dx, dy = abs(u["x"] - tx), abs(u["y"] - ty)
    if w.wrap:
        if dx > w.wrap // 2:
            dx = w.wrap - dx
        if dy > w.wrap // 2:
            dy = w.wrap - dy
    if dr < ((dx + dy) >> 1):
        out["msg"] = "DROPRANGE"
        return out
    t = w.tile(tx, ty)
    if (t["b0"] & 0xe0) < 0x60:
        out["msg"] = "DROPSEA"
        return out
    if (t["flags"] & 2) and (t["b2"] & 0xf) < 8 \
            and (t["b2"] & 0xf) != u["owner"] \
            and not w.allied(u["owner"], t["b2"] & 0xf):
        out["msg"] = "DROPUNIT"
        return out
    if C4.wstr(u) == 0 and w.noncombat_block and w.noncombat_block(tx, ty):
        out["msg"] = "NONCOMDROP"
        return out
    if w.air_def and w.air_def(u["owner"], tx, ty):
        out["msg"] = "AIRDEFENSES"
        return out
    if (marks & 2) == 0:
        out["ok"] = True
        out["msg"] = "PREVIEW"
        return out
    own = w.own_player
    if u["owner"] == own:
        local_8 = 1
    elif (t["flags"] & 3) != 0 and (t["b2"] & 0xf) < 8 \
            and (t["b2"] & 0xf) == own:
        local_8 = 1
    elif w.allow_985ae8 & 0x80:
        local_8 = 1
    else:
        local_8 = 1 if _scan_own_ring(w, tx, ty, own) else 0
    if not local_8:
        local_14 = 0
    elif u["owner"] == own:
        local_14 = 1
    else:
        if not w.allied(u["owner"], own):
            local_14 = 1 if (w.diplo_985ab8 & 4) else 0
        else:
            local_14 = 1 if (w.diplo_985ab8 & 0x8000) else 0
    rnd = _rand_stream(rng)
    best_v, best_i = 999999, -1
    scores = []
    drew = 0
    for i in range(8):
        rx = _wrapx(RING_DX[i] + tx, w)
        ry = RING_DY[i] + ty
        if not (0 <= ry < w.map_h and 0 <= rx < w.map_w):
            continue
        r = rnd()
        drew += 1
        v = r % 10 + 0x32
        if i > 5 or i < 1:
            v = r % 10 + 0x19
        if i == 5 or i == 1:
            v -= 10
        rt = w.tile(rx, ry)
        val = v
        if (rt["flags"] & 3) != 0:
            ownr = rt["b2"] & 0xf
            if ownr < 8:
                if ownr == u["owner"]:
                    val = v + RING_OWN
                elif w.allied(u["owner"], ownr):
                    val = v + RING_ALLIED
                else:
                    val = v + RING_ENEMY
        scores.append((i, r, val))
        if _better(val, best_v):
            best_v, best_i = val, i
    out["ring_scores"], out["drew"] = scores, drew
    out["local_8"], out["local_14"] = local_8, local_14
    if best_i < 0:
        return out
    out["ring_index"] = best_i
    if local_8 and u["owner"] != own:
        out["msg"] = ("MADEAIRDROP" if dr <= w.threshold else "MADEORBITAL")
    u["uflags"] |= 0x20
    if C4.wstr(u) == 0:
        out["mp"] = 1
        u["uflags"] |= 0x100
    u["x"], u["y"] = tx, ty
    out["ok"] = True
    b = w.base_at(tx, ty)
    if b is None:
        rct = max(1, min(3, u["ut"]["reactor"]))
        cap = 1 if u["ut"].get("cls", 0) == 0x0c else 10 * rct
        dmg = u["damage"] + DMG_ADD_MULT * u["ut"]["reactor"]
        if dmg > cap - 1:
            dmg = cap - 1
        u["damage"] = dmg
        out["damage"] = dmg
    elif _is_foreign_base(b, u, w):
        if not ((1 << (u["owner"] & 0x1f)) & w.bits_985b10):
            out["mp"] = 1
            u["uflags"] |= 0x100
        u["damage"] = 0
        out["damage"] = 0
        out["captured"] = b["owner"]
        b["owner"] = u["owner"]
    out["flags"] = u["uflags"]
    out["x"], out["y"] = u["x"], u["y"]
    return out


# ---------------------------------------------------------------------------
# gates
# ---------------------------------------------------------------------------
def _line(ok, g, text):
    return "%s   %s %s" % ("ok" if ok else "BAD", g, text)


def _digest(rows):
    h = hashlib.sha256()
    for r in rows:
        h.update(r.encode("utf-8"))
        h.update(b"\n")
    return h.hexdigest()[:16]


def _shard(n=12):
    p = os.path.join(ROOT, "ghidra_out", "shard_%03d.c" % n)
    with open(p, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def _tile(b0=0x80, flags=0, b2=0, b5=0):
    return {"b0": b0, "b2": b2, "b5": b5, "flags": flags}


def _w(rng_drop=20, thr=3, own=1, **kw):
    w = World5(**kw)
    w.drop_range = {1: rng_drop}
    w.threshold = thr
    w.own_player = own
    w.map_w = 16
    w.map_h = 16
    return w


def _u(owner=1, weapon=1, reactor=1, damage=0, tid=0x40, chassis=0,
       cls=0, abilities=()):
    return C4.unit(owner, ut5(cls=cls, weapon=weapon, reactor=reactor,
                              tid=tid, chassis=chassis, abilities=abilities),
                   8, 8, damage=damage)


def gate_g0():
    s12 = _shard(12)
    from sim import units as UN
    f310 = C4._fn_body(s12, 0x4fe310)
    f4c0 = C4._fn_body(s12, 0x4cf4c0)
    a310 = ["DAT_00985b7c", "DAT_0092b950", "DAT_0092ae81", "DAT_0098adac",
            "0x200000", "& 0xe0) < 0x60", "& 0xf) < 8", "+ '\\x02'"]
    a4c0 = ["(&DAT_006784a0)", "(&DAT_006784c4)", "% 10 + 0x32",
            "% 10 + 0x19", "+ -10", "iVar15 + 100", "iVar15 + 0x44c",
            "iVar15 + 0x2b5c", "| 0x20;", "* '\\x02'", "== '\\f'",
            "s_MADEAIRDROP", "s_MADEORBITAL"]
    ev = os.path.join(ROOT, "evidence", "m248_region_values.txt")
    evt = open(ev, encoding="utf-8", errors="replace").read() \
        if os.path.exists(ev) else ""
    ev_ring = "[(1, -1), (2, 0), (1, 1), (0, 2), (-1, 1), (-2, 0), (-1, -1), (0, -2), (0, 0)]"
    a = C.alpha()
    wpn = [r["fields"] for r in a["WEAPONS"]]
    chs = [r["fields"] for r in a["CHASSIS"]]
    pln = a["PLANS"][12]["fields"]
    ok = (C4._fn_span(s12, 0x4fe310) == (29462, 29516)
          and C4._fn_span(s12, 0x4cf4c0) == (1879, 2200)
          and C4._fn_span(s12, 0x4e34f0) == (13250, 13296)
          and all(x in f310 for x in a310)
          and all(x in f4c0 for x in a4c0)
          and "FUN_004fe310((&DAT_00933286)[iVar7],local_1c,local_18,param_2,param_1)"
          in s12
          and RING_DX == UN.DIR_DX == (1, 2, 1, 0, -1, -2, -1, 0)
          and RING_DY == UN.DIR_DY == (-1, 0, 1, 2, 1, 0, -1, -2)
          and ev_ring in evt
          and wpn[12][2] == "-1" and wpn[12][0] == "Psi Attack"
          and [int(r[9]) for r in chs] == [0, 0, 0, 1, 1, 2, 2, 2, 2]
          and pln[0] == "Artifact"
          and TYPE_OFF == {"chassis": 0x24, "weapon": 0x25, "armor": 0x26,
                           "reactor": 0x27, "cls": 0x2a}
          )
    return ok, [
        "    spans fe310 %s cf4c0 %s e34f0 %s anchors %d/%d %d/%d ring %s "
        "alpha psi %s plan %s" % (
            C4._fn_span(s12, 0x4fe310), C4._fn_span(s12, 0x4cf4c0),
            C4._fn_span(s12, 0x4e34f0),
            sum(x in f310 for x in a310), len(a310),
            sum(x in f4c0 for x in a4c0), len(a4c0),
            RING_DX == UN.DIR_DX, wpn[12][2], pln[0]),
        _line(ok, "G0", "pins: FUN_004fe310/FUN_004cf4c0/FUN_004e34f0 spans + "
              "source anchors; 8-ring 0x6784a0/0x6784c4 == sim.units + "
              "evidence/m248_region_values.txt:3; type-record offsets +0x24.."
              "+0x2a; alpha Psi -1 / plan 12 Artifact / triad"),
    ]


def gate_g1():
    a1 = C4.unit(1, C4.ut(weapon=1), 0, 0)
    d1 = C4.unit(2, C4.ut(), 1, 0)
    tA = {(1, 0): _tile(0x80, flags=0x20)}
    r = []
    r.append(bf5_detail(a1, d1, World5(tiles={(1, 0): _tile(0x40)})) == (2, "sea"))
    r.append(bf5_detail(a1, d1, World5(tiles={(1, 0): _tile(0x80, flags=1, b2=3)}))
             == (2, "base-nibble"))
    r.append(bf5_detail(C4.unit(0, C4.ut(), 0, 0), d1, World5(tiles=tA))
             == (2, "clauseA"))
    w = World5(tiles=tA)
    w.base_985b7c_owner = 1
    r.append(bf5_detail(a1, d1, w) == (2, "clauseA"))
    r.append(bf5_detail(C4.unit(1, C4.ut(weapon=12, tid=0x3f), 0, 0), d1,
                        World5(tiles=tA)) == (2, "clauseA"))
    r.append(bf5_detail(C4.unit(1, C4.ut(weapon=12, tid=0x40), 0, 0), d1,
                        World5(tiles=tA)) == (3, "c=1"))
    r.append(bf5_detail(a1, C4.unit(2, C4.ut(weapon=12, tid=0x3f), 1, 0),
                        World5(tiles=tA)) == (4, "c=2"))
    r.append(bf5_detail(a1, C4.unit(2, C4.ut(weapon=12, tid=0x40), 1, 0),
                        World5(tiles=tA)) == (3, "c=1"))
    r.append(bf5_detail(a1, C4.unit(2, C4.ut(chassis=5), 1, 0),
                        World5(tiles=tA)) == (2, "c=0"))
    r.append(bf5_detail(a1, d1, World5(tiles={(1, 0): _tile(0x80, b5=0x80)}))
             == (3, "c=1"))
    r.append(bf5_detail(a1, d1, World5(tiles={(1, 0): _tile(0x80, flags=0x200000)}))
             == (3, "c=1"))
    r.append(bf5_detail(C4.unit(1, C4.ut(chassis=5), 0, 0), d1,
                        World5(tiles={(1, 0): _tile(0x80, flags=0x200000)}))
             == (2, "c=0"))
    wdiv = World5(tiles=tA, bases=[{"x": 1, "y": 0, "owner": 1, "fac": 0}])
    r.append(C4.base_factor(a1, d1, wdiv) == 2
             and bf5_detail(a1, d1, wdiv)[0] == 3)
    wdiv2 = World5(tiles=tA, bases=[{"x": 1, "y": 0, "owner": 2, "fac": 0}])
    r.append(C4.base_factor(a1, d1, wdiv2) == 4
             and bf5_detail(a1, d1, wdiv2)[0] == 3)
    # attacker absent: clause B runs, def non-psi -> c=1 (3); b7c == att_owner -> 4
    r.append(bf5_detail(None, d1, World5(tiles=tA)) == (3, "c=1"))
    wnull = World5(tiles=tA)
    wnull.base_985b7c_owner = 1
    wnull.att_owner = 1
    r.append(bf5_detail(None, d1, wnull) == (4, "c=2"))
    r.append(bf5_detail(None, d1, World5(tiles={(1, 0): _tile(0x80, flags=0x200000)}))
             == (3, "c=1"))
    ok = all(r)
    return ok, [
        "    arms %s" % "".join("1" if x else "0" for x in r),
        _line(ok, "G1", "FUN_004fe310 arms: sea, base nibble, clause A "
              "(owner 0 / 985b7c owner / native psi tid<0x40), tid 0x40 psi "
              "control, clause B defender native psi -> 4 vs 3, air defender "
              "skips, b5 0x40 c=1, clause C land 3 / air 2, attacker-absent "
              "clause B/C; B92 base_factor diverges (2/4 vs true 3) on the "
              "985b7c base rows"),
    ]


def gate_g2():
    att2 = C4.unit(1, C4.ut(chassis=1, weapon=1), 0, 0)
    tA = {(1, 0): _tile(0x80, flags=0x20)}
    d4 = C4.unit(2, C4.ut(weapon=12, tid=0x3f), 1, 0)
    d3 = C4.unit(2, C4.ut(weapon=12, tid=0x40), 1, 0)
    d2 = C4.unit(2, C4.ut(), 1, 0)
    w4 = World5(rules={26: 25}, tiles=tA)
    w3 = World5(rules={26: 25}, tiles=tA)
    w2 = World5(rules={26: 25})
    d0 = C4.base_defense(d2, att2, w2, 0, 0)
    ap26 = (d0 * 125) // 100
    r4 = febe0_5(att2, d4, w4)
    r3 = febe0_5(att2, d3, w3)
    r2 = febe0_5(att2, d2, w2)
    f4 = [f[0] for f in r4["fired"]]
    f3 = [f[0] for f in r3["fired"]]
    f2 = [f[0] for f in r2["fired"]]
    ok = (r4["d"] == 2 * 4 * ap26 and r3["d"] == 2 * 3 * ap26
          and r2["d"] == 2 * 2 * d0
          and 26 in f4 and r4["msgs"]["def"] == [100]
          and 26 in f3 and r3["msgs"]["def"] == [50]
          and 26 not in f2 and not r2["msgs"]["def"]
          and 25 in f2 and 25 not in f4 and 25 not in f3
          and C4.base_factor is BASE_FACTOR4)
    return ok, [
        "    d0=%d d4=%d d3=%d d2=%d fired %s/%s/%s md %s/%s/%s restore=%s" % (
            d0, r4["d"], r3["d"], r2["d"], f4, f3, f2,
            r4["msgs"]["def"], r3["msgs"]["def"], r2["msgs"]["def"],
            C4.base_factor is BASE_FACTOR4),
        _line(ok, "G2", "febe0_5: factor 4 -> d=2*4*ap(d0,26) + md 100, factor "
              "3 -> d=2*3*ap(d0,26) + md 50, factor 2 -> d=2*2*d0 with row 25 "
              "fired and row 26 (needs local_20>2) not fired, rows 25 off for "
              "3/4; B92 base_factor restored"),
    ]


def gate_g3():
    empty = {}
    r0 = airdrop5(_u(weapon=14), 8, 8, _w(tiles=empty), rng=[0] * 8)
    scores = [s[2] for s in r0["ring_scores"]]
    seq = airdrop5(_u(weapon=14), 8, 8, _w(tiles=empty),
                   rng=[9, 9, 9, 9, 9, 9, 0, 0])
    edge = airdrop5(_u(weapon=14), 0, 0, _w(tiles={}), rng=[0] * 8)
    wr = _w(tiles={})
    wr.wrap = 16
    wrapped = airdrop5(_u(weapon=14), 0, 8, wr, rng=[0] * 8)
    nwr = airdrop5(_u(weapon=14), 0, 8, _w(tiles={}), rng=[0] * 8)
    # own vs allied vs enemy base offsets on every ring tile
    t_e0 = {(8 + RING_DX[i], 8 + RING_DY[i]): _tile(0x80, flags=3,
            b2=(3 if i == 0 else 1)) for i in range(8)}
    w_e = _w(tiles=t_e0)
    re_ = airdrop5(_u(weapon=14), 8, 8, w_e, rng=[0] * 8)
    sc_e = [s[2] for s in re_["ring_scores"]]
    t_al = {(8 + RING_DX[i], 8 + RING_DY[i]): _tile(0x80, flags=3,
            b2=(3 if i == 0 else 2)) for i in range(8)}
    w_al = _w(tiles=t_al)
    w_al.allies = {(1, 2)}
    re2 = airdrop5(_u(weapon=14), 8, 8, w_al, rng=[0] * 8)
    sc_al = [s[2] for s in re2["ring_scores"]]
    ok = (scores == [25, 40, 50, 50, 50, 40, 25, 25] and r0["ring_index"] == 0
          and r0["drew"] == 8
          and seq["ring_index"] == 6
          and edge["drew"] == 3 and edge["ring_index"] == 1
          and wrapped["drew"] == 8 and nwr["drew"] == 5
          and sc_e[0] == 11125 and sc_e[1] == 140 and sc_e[6] == 125
          and re_["ring_index"] == 6
          and sc_al[0] == 11125 and sc_al[6] == 1125
          and re2["ring_index"] == 6)
    return ok, [
        "    scores %s idx %d seq idx %d edge drew %d/%d wrap drew %d/%d "
        "own %d ally %d enemy %d pick %d/%d" % (
            scores, r0["ring_index"], seq["ring_index"], edge["drew"],
            edge["ring_index"], wrapped["drew"], nwr["drew"], sc_e[1],
            sc_al[1], sc_e[0], re_["ring_index"], re2["ring_index"]),
        _line(ok, "G3", "8-ring 0x6784a0 scoring: classes 25/40/50 by index, "
              "strict-argmin tie keeps index 0, in-bounds-only _rand draws "
              "(edge 3/8), wrap restores 8/8, base offsets own +100 / allied "
              "+0x44c / enemy +0x2b5c (140/1125/11125) with argmin pick 6"),
    ]


def gate_g4():
    wb = _w(tiles={})
    d0 = airdrop5(_u(damage=0), 8, 8, wb, rng=[0] * 8)["damage"]
    d9 = airdrop5(_u(damage=9), 8, 8, wb, rng=[0] * 8)["damage"]
    d29 = airdrop5(_u(reactor=3, damage=29), 8, 8, wb, rng=[0] * 8)["damage"]
    d25 = airdrop5(_u(reactor=2, damage=25), 8, 8, wb, rng=[0] * 8)["damage"]
    c0 = airdrop5(_u(damage=0, cls=0x0c), 8, 8, wb, rng=[0] * 8)["damage"]
    c5 = airdrop5(_u(damage=5, cls=0x0c), 8, 8, wb, rng=[0] * 8)["damage"]
    wbf = _w(bases=[{"x": 8, "y": 8, "owner": 2, "fac": 0}])
    uf = _u(damage=0)
    rf = airdrop5(uf, 8, 8, wbf, rng=[0] * 8)
    wbf2 = _w(bases=[{"x": 8, "y": 8, "owner": 2, "fac": 0}])
    wbf2.bits_985b10 = 1 << 1
    rf2 = airdrop5(_u(damage=0), 8, 8, wbf2, rng=[0] * 8)
    wown = _w(bases=[{"x": 8, "y": 8, "owner": 1, "fac": 0}])
    ro = airdrop5(_u(damage=9), 8, 8, wown, rng=[0] * 8)
    wal = _w(bases=[{"x": 8, "y": 8, "owner": 2, "fac": 0}])
    wal.allies = {(1, 2)}
    ra = airdrop5(_u(damage=9), 8, 8, wal, rng=[0] * 8)
    # B92 comparison on the same foreign-base vector
    w92 = C4.World()
    w92.drop_range = {1: 20}
    w92.threshold = 3
    w92.map_w = 16
    w92.map_h = 16
    w92.bases = [{"x": 8, "y": 8, "owner": 2, "fac": 0}]
    r92 = C4.airdrop(_u(damage=0), 8, 8, w92)
    ok = ((d0, d9, d29, d25, c0, c5) == (2, 9, 29, 19, 0, 0)
          and rf["captured"] == 2 and rf["damage"] == 0
          and wbf.bases[0]["owner"] == 1 and uf["damage"] == 0
          and rf["mp"] == 1 and rf2["mp"] == 0
          and ro["damage"] == 9 and wown.bases[0]["owner"] == 1
          and ro["captured"] is None
          and ra["damage"] == 9 and wal.bases[0]["owner"] == 2
          and ra["captured"] is None
          and r92["damage"] == 2 and r92["msg"] == "MADEORBITAL")
    return ok, [
        "    dmg %d/%d/%d/%d cls12 %d/%d captured_from %s owner->%d mp %d/%d "
        "own %d ally %d B92 foreign-base dmg %d" % (
            d0, d9, d29, d25, c0, c5, rf["captured"], wbf.bases[0]["owner"],
            rf["mp"], rf2["mp"], ro["damage"], ra["damage"], r92["damage"]),
        _line(ok, "G4", "landing tail: no-base damage += 2*reactor clamped to "
              "cap-1 (2/9/29/19), class 0x0c cap 1 -> 0; foreign base captured "
              "(owner 2->1, damage 0, MP bit via DAT_00985b10 both ways); "
              "own/allied base unchanged; B92 foreign-base damage 2 is "
              "corrected to foreign-base capture at damage 0 (B92 inverted "
              "the no-base damage branch and the capture branch)"),
    ]


def gate_g5():
    # human dropper: local_8 = local_14 = 1, no message
    w = _w(tiles={})
    rh = airdrop5(_u(weapon=14), 8, 8, w, rng=[0] * 8)
    # AI dropper (owner 1, own_player 0): target tile is own base (flags 1)
    w2 = _w(own=0, tiles={(8, 8): _tile(0x80, flags=1, b2=0)})
    rt = airdrop5(_u(weapon=14), 8, 8, w2, rng=[0] * 8)
    # non-allied needs 985ab8 bit 4; allied needs bit 0x8000
    w3 = _w(own=0, tiles={(8, 8): _tile(0x80, flags=1, b2=0)})
    w3.diplo_985ab8 = 4
    rd4 = airdrop5(_u(weapon=14), 8, 8, w3, rng=[0] * 8)
    w4 = _w(own=0, tiles={(8, 8): _tile(0x80, flags=1, b2=0)})
    w4.diplo_985ab8 = 0x8000
    rd8 = airdrop5(_u(weapon=14), 8, 8, w4, rng=[0] * 8)
    w5 = _w(own=0, tiles={(8, 8): _tile(0x80, flags=1, b2=0)})
    w5.allies = {(0, 1)}
    ra0 = airdrop5(_u(weapon=14), 8, 8, w5, rng=[0] * 8)
    w6 = _w(own=0, tiles={(8, 8): _tile(0x80, flags=1, b2=0)})
    w6.allies = {(0, 1)}
    w6.diplo_985ab8 = 0x8000
    ra8 = airdrop5(_u(weapon=14), 8, 8, w6, rng=[0] * 8)
    # ring scan finds an own tile at (9,7) = ring index 0
    w7 = _w(own=0, tiles={(9, 7): _tile(0x80, flags=1, b2=0)})
    rr = airdrop5(_u(weapon=14), 8, 8, w7, rng=[0] * 8)
    # no own tile anywhere -> local_8 = 0, no message
    w8 = _w(own=0, tiles={})
    rn = airdrop5(_u(weapon=14), 8, 8, w8, rng=[0] * 8)
    # message selector: dr 2 <= thr 3 -> MADEAIRDROP
    w9 = _w(own=0, rng_drop=2, thr=3, tiles={(8, 8): _tile(0x80, flags=1, b2=0)})
    rmd = airdrop5(_u(weapon=14), 8, 8, w9, rng=[0] * 8)
    w10 = _w(own=0, rng_drop=4, thr=3, tiles={(8, 8): _tile(0x80, flags=1, b2=0)})
    rmo = airdrop5(_u(weapon=14), 8, 8, w10, rng=[0] * 8)
    # 985ae8 0x80 forces local_8=1
    w11 = _w(own=0, tiles={})
    w11.allow_985ae8 = 0x80
    r68 = airdrop5(_u(weapon=14), 8, 8, w11, rng=[0] * 8)
    # preview marks=1: no ring, no flag
    w12 = _w(tiles={})
    up = _u(weapon=14)
    rpv = airdrop5(up, 8, 8, w12, rng=[0] * 8, marks=1)
    ok = (rh["local_8"] == 1 and rh["local_14"] == 1 and rh["msg"] is None
          and (rh["flags"] & 0x20) and rh["mp"] == 1
          and rt["local_8"] == 1 and rt["local_14"] == 0
          and rt["msg"] == "MADEORBITAL" and rt["drew"] == 8
          and rd4["local_14"] == 1 and rd8["local_14"] == 0
          and ra0["local_14"] == 0 and ra8["local_14"] == 1
          and rr["local_8"] == 1 and rr["local_14"] == 0
          and rn["local_8"] == 0 and rn["local_14"] == 0
          and rn["msg"] is None and (rn["flags"] & 0x20)
          and rmd["msg"] == "MADEAIRDROP" and rmo["msg"] == "MADEORBITAL"
          and r68["local_8"] == 1
          and rpv["ok"] and rpv["msg"] == "PREVIEW" and rpv["drew"] == 0
          and not (rpv["flags"] & 0x20) and (up["x"], up["y"]) == (8, 8))
    return ok, [
        "    local8/14 human %s/%s AI tile %s/%s diplo %s/%s ally %s/%s "
        "ring %s/%s none %s/%s msgs %s/%s ae8 %s preview %s drew=%d" % (
            rh["local_8"], rh["local_14"], rt["local_8"], rt["local_14"],
            rd4["local_14"], rd8["local_14"], ra0["local_14"],
            ra8["local_14"], rr["local_8"], rr["local_14"], rn["local_8"],
            rn["local_14"], rmd["msg"], rmo["msg"], r68["local_8"],
            rpv["msg"], rpv["drew"]),
        _line(ok, "G5", "landing predicates + marks: human local_8/local_14=1 "
              "no msg; AI target-tile/ring-scan 985ae8 local_8; local_14 via "
              "985ab8 bit 4 (non-allied) / 0x8000 (allied); no own tile -> "
              "local_8=0 no msg but flag 0x20 set; MADEAIRDROP vs MADEORBITAL; "
              "preview marks&2==0 draws no rand and sets no flag"),
    ]


def gate_g6():
    base = [(n, fn) for n, fn in GATES if n != "G6"]
    g1, r1 = _measure_raw(base)
    g2, r2 = _measure_raw(base)
    ok = (g1 == g2 and r1 == r2 and _digest(r1) == _digest(r2))
    return ok, [
        "    determinism: two in-process measurements rows equal=%s digest "
        "%s == %s" % (r1 == r2, _digest(r1), _digest(r2)),
        _line(ok, "G6", "determinism: two in-process runs equal rows and digest"),
    ]


def gate_g7():
    from sim import combatrecord as R
    from sim import combat2 as B2
    from sim import combat3 as B3
    g52, r52 = C.measure()
    g69, r69 = R.measure()
    g76, r76 = B2.measure()
    g85, r85 = B3.measure()
    g92, r92 = C4.measure()
    d52, d69 = C._digest(r52), R._digest(r69)
    d76, d85 = B2._digest(r76), B3._digest(r85)
    d92 = C4._digest(r92)
    ok = (d52 == REGRESS["b52"] and d69 == REGRESS["b69"]
          and d76 == REGRESS["b76"] and d85 == REGRESS["b85"]
          and d92 == REGRESS["b92"]
          and all(o for _, o in g52) and all(o for _, o in g69)
          and all(o for _, o in g76) and all(o for _, o in g85)
          and all(o for _, o in g92))
    return ok, [
        "    regress: B52 %s B69 %s B76 %s B85 %s B92 %s (all %d/%d %d/%d "
        "%d/%d %d/%d %d/%d)" % (
            d52, d69, d76, d85, d92, sum(o for _, o in g52), len(g52),
            sum(o for _, o in g69), len(g69), sum(o for _, o in g76),
            len(g76), sum(o for _, o in g85), len(g85),
            sum(o for _, o in g92), len(g92)),
        _line(ok, "G7", "B52/B69/B76/B85/B92 live re-measure unchanged after "
              "the B98 arms (B92 digest ca850e1e579de04b)"),
    ]


GATES = [("G0", gate_g0), ("G1", gate_g1), ("G2", gate_g2), ("G3", gate_g3),
         ("G4", gate_g4), ("G5", gate_g5), ("G6", gate_g6), ("G7", gate_g7)]

HEAD = ["B98  combat batch 5 - 0x6784a0-ring air-drop landing tail + "
        "FUN_004fe310 base-factor 2/3/4 arms"]
DECLARED = ("DECLARED UNMODELED: FUN_005832b0 road-bonus value stored for the "
            "animation (FUN_0056df40); the FUN_00550350 arrival animation "
            "(local_c^4) and UI calls (FUN_004737e0/FUN_005ab240/"
            "FUN_005a2d60); the 25-ring air-defence scan and FUN_005b2fa0/"
            "FUN_00555030 interiors remain supplied predicates (B92); the "
            "globals DAT_00985b7c base index, DAT_00985ab8 diplomacy flags, "
            "DAT_00985b10 bitmask and DAT_00985ae8 0x80 are supplied world "
            "inputs; CRT _rand is an injected stream (B83 owns the law); "
            "human/AI dialog message strings; PRNG seed; no box, /proc, gdb, "
            "game-binary load")


def _measure_raw(gates=None):
    gl = GATES if gates is None else gates
    gates_out, all_rows = [], []
    for name, fn in gl:
        ok, rows = fn()
        gates_out.append((name, ok))
        all_rows.extend(rows)
    return gates_out, all_rows


def measure():
    return _measure_raw()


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
        "SECOND PASS DIGEST %s" % d2,
        ("PASS B98: %d/%d gates  digest %s" if pass_ok else
         "FAIL B98: %d/%d gates  digest %s") % (n_ok if same else 0, n_all, d1),
        DECLARED,
    ]
    if not os.environ.get("B98_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(OUT, "w") as fh:
            fh.write("\n".join(out) + "\n")
    print("\n".join(out))
    return 0 if pass_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

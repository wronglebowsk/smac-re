"""sim.combat4 - rung B92 (slice P50): combat batch 4.

The remaining B52/B76 unmodeled arms: the FUN_004febe0 modifier truth table (all
21 RULES rows 21..41 + the constant 3/2 and probe x4 arms), the FUN_004cf4c0
air-drop branch, the owner-0 native branch and the FUN_005ac550/FUN_005ac650
secondary-strength rating + FUN_00502cd0 cap.

Accept: python3 -u -m sim.combat4 -> PASS B92: n/n gates  digest <hex16>
        writes evidence/b92_combat4.txt
No /proc, no gdb, no Wine, no game-binary load.
"""
import hashlib
import os
import re

from sim import combat as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence")
OUT = os.path.join(EVID, "b92_combat4.txt")
SH12 = os.path.join(ROOT, "ghidra_out", "shard_012.c")
SH15 = os.path.join(ROOT, "ghidra_out", "shard_015.c")

REGRESS = {"b52": "2269ba678d88a622", "b69": "5867277359c94474",
           "b76": "e7b2e22816a2750a", "b85": "6bf7ba511743b5ee"}

# RULES rows 21..41 -> their loader globals (docs/attack-resolution-law.md table)
ROW_GLOBAL = {
    21: 0x92a2f8, 22: 0x92a2fc, 23: 0x92a300, 24: 0x92a304, 25: 0x92a334,
    26: 0x92a338, 27: 0x92a344, 28: 0x92a324, 29: 0x92a328, 30: 0x92a32c,
    31: 0x92a330, 32: 0x92a33c, 33: 0x92a340, 34: 0x92a348, 35: 0x92a34c,
    36: 0x92a350, 37: 0x92a354, 38: 0x92a358, 39: 0x92a35c, 40: 0x92a360,
    41: 0x92a364,
}
# ability bit names used by the decoded arms (bit = alpha ABILITIES row ordinal)
AB_DROP = "Drop Pods"        # 0x10
AB_ASUP = "Air Superiority"  # 0x20
AB_AAA = "AAA Tracking"      # 0x100
AB_ECM = "Comm Jammer"       # 0x200
AB_GRAV = "Antigrav Struts"  # 0x400
AB_EMPATH = "Empath Song"    # 0x800
AB_BLINK = "Blink Displacer"  # 0x20000
AB_TRANCE = "Hypnotic Trance"  # 0x40000
AB_SLOW = "Slow Unit"        # 0x800000
AB_ARTY = "Heavy Artillery"  # 0x8000

_AB = None


def ab_index(name):
    global _AB
    if _AB is None:
        _AB = {r["fields"][0]: i for i, r in enumerate(C.alpha()["ABILITIES"])}
    return _AB[name]


def abit(name):
    return 1 << ab_index(name)


def ut(weapon=0, armor=0, reactor=1, plan=-1, chassis=0, abilities=(),
       tid=0x40):
    """Unit type: alpha table ordinals + ability set + type index (tid)."""
    m = 0
    for a in abilities:
        m |= abit(a) if isinstance(a, str) else a
    return {"weapon": weapon, "armor": armor, "reactor": reactor,
            "plan": plan, "chassis": chassis, "ab": m, "tid": tid}


def unit(owner=1, t=None, x=0, y=0, morale=2, uflags=0, damage=0,
         word_flags=0):
    return {"owner": owner, "ut": t if t is not None else ut(), "x": x,
            "y": y, "morale": morale, "uflags": uflags, "damage": damage,
            "word_flags": word_flags}


def wstr(u):
    return int(C.fld("WEAPONS", u["ut"]["weapon"], 2))


def wmode(u):
    return int(C.fld("WEAPONS", u["ut"]["weapon"], 3))


def astr(u):
    return int(C.fld("DEFENSES", u["ut"]["armor"], 2))


def tri(u):
    return int(C.fld("CHASSIS", u["ut"]["chassis"], 9))


def speed(u):
    return int(C.fld("CHASSIS", u["ut"]["chassis"], 8))


def missile(u):
    return str(C.fld("CHASSIS", u["ut"]["chassis"], 11)).strip() == "1"


def is_probe(u):
    return u["ut"]["plan"] == 0x0b


def has_name(u, name):
    return bool(u["ut"]["ab"] & abit(name))


def max_hp(u):
    if u["ut"]["plan"] == 0x0c:
        return 1
    return 10 * max(1, min(3, u["ut"]["reactor"]))


class World:
    """Minimal combat world: bases, tiles, faction dwords, predicates."""

    def __init__(self, rules=None, bases=None, tiles=None, fac=None):
        self.rules = dict(rules or {})
        self.bases = [dict(b) for b in (bases or [])]
        self.tiles = dict(tiles or {})
        self.fac = {k: dict(v) for k, v in (fac or {}).items()}
        self.allies = set()
        self.drop_range = {}
        self.threshold = 0          # DAT_0092a280
        self.map_w = 64             # DAT_0092a378
        self.map_h = 64             # DAT_0092a37c
        self.wrap = 0
        self.air_def = None         # callable(owner, x, y)
        self.noncombat_block = None  # callable(x, y)
        self.sensor_near = None     # callable(owner, x, y)
        self.wonder_a308 = False    # FUN_005a6cd0(DAT_0092a308, owner) != 0
        self.base_985ba8_owner = -1
        self.base_985b7c_owner = -1
        self.base_985b50_owner = -1
        self.global_985afc = 0      # DAT_00985afc native morale global

    def rule(self, row):
        return self.rules.get(row, C.rule_value(row))

    def facv(self, owner, key):
        return self.fac.get(owner, {}).get(key, 0)

    def base_at(self, x, y):
        for b in self.bases:
            if b["x"] == x and b["y"] == y:
                return b
        return None

    def tile(self, x, y):
        return self.tiles.get((x, y), {"b0": 0x80, "b2": 0, "b5": 0,
                                       "flags": 0})

    def allied(self, a, b):
        return a == b or (min(a, b), max(a, b)) in self.allies


def has_fac(b, item):
    """FUN_00507410 item bit over the base facility bitmap (0x95da9c)."""
    return b is not None and bool((b.get("fac", 0) >> item) & 1)


def se_fe720(se):
    """FUN_004fe720 29618-29629: clamp -4..4, <-1 -> +1, >=5 -> 4."""
    se = int(se)
    if se < -4:
        se = -4
        se += 1
    elif se < 5:
        if se < -1:
            se += 1
    else:
        se = 4
    return se


def native_morale(u, w, opp_owner=-1):
    """FUN_004fe5b0: global thresholds 45/90/170/250/329 + boni, clamp 0..6."""
    g = w.global_985afc
    if g < 0x2d:
        v = 0
    elif g < 0x5a:
        v = 1
    elif g < 0xaa:
        v = 2
    elif g < 0xfa:
        v = 3
    elif g <= 0x149:
        v = 4
    else:
        v = 6
    if opp_owner > 0 and w.facv(opp_owner, 0x94d608) != 0:
        v += 1
    if u is not None:
        if u["uflags"] & 0x100:
            v += 1
        if u["ut"]["tid"] == 10:
            v += 1
        v += (u["word_flags"] >> 3) & 3
    return max(0, min(6, v))


def morale_5ac0a0(u, w):
    """FUN_005ac0a0 (simplified): owner 0 native; type<0x40 psi weapon raw;
    else SPREAD + rating via C.effective_morale (B85 owns the facility terms)."""
    if u["owner"] == 0:
        return native_morale(u, w, -1)
    if u["ut"]["tid"] < 0x40 and wstr(u) < 0:
        return u["morale"]
    return C.effective_morale(u["morale"], w.facv(u["owner"], 0x94d6b8),
                              w.facv(u["owner"], 0x94d68c), False, False)


def morale_base(u, w, opp_owner=-1, rating_bonus=False, clamp=False):
    """FUN_004fe720 (attacker, param_5=0) / FUN_004fe930 (defender): the
    on-base facility-bit-2 SE subtraction + optional rating/opp-owner boni."""
    if u["owner"] == 0:
        m = native_morale(u, w, opp_owner)
    else:
        m = C.effective_morale(u["morale"], w.facv(u["owner"], 0x94d6b8),
                               w.facv(u["owner"], 0x94d68c), False, False)
    b = w.base_at(u["x"], u["y"])
    if b is not None:
        if has_fac(b, 2):
            m = (m + 1) - se_fe720(w.facv(u["owner"], 0x94d6b8))
        if rating_bonus:
            if 1 < w.facv(u["owner"], 0x94d68c) < 4:
                m += 1
            if opp_owner == 0:
                m += 1
    if clamp:
        m = max(1, min(6, m))
    return m


def weapon_base(u, opp, allow_psi=0):
    """FUN_005ac310 with the B76 probe/x3/2 arms (opp None = no opponent)."""
    s = wstr(u)
    if opp is not None and wmode(u) == 0x0b and opp["ut"]["plan"] == 0x0b:
        return 0x10
    if allow_psi == 0 and (s < 0 or (opp is not None and astr(opp) < 0)):
        if opp is None:
            return C.psi_ratios()["att"][0]
        return C.psi_ratios()["att"][tri(opp)] << 3
    v = abs(s)
    if missile(u) and s < 99:
        v = (v * 3) // 2
    return v << 3 if opp is not None else v


def armor_base(u, opp, allow_psi=0):
    """FUN_005ac440 with the B76 probe arm."""
    if opp is not None and wmode(u) == 0x0b and opp["ut"]["plan"] == 0x0b:
        return 0x10
    s = astr(u)
    if allow_psi == 0 and (s < 0 or (opp is not None and wstr(opp) < 0)):
        if opp is None:
            return C.psi_ratios()["def"][0]
        return C.psi_ratios()["def"][tri(u)] << 3
    v = max(1, min(9999, s))
    return v << 3 if opp is not None else v


def base_attack(att, defn, w, psi_flags=0, allow_psi=0, mirror=False):
    """FUN_004fe720: morale*weapon plus the psi facility/base arm."""
    m = morale_base(att, w, defn["owner"] if defn is not None else -1,
                    rating_bonus=mirror, clamp=mirror)
    wb = weapon_base(att, defn, allow_psi)
    if psi_flags != 0:
        fac = w.facv(att["owner"], 0x927a8c)
        if fac != 0:
            wb = ((fac + 100) * wb) // 100
        b = w.base_at(att["x"], att["y"])
        if b is not None and b["owner"] == att["owner"]:
            wb += wb // 2
    return wb * (m + 6) * 4


def base_defense(defn, att, w, psi_flags=0, allow_psi=0):
    """FUN_004fe930: plan 0x0c -> 1; covert defender armor 1 vs non-probe -> 1;
    else armor*(clamped morale+6) plus the psi facility/base arm."""
    if defn["ut"]["plan"] == 0x0c:
        return 1
    if (defn["ut"]["plan"] == 0x0b and astr(defn) == 1
            and att["ut"]["plan"] != 0x0b):
        return 1
    m = morale_base(defn, w, att["owner"], rating_bonus=True, clamp=True)
    ab = armor_base(defn, att, allow_psi)
    if psi_flags != 0:
        fac = w.facv(defn["owner"], 0x927a8c)
        if fac != 0:
            ab = ((fac + 100) * ab) // 100
        b = w.base_at(defn["x"], defn["y"])
        if b is not None and b["owner"] == defn["owner"]:
            ab += ab // 2
    return ab * (m + 6)


def base_factor(att, defn, w):
    """FUN_004fe310: 2 default, +1/+2 from the decoded base clauses."""
    t = w.tile(defn["x"], defn["y"])
    b = w.base_at(defn["x"], defn["y"])
    if (t["b0"] & 0xe0) < 0x60:
        return 2
    if (t["flags"] & 1) and (t["b2"] & 0xf) < 8:
        return 2
    if (t["flags"] & 0x20) and (t["b0"] & 0xe0) > 0x3f and att is not None:
        if att["owner"] == 0 or (b is not None and b["owner"] == att["owner"]) \
                or (wstr(att) < 0 and att["ut"]["tid"] < 0x40):
            return 2
    c = 1 if (t["b5"] & 0xc0) > 0x40 else 0
    if (t["flags"] & 0x20) and (t["b0"] & 0xe0) > 0x3f and not c:
        if tri(defn) != 2 and (att is None or (
                (wstr(att) >= 0 or att["ut"]["tid"] >= 0x40)
                and (w.base_985b7c_owner < 0
                     or w.base_985b7c_owner != att["owner"]))):
            if (b is not None and b["owner"] == defn["owner"]) or (
                    defn["ut"]["tid"] < 0x40 and wstr(defn) < 0):
                c = 2
            else:
                c = 1
    if (t["flags"] & 0x200000) and c == 0 and (att is None or tri(att) == 0):
        c = 1
    return 2 + c


def drop_msg_id(owner, w):
    """FUN_004febe0 29922-29933: 0x6d8 vs 0x6d4 message selector."""
    idx = w.threshold
    if w.wonder_a308 or (w.base_985ba8_owner >= 0
                         and w.base_985ba8_owner == owner):
        idx = max(w.map_w, w.map_h)
    return 0x6d8 if w.threshold < idx else 0x6d4


def febe0(att, defn, w, param_5=0):
    """FUN_004febe0 (29772-30529): the modifier truth table.

    Returns {'a': A, 'd': D, 'fired': [(row|label, side, pct, penalty)],
             'msgs': {'att': [...], 'def': [...]}, 'psi': int, 'allow_psi': int,
             'probe_x4': bool, 'msg28': id|None}.
    """
    fired = []
    ma, md = [], []
    msg28 = None
    psi = (1 if wstr(att) < 0 else 0) | (2 if astr(defn) < 0 else 0)
    allow_psi = 1 if ((param_5 & 1) or missile(att)) else 0
    a = base_attack(att, defn, w, psi, allow_psi, False)

    def ap(x, row, pen=False):
        return C.apply_mod(x, w.rule(row), pen)

    # ---------------- attacker-side block (param_1 >= 0) ----------------
    if not is_probe(att):
        if param_5 == 0:
            dt = w.tile(defn["x"], defn["y"])
            db = w.base_at(defn["x"], defn["y"])
            if (dt["flags"] & 0x20) and (dt["b0"] & 0xe0) > 0x3f and (
                    (att["ut"]["tid"] < 0x40 and wstr(att) < 0)
                    or (db is not None and db["owner"] == att["owner"])) \
                    and wstr(defn) >= 0:
                a = a + a // 2
                fired.append(("3/2", "att", 50, False))
        if (psi & 2) and has_name(att, AB_EMPATH) and w.rule(33):
            a = ap(a, 33)
            fired.append((33, "att", w.rule(33), False))
        if (att["uflags"] & 0x20) and has_name(att, AB_DROP) and w.rule(28):
            a = ap(a, 28, True)
            msg28 = drop_msg_id(att["owner"], w)
            fired.append((28, "att", w.rule(28), True))
        if w.rule(29) and psi == 0 and param_5 == 0 \
                and (w.facv(att["owner"], 0x927a98) & 0x400):
            a = ap(a, 29)
            fired.append((29, "att", w.rule(29), False))
        if psi != 0:
            dw = w.facv(att["owner"], 0x94d6c4)
            if att["owner"] != 0 and dw != 0 and w.rule(41):
                a = ((w.rule(41) * dw + 100) * a) // 100
                fired.append((41, "att", w.rule(41) * dw, False))

    # ---------------- defender block ----------------
    d0 = base_defense(defn, att, w, psi, allow_psi)
    if is_probe(att):
        return {"a": a, "d": d0 << 2, "fired": fired,
                "msgs": {"att": ma, "def": md}, "psi": psi,
                "allow_psi": allow_psi, "probe_x4": True, "msg28": msg28}
    dt = w.tile(defn["x"], defn["y"])
    db = w.base_at(defn["x"], defn["y"])
    local_14 = 0 if db is not None else -1
    if (param_5 & 2) == 0:
        if psi == 0:
            local_20 = base_factor(att, defn, w)
            i14 = d0
            if tri(att) == 0:
                at = w.tile(att["x"], att["y"])
                if param_5 != 0 and w.rule(31) and tri(defn) == 0:
                    alt_a = at["b0"] >> 5
                    alt_d = dt["b0"] >> 5
                    if alt_d < alt_a:
                        a = (((alt_a - alt_d) * w.rule(31) + 100) * a) // 100
                        fired.append((31, "att",
                                      (alt_a - alt_d) * w.rule(31), False))
                if w.rule(25) and param_5 == 0 and local_14 < 0 \
                        and local_20 == 2 and (dt["b5"] & 0xc0) < 0x80 \
                        and rating_5ac550(att, w) > w.rule(0) \
                        and rating_5ac550(defn, w) <= rating_5ac550(att, w):
                    a = ap(a, 25)
                    fired.append((25, "att", w.rule(25), False))
                if w.rule(26) and param_5 == 0 and (
                        2 < local_20 or local_14 >= 0) \
                        and rating_5ac550(att, w) > w.rule(0):
                    i14 = ap(i14, 26)
                    fired.append((26, "def", w.rule(26), False))
                if w.rule(22) and param_5 == 0:
                    a = ap(a, 22)
                    fired.append((22, "att", w.rule(22), False))
                if w.rule(24) and param_5 == 0 \
                        and (at["b0"] & 0xe0) < (dt["b0"] & 0xe0) \
                        and not (att["ut"]["ab"] & 0x400):
                    i14 = ap(i14, 24)
                    fired.append((24, "def", w.rule(24), False))
                if w.rule(23) and param_5 == 0 \
                        and (dt["b0"] & 0xe0) < (at["b0"] & 0xe0) \
                        and not (defn["ut"]["ab"] & 0x400):
                    a = ap(a, 23)
                    fired.append((23, "att", w.rule(23), False))
            d = local_20 * i14
            if local_20 > 2:
                md.append((local_20 * 5 - 10) * 10)
            f = 2
            if (dt["flags"] & 0x800) and tri(att) != 2:
                f = 3
                md.append(0x598)
            if local_14 >= 0:
                iv9 = 2
                c3 = tri(att)
                if c3 == 0:
                    if has_fac(db, 4) or (
                            w.base_985b50_owner >= 0
                            and w.base_985b50_owner == defn["owner"]):
                        iv9 = 4
                        md.append(0x588)
                elif c3 == 1:
                    if has_fac(db, 0x1c):
                        iv9 = 4
                        md.append(0x528)
                elif c3 == 2:
                    if has_fac(db, 0x1d):
                        iv9 = 4
                        md.append(0x6cc)
                if has_fac(db, 5):
                    iv9 += 2
                    md.append(0x594)
                if iv9 <= 2 and not (att["ut"]["ab"] & 0x20000) \
                        and w.rule(21):
                    d = ((w.rule(21) + 100) * d) // 100
                    fired.append((21, "def", w.rule(21), False))
                if att["ut"]["ab"] & 0x20000:
                    f = min(f, 2)
                    md.append(0x6b0)
            if w.rule(27) and param_5 == 0 and local_14 >= 0 \
                    and att["owner"] != 0 \
                    and (att["ut"]["tid"] >= 0x40 or wstr(att) >= 0) \
                    and tri(att) == 0 and speed(att) == 1:
                a = ap(a, 27)
                fired.append((27, "att", w.rule(27), False))
            if (param_5 & 1) and f < 3 and local_14 < 0 \
                    and (dt["b5"] & 0xc0) < 0x80 \
                    and not (dt["flags"] & 0x200000) \
                    and ((dt["flags"] & 0x20) == 0
                         or (dt["b0"] & 0xe0) < 0x40):
                f = 3
                md.append(0x834)
            d = f * d
            if f > 2:
                md.append((f * 5 - 10) * 10)
        else:
            d = d0
            if local_14 >= 0 and w.rule(21):
                d = ((w.rule(21) + 100) * d) // 100
                fired.append((21, "def", w.rule(21), False))
            d = d * 4
        # ---------------- common tail ----------------
        if (dt["b0"] & 0xe0) > 0x5f and defn["owner"] != 0:
            near = bool(w.sensor_near(att["owner"], defn["x"], defn["y"])) \
                if w.sensor_near else False
            if near and w.rule(40):
                d = ((w.rule(40) + 100) * d) // 100
                fired.append((40, "def", w.rule(40), False))
        if w.rule(32) and (psi & 1) and (defn["ut"]["ab"] & 0x40000):
            d = ap(d, 32)
            fired.append((32, "def", w.rule(32), False))
        if tri(att) == 2 and (att["ut"]["ab"] & 0x20) and psi == 0:
            if tri(defn) == 2:
                if w.rule(35) and not (defn["ut"]["ab"] & 0x20):
                    a = ap(a, 35)
                    fired.append((35, "att", w.rule(35), False))
            elif w.rule(34):
                a = ap(a, 34, True)
                fired.append((34, "att", w.rule(34), True))
        if tri(att) == 2 and tri(defn) == 2 and (defn["ut"]["ab"] & 0x20) \
                and not (att["ut"]["ab"] & 0x20) and psi == 0 \
                and not missile(att) and not missile(defn) and w.rule(35):
            d = ap(d, 35)
            fired.append((35, "def", w.rule(35), False))
        if wstr(att) == 0 and astr(defn) == 1 \
                and (att["owner"] != 0 or local_14 < 0) and w.rule(36):
            d = ap(d, 36, True)
            fired.append((36, "def", w.rule(36), True))
        if tri(att) != 1 and tri(defn) == 1 and local_14 >= 0 and w.rule(38):
            a = ap(a, 38)
            fired.append((38, "att", w.rule(38), False))
        if (defn["ut"]["ab"] & 0x200) and tri(att) == 0 and speed(att) > 1 \
                and w.rule(37):
            d = ap(d, 37)
            fired.append((37, "def", w.rule(37), False))
        if (defn["ut"]["ab"] & 0x100) and tri(att) == 2 and w.rule(39):
            d = ap(d, 39)
            fired.append((39, "def", w.rule(39), False))
    else:
        if param_5 & 0x18 == 0:
            d = base_attack(defn, att, w, psi, allow_psi, mirror=True)
            at = w.tile(att["x"], att["y"])
            if tri(defn) == 1 and tri(att) == 0:
                if w.rule(30):
                    d = ap(d, 30)
                    fired.append((30, "def", w.rule(30), False))
            elif tri(att) == 1 and tri(defn) == 0:
                if w.rule(30):
                    a = ap(a, 30)
                    fired.append((30, "att", w.rule(30), False))
            elif w.rule(31):
                alt_a = at["b0"] >> 5
                alt_d = dt["b0"] >> 5
                if alt_a <= alt_d:
                    if alt_a != alt_d:
                        d = (((alt_d - alt_a) * w.rule(31) + 100) * d) // 100
                        fired.append((31, "def",
                                      (alt_d - alt_a) * w.rule(31), False))
                else:
                    a = (((alt_a - alt_d) * w.rule(31) + 100) * a) // 100
                    fired.append((31, "att",
                                  (alt_a - alt_d) * w.rule(31), False))
        else:
            d = d0
    return {"a": a, "d": d, "fired": fired, "msgs": {"att": ma, "def": md},
            "psi": psi, "allow_psi": allow_psi, "probe_x4": False,
            "msg28": msg28}


def rating_5ac550(u, w):
    """FUN_005ac550 (23519-23565): secondary strength rating * RULES[0]."""
    r0 = w.rule(0)
    t3 = tri(u)
    s = speed(u)
    ab = u["ut"]["ab"]
    if t3 == 2:
        s += u["ut"]["reactor"] * 2
    if wmode(u) == 7:
        s -= 1
    if ab & 0x800000:
        s -= 1
    if ab & 0x400:
        s += u["ut"]["reactor"] * 2 if t3 == 2 else 1
    if t3 == 2:
        if ab & 0x20:
            s = (s * 4) // 5
        if wmode(u) == 7:
            s //= 2
    if s > 0:
        return r0 * min(s, 99)
    return r0


def rating_5ac650(u, w, param_2=0):
    """FUN_005ac650 (23568-23653): ship-in-base, elite, damage scaling."""
    r0 = w.rule(0)
    s = rating_5ac550(u, w)
    b = w.base_at(u["x"], u["y"])
    if tri(u) == 1 and b is not None and b["owner"] == u["owner"]:
        s += r0 * 2
    m = morale_5ac0a0(u, w)
    if m == 6 and param_2 == 0 \
            and (u["ut"]["tid"] >= 0x40 or wstr(u) >= 0):
        s += r0
    if u["damage"] != 0 and tri(u) != 2:
        mx = max_hp(u)
        uvar4 = 1 if u["ut"]["plan"] == 0x0c else max(
            1, min(99, 10 * max(1, min(3, u["ut"]["reactor"]))))
        rem = max(0, min(9999, mx - u["damage"]))
        iv5 = (rem * (s // r0) + -1 + uvar4) // uvar4
        floor = 2 if tri(u) == 1 else 1
        iv3 = iv5 if iv5 > floor else floor
        if iv3 > 999:
            return r0 * 999
        return r0 * iv3
    return s


def secondary_cap(a, u, w, param_5=0, dmg_byte=0):
    """FUN_00502cd0 32048-32065: A = min(rating - dmg_byte, RULES[0])*A//RULES[0]."""
    r0 = w.rule(0)
    if r0 == 0:
        return a
    v = rating_5ac650(u, w, 0) - dmg_byte
    v = max(0, min(999, v))
    if r0 < 0:
        v = 0
    elif v > r0:
        v = r0
    if param_5 & 1:
        v = r0
    return v * a // r0


def airdrop(u, tx, ty, w):
    """FUN_004cf4c0 (1879-2200): drop legality + flag 0x20 + landing damage.

    Returns {'ok', 'msg', 'flags', 'mp', 'damage', 'x', 'y'}.
    """
    out = {"ok": False, "msg": None, "flags": u["uflags"], "mp": 0,
           "damage": u["damage"], "x": u["x"], "y": u["y"]}
    dr = w.drop_range.get(u["owner"], 0)
    dx = abs(u["x"] - tx)
    dy = abs(u["y"] - ty)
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
    if wstr(u) == 0 and w.noncombat_block and w.noncombat_block(tx, ty):
        out["msg"] = "NONCOMDROP"
        return out
    if w.air_def and w.air_def(u["owner"], tx, ty):
        out["msg"] = "AIRDEFENSES"
        return out
    out["ok"] = True
    u["uflags"] |= 0x20
    if wstr(u) == 0:
        out["mp"] = 1
        u["uflags"] |= 0x100           # FUN_005acdb0 consumed movement
    u["x"], u["y"] = tx, ty
    b = w.base_at(tx, ty)
    if b is not None and b["owner"] != u["owner"] \
            and not w.allied(u["owner"], b["owner"]):
        dmg = u["damage"] + 2 * u["ut"]["reactor"]
        mx = max_hp(u)
        if dmg > mx:
            dmg = mx
        if dmg == mx:
            dmg = mx - 1
        u["damage"] = dmg
        out["damage"] = dmg
    out["flags"] = u["uflags"]
    out["x"], out["y"] = u["x"], u["y"]
    out["msg"] = "MADEAIRDROP" if dr <= w.threshold else "MADEORBITAL"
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


def _shard(p):
    with open(p, encoding="utf-8", errors="replace") as fh:
        return fh.read()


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
    return "\n".join(out) if on else ""


def _fn_span(src, addr):
    lines = src.splitlines()
    st = next((i for i, ln in enumerate(lines)
               if ln.startswith("// ==== ") and ("@ 0x%x " % addr) in ln), None)
    if st is None:
        return None
    en = next((i for i in range(st + 1, len(lines))
               if lines[i].startswith("// ==== ")), len(lines))
    last = max(i for i in range(st, en) if lines[i].strip())
    return st + 1, last + 1


def _sig(r):
    return (r["a"], r["d"], [f[0] for f in r["fired"]])


def _tile(b0=0x80, flags=0, b2=0, b5=0):
    return {"b0": b0, "b2": b2, "b5": b5, "flags": flags}


def gate_g0():
    a = C.alpha()
    rows = [C.rule_value(r) for r in range(21, 42)]
    rows_ok = rows == [25, 0, 0, 0, 25, 0, 25, 50, 25, 50, 25, 50, 50, 50,
                       100, 50, 50, 100, 100, 25, 10]
    ab_ok = ({n: ab_index(n) for n in ("Drop Pods", "Air Superiority",
                                       "AAA Tracking", "Comm Jammer",
                                       "Empath Song", "Hypnotic Trance",
                                       "Heavy Artillery", "Antigrav Struts",
                                       "Slow Unit", "Blink Displacer")}
             == {"Drop Pods": 4, "Air Superiority": 5, "AAA Tracking": 8,
                 "Comm Jammer": 9, "Empath Song": 11, "Hypnotic Trance": 18,
                 "Heavy Artillery": 15, "Antigrav Struts": 10,
                 "Slow Unit": 23, "Blink Displacer": 17})
    tri_tbl = [int(C.fld("CHASSIS", i, 9)) for i in range(9)]
    spd_tbl = [int(C.fld("CHASSIS", i, 8)) for i in range(9)]
    mis_tbl = [str(C.fld("CHASSIS", i, 11)).strip() for i in range(9)]
    ch_ok = (tri_tbl == [0, 0, 0, 1, 1, 2, 2, 2, 2]
             and spd_tbl == [1, 2, 3, 4, 6, 8, 8, 8, 12]
             and mis_tbl == ["0"] * 8 + ["1"])
    glob_ok = (len(ROW_GLOBAL) == 21
               and sorted(ROW_GLOBAL) == list(range(21, 42))
               and len(set(ROW_GLOBAL.values())) == 21
               and min(ROW_GLOBAL.values()) == 0x92a2f8
               and max(ROW_GLOBAL.values()) == 0x92a364)
    s12, s15 = _shard(SH12), _shard(SH15)
    febe = _fn_body(s12, 0x4febe0)
    cf4 = _fn_body(s12, 0x4cf4c0)
    a550 = _fn_body(s15, 0x5ac550)
    a650 = _fn_body(s15, 0x5ac650)
    fe72 = _fn_body(s12, 0x4fe720)
    fe93 = _fn_body(s12, 0x4fe930)
    fe5b = _fn_body(s12, 0x4fe5b0)
    cap = _fn_body(s12, 0x502cd0)
    spans = {
        "febe0": _fn_span(s12, 0x4febe0) == (29772, 30529),
        "fe720": _fn_span(s12, 0x4fe720) == (29584, 29661),
        "fe930": _fn_span(s12, 0x4fe930) == (29664, 29748),
        "cf4c0": _fn_span(s12, 0x4cf4c0) == (1879, 2200),
        "fe310": _fn_span(s12, 0x4fe310) == (29462, 29516),
        "fe5b0": _fn_span(s12, 0x4fe5b0) == (29519, 29561),
        "ac550": _fn_span(s15, 0x5ac550) == (23519, 23565),
        "ac650": _fn_span(s15, 0x5ac650) == (23568, 23653),
        "ac030": _fn_span(s15, 0x5ac030) == (23304, 23324),
        "ac310": _fn_span(s15, 0x5ac310) == (23439, 23479),
        "ac440": _fn_span(s15, 0x5ac440) == (23482, 23516),
        "e34f0": _fn_span(s12, 0x4e34f0) == (13250, 13296),
    }
    anchors = {
        "febe0": all(k in febe for k in (
            "local_8 = local_8 + local_8 / 2;",
            "local_8 = ((DAT_0092a340 + 100) * local_8) / 100;",
            "local_8 = ((100 - DAT_0092a324) * local_8) / 100;",
            "local_8 = ((DAT_0092a328 + 100) * local_8) / 100;",
            "DAT_0092a364 * *(int *)(&DAT_0094d6c4 + uVar8 * 0x20bc)",
            "local_c = local_c << 2;",
            "local_c = local_20 * iVar14;",
            "local_c = iVar14 * local_c;",
            "local_c = local_c * 4;",
            "local_8 = ((iVar15 * DAT_0092a330 + 100) * local_8) / 100;",
            "local_8 = ((DAT_0092a334 + 100) * local_8) / 100;",
            "iVar14 = ((DAT_0092a338 + 100) * iVar14) / 100;",
            "local_8 = ((DAT_0092a2fc + 100) * local_8) / 100;",
            "iVar14 = ((DAT_0092a304 + 100) * iVar14) / 100;",
            "local_8 = ((DAT_0092a300 + 100) * local_8) / 100;",
            "local_c = ((DAT_0092a2f8 + 100) * local_c) / 100;",
            "local_8 = ((DAT_0092a344 + 100) * local_8) / 100;",
            "local_c = ((DAT_0092a360 + 100) * local_c) / 100;",
            "local_c = ((DAT_0092a33c + 100) * local_c) / 100;",
            "local_8 = ((DAT_0092a34c + 100) * local_8) / 100;",
            "local_8 = ((100 - DAT_0092a348) * local_8) / 100;",
            "iVar7 = ((DAT_0092a34c + 100) * local_c) / 100;",
            "iVar7 = ((100 - DAT_0092a350) * iVar7) / 100;",
            "local_8 = ((DAT_0092a358 + 100) * local_8) / 100;",
            "iVar7 = ((DAT_0092a354 + 100) * iVar7) / 100;",
            "local_c = ((DAT_0092a35c + 100) * iVar7) / 100;",
            "local_8 = ((DAT_0092a32c + 100) * local_8) / 100;",
            "local_c = ((DAT_0092a32c + 100) * local_c) / 100;",
            "local_c = (int)(((uVar8 - uVar16) * DAT_0092a330 + 100) * local_c) / 100;",
            "local_8 = (int)(((uVar16 - uVar8) * DAT_0092a330 + 100) * local_8) / 100;",
        )),
        "cf4c0": all(k in cf4 for k in (
            "s_MADEAIRDROP_0068bd04", "s_MADEORBITAL_0068bcf8",
            "s_DROPRANGE_0068bc48", "s_DROPSEA_0068bc64",
            "s_DROPUNIT_0068bc7c", "s_NONCOMDROP_0068bc98",
            "s_AIRDEFENSES_0068bccc", "(int)&DAT_0093327c + local_10) | 0x20;",
            "FUN_005acdb0(param_1);")),
        "ac550": all(k in a550 for k in (
            "(int)(uVar3 * 4) / 5;", "DAT_0092a278 * 99",
            "uVar3 = uVar3 - 1;", "uVar3 = uVar3 + (uint)(byte)(&DAT_0098adaf)[iVar4] * 2;")),
        "ac650": all(k in a650 for k in (
            "param_1 = iVar2 + DAT_0092a278 * 2;",
            "(int)(iVar5 * (param_1 / DAT_0092a278) + -1 + uVar4) / (int)uVar4;",
            "iVar3 = 2 - (uint)((&DAT_0092ae81)")),
        "ac030": "return (&DAT_0098ada8)[param_1 * 0xd] & 0x8000;" in _fn_body(s15, 0x5ac030),
        "fe720": all(k in fe72 for k in (
            "param_1 = (iVar1 + 1) - param_1;",
            "*(int *)(&DAT_0094d68c + uVar5 * 0x20bc) < 4)",
            "return iVar3 * (param_1 + 6) * 4;")),
        "fe930": ("return 1;" in fe93
                  and "[(uint)(byte)(&DAT_0098adae)[iVar3] * 0x10] == '\\x01'" in fe93
                  and "return iVar2 * param_2;" in fe93),
        "fe5b0": ("DAT_00985afc < 0x2d" in fe5b
                  and "(0x149 < DAT_00985afc)" in fe5b),
        "cap": all(k in cap for k in (
            "iVar5 = FUN_005ac650(param_1,0);",
            "local_10 = (int)(iVar5 * local_10) / DAT_0092a278;",
            "(&DAT_009332a0)[iVar18] = (&DAT_009332a0)[iVar18] + (char)local_28;")),
    }
    # byte-order: the 30 modifier lines must occur in the decoded source order
    order = [
        "local_8 = local_8 + local_8 / 2;",
        "local_8 = ((DAT_0092a340 + 100) * local_8) / 100;",
        "local_8 = ((100 - DAT_0092a324) * local_8) / 100;",
        "local_8 = ((DAT_0092a328 + 100) * local_8) / 100;",
        "DAT_0092a364 * *(int *)(&DAT_0094d6c4 + uVar8 * 0x20bc)",
        "local_c = local_c << 2;",
        "local_8 = ((iVar15 * DAT_0092a330 + 100) * local_8) / 100;",
        "local_8 = ((DAT_0092a334 + 100) * local_8) / 100;",
        "iVar14 = ((DAT_0092a338 + 100) * iVar14) / 100;",
        "local_8 = ((DAT_0092a2fc + 100) * local_8) / 100;",
        "iVar14 = ((DAT_0092a304 + 100) * iVar14) / 100;",
        "local_8 = ((DAT_0092a300 + 100) * local_8) / 100;",
        "local_c = local_20 * iVar14;",
        "local_c = ((DAT_0092a2f8 + 100) * local_c) / 100;",
        "local_8 = ((DAT_0092a344 + 100) * local_8) / 100;",
        "local_c = iVar14 * local_c;",
        "local_c = local_c * 4;",
        "local_c = ((DAT_0092a360 + 100) * local_c) / 100;",
        "local_c = ((DAT_0092a33c + 100) * local_c) / 100;",
        "local_8 = ((DAT_0092a34c + 100) * local_8) / 100;",
        "local_8 = ((100 - DAT_0092a348) * local_8) / 100;",
        "iVar7 = ((DAT_0092a34c + 100) * local_c) / 100;",
        "iVar7 = ((100 - DAT_0092a350) * iVar7) / 100;",
        "local_8 = ((DAT_0092a358 + 100) * local_8) / 100;",
        "iVar7 = ((DAT_0092a354 + 100) * iVar7) / 100;",
        "local_c = ((DAT_0092a35c + 100) * iVar7) / 100;",
        "local_8 = ((DAT_0092a32c + 100) * local_8) / 100;",
        "local_c = ((DAT_0092a32c + 100) * local_c) / 100;",
        "local_c = (int)(((uVar8 - uVar16) * DAT_0092a330 + 100) * local_c) / 100;",
        "local_8 = (int)(((uVar16 - uVar8) * DAT_0092a330 + 100) * local_8) / 100;",
    ]
    pos, seq_ok = 0, True
    for n in order:
        j = febe.find(n, pos)
        if j < 0:
            seq_ok = False
            break
        pos = j + 1
    anchors["febe0 order"] = seq_ok
    reg_ok = (all(len(v) == 16 and re.match(r"^[0-9a-f]{16}$", v)
                  for v in REGRESS.values()) and len(REGRESS) == 4)
    ok = (rows_ok and ab_ok and ch_ok and glob_ok and all(spans.values())
          and all(anchors.values()) and reg_ok)
    detail = ("alpha RULES21..41 %s; abbits %s; chassis %s/%s/%s; glob %s; "
              "spans %s; anchors %s; regress %s" % (
                  rows, ab_ok, tri_tbl, spd_tbl, mis_tbl, glob_ok, spans,
                  anchors, reg_ok))
    return ok, [
        "    " + detail,
        _line(ok, "G0", "pins + parsed byte anchors: RULES21..41 values 21 == "
              "the alpha list; ability bit ordinals; chassis triad/speed/"
              "missile; 12 exact function spans; 30 modifier lines parsed from "
              "FUN_004febe0; air-drop strings + flag 0x20 store; rating forms; "
              "cap lines; REGRESS 4 digests"),
    ]


def gate_g1():
    W = World
    u0 = unit(1, ut(), 0, 0)
    d0 = unit(2, ut(), 1, 0)
    base = _sig(febe0(u0, d0, W()))
    u28 = unit(1, ut(abilities=["Drop Pods"]), 0, 0, uflags=0x20)
    r28 = febe0(u28, d0, W())
    u28n = unit(1, ut(), 0, 0, uflags=0x20)
    r28n = _sig(febe0(u28n, d0, W()))
    u28f = unit(1, ut(abilities=["Drop Pods"]), 0, 0)
    r28f = _sig(febe0(u28f, d0, W()))
    ww = W()
    ww.wonder_a308 = True
    m28 = (r28["msg28"], febe0(u28, d0, ww)["msg28"])
    u33 = unit(1, ut(abilities=["Empath Song"]), 0, 0)
    dpsi = unit(2, ut(armor=9), 1, 0)
    r33 = _sig(febe0(u33, dpsi, W()))
    r33c = _sig(febe0(u0, dpsi, W()))
    w29 = W(fac={1: {0x927a98: 0x400}})
    r29 = _sig(febe0(u0, d0, w29))
    r29c = _sig(febe0(u0, d0, W()))
    up = unit(1, ut(weapon=12), 0, 0)
    w41 = W(fac={1: {0x94d6c4: 2}})
    r41 = _sig(febe0(up, d0, w41))
    r41c = _sig(febe0(up, d0, W()))
    up0 = unit(0, ut(weapon=12), 0, 0)
    r41z = _sig(febe0(up0, d0, w41))
    wb = W(bases=[{"x": 1, "y": 0, "owner": 2, "fac": 0}])
    r27 = _sig(febe0(u0, d0, wb))
    usp = unit(1, ut(chassis=1), 0, 0)
    r27c = _sig(febe0(usp, d0, wb))
    r25 = _sig(febe0(usp, d0, W()))
    dair = unit(2, ut(chassis=5), 1, 0)
    r25c = _sig(febe0(usp, dair, W()))
    w31 = W(tiles={(0, 0): _tile(0x80), (1, 0): _tile(0x60)})
    r31 = _sig(febe0(u0, d0, w31, 1))
    w31b = W(tiles={(0, 0): _tile(0x60), (1, 0): _tile(0x80)})
    r31c = _sig(febe0(u0, d0, w31b, 1))
    r31p0 = _sig(febe0(u0, d0, w31, 0))
    unat = unit(1, ut(weapon=12, tid=0x10), 0, 0)
    w32 = W(tiles={(1, 0): _tile(0x80, flags=0x20)})
    r32 = _sig(febe0(unat, d0, w32))
    r32c = _sig(febe0(unat, d0, W()))
    # zero-valued rows pinned via rules override to exercise the predicates
    w22 = W(rules={22: 10})
    r22 = _sig(febe0(u0, d0, w22))
    r22p = _sig(febe0(u0, d0, w22, 1))
    w23 = W(rules={23: 10},
            tiles={(0, 0): _tile(0x80), (1, 0): _tile(0x60)})
    r23 = _sig(febe0(u0, d0, w23))
    dgrav = unit(2, ut(abilities=["Antigrav Struts"]), 1, 0)
    r23c = _sig(febe0(u0, dgrav, w23))
    w24 = W(rules={24: 10},
            tiles={(0, 0): _tile(0x60), (1, 0): _tile(0x80)})
    r24 = _sig(febe0(u0, d0, w24))
    ugrav = unit(1, ut(abilities=["Antigrav Struts"]), 0, 0)
    r24c = _sig(febe0(ugrav, d0, w24))
    w26 = W(rules={26: 10}, bases=[{"x": 1, "y": 0, "owner": 2, "fac": 0}])
    r26 = _sig(febe0(usp, d0, w26))
    r26c = _sig(febe0(u0, d0, w26))
    ok = (base == (256, 256, [])
          and _sig(r28) == (128, 256, [28])
          and r28n == (256, 256, []) and r28f == (256, 256, [])
          and m28 == (0x6d4, 0x6d8)
          and r33 == (1152, 512, [33]) and r33c == (768, 512, [])
          and r29 == (320, 256, [29]) and r29c == (256, 256, [])
          and r41 == (921, 512, [41]) and r41c == (768, 512, [])
          and r41z == (576, 512, [])
          and r27 == (320, 320, [21, 27]) and r27c == (256, 320, [21])
          and r25 == (320, 256, [25]) and r25c == (256, 256, [])
          and r31 == (320, 384, [31]) and r31c == (256, 384, [])
          and r31p0 == (256, 256, [])
          and r32 == (1152, 512, ["3/2"]) and r32c == (768, 512, [])
          and r22 == (281, 256, [22]) and r22p == (256, 384, [])
          and r23 == (281, 256, [23]) and r23c == (256, 256, [])
          and r24 == (256, 280, [24]) and r24c == (320, 256, [25])
          and r26 == (256, 350, [26, 21]) and r26c == (320, 320, [21, 27]))
    detail = ("base %s r28 %s/%s/%s msg %s r33 %s/%s r29 %s/%s r41 %s/%s/%s "
              "r27 %s/%s r25 %s/%s r31 %s/%s/%s 3/2 %s/%s r22 %s/%s "
              "r23 %s/%s r24 %s/%s r26 %s/%s" % (
                  base, _sig(r28), r28n, r28f, m28, r33, r33c, r29, r29c,
                  r41, r41c, r41z, r27, r27c, r25, r25c, r31, r31c, r31p0,
                  r32, r32c, r22, r22p, r23, r23c, r24, r24c, r26, r26c))
    return ok, [
        "    " + detail,
        _line(ok, "G1", "attacker-side modifier arms parsed from FUN_004febe0: "
              "row 28 air-drop penalty (Drop Pods + flag 0x20; msg 0x6d4/0x6d8), "
              "row 33 Empath, row 29 Fanatic, row 41 psi+PLANET product, row 27 "
              "infantry vs base, row 25 mobile open ground, row 31 altitude "
              "(param_5=1), the x3/2 native clause, and the zero-value rows "
              "22/23/24/26 predicates via rules override"),
    ]


def gate_g2():
    W = World
    u0 = unit(1, ut(), 0, 0)
    d0 = unit(2, ut(), 1, 0)
    usp = unit(1, ut(chassis=1), 0, 0)
    wb = W(bases=[{"x": 1, "y": 0, "owner": 2, "fac": 0}])
    r21 = _sig(febe0(usp, d0, wb))
    ubl = unit(1, ut(chassis=1, abilities=["Blink Displacer"]), 0, 0)
    r21c = _sig(febe0(ubl, d0, wb))
    up = unit(1, ut(weapon=12), 0, 0)
    dtr = unit(2, ut(abilities=["Hypnotic Trance"]), 1, 0)
    r32 = _sig(febe0(up, dtr, W()))
    r32c = _sig(febe0(up, d0, W()))
    r_psi_np = _sig(febe0(unit(1, ut(weapon=0), 0, 0), d0, W()))
    uair = unit(1, ut(chassis=5, abilities=["Air Superiority"]), 0, 0)
    uair0 = unit(1, ut(chassis=5), 0, 0)
    r34 = _sig(febe0(uair, d0, W()))
    r34c = _sig(febe0(uair0, d0, W()))
    dair = unit(2, ut(chassis=5), 1, 0)
    dairas = unit(2, ut(chassis=5, abilities=["Air Superiority"]), 1, 0)
    r35a = _sig(febe0(uair, dair, W()))
    r35d = _sig(febe0(uair0, dairas, W()))
    unc = unit(1, ut(weapon=14), 0, 0)
    unc0 = unit(0, ut(weapon=14), 0, 0)
    r36 = _sig(febe0(unc, d0, W()))
    r36c = _sig(febe0(unc0, d0, wb))
    decm = unit(2, ut(abilities=["Comm Jammer"]), 1, 0)
    r37 = _sig(febe0(usp, decm, W()))
    r37c = _sig(febe0(usp, d0, W()))
    dsea = unit(2, ut(chassis=3), 1, 0)
    r38 = _sig(febe0(u0, dsea, wb))
    r38c = _sig(febe0(u0, dsea, W()))
    daaa = unit(2, ut(abilities=["AAA Tracking"]), 1, 0)
    r39 = _sig(febe0(uair0, daaa, W()))
    r39c = _sig(febe0(uair0, d0, W()))
    ws = W()
    ws.sensor_near = lambda o, x, y: True
    r40 = _sig(febe0(usp, d0, ws))
    r40c = _sig(febe0(usp, d0, W()))
    r30 = _sig(febe0(u0, dsea, W(), 2))
    r30c = _sig(febe0(u0, d0, W(), 2))
    w31 = W(tiles={(1, 0): _tile(0x60)})
    r31m = _sig(febe0(usp, d0, w31, 2))
    r31mc = _sig(febe0(usp, d0, W(), 2))
    upr = unit(1, ut(weapon=18, plan=11), 0, 0)
    rprobe = febe0(upr, d0, wb)
    upr2 = unit(1, ut(weapon=18, plan=2), 0, 0)
    rprobe_c = febe0(upr2, d0, wb)
    wbf = W(tiles={(1, 0): _tile(0x80, flags=0x200000)})
    rbf = _sig(febe0(u0, d0, wbf))
    rbf_air = _sig(febe0(uair0, d0, wbf))
    ok = (r21 == (256, 320, [21]) and r21c == (256, 256, [])
          and r32 == (768, 768, [32]) and r32c == (768, 512, [])
          and r_psi_np == (256, 256, []) and r32c[1] == 4 * 128
          and r34 == (128, 256, [34]) and r34c == (256, 256, [])
          and r35a == (512, 256, [35]) and r35d == (256, 512, [35])
          and r36 == (0, 128, [36]) and r36c == (0, 360, [21])
          and r37 == (320, 384, [25, 37]) and r37c == (320, 256, [25])
          and r38 == (640, 320, [21, 27, 38]) and r38c == (256, 256, [])
          and r39 == (256, 512, [39]) and r39c == (256, 256, [])
          and r40 == (320, 320, [25, 40]) and r40c == (320, 256, [25])
          and r30 == (256, 384, [30]) and r30c == (256, 256, [])
          and r31m == (320, 256, [31]) and r31mc == (256, 256, [])
          and (rprobe["probe_x4"] is True
               and _sig(rprobe) == (0, 256, []))
          and _sig(rprobe_c) == (0, 160, [21, 27, 36])
          and rbf == (256, 384, []) and rbf_air == (256, 256, []))
    detail = ("r21 %s/%s r32 %s/%s r34 %s/%s r35 %s/%s r36 %s/%s r37 %s/%s "
              "r38 %s/%s r39 %s/%s r40 %s/%s r30 %s/%s r31m %s/%s probe %s %s "
              "bf %s/%s" % (r21, r21c, r32, r32c, r34, r34c, r35a, r35d, r36,
                            r36c, r37, r37c, r38, r38c, r39, r39c, r40, r40c,
                            r30, r30c, r31m, r31mc, _sig(rprobe),
                            _sig(rprobe_c), rbf, rbf_air))
    return ok, [
        "    " + detail,
        _line(ok, "G2", "defender-side arms parsed from FUN_004febe0: row 21 "
              "intrinsic base defense (+Blink control), row 32 Trance, row 34 "
              "air-vs-ground penalty, row 35 air-vs-air both directions, row "
              "36 non-combat penalty (owner-0 base control), row 37 Comm "
              "Jammer, row 38 ships in port, row 39 AAA, row 40 sensor, mirror "
              "block rows 30/31 (param_5=2), probe x4 early return, psi x4 "
              "(r32c D=512 == 4*d0(128); same defender vs non-psi attacker "
              "D=256), base factor 3 via 0x200000"),
    ]


def gate_g3():
    def mkw(range_=4, thr=3, **kw):
        w = World(**kw)
        w.drop_range = {1: range_}
        w.threshold = thr
        return w

    def uu(weapon=0, reactor=1, damage=0, abilities=()):
        return unit(1, ut(weapon=weapon, reactor=reactor,
                          abilities=abilities), 0, 0, damage=damage)

    t_ok = {(0, 3): _tile(0x80)}
    rng = airdrop(uu(), 10, 0, mkw())
    sea = airdrop(uu(), 0, 3, mkw(tiles={(0, 3): _tile(0x40)}))
    tgt = airdrop(uu(), 0, 3, mkw(tiles={(0, 3): _tile(0x80, b2=7,
                                                       flags=2)}))
    wnc = mkw(tiles=t_ok)
    wnc.noncombat_block = lambda x, y: True
    nc = airdrop(uu(weapon=14), 0, 3, wnc)
    wad = mkw(tiles=t_ok)
    wad.air_def = lambda o, x, y: True
    ad = airdrop(uu(), 0, 3, wad)
    ok_orb = airdrop(uu(), 0, 3, mkw(tiles=t_ok))
    ok_drop = airdrop(uu(), 0, 3, mkw(range_=2, tiles=t_ok))
    u_nc = uu(weapon=14)
    ok_nc = airdrop(u_nc, 0, 3, mkw(range_=2, tiles=t_ok))
    wb = mkw(range_=2, tiles=t_ok,
             bases=[{"x": 0, "y": 3, "owner": 2, "fac": 0}])
    dmg0 = airdrop(uu(damage=0), 0, 3, wb)["damage"]
    dmg9 = airdrop(uu(damage=9), 0, 3, wb)["damage"]
    dmg29 = airdrop(uu(reactor=3, damage=29), 0, 3, wb)["damage"]
    # drop -> flag 0x20 -> FUN_004febe0 row 28 coupling
    udp = unit(1, ut(abilities=["Drop Pods"]), 0, 0)
    d0 = unit(2, ut(), 1, 0)
    w = mkw(range_=2, tiles=t_ok)
    airdrop(udp, 0, 3, w)
    r28 = febe0(udp, d0, w)
    ok = (rng["msg"] == "DROPRANGE" and not rng["ok"]
          and sea["msg"] == "DROPSEA" and not sea["ok"]
          and tgt["msg"] == "DROPUNIT" and not tgt["ok"]
          and nc["msg"] == "NONCOMDROP" and not nc["ok"]
          and ad["msg"] == "AIRDEFENSES" and not ad["ok"]
          and ok_orb["ok"] and ok_orb["msg"] == "MADEORBITAL"
          and ok_orb["flags"] == 0x20 and ok_orb["mp"] == 0
          and (ok_orb["x"], ok_orb["y"]) == (0, 3)
          and ok_drop["ok"] and ok_drop["msg"] == "MADEAIRDROP"
          and ok_nc["ok"] and ok_nc["mp"] == 1
          and (ok_nc["flags"] & 0x20) and (ok_nc["flags"] & 0x100)
          and (dmg0, dmg9, dmg29) == (2, 9, 29)
          and (udp["uflags"] & 0x20) and _sig(r28) == (128, 256, [28])
          and r28["msg28"] == 0x6d4)
    detail = ("msgs %s/%s/%s/%s/%s ok orb %s drop %s nc mp=%s flags=%s dmg "
              "%s/%s/%s post-drop r28 %s msg28 %s" % (
                  rng["msg"], sea["msg"], tgt["msg"], nc["msg"], ad["msg"],
                  ok_orb["msg"], ok_drop["msg"], ok_nc["mp"],
                  hex(ok_nc["flags"]), dmg0, dmg9, dmg29, _sig(r28),
                  r28["msg28"]))
    return ok, [
        "    " + detail,
        _line(ok, "G3", "FUN_004cf4c0 air-drop: DROPRANGE (dist 5 > range 4), "
              "DROPSEA, DROPUNIT (owner 7, no alliance), NONCOMDROP, "
              "AIRDEFENSES each refuse; legal drop sets flag 0x20, consumes MP "
              "(0x100) only when weapon strength is 0, MADEAIRDROP (range 2 <= "
              "3) vs MADEORBITAL (4 > 3); foreign-base landing adds 2*reactor "
              "damage capped at maxHP-1 (2, 9, 29); the 0x20 flag drives "
              "febe0 row 28 (128 after the drop) + msg 0x6d4"),
    ]


def gate_g4():
    w = World()
    rates = [
        rating_5ac550(unit(1, ut(chassis=0, reactor=1)), w),
        rating_5ac550(unit(1, ut(chassis=1, reactor=1)), w),
        rating_5ac550(unit(1, ut(chassis=3, reactor=1)), w),
        rating_5ac550(unit(1, ut(chassis=5, reactor=1)), w),
        rating_5ac550(unit(1, ut(chassis=5, reactor=1,
                                abilities=["Air Superiority"])), w),
        rating_5ac550(unit(1, ut(chassis=5, reactor=2)), w),
        rating_5ac550(unit(1, ut(chassis=5, reactor=2,
                                abilities=["Air Superiority"])), w),
        rating_5ac550(unit(1, ut(chassis=5, reactor=1,
                                abilities=["Antigrav Struts"])), w),
        rating_5ac550(unit(1, ut(chassis=5, reactor=1,
                                abilities=["Slow Unit"])), w),
        rating_5ac550(unit(1, ut(chassis=3, weapon=16)), w),
        rating_5ac550(unit(1, ut(chassis=8, reactor=3)), w),
        rating_5ac550(unit(1, ut(chassis=0, abilities=["Slow Unit"])), w),
        rating_5ac550(unit(1, ut(chassis=0, abilities=["Antigrav Struts"])), w),
    ]
    r650 = [
        rating_5ac650(unit(1, ut(chassis=1), damage=5), w),
        rating_5ac650(unit(1, ut(chassis=1), damage=0), w),
        rating_5ac650(unit(1, ut(chassis=3), damage=5), w),
        rating_5ac650(unit(1, ut(chassis=5), damage=5), w),
        rating_5ac650(unit(1, ut(chassis=3), 0, 0),
                      World(bases=[{"x": 0, "y": 0, "owner": 1, "fac": 0}])),
        rating_5ac650(unit(1, ut(), 0, 0, morale=6), w),
        rating_5ac650(unit(1, ut(), 0, 0, morale=6), w, 1),
    ]
    caps = [
        secondary_cap(256, unit(1, ut()), w, 0, 0),
        secondary_cap(256, unit(1, ut()), w, 0, 2),
        secondary_cap(256, unit(1, ut()), w, 1, 2),
        secondary_cap(256, unit(1, ut()), w, 0, 5),
    ]
    r0_6 = rating_5ac550(unit(1, ut()), World(rules={0:6}))
    ok = (rates == [3, 6, 12, 30, 24, 36, 27, 36, 27, 9, 54, 3, 6]
          and r650 == [3, 6, 6, 30, 18, 6, 3]
          and caps == [256, 85, 256, 0] and r0_6 == 6)
    detail = "rates %s r650 %s caps %s r0=6 %s" % (rates, r650, caps, r0_6)
    return ok, [
        "    " + detail,
        _line(ok, "G4", "FUN_005ac550 rating (chassis speed, air +reactor*2, "
              "mode 7 -1, Slow -1, Antigrav +1/+reactor*2, air AS x4/5, mode 7 "
              "/2, clamp*xRULES[0]), FUN_005ac650 (ship in base +2*RULES[0], "
              "elite +RULES[0] and param_2 gate, damage scaling floor 1/sea 2, "
              "air skip), FUN_00502cd0 cap min(rating-dmg, RULES[0])*A//RULES[0] "
              "(256/85/256/0) and RULES[0] scaling 6"),
    ]


def gate_g5():
    w = World()
    th = []
    for g in (44, 45, 89, 90, 169, 170, 249, 250, 329, 330):
        w.global_985afc = g
        th.append(native_morale(None, w))
    wn = World(fac={1: {0x94d608: 1}})
    wn.global_985afc = 45
    bon = native_morale(unit(1, ut(tid=10), uflags=0x100, word_flags=0x08),
                        wn, 1)
    psi_raw = morale_5ac0a0(unit(1, ut(weapon=12, tid=5), morale=4),
                            World(fac={1: {0x94d6b8: -4}}))
    nonpsi = morale_5ac0a0(unit(1, ut(weapon=0, tid=5), morale=4),
                           World(fac={1: {0x94d6b8: -4}}))
    wb2 = World(bases=[{"x": 0, "y": 0, "owner": 1, "fac": 4}],
                fac={1: {0x94d6b8: -6}})
    wb3 = World(bases=[{"x": 0, "y": 0, "owner": 1, "fac": 0}],
                fac={1: {0x94d6b8: -6}})
    wb4 = World(bases=[{"x": 0, "y": 0, "owner": 1, "fac": 4}],
                fac={1: {0x94d6b8: 4}})
    se_b2 = morale_base(unit(1, ut(), 0, 0), wb2, -1, False, False)
    se_nb = morale_base(unit(1, ut(), 0, 0), wb3, -1, False, False)
    se_4 = morale_base(unit(1, ut(), 0, 0), wb4, -1, False, False)
    wb = World(bases=[{"x": 1, "y": 0, "owner": 2, "fac": 0}])
    d = unit(2, ut(), 1, 0)
    u1 = unit(1, ut(), 0, 0)
    u0 = unit(0, ut(), 0, 0)
    o1 = _sig(febe0(u1, d, wb))
    o0 = _sig(febe0(u0, d, wb))
    w41 = World(fac={1: {0x94d6c4: 5}})
    up = unit(1, ut(weapon=12), 0, 0)
    up0 = unit(0, ut(weapon=12), 0, 0)
    n41 = _sig(febe0(up, d, w41))
    n41z = _sig(febe0(up0, d, w41))
    ok = (th == [0, 1, 1, 2, 2, 3, 3, 4, 4, 6]
          and bon == 5 and psi_raw == 4 and nonpsi == 1
          and (se_b2, se_nb, se_4) == (4, 0, 2)
          and o1 == (320, 320, [21, 27]) and o0 == (192, 360, [21])
          and n41 == (1152, 512, [41]) and n41z == (576, 512, []))
    detail = ("thresholds %s bon %s psi_raw %s nonpsi %s se (-6 bit2/nobit, 4 "
              "bit2) %s/%s/%s own1 %s own0 %s r41 owner1/0 %s/%s" % (
                  th, bon, psi_raw, nonpsi, se_b2, se_nb, se_4, o1, o0, n41,
                  n41z))
    return ok, [
        "    " + detail,
        _line(ok, "G5", "native (owner 0) branch: FUN_004fe5b0 thresholds "
              "45/90/170/250/329 -> 0,1,1,2,2,3,3,4,4,6 with opp 0x94d608 / "
              "uflags 0x100 / tid 10 / word_flags boni -> 5; psi-weapon "
              "type<0x40 raw morale 4 vs non-psi 1; FUN_004fe720 facility-bit-2 "
              "SE subtraction with se_fe720 map (-6 -> 4, no bit -> 0, se 4 -> "
              "2); owner-0 gates: row 27 off (192 vs 320), row 41 off (576 vs "
              "1152); opp-owner-0 +1 in base_defense (row 36 control d=360)"),
    ]


def gate_g6():
    base = [(n, fn) for n, fn in GATES if n != "G6"]
    g1, r1 = _measure_raw(base)
    g2, r2 = _measure_raw(base)
    ok = (g1 == g2 and r1 == r2 and _digest(r1) == _digest(r2))
    rows = [
        "    determinism: two in-process measurements rows equal=%s digest "
        "%s == %s" % (r1 == r2, _digest(r1), _digest(r2)),
        _line(ok, "G6", "determinism: two in-process runs equal rows and "
              "digest"),
    ]
    return ok, rows


def gate_g7():
    from sim import combatrecord as R
    from sim import combat2 as B2
    from sim import combat3 as B3
    g52, r52 = C.measure()
    g69, r69 = R.measure()
    g76, r76 = B2.measure()
    g85, r85 = B3.measure()
    d52, d69 = C._digest(r52), R._digest(r69)
    d76, d85 = B2._digest(r76), B3._digest(r85)
    ok = (d52 == REGRESS["b52"] and d69 == REGRESS["b69"]
          and d76 == REGRESS["b76"] and d85 == REGRESS["b85"]
          and all(o for _, o in g52) and all(o for _, o in g69)
          and all(o for _, o in g76) and all(o for _, o in g85))
    rows = [
        "    regress: B52 %s == %s; B69 %s == %s; B76 %s == %s; B85 %s == %s "
        "(all %d/%d %d/%d %d/%d %d/%d)" % (
            d52, REGRESS["b52"], d69, REGRESS["b69"], d76, REGRESS["b76"],
            d85, REGRESS["b85"], sum(o for _, o in g52), len(g52),
            sum(o for _, o in g69), len(g69), sum(o for _, o in g76),
            len(g76), sum(o for _, o in g85), len(g85)),
        _line(ok, "G7", "B52/B69/B76/B85 live re-measure unchanged after the "
              "B92 arms"),
    ]
    return ok, rows


GATES = [("G0", gate_g0), ("G1", gate_g1), ("G2", gate_g2), ("G3", gate_g3),
         ("G4", gate_g4), ("G5", gate_g5), ("G6", gate_g6), ("G7", gate_g7)]

HEAD = ["B92  combat batch 4 - FUN_004febe0 modifier truth table + air-drop + "
        "native + secondary rating"]
DECLARED = ("DECLARED UNMODELED: human/AI dialog and message-string layer; "
            "FUN_004fe310 base-factor arms beyond the decoded clauses; the "
            "0x6784a0-ring damage-calc tail of the air-drop landing; interior "
            "tables of FUN_005b2fa0/FUN_00555030/FUN_00507410(0x1d) are "
            "supplied predicates; FUN_00502840 air scramble; local_44 1.5x "
            "arm at 32157; display message lists beyond count; PRNG/seed; no "
            "box, /proc, gdb, game-binary load")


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
        ("PASS B92: %d/%d gates  digest %s" if pass_ok else
         "FAIL B92: %d/%d gates  digest %s") % (n_ok if same else 0, n_all, d1),
        DECLARED,
    ]
    if not os.environ.get("B92_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(OUT, "w") as fh:
            fh.write("\n".join(out) + "\n")
    print("\n".join(out))
    return 0 if pass_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

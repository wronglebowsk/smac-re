"""sim.combat3 - rung B85 (slice P43): combat batch 3, the B76 unmodeled surface.

Accept: python3 -u -m sim.combat3 -> PASS B85: n/n gates  digest <hex16>
        writes evidence/b85_combat3.txt

Laws (BUILD_SPINE.md B85): FUN_005ac0a0 probe-plan 0x0b + facility morale terms,
FUN_00501fc0 stack cleanup (unit capture, retreat-move, native score),
FUN_00502cd0 base-capture overrun block, COMBATWIN/LOSS/SURVIVE/RETREATED
message posting.  No /proc, no gdb, no Wine, no game-binary load.
"""
import hashlib
import math
import os
import re

from sim import combat as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence")
OUT = os.path.join(EVID, "b85_combat3.txt")
SH12 = os.path.join(ROOT, "ghidra_out", "shard_012.c")
SH15 = os.path.join(ROOT, "ghidra_out", "shard_015.c")
SH09 = os.path.join(ROOT, "ghidra_out", "shard_009.c")
RAW = os.path.join(EVID, "b69_gdbraw.txt")

B69_SHA16 = "0d837676bce64596"
PROBE_PLAN = 11
CAPTURE_PLAN = 12
NERVE_NUM = 1
WONDER_COUNT = 89
MORALE_MAX = 6
REGRESS = {"b52": "2269ba678d88a622", "b69": "5867277359c94474",
           "b76": "e7b2e22816a2750a"}
MSG_ARGS = ("def_design", "def_unit", "att_faction", "att_design",
            "att_unit", "target_base")


def c_div2(x):
    """C signed division by 2 (truncates toward zero), integer arithmetic."""
    x = int(x)
    q = abs(x) // 2
    return q if x >= 0 else -q


def wonder_owned(rec, owner):
    """FUN_005a6cd0(i, owner): prerequisite dwords at record +0x24/+0x28 and
    0x985c1c[i] bit owner.  rec keys: pre_a, pre_b, owned (bitmask)."""
    if owner <= 0:
        return False
    a, b = rec["pre_a"], rec["pre_b"]
    if not (a >= -1 and (b >= -1 or a == -1)):
        return False
    return bool((rec["owned"] >> owner) & 1)


def wonder_count(records, owner):
    """Loop 0x92fdb0..0x930cfc stride 0x2c: byte0 & 2 and FUN_005a6cd0."""
    n = 0
    for i in range(min(WONDER_COUNT, len(records))):
        rec = records[i]
        if (rec.get("enabled", 0) & 2) and wonder_owned(rec, owner):
            n += 1
    return n


def probe_morale(raw, faction_field, current_base_owner, owner, wonders):
    """FUN_005ac0a0 plan 0x0b branch (owner > 0): clamp field 0..3, +2 when
    the current base belongs to owner, +1 per enabled owned wonder; m = raw+v,
    m<=1 -> 2, m<7 -> m, else 6."""
    v = max(0, min(3, int(faction_field)))
    if current_base_owner == owner:
        v += 2
    v += wonders
    m = raw + v
    if m <= 1:
        return 2
    if m < 7:
        return m
    return 6


def native_morale(global_val, fac_dword_nonzero=False, unit_flags=0,
                  unit_type=-1, word_flags=0):
    """FUN_004fe5b0: global thresholds 45/90/170/250/329 -> 0,1,2,3,4,6;
    +1 faction dword nonzero; +1 flags&0x100; +1 type 10; +(word>>3)&3."""
    g = int(global_val)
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
    if fac_dword_nonzero:
        v += 1
    if unit_type is not None and unit_type >= 0:
        if unit_flags & 0x100:
            v += 1
        if unit_type == 10:
            v += 1
        v += (word_flags >> 3) & 3
    if v < 0:
        return 0
    if v > MORALE_MAX:
        return MORALE_MAX
    return v


def facility_morale(raw, se_dword=0, fac_neg=0, fac_pos=0, trait_8000=False,
                    home_base=-1, home_facility_bit=False,
                    base_flag_bit2=False, param_2=False, tier_neg=False):
    """FUN_005ac0a0 non-probe branch: early tier exit, SE spread, facility
    dwords 0x927a68 (neg then pos), home-base facility bitmap bit 2 halving
    (C trunc), 0x927a98 & 0x8000 floor, param_2 base flag & 2 -> -1; clamp."""
    if tier_neg:
        return raw
    x = C.se_spread(se_dword)
    if fac_neg < 0:
        x += fac_neg
    if home_base >= 0 and home_facility_bit and x < 0:
        x = c_div2(x)
    if fac_pos > 0:
        x += fac_pos
    if trait_8000 and x < 0:
        x = 0
    if param_2 and home_base >= 0 and base_flag_bit2 and not trait_8000:
        x -= 1
        if x < 0:
            x = 0
        elif x > MORALE_MAX:
            x = MORALE_MAX
    r = raw + x
    if r < 0:
        return 0
    if r > MORALE_MAX:
        return MORALE_MAX
    return r


class State:
    """Minimal battle state: units, bases, counters and notification log."""

    def __init__(self, units=(), bases=(), world_w=None):
        self.units = [dict({"type": 0, "owner": 0, "x": 0, "y": 0, "home": -1,
                            "damage": 0, "flags": 0, "word_flags": 0,
                            "plan": 0}, **u) for u in units]
        self.bases = [dict({"x": 0, "y": 0, "owner": 0, "pop": 1,
                            "flags": 0, "cleared": 0, "destroyed": False,
                            "auto": False}, **b) for b in bases]
        self.world_w = world_w
        self.casualty = {}
        self.owner_units = {}
        self.faction_stat = {}
        self.faction_flags = {}
        self.notify = []
        self.messages = {}
        self.globals = {"99aa1c": 0, "99aa20": 0}
        self.council = []

    def _bump(self, d, k, n):
        d[k] = d.get(k, 0) + n

    def nearest_base(self, x, y, owner, world_w=None):
        """FUN_004e3700: last base with the minimal game distance wins."""
        w = world_w if world_w is not None else self.world_w
        best, crit = -1, 9999
        for i, b in enumerate(self.bases):
            if b["owner"] != owner:
                continue
            dx = abs(x - b["x"])
            dy = abs(y - b["y"])
            if w and not (self.globals.get("wrap_off")):
                dx = min(dx, w - dx) if dx <= w else dx
                dy = min(dy, w - dy) if dy <= w else dy
            d = game_dist(dx, dy)
            if d <= crit:
                best, crit = i, d
        return best


def game_dist(dx, dy):
    """max(dx,dy) - (((dx+dy)>>1 - min(dx,dy)) + 1 >> 1)."""
    a, b = max(dx, dy), min(dx, dy)
    return a - ((((a + b) >> 1) - b + 1) >> 1)


def cleanup(st, u, p2=None, p3=None, p4=None, winner=None, p6=None,
            attacker_tile_byte=0, winner_ability8=False, winner_mode_zero=True,
            event_flag_40000=False, morale3=None):
    """FUN_00501fc0 stack cleanup.  u is a unit dict in st.units or a plain
    dict; winner is a unit dict or None.  Returns {'ret', 'p2', 'p3', 'p4'}."""
    st._bump(st.casualty, (u["type"], u["owner"]), 1)
    w = winner
    if (w is not None and w["owner"] != 0 and u["plan"] == CAPTURE_PLAN
            and winner_mode_zero
            and (((attacker_tile_byte & 0xe0) > 0x5f) or winner_ability8
                 or (w["word_flags"] & 0x20))):
        old = u["owner"]
        st._bump(st.owner_units, (old, u["type"]), -1)
        u["owner"] = w["owner"]
        u["damage"] = 0
        u["flags"] &= 0xfcffbdff
        st._bump(st.owner_units, (w["owner"], u["type"]), 1)
        u["x"], u["y"] = w["x"], w["y"]
        if p3 is not None:
            p3 += 1
        return {"ret": 0, "p2": p2, "p3": p3, "p4": p4}
    if (u["word_flags"] & 0x20) and p6 is not None and p6 >= 0:
        st._bump(st.faction_stat, p6, 1)
    if (u["flags"] & 0x800000) and w is not None and not event_flag_40000:
        b = u["home"] if u["home"] >= 0 else st.nearest_base(
            w["x"], w["y"], w["owner"])
        if b >= 0:
            st.globals["99aa20"] = 0
            st.bases[b]["flags"] |= 0x40000
            st.faction_flags[w["owner"]] = (
                st.faction_flags.get(w["owner"], 0) | 0x1000)
            st.messages["6"] = w["owner"]
            st.messages["7"] = w["owner"]
            st.notify.append((6, b, 1, 0))
    if u["owner"] == 0 and w is not None and w["owner"] != 0 and p4 is not None:
        m = morale3(u) if morale3 is not None else 0
        p4 += (m + 1) * 10
    if p2 is not None:
        p2 += 1
    return {"ret": 1, "p2": p2, "p3": p3, "p4": p4}


def overrun_base(base, terrain_byte=0x80, sparse=False, protected=False,
                 nerve_gas=False, base_kind=False):
    """FUN_00502cd0 base-capture overrun block (33681-33767).  Mutates base."""
    base["flags"] |= 8
    base.setdefault("destroyed", False)
    base.setdefault("owner", 0)
    base.setdefault("cleared", 0)
    skip = ((terrain_byte & 0xe0) < 0x60) or (sparse and base["pop"] < 2) \
        or protected
    if not skip:
        if base["pop"] > 1:
            base["pop"] -= 1
            base["reserve"] = base["pop"]
        else:
            base["destroyed"] = True
            base["owner"] = 0xff
            base["cleared"] = 8
    if not base["destroyed"]:
        if nerve_gas:
            loss = (base["pop"] + NERVE_NUM) // 2
            base["pop"] -= loss
            if base_kind and base["pop"] < 1:
                base["pop"] = 1
            if base["pop"] < 1:
                base["destroyed"] = True
                base["owner"] = 0xff
                base["cleared"] = 8
        else:
            base["auto"] = True
    return base


def messages(both_alive=False, retreated=False, attacker_wins=None,
             defender_owner=0, human=0, human_present=True):
    """COMBATWIN/LOSS/SURVIVE/RETREATED posting (FUN_00502cd0)."""
    if not human_present or defender_owner != human:
        return None, None
    if both_alive:
        return "COMBATSURVIVE", MSG_ARGS
    if retreated:
        return "COMBATRETREATED", MSG_ARGS
    if attacker_wins is None:
        return None, None
    return ("COMBATLOSS" if attacker_wins else "COMBATWIN"), MSG_ARGS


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


def _line_has(src, lineno, needle):
    lines = src.splitlines()
    return 1 <= lineno <= len(lines) and needle in lines[lineno - 1]


def gate_g0():
    a = C.alpha()
    counts = {k: len(a[k]) for k in ("PLANS", "MORALE", "FACILITIES",
                                     "WEAPONS", "DEFENSES")}
    rows_ok = (counts == {"PLANS": 13, "MORALE": 7, "FACILITIES": 71,
                          "WEAPONS": 21, "DEFENSES": 10}
               and C.fld("PLANS", 11, 0) == "Covert Ops"
               and C.fld("WEAPONS", 18, 3) == str(C.PROBE_WEAPON_MODE)
               and C.PROBE_WEAPON_MODE == PROBE_PLAN)
    s15, s12, s09 = _shard(SH15), _shard(SH12), _shard(SH09)
    se15 = _fn_body(s15, 0x5ac0a0)
    w6 = _fn_body(s15, 0x5a6cd0)
    fe5 = _fn_body(s12, 0x4fe5b0)
    fc = _fn_body(s12, 0x501fc0)
    bomb = _fn_body(s12, 0x502cd0)
    f7 = _fn_body(s09, 0x47fa90)
    spans = {
        "se15": _fn_span(s15, 0x5ac0a0) == (23327, 23436),
        "wonder": _fn_span(s15, 0x5a6cd0) == (20154, 20171),
        "fc": _fn_span(s12, 0x501fc0) == (31273, 31355),
        "fe5": _fn_span(s12, 0x4fe5b0) == (29519, 29561),
        "bomb": _fn_span(s12, 0x502cd0) == (31732, 34019),
        "overrun flags line": _line_has(
            s12, 33683, "| 8;") and _line_has(
            s12, 33681, "if (-1 < local_20)"),
        "message lines": (_line_has(s12, 33287, "s_COMBATSURVIVE_0068d570")
                          and _line_has(s12, 33458, "s_COMBATWIN_0068d5ac")
                          and _line_has(s12, 33513, "s_COMBATLOSS_0068d5a0")
                          and _line_has(s12, 33798,
                                        "s_COMBATRETREATED_0068d590")),
    }
    anchors = {
        "probe": all(k in se15 for k in (
            "(&DAT_00933286)[iVar3]", "[iVar2] == '\\v'",
            "&DAT_0094d6c8 + uVar1 * 0x20bc",
            "(&DAT_0095da14)[DAT_00985bb4 * 0x130] == uVar1",
            "pbVar6 = &DAT_0092fdb0", "0x930cfc",
            "(&DAT_0093329c)[iVar3] + param_1", "return 6;", "return 2;")),
        "wonder": all(k in w6 for k in (
            "param_1 < 0x58", "(&DAT_0092fdd4)[param_1 * 0xb]",
            "&DAT_00985c1c + param_1)")),
        "facility": all(k in se15 for k in (
            "(&DAT_00927a68 + iVar2)", "& 0x8000) != 0) && (iVar4 < 0)",
            "(&DAT_0095da9c)[param_1 + iVar5 * 0x130]",
            "&DAT_0095da40 + iVar5 * 0x4c) & 2",
            "FUN_00507410(2,&param_1,&param_3)")),
        "native": all(k in fe5 for k in (
            "DAT_00985afc < 0x2d", "0x149", "&DAT_0094d608",
            "&DAT_0093327c)[param_1 * 0xd] & 0x100",
            "param_1 * 0x1a] == 10")),
        "cleanup": all(k in fc for k in (
            "(&DAT_0094e084)", "== '\\f'", "0xfcffbdff",
            "FUN_005ab320(param_1", "(&DAT_0094f4a4)", "& 0x800000",
            "DAT_00985ab8 & 0x40000", "| 0x40000", "| 0x1000",
            "FUN_0051d3f0(6,", "(iVar8 + 1) * 10",
            "DAT_0099aa20 = 0;", "FUN_00626634(6", "FUN_00626634(7")),
        "overrun": all(k in bomb for k in (
            "(&DAT_0095da40)[local_20 * 0x4c] = (&DAT_0095da40)[local_20 * 0x4c] | 8;",
            "(&DAT_0095da16)[iVar5] + 1) / 2",
            "FUN_004e4e10",
            "(&DAT_0095da16)[iVar5] = (&DAT_0095da16)[iVar5] - (char)local_44",
            "FUN_004e34f0(param_3,iVar5)")),
        "messages": all(k in bomb for k in (
            "s_COMBATSURVIVE_0068d570", "s_COMBATWIN_0068d5ac",
            "s_COMBATLOSS_0068d5a0", "s_COMBATRETREATED_0068d590",
            "local_8 == DAT_0091b5b4", "DAT_00920434 != 0")
            ) and "&DAT_0092d600" in f7,
    }
    with open(RAW, "rb") as fh:
        raw_sha = hashlib.sha256(fh.read()).hexdigest()[:16]
    ok = (rows_ok and raw_sha == B69_SHA16 and all(anchors.values())
          and all(spans.values()))
    rows = [
        "    alpha: %s; PLANS[11]=%s, PROBE mode %s; shard anchors: %s; "
        "spans: %s; B69 raw sha16 %s == %s" % (
            counts, C.fld("PLANS", 11, 0), C.fld("WEAPONS", 18, 3),
            anchors, spans, raw_sha, B69_SHA16),
        _line(ok, "G0", "pins + alpha rows PLANS 13/11 Covert Ops, MORALE 7, "
              "FACILITIES 71, WEAPONS 21, DEFENSES 10; shard anchors + exact "
              "function line windows (23327-23436, 20154-20171, 31273-31355, "
              "29519-29561, 31732-34019, 33681/33683 overrun, message lines "
              "33287/33458/33513/33798); B69 sha16"),
    ]
    return ok, rows


def _wonders():
    r = [dict(enabled=0, pre_a=-2, pre_b=-2, owned=0) for _ in range(WONDER_COUNT)]
    r[0] = dict(enabled=2, pre_a=0, pre_b=0, owned=1 << 3)
    r[1] = dict(enabled=2, pre_a=-1, pre_b=-2, owned=1 << 3)
    r[2] = dict(enabled=2, pre_a=-1, pre_b=0, owned=1 << 3)
    r[3] = dict(enabled=2, pre_a=0, pre_b=-1, owned=1 << 3)
    r[4] = dict(enabled=2, pre_a=0, pre_b=0, owned=1 << 2)
    r[5] = dict(enabled=0, pre_a=0, pre_b=0, owned=1 << 3)
    r[6] = dict(enabled=2, pre_a=0, pre_b=0, owned=1 << 0)
    r[7] = dict(enabled=2, pre_a=-2, pre_b=0, owned=1 << 3)
    r[8] = dict(enabled=2, pre_a=0, pre_b=-2, owned=1 << 3)
    return r


def gate_g1():
    recs = _wonders()
    n3 = wonder_count(recs, 3)
    # enabled+owned+prereq passes: 0,1(a==-1),2(a==-1),3(b==-1) = 4
    wc_ok = (n3 == 4 and wonder_count(recs, 2) == 1
             and wonder_count(recs, 0) == 0 and wonder_count(recs, 4) == 0)
    pm = [
        probe_morale(0, 5, 3, 3, n3),      # 3+2+4=9 -> 6
        probe_morale(1, 1, 2, 3, 1),       # 1+1+1=3 -> 3
        probe_morale(0, 0, -1, 3, 0),      # 0 -> floor 2
        probe_morale(6, 3, -1, 3, 0),      # 6+3=9 -> 6
        probe_morale(2, 2, 3, 3, 1),       # 2+2+2+1=7 -> 6
        probe_morale(1, -4, -1, 3, 0),     # clamp 0 -> 1 -> floor 2
        probe_morale(4, 9, -1, 3, 2),      # clamp 3 +2 = 6 -> 4+6=10 -> 6
        probe_morale(0, 1, -1, 3, 1),      # 0+2=2 -> 2
    ]
    pm_ok = pm == [6, 3, 2, 6, 6, 2, 6, 2]
    nm = [
        native_morale(44), native_morale(45), native_morale(89),
        native_morale(90), native_morale(169), native_morale(170),
        native_morale(249), native_morale(250), native_morale(329),
        native_morale(330),
        native_morale(45, fac_dword_nonzero=True, unit_flags=0x100,
                      unit_type=10, word_flags=0x08),
        native_morale(330, True, 0x100, 10, 0x18),
        native_morale(0, unit_type=-1),
    ]
    nm_ok = nm == [0, 1, 1, 2, 2, 3, 3, 4, 4, 6, 5, 6, 0]
    # byte-derived: thresholds and branch forms parsed from FUN_004fe5b0,
    # FUN_005a6cd0 and FUN_005ac0a0
    s15, s12 = _shard(SH15), _shard(SH12)
    fe5 = _fn_body(s12, 0x4fe5b0)
    w6 = _fn_body(s15, 0x5a6cd0)
    se15 = _fn_body(s15, 0x5ac0a0)
    thr = [int(x, 16) for x in
           re.findall(r"DAT_00985afc < (0x[0-9a-f]+)", fe5)]
    bytes_ok = (thr == [0x2d, 0x5a, 0xaa, 0xfa]
                and "(0x149 < DAT_00985afc) - 1 & 0xfffffffe) + 6;" in fe5
                and "param_1 < 0x58" in w6
                and "(&DAT_0092fdd4)[param_1 * 0xb]" in w6
                and "&DAT_00985c1c + param_1" in w6
                and "3 < param_1" in se15
                and "1 < (int)uVar1" in se15
                and "(int)uVar1 < 7" in se15
                and "return 2;" in se15 and "return 6;" in se15)
    ok = wc_ok and pm_ok and nm_ok and bytes_ok
    rows = [
        "    wonder count owner3=%d owner2=%d owner0=%d; probe_morale %s; "
        "native_morale %s; parsed thresholds %s" % (
            n3, wonder_count(recs, 2), wonder_count(recs, 0), pm, nm, thr),
        _line(ok, "G1", "probe-plan 0x0b morale: FUN_005a6cd0 prereq arms "
              "+ 0x985c1c parsed; FUN_004fe5b0 thresholds "
              "45/90/170/250/329 and 0x149-line parsed; field clamp 0..3, "
              "current-base owner +2, +1/wonder; floor 2, cap 6"),
    ]
    return ok, rows


def gate_g2():
    fm = [
        facility_morale(3, se_dword=0),
        facility_morale(3, se_dword=4),
        facility_morale(3, se_dword=-3),
        facility_morale(3, se_dword=-3, fac_neg=-1),
        facility_morale(3, se_dword=-3, fac_neg=-1, home_base=2,
                        home_facility_bit=True),
        facility_morale(2, se_dword=0, fac_pos=2),
        facility_morale(2, se_dword=-3, trait_8000=True),
        facility_morale(2, se_dword=-3),
        facility_morale(3, se_dword=0, home_base=4, base_flag_bit2=True,
                        param_2=True),
        facility_morale(3, se_dword=0, home_base=4, base_flag_bit2=True,
                        param_2=False),
        facility_morale(3, se_dword=0, home_base=4, base_flag_bit2=True,
                        param_2=True, trait_8000=True),
        facility_morale(6, se_dword=4),
        facility_morale(0, se_dword=-4),
        facility_morale(4, se_dword=4, tier_neg=True),
        facility_morale(1, se_dword=-3, fac_pos=1),
    ]
    fm_ok = fm == [3, 6, 1, 0, 2, 4, 2, 0, 3, 3, 3, 6, 0, 4, 0]
    div_ok = (c_div2(-3) == -1 and c_div2(-4) == -2 and c_div2(3) == 1
              and c_div2(-1) == 0 and c_div2(-(10 ** 18 + 1)) == -(5 * 10 ** 17)
              and c_div2(10 ** 18 + 1) == 5 * 10 ** 17)
    se_ok = [C.se_spread(x) for x in range(-5, 6)] == \
        [-3, -3, -2, -1, -1, 0, 1, 1, 2, 3, 3]
    se15 = _fn_body(_shard(SH15), 0x5ac0a0)
    bytes_ok = ("iVar4 = iVar4 / 2;" in se15
                and "(&DAT_00927a68 + iVar2) < 0" in se15
                and "0 < *(int *)(&DAT_00927a68 + iVar2)" in se15
                and "& 0x8000) != 0) && (iVar4 < 0)" in se15
                and "&DAT_0095da40 + iVar5 * 0x4c) & 2" in se15
                and "iVar4 = iVar4 + -1;" in se15
                and "6 < (int)uVar1" in se15 and "(int)uVar1 < 0" in se15)
    ok = fm_ok and div_ok and se_ok and bytes_ok
    rows = [
        "    facility_morale %s; c_div2(-3,-4,3,-1,big) = %d,%d,%d,%d,%d; "
        "bytes %s" % (
            fm, c_div2(-3), c_div2(-4), c_div2(3), c_div2(-1),
            c_div2(-(10 ** 18 + 1)), bytes_ok),
        _line(ok, "G2", "FUN_005ac0a0 facility terms parsed from bytes: "
              "tier early exit, SE spread, 0x927a68 neg/pos, '/ 2' halve "
              "with C trunc (-3 -> -1, integer c_div2), 0x927a98 0x8000 "
              "floor, base flag &2 -1, clamp 0..6"),
    ]
    return ok, rows


def _unit(type_=5, owner=1, x=10, y=10, home=-1, plan=2, word_flags=0,
          flags=0, damage=0):
    return dict(type=type_, owner=owner, x=x, y=y, home=home, plan=plan,
                word_flags=word_flags, flags=flags, damage=damage)


def gate_g3():
    st = State()
    st.owner_units[(1, 5)] = 2
    st.owner_units[(2, 5)] = 0
    w = _unit(type_=7, owner=2, x=11, y=10)
    u = _unit(owner=1, plan=CAPTURE_PLAN, x=17, y=19, flags=0xffffffff,
              damage=4)
    r = cleanup(st, u, p2=1, p3=0, p4=0, winner=w, attacker_tile_byte=0x80)
    cap_ok = (r["ret"] == 0 and r["p3"] == 1 and r["p2"] == 1
              and u["owner"] == 2 and u["damage"] == 0
              and u["flags"] == 0xfcffbdff and (u["x"], u["y"]) == (11, 10)
              and st.casualty.get((5, 1)) == 1
              and st.owner_units[(1, 5)] == 1
              and st.owner_units[(2, 5)] == 1)
    # denied arms: slow tile and no ability/word flag
    d1 = cleanup(st, _unit(plan=12, damage=1), p2=0, winner=w,
                 attacker_tile_byte=0x40)
    # ability 8 or word_flags 0x20 alone capture on slow tile
    u2 = _unit(plan=12, flags=0xffffffff)
    d2 = cleanup(st, u2, p2=0, p3=0, winner=w, attacker_tile_byte=0x40,
                 winner_ability8=True)
    u3 = _unit(plan=12, flags=0xffffffff)
    d3 = cleanup(st, u3, p2=0, p3=0, winner=_unit(type_=7, owner=2, x=11, y=10,
                                                 word_flags=0x20),
                 attacker_tile_byte=0x40)
    d4 = cleanup(st, _unit(plan=12), p2=0, winner=_unit(type_=7, owner=2,
                                                      word_flags=0x20),
                 attacker_tile_byte=0x80, winner_mode_zero=False)
    d5 = cleanup(st, _unit(plan=13), p2=0, winner=_unit(type_=7, owner=2,
                                                      word_flags=0x20),
                 attacker_tile_byte=0x80)
    d6 = cleanup(st, _unit(plan=12), p2=0, winner=_unit(type_=7, owner=0,
                                                      word_flags=0x20),
                 attacker_tile_byte=0x80)
    deny_ok = (d1["ret"] == 1 and d1["p2"] == 1 and d2["ret"] == 0
               and d3["ret"] == 0 and d4["ret"] == 1 and d5["ret"] == 1
               and d6["ret"] == 1)
    # 0x94f4a4 counter: word_flags & 0x20 with p6 >= 0
    st2 = State()
    r1 = cleanup(st2, _unit(plan=2, word_flags=0x20), p6=3)
    r2 = cleanup(st2, _unit(plan=2, word_flags=0x00), p6=3)
    r3 = cleanup(st2, _unit(plan=2, word_flags=0x20), p6=-1)
    cnt_ok = (st2.faction_stat.get(3) == 1 and r1["ret"] == 1
              and r2["ret"] == 1 and r3["ret"] == 1)
    # native score: owner 0, winner owner 2, p4 += (morale3+1)*10
    st3 = State()
    rn = cleanup(st3, _unit(owner=0, plan=2), p2=0, p4=0,
                 winner=_unit(type_=7, owner=2, x=11, y=10),
                 morale3=lambda uu: 4)
    nat_ok = rn["ret"] == 1 and rn["p2"] == 1 and rn["p4"] == 50
    rno = cleanup(st3, _unit(owner=1, plan=2), p2=0, p4=0,
                  winner=_unit(type_=7, owner=2), morale3=lambda uu: 4)
    nat_ok = nat_ok and rno["p4"] == 0
    fc = _fn_body(_shard(SH12), 0x501fc0)
    pmask = re.search(r"0x(fcffbdff)", fc)
    mask = int(pmask.group(1), 16) if pmask else 0
    bytes_ok = (mask == 0xfcffbdff and u["flags"] == mask
                and ord("\f") == CAPTURE_PLAN
                and all(k in fc for k in (
                    "(&DAT_0094e084)", "(&DAT_0094f4a4)",
                    "FUN_005ab320(param_1", "& 0x800000",
                    "DAT_00985ab8 & 0x40000", "(iVar8 + 1) * 10")))
    ok = cap_ok and deny_ok and cnt_ok and nat_ok and bytes_ok
    rows = [
        "    capture=%s deny=%s counters=%d native p4=%d/%d; flags=%s; "
        "parsed mask=%s" % (
            cap_ok, deny_ok, st2.faction_stat.get(3, 0), rn["p4"], rno["p4"],
            hex(u["flags"]), hex(mask)),
        _line(ok, "G3", "FUN_00501fc0 cleanup parsed from bytes: casualty "
              "0x94e084; capture plan 12 + winner owner + mode 0 + "
              "(tile>0x5f | ability8 | word 0x20) -> owner/damage0/flags "
              "0xfcffbdff/counters/move/p3/ret0; denied arms ret1; 0x94f4a4 "
              "counter; native score (morale3+1)*10; p2"),
    ]
    return ok, rows


def gate_g4():
    bases = [dict(x=5, y=5, owner=2, pop=3), dict(x=30, y=30, owner=2, pop=3),
             dict(x=9, y=9, owner=3, pop=1)]
    st = State(bases=bases, world_w=40)
    w = _unit(type_=7, owner=2, x=10, y=10)
    u = _unit(owner=1, flags=0x800000)
    r = cleanup(st, u, p2=0, winner=w)
    fc = _fn_body(_shard(SH12), 0x501fc0)
    mflag = re.search(r"0x4c\] \| (0x40000)", fc)
    mfac = re.search(r"\| (0x1000)", fc)
    bflag = int(mflag.group(1), 16) if mflag else 0
    fflag = int(mfac.group(1), 16) if mfac else 0
    ret_ok = (r["ret"] == 1 and r["p2"] == 1
              and st.bases[0]["flags"] == bflag
              and st.bases[1]["flags"] == 0
              and st.faction_flags.get(2) == fflag
              and st.notify == [(6, 0, 1, 0)]
              and st.messages.get("6") == 2 and st.messages.get("7") == 2
              and st.globals["99aa20"] == 0)
    # home base index wins over nearest
    st2 = State(bases=bases, world_w=40)
    u2 = _unit(owner=1, flags=0x800000, home=1)
    cleanup(st2, u2, winner=w)
    home_ok = (st2.bases[1]["flags"] == 0x40000
               and st2.bases[0]["flags"] == 0
               and st2.notify == [(6, 1, 1, 0)])
    # event flag 0x40000 blocks; winner None blocks; no owned base
    st3 = State(bases=bases, world_w=40)
    cleanup(st3, _unit(owner=1, flags=0x800000), p2=0, winner=w,
            event_flag_40000=True)
    st4 = State(bases=bases, world_w=40)
    cleanup(st4, _unit(owner=1, flags=0x800000), p2=0, winner=None)
    st5 = State(bases=bases, world_w=40)
    cleanup(st5, _unit(owner=1, flags=0x800000), p2=0,
            winner=_unit(type_=7, owner=4, x=10, y=10))
    gate_ok = (st3.bases[0]["flags"] == 0 and not st3.notify
               and st4.bases[0]["flags"] == 0 and not st4.notify
               and st5.bases[0]["flags"] == 0 and not st5.notify)
    # flag without 0x800000 does nothing
    st6 = State(bases=bases, world_w=40)
    cleanup(st6, _unit(owner=1, flags=0x7fffff), p2=0, winner=w)
    flag_ok = st6.bases[0]["flags"] == 0 and not st6.notify
    dist_ok = (game_dist(0, 0) == 0 and game_dist(1, 1) == 1
               and game_dist(2, 0) == 1 and game_dist(10, 0) == 7
               and st.nearest_base(10, 10, 2) == 0
               and st.nearest_base(10, 10, 3) == 2)
    bytes_ok = (bflag == 0x40000 and fflag == 0x1000
                and all(k in fc for k in (
                    "DAT_0099aa20 = 0;", "FUN_0051d3f0(6,",
                    "FUN_00626634(6", "FUN_00626634(7")))
    ok = ret_ok and home_ok and gate_ok and flag_ok and dist_ok and bytes_ok
    rows = [
        "    retreat flags=%s/%s notify=%s; home=%s; gates=%s; dist %s; "
        "parsed %s/%s" % (
            hex(st.bases[0]["flags"]), hex(st2.bases[1]["flags"]),
            st.notify, home_ok, gate_ok,
            [game_dist(*p) for p in ((1, 1), (2, 0), (10, 0))],
            hex(bflag), hex(fflag)),
        _line(ok, "G4", "FUN_00501fc0 retreat-move parsed from bytes: flags & "
              "0x800000, winner owner base (home else nearest metric), base "
              "flags |= 0x40000, faction |= 0x1000, DAT_0099aa20=0, "
              "notify(6,base,1,0); blocked by winner<0 or DAT_00985ab8 & "
              "0x40000 or no base; game distance metric"),
    ]
    return ok, rows


def gate_g5():
    outs = []
    b1 = dict(pop=5, flags=0)
    overrun_base(b1, terrain_byte=0x80)
    outs.append((b1["pop"], b1["flags"], b1["destroyed"], b1.get("reserve"),
                 b1.get("auto")))
    b2 = dict(pop=5, flags=0)
    overrun_base(b2, terrain_byte=0x40)
    outs.append((b2["pop"], b2["flags"], b2["destroyed"], None, b2.get("auto")))
    b3 = dict(pop=1, flags=0)
    overrun_base(b3, terrain_byte=0x80, sparse=True)
    outs.append((b3["pop"], b3["flags"], b3["destroyed"], None, b3.get("auto")))
    b4 = dict(pop=5, flags=0)
    overrun_base(b4, terrain_byte=0x80, protected=True)
    b5 = dict(pop=1, flags=0)
    overrun_base(b5, terrain_byte=0x80)
    b6 = dict(pop=4, flags=0)
    overrun_base(b6, terrain_byte=0x40, nerve_gas=True)
    b7 = dict(pop=5, flags=0)
    overrun_base(b7, terrain_byte=0x40, nerve_gas=True)
    b8 = dict(pop=1, flags=0)
    overrun_base(b8, terrain_byte=0x40, nerve_gas=True)
    b9 = dict(pop=1, flags=0)
    overrun_base(b9, terrain_byte=0x40, nerve_gas=True, base_kind=True)
    b10 = dict(pop=4, flags=0)
    overrun_base(b10, terrain_byte=0x40, nerve_gas=False)
    bomb = _fn_body(_shard(SH12), 0x502cd0)
    mfb = re.search(
        r"local_20 \* 0x4c\] = \(&DAT_0095da40\)\[local_20 \* 0x4c\] \| (\d+);",
        bomb)
    mng = re.search(r"&DAT_0095da16\)\[iVar5\] \+ (\d+)\) / (\d+)", bomb)
    fb = int(mfb.group(1)) if mfb else 0
    ng_num = int(mng.group(1)) if mng else 0
    ng_den = int(mng.group(2)) if mng else 0
    bytes_ok = (fb == 8 and ng_num == NERVE_NUM and ng_den == 2
                and "0xe0) < 0x60" in bomb and "FUN_004e4e10" in bomb
                and "FUN_004e34f0(param_3,iVar5)" in bomb)
    ok = (outs == [(4, 8, False, 4, True), (5, 8, False, None, True),
                   (1, 8, False, None, True)]
          and (b4["pop"], b4["flags"]) == (5, 8)
          and (b5["destroyed"], b5["owner"], b5["cleared"], b5["flags"])
          == (True, 0xff, 8, 8)
          and (b6["pop"], b6["destroyed"]) == (2, False)
          and (b7["pop"], b7["destroyed"]) == (2, False)
          and (b8["pop"], b8["destroyed"], b8["owner"], b8["cleared"])
          == (0, True, 0xff, 8)
          and (b9["pop"], b9["destroyed"]) == (1, False)
          and (b10["pop"], b10["destroyed"]) == (4, False)
          and bytes_ok)
    rows = [
        "    overrun: normal=%s fast=%s sparse=%s prot_pop=%d destroy=%s "
        "ng4=%d ng5=%d ng1=%s ng1kind=%d nongas=%d; parsed fb=%d nerve=%d/%d" % (
            outs[0], outs[1], outs[2], b4["pop"],
            (b5["destroyed"], b5["owner"]), b6["pop"], b7["pop"],
            (b8["pop"], b8["destroyed"]), b9["pop"], b10["pop"],
            fb, ng_num, ng_den),
        _line(ok, "G5", "FUN_00502cd0 base-capture overrun parsed from bytes: "
              "flags |= 8; attacker tile & 0xe0 < 0x60 or sparse pop<2 or "
              "protected skips pop hit; pop>1 -> -1 (+reserve); pop 1 -> "
              "destroy owner 0xff + 8 tiles; nerve gas (pop+1)//2, base-kind "
              "floor 1, destroy at 0; no gas leaves pop with auto-state"),
    ]
    return ok, rows


def gate_g6():
    m1 = messages(both_alive=True, human_present=True, defender_owner=1,
                  human=1)
    m2 = messages(retreated=False, attacker_wins=False, defender_owner=1,
                  human=1)
    m3 = messages(retreated=False, attacker_wins=True, defender_owner=1,
                  human=1)
    m4 = messages(retreated=True, attacker_wins=True, defender_owner=1,
                  human=1)
    m5 = messages(retreated=False, attacker_wins=True, defender_owner=1,
                  human=1, human_present=False)
    m6 = messages(retreated=False, attacker_wins=True, defender_owner=2,
                  human=1)
    m7 = messages(retreated=False, attacker_wins=None, defender_owner=1,
                  human=1)
    m8 = messages(both_alive=True, retreated=True, defender_owner=1, human=1)
    bomb = _fn_body(_shard(SH12), 0x502cd0)
    names = re.findall(r"s_(COMBAT[A-Z]+)_0068d5[0-9a-f]{2}", bomb)
    bytes_ok = (names == ["COMBATSURVIVE", "COMBATWIN", "COMBATLOSS",
                          "COMBATRETREATED"]
                and "local_8 == DAT_0091b5b4" in bomb
                and "DAT_00920434 != 0" in bomb
                and "local_74 == 0" in bomb
                and "FUN_00483470(s_COMBATWIN_0068d5ac,5000,0,0)" in bomb
                and "FUN_00483470(s_COMBATLOSS_0068d5a0,5000,0,0)" in bomb)
    ok = (m1 == ("COMBATSURVIVE", MSG_ARGS)
          and m2 == ("COMBATWIN", MSG_ARGS)
          and m3 == ("COMBATLOSS", MSG_ARGS)
          and m4 == ("COMBATRETREATED", MSG_ARGS)
          and m5 == (None, None) and m6 == (None, None)
          and m7 == (None, None) and m8 == ("COMBATSURVIVE", MSG_ARGS)
          and len(MSG_ARGS) == 6
          and MSG_ARGS == ("def_design", "def_unit", "att_faction",
                           "att_design", "att_unit", "target_base")
          and bytes_ok)
    rows = [
        "    messages: survive=%s win=%s loss=%s ret=%s off=%s other=%s "
        "nores=%s; args=%s; parsed order=%s" % (
            m1[0], m2[0], m3[0], m4[0], m5[0], m6[0], m7[0], list(MSG_ARGS),
            names),
        _line(ok, "G6", "FUN_00502cd0 messages parsed from bytes: only "
              "human_present and defender==human; both alive COMBATSURVIVE; "
              "no-retreat defender win COMBATWIN / attacker win COMBATLOSS; "
              "retreated COMBATRETREATED; 6-arg template (def design, def "
              "unit, att faction, att design, att unit, target base)"),
    ]
    return ok, rows


def gate_g7():
    base = [(n, fn) for n, fn in GATES if n != "G7"]
    g1, r1 = _measure_raw(base)
    g2, r2 = _measure_raw(base)
    ok = (g1 == g2 and r1 == r2 and _digest(r1) == _digest(r2))
    rows = [
        "    determinism: two in-process measurements rows equal=%s digest "
        "%s == %s" % (r1 == r2, _digest(r1), _digest(r2)),
        _line(ok, "G7", "determinism: two in-process runs equal rows and "
              "digest"),
    ]
    return ok, rows


def gate_g8():
    from sim import combatrecord as R
    from sim import combat2 as B2
    g52, r52 = C.measure()
    d52 = C._digest(r52)
    g69, r69 = R.measure()
    d69 = R._digest(r69)
    g76, r76 = B2.measure()
    d76 = B2._digest(r76)
    ok = (d52 == REGRESS["b52"] and d69 == REGRESS["b69"]
          and d76 == REGRESS["b76"]
          and all(o for _, o in g52) and all(o for _, o in g69)
          and all(o for _, o in g76))
    rows = [
        "    regress: B52 %s == %s; B69 %s == %s; B76 %s == %s; all %d/%d "
        "%d/%d %d/%d" % (d52, REGRESS["b52"], d69, REGRESS["b69"],
                         d76, REGRESS["b76"], sum(o for _, o in g52), len(g52),
                         sum(o for _, o in g69), len(g69),
                         sum(o for _, o in g76), len(g76)),
        _line(ok, "G8", "B52/B69/B76 live re-measure unchanged after the B85 "
              "arms"),
    ]
    return ok, rows


GATES = [("G0", gate_g0), ("G1", gate_g1), ("G2", gate_g2), ("G3", gate_g3),
         ("G4", gate_g4), ("G5", gate_g5), ("G6", gate_g6), ("G7", gate_g7),
         ("G8", gate_g8)]

HEAD = ["B85  combat batch 3 - base-capture overrun + FUN_00501fc0 cleanup + "
        "probe-0x0b/facility morale + COMBAT messages"]
DECLARED = ("DECLARED UNMODELED: message string formatting/name rendering "
            "beyond the 6-arg template and the dialog/HUD flow; faction "
            "facility dwords 0x927a68/0x927a98/0x94d6c8/0x94d608 and the "
            "89-entry table + 0x985c1c mask are caller inputs; FUN_0047fa90 "
            "council state beyond the call condition; 8-direction retreat "
            "chooser (0x502cd0 32880-32930); base-destroy residue "
            "(FUN_004e4e10/FUN_00582fc0) = owner 0xff + 8 cleared tiles; "
            "ability/mode tables as booleans; PRNG/seed; no box, /proc, gdb, "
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
        ("PASS B85: %d/%d gates  digest %s" if pass_ok else
         "FAIL B85: %d/%d gates  digest %s") % (n_ok if same else 0, n_all, d1),
        DECLARED,
    ]
    if not os.environ.get("B85_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(OUT, "w") as fh:
            fh.write("\n".join(out) + "\n")
    print("\n".join(out))
    return 0 if pass_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())


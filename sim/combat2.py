"""sim.combat2 - rung B76 (slice P35): combat depth over the B52 unmodeled surface.

Accept: python3 -u -m sim.combat2 -> PASS B76: n/n gates  digest <hex16>
        writes evidence/b76_combat2.txt

Arms (BUILD_SPINE.md B76): 0x92ae85 domain weapon x3/2 + 0x0b probe special
(FUN_005ac310/5ac440), SE-morale caller (FUN_005ac0a0 + FUN_004fe720/930),
multi-defender stack model (FUN_00500b90 pick, 0x9332a8/0x9332aa chains),
artillery/bombard 3/2 damage (FUN_00502cd0 32447 branch), retreat guard
(COMBATRETREATED netplay only), parity vs the 47 valid B69 recorded fights.

NO /proc, no gdb, no Wine, no game-binary load (reads data/alpha.json, the
committed Ghidra export and evidence/b69_gdbraw.txt only).
"""
import hashlib
import os

from sim import combat as C
from sim import combatrecord as R

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence")
OUT = os.path.join(EVID, "b76_combat2.txt")
SH12 = os.path.join(ROOT, "ghidra_out", "shard_012.c")
SH15 = os.path.join(ROOT, "ghidra_out", "shard_015.c")
RAW = os.path.join(EVID, "b69_gdbraw.txt")

B69_SHA16 = "0d837676bce64596"
BOMB_NUM, BOMB_DEN = 3, 2
SCORE_PLAN_MULT = 16
PARITY = dict(valid=47, exact_a=8, exact_d=17, chassis_missile=0, plan0b=0)
REGRESS = dict(b52="2269ba678d88a622", b69="5867277359c94474")
RETREAT = "COMBATRETREATED"


class Stack:
    """Tile unit stack: the 0x9332a8 (next) / 0x9332aa (prev) linked-list order.

    units[0] is the head (the +0x9332aa prev-walk head), units[-1] the tail.
    """

    def __init__(self, units=()):
        self.units = list(units)

    def head(self):
        return self.units[0] if self.units else None

    def append(self, u):
        self.units.append(u)

    def remove(self, u):
        self.units.remove(u)

    def order(self):
        return list(self.units)

    def __len__(self):
        return len(self.units)


def _probe_pair(att, defn):
    return (C.weapon_mode(att) == C.PROBE_WEAPON_MODE
            and defn.plan == C.PROBE_PLAN)


TIE_LAST = True


def pick_defender(att, stack, visible_air=True):
    """FUN_00500b90 defender choice (declared simplifications: air visibility
    closed over visible_air, modifier rows not recomputed, probe gate kept).

    Score = ((D * remHP // maxHP) // 8 - weapon_strength) * (16 if plan<8 or
    plan==9 else 1); highest wins, later equal replaces earlier (<= compare).
    """
    best = None
    best_score = None
    wpn = C.weapon_signed(att.utype)
    probe = att.utype.plan == C.PROBE_PLAN
    for u in stack.units:
        if u.hp <= 0:
            continue
        if not visible_air and u.utype.domain == 2:
            continue
        if probe and u.utype.plan != C.PROBE_PLAN:
            continue
        D = C.defense_strength(u, att)
        if D == 0:
            return u
        rem = u.hp
        maxh = u.max_hp
        scaled = (D * rem) // maxh
        score = (scaled // 8) - wpn
        if u.utype.plan < 8 or u.utype.plan == 9:
            score *= SCORE_PLAN_MULT
        if best is None or (score <= best_score if TIE_LAST else score < best_score):
            best, best_score = u, score
    return best


def resolve_stack(att, stack, rng, mods_att=(), mods_def=(), trace=None):
    """Pick one defender from the stack and run the B52 duel; remove a dead
    defender from the stack; the remaining units stay."""
    defn = pick_defender(att, stack)
    if defn is None:
        return {"winner": "none", "defender": None, "removed": False,
                "rounds": 0, "A": None, "D": None}
    out = C.resolve(att, defn, rng, mods_att=mods_att, mods_def=mods_def)
    removed = False
    if defn.hp <= 0:
        stack.remove(defn)
        removed = True
    res = dict(out)
    res.update(defender=defn, removed=removed)
    return res


def bombard_n(A, D):
    """n = clamp((3*A)//den + 1, 1, 999); den = clamp(2*D, 1, 9999999).

    Both guards are in FUN_00502cd0 (shard_012.c:32474-32486): `puVar10=2*D;
    if (puVar10<1) puVar10=1; else if (9999999<puVar10) puVar10=9999999`.
    """
    den = min(9999999, max(1, BOMB_DEN * D))
    n = (BOMB_NUM * A) // den + 1
    if n < 1:
        n = 1
    elif n > 999:
        n = 999
    return n


def bombard(att, stack, rng, tile_air_ok=False, attacker_ability=0):
    """FUN_00502cd0 param_5==1 stack loop: one-sided artillery fire.

    For each defender in stack order: air defenders are skipped unless attacker
    ability bit 0x20 or the tile permits; n from the 3/2 rule; damage = rand()%n
    (0 if n<=1) capped so remaining HP >= max(1, maxHP//2); attacker takes no
    damage; movement is consumed when any target is engaged.
    """
    events = []
    consumed = False
    for defn in stack.order():
        if defn.hp <= 0:
            continue
        if defn.utype.domain == 2 and not (attacker_ability & 0x20) \
                and not tile_air_ok:
            events.append(dict(unit=defn, skipped="air"))
            continue
        A = C.attack_strength(att, defn)
        D = C.defense_strength(defn, att)
        n = bombard_n(A, D)
        draw = 0 if n <= 1 else rng.randrange(n)
        rem, maxh = defn.hp, defn.max_hp
        floor = max(1, maxh // 2)
        allowed = max(0, rem - floor)
        dmg = min(draw, allowed)
        defn.damage += dmg
        consumed = True
        events.append(dict(unit=defn, A=A, D=D, n=n, draw=draw, dmg=dmg,
                           hp=defn.hp))
    for defn in [u for u in stack.order() if u.hp <= 0]:
        stack.remove(defn)
    return dict(events=events, mp_consumed=consumed,
                att_damage=att.damage)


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


def _design_types(designs, f):
    r0 = f["rounds"][0]
    da = designs[r0["at"]]
    dd = designs[r0["dt"]]
    ua = C.Unit(C.UnitType(da["weapon"], da["armor"], da["reactor"], da["plan"],
                           R.CHASSIS_DOMAIN.get(da["chassis"], 0), da.get("name", ""),
                           da["chassis"]), r0["am"])
    ud = C.Unit(C.UnitType(dd["weapon"], dd["armor"], dd["reactor"], dd["plan"],
                           R.CHASSIS_DOMAIN.get(dd["chassis"], 0), dd.get("name", ""),
                           dd["chassis"]), r0["dm"])
    return ua, ud


def gate_g0():
    a = C.alpha()
    counts = {k: len(a[k]) for k in ("WEAPONS", "DEFENSES", "PLANS", "CHASSIS", "TRIAD")}
    counts_ok = counts == {"WEAPONS": 21, "DEFENSES": 10, "PLANS": 13,
                           "CHASSIS": 9, "TRIAD": 3}
    rows_ok = (C.fld("WEAPONS", 18, 0) == "Probe Team"
               and C.fld("WEAPONS", 18, 3) == str(C.PROBE_WEAPON_MODE)
               and C.fld("PLANS", 11, 0) == "Covert Ops"
               and [str(x).strip() for x in a["RULES"][2]["fields"]] == ["3", "2"]
               and C.fld("WEAPONS", 13, 2) == str(C.BLAST_STRENGTH_LIMIT)
               and [C.chassis_missile(i) for i in range(9)]
               == [i == C.MISSILE_CHASSIS for i in range(9)])
    s15, s12 = _shard(SH15), _shard(SH12)
    wb = _fn_body(s15, 0x5ac310)
    ab = _fn_body(s15, 0x5ac440)
    se15 = _fn_body(s15, 0x5ac0a0)
    f720 = _fn_body(s12, 0x4fe720)
    f930 = _fn_body(s12, 0x4fe930)
    b90 = _fn_body(s12, 0x500b90)
    bomb = _fn_body(s12, 0x502cd0)
    anchors = {
        "weapon probe head": "[iVar2] == '\\v'" in wb and "return 0x10;" in wb,
        "armor probe head": "return 0x10;" in ab and "[param_1] * 0x10] == '\\v'" in ab,
        "x3/2": "(&DAT_0092ae85)[" in wb and "(iVar2 * 3) / 2;" in wb
                and "cVar1 < 'c'" in wb,
        "psi <<3": wb.count("<< 3") >= 2 and "return DAT_0092a2e8;" in ab
                   and ab.count("<< 3") >= 1,
        "se caller": all(k in se15 for k in (
            "(&DAT_0094d6b8", "iVar4 < -4", "iVar4 = -4", "iVar4 = iVar4 + 1",
            "iVar4 = iVar4 + -1", "(int)uVar1 < 0", "6 < (int)uVar1"))
            and all(k in f720 for k in (
                "(&DAT_0094d68c + uVar5 * 0x20bc)", "1 < *(int *)(&DAT_0094d68c",
                "param_1 = param_1 + 1;"))
            and all(k in f930 for k in (
                "(&DAT_0094d68c + uVar5 * 0x20bc)", "1 < *(int *)(&DAT_0094d68c",
                "iVar2 = iVar2 + 1;")),
        "stack chains": "(int)&DAT_009332a8 + local_8" in b90
                        and "(&DAT_009332aa)[param_1 * 0x1a]" in b90
                        and "FUN_00500b90(" in s12,
        "bombard": all(k in bomb for k in (
            "DAT_0092a28c * local_24", "DAT_0092a288 * local_10",
            "/ (int)puVar10 + 1;", "(int)puVar10 < 1", "9999999 < (int)puVar10",
            "999 < iVar6", "iVar6 = 999;")) and "FUN_005acdb0(" in s12,
        "retreat": "s_COMBATRETREATED_0068d590" in s12,
    }
    with open(RAW, "rb") as fh:
        raw_sha = hashlib.sha256(fh.read()).hexdigest()[:16]
    ok = counts_ok and rows_ok and raw_sha == B69_SHA16 and all(anchors.values())
    rows = [
        "    alpha: %s; rows Probe Team mode %s, PLANS[11]=%s, PB strength %s, RULES[2]=%s, "
        "missile flag %s" % (counts, C.fld("WEAPONS", 18, 3), C.fld("PLANS", 11, 0),
                             C.fld("WEAPONS", 13, 2),
                             [str(x).strip() for x in a["RULES"][2]["fields"]],
                             [i for i in range(9) if C.chassis_missile(i)]),
        "    shard anchors: %s; B69 raw sha16 %s == %s" % (anchors, raw_sha, B69_SHA16),
        _line(ok, "G0", "pins + alpha rows: WEAPONS 21/DEFENSES 10/PLANS 13/CHASSIS 9/"
              "TRIAD 3, probe mode 11 row 18, PLANS row 11 Covert Ops, missile flag only "
              "chassis 8, PB strength 99; shard anchors for probe head, 0x92ae85 x3/2, "
              "SE caller clamp, stack chains, bombard 3/2, COMBATRETREATED; B69 sha16"),
    ]
    return ok, rows


def gate_g1():
    normal = C.UnitType(weapon=20, armor=0, reactor=1, chassis=0)   # Conv Payload 12
    missile = C.UnitType(weapon=20, armor=0, reactor=1, chassis=8)
    pb_n = C.UnitType(weapon=13, armor=0, reactor=1, chassis=0)
    pb_m = C.UnitType(weapon=13, armor=0, reactor=1, chassis=8)
    probe = C.UnitType(weapon=18, armor=0, reactor=1, plan=11, chassis=0)
    scout = C.UnitType(weapon=0, armor=0, reactor=1, chassis=0)
    conv = C.UnitType(weapon=20, armor=0, reactor=1, chassis=0)
    d = (C.weapon_base_ex(missile, conv), C.weapon_base_ex(normal, conv),
         C.weapon_base_ex(missile, None), C.weapon_base_ex(normal, None),
         C.weapon_base_ex(pb_m, pb_m), C.weapon_base_ex(pb_n, pb_n))
    d_ok = d == (144, 96, 18, 12, 792, 792)
    probe_ok = (C.weapon_base_ex(probe, probe) == 16
                and C.armor_base_ex(probe, probe) == 16
                and C.weapon_base_ex(probe, scout) == 0
                and C.armor_base_ex(C.UnitType(weapon=18, armor=0, reactor=1),
                                    scout) == 8
                and C.armor_base_ex(probe, scout) == 8
                and C.armor_base_ex(C.UnitType(weapon=20, armor=0, reactor=1, chassis=0),
                                    probe) == 8)
    # probe-vs-probe is special both ways; a probe attacking a non-probe is 0
    psi_ok = (C.weapon_base_ex(C.UnitType(weapon=12), C.UnitType(weapon=0, domain=0)) == 24
              and C.weapon_base_ex(C.UnitType(weapon=12), None) == 3
              and C.armor_base_ex(C.UnitType(weapon=0, armor=9, domain=1), None) == 2
              and C.weapon_base_ex(C.UnitType(weapon=0, armor=9, domain=1), None) == 1)
    ok = d_ok and probe_ok and psi_ok
    rows = [
        "    domain: missile-chassis W12=%d vs normal=%d (no opponent %d/%d); PB 99 "
        "excluded %d/%d; weapon probe-vs-probe %d, armor %d, probe-vs-scout weapon %d "
        "armor %d, probe-def vs scout %d, nonprobe-mode armor vs covert %d; psi no-opponent "
        "%d, psi armor no-opponent %d" % (
            d[0], d[1], d[2], d[3], d[4], d[5],
            C.weapon_base_ex(probe, probe), C.armor_base_ex(probe, probe),
            C.weapon_base_ex(probe, scout),
            C.armor_base_ex(C.UnitType(weapon=18, armor=0, reactor=1), scout),
            C.armor_base_ex(probe, scout),
            C.armor_base_ex(C.UnitType(weapon=20, armor=0, reactor=1, chassis=0), probe),
            C.weapon_base_ex(C.UnitType(weapon=12), None),
            C.armor_base_ex(C.UnitType(weapon=0, armor=9, domain=1), None)),
        _line(ok, "G1", "0x92ae85 x3/2 + 0x0b probe arms: Missile W12 144 vs 96 "
              "(12*3//2<<3), no-opponent 18, PB 99 excluded 792; probe-vs-probe 16/16, "
              "probe-vs-nonprobe 0 weapon / 8 armor, probe-def vs scout 8, nonprobe-mode "
              "armor vs covert 8; psi no-opponent 3/2 (DAT_0092a2dc/2e8)"),
    ]
    return ok, rows


def gate_g2():
    from sim.socio import Socio
    sv = [C.se_spread(x) for x in range(-5, 6)]
    sv_ok = sv == [-3, -3, -2, -1, -1, 0, 1, 1, 2, 3, 3]
    soc = Socio()
    mi = soc.keywords.index("MORALE")
    r2 = soc.apply((0, 0, 0, 3))[mi]
    r4 = soc.apply((1, 2, 1, 3))[mi]
    eff_ok = (r2 == 2 and r4 == 4
              and C.effective_morale(3, None, r2) == 4
              and C.effective_morale(3, None, r4) == 3
              and C.effective_morale(3, 4, 0) == 6
              and C.effective_morale(3, -3, 0) == 1
              and C.effective_morale(0, 0, 0) == 1
              and C.effective_morale(3, 2, 2, psi=True) == 3
              and C.effective_morale(6, 4, 2) == 6)
    ok = sv_ok and eff_ok
    rows = [
        "    se_spread -5..5 = %s; socio MORALE settings (0,0,0,3)=%d, (1,2,1,3)=%d; "
        "eff raw3 r2=%d r4=%d se4=%d se-3=%d raw0=%d psi=%d clamp6=%d" % (
            sv, r2, r4, C.effective_morale(3, None, r2),
            C.effective_morale(3, None, r4), C.effective_morale(3, 4, 0),
            C.effective_morale(3, -3, 0), C.effective_morale(0, 0, 0),
            C.effective_morale(3, 2, 2, psi=True), C.effective_morale(6, 4, 2)),
        _line(ok, "G2", "SE-morale caller: SE dword clamp -4..4 map -4->-3..4->3; "
              "#SOCIO MORALE rating 2 -> +1, 4 -> no; effective clamp 1..6, psi returns "
              "raw; B38 grid ratings"),
    ]
    return ok, rows


def gate_g3():
    scout = C.UnitType(weapon=0, armor=0, reactor=1, chassis=0)
    armor2 = C.UnitType(weapon=0, armor=1, reactor=1, chassis=0)
    probe = C.UnitType(weapon=18, armor=0, reactor=1, plan=11, chassis=0)
    att = C.Unit(scout, 2)
    a = C.Unit(C.UnitType(weapon=0, armor=0, reactor=1, chassis=0), 2)
    b = C.Unit(armor2, 2)
    b.damage = 5
    c = C.Unit(scout, 2)
    st = Stack([a, b, c])
    got = pick_defender(att, st)
    # same scores -> last wins: reversing the stack order changes the pick
    st_rev = Stack([c, b, a])
    got_rev = pick_defender(att, st_rev)
    # a D=256*..; b D=512*.. remHP 5/10 -> scaled 512*5//10=256, /8=32; *16 plan<8=512
    # c same as a -> tie last wins? a scaled 256, /8=32 *16 = 512; c equal -> c wins
    order_ok = st.order() == [a, b, c] and len(st) == 3 and got is c and got_rev is a
    probe_st = Stack([a, b])
    pprobe = C.Unit(probe, 2)
    probe_pick_ok = pick_defender(pprobe, probe_st) is None
    covert = C.Unit(probe, 2)
    probe_st.append(covert)
    probe_pick_ok = probe_pick_ok and pick_defender(pprobe, probe_st) is covert
    # resolve_stack removes a dead defender, keeps the rest
    att2 = C.Unit(C.UnitType(weapon=2, armor=0, reactor=1, chassis=0), 3)
    d1 = C.Unit(scout, 2)
    d2 = C.Unit(scout, 2)
    st2 = Stack([d1, d2])
    out = resolve_stack(att2, st2, C.SeqRng([1, 0]))
    rem_ok = out["winner"] == "attacker" and out["removed"] \
        and out["defender"] not in st2.units and st2.units == [d1]
    ok = order_ok and got is c and probe_pick_ok and rem_ok
    rows = [
        "    stack list %s len %d; pick over [a,b(dmg5),c] = %s, reversed [c,b,a] = %s "
        "(plan<8 x%d score tie last wins); probe attacker picks %s; resolve_stack removes "
        "dead -> %s" % (
            order_ok, len(st), "c" if got is c else "other",
            "a" if got_rev is a else "other", SCORE_PLAN_MULT,
            "covert" if probe_pick_ok else "wrong", rem_ok),
        _line(ok, "G3", "multi-defender stack: list order + size, FUN_00500b90 scoring "
              "((D*remHP/maxHP)//8 - W) x16 for plan<8/9, probe attacker only plan 0x0b, "
              "dead defender removed, survivors stay"),
    ]
    return ok, rows


def gate_g4():
    scout = C.UnitType(weapon=0, armor=0, reactor=1, chassis=0)
    heavy = C.UnitType(weapon=2, armor=0, reactor=1, chassis=0)
    air = C.UnitType(weapon=0, armor=0, reactor=1, chassis=5, domain=2)
    att = C.Unit(heavy, 2)
    n_ok = (bombard_n(256, 256) == 2 and bombard_n(1152, 256) == 7
            and bombard_n(1152, 0) == 999 and bombard_n(0, 10) == 1)
    u1 = C.Unit(scout, 2)
    u2 = C.Unit(scout, 2)
    u2.damage = 8
    u3 = C.Unit(C.UnitType(weapon=0, armor=0, reactor=2, chassis=0), 2)
    ua = C.Unit(air, 2)
    st = Stack([u1, ua, u2, u3])
    rng = C.SeqRng([6, 4, 5])
    out = bombard(att, st, rng)
    ev = [(e.get("skipped") or (e["draw"], e["dmg"], e["hp"])) for e in out["events"]]
    loop_ok = ev == [(6, 5, 5), "air", (4, 0, 2), (5, 5, 15)] and rng.i == 3 \
        and att.damage == 0 and out["mp_consumed"] is True \
        and u1.damage == 5 and u2.damage == 8 and u3.damage == 5
    st2 = Stack([C.Unit(air, 2)])
    out2 = bombard(att, st2, C.SeqRng([0]), attacker_ability=0x20)
    air_ok = len(out2["events"]) == 1 and out2["events"][0].get("skipped") is None \
        and out2["events"][0]["dmg"] == 0 and out2["events"][0]["n"] == 7
    ok = n_ok and loop_ok and air_ok
    rows = [
        "    bombard n(256,256)=%d (1152,256)=%d (1152,0)=%d (0,10)=%d; stack events %s "
        "rng used %d att dmg %d mp %s; air bit0x20 event n=%d dmg=%d" % (
            bombard_n(256, 256), bombard_n(1152, 256), bombard_n(1152, 0),
            bombard_n(0, 10), ev, rng.i, att.damage, out["mp_consumed"],
            out2["events"][0]["n"], out2["events"][0]["dmg"]),
        _line(ok, "G4", "artillery/bombard: n=clamp((3*A)//(2*D)+1,1,999) (2/7/999), "
              "rand()%n draws, floor cap min(draw, remHP-maxHP//2) leaves >= half HP "
              "(5/0/5), air skipped unless ability 0x20/tile, attacker no damage, "
              "movement consumed"),
    ]
    return ok, rows


def gate_g5():
    went_ok = (C.retreat_allowed(False, 0, 0, True) is None
               and C.retreat_allowed(True, 1, 0, True) is None
               and C.retreat_allowed(True, 0, 0, False) is None
               and C.retreat_allowed(True, 0, 0, True) == RETREAT
               and C.retreat_allowed(0, 0, 0, True) is None)
    ok = went_ok
    rows = [
        "    retreat_allowed: solo=%s netplay-nonhuman=%s netplay-human-dead=%s "
        "netplay-human-alive=%s" % (
            C.retreat_allowed(False, 0, 0, True), C.retreat_allowed(True, 1, 0, True),
            C.retreat_allowed(True, 0, 0, False), C.retreat_allowed(True, 0, 0, True)),
        _line(ok, "G5", "retreat guard: COMBATRETREATED only when netplay!=0 and the "
              "defender is the human player and survives; solo path returns None"),
    ]
    return ok, rows


def gate_g6():
    designs, fights = R.parse()
    valid, _retreat, _unk = R.split_fights(designs, fights)
    ch8 = pl0b = exa = exd = matched = 0
    for f, att0, dfn0 in valid:
        ua, ud = _design_types(designs, f)
        r0 = f["rounds"][0]
        da, dd = designs[r0["at"]], designs[r0["dt"]]
        if da["chassis"] == 8 or dd["chassis"] == 8:
            ch8 += 1
        if da["plan"] == 0x0b or dd["plan"] == 0x0b:
            pl0b += 1
        A = C.attack_strength(ua, ud)
        D = C.defense_strength(ud, ua)
        if A == r0["A"]:
            exa += 1
        if D == r0["D"]:
            exd += 1
        st = Stack([ud])
        chosen = pick_defender(ua, st)
        want = R.decode(att0, dfn0, f)
        seq = []
        for r in f["rounds"]:
            seq.extend([r["rA"], r["rD"]])
        ua.damage, ud.damage = r0["dmg_att"], r0["dmg_def"]
        try:
            got = C.resolve(ua, ud, R.ExactRng(seq))
        except ValueError:
            continue
        if chosen is ud and (got["winner"], got["rounds"], got["att_damage"],
                             got["def_damage"]) == (want["winner"], want["rounds"],
                                                    want["att_damage"],
                                                    want["def_damage"]):
            matched += 1
    ok = (len(valid) == PARITY["valid"] and matched == PARITY["valid"]
          and exa == PARITY["exact_a"] and exd == PARITY["exact_d"]
          and ch8 == PARITY["chassis_missile"] and pl0b == PARITY["plan0b"])
    rows = [
        "    B69 parity: valid %d matched %d; exact A %d/%d D %d/%d; fights using "
        "missile chassis %d, probe plan 0x0b %d (arms inactive in the capture)" % (
            len(valid), matched, exa, len(valid), exd, len(valid), ch8, pl0b),
        _line(ok, "G6", "B69 recorded-fight parity: 47/47 valid fights replay through "
              "Stack+pick_defender+combat.resolve to the recorded outcome; A exact 8/47, "
              "D exact 17/47; capture contains 0 missile-chassis and 0 plan-0x0b fights"),
    ]
    return ok, rows


def gate_g7():
    base = [(n, fn) for n, fn in GATES if n != "G7"]
    g1, r1 = _measure_raw(base)
    g2, r2 = _measure_raw(base)
    ok = (g1 == g2 and r1 == r2 and _digest(r1) == _digest(r2))
    rows = [
        "    determinism: two in-process measurements rows equal=%s digest %s == %s" % (
            r1 == r2, _digest(r1), _digest(r2)),
        _line(ok, "G7", "determinism: two in-process runs equal rows and digest"),
    ]
    return ok, rows


def gate_g8():
    g52, r52 = C.measure()
    d52 = C._digest(r52)
    g69, r69 = R.measure()
    d69 = R._digest(r69)
    ok = (d52 == REGRESS["b52"] and d69 == REGRESS["b69"]
          and all(o for _, o in g52) and all(o for _, o in g69))
    rows = [
        "    regress: B52 digest %s == %s all %d/%d; B69 digest %s == %s all %d/%d" % (
            d52, REGRESS["b52"], sum(o for _, o in g52), len(g52),
            d69, REGRESS["b69"], sum(o for _, o in g69), len(g69)),
        _line(ok, "G8", "B52/B69 live re-measure: sim.combat digest 2269ba678d88a622 and "
              "sim.combatrecord digest 5867277359c94474 unchanged after the B76 arms"),
    ]
    return ok, rows


GATES = [("G0", gate_g0), ("G1", gate_g1), ("G2", gate_g2), ("G3", gate_g3),
         ("G4", gate_g4), ("G5", gate_g5), ("G6", gate_g6), ("G7", gate_g7),
         ("G8", gate_g8)]

HEAD = ["B76  combat depth - 0x92ae85 domain weapon + 0x0b probe + SE-morale caller + "
        "stack/bombard/retreat + B69 parity"]
DECLARED = ("DECLARED UNMODELED: modifier trigger truth table (caller rows); FUN_00502cd0 "
            "dialog/message flow and base-capture overrun; FUN_005ac0a0 probe-plan 0x0b "
            "facility/wonder branch, 0x927a68/0x927a98 facility terms and 0x95da9c/0x95da40 "
            "ability modifiers; FUN_00501fc0 stack cleanup/retreat-move details; "
            "FUN_004febe0 modifier arms beyond B52; PRNG distribution/seed; COMBATWIN/LOSS/"
            "SURVIVE message posting; native/air-drop/second-weapon branches")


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


def _digest(rows):
    h = hashlib.sha256()
    for r in rows:
        h.update(r.encode("utf-8"))
        h.update(b"\n")
    return h.hexdigest()[:16]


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
        ("PASS B76: %d/%d gates  digest %s" if pass_ok else "FAIL B76: %d/%d gates  digest %s")
        % (n_ok if same else 0, n_all, d1),
        DECLARED,
    ]
    if not os.environ.get("B76_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(OUT, "w") as fh:
            fh.write("\n".join(out) + "\n")
    print("\n".join(out))
    return 0 if pass_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

"""sim.combat - rung B52 (slice P3): the terran.exe attack-resolution law.

Accept: python3 -u -m sim.combat -> PASS B52: n/n gates  digest <hex>
        writes evidence/b52_combat.txt

Law (docs/attack-resolution-law.md, P3-ANS evidence/p3_attack_law.txt):
  * A = 32 * weapon * (effective morale + 6); D = 32 * armor * (m + 6)
    (8.8 fixed point: 256 == 1.00; weapon/armor strength from alpha #WEAPONS /
    #DEFENSES column 2, negative = Psi).
  * Psi strength = RULES rows 17..19 ratio indexed by the defender's triad domain
    (attacker weapon uses the target unit's domain; psi armor uses the armored
    unit's OWN domain, FUN_005ac440 param_1) (Land 3:2, Sea 1:1, Air 1:1) << 3.
    Special plan byte 0x0c (#PLANS row 12 Artifact) makes D = 1 and max HP = 1.
  * Max HP = 10 * clamp(reactor, 1, 3).
  * Modifiers: x = ((100 + rule) * x) // 100 (penalties (100 - rule)); applied in
    caller order; caller supplies the triggered (row, penalty) list because the
    trigger truth table is UNMODELED.
  * Round: rA = rand() % A (0 if A<=1), rD = rand() % D (0 if D<=1); attacker
    hits iff rA > rD else defender hits.  Normal hit 1 HP; psi hit (weapon or
    armor signed strength < 0) = struck unit's raw reactor byte.
  * Loop until one side's remaining HP (maxHP - damage byte) <= 0; loser removed
    at 0 HP, winner's damage byte persists.
  * Morale: NO direct loss in the fight; winner promotion FUN_005024a0: raw
    byte < 6, effective < 6, (plan < 8 or armor strength > 1), automatic iff
    effective <= 2 else 50% (rand() & 1 == 0), raw byte += 1.

NO /proc, no gdb, no Wine, no game-binary load (reads data/alpha.json and the
committed Ghidra text export only).
"""
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALPHA = os.path.join(ROOT, "data", "alpha.json")
EVID = os.path.join(ROOT, "evidence")
SHARD012 = os.path.join(ROOT, "ghidra_out", "shard_012.c")
SHARD015 = os.path.join(ROOT, "ghidra_out", "shard_015.c")

FIXED = 256
WEAPON_SCALE = 8
ATTACK_MULT = 4          # weapon_base (strength*8) * (m+6) * 4 = 32*w*(m+6)
DEFENSE_MULT = 4         # armor_base  (strength*8) * (m+6) * 4 = 32*a*(m+6)
MORALE_BONUS = 6
MORALE_MAX = 6
HP_PER_REACTOR = 10
REACTOR_CLAMP = (1, 3)
SPECIAL_PLAN = 0x0c      # unit-type +0x2a == 0x0c (PLANS row 12 Artifact)
PSI_ROWS = (17, 18, 19)
COMBAT_ROWS = tuple(range(21, 42))
EXPECT_RULES = (25, 0, 0, 0, 25, 0, 25, 50, 25, 50, 25, 50, 50, 50, 100, 50, 50, 100, 100, 25, 10)
EXPECT_PSI = ((3, 2), (1, 1), (1, 1))
COMBAT_ROW_NAMES = (
    "intrinsic base defense", "attacking along road", "attacking from higher elevation",
    "penalty attacking from lower elevation", "mobile unit in open ground",
    "defend vs mobile in rough", "infantry vs base", "penalty attack after airdrop",
    "Fanatic attack bonus", "land guns vs ship artillery bonus",
    "artillery bonus per level of altitude", "Trance bonus defending vs psi",
    "Empath Song bonus attacking vs psi", "penalty air superiority vs ground",
    "air superiority vs air", "penalty non-combat defending vs combat",
    "Comm Jammer defending vs mobile", "bonus vs ships caught in port",
    "AAA bonus vs air units", "defend in range of friendly sensor",
    "psi attack bonus per +PLANET",
)
PENALTY_ROWS = frozenset((24, 28, 34, 36))
MORALE_NAMES = ("Very Green", "Green", "Disciplined", "Hardened", "Veteran", "Commando", "Elite")

_ALPHA = None


def alpha():
    global _ALPHA
    if _ALPHA is None:
        with open(ALPHA, encoding="utf-8") as fh:
            _ALPHA = json.load(fh)
    return _ALPHA


def fld(section, idx, col=0):
    return str(alpha()[section][idx]["fields"][col]).strip()


def rule_value(row):
    if row not in COMBAT_ROWS and row not in PSI_ROWS and row not in (0, 1, 2):
        raise KeyError("rule row %r" % (row,))
    return int(fld("RULES", row, 0))


def psi_ratios():
    return {
        "att": [int(fld("RULES", r, 0)) for r in PSI_ROWS],
        "def": [int(fld("RULES", r, 1)) for r in PSI_ROWS],
    }


class UnitType:
    """Unit type: alpha #WEAPONS / #DEFENSES row indices, reactor byte, plan, domain."""

    __slots__ = ("weapon", "armor", "reactor", "plan", "domain", "name", "chassis")

    def __init__(self, weapon=0, armor=0, reactor=1, plan=-1, domain=0, name="",
                 chassis=None):
        self.weapon = weapon
        self.armor = armor
        self.reactor = reactor
        self.plan = plan
        self.domain = domain
        self.name = name
        self.chassis = chassis          # B76: alpha #CHASSIS ordinal (None = B52 default)


class Unit:
    __slots__ = ("utype", "morale", "morale_eff", "damage")

    def __init__(self, utype, morale=0, morale_eff=None):
        self.utype = utype
        self.morale = int(morale)          # raw byte 0x93329c
        self.morale_eff = morale_eff       # effective morale (SE/faction modifiers; None = raw)
        self.damage = 0                    # damage byte 0x933288

    @property
    def effective_morale(self):
        m = self.morale if self.morale_eff is None else self.morale_eff
        return max(0, min(MORALE_MAX, m))

    @property
    def max_hp(self):
        return max_hp(self.utype)

    @property
    def hp(self):
        return max(0, self.max_hp - self.damage)


def weapon_signed(utype):
    return int(fld("WEAPONS", utype.weapon, 2))


def armor_signed(utype):
    return int(fld("DEFENSES", utype.armor, 2))


def weapon_base(att_type, def_type):
    """FUN_005ac310 base (before *8 is folded: strength<<3), opponent present."""
    s = weapon_signed(att_type)
    if s < 0:                          # Psi weapon: ratio by target's triad domain
        return psi_ratios()["att"][def_type.domain] * WEAPON_SCALE
    return abs(s) * WEAPON_SCALE


def armor_base(def_type):
    """FUN_005ac440 base: armor strength clamped 1..9999 <<3; Psi armor ratio."""
    s = armor_signed(def_type)
    if s < 0:
        return psi_ratios()["def"][def_type.domain] * WEAPON_SCALE
    return max(1, min(9999, s)) * WEAPON_SCALE


def attack_strength(att, defn):
    return weapon_base(att.utype, defn.utype) * (att.effective_morale + MORALE_BONUS) * ATTACK_MULT


def defense_strength(defn, att):
    if defn.utype.plan == SPECIAL_PLAN:   # FUN_004fe930 returns 1
        return 1
    return armor_base(defn.utype) * (defn.effective_morale + MORALE_BONUS) * DEFENSE_MULT


def max_hp(utype):
    if utype.plan == SPECIAL_PLAN:
        return 1
    r = int(utype.reactor)
    r = min(REACTOR_CLAMP[1], max(REACTOR_CLAMP[0], r))
    return HP_PER_REACTOR * r


def is_psi(att_type, def_type):
    return weapon_signed(att_type) < 0 or armor_signed(def_type) < 0


def apply_mod(x, pct, penalty=False):
    """((100 + rule) * x) / 100 or ((100 - rule) * x) / 100, C integer division."""
    factor = (100 - pct) if penalty else (100 + pct)
    num = x * factor
    return num // 100 if num >= 0 else -((-num) // 100)


def apply_rules(x, mods=()):
    """Apply triggered (row, penalty) modifiers in caller order."""
    for row, penalty in mods:
        x = apply_mod(x, rule_value(row), bool(penalty))
    return x


def hit_counts(A, D):
    """Exact (wins, total) for attacker: rA=rand()%A (0 if A<=1), rD=rand()%D."""
    if A <= 1:
        return 0, (1 if D <= 1 else D)
    if D <= 1:
        return A - 1, A
    k = min(D, A - 1)
    wins = k * (A - 1) - k * (k - 1) // 2
    return wins, A * D


def hit_prob(A, D):
    w, t = hit_counts(A, D)
    return w / float(t)


def odds_display(A):
    """Strength display in hundredths (256 -> 100 = 1.00; 1152 -> 450 = 4.50)."""
    return (A * 100) // FIXED


def hit_damage(att, defn, attacker_hits):
    if is_psi(att.utype, defn.utype):
        return int(defn.utype.reactor) if attacker_hits else int(att.utype.reactor)
    return 1


def resolve(att, defn, rng, mods_att=(), mods_def=()):
    """Fight until one side's remaining HP <= 0.  Returns outcome dict."""
    A = apply_rules(attack_strength(att, defn), mods_att)
    D = apply_rules(defense_strength(defn, att), mods_def)
    rounds = att_hits = def_hits = 0
    while att.hp > 0 and defn.hp > 0:
        rounds += 1
        rA = 0 if A <= 1 else rng.randrange(A)
        rD = 0 if D <= 1 else rng.randrange(D)
        if rA <= rD:                   # tie goes to the defender
            def_hits += 1
            att.damage += hit_damage(att, defn, False)
        else:
            att_hits += 1
            defn.damage += hit_damage(att, defn, True)
    if defn.hp <= 0 and att.hp > 0:
        winner = "attacker"
    elif att.hp <= 0 and defn.hp > 0:
        winner = "defender"
    else:
        winner = "none"
    return {"winner": winner, "rounds": rounds, "att_hits": att_hits,
            "def_hits": def_hits, "A": A, "D": D,
            "att_damage": att.damage, "def_damage": defn.damage,
            "att_hp": att.hp, "def_hp": defn.hp}


def promote(u, rng):
    """FUN_005024a0 winner promotion.  Returns True iff the raw morale byte rose."""
    if u.morale >= MORALE_MAX or u.effective_morale >= MORALE_MAX:
        return False
    if not (u.utype.plan < 8 or armor_signed(u.utype) > 1):
        return False
    if u.effective_morale > 2:
        if (rng.randrange(2) & 1) != 0:
            return False
    u.morale += 1
    return True


# ---------------------------------------------------------------------------
# B76 (P35) combat depth arms: 0x92ae85 domain weapon x3/2, 0x0b probe special,
# SE-morale caller, retreat marker.  B52 defaults (chassis=None) are unchanged.
MISSILE_CHASSIS = 8
PROBE_PLAN = 0x0b
PROBE_WEAPON_MODE = 0x0b
PROBE_STRENGTH = 0x10
BLAST_STRENGTH_LIMIT = 99
RETREAT_MARKER = "COMBATRETREATED"


def weapon_mode(utype):
    """alpha #WEAPONS col 3 (mode byte; row 18 Probe Team = 11)."""
    return int(fld("WEAPONS", utype.weapon, 3))


def chassis_missile(chassis):
    """alpha #CHASSIS row col 11 == 1 -> the 0x92ae85 missile/chassis flag."""
    if chassis is None or chassis < 0 or chassis >= len(alpha()["CHASSIS"]):
        return False
    return str(alpha()["CHASSIS"][chassis]["fields"][11]).strip() == "1"


def weapon_base_ex(att_type, defn=None, allow_psi=0, chassis=None):
    """FUN_005ac310 with the B76 arms.  defn=None means no opponent present."""
    if defn is not None and weapon_mode(att_type) == PROBE_WEAPON_MODE \
            and defn.plan == PROBE_PLAN:
        return PROBE_STRENGTH
    s = weapon_signed(att_type)
    if allow_psi == 0 and (s < 0 or (defn is not None and armor_signed(defn) < 0)):
        if defn is None:
            return psi_ratios()["att"][0]
        return psi_ratios()["att"][defn.domain] << 3
    v = abs(s)
    ch = att_type.chassis if chassis is None else chassis
    if chassis_missile(ch) and s < BLAST_STRENGTH_LIMIT:
        v = (v * 3) // 2
    return v << 3 if defn is not None else v


def armor_base_ex(deft, att=None, allow_psi=0):
    """FUN_005ac440 with the B76 probe arm.  att=None means no opponent present."""
    if att is not None and weapon_mode(deft) == PROBE_WEAPON_MODE \
            and att.plan == PROBE_PLAN:
        return PROBE_STRENGTH
    s = armor_signed(deft)
    if allow_psi == 0 and (s < 0 or (att is not None and weapon_signed(att) < 0)):
        if att is None:
            return psi_ratios()["def"][0]     # DAT_0092a2e8 (row 17 col 1 = 2)
        return psi_ratios()["def"][deft.domain] << 3
    v = max(1, min(9999, s))
    return v << 3 if att is not None else v


def se_spread(se_dword):
    """FUN_005ac0a0 SE dword clamp -4..4 then x<-1 -> x+1, x>1 -> x-1."""
    x = max(-4, min(4, int(se_dword)))
    if x < -1:
        return x + 1
    if x > 1:
        return x - 1
    return x


def _clamp_morale(v, lo=0):
    return max(lo, min(MORALE_MAX, int(v)))


def effective_morale(raw, se_dword=None, morale_rating=0, param_5=True, psi=False):
    """FUN_005ac0a0 + FUN_004fe720/930 caller: raw byte + SE spread (+morale rating
    in {2,3} -> +1), clamped 0..6 (caller param_5: 1..6).  psi returns raw."""
    if psi:
        return raw
    base = raw if se_dword is None else raw + se_spread(se_dword)
    eff = _clamp_morale(base, 0)
    if param_5 and 1 < int(morale_rating) < 4:
        eff += 1
    return _clamp_morale(eff, 1 if param_5 else 0)


def retreat_allowed(netplay, def_owner, human_player, defender_alive):
    """COMBATRETREATED guard (shard_012.c:33782-33798): netplay only, human
    defender, defender survives.  Returns the marker or None."""
    if netplay and def_owner == human_player and defender_alive:
        return RETREAT_MARKER
    return None


class SeqRng:
    """Deterministic RNG stub: cycles through declared rolls, value % n."""

    def __init__(self, seq):
        self.seq = list(seq)
        self.i = 0

    def randrange(self, n):
        if n <= 1:
            return 0
        v = self.seq[self.i % len(self.seq)]
        self.i += 1
        return v % n


class NoRoll:
    """Fails if the model rolls the RNG (proves an automatic branch)."""

    def randrange(self, n):
        raise AssertionError("unexpected RNG roll")


def _line(ok, g, text):
    return "%s   %s %s" % ("ok" if ok else "BAD", g, text)


def _digest(rows):
    h = hashlib.sha256()
    for r in rows:
        h.update(r.encode("utf-8"))
        h.update(b"\n")
    return h.hexdigest()[:16]


def _shard(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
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


def _scout(morale=2, reactor=1, plan=-1, **kw):
    kw.setdefault("weapon", 0)
    kw.setdefault("armor", 0)
    return Unit(UnitType(reactor=reactor, plan=plan, **kw), morale)


def gate_g0():
    a = alpha()
    counts = {k: len(a[k]) for k in ("WEAPONS", "DEFENSES", "MORALE", "REACTORS", "TRIAD", "PLANS")}
    counts_ok = counts == {"WEAPONS": 21, "DEFENSES": 10, "MORALE": 7,
                           "REACTORS": 4, "TRIAD": 3, "PLANS": 13}
    names_ok = tuple(fld("MORALE", i) for i in range(7)) == MORALE_NAMES
    triad_ok = tuple(fld("TRIAD", i) for i in range(3)) == ("Land", "Sea", "Air")
    plan12 = fld("PLANS", 12, 0) == "Artifact" and fld("PLANS", 12, 1) == "Alien Artifact"
    const_ok = (FIXED == 256 and WEAPON_SCALE == 8 and ATTACK_MULT == 4 and DEFENSE_MULT == 4
                and MORALE_BONUS == 6 and HP_PER_REACTOR == 10 and REACTOR_CLAMP == (1, 3)
                and SPECIAL_PLAN == 0x0c and COMBAT_ROWS == tuple(range(21, 42)))
    s12, s15 = _shard(SHARD012), _shard(SHARD015)
    b_atk = _fn_body(s12, 0x4fe720)
    b_def = _fn_body(s12, 0x4fe930)
    b_res = _fn_body(s12, 0x502cd0)
    b_mod = _fn_body(s12, 0x4febe0)
    w_att = _fn_body(s15, 0x5ac310)
    w_def = _fn_body(s15, 0x5ac440)
    anchors = {
        "atk": "return iVar3 * (param_1 + 6) * 4;" in b_atk and "FUN_005ac310" in b_atk,
        "def": "return iVar2 * param_2;" in b_def,
        "tie": "if (iVar5 <= iVar6) break;" in b_res,
        "psi8": w_att.count("<< 3") >= 2 and w_def.count("<< 3") >= 1,
        "mod+": "((DAT_0092a328 + 100) * local_8) / 100;" in b_mod,
        "mod-": "((100 - DAT_0092a324) * local_8) / 100;" in b_mod,
    }
    ok = counts_ok and names_ok and triad_ok and plan12 and const_ok and all(anchors.values())
    rows = [
        "    alpha tables: %s; MORALE names %s; TRIAD %s; PLANS[12]=%s" % (
            counts, names_ok, triad_ok, fld("PLANS", 12)),
        "    anchors FUN_004fe720/4fe930/502cd0/4febe0/shard_015 shifts: %s" % anchors,
        _line(ok, "G0", "alpha tables + binary anchors: WEAPONS 21 / DEFENSES 10 / MORALE 7 / "
              "REACTORS 4 / TRIAD 3 / PLANS 13; A/D formula anchors, tie rule, psi <<3, "
              "(100+rule) and (100-rule) modifier forms present in the Ghidra export"),
    ]
    return ok, rows


def gate_g1():
    scout = UnitType(weapon=0, armor=0, reactor=1, name="Scout Patrol")
    heavy_att = UnitType(weapon=2, armor=0, reactor=1)     # Particle Impactor strength 4
    armor2 = UnitType(weapon=0, armor=1, reactor=1)        # Synthmetal armor strength 2
    base_a = attack_strength(Unit(scout, 2), Unit(scout, 2))
    base_d = defense_strength(Unit(scout, 2), Unit(scout, 2))
    heavy_a = attack_strength(Unit(heavy_att, 3), Unit(scout, 3))
    heavy_d = defense_strength(Unit(armor2, 3), Unit(heavy_att, 3))
    zero_a = attack_strength(Unit(scout, 0), Unit(scout, 0))
    zero_d = defense_strength(Unit(scout, 0), Unit(scout, 0))
    disp_ok = (odds_display(base_a), odds_display(base_d), odds_display(heavy_a),
               odds_display(heavy_d), odds_display(zero_a)) == (100, 100, 450, 225, 75)
    base_ok = (base_a, base_d) == (256, 256) and (heavy_a, heavy_d) == (1152, 576) \
        and (zero_a, zero_d) == (192, 192)
    alpha_ok = (weapon_signed(scout) == 1 and armor_signed(scout) == 1
                and weapon_signed(UnitType(weapon=12)) == -1
                and armor_signed(UnitType(armor=9)) == -1
                and fld("WEAPONS", 2, 2) == "4" and fld("DEFENSES", 1, 2) == "2")
    worm = UnitType(weapon=12, armor=0, reactor=1)          # Psi Attack
    land = UnitType(weapon=0, armor=0, reactor=1, domain=0)
    sea = UnitType(weapon=0, armor=0, reactor=1, domain=1)
    air = UnitType(weapon=0, armor=0, reactor=1, domain=2)
    psi_att = (weapon_base(worm, land), weapon_base(worm, sea), weapon_base(worm, air)) == (24, 8, 8)
    psid_type = UnitType(weapon=0, armor=9, reactor=1)     # Psi Defense armor
    psi_def = (armor_base(UnitType(weapon=0, armor=9, domain=0)),
               armor_base(UnitType(weapon=0, armor=9, domain=1)),
               armor_base(UnitType(weapon=0, armor=9, domain=2))) == (16, 8, 8)
    psi_str = attack_strength(Unit(worm, 2), Unit(land, 2)) == 768 \
        and defense_strength(Unit(psid_type, 2), Unit(worm, 2)) == 512
    psid_air = UnitType(weapon=0, armor=9, domain=2)
    cross_dom = (defense_strength(Unit(psid_type, 2), Unit(air, 2)) == 512
                 and defense_strength(Unit(psid_air, 2), Unit(land, 2)) == 256)
    art = UnitType(weapon=0, armor=0, reactor=1, plan=12)
    spec_ok = defense_strength(Unit(art, 2), Unit(scout, 2)) == 1 and max_hp(art) == 1 \
        and defense_strength(Unit(UnitType(weapon=0, armor=0, reactor=1, plan=8), 2),
                             Unit(scout, 2)) == 256
    hp = tuple(max_hp(UnitType(weapon=0, armor=0, reactor=r)) for r in (0, 1, 2, 3, 4))
    hp_ok = hp == (10, 10, 20, 30, 30)
    s15 = _shard(SHARD015)
    anch_ok = "(byte)(&DAT_0092ae81)" in s15 and "(&DAT_0092a2dc)" in s15 \
        and "(&DAT_0092a2e8)" in s15
    ok = (disp_ok and base_ok and alpha_ok and psi_att and psi_def and psi_str
          and cross_dom and spec_ok and hp_ok and anch_ok)
    rows = [
        "    baseline W1/A1/m2: A=%d D=%d (display %d/%d hundredths); W4/A2/m3: A=%d D=%d "
        "(%d/%d); m0: A=%d D=%d" % (base_a, base_d, odds_display(base_a), odds_display(base_d),
                                    heavy_a, heavy_d, odds_display(heavy_a), odds_display(heavy_d),
                                    zero_a, zero_d),
        "    psi bases att land/sea/air=%d/%d/%d, def=%d/%d/%d; psi A(m2)=%d D(m2)=%d; "
        "psi-armor domain is the defender's own (land def vs air att=%d, air def vs land att=%d)" % (
            weapon_base(worm, land), weapon_base(worm, sea), weapon_base(worm, air),
            armor_base(UnitType(weapon=0, armor=9, domain=0)),
            armor_base(UnitType(weapon=0, armor=9, domain=1)),
            armor_base(UnitType(weapon=0, armor=9, domain=2)),
            attack_strength(Unit(worm, 2), Unit(land, 2)),
            defense_strength(Unit(psid_type, 2), Unit(worm, 2)),
            defense_strength(Unit(psid_type, 2), Unit(air, 2)),
            defense_strength(Unit(psid_air, 2), Unit(land, 2))),
        "    special plan 0x0c -> D=1 maxHP=1 (%s); reactor clamp raw 0..4 -> maxHP %s" % (
            spec_ok, hp),
        _line(ok, "G1", "strength law: A=32*W*(m+6), D=32*A*(m+6) (8.8 fixed; 256=1.00, "
              "1152/576=4.50/2.25); psi ratios row 17..19 by triad (3:2,1:1,1:1)<<3; "
              "special plan 12 -> D=1 HP=1; maxHP=10*clamp(reactor,1,3)"),
    ]
    return ok, rows


def gate_g2():
    vals = tuple(int(fld("RULES", r)) for r in COMBAT_ROWS)
    psi = tuple((int(fld("RULES", r, 0)), int(fld("RULES", r, 1))) for r in PSI_ROWS)
    vals_ok = vals == EXPECT_RULES and sum(vals) == 810 and psi == EXPECT_PSI
    names_ok = len(COMBAT_ROW_NAMES) == 21 and COMBAT_ROW_NAMES[0] == "intrinsic base defense" \
        and COMBAT_ROW_NAMES[20] == "psi attack bonus per +PLANET" \
        and len(set(COMBAT_ROW_NAMES)) == 21 and PENALTY_ROWS <= set(COMBAT_ROWS) \
        and "penalty" in COMBAT_ROW_NAMES[28 - 21] and "penalty" in COMBAT_ROW_NAMES[36 - 21]
    mod_ok = (apply_mod(256, rule_value(21)) == 320
              and apply_mod(256, rule_value(28), penalty=True) == 128
              and apply_mod(256, rule_value(41)) == 281
              and apply_mod(1001, 25) == 1251
              and apply_mod(apply_mod(256, 25), 50) == 480
              and apply_rules(256, [(21, False)]) == 320
              and apply_rules(256, [(28, True)]) == 128
              and apply_rules(103, [(41, False), (21, False)]) == 141
              and apply_rules(103, [(21, False), (41, False)]) == 140)
    ok = vals_ok and names_ok and mod_ok
    rows = [
        "    RULES[21..41] values %s (sum %d); psi rows 17..19 %s; penalty rows %s" % (
            list(vals), sum(vals), psi, sorted(PENALTY_ROWS)),
        "    mod(256,row21=+25)=%d; mod(256,row28 penalty 50)=%d; mod(256,row41=+10)=%d; "
        "1001+25%%=%d; order-sensitive 103 [(41),(21)]=%d vs [(21),(41)]=%d" % (
            apply_mod(256, 25), apply_mod(256, 50, True), apply_mod(256, 10),
            apply_mod(1001, 25), apply_rules(103, [(41, False), (21, False)]),
            apply_rules(103, [(21, False), (41, False)])),
        _line(ok, "G2", "combat RULES rows 21..41: 21 alpha values == expected list (sum 810), "
              "psi 3:2/1:1/1:1; modifier arithmetic ((100+rule)*x)//100 and "
              "((100-rule)*x)//100 sequential/truncating"),
    ]
    return ok, rows


def gate_g3():
    s12 = _shard(SHARD012)
    body = _fn_body(s12, 0x502cd0)
    anch_ok = ("iVar5 = iVar5 % (int)uVar9;" in body and "iVar6 = iVar6 % (int)uVar9;" in body
               and "if (iVar5 <= iVar6) break;" in body)
    w, t = hit_counts(256, 256)
    w2, t2 = hit_counts(384, 256)
    exact_ok = (w, t) == (32640, 65536) and abs(w / float(t) - 0.498046875) < 1e-12 \
        and (w2, t2) == (65408, 98304) and abs(w2 / float(t2) - 0.6653645833333333) < 1e-9
    sym_ok = True
    for A, D in ((256, 256), (384, 256), (256, 128), (192, 192), (320, 256)):
        wa, ta = hit_counts(A, D)
        wd, td = hit_counts(D, A)
        ties = min(A, D)
        if wa + wd + ties != A * D:
            sym_ok = False
    edge_ok = (hit_prob(1, 256) == 0.0 and hit_prob(0, 256) == 0.0
               and hit_counts(256, 1) == (255, 256)
               and hit_counts(256, 0) == (255, 256)
               and hit_counts(1, 1) == (0, 1))
    mono_ok = (hit_prob(256, 256) < hit_prob(320, 256) < hit_prob(384, 256)
               and hit_prob(384, 256) > hit_prob(384, 320)
               and hit_prob(320, 256) > hit_prob(256, 256))
    ok = anch_ok and exact_ok and sym_ok and edge_ok and mono_ok
    rows = [
        "    binary rA=rand()%%A rD=rand()%%D tie->defender: %s" % anch_ok,
        "    exact P(256,256)=%d/%d=%.9f; P(384,256)=%d/%d=%.9f; symmetry pairs=%s; "
        "A<=1 -> %s, D<=1 -> %s" % (w, t, w / float(t), w2, t2, w2 / float(t2), sym_ok,
                                     hit_counts(1, 256), hit_counts(256, 1)),
        _line(ok, "G3", "hit chance = P(rand()%A > rand()%D): exact discrete values "
              "P(256,256)=0.498046875, P(384,256)=0.665364583; symmetry/tie=1, edges, monotone"),
    ]
    return ok, rows


def gate_g4():
    # normal: attacker hits every round -> 10 hits kill reactor-1 scout
    att, dfn = _scout(2), _scout(2)
    r1 = resolve(att, dfn, SeqRng([1, 0]))
    # defender wins via ties (rA=0, rD=0)
    att2, dfn2 = _scout(2), _scout(2)
    r2 = resolve(att2, dfn2, SeqRng([0, 0]))
    # alternation: attacker hits odd rounds, defender even rounds -> attacker wins round 19
    att3, dfn3 = _scout(2), _scout(2)
    r3 = resolve(att3, dfn3, SeqRng([1, 0, 0, 0]))
    ok1 = (r1["winner"], r1["rounds"], r1["att_hits"], r1["def_hits"], r1["def_damage"],
           r1["att_damage"]) == ("attacker", 10, 10, 0, 10, 0)
    ok2 = (r2["winner"], r2["rounds"], r2["def_hits"], r2["att_damage"], r2["att_hp"]) == \
        ("defender", 10, 10, 10, 0)
    ok3 = (r3["winner"], r3["rounds"], r3["att_hits"], r3["def_hits"], r3["def_damage"],
           r3["att_damage"]) == ("attacker", 19, 10, 9, 10, 9)
    # psi: attacker Mind Worms (psi weapon) vs reactor-2 defender -> 2 HP/hit, 10 hits
    worm = UnitType(weapon=12, armor=0, reactor=1)
    reac2 = UnitType(weapon=0, armor=0, reactor=2)
    pa, pd = Unit(worm, 2), Unit(reac2, 2)
    r4 = resolve(pa, pd, SeqRng([1, 0]))
    r4b = resolve(Unit(worm, 2), Unit(reac2, 2), SeqRng([0, 0]))
    ok4 = (r4["winner"], r4["rounds"], r4["def_damage"], r4["def_hp"]) == ("attacker", 10, 20, 0) \
        and pd.max_hp == 20 and r4b["winner"] == "defender" and r4b["att_damage"] == 10 \
        and hit_damage(Unit(worm, 2), Unit(reac2, 2), True) == 2 \
        and hit_damage(Unit(worm, 2), Unit(reac2, 2), False) == 1
    # reactor 4 psi damage = 4 vs maxHP 30 -> 8 hits (32 damage, hp 0)
    reac4 = UnitType(weapon=0, armor=0, reactor=4)
    r5 = resolve(Unit(worm, 2), Unit(reac4, 2), SeqRng([1, 0]))
    ok5 = max_hp(reac4) == 30 and r5["def_damage"] == 32 and r5["rounds"] == 8 \
        and r5["winner"] == "attacker" and r5["def_hp"] == 0
    # special plan 12: maxHP 1 dies in one hit; D=1
    art = UnitType(weapon=0, armor=0, reactor=1, plan=12)
    ra = resolve(_scout(2), Unit(art, 2), SeqRng([1, 0]))
    ok6 = ra["winner"] == "attacker" and ra["rounds"] == 1 and ra["def_damage"] == 1 \
        and ra["D"] == 1
    # normal hit damage = 1 and winner damage persists < maxHP
    ok7 = hit_damage(att, dfn, True) == 1 and hit_damage(att, dfn, False) == 1 \
        and att3.damage == 9 < att3.max_hp and dfn3.damage == dfn3.max_hp
    ok = all((ok1, ok2, ok3, ok4, ok5, ok6, ok7))
    rows = [
        "    normal: attacker-always-hits %s; ties defender-wins %s; alternation %s" % (
            (r1["winner"], r1["rounds"], r1["def_damage"]), (r2["winner"], r2["att_damage"]),
            (r3["winner"], r3["rounds"], r3["def_damage"], r3["att_damage"])),
        "    psi: reactor-2 defender %s (maxHP %d); reactor-4 maxHP %d dmg %d -> rounds %d; "
        "special plan12 rounds %d D=%d" % (
            (r4["winner"], r4["rounds"], r4["def_damage"]), pd.max_hp, max_hp(reac4),
            r5["def_damage"], r5["rounds"], ra["rounds"], ra["D"]),
        _line(ok, "G4", "HP/damage/death + fight loop: normal hit 1 HP (10 hits), psi hit = "
              "target reactor byte, maxHP=10*clamp(reactor,1,3), plan 12 HP 1, tie -> defender, "
              "winner damage persists, loser at 0 HP"),
    ]
    return ok, rows


def gate_g5():
    s12 = _shard(SHARD012)
    body = _fn_body(s12, 0x502cd0)
    pb = _fn_body(s12, 0x5024a0)
    no_loss = "93329c" not in body and \
        set(re.findall(r"93329[0-9a-e]", body)) == {"93329d"} and body != "" and pb != ""
    anchors = {
        "plan/armor gate": "(&DAT_0098adb2)[iVar1] < 8" in pb
                            and "'\\x01' < (char)(&DAT_0092fd18)" in pb,
        "morale <6 gates": "iVar1 < 6" in pb and "(&DAT_0093329c)[iVar3] < 6" in pb,
        "chance >2": "if (2 < iVar1)" in pb and "_rand();" in pb,
        "increment": "(&DAT_0093329c)[iVar3] = (&DAT_0093329c)[iVar3] + '\\x01';" in pb,
    }
    # model: raw 2 promotes without any RNG roll; raw 3 -> roll 0 promotes, roll 1 does not
    u0 = _scout(2)
    p0 = promote(u0, NoRoll())
    u1a, u1b = _scout(3), _scout(3)
    p1a = promote(u1a, SeqRng([0]))
    p1b = promote(u1b, SeqRng([1]))
    auto_ok = p0 and u0.morale == 3 and p1a and u1a.morale == 4 and (not p1b) and u1b.morale == 3
    # caps at 6; raw 6 never promotes
    u2 = _scout(5)
    p2a = promote(u2, SeqRng([0]))
    p2b = promote(u2, SeqRng([0]))
    cap_ok = p2a and u2.morale == 6 and (not p2b)
    # effective morale >= 6 blocks even when raw < 6; effective <= 2 automatic
    u3 = Unit(UnitType(weapon=0, armor=0, reactor=1), 3, morale_eff=6)
    p3 = promote(u3, NoRoll())
    eff_ok = (not p3) and u3.morale == 3
    # plan >= 8 with armor strength 1 blocked; armor strength 2 (Synthmetal) allowed
    u4 = _scout(2, plan=8, armor=0)
    u5 = _scout(2, plan=8, armor=1)
    p4 = promote(u4, NoRoll())
    p5 = promote(u5, NoRoll())
    plan_ok = (not p4) and p4 is False and p5 and u5.morale == 3
    # resolve never touches morale (no direct loss)
    fa, fd = _scout(2), _scout(2)
    resolve(fa, fd, SeqRng([1, 0]))
    no_direct = fa.morale == 2 and fd.morale == 2
    ok = no_loss and all(anchors.values()) and auto_ok and cap_ok and eff_ok and plan_ok and no_direct
    rows = [
        "    FUN_00502cd0 no 0x93329c store (only 0x93329d): %s; promotion anchors: %s" % (
            no_loss, anchors),
        "    promote: eff<=2 automatic %s; eff>2 roll0->%s roll1->%s; cap 6->%s then %s; "
        "eff6 blocks %s; plan8/armor1->%s armor2->%s; resolve morale unchanged %s" % (
            p0, p1a, p1b, p2a, p2b, not p3, p4, p5, no_direct),
        _line(ok, "G5", "morale: no direct loss in FUN_00502cd0; winner promotion FUN_005024a0 "
              "raw<6/effective<6/(plan<8 or armor>1), <=2 automatic else 50% rand&1==0, +1 cap 6"),
    ]
    return ok, rows


HEAD = ["B52  combat resolution - attack-resolution law (docs/attack-resolution-law.md, P3-ANS)"]
DECLARED = ("DECLARED UNMODELED: modifier trigger truth table (caller passes rows), multi-defender "
            "stack loop, retreat, artillery/bombard/airdrop, AI odds-only path, 0x92ae85 domain "
            "weapon x3/2 + 0x0b probe special, SE effective morale (caller), caller rescaled extra "
            "promotion gate, PRNG distribution/seed of _rand() (model assumes uniform rand()%n with "
            "an injected rng), COMBATWIN/LOSS/SURVIVE messages, no live recorded fight oracle")
GATES = (("G0", gate_g0), ("G1", gate_g1), ("G2", gate_g2),
         ("G3", gate_g3), ("G4", gate_g4), ("G5", gate_g5))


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
        ("PASS B52: %d/%d gates  digest %s" if pass_ok else "FAIL B52: %d/%d gates  digest %s")
        % (n_ok if same else 0, n_all, d1),
        DECLARED,
    ]
    if not os.environ.get("B52_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(os.path.join(EVID, "b52_combat.txt"), "w") as fh:
            fh.write("\n".join(out) + "\n")
    print("\n".join(out))
    return 0 if pass_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

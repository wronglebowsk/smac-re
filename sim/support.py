"""sim.support - B50: unit support + morale from alpha's `#SOCSUPPORT`/`#SOCMORALE`/`#MORALE`.

Pure rules arithmetic, no box, /proc or gdb.  The laws and their sources:

  #SOCSUPPORT  8 rows, rating -4..3.  "Each unit costs N to support" (ratings -4/-3: 2, then 1,
               no free units); "Support N unit(s) free per base" (ratings -2..2: 1,1,2,3,4 free,
               cost 1 beyond); rating 3 "Support 4 units OR up to base size for free"
               (free = max(4, base pop)).  Per base: charge = cost * max(0, garrison - free).
               Support is charged in MINERALS from the unit's HOME base (M318 census filters on
               home base unit+0x2e; recorded idle rounds keep faction ENERGY flat while garrisons
               grow: m45f nmine 1->6, energy 19 x10).
  #SOCMORALE   9 rows, rating -4..4 -> a morale-level modifier (and optional defense modifier):
               -3,-2,-1,-1,0,+1,+1,+2,+3; ratings 2/3 carry +2/+3 on defense.
  #MORALE      7 unit morale levels, human + alien names (Very Green .. Elite).
  #UNITS       14 unit rows (row 0 is the count 14); runtime unit TYPE id = 0-based row index.
               Recorded live `base+0x50 = 2` is unit type 2 "Scout Patrol" (evidence/m52b_watch.log:388,
               named-archive-m32-m84e.md:312).
  #RULES       59 rows: the only row naming "support" is row 10 "Minimum base size to support
               specialists" - the per-unit support law lives in #SOCSUPPORT, not in #RULES.

PARITY ORACLE: evidence/m44d_idle.json (12 idle rounds, our faction 3: 0 bases, energy flat 15),
evidence/m45c_idle.json (6 rounds 2315..2320, 1 base; end 2320 = energy 19),
evidence/m45f_idle.json (10 rounds 2320..2329, 1 base pop 4, nmine 1->6, energy flat 19),
evidence/m46e_econ.json (post-founding 1 base pop 4, nmine 6, energy 19 on both rounds).
DECLARED UNMODELED: the disband path when minerals cannot pay (recorded qualitatively m56/m78);
per-faction SE rating at a given round (passed in - recorded rounds use rating 0); promotions and
other morale bonuses (default base level 1 = "Green" INFERRED from HUD text); defense-bonus
arithmetic; government/trait modifiers; energy-ledger integration.

`python3 -u -m sim.support` prints `PASS B50: 7/7 gates  digest <hex>` and writes
evidence/b50_support.txt.
"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALPHA_JSON = os.path.join(ROOT, "data", "alpha.json")
EVID = os.path.join(ROOT, "evidence")
DOCS_UNIT_ID = os.path.join(ROOT, "docs", "named-archive-m32-m84e.md")

SHA_ALPHA = "bac04f33eb692085"
SHA_M44D = "e40b4ae8fd91ffe4"
SHA_M45C = "1c94e7032bf46c09"
SHA_M45F = "4386831939eb6a8e"
SHA_M46E = "70eac02b86a0df23"
SHA_M52B = "28e2646f9f7ed735"

N_LEVELS = 7
DEFAULT_BASE_LEVEL = 1          # "Green": recorded HUD text (named-archive-m32-m84e.md:252/254)
OWN = 3                          # the recorded human faction index

LINES, OK, FAIL = [], [], []


def sha16(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


def load_doc(path=ALPHA_JSON):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def parse_socsupport(doc):
    """Rating-keyed #SOCSUPPORT policy rows parsed from the table text alone."""
    out = []
    for row in doc["SOCSUPPORT"]:
        rating = int(row["fields"][0])
        text = row["fields"][1]
        low = text.lower()
        m = re.search(r"support (\d+)\s+units?", low)
        if "each unit costs" in low:
            cost = int(re.search(r"each unit costs (\d+) to support", low).group(1))
            free, up = 0, False
        elif m is not None:
            free = int(m.group(1))
            cost, up = 1, ("up to base size" in low)
        else:
            raise ValueError("#SOCSUPPORT row %r matches no law" % text)
        out.append({"rating": rating, "free": free, "cost": cost, "up_to_base": up})
    return out


def parse_socmorale(doc):
    out = []
    for row in doc["SOCMORALE"]:
        rating = int(row["fields"][0])
        text = row["fields"][1]
        low = text.lower()
        m = re.search(r"([+-]\d+)\s*morale", low)
        if m:
            mod = int(m.group(1))
        elif "normal morale" in low:
            mod = 0
        else:
            raise ValueError("#SOCMORALE row %r matches no modifier" % text)
        d = re.search(r"\(([+-]\d+) on defense\)", low)
        out.append({"rating": rating, "mod": mod, "def_mod": int(d.group(1)) if d else 0})
    return out


def parse_morale(doc):
    return [{"level": i, "name": r["fields"][0], "alien": r["fields"][1]}
            for i, r in enumerate(doc["MORALE"])]


def parse_units(doc):
    """Runtime unit type id = 0-based row index after the count row."""
    rows = doc["UNITS"][1:]
    return [{"id": i, "name": r["fields"][0], "cost_field": int(r["fields"][4])}
            for i, r in enumerate(rows)]


def rules_support_rows(doc):
    """#RULES rows whose human name mentions support (the negative the rung gates)."""
    return [(i, r["names"][0]) for i, r in enumerate(doc["RULES"])
            if r.get("names") and "support" in r["names"][0].lower()]


def policy_for(policies, rating):
    for p in policies:
        if p["rating"] == rating:
            return p
    raise ValueError("SUPPORT rating %r outside -4..3" % (rating,))


def free_for(policy, pop):
    return max(policy["free"], pop) if policy["up_to_base"] else policy["free"]


def base_charge(policy, garrison, pop):
    """Minerals a base pays this round: cost per unit over the free allowance."""
    return policy["cost"] * max(0, garrison - free_for(policy, pop))


def faction_support(policies, rating, bases, units):
    """Per-base support charge for one faction; bases = [{i, pop...}], units = [{home...}]."""
    pol = policy_for(policies, rating)
    counts = {b["i"]: 0 for b in bases}
    for u in units:
        if u.get("home") in counts:
            counts[u["home"]] += 1
    per = {}
    for b in bases:
        per[b["i"]] = base_charge(pol, counts[b["i"]], b.get("pop", 0))
    return per


def morale_for(table, rating, base_level=DEFAULT_BASE_LEVEL, bonus=0):
    se = next(x for x in table["socmorale"] if x["rating"] == rating)
    lvl = max(0, min(len(table["levels"]) - 1, base_level + bonus + se["mod"]))
    lv = table["levels"][lvl]
    return {"level": lvl, "name": lv["name"], "alien": lv["alien"],
            "def_mod": se["def_mod"], "mod": se["mod"]}


def round_upkeep(table, rating, bases, units, facility_energy_upkeep=0):
    """One faction's per-round upkeep: energy stays facility upkeep, minerals debit support."""
    per = faction_support(table["socsupport"], rating, bases, units)
    total = sum(per.values())
    return {"support_by_base": per, "support_minerals": total,
            "energy_upkeep": facility_energy_upkeep, "energy_delta": -facility_energy_upkeep,
            "mineral_delta": -total}


def tables(doc):
    return {"socsupport": parse_socsupport(doc), "socmorale": parse_socmorale(doc),
            "levels": parse_morale(doc), "units": parse_units(doc)}


def gate(gid, ok, msg):
    line = "%s %s %s" % ("ok  " if ok else "BAD ", gid, msg)
    LINES.append(line)
    (OK if ok else FAIL).append(gid)


def run_gate(gid, fn):
    try:
        gate(gid, True, fn())
    except Exception as e:
        gate(gid, False, "assert: %s" % e)


# --- gates ---
def g0():
    a = sha16(ALPHA_JSON)
    pins = (a, sha16(os.path.join(EVID, "m44d_idle.json")),
            sha16(os.path.join(EVID, "m45c_idle.json")), sha16(os.path.join(EVID, "m45f_idle.json")),
            sha16(os.path.join(EVID, "m46e_econ.json")), sha16(os.path.join(EVID, "m52b_watch.log")))
    want = (SHA_ALPHA, SHA_M44D, SHA_M45C, SHA_M45F, SHA_M46E, SHA_M52B)
    assert pins == want, "pins %s != %s" % (pins, want)
    t1 = tables(load_doc())
    t2 = tables(load_doc())
    d1 = hashlib.sha256(json.dumps(t1, sort_keys=True).encode()).hexdigest()[:16]
    d2 = hashlib.sha256(json.dumps(t2, sort_keys=True).encode()).hexdigest()[:16]
    assert d1 == d2, "second decode digest %s != %s" % (d1, d2)
    return "sha alpha %s idioms %s/%s/%s/%s/%s; two decodes digest %s" % (
        a, pins[1], pins[2], pins[3], pins[4], pins[5], d1)


def g1():
    doc = load_doc()
    p = parse_socsupport(doc)
    assert len(p) == 8, "socsupport rows %d" % len(p)
    assert [x["rating"] for x in p] == list(range(-4, 4)), "ratings"
    got = [(x["rating"], x["free"], x["cost"], x["up_to_base"]) for x in p]
    want = [(-4, 0, 2, False), (-3, 0, 1, False), (-2, 1, 1, False), (-1, 1, 1, False),
            (0, 2, 1, False), (1, 3, 1, False), (2, 4, 1, False), (3, 4, 1, True)]
    assert got == want, "socsupport law %s" % got
    rs = rules_support_rows(doc)
    assert rs == [(10, "Minimum base size to support specialists")], "rules support rows %s" % rs
    return "8 rows -4..3 free/cost %s; #RULES support rows exactly %s" % (
        [(g[0], g[1], g[2]) for g in got], rs)


def g2():
    doc = load_doc()
    se = parse_socmorale(doc)
    assert [x["rating"] for x in se] == list(range(-4, 5)), "socmorale ratings"
    assert [x["mod"] for x in se] == [-3, -2, -1, -1, 0, 1, 1, 2, 3], "mods %s" % [x["mod"] for x in se]
    assert [x["def_mod"] for x in se] == [0, 0, 0, 0, 0, 0, 2, 3, 0], "def mods"
    lv = parse_morale(doc)
    assert len(lv) == N_LEVELS and [x["name"] for x in lv] == [
        "Very Green", "Green", "Disciplined", "Hardened", "Veteran", "Commando", "Elite"], "levels"
    assert lv[0]["alien"] == "Hatchling" and lv[6]["alien"] == "Demon Boil", "alien names"
    return "9 rows -4..4 mods %s def %s; 7 #MORALE levels %s" % (
        [x["mod"] for x in se], [x["def_mod"] for x in se], [x["name"] for x in lv])


def g3():
    doc = load_doc()
    assert doc["UNITS"][0]["fields"] == ["14"], "count row"
    us = parse_units(doc)
    assert len(us) == 14, "unit rows %d" % len(us)
    assert us[0]["name"] == "Colony Pod" and us[2]["name"] == "Scout Patrol", "unit names"
    log = open(os.path.join(EVID, "m52b_watch.log"), encoding="utf-8", errors="replace").read()
    qline = [i + 1 for i, ln in enumerate(log.splitlines())
             if "EDI_QGATE 75" in ln and "q50=2" in ln]
    assert qline == [388], "recorded q50=2 line %s != 388" % qline
    docline = open(DOCS_UNIT_ID, encoding="utf-8").read()
    dlines = [i + 1 for i, ln in enumerate(docline.splitlines())
              if 'live 2 = unit type 2 "' in ln]
    assert len(dlines) == 1, "recorded live type-2 line %s" % dlines
    m2 = re.search(r'live 2 = unit type 2 "([^"]+)"', docline)
    assert m2, "recorded live type-2 name not found"
    assert us[2]["name"] == m2.group(1), "id 2 name %r != recorded %r" % (us[2]["name"], m2.group(1))
    return "14 unit rows; recorded q50=2 at m52b_watch.log:%d (measured) -> id 2 = %r == recorded %r at named-archive-m32-m84e.md:%d (measured)" % (
        qline[0], us[2]["name"], m2.group(1), dlines[0])


def g4():
    t = tables(load_doc())
    p = t["socsupport"]
    cases = [(-4, 3, 4, 6), (-3, 3, 4, 3), (-2, 2, 4, 1), (-1, 2, 4, 1), (0, 2, 4, 0), (0, 3, 4, 1),
             (1, 5, 4, 2), (2, 4, 4, 0), (2, 6, 4, 2)]
    for rating, g, pop, want in cases:
        got = base_charge(policy_for(p, rating), g, pop)
        assert got == want, "rating %d garrison %d pop %d -> %d != %d" % (rating, g, pop, got, want)
    # rating 3: 4 units OR up to base size
    assert base_charge(policy_for(p, 3), 4, 3) == 0, "rating 3 pop3 g4"
    assert base_charge(policy_for(p, 3), 5, 3) == 1, "rating 3 pop3 g5"
    assert base_charge(policy_for(p, 3), 6, 6) == 0, "rating 3 pop6 g6"
    assert base_charge(policy_for(p, 3), 7, 6) == 1, "rating 3 pop6 g7"
    m0 = morale_for(t, 0)
    assert m0["name"] == "Green" and m0["level"] == 1 and m0["def_mod"] == 0, "morale r0 %s" % m0
    assert morale_for(t, 4)["name"] == "Veteran", "morale r4"
    assert morale_for(t, -4)["name"] == "Very Green", "morale -4 clamp"
    assert morale_for(t, 4, base_level=6)["name"] == "Elite", "morale clamp hi"
    assert morale_for(t, 2)["def_mod"] == 2 and morale_for(t, 3)["def_mod"] == 3, "def mods"
    p3 = policy_for(p, 3)
    assert free_for(p3, 2) == 4 and free_for(p3, 6) == 6, "free_for base-size"
    per = faction_support(p, 3, [{"i": 1, "pop": 2}, {"i": 2, "pop": 6}],
                          [{"home": 1}] * 5 + [{"home": 2}] * 1 + [{"home": 99}])
    assert per == {1: 1, 2: 0}, "faction_support home split %s" % per
    return "sweep %d charges ok; rating3 base-size + home split {1:1,2:0} ok; morale r0 Green, mods clamp 0..6" % len(cases)


def _charge_round(pol, bases, pop, nmine):
    return base_charge(pol, nmine, pop) if bases > 0 else 0


def g5():
    t = tables(load_doc())
    pol = policy_for(t["socsupport"], 0)
    d44 = json.load(open(os.path.join(EVID, "m44d_idle.json")))
    d45f = json.load(open(os.path.join(EVID, "m45f_idle.json")))
    r44 = d44["rounds"]
    assert len(r44) == 12 and all(r.get("owners", {}).get(str(OWN), {}).get("bases", 0) == 0
                                  for r in r44), "m44d bases"
    assert all(r["energy"][str(OWN)] == 15 for r in r44), "m44d energy"
    c44 = [_charge_round(pol, 0, 0, r.get("nmine", 0)) for r in r44]
    assert sum(c44) == 0, "m44d charge %d" % sum(c44)
    r45 = d45f["rounds"]
    assert len(r45) == 10, "m45f rounds"
    en = [r["energy"][str(OWN)] for r in r45]
    assert en == [19] * 10, "m45f energy %s" % en
    charges = []
    for r in r45:
        o = r.get("owners", {}).get(str(OWN), {})
        assert o.get("bases", 0) == 1, "m45f base count"
        charges.append(_charge_round(pol, 1, o.get("pop", 0), r.get("nmine", 0)))
    assert sum(charges) > 0, "m45f support charge never applied: %s" % charges
    # modelled energy: support is minerals, so the energy transition is 0 on all 9 intervals
    modeled = [en[0]]
    for i in range(9):
        r = r45[i]
        o = r.get("owners", {}).get(str(OWN), {})
        up = round_upkeep(t, 0, [{"i": 0, "pop": o.get("pop", 0)}],
                          [{"home": 0}] * r.get("nmine", 0))
        modeled.append(modeled[-1] + up["energy_delta"])
    assert modeled == en, "modeled energy %s != recorded %s" % (modeled, en)
    d45c = json.load(open(os.path.join(EVID, "m45c_idle.json")))
    last = d45c["rounds"][-1]
    assert last["energy"][str(OWN)] == 19 and last["owners"][str(OWN)]["bases"] == 1, "m45c end"
    assert r45[0]["year"] == last["year"] == 2320, "m45c->m45f continuity"
    return "m44d 12 rounds 0 bases model charge 0 recorded energy 15; m45f 10 rounds model charge sum %d minerals (garrison = recorded nmine, all at the single base ASSUMED), recorded energy %s -> %s" % (
        sum(charges), en[0], en[-1])


def g6():
    t = tables(load_doc())
    pol = policy_for(t["socsupport"], 0)
    d = json.load(open(os.path.join(EVID, "m46e_econ.json")))
    rows, es, ups = [], [], []
    for r in d["rounds"]:
        ours = [b for b in r["bases"] if b["owner"] == OWN]
        assert len(ours) == 1, "m46e our bases %d" % len(ours)
        pop, nmine = ours[0]["pop"], r["nmine"]
        up = round_upkeep(t, 0, [{"i": ours[0]["idx"], "pop": pop}],
                          [{"home": ours[0]["idx"]}] * nmine)
        assert up["support_minerals"] == base_charge(pol, nmine, pop) == 4, "m46e support %s" % up
        assert up["energy_delta"] == 0 and up["mineral_delta"] == -4, "m46e deltas"
        rec_e = r["fac"][str(OWN)][0]
        es.append(rec_e)
        ups.append(up)
        rows.append((r["year"], nmine, pop, up["support_minerals"], rec_e))
    assert es == [19, 19], "m46e recorded energy %s" % es
    assert es[0] + ups[0]["energy_delta"] == es[1], "m46e modeled %d != recorded %d" % (
        es[0] + ups[0]["energy_delta"], es[1])
    bases = [{"i": 10, "pop": 4}, {"i": 11, "pop": 3}]
    units = [{"home": 10}] * 5 + [{"home": 11}] * 1
    up = round_upkeep(t, 2, bases, units, facility_energy_upkeep=3)
    assert up["support_by_base"] == {10: 1, 11: 0} and up["support_minerals"] == 1, "split %s" % up
    assert up["energy_delta"] == -3 and up["mineral_delta"] == -1, "comp energy %s" % up
    return "m46e 2 rounds recorded energy %s, modeled %d + energy_delta 0 == recorded %d; model support_minerals 4 (garrison=recorded nmine); split (rating2 free4) bases {10:1,11:0} energy_delta -3 mineral -1" % (
        es, es[0], es[1])


def main():
    for gid, fn in (("G0", g0), ("G1", g1), ("G2", g2), ("G3", g3), ("G4", g4), ("G5", g5), ("G6", g6)):
        run_gate(gid, fn)
    dig = hashlib.sha256("\n".join(LINES).encode()).hexdigest()[:16]
    out = os.path.join(EVID, "b50_support.txt")
    prev = None
    if os.path.exists(out):
        for line in open(out):
            if line.startswith("DIGEST "):
                prev = line.split()[1]
                break
    body = list(LINES) + ["DIGEST %s" % dig]
    if prev:
        body.append("PREVIOUS DIGEST %s" % prev)
    ok = not FAIL
    body.append("%s B50: %d/%d gates  digest %s" % ("PASS" if ok else "FAIL", len(OK), len(OK) + len(FAIL), dig))
    txt = "\n".join(body) + "\n"
    if not os.environ.get("B50_NOEVID"):
        open(out, "w").write(txt)
    sys.stdout.write(txt)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

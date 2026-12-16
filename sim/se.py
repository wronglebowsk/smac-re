"""sim.se - B56: faction SE settings in the turn loop (BUILD_SPINE.md B56).

The `#SOCIO` 4x4x11 grid (B38, sim/socio.py) applied to a faction's SE state and
consumed by the turn-loop terms:

  * SE state lives in the save's per-faction block (BLOCK_A_OFF + f*8380, the
    runtime block A base 0x94d430): the 4 category choice indices at +0x228
    (runtime 0x94d658), the 11 rebuilt effect ratings at +0x24c (0x94d67c), and
    the D-accrual 11 dwords at +0x2d0 (0x94d700).  M100/M102: FUN_005a15a0
    rebuilds block A from zero every round as 4 category row adds + D.
  * economy term: alpha `#SOCECONOMY` rules-text rows (rating -> energy each
    base / at HQ base / each square), parsed from data/alpha.json.
  * growth term: B49's growth_factor(growth_se=...) and threshold(pop, factor).
  * support/morale terms: B50's #SOCSUPPORT charge and #SOCMORALE morale.

`python3 -u -m sim.se` prints PASS B56 and writes evidence/b56_se.txt.
No box, no /proc, no gdb.
"""
import glob
import hashlib
import json
import os
import re
import struct
import sys

from . import growth as sogrow
from . import save as sosave
from . import socio as sosocio
from . import support as sosup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALPHA_JSON = os.path.join(ROOT, "data", "alpha.json")
EVID = os.path.join(ROOT, "evidence")
SAVE_DIR = os.path.join(ROOT, "programs", "saves")
OUT = os.path.join(EVID, "b56_se.txt")
B38_EVID = os.path.join(EVID, "b38_socio.txt")

BLOCK_A_OFF = sosave.BLOCK_A_OFF        # 812
BLK_STRIDE = sosave.BLOCK_A_REC         # 8380 = 0x20bc
CHOICES_REL = 0x228                     # runtime 0x94d658 (M388 G3)
RATINGS_REL = 0x24C                     # runtime 0x94d67c (M100)
D_REL = 0x2D0                           # runtime 0x94d700 (M103/M104)
NWORDS = 11

KW = ("ECONOMY", "EFFIC", "SUPPORT", "TALENT", "MORALE", "POLICE",
      "GROWTH", "PLANET", "PROBE", "INDUSTRY", "RESEARCH")
IDX = {k: i for i, k in enumerate(KW)}
GRID_DIGEST = "e0bb2deb53ecb96c"
SHA_ALPHA = "955d147a67031da6"
SHA_B38 = "ddfe785955617396"
SHA_SAVE = "74d0f44ab9b9290b"
SAVE_DIGEST = "68fd5fcc19aa09ee"
BASE_HEADLESS = "fd60b343c0aa82c2"
B38_SETTINGS = (1, 2, 1, 3)
B38_TOTALS = (0, -4, 1, 0, 4, 4, 2, 0, 2, -1, 0)
B38_LINE = 50

OK, FAIL, LINES = [], [], []


def sha16(data):
    if isinstance(data, str) and os.path.exists(data):
        data = open(data, "rb").read()
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha1(data).hexdigest()[:16]


def sha256_16(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


# ------------------------------------------------------------ the SE state
def read_se(sv, f):
    """(choices 4, stored ratings 11, D 11) from the save's faction block f."""
    base = BLOCK_A_OFF + BLK_STRIDE * f
    d = sv.data
    if base + D_REL + 44 > len(d):
        raise ValueError("save too short for faction %d at %d" % (f, base))
    return (struct.unpack_from("<4i", d, base + CHOICES_REL),
            struct.unpack_from("<11i", d, base + RATINGS_REL),
            struct.unpack_from("<11i", d, base + D_REL))


def save_files():
    out = sorted(glob.glob(os.path.join(SAVE_DIR, "*.SAV")))
    out += sorted(glob.glob(os.path.join(SAVE_DIR, "auto", "*.SAV")))
    return out


def effects(soc, choices, d=(0,) * NWORDS):
    """The 11 keyword totals: the B38 matrix over the four settings + the D add."""
    return tuple(a + b for a, b in zip(soc.apply(choices), d))


def scan_saves(soc, paths=None):
    rows, bad = [], []
    for p in (paths or save_files()):
        sv = sosave.parse(p)
        for f in range(8):
            ch, rat, dd = read_se(sv, f)
            pred = effects(soc, ch, dd)
            rows.append((os.path.basename(p), f, ch, dd, rat))
            if tuple(rat) != pred:
                bad.append((os.path.basename(p), f, rat, pred))
    return rows, bad


def rows_digest(rows):
    lines = ["%s|%d|%s|%s|%s" % (r[0], r[1], ",".join(map(str, r[2])),
                                 ",".join(map(str, r[3])), ",".join(map(str, r[4])))
             for r in rows]
    return sha16("\n".join(lines))


# ------------------------------------------------------------ term models
ECON_RE = re.compile(r"([+-]?\d+)\s+energy\s*(each base|at(?: the)? hq base|each square|each sq|/sq)")


def parse_soceconomy(doc):
    out = []
    for row in doc["SOCECONOMY"]:
        rating = int(row["fields"][0])
        text = row["fields"][1]
        low = text.lower()
        if "standard" in low:
            out.append({"rating": rating, "amount": 0, "unit": "none"})
            continue
        m = ECON_RE.search(low)
        if m is None:
            raise ValueError("#SOCECONOMY row %r matches no energy law" % text)
        if "each base" in m.group(2):
            unit = "base"
        elif "hq" in m.group(2):
            unit = "hq"
        else:
            unit = "square"
        out.append({"rating": rating, "amount": int(m.group(1)), "unit": unit})
    return out


def clamp_rating(ratings, rating):
    """Table-bound clamp: a rating outside the rules table's own rows snaps in."""
    return max(min(ratings), min(max(ratings), rating))


def economy_term(doc, economy_rating, n_bases, n_hq=1, n_squares=0):
    rows = parse_soceconomy(doc)
    r = clamp_rating([x["rating"] for x in rows], economy_rating)
    row = next(x for x in rows if x["rating"] == r)
    mult = {"base": n_bases, "hq": n_hq, "square": n_squares, "none": 0}[row["unit"]]
    return {"rating": r, "amount": row["amount"], "unit": row["unit"],
            "bases": n_bases, "hq": n_hq, "squares": n_squares,
            "energy_delta": row["amount"] * mult}


def growth_term(totals, pop, human=True, f30_byte0=0, facility_bonus=False):
    g = totals[IDX["GROWTH"]]
    fac = sogrow.growth_factor(growth_se=g, f30_byte0=f30_byte0,
                               facility_bonus=facility_bonus, human=human)
    return {"rating": g, "factor": fac, "threshold": sogrow.threshold(pop, fac)}


def support_term(doc, totals, bases, units):
    t = sosup.tables(doc)
    r = clamp_rating([x["rating"] for x in t["socsupport"]], totals[IDX["SUPPORT"]])
    per = sosup.faction_support(t["socsupport"], r, bases, units)
    up = sosup.round_upkeep(t, r, bases, units)
    return {"rating": r, "per_base": per, "minerals": up["support_minerals"],
            "energy_delta": up["energy_delta"]}


def morale_term(doc, totals, base_level=sosup.DEFAULT_BASE_LEVEL):
    t = sosup.tables(doc)
    r = clamp_rating([x["rating"] for x in t["socmorale"]], totals[IDX["MORALE"]])
    return {"rating": r, "result": sosup.morale_for(t, r, base_level=base_level)}


def faction_terms(doc, soc, sv, f, bases=(), units=(), pop=1, n_squares=0):
    """One faction's SE state reduced to the turn-loop terms."""
    ch, rat, dd = read_se(sv, f)
    tot = effects(soc, ch, dd)
    mine = [b for b in bases if b.get("owner") == f]
    return {"faction": f, "choices": ch, "d": dd, "stored_ratings": rat,
            "effects": tot,
            "economy": economy_term(doc, tot[IDX["ECONOMY"]],
                                    len(mine) or 1, n_squares=n_squares),
            "growth": growth_term(tot, pop, human=(f == sv.own_player)),
            "support": support_term(doc, tot, list(bases), list(units)),
            "morale": morale_term(doc, tot)}


def save_se_state(soc, sv):
    """Per-faction SE state read from the save + the one economy term the turn loop applies."""
    out = {}
    for f in range(8):
        ch, rat, dd = read_se(sv, f)
        out[f] = {"choices": ch, "d": dd, "stored_ratings": rat,
                  "effects": effects(soc, ch, dd)}
    return out


def apply_round(doc, eff, bases, units, boxes, human=False):
    """One faction's SE terms for a turn-loop round (pure: caller applies the state deltas).

    bases = [{i, pop, facilities, cc}], units = [{home}], boxes = {base i: nutrient box}.
    Returns (growth_rows, support {"rating","per_base","minerals"}, morale result dict).
    The growth step is B49's FUN_004ee410; support is B50's #SOCSUPPORT charge;
    morale is B50's #SOCMORALE lookup.  Caller order (declared): economy -> support ->
    growth, storage floor 0 on the mineral debit (UNMODELED clamp).
    """
    grow = []
    for b in bases:
        term = growth_term(eff, b["pop"], human=human)
        box = boxes.get(b["i"], 0)
        kind, pop2, box2 = sogrow.step(b["pop"], box, b.get("cc", 0), term["factor"],
                                       b.get("facilities", ()))
        grow.append({"base": b["i"], "rating": term["rating"], "factor": term["factor"],
                     "threshold": term["threshold"], "box_before": box,
                     "cc": b.get("cc", 0), "kind": kind, "pop_before": b["pop"],
                     "pop_after": pop2, "box_after": box2})
    sup = support_term(doc, eff, [{"i": b["i"], "pop": b["pop"]} for b in bases], units)
    mor = morale_term(doc, eff)
    return grow, sup, mor


# ---------------------------------------------------------------- gates
def say(tag, text):
    LINES.append("%-4s %s" % (tag, text))


def gate(gid, ok, text):
    LINES.append("%s %s %s" % ("ok  " if ok else "BAD ", gid, text))
    (OK if ok else FAIL).append(gid)


def parse_b38_totals(path=B38_EVID, line=B38_LINE):
    rows = open(path, encoding="utf-8").read().splitlines()
    txt = rows[line - 1].strip()
    m = re.search(r"\[(.*)\]", txt)
    if m is None:
        raise ValueError("B38 line %d has no totals bracket: %r" % (line, txt))
    out = {}
    for item in [s.strip() for s in m.group(1).split(",")]:
        mm = re.match(r"^([A-Z]+)([+-]\d+)$", item)
        if mm is None:
            raise ValueError("B38 totals item %r" % item)
        out[mm.group(1)] = int(mm.group(2))
    return tuple(out[k] for k in KW), txt


def g0():
    soc = sosocio.Socio()
    a = sha16(open(ALPHA_JSON, "rb").read())
    b38 = sha256_16(B38_EVID)
    save = sha256_16(os.path.join(SAVE_DIR, "m54b_clean.SAV"))
    say("G0", "alpha.json sha1                                     %s" % a)
    say("G0", "b38_socio.txt sha256                                %s" % b38)
    say("G0", "m54b_clean.SAV sha256                               %s" % save)
    say("G0", "grid digest / keywords / categories                 %s / %d / %d"
        % (soc.digest(), len(soc.keywords), len(soc.categories)))
    say("G0", "offsets block %d stride %d choices +0x%x ratings +0x%x D +0x%x"
        % (BLOCK_A_OFF, BLK_STRIDE, CHOICES_REL, RATINGS_REL, D_REL))
    ok = (a == SHA_ALPHA and b38 == SHA_B38 and save == SHA_SAVE
          and soc.digest() == GRID_DIGEST and tuple(soc.keywords) == KW
          and tuple(soc.categories) == ("Politics", "Economics", "Values", "Future Society")
          and (CHOICES_REL, RATINGS_REL, D_REL) == (0x228, 0x24C, 0x2D0))
    return ok, "pins hold: alpha %s, B38 evidence %s, save %s, grid %s 11 keywords 4 categories" % (
        a, b38, save, soc.digest())


def g1():
    soc = sosocio.Socio()
    got = effects(soc, B38_SETTINGS)
    ref = soc.reference_apply(B38_SETTINGS)
    ev_tot, ev_txt = parse_b38_totals()
    names = [soc.rows[r][c].name for r, c in enumerate(B38_SETTINGS)]
    say("G1", "settings                                            %s" % " / ".join(names))
    say("G1", "totals from sim.se.effects                         [%s]"
        % ", ".join("%s%+d" % (k, v) for k, v in zip(KW, got)))
    say("G1", "totals parsed from evidence/b38_socio.txt:%d        [%s]"
        % (B38_LINE, ", ".join("%s%+d" % (k, v) for k, v in zip(KW, ev_tot))))
    say("G1", "dict reference equal / B38 totals equal             %s / %s"
        % (got == ref, ev_tot == got))
    ok = (got == B38_TOTALS and ev_tot == B38_TOTALS and ref == got
          and soc.digest() == GRID_DIGEST)
    return ok, "B38 field-for-field: settings (1,2,1,3) -> %s == evidence line %d; digest %s" % (
        list(got), B38_LINE, soc.digest())


def g2():
    soc = sosocio.Socio()
    paths = save_files()
    rows, bad = scan_saves(soc, paths)
    dg = rows_digest(rows)
    nz_ch = sum(1 for r in rows if any(r[2]))
    nz_d = sum(1 for r in rows if any(r[3]))
    say("G2", "saves scanned                                       %d" % len(paths))
    say("G2", "faction rows (8 per save)                          %d" % len(rows))
    say("G2", "rows where ratings == Socio.apply(choices) + D     %d / %d"
        % (len(rows) - len(bad), len(rows)))
    say("G2", "rows with nonzero choices / nonzero D              %d / %d" % (nz_ch, nz_d))
    say("G2", "rows digest (sha1:16)                              %s" % dg)
    for b in bad[:3]:
        say("G2", "BAD row %s fac %d stored %s pred %s" % b)
    ok = (len(paths) == 17 and len(rows) == 136 and not bad and dg == SAVE_DIGEST
          and nz_ch > 0 and nz_d > 0)
    return ok, "the M100/M102 rebuild law holds on %d/%d faction rows across %d saves, digest %s" % (
        len(rows) - len(bad), len(rows), len(paths), dg)


def g3():
    doc = json.load(open(ALPHA_JSON, encoding="utf-8"))
    rows = parse_soceconomy(doc)
    spec = [(r["rating"], r["amount"], r["unit"]) for r in rows]
    want = [(-3, -2, "base"), (-2, -1, "base"), (-1, -1, "hq"), (0, 0, "none"),
            (1, 1, "base"), (2, 1, "square"), (3, 1, "square"), (4, 1, "square"),
            (5, 1, "square")]
    b38 = economy_term(doc, B38_TOTALS[IDX["ECONOMY"]], 3, n_hq=1, n_squares=10)
    wealth = effects(sosocio.Socio(), (0, 0, 3, 0))
    wt = economy_term(doc, wealth[IDX["ECONOMY"]], 3, n_hq=1, n_squares=0)
    neg = economy_term(doc, -3, 3, n_hq=1, n_squares=10)
    plus = economy_term(doc, 2, 3, n_hq=1, n_squares=10)
    hq = economy_term(doc, -1, 3, n_hq=1, n_squares=10)
    clamp_hi = economy_term(doc, 9, 3, n_hq=1, n_squares=10)
    clamp_lo = economy_term(doc, -9, 3, n_hq=1, n_squares=10)
    say("G3", "#SOCECONOMY rows parsed (rating,amount,unit)        %s" % spec)
    say("G3", "B38 totals ECONOMY=%+d -> delta                    %+d"
        % (B38_TOTALS[IDX["ECONOMY"]], b38["energy_delta"]))
    say("G3", "Wealth (0,0,3,0) ECONOMY=%+d, 3 bases -> delta     %+d"
        % (wealth[IDX["ECONOMY"]], wt["energy_delta"]))
    say("G3", "-3 / -1(hq) / +2(10 sq) deltas                     %+d / %+d / %+d"
        % (neg["energy_delta"], hq["energy_delta"], plus["energy_delta"]))
    say("G3", "clamp +9 == +5, -9 == -3                           %s / %s"
        % (clamp_hi["energy_delta"] == 10, clamp_lo["energy_delta"] == -6))
    from . import economy as soecon
    bases = [{"i": 0, "owner": 1, "gross": 10, "facilities": []}]
    tbl = [0] * 40
    fr = soecon.faction_round(1, bases, tbl)
    e0 = soecon.apply_round(0, fr["net"])
    e1 = soecon.apply_round(0, fr["net"] + wt["energy_delta"])
    say("G3", "turn-loop economy: net %d -> %d, energy %d -> %d"
        % (fr["net"], fr["net"] + wt["energy_delta"], e0, e1))
    ok = (spec == want and b38["energy_delta"] == 0 and wt["energy_delta"] == 3
          and neg["energy_delta"] == -6 and hq["energy_delta"] == -1
          and plus["energy_delta"] == 10 and clamp_hi["energy_delta"] == 10
          and clamp_lo["energy_delta"] == -6 and e1 == e0 + 3)
    return ok, "economy term: 9 #SOCECONOMY rows parsed; B38 totals delta 0; Wealth +1/base moves the round net +3"


def g4():
    soc = sosocio.Socio()
    tot = effects(soc, B38_SETTINGS)
    b0 = growth_term((0,) * 11, 1, human=True)
    b1 = growth_term(tot, 1, human=True)
    sb = sogrow.step(1, 18, 4, b0["factor"])
    s1 = sogrow.step(1, 18, 4, b1["factor"])
    say("G4", "baseline GROWTH=0 -> factor / threshold(pop1)       %d / %d"
        % (b0["factor"], b0["threshold"]))
    say("G4", "B38 totals GROWTH=%+d -> factor / threshold(pop1)   %d / %d"
        % (tot[IDX["GROWTH"]], b1["factor"], b1["threshold"]))
    say("G4", "growth.step(pop1, box18, cc4) baseline -> B38       %s / %s"
        % (sb, s1))
    ok = (b0["factor"] == 10 and b0["threshold"] == 20
          and b1["rating"] == 2 and b1["factor"] == 8 and b1["threshold"] == 16
          and sb == ("accrue", 1, 22) and s1 == ("grow", 2, 4))
    return ok, "growth term: GROWTH=+2 moves factor 10 -> 8 and threshold 20 -> 16; the round's step grows under SE where baseline only accrues"


def g5():
    doc = json.load(open(ALPHA_JSON, encoding="utf-8"))
    soc = sosocio.Socio()
    tot = effects(soc, B38_SETTINGS)
    bases = [{"i": 0, "pop": 4}]
    units = [{"home": 0} for _ in range(4)]
    b0 = support_term(doc, (0,) * 11, bases, units)
    b1 = support_term(doc, tot, bases, units)
    m0 = morale_term(doc, (0,) * 11)
    m1 = morale_term(doc, tot)
    t = [0] * 11
    t[IDX["SUPPORT"]] = 4
    c1 = support_term(doc, tuple(t), bases, units)
    u = [0] * 11
    u[IDX["MORALE"]] = 9
    c2 = morale_term(doc, tuple(u))
    say("G5", "support rating 0 baseline / B38 SUPPORT=%+d          minerals %d / %d (rating %d)"
        % (tot[IDX["SUPPORT"]], b0["minerals"], b1["minerals"], b1["rating"]))
    say("G5", "morale rating 0 baseline / B38 MORALE=%+d            level %d %s / level %d %s"
        % (tot[IDX["MORALE"]], m0["result"]["level"], m0["result"]["name"],
           m1["result"]["level"], m1["result"]["name"]))
    say("G5", "clamps: SUPPORT 4 -> rating %d, MORALE 9 -> rating %d"
        % (c1["rating"], c2["rating"]))
    ok = (b0["minerals"] == 2 and b1["minerals"] == 1 and b1["rating"] == 1
          and m0["result"]["level"] == 1 and m1["result"]["level"] == 4
          and c1["rating"] == 3 and c2["rating"] == 4)
    return ok, "support term: rating +1 moves a 4-garrison pop-4 base 2 -> 1 minerals; morale +4 moves level 1 -> 4; table-bound clamps 4->3, 9->4"


def g6():
    from . import headless as sohead
    sav = os.path.join(SAVE_DIR, "m54b_clean.SAV")
    mp = os.path.join(ROOT, "programs", "maps", "planet.MP")
    al = ALPHA_JSON
    me = sys.modules[__name__]
    sv, eng, st0, blob0 = sohead.simulate(sav, mp, al, 2)
    sha0 = hashlib.sha256(blob0.encode()).hexdigest()[:16]
    svb, engb, st0b, blob0b = sohead.simulate(sav, mp, al, 2)
    sha0b = hashlib.sha256(blob0b.encode()).hexdigest()[:16]
    sv1, eng1, st1, blob1 = sohead.simulate(sav, mp, al, 2, se=True, se_impl=me)
    sha1 = hashlib.sha256(blob1.encode()).hexdigest()[:16]
    sv2, eng2, st1b, blob1b = sohead.simulate(sav, mp, al, 2, se=True, se_impl=me)
    sha1b = hashlib.sha256(blob1b.encode()).hexdigest()[:16]
    rows0 = {(h["round"], r["faction"]): r for h in st0["history"] for r in h["economy"]}
    rows1 = {(h["round"], r["faction"]): r for h in st1["history"] for r in h["economy"]}
    doc = se_doc_for(al)
    soc = sosocio.Socio()
    se_state = save_se_state(soc, sv)
    delta_bad, zero_bad, rec_bad = [], [], []
    for k, r in rows1.items():
        fac = k[1]
        eff = se_state[fac]["effects"]
        if r["se_net"] != r["net"] + r["se_energy"]:
            delta_bad.append(k)
        if eff[IDX["ECONOMY"]] == 0 and r["se_energy"] != 0:
            zero_bad.append(k)
        if r["se_energy"] != 0 and r["energy_after"] == rows0[k]["energy_after"]:
            rec_bad.append(k)
    serows = [x for h in st1["history"] for x in h["se"]]
    se_ok = all(tuple(x["effects"]) == se_state[x["faction"]]["effects"] for x in serows)
    delta_exact = all(economy_term(doc, tuple(x["effects"])[IDX["ECONOMY"]], x["n_bases"],
                                   n_hq=1, n_squares=0)["energy_delta"] == x["economy_energy"]
                      for x in serows)
    grow_rows = [g for x in serows for g in x["growth"]]
    grow_moved = [g for g in grow_rows
                  if (g["box_after"], g["pop_after"]) != (g["box_before"], g["pop_before"])]
    app = [a for x in serows for a in x["support"]["applied"].values()]
    debit_ok = all(a["minerals_after"] == max(0, a["minerals_before"] - a["charge"]) for a in app)
    charged = [a for a in app if a["charge"] > 0]
    mor_ok = all(x["morale"]["level"] == max(0, min(6, 1 + x["morale"]["mod"])) for x in serows)
    nz = [k for k, r in rows1.items() if r["se_energy"] != 0]
    moved = [k for k in rows1 if rows1[k]["energy_after"] != rows0[k]["energy_after"]]
    say("G6", "headless default sha x2 / se=True sha x2           %s %s / %s %s"
        % (sha0, sha0b, sha1, sha1b))
    say("G6", "default == pinned B6/B48-unchanged digest          %s" % (sha0 == BASE_HEADLESS))
    say("G6", "(round,faction) rows with se_energy != 0            %s" % (nz,))
    say("G6", "rows whose energy_after moved vs baseline          %s" % (moved,))
    say("G6", "se rows / effects==stored / delta exact             %d / %s / %s"
        % (len(serows), se_ok, delta_exact))
    say("G6", "growth rows / moved (box or pop)                   %d / %d"
        % (len(grow_rows), len(grow_moved)))
    say("G6", "support charges>0 / debit exact / morale ok        %d / %s / %s"
        % (len(charged), debit_ok, mor_ok))
    if charged:
        say("G6", "sample charge                                      %s" % charged[0])
    if grow_moved:
        say("G6", "sample growth                                      %s" % grow_moved[0])
    ok = (sha0 == BASE_HEADLESS and sha0 == sha0b and sha1 == sha1b and sha0 != sha1
          and not delta_bad and not zero_bad and not rec_bad and se_ok and delta_exact
          and len(serows) == len(rows0) and len(nz) > 0 and len(moved) == len(nz)
          and len(grow_moved) > 0 and debit_ok and len(charged) > 0 and mor_ok)
    return ok, "turn-loop integration: economy moves %d rows; growth moves %d boxes; support debits %d bases; default sha %s" % (
        len(nz), len(grow_moved), len(charged), sha0)


def g7():
    soc = sosocio.Socio()
    rows, _ = scan_saves(soc)
    pure = sum(1 for r in rows if tuple(r[4]) == effects(soc, r[2]))
    names = [soc.rows[x][y].name for x, y in enumerate(B38_SETTINGS)]
    cells = [soc.rows[x][B38_SETTINGS[x]] for x in range(4)]
    # R1: ignore the D add
    say("G7", "R1 choices-only ignoring D matches                 %d / %d rows" % (pure, len(rows)))
    # R2: sign-only tokens (count '+' or '-' once per token, not prefix length)
    v2 = [0] * 11
    for c in cells:
        for tok in c.tokens:
            s = 1 if tok[0] == "+" else -1
            v2[IDX[socio_kw(tok)]] += s
    say("G7", "R2 sign-only B38 totals                            %s" % v2)
    # R3: alphabetical columns
    order = sorted(range(11), key=lambda i: KW[i])
    v3 = tuple(B38_TOTALS[order.index(i)] for i in range(11))
    say("G7", "R3 alphabetical-columns totals                    %s" % list(v3))
    # R4: support ignores the rating (always rating 0's free 2)
    doc = json.load(open(ALPHA_JSON, encoding="utf-8"))
    tot = effects(soc, B38_SETTINGS)
    bases = [{"i": 0, "pop": 4}]
    units = [{"home": 0} for _ in range(4)]
    b0 = support_term(doc, (0,) * 11, bases, units)
    b1 = support_term(doc, tot, bases, units)
    say("G7", "R4 support rating ignored: minerals                rival %d vs model %d"
        % (b0["minerals"], b1["minerals"]))
    # R5: economy term dropped from the round net
    w = effects(soc, (0, 0, 3, 0))
    wt = economy_term(doc, w[IDX["ECONOMY"]], 3)
    say("G7", "R5 economy term dropped: round delta             rival 0 vs model %+d"
        % wt["energy_delta"])
    ok = (pure != len(rows) and tuple(v2) != B38_TOTALS and v3 != B38_TOTALS
          and b0["minerals"] != b1["minerals"] and wt["energy_delta"] != 0)
    return ok, "five rival readings each differ on the printed numbers: D-dropped %d/136, sign-only, alphabetical, rating-ignored support, economy term dropped" % pure


def socio_kw(tok):
    from . import socio as _s
    return _s.token_value(tok)[1]


def se_doc_for(path):
    return json.load(open(path, encoding="utf-8"))


GATES = (("G0", g0), ("G1", g1), ("G2", g2), ("G3", g3),
         ("G4", g4), ("G5", g5), ("G6", g6), ("G7", g7))


def run_all():
    global OK, FAIL, LINES
    OK, FAIL, LINES = [], [], []
    for gid, fn in GATES:
        try:
            ok, text = fn()
        except Exception as e:
            ok, text = False, "assert: %s" % e
        gate(gid, ok, text)
    return list(LINES), list(FAIL)


def main(argv=None):
    l1, f1 = run_all()
    d1 = sha16("\n".join(l1))
    l2, f2 = run_all()
    d2 = sha16("\n".join(l2))
    same = (l1 == l2 and d1 == d2 and f1 == f2)
    passed = len(GATES) - len(set(f1))
    out = ["B56 faction SE settings in the turn loop: #SOCIO 4x4x11 grid (B38) -> "
           "save SE state -> economy/growth/support terms"]
    out += l1
    out.append("RERUN DIGEST same=%s  %s / %s" % (same, d1, d2))
    if not f1 and same:
        code = "PASS B56: %d/%d gates  digest %s" % (passed, len(GATES), d1)
    else:
        code = "FAIL B56: %d/%d gates  red=%s  digest %s" % (
            passed, len(GATES), ",".join(sorted(set(f1))), d1)
    out.append(code)
    if not os.environ.get("B56_NOEVID"):
        with open(OUT, "w", encoding="utf-8") as fh:
            fh.write("\n".join(out) + "\n")
    print("\n".join(out))
    return 0 if (not f1 and same) else 1


if __name__ == "__main__":
    raise SystemExit(main())

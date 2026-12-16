"""sim.humanparity - rung B60 (slice P19): human-slot no-orders parity (BUILD_SPINE.md §B60).

Models what the idle human slot (player 3) does on m54b_clean.SAV over the 30-turn m289
golden window: bases_ours (1 every turn) and units_ours (6->3->5, golden pinned series).

  * start state from the save: 1 University Base pop 3 facilities [1,8] head 2 (Scout
    Patrol) storage 0 box +0x3c 5 cc +0xcc 0 c0 +0xc0 3 f0 +0xf0 3 d0 +0xd0 0; 6 Scout
    Patrols on the base tile, 5 homed (unit+0x2e == 0) and 1 unhomed (home == -1).
  * support (B50 #SOCSUPPORT rating 0): charge = max(0, homed - 2), 1 mineral/unit; the
    recorded f0 == 3 at 5 homed is matched exactly.
  * net income d0 = c0 - f0 - e0 (M97 FUN_004e93f0; e0 = 0 in the pinned save), storage += d0 per round.
  * production (B11/B12): head 2 price 9 (parsed from the m56 recording for University
    Base), gate storage >= price -> PAY, CREATE a Scout Patrol (declared support-exempt,
    home -1, INFERRED from the 5-round cadence), clamp storage if above max(0,min(d0,10)).
  * support disband (M48d): d0 < 0 would disband one unit per round; never fires (d0 >= 0).
  * growth (B49): sim.growth.step with box 5, cc 0, factor 10 -> no grow (T = 40).
  * external attrition: three recorded losses at golden rounds 17,18,19 (the golden's own
    delta); attribution DECLARED: unhomed scout first, then two homed units -> 3 homed,
    f0 1, d0 2.
  * no founding: bases_ours stays 1 (idle human issues no pod order).

Accept: `python3 -u -m sim.humanparity` prints PASS B60: <n>/<n> gates digest <hex16>
and writes evidence/b60_humanparity.txt.
NO /proc, NO gdb, NO Wine, NO game-binary load.
"""
import hashlib
import json
import os
import struct
import sys
from collections import Counter

from . import growth as sg
from . import play as soplay
from . import save as sosave
from . import support as ssup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOLDEN = os.path.join(ROOT, "evidence", "trace_m289_20261110_071759.jsonl")
M56 = os.path.join(ROOT, "evidence", "trace_m56_build_20261026_182354.jsonl")
SAV = os.path.join(ROOT, "programs", "saves", "m54b_clean.SAV")
ALPHA = os.path.join(ROOT, "data", "alpha.json")
EVID = os.path.join(ROOT, "evidence", "b60_humanparity.txt")
SCHEMA = "smac-humanparity/1"
TURNS = 30
HUMAN = 3
HOME_OFF = 0x2E            # unit record home base (M318)
FREE_SUPPORT = 2           # #SOCSUPPORT rating 0
SUPPORT_COST = 1
PRICE_EXTRA = 0            # mutant hook (price + 1)
CAP = 10                   # mineral storage clamp cap
PRODUCED_HOMED = False     # DECLARED/INFERRED: built Scout Patrols support-exempt here
LOSS_ATTR = "unhomed_first"  # DECLARED combat target rule: unhomed first, then homed
DISBAND_ODD = True         # M48d: d0 < 0 -> one unit disbanded per round
GROW_CC_OVERRIDE = None    # mutant hook: force growth surplus

PINS = {"golden": "0af0c4bdce180038", "sav": "74d0f44ab9b9290b",
        "alpha": "bac04f33eb692085", "m56": "95b891cc0206a32c"}
GOLDEN_BO = soplay.GOLDEN_BO
GOLDEN_UO = soplay.GOLDEN_UO


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def save_state(path=SAV):
    """The human slot's start state, read from the save's own bytes."""
    sv = sosave.parse(path)
    if sv.own_player != HUMAN:
        raise ValueError("own_player %r != %r" % (sv.own_player, HUMAN))
    bases = []
    for i in range(sv.n_bases):
        ub = sv.base(i)
        off = sv.bases_off + sosave.BASE_LEN * i
        rec = sv.data[off:off + sosave.BASE_LEN]
        g = lambda o: struct.unpack_from("<i", rec, o)[0]
        if rec[4] == HUMAN:
            bases.append({"i": i, "x": ub["x"], "y": ub["y"], "pop": rec[6],
                          "name": rec[19:51].split(b"\0")[0].decode("latin-1"),
                          "storage": g(0x40), "head": g(0x50), "box": g(0x3C),
                          "cc": g(0xCC), "c0": g(0xC0), "f0": g(0xF0),
                          "e0": g(0xE0), "d0": g(0xD0),
                          "facilities": [b for b in range(32)
                                         if rec[0x8C + b // 8] >> (b % 8) & 1]})
    units = []
    for u in sv.units:
        if u["owner"] != HUMAN:
            continue
        home = struct.unpack_from("<h", sv.data, u["off"] + HOME_OFF)[0]
        units.append({"i": u["i"], "x": u["x"], "y": u["y"], "type": u["type"],
                      "flag": u["flag"], "home": home})
    if len(bases) != 1:
        raise ValueError("expected 1 human base, found %d" % len(bases))
    return {"year": sv.year, "own": sv.own_player, "n_bases": sv.n_bases,
            "bases": bases, "units": units,
            "homed": sum(1 for u in units if u["home"] == bases[0]["i"]),
            "unhomed": sum(1 for u in units
                           if u["home"] != bases[0]["i"] and u["home"] < 0)}


def load_rows(path=GOLDEN):
    return [json.loads(ln) for ln in open(path, encoding="utf-8") if ln.strip()]


def golden_series(rows):
    body = rows[1:]
    return {"n": len(body),
            "year": [r["year_after"] for r in body],
            "units": [r["state_after"]["units_ours"] for r in body],
            "bases": [r["state_after"]["bases_ours"] for r in body],
            "cur": [r["state_after"]["cur_player"] for r in body],
            "tf": [r["state_after"]["turn_flags"] for r in body],
            "delta_u": [(r["turn"] + 1, r["state_after"]["units_ours"]
                         - r["state_before"]["units_ours"]) for r in body
                        if r["state_after"]["units_ours"]
                        != r["state_before"]["units_ours"]]}


def recorded_loss_rounds(series):
    """0-based rounds whose golden delta shows a unit drop (recorded attrition input)."""
    return sorted(t - 1 for t, d in series["delta_u"] if d < 0)


def recorded_build_rounds(series):
    return sorted(t - 1 for t, d in series["delta_u"] if d > 0)


def parse_price(path=M56):
    """University Base head-2 price/factor from the recorded m56 build trace."""
    for ln in open(path, encoding="utf-8"):
        if not ln.strip():
            continue
        r = json.loads(ln)
        if r.get("event") != "round_before":
            continue
        for p in r.get("predictions", []):
            if p.get("name") == "University Base" and p.get("head") == 2:
                return {"price": int(p["price"]), "factor": int(p["factor"]),
                        "year": r.get("year")}
    raise ValueError("no University Base head-2 prediction in %s" % path)


def support_charge(homed, free=FREE_SUPPORT, cost=SUPPORT_COST):
    return cost * max(0, homed - free)


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def score(sim_rows, gold):
    """Slice comparator over (turn, units_ours, bases_ours); year is gated separately in G3."""
    n = min(len(sim_rows), len(gold["units"]))
    for i in range(n):
        s = sim_rows[i]
        if s["turn"] != i + 1:
            return i, {"turn": i + 1, "field": "turn", "sim": s["turn"], "golden": i + 1}
        for f, gk in (("units", "units"), ("bases", "bases")):
            if s[f] != gold[gk][i]:
                return i, {"turn": i + 1, "field": f, "sim": s[f],
                           "golden": gold[gk][i]}
    return n, None


def simulate(st, price, loss_rounds, turns=TURNS, attr=None, produced_homed=None,
             price_extra=None, free=None, growth_cc=None, disband=True,
             production=True, losses=None):
    """Run the human slot for `turns` rounds. Returns (rows, events, final_state)."""
    attr = LOSS_ATTR if attr is None else attr
    produced_homed = PRODUCED_HOMED if produced_homed is None else produced_homed
    price = price + (PRICE_EXTRA if price_extra is None else price_extra)
    free = FREE_SUPPORT if free is None else free
    cc = st["bases"][0]["cc"] if growth_cc is None else growth_cc
    losses = loss_rounds if losses is None else losses
    base = st["bases"][0]
    idx = base["i"]
    total = len(st["units"])
    homed = sum(1 for u in st["units"] if u["home"] == idx)
    unhomed = total - homed
    storage = base["storage"]
    head = base["head"]
    box, pop = base["box"], base["pop"]
    facs = tuple(base["facilities"])
    c0 = base["c0"]
    rows, events = [], []
    for r in range(turns):
        f0 = support_charge(homed, free=free)
        d0 = c0 - f0 - base["e0"]
        storage += d0
        if production and head >= 0 and storage >= price:
            storage -= price
            total += 1
            if produced_homed:
                homed += 1
            else:
                unhomed += 1
            clamp = max(0, min(d0, CAP))
            if storage > clamp:
                storage = clamp
            events.append({"round": r, "kind": "build", "item": head,
                           "storage_after": storage, "d0": d0})
        if disband and d0 < 0 and total > 0:
            if homed > 0:
                homed -= 1
            else:
                unhomed -= 1
            total -= 1
            events.append({"round": r, "kind": "disband", "d0": d0})
        if r in losses:
            if attr == "unhomed_first" and unhomed > 0:
                unhomed -= 1
            elif attr == "all_homed" and homed > 0:
                homed -= 1
            elif attr == "homed_first" and homed > 0:
                homed -= 1
            elif unhomed > 0:
                unhomed -= 1
            else:
                homed -= 1
            total -= 1
            events.append({"round": r, "kind": "loss", "total_after": total,
                           "homed_after": homed})
        kind, pop2, box2 = sg.step(pop, box, cc,
                                   sg.growth_factor(growth_se=0, f30_byte0=0,
                                                    facility_bonus=False, human=True),
                                   facs)
        if kind == "grow":
            events.append({"round": r, "kind": "grow", "pop_after": pop2})
        pop, box = pop2, box2
        rows.append({"turn": r + 1, "year": st["year"] + r + 1, "units": total,
                     "bases": 1, "homed": homed, "unhomed": unhomed,
                     "storage": storage, "d0": d0, "f0": f0, "pop": pop,
                     "box": box})
    return rows, events, {"pop": pop, "box": box, "storage": storage,
                          "total": total, "homed": homed, "unhomed": unhomed}


def digest_rows(rows, events):
    blob = json.dumps({"schema": SCHEMA, "rows": rows, "events": events},
                      sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode()).hexdigest()[:16], blob


def accept(out_path=EVID, turns=TURNS):
    R = Report()
    R.say("B60  sim.humanparity: human-slot no-orders parity (bases_ours 1, units_ours 6->3->5)")
    R.say("     golden = evidence/%s (30-turn m289 recording, human slot 3)"
          % os.path.basename(GOLDEN))
    paths = {"golden": GOLDEN, "sav": SAV, "alpha": ALPHA, "m56": M56}
    bad_pins = [k for k in PINS if sha16(paths[k]) != PINS[k]]
    rows_g = load_rows(GOLDEN)
    gs = golden_series(rows_g)
    st = save_state(SAV)
    base = st["bases"][0]
    pinfo = parse_price(M56)

    # ---------------- G0: pinned inputs + golden structure + save start state ----------------
    R.say("")
    R.say("G0  pins bad: %s | golden %d rows years %d->%d | units %s | bases %s"
          % (bad_pins, gs["n"], gs["year"][0], gs["year"][-1], gs["units"], gs["bases"]))
    R.say("    save: year %d own %d bases %d | human base %r pop %d facs %s head %d storage %d "
          "box %d cc %d c0 %d f0 %d e0 %d d0 %d"
          % (st["year"], st["own"], st["n_bases"], base["name"], base["pop"],
             base["facilities"], base["head"], base["storage"], base["box"], base["cc"],
             base["c0"], base["f0"], base["e0"], base["d0"]))
    R.say("    human units %d (homed %d, unhomed %d; homes %s) | m56 University head %d price %d "
          "factor %d (year %d)"
          % (len(st["units"]), st["homed"], st["unhomed"],
             [u["home"] for u in st["units"]], base["head"], pinfo["price"],
             pinfo["factor"], pinfo["year"]))
    R.gate("G0 pins + golden + start state",
           not bad_pins and gs["n"] == 30 and gs["year"] == list(range(2151, 2181))
           and gs["units"] == GOLDEN_UO and gs["bases"] == GOLDEN_BO
           and st["year"] == 2150 and st["own"] == HUMAN and st["n_bases"] == 18
           and base["pop"] == 3 and base["box"] == 5 and base["cc"] == 0
           and base["c0"] == 3 and base["f0"] == 3 and base["e0"] == 0
           and base["d0"] == 0 and base["head"] == 2 and base["storage"] == 0
           and base["facilities"] == [1, 8] and len(st["units"]) == 6
           and st["homed"] == 5 and st["unhomed"] == 1
           and pinfo["price"] == 9 and pinfo["factor"] == 9,
           "4 inputs sha256[:16]-pinned; golden 30 rows 2151..2180, units series == Pinned "
           "GOLDEN_UO, bases all 1; save start 2150/18/human 3: University Base pop 3 "
           "facs [1,8] head 2 storage 0 box 5 cc 0 c0 3 f0 3 e0 0 d0 0; 6 Scout Patrols "
           "(5 homed via unit+0x2e, 1 unhomed); m56 price 9 factor 9")

    # ---------------- G1: support law + home field ----------------
    pol = ssup.policy_for(ssup.parse_socsupport(ssup.load_doc()), 0)
    ch = [support_charge(h) for h in range(0, 8)]
    R.say("")
    R.say("G1  #SOCSUPPORT rating 0: free %d cost %d | charge by homed 0..7 = %s"
          % (pol["free"], pol["cost"], ch))
    R.gate("G1 support law + home field",
           pol["free"] == 2 and pol["cost"] == 1
           and ch[:8] == [0, 0, 0, 1, 2, 3, 4, 5]
           and support_charge(st["homed"]) == base["f0"] == 3
           and base["c0"] - base["f0"] - base["e0"] == base["d0"] == 0
           and st["homed"] == 5 and st["unhomed"] == 1
           and [u["home"] for u in st["units"]] == [-1, 0, 0, 0, 0, 0],
           "alpha #SOCSUPPORT rating 0 parsed: 2 free, 1/unit -> charge(homed 5) = 3 == "
           "recorded f0 3; c0 3 - f0 3 - e0 0 == recorded d0 0 (d0 = c0-f0-e0 law); home field at unit+0x2e "
           "reads [-1,0,0,0,0,0] -> 5 homed, 1 unhomed")

    # ---------------- G2: growth inert ----------------
    factor = sg.growth_factor(growth_se=0, f30_byte0=0, facility_bonus=False, human=True)
    T = sg.threshold(base["pop"], factor)
    box, pop, kinds = base["box"], base["pop"], []
    for _ in range(turns):
        k, pop, box = sg.step(pop, box, base["cc"], factor, tuple(base["facilities"]))
        kinds.append(k)
    R.say("")
    R.say("G2  growth: factor %d T(pop %d) %d | box0 %d cc %d -> 30 rounds kinds %s pop %d box %d"
          % (factor, base["pop"], T, base["box"], base["cc"],
             dict(Counter(kinds)), pop, box))
    R.gate("G2 growth inert",
           factor == 10 and T == 40 and base["cc"] == 0 and base["box"] == 5
           and all(k == "accrue" for k in kinds) and pop == 3 and box == 5,
           "B49 sim.growth.step from the save's box 5 + cc 0 (T = 10*(3+1) = 40) accrues "
           "nothing for 30 rounds: 0 grow events, pop stays 3 -- growth does not move units")

    # ---------------- G3: the model reproduces the golden series field-for-field ----------------
    loss_rounds = recorded_loss_rounds(gs)
    rows, events, final = simulate(st, pinfo["price"], loss_rounds, turns=turns)
    sc, div = score(rows, gs)
    R.say("")
    R.say("G3  loss rounds (recorded delta) %s | model score %d/%d div %s"
          % (loss_rounds, sc, gs["n"], div))
    R.say("    turn year  units sim/gold  bases sim/gold  homed  storage  d0  event")
    for i, row in enumerate(rows):
        ev = [e["kind"] for e in events if e["round"] == i]
        R.say("    %4d %4d    %d / %d            %d / %d          %d      %3d     %d  %s"
              % (row["turn"], row["year"], row["units"], gs["units"][i],
                 row["bases"], gs["bases"][i], row["homed"], row["storage"],
                 row["d0"], ",".join(ev) or "-"))
    R.gate("G3 golden series field-for-field",
           sc == 30 and div is None and turns == 30
           and [r["units"] for r in rows] == GOLDEN_UO
           and [r["bases"] for r in rows] == GOLDEN_BO
           and [r["year"] for r in rows] == list(range(2151, 2181)),
           "model units_ours == golden 30-turn series [6]*17+[5,4,3,3,3,3,4,4,4,4,4,5,5] and "
           "bases_ours == [1]*30, field-for-field, 30 turns 2151..2180")

    # ---------------- G4: event decomposition + arithmetic ----------------
    builds = [e["round"] for e in events if e["kind"] == "build"]
    losses = [e["round"] for e in events if e["kind"] == "loss"]
    disbands = [e["round"] for e in events if e["kind"] == "disband"]
    grows = [e["round"] for e in events if e["kind"] == "grow"]
    d0s = [r["d0"] for r in rows]
    cad = builds[1] - builds[0] if len(builds) == 2 else -1
    R.say("")
    R.say("G4  builds %s losses %s disbands %s grows %s | d0 min/max %d/%d | "
          "d0 turns 20..23 %s | storage after build23 %d | cadence %d ceil(price/2) %d"
          % (builds, losses, disbands, grows, min(d0s), max(d0s),
             d0s[19:23], rows[23]["storage"], cad, (pinfo["price"] + 1) // 2))
    R.gate("G4 event decomposition",
           builds == [23, 28] and losses == [17, 18, 19] and disbands == [] and grows == []
           and min(d0s) >= 0 and max(d0s) == 2 and d0s[19:23] == [1, 2, 2, 2]
           and rows[23]["storage"] == 0 and cad == 5
           and cad == (pinfo["price"] + 1) // 2
           and final["total"] == 5 and final["homed"] == 3 and final["unhomed"] == 2,
           "3 losses at rounds 17-19 (unhomed first, then 2 homed) leave 3 homed -> f0 1, "
           "d0 2; no disband/found/grow; builds at rounds 23 and 28 exactly 5 turns "
           "apart == ceil(price 9 / net 2); storage 0 after the first build; final 5 units "
           "(3 homed, 2 support-exempt)")

    # ---------------- G5: turn-stage capture audit ----------------
    mid = [i + 1 for i in range(gs["n"]) if gs["cur"][i] != HUMAN or (gs["tf"][i] & 2)]
    delta = gs["delta_u"]
    neg = [t for t, d in delta if d < 0]
    pos = [t for t, d in delta if d > 0]
    clean = lambda t: t not in mid
    R.say("")
    R.say("G5  golden mid-transition state_after turns %s | unit deltas (turn, d) %s"
          % (mid, delta))
    R.gate("G5 turn-stage capture audit",
           mid == [5, 10, 15, 16, 18, 26, 30]
           and neg == [18, 19, 20] and pos == [24, 29]
           and all(clean(t) for t in pos)
           and clean(19) and clean(20) and not clean(18)
           and gs["units"][17] == 5 and gs["units"][18] == 4 and gs["units"][19] == 3,
           "mid-transition captures (cur_player != 3 or turn_flags&2) are turns %s; the "
           "rises at 24,29 and the drops at 19,20 sit on clean human-phase captures; the "
           "drop at turn 18 is a mid-turn capture but is corroborated by turn 19 (4) and "
           "turn 20 (3) continuing the same 3-loss run, so it is real state, not a capture "
           "artifact" % mid)

    # ---------------- G6: rivals + determinism ----------------
    d1, blob = digest_rows(rows, events)
    rows2, events2, _final2 = simulate(st, pinfo["price"], loss_rounds, turns=turns)
    d2, blob2 = digest_rows(rows2, events2)
    rivals = {
        "no_production": simulate(st, pinfo["price"], loss_rounds,
                                  turns=turns, production=False),
        "all_homed_attrition": simulate(st, pinfo["price"], loss_rounds,
                                        turns=turns, attr="all_homed"),
        "produced_homed": simulate(st, pinfo["price"], loss_rounds,
                                   turns=turns, produced_homed=True),
        "price_minus_1": simulate(st, pinfo["price"], loss_rounds,
                                  turns=turns, price_extra=-1),
        "one_loss_short": simulate(st, pinfo["price"], loss_rounds[:2], turns=turns),
    }
    rv = {}
    for name, (rr, _ee, _ff) in rivals.items():
        rsc, rdiv = score(rr, gs)
        rv[name] = (rsc, rdiv)
    R.say("")
    R.say("G6  digest %s / %s | rivals: %s"
          % (d1, d2, "; ".join("%s %d %s" % (k, v[0], v[1] and v[1]["field"]) 
                               for k, v in rv.items())))
    R.gate("G6 rivals fail + determinism",
           d1 == d2 and blob == blob2
           and all(v[0] < 30 and v[1] is not None for v in rv.values())
           and len({v[0] for v in rv.values()}) == len(rv),
           "two in-process builds identical digest %s; every rival scores < 30 on the "
           "units/bases comparator, five distinct scores: %s"
           % (d1, ", ".join("%s=%d@turn%d/%s" % (k, v[0], v[1]["turn"], v[1]["field"])
                            for k, v in rv.items())))

    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        R.say("FAIL B60: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc = 1
    else:
        R.say("PASS B60: %d/%d gates  digest %s" % (n_ok, n_all, d1))
        rc = 0
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return rc


def main(argv=None):
    out = os.environ.get("B60_OUT") or EVID
    return accept(out_path=out)


if __name__ == "__main__":
    sys.exit(main())

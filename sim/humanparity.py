"""sim.humanparity - rung B66 (slice P25): human-slot units_ours parity in BOTH modes.

The B60 human-slot law (BUILD_SPINE.md §B60) wired into the live B44/B59 loop so the
SLICE SCORE reads it: `sim.ai.simulate(..., slot_hook=slot)` calls `HumanSlot.apply_round`
once per round; `sim.play.play(..., human_model_fn=...)` installs `human_model` in BOTH
`--new` and `--sav` for the pinned m54b_clean start save.

  * start state from the save: 1 University Base pop 3 facilities [1,8] head 2 (Scout
    Patrol, pending 0) storage 0 box 5 cc 0 c0 3 f0 3 e0 0 d0 0; 6 Scout Patrols on the
    base tile, 5 homed (unit+0x2e == 0) and 1 unhomed (home == -1, save unit id 0).
  * support (B50 #SOCSUPPORT rating 0): charge = max(0, homed - 2), 1 mineral/unit; the
    recorded f0 == 3 at 5 homed is matched exactly.
  * net income d0 = c0 - f0 - e0 (M97 FUN_004e93f0; e0 = 0 in the pinned save).
  * production (B11/B12): head 2 price 9 (parsed from the m56 recording for University
    Base). The base's queue is pending 0; the hook inserts the head (Queue.insert), runs
    production.visit (gate storage + income >= price -> PAY -> CREATE a 52-B record at the
    base tile -> POP) and clamps storage to max(0, min(d0, CAP 10)) after a build.
  * support disband (M48d): d0 < 0 would disband one unit per round; never fires.
  * growth (B49): sim.growth.step with box 5, cc 0, factor 10 -> T = 40, 0 grows.
  * external attrition: three recorded losses at golden rounds 17, 18, 19 (the golden's
    own delta); attribution DECLARED: unhomed first, then two homed -> 3 homed, f0 1,
    d0 2 (recorded_loss_rounds off the golden).
  * produced units support-exempt (PRODUCED_HOMED False, DECLARED/INFERRED from the
    5-round cadence); no founding (bases_ours stays 1).

Accept: `python3 -u -m sim.humanparity` prints PASS B66: <n>/<n> gates digest <hex16>
and writes evidence/b66_humanparity.txt.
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
from . import production as soprod
from . import save as sosave
from . import support as ssup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOLDEN = os.path.join(ROOT, "evidence", "trace_m289_20261110_071759.jsonl")
M56 = os.path.join(ROOT, "evidence", "trace_m56_build_20261026_182354.jsonl")
SAV = os.path.join(ROOT, "programs", "saves", "m54b_clean.SAV")
ALPHA = os.path.join(ROOT, "data", "alpha.json")
EVID = os.path.join(ROOT, "evidence", "b66_humanparity.txt")
SCHEMA = "smac-humanparity/2"
TURNS = 30
LOOP_TURNS = 50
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
NEW_HOOK = True            # install the human slot in --new too (mutant hook)

# rival scores measured on the loop (G6); the score pins live in sim.play
RIVAL_NONE_SCORE = 17
RIVAL_PRICE1_SCORE = 23
RIVAL_PRODHOM_SCORE = 28
RIVAL_IDLE_SCORE = 6
RIVAL_PODSCAN_SCORE = 3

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


def simulate(st, price, loss_rounds, turns=TURNS, attr=None, produced_homed=None,
             price_extra=None, free=None, growth_cc=None, disband=True,
             production=True, losses=None):
    """B60's standalone human-slot model (kept as the G5 cross-check): run `turns`
    rounds on the save state; returns (rows, events, final_state)."""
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


class HumanSlot:
    """B66: the B60 human-slot law as a `sim.ai` round hook `apply_round(w, rnd,
    events, counts)` (called at the top of each round, after the expansion hook)."""

    def __init__(self, st, price, loss_rounds, attr=None, produced_homed=None,
                 price_extra=None, free=None, growth_cc=None, disband=True,
                 production=True, losses=None):
        self.attr = LOSS_ATTR if attr is None else attr
        self.produced_homed = PRODUCED_HOMED if produced_homed is None else produced_homed
        self.price = price + (PRICE_EXTRA if price_extra is None else price_extra)
        self.free = FREE_SUPPORT if free is None else free
        base = st["bases"][0]
        self.human = st["own"]
        self.base_i = base["i"]
        self.bname, self.bx, self.by = base["name"], base["x"], base["y"]
        self.c0, self.e0 = base["c0"], base["e0"]
        self.head = base["head"]
        self.cc = base["cc"] if growth_cc is None else growth_cc
        self.pop, self.box = base["pop"], base["box"]
        self.facs = tuple(base["facilities"])
        self.storage = base["storage"]
        self.losses = set(loss_rounds if losses is None else losses)
        self.disband = disband
        self.production = production
        self.homed_ids = [u["i"] for u in st["units"] if u["home"] == self.base_i]
        self.unhomed_ids = [u["i"] for u in st["units"] if u["home"] != self.base_i]
        self.events = []

    def total(self):
        return len(self.homed_ids) + len(self.unhomed_ids)

    def _remove_unit(self, w, uid):
        hits = [k for k, u in enumerate(w.units)
                if u.get("i") == uid and u["owner"] == self.human]
        if len(hits) != 1:
            raise ValueError("human unit id %r matches %d world units" % (uid, len(hits)))
        return w.units.pop(hits[0])

    def _anchor(self, w):
        """B66: the slot stays anchored to its own base record (tile/name/owner)."""
        if not (0 <= self.base_i < len(w.bases)):
            raise ValueError("human base index %d out of range" % self.base_i)
        base = w.bases[self.base_i]
        if (base["owner"] != self.human or base["name"] != self.bname
                or base["x"] != self.bx or base["y"] != self.by):
            raise ValueError("human base record moved/changed: %r at (%r,%r) owner %r"
                             % (base["name"], base["x"], base["y"], base["owner"]))
        return base

    def apply_round(self, w, rnd, events, counts):
        human = self.human
        base = self._anchor(w)
        f0 = support_charge(len(self.homed_ids), free=self.free)
        d0 = self.c0 - f0 - self.e0
        storage = self.storage + d0
        ev = []
        if (self.production and self.head >= 0 and storage >= self.price
                and storage + d0 >= self.price):
            q = base["q"]
            if q.pending == 0:
                q.insert(self.head)             # B11 INSERT of the head (declared item)
                q.clear_cursor()
            storage0, income = self.storage, d0
            res = soprod.visit(q, base["x"], base["y"], human, storage0, income,
                               self.price)
            if res[0] == "pay":
                _k, storage_after, record, _made = res
                storage = storage_after
                uid = max([u.get("i", -1) for u in w.units] + [-1]) + 1
                if any(u.get("i") == uid for u in w.units):
                    raise ValueError("human unit id %r collides" % (uid,))
                w.units.append({"i": uid, "x": base["x"], "y": base["y"],
                                "type": self.head, "owner": human, "flag": 0,
                                "target": None,
                                "home": self.base_i if self.produced_homed else -1})
                if self.produced_homed:
                    self.homed_ids.append(uid)
                else:
                    self.unhomed_ids.append(uid)
                clamp = max(0, min(d0, CAP))
                if storage > clamp:
                    storage = clamp
                counts[human]["complete"] += 1
                created = (struct.unpack_from("<H", record, 0)[0],
                           struct.unpack_from("<H", record, 2)[0],
                           struct.unpack_from("<H", record, 10)[0],
                           record[14], record[17])
                ev.append({"turn": rnd, "faction": human, "kind": "complete",
                           "base": base["name"], "item": self.head,
                           "tile": [base["x"], base["y"]],
                           "record_len": len(record), "created": list(created),
                           "storage_before": storage0, "income": income,
                           "price": self.price, "storage_after": storage,
                           "pending_before": q.pending + 1,
                           "pending_after": q.pending,
                           "slots": list(q.slots[:4])})
        if self.disband and d0 < 0 and self.total() > 0:
            uid = self.homed_ids.pop() if self.homed_ids else self.unhomed_ids.pop()
            self._remove_unit(w, uid)
            counts[human]["disband"] += 1
            ev.append({"turn": rnd, "faction": human, "kind": "disband", "d0": d0})
        if rnd in self.losses:
            if self.attr == "unhomed_first" and self.unhomed_ids:
                uid = self.unhomed_ids.pop(0)
            elif self.attr == "all_homed" and self.homed_ids:
                uid = self.homed_ids.pop(0)
            elif self.attr == "homed_first" and self.homed_ids:
                uid = self.homed_ids.pop(0)
            elif self.unhomed_ids:
                uid = self.unhomed_ids.pop(0)
            else:
                uid = self.homed_ids.pop(0)
            self._remove_unit(w, uid)
            counts[human]["loss"] += 1
            ev.append({"turn": rnd, "faction": human, "kind": "loss",
                       "unit": uid, "total_after": self.total(),
                       "homed_after": len(self.homed_ids)})
        kind, pop2, box2 = sg.step(self.pop, self.box, self.cc,
                                   sg.growth_factor(growth_se=0, f30_byte0=0,
                                                    facility_bonus=False, human=True),
                                   self.facs)
        if kind == "grow":
            ev.append({"turn": rnd, "faction": human, "kind": "grow", "pop_after": pop2})
        self.pop, self.box = pop2, box2
        self.storage = storage
        base["d0"] = d0
        base["storage"] = storage
        base["pop"] = pop2
        events.extend(ev)
        self.events.extend(ev)


def human_model(sav_path, golden_path=GOLDEN, **kw):
    """The B66 human slot for the pinned m54b_clean start save, else None."""
    if not os.path.isfile(sav_path) or sha16(sav_path) != PINS["sav"]:
        return None
    st = save_state(sav_path)
    price = parse_price(M56)["price"]
    loss_rounds = recorded_loss_rounds(golden_series(load_rows(golden_path)))
    return HumanSlot(st, price, loss_rounds, **kw)


def rival_none(sav_path):
    return None


def rival_price1(sav_path):
    return human_model(sav_path, price_extra=1)


def rival_prodhomed(sav_path):
    return human_model(sav_path, produced_homed=True)


def accept(out_path=EVID):
    R = Report()
    R.say("B66  sim.humanparity: human-slot units_ours parity in BOTH modes "
          "(sim.ai slot_hook + sim.play)")
    R.say("     golden = evidence/%s (30-turn m289 recording, human slot 3)"
          % os.path.basename(GOLDEN))
    paths = {"golden": GOLDEN, "sav": SAV, "alpha": ALPHA, "m56": M56}
    bad_pins = [k for k in PINS if sha16(paths[k]) != PINS[k]]
    rows_g = load_rows(GOLDEN)
    gs = golden_series(rows_g)
    st = save_state(SAV)
    base = st["bases"][0]
    pinfo = parse_price(M56)
    gobs = soplay.golden_obs(soplay.load_golden(GOLDEN))

    # ---------------- G0: pinned inputs + golden structure + save start state -------
    R.say("")
    R.say("G0  pins bad: %s | golden %d rows years %d->%d | units %s | bases %s"
          % (bad_pins, gs["n"], gs["year"][0], gs["year"][-1], gs["units"], gs["bases"]))
    R.say("    save: year %d own %d bases %d | human base %r at (%d,%d) pop %d facs %s "
          "head %d storage %d box %d cc %d c0 %d f0 %d e0 %d d0 %d"
          % (st["year"], st["own"], st["n_bases"], base["name"], base["x"], base["y"],
             base["pop"], base["facilities"], base["head"], base["storage"], base["box"],
             base["cc"], base["c0"], base["f0"], base["e0"], base["d0"]))
    R.say("    human units %d (homed %d, unhomed %d; ids %s homes %s) | m56 University "
          "head %d price %d factor %d (year %d)"
          % (len(st["units"]), st["homed"], st["unhomed"],
             [u["i"] for u in st["units"]], [u["home"] for u in st["units"]],
             base["head"], pinfo["price"], pinfo["factor"], pinfo["year"]))
    R.gate("G0 pins + golden + start state",
           not bad_pins and gs["n"] == 30 and gs["year"] == list(range(2151, 2181))
           and gs["units"] == GOLDEN_UO and gs["bases"] == GOLDEN_BO
           and st["year"] == 2150 and st["own"] == HUMAN and st["n_bases"] == 18
           and base["x"] == 28 and base["y"] == 42
           and base["pop"] == 3 and base["box"] == 5 and base["cc"] == 0
           and base["c0"] == 3 and base["f0"] == 3 and base["e0"] == 0
           and base["d0"] == 0 and base["head"] == 2 and base["storage"] == 0
           and base["facilities"] == [1, 8] and len(st["units"]) == 6
           and st["homed"] == 5 and st["unhomed"] == 1
           and pinfo["price"] == 9 and pinfo["factor"] == 9,
           "4 inputs sha256[:16]-pinned; golden 30 rows 2151..2180, units series == Pinned "
           "GOLDEN_UO, bases all 1; save start 2150/18/human 3: University Base at (28,42) "
           "pop 3 facs [1,8] head 2 storage 0 box 5 cc 0 c0 3 f0 3 e0 0 d0 0; 6 Scout "
           "Patrols (5 homed via unit+0x2e, 1 unhomed); m56 price 9 factor 9")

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
           "recorded f0 3; c0 3 - f0 3 - e0 0 == recorded d0 0 (d0 = c0-f0-e0 law); home "
           "field at unit+0x2e reads [-1,0,0,0,0,0] -> 5 homed, 1 unhomed")

    # ---------------- G2: growth inert ----------------
    factor = sg.growth_factor(growth_se=0, f30_byte0=0, facility_bonus=False, human=True)
    T = sg.threshold(base["pop"], factor)
    box, pop, kinds_g = base["box"], base["pop"], []
    for _ in range(TURNS):
        k, pop, box = sg.step(pop, box, base["cc"], factor, tuple(base["facilities"]))
        kinds_g.append(k)
    R.say("")
    R.say("G2  growth: factor %d T(pop %d) %d | box0 %d cc %d -> 30 rounds kinds %s "
          "pop %d box %d"
          % (factor, base["pop"], T, base["box"], base["cc"],
             dict(Counter(kinds_g)), pop, box))
    R.gate("G2 growth inert",
           factor == 10 and T == 40 and base["cc"] == 0 and base["box"] == 5
           and all(k == "accrue" for k in kinds_g) and pop == 3 and box == 5,
           "B49 sim.growth.step from the save's box 5 + cc 0 (T = 10*(3+1) = 40) accrues "
           "nothing for 30 rounds: 0 grow events, pop stays 3 -- growth does not move units")
    # ---------------- G3: --sav loop parity on the 30 golden rows ----------------
    sav = soplay.play("sav", turns=LOOP_TURNS, human_model_fn=human_model)
    obs_sav = soplay.trace_obs(sav["snaps"])
    sc_sav, div_sav = soplay.score(obs_sav, gobs)
    uo_sav = [o["units_ours"] for o in obs_sav]
    bo_sav = [o["bases_ours"] for o in obs_sav]
    nb_sav = [o["n_bases"] for o in obs_sav]
    yr_sav = [o["year"] for o in obs_sav]
    R.say("")
    R.say("G3  --sav loop: %d turns | SLICE SCORE %d (sim.play.SCORE_SAV %d, div %s)"
          % (len(obs_sav), sc_sav, soplay.SCORE_SAV, div_sav))
    R.say("    units_ours (30) %s" % uo_sav[:TURNS])
    R.say("    n_bases   (30) %s" % nb_sav[:TURNS])
    R.gate("G3 --sav loop parity 30/30",
           len(obs_sav) == LOOP_TURNS and sc_sav == soplay.SCORE_SAV == 30
           and div_sav is None
           and uo_sav[:TURNS] == GOLDEN_UO and bo_sav[:TURNS] == GOLDEN_BO
           and nb_sav[:TURNS] == soplay.GOLDEN_NB
           and yr_sav[:TURNS] == list(range(2151, 2181)),
           "the B44 loop + B59 recorded expansion + the B66 human slot reproduce all 30 "
           "recorded turns on all four fields (SLICE SCORE 30 == sim.play.SCORE_SAV, div "
           "None); units_ours == GOLDEN_UO 30/30, bases_ours all 1, n_bases == GOLDEN_NB")

    # ---------------- G4: --new units_ours golden 30/30 ----------------
    new = soplay.play("new", turns=LOOP_TURNS,
                      human_model_fn=(human_model if NEW_HOOK else rival_none))
    obs_new = soplay.trace_obs(new["snaps"])
    sc_new, div_new = soplay.score(obs_new, gobs)
    uo_new = [o["units_ours"] for o in obs_new]
    bo_new = [o["bases_ours"] for o in obs_new]
    nb_new = [o["n_bases"] for o in obs_new]
    yr_new = [o["year"] for o in obs_new]
    R.say("")
    R.say("G4  --new loop: %d turns | SLICE SCORE %d (sim.play.SCORE_NEW %d) div %s"
          % (len(obs_new), sc_new, soplay.SCORE_NEW, div_new))
    R.say("    units_ours (30) %s" % uo_new[:TURNS])
    R.say("    n_bases    (30) %s" % nb_new[:TURNS])
    R.gate("G4 --new units_ours golden 30/30",
           len(obs_new) == LOOP_TURNS and uo_new[:TURNS] == GOLDEN_UO
           and bo_new[:TURNS] == GOLDEN_BO and nb_new[:TURNS] == soplay.GOLDEN_NB
           and yr_new[:TURNS] == list(range(2151, 2181))
           and sc_new == soplay.SCORE_NEW == 30 and div_new is None,
           "--new (B58 start image + B65 recorded expansion + the same B66 human slot) gives "
           "units_ours == GOLDEN_UO 30/30, n_bases == GOLDEN_NB 30/30, bases_ours all 1: "
           "SLICE SCORE 30 == SCORE_NEW, div None")

    # ---------------- G5: 50-turn event decomposition + B60 cross-check ----------------
    hev = [e for e in sav["trace"]["events"] if e["faction"] == HUMAN]
    builds = [e["turn"] for e in hev if e["kind"] == "complete"]
    losses = [e["turn"] for e in hev if e["kind"] == "loss"]
    kinds_h = Counter(e["kind"] for e in hev)
    b0 = next((e for e in hev if e["kind"] == "complete"), None)
    rows_m, events_m, final_m = simulate(st, pinfo["price"],
                                         recorded_loss_rounds(gs), turns=LOOP_TURNS)
    model_units = [r["units"] for r in rows_m]
    m_builds = [(e["round"], e["storage_after"], e["d0"])
                for e in events_m if e["kind"] == "build"]
    l_builds = [(e["turn"], e["storage_after"], e["income"])
                for e in hev if e["kind"] == "complete"]
    m_losses = [(e["round"], e["total_after"], e["homed_after"])
                for e in events_m if e["kind"] == "loss"]
    l_losses = [(e["turn"], e["total_after"], e["homed_after"])
                for e in hev if e["kind"] == "loss"]
    R.say("")
    R.say("G5  human events (50-turn sav): kinds %s | builds (0-based rounds) %s | losses %s"
          % (dict(kinds_h), builds, losses))
    if b0:
        R.say("    first complete: round %d base %r item %d tile %s created %s "
              "storage %d + income %d - price %d -> %d (record_len %d, pending %d->%d)"
              % (b0["turn"], b0["base"], b0["item"], b0["tile"], b0["created"],
                 b0["storage_before"], b0["income"], b0["price"], b0["storage_after"],
                 b0["record_len"], b0["pending_before"], b0["pending_after"]))
    R.say("    loop units_ours (50) %s | B60 standalone %s"
          % (uo_sav, model_units))
    R.say("    builds (round, storage_after, income/d0) loop %s == standalone %s | "
          "losses (round, total, homed) loop %s == standalone %s"
          % (l_builds, m_builds, l_losses, m_losses))
    R.gate("G5 50-turn events + B60 cross-check",
           builds == [23, 28, 32, 37, 41, 46] and losses == [17, 18, 19]
           and dict(kinds_h) == {"complete": 6, "loss": 3}
           and b0 is not None and b0["base"] == "University Base" and b0["item"] == 2
           and b0["tile"] == [28, 42] and b0["created"] == [28, 42, 2, HUMAN, 0]
           and b0["storage_before"] == 7 and b0["income"] == 2 and b0["price"] == 9
           and b0["storage_after"] == 0 and b0["record_len"] == 52
           and b0["pending_before"] == 1 and b0["pending_after"] == 0
           and uo_sav == model_units and len(model_units) == LOOP_TURNS
           and l_builds == m_builds and l_losses == m_losses
           and final_m["total"] == 9 and final_m["homed"] == 3,
           "human slot events over 50 turns: 6 complete at 0-based rounds 23,28,32,37,41,46 "
           "(first: storage 7 + income 2 - price 9 = 0, a 52-B record [x28,y42,type2,owner3,"
           "order0], queue pending 1->0) and 3 loss at rounds 17,18,19 (0-based; 1-based "
           "turns 18-20, 24,29,33,38,42,47); the loop matches the B60 standalone model on "
           "units_ours 50/50, per-build (round, storage_after, d0) and per-loss (round, "
           "total_after, homed_after); final 9 units (3 homed)")

    # ---------------- G6: rivals fail on the printed scores ----------------
    from . import ai as soai
    from . import headless as sohead
    obs_noh = soplay.trace_obs(soplay.play(
        "sav", turns=LOOP_TURNS, human_model_fn=rival_none)["snaps"])
    sc_noh, div_noh = soplay.score(obs_noh, gobs)
    obs_p1 = soplay.trace_obs(soplay.play(
        "sav", turns=LOOP_TURNS, human_model_fn=rival_price1)["snaps"])
    sc_p1, div_p1 = soplay.score(obs_p1, gobs)
    obs_ph = soplay.trace_obs(soplay.play(
        "sav", turns=LOOP_TURNS, human_model_fn=rival_prodhomed)["snaps"])
    sc_ph, div_ph = soplay.score(obs_ph, gobs)
    snaps_pod = []
    res_pod = soai.simulate(SAV, soplay.DEFAULT_MAP, soplay.DEFAULT_RULES, LOOP_TURNS,
                            snapshots=snaps_pod)
    for s in snaps_pod:
        s["human"] = res_pod["world"].sv.own_player
    sc_pod, div_pod = soplay.score(soplay.trace_obs(snaps_pod), gobs)
    sv0 = sosave.parse(SAV)
    _isv, _ieng, idle_state, _ib = sohead.simulate(SAV, soplay.DEFAULT_MAP,
                                                   soplay.DEFAULT_RULES, 30)
    obs_idle = [{"turn": h["round"], "year": h["year"], "n_bases": sv0.n_bases,
                 "bases_ours": sum(1 for b in sv0.bases if b["fac"] == HUMAN),
                 "units_ours": sum(1 for u in sv0.units if u["owner"] == HUMAN)}
                for h in idle_state["history"]]
    sc_idle, div_idle = soplay.score(obs_idle, gobs)
    R.say("")
    R.say("G6  rivals: no-slot %d (div %s); price+1 %d (div %s); produced-homed %d "
          "(div %s); pod-scan loop %d (div %s); idle headless %d (div %s)"
          % (sc_noh, div_noh and (div_noh["turn"], div_noh["field"]),
             sc_p1, div_p1 and (div_p1["turn"], div_p1["field"]),
             sc_ph, div_ph and (div_ph["turn"], div_ph["field"]),
             sc_pod, div_pod and (div_pod["turn"], div_pod["field"]),
             sc_idle, div_idle and (div_idle["turn"], div_idle["field"])))
    R.gate("G6 rivals fail",
           sc_noh == RIVAL_NONE_SCORE
           and div_noh == {"turn": 18, "field": "units_ours", "sim": 6, "golden": 5}
           and sc_p1 == RIVAL_PRICE1_SCORE
           and div_p1 == {"turn": 24, "field": "units_ours", "sim": 3, "golden": 4}
           and sc_ph == RIVAL_PRODHOM_SCORE
           and div_ph == {"turn": 29, "field": "units_ours", "sim": 4, "golden": 5}
           and sc_pod == RIVAL_PODSCAN_SCORE
           and div_pod == {"turn": 4, "field": "n_bases", "sim": 20, "golden": 18}
           and sc_idle == RIVAL_IDLE_SCORE
           and len({sc_sav, sc_noh, sc_p1, sc_ph, sc_pod, sc_idle}) == 6,
           "every rival prints a distinct lower score: no human slot 17 (turn 18 "
           "units_ours 6 vs 5), price+1 23 (turn 24 3 vs 4), produced-homed 28 (turn 29 4 "
           "vs 5), pod-scan loop 3 (turn 4 n_bases 20 vs 18), idle headless 6; model 30")

    # ---------------- G7: determinism ----------------
    sav2 = soplay.play("sav", turns=LOOP_TURNS, human_model_fn=human_model)
    obs_sav2 = soplay.trace_obs(sav2["snaps"])
    hev2 = [e for e in sav2["trace"]["events"] if e["faction"] == HUMAN]
    p1 = {"obs": obs_sav, "human_events": hev}
    p2 = {"obs": obs_sav2, "human_events": hev2}
    blob1 = json.dumps(p1, sort_keys=True, separators=(",", ":"))
    blob2 = json.dumps(p2, sort_keys=True, separators=(",", ":"))
    d1 = hashlib.sha256(blob1.encode()).hexdigest()[:16]
    d2 = hashlib.sha256(blob2.encode()).hexdigest()[:16]
    R.say("")
    R.say("G7  determinism digest %s / %s (%d B observables + human events, two builds)"
          % (d1, d2, len(blob1)))
    R.gate("G7 determinism",
           d1 == d2 and blob1 == blob2 and len(obs_sav2) == LOOP_TURNS
           and hev2 == hev,
           "two in-process 50-turn --sav builds produce identical observables and human "
           "events (digest %s x2)" % d1)

    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        R.say("FAIL B66: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc = 1
    else:
        R.say("PASS B66: %d/%d gates  digest %s" % (n_ok, n_all, d1))
        rc = 0
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return rc


def main(argv=None):
    out = os.environ.get("B66_OUT") or EVID
    return accept(out_path=out)


if __name__ == "__main__":
    sys.exit(main())

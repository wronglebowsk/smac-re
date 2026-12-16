"""sim.ai - rung B44: the AI TURN LOOP (BUILD_SPINE.md §B44).

P4's capability slice: 50 turns headless with NO player input. The loop is built
from the settled legs, not from new laws:

  * the round walk is B3 (sim.turn): press TURN COMPLETE, the engine walks the
    remaining faction slots, bumps the year, lands on the human phase;
  * the human phase (slot 3) takes ZERO actions - no orders, no builds, no
    research (the "no player input" contract);
  * EXPANSION for every AI faction: a Colony Pod (identified by the save's own
    512x52 design table, name at slot 0) runs B14's hub scan (scan_esi), the
    dispatch table (dispatch_leg), the pod walk (walk_target + a declared
    2-tile step), the B13 founder dispatch (hubfound.dispatch, own-tile-gated
    and second-gate-gated) and the B10 ledger; a founded base carries the B35
    founder facility signature in its +0x8c bitmap;
  * BUILD for every AI base: an empty queue (pending 0) queues the policy item
    (B11 Queue.insert + clear_cursor); the per-round visit is B12's
    production.visit (gate storage+income>=price, PAY, CREATE a 52-B unit
    record at the base tile, POP one keeping the stale tail). The price is the
    RECORDED per-visit price parsed out of evidence/
    trace_m56_build_20261026_145157.jsonl for head 2 (=9; never a recomputed
    price_of), and the alpha #UNITS cost for the Colony Pod head 0 (declared);
  * RESEARCH for every AI faction: the M99 per-base accrual (raw = SUM
    base+0x104, scaled = (clamp(mult,-5,5)+10)*raw*10, remainder at block
    +0x3d8, param_2 = scaled//100) feeds the faction block's advance
    accumulator +0x3c8 against its threshold +0x3d0; a discovery fires iff
    threshold <= acc, zeroes the acc, advances the tech index (+0x1ac) and
    invalidates the threshold memo (-1, M98);
  * ECONOMY is B4/B29: every round per faction energy_next = max(0, energy +
    gross - upkeep), gross = SUM base+0xfc, upkeep from the derived item table.

`python3 -u -m sim.ai` prints `PASS B44: 8/8 gates  digest <hex>`, writes
evidence/b44_ai.txt and prints the per-faction action-count table.
NO /proc, NO gdb, NO Wine, NO game-binary load.
"""
import argparse
import hashlib
import json
import os
import struct
import sys
from collections import Counter

from . import base as sobase
from . import economy as soecon
from . import hubfound as sohub
from . import itemtable as soitem
from . import map as somap
from . import podscan as sops
from . import production as soprod
from . import queue as soq
from . import rules as sorules
from . import save as sosave
from . import turn as soturn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_SAV = os.path.join(ROOT, "programs", "saves", "m54b_clean.SAV")
DEFAULT_MAP = os.path.join(ROOT, "programs", "maps", "planet.MP")
DEFAULT_RULES = os.path.join(ROOT, "data", "alpha.json")
TRACE_M56 = os.path.join(ROOT, "evidence", "trace_m56_build_20261026_145157.jsonl")
TRACE_M30 = os.path.join(ROOT, "evidence", "m30_turn_trace.jsonl")
GOLDEN_M289 = os.path.join(ROOT, "evidence", "m289_gdb_raw.log")
EVID_M44D = os.path.join(ROOT, "evidence", "m44d_idle.json")
EVID = os.path.join(ROOT, "evidence", "b44_ai.txt")
TURNS = 50

# --- base record / faction block geometry (all settled: M285/M324/M325/M98/M99) ---
PENDING_OFF = soq.PENDING_OFF              # 0x4c
HEAD_OFF = soq.HEAD_OFF                    # 0x50
SLOTS_IN_RECORD = soq.SLOTS_IN_RECORD      # 10
STORAGE_OFF = 0x40
D0_OFF = 0xD0
GROSS_OFF = 0xFC
B104_OFF = 0x104
BLOCK_A_OFF = 812                          # M324: block A IS the 8 faction blocks
BLK_STRIDE = 8380                          # 0x20bc
OFF_ENERGY = 0x220                         # M325
OFF_MULT = 0x274                           # 0x94d6a4 research multiplier (M99/M100)
OFF_ACC = 0x3C8                            # 0x94d7f8 advance accumulator (M98)
OFF_THR = 0x3D0                            # 0x94d800 advance threshold (M98)
OFF_REM = 0x3D8                            # 0x94d808 scaled remainder (M99)
OFF_TECH = 0x1AC                           # tech under research (M46e)
DESIGN_STRIDE = 52                         # the save's own 512x52 design table
DESIGN_BLOCK = 26624 + 4096                # ... the 26,624 block before the 4,096 one
FOUNDER_SIG = (1, 3, 6, 7, 26)             # B35: founder facility grant signature
HUMAN_IDLE = "no player input"
POLICY_ITEMS = {0: "Colony Pod", 2: "Scout Patrol"}


def _i32(b, off):
    return struct.unpack_from("<i", b, off)[0]


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def design_name(data, table_off, t):
    """One design name out of the save's own 512x52 type table (32-B NUL string)."""
    if t < 0 or t >= 512:
        return ""
    rec = data[table_off + DESIGN_STRIDE * t:table_off + DESIGN_STRIDE * (t + 1)]
    return rec[:32].split(b"\0")[0].decode("latin-1")


def recorded_price(trace_path=TRACE_M56):
    """The recorded per-visit price for head 2, parsed from the B12 fixture."""
    for ln in open(trace_path, encoding="utf-8"):
        if not ln.strip():
            continue
        r = json.loads(ln)
        if r.get("event") != "round_before":
            continue
        for p in r.get("predictions", []):
            if p.get("in_mask") and p.get("head") == 2:
                return int(p["price"])
    return None


def alpha_price(rules):
    """Declared price oracle for queue head 0: alpha #UNITS row 1 ... wait, the save's
    design table slot 0 is the Colony Pod; alpha #UNITS row 1 = "Colony Pod" (row 0 is
    the count line). Field 4 is the mineral cost."""
    rows = rules.section("UNITS")
    for row in rows:
        f = row["fields"]
        if f and f[0] == "Colony Pod":
            return int(f[4])
    return None


class World:
    """The mutable AI-loop state: grid, units, base ledger, faction blocks."""

    def __init__(self, sav_path, map_path, rules_path):
        self.sv = sosave.parse(sav_path)
        self.mp = somap.parse(map_path)
        self.rules = sorules.load(rules_path)
        self.grid = sops.Grid(self.sv)
        self.W, self.H = self.sv.width, self.sv.height
        self.design_off = self.sv.units_pred - DESIGN_BLOCK
        d = self.sv.data
        self.bases = []
        for i in range(self.sv.n_bases):
            off = self.sv.bases_off + sosave.BASE_LEN * i
            rec = d[off:off + sosave.BASE_LEN]
            b = sobase.decode(d, off, i)
            ub = self.sv.base(i)
            b["x"], b["y"], b["fac"] = ub["x"], ub["y"], ub["fac"]
            b["q"] = soq.Queue(slots=list(struct.unpack_from(
                "<%di" % SLOTS_IN_RECORD, rec, HEAD_OFF)),
                pending=_i32(rec, PENDING_OFF))
            b["d0"] = _i32(rec, D0_OFF)
            b["b104"] = _i32(rec, B104_OFF)
            b["gross"] = _i32(rec, GROSS_OFF)
            self.bases.append(b)
        self.units = [dict(u, target=None) for u in self.sv.units]
        self.energy = [_i32(d, BLOCK_A_OFF + BLK_STRIDE * f + OFF_ENERGY) for f in range(8)]
        self.acc = [_i32(d, BLOCK_A_OFF + BLK_STRIDE * f + OFF_ACC) for f in range(8)]
        self.thr = [_i32(d, BLOCK_A_OFF + BLK_STRIDE * f + OFF_THR) for f in range(8)]
        self.rem = [_i32(d, BLOCK_A_OFF + BLK_STRIDE * f + OFF_REM) for f in range(8)]
        self.mult = [_i32(d, BLOCK_A_OFF + BLK_STRIDE * f + OFF_MULT) for f in range(8)]
        self.tech = [_i32(d, BLOCK_A_OFF + BLK_STRIDE * f + OFF_TECH) for f in range(8)]
        self.techs = [0] * 8
        self.upkeep = soecon.upkeep_table(self.rules)

    def type_name(self, t):
        return design_name(self.sv.data, self.design_off, t)

    def new_base(self, fac, x, y):
        return {"i": len(self.bases), "owner": fac, "x": x, "y": y, "pop": 1,
                "name": "New Base %d" % len(self.bases), "storage": 0, "queue": -39,
                "facilities": list(FOUNDER_SIG), "gross": 0, "b104": 0, "d0": 0,
                "q": soq.Queue(), "off": -1}

    def occupants(self):
        return set((b["x"], b["y"]) for b in self.bases)


def _step_pod(u, tx, ty, W, H, steps=2):
    """DECLARED pod movement fixture: up to `steps` single-tile Manhattan steps toward
    the walk target; X wraps (FUN_00469010), Y is bounds-checked (0x469060)."""
    for _ in range(steps):
        if (u["x"], u["y"]) == (tx, ty):
            break
        dx = (tx - u["x"]) % W
        if dx > W // 2:
            dx -= W
        dy = ty - u["y"]
        if dx == 0 and dy == 0:
            break
        if abs(dx) >= abs(dy):
            u["x"] = (u["x"] + (1 if dx > 0 else -1)) % W
        else:
            u["y"] = clamp(u["y"] + (1 if dy > 0 else -1), 0, H - 1)


def new_counts():
    return [Counter() for _ in range(8)]


def snapshot(w, eng, rnd, events):
    """rung B45: the per-turn observable record (sim/play.py): one dict per round, taken
    AFTER the round's AI phases + economy and the B3 press (so year is the next year).
    Pure reader of the world state - it changes nothing the run computes."""
    facs = {}
    for f in range(8):
        facs[str(f)] = {
            "energy": w.energy[f],
            "bases": sum(1 for b in w.bases if b["owner"] == f),
            "units": sum(1 for u in w.units if u["owner"] == f),
            "techs": w.techs[f], "tech": w.tech[f],
            "queues": {b["name"]: {"pending": b["q"].pending, "head": b["q"].head(),
                                   "live": b["q"].live()}
                       for b in w.bases if b["owner"] == f},
        }
    return {"turn": rnd, "year": eng.year, "cur": eng.cur, "tf": eng.tf,
            "factions": facs,
            "events": [e for e in events if e["turn"] == rnd]}


def simulate(sav_path=None, map_path=None, rules_path=None, turns=TURNS, snapshots=None,
             hooks=None, diplo_hook=None, diplo_end=None, combat_hook=None,
             expansion=None, *, human_hook=None, slot_hook=None, resume=None,
             on_round=None):
    """Play `turns` rounds with no player input. Returns a result dict.
    `snapshots` (rung B45): optional list; one `snapshot()` per round is appended to it.
    `hooks` (rung B53): optional dict with callables "round_start"(w, rnd, events, counts)
    and "round_end"(w, rnd, events, counts) called before the AI phases and before the
    economy each round; default None keeps the B44 run (and its digest) unchanged.
    `diplo_hook` / `diplo_end` (rung B57): optional callables — per AI faction phase after
    RESEARCH `(world, faction, turn, counts, events)` and once per round after the phases
    `(world, turn)` (both None keep the B44/B45 runs byte-identical).
    `combat_hook` (rung B61): optional callable — per AI faction phase AFTER the diplo hook
    `(world, faction, turn, counts, events)` (None keeps every earlier digest identical).
    `expansion` (rung B59): optional object with `apply_round(w, rnd, events, counts)`,
    called once per round before the AI phases; it replaces the B44 pod-scan/walk
    EXPANSION block with the recorded m289 stream (sim.foundparity.RecordedExpansion).
    None keeps the B44 run (and its digest 4c5edb1a92011258) byte-identical.
    `human_hook` (rung B67): optional keyword-only callable
    `(world, human, turn, counts, events)` called once per round at the human press
    BEFORE the AI phases/expansion (None keeps every earlier digest byte-identical;
    the human slot otherwise takes zero actions).
    `slot_hook` (rung B66): optional object with `apply_round(world, rnd, events,
    counts)`, called once per round after `expansion.apply_round`; it is the human
    slot's model (sim.humanparity.HumanSlot). None keeps every earlier digest
    byte-identical."""
    sav_path = sav_path or DEFAULT_SAV
    map_path = map_path or DEFAULT_MAP
    rules_path = rules_path or DEFAULT_RULES
    w = World(sav_path, map_path, rules_path)
    energy0 = list(w.energy)
    price = recorded_price()
    p0 = alpha_price(w.rules)
    prices = {2: price, 0: p0}
    counts = new_counts()
    events = []
    econ_log = []
    research_log = []
    eng = soturn.Engine(w.sv.year, human=w.sv.own_player)
    human = w.sv.own_player
    # B75: optional resume state (sim/checkpoint.py): restores the live World state,
    # counts, accumulated logs, engine (year, cur, tf) and hook state, then continues
    # from `next_round`.  resume=None keeps every earlier digest byte-identical.
    start_rnd = 0
    if resume is not None:
        from . import checkpoint as socp
        socp.restore_run(resume, w, eng, counts, events, econ_log, research_log,
                         expansion, slot_hook)
        start_rnd = int(resume["next_round"])
    # the phases a round runs after the human press: successors of the human slot
    phase = []
    s = human
    for _ in range(len(eng.order)):
        s = eng._successor(s)
        phase.append(s)
    phases_per_round = []
    for rnd in range(start_rnd, turns):
        if hooks and hooks.get("round_start"):
            hooks["round_start"](w, rnd, events, counts)
        if human_hook is not None:
            human_hook(w, human, rnd, counts, events)
        if expansion is not None:
            # B59: the recorded expansion stream (replaces the B44 pod scan/walk block)
            expansion.apply_round(w, rnd, events, counts)
        if slot_hook is not None:
            slot_hook.apply_round(w, rnd, events, counts)   # B66: the human slot's round
        # ---- the AI phases of this round
        for f in phase:
            if f == human:
                continue                           # the human takes NO actions
            # 1. EXPANSION: every colony pod of this faction scans, dispatches, walks/founds
            if expansion is None:
                occ = w.occupants()
                pods = [u for u in w.units if u["owner"] == f
                        and w.type_name(u["type"]) == "Colony Pod"]
                for u in pods:
                    if u.get("target") is not None and \
                            (u["x"], u["y"]) == u["target"]:
                        u["target"] = None                 # the walk order arrived
                    esi = sops.scan_esi(w.grid, u["x"], u["y"], occ)
                    leg = None
                    if esi is not None:
                        flag = sops.msg_gate(0, f, human)   # ds:0x920434 = 0 in solo (B14 G9)
                        leg = sops.dispatch_leg(esi, flag)
                    if leg is not None and leg[0] == "found":
                        rec = sohub.pod_record(f, u["x"], u["y"], u["type"])
                        res = sohub.dispatch(rec, target=(u["x"], u["y"]),
                                             auto_build_flag=flag)
                        if res[0] == "found":
                            _k, fac, x, y = res
                            events.append({"turn": rnd, "faction": f, "kind": "found",
                                           "x": x, "y": y, "esi": esi,
                                           "unit_type": w.type_name(u["type"]),
                                           "count_before": len(w.bases)})
                            w.bases.append(w.new_base(fac, x, y))
                            occ.add((x, y))
                            w.units.remove(u)
                            counts[f]["found"] += 1
                            continue
                    elif leg is not None and leg[0] == "walk":
                        u["target"] = sops.walk_target(u["x"], u["y"], esi, w.W, w.H)
                        counts[f]["walk"] += 1
                        events.append({"turn": rnd, "faction": f, "kind": "walk",
                                       "x": u["x"], "y": u["y"], "esi": esi,
                                       "target": list(u["target"])})
                    elif leg is not None and leg[0] == "continue":
                        counts[f]["continue"] += 1     # keep the order already issued
                    elif leg is not None:
                        counts[f]["msg"] += 1
                    if u.get("target") is not None:
                        tx, ty = u["target"]
                        _step_pod(u, tx, ty, w.W, w.H)
                        if (u["x"], u["y"]) == (tx, ty):
                            u["target"] = None
            # 2. BUILD: every base of this faction queues (if empty) and visits
            for b in w.bases:
                if b["owner"] != f:
                    continue
                q = b["q"]
                if q.pending == 0:
                    item = 0 if b["pop"] <= 1 else 2     # DECLARED policy fixture
                    q.insert(item)
                    q.clear_cursor()
                    counts[f]["queue"] += 1
                    events.append({"turn": rnd, "faction": f, "kind": "queue",
                                   "base": b["name"], "item": item,
                                   "pending": q.pending})
                head = q.head()
                pv = prices.get(head)
                if pv is None:
                    continue
                storage0, income = b["storage"], b.get("d0", 0)
                res = soprod.visit(q, b["x"], b["y"], b["owner"], storage0,
                                   income, pv)
                if res[0] == "pay":
                    _k, storage_after, record, made = res
                    b["storage"] = storage_after
                    w.units.append({"i": len(w.units), "x": b["x"], "y": b["y"],
                                    "type": head, "owner": b["owner"], "flag": 0,
                                    "target": None})
                    counts[f]["complete"] += 1
                    created = (struct.unpack_from("<H", record, 0)[0],
                               struct.unpack_from("<H", record, 2)[0],
                               struct.unpack_from("<H", record, 10)[0],
                               record[14], record[17])
                    events.append({"turn": rnd, "faction": f, "kind": "complete",
                                   "base": b["name"], "item": head,
                                   "tile": [b["x"], b["y"]],
                                   "record_len": len(record),
                                   "created": list(created),
                                   "storage_before": storage0, "income": income,
                                   "price": pv, "storage_after": storage_after,
                                   "pending_before": q.pending + 1,
                                   "pending_after": q.pending,
                                   "slots": list(q.slots[:4])})
            # 3. RESEARCH: the M99 accrual into +0x3c8 against +0x3d0
            raw = sum(b.get("b104", 0) for b in w.bases if b["owner"] == f)
            if raw > 0:
                acc0, rem0, thr0 = w.acc[f], w.rem[f], w.thr[f]
                mult = clamp(w.mult[f], -5, 5)
                scaled = (mult + 10) * raw * 10
                rem = rem0 + scaled % 100
                if rem > 99:
                    scaled += 100
                    rem -= 100
                param = scaled // 100
                w.rem[f] = rem
                if param > 0:
                    w.acc[f] = acc0 + param
                disc = (thr0 >= 0 and thr0 <= w.acc[f])
                tech_idx = w.tech[f]
                if disc:
                    w.acc[f] = 0
                    w.tech[f] = tech_idx + 1
                    w.thr[f] = -1                      # M98 memo invalidation
                    w.techs[f] += 1
                    counts[f]["discover"] += 1
                    events.append({"turn": rnd, "faction": f, "kind": "discover",
                                   "tech_index": tech_idx,
                                   "acc_before": acc0, "threshold": thr0})
                research_log.append({"turn": rnd, "faction": f, "raw": raw,
                                     "mult": mult, "param": param, "rem": rem,
                                     "acc_before": acc0, "acc_after": w.acc[f],
                                     "threshold": thr0, "discover": disc})
            # 4. DIPLOMACY (rung B57): optional hook, one call per AI faction phase
            if diplo_hook is not None:
                diplo_hook(w, f, rnd, counts, events)
            # 5. COMBAT (rung B61): optional hook, one call per AI faction phase
            if combat_hook is not None:
                combat_hook(w, f, rnd, counts, events)
        if hooks and hooks.get("round_end"):
            hooks["round_end"](w, rnd, events, counts)
        # ---- the round ends: optional diplomacy upkeep tick (B57), then B4/B29 economy
        if diplo_end is not None:
            diplo_end(w, rnd)
        for f in range(8):
            fr = soecon.faction_round(f, w.bases, w.upkeep)
            before = w.energy[f]
            after = soecon.apply_round(before, fr["net"])
            w.energy[f] = after
            econ_log.append({"turn": rnd, "faction": f, "gross": fr["gross"],
                             "upkeep": fr["upkeep"], "net": fr["net"],
                             "n_bases": fr["n_bases"], "before": before,
                             "after": after})
        # ---- the B3 round walk
        seq = eng.press()
        phases_per_round.append(sorted(set(s[0] for s in seq)))
        if snapshots is not None:
            snapshots.append(snapshot(w, eng, rnd, events))
        if on_round is not None:
            on_round(w, eng, rnd, counts, events, econ_log, research_log,
                     expansion, slot_hook)
    res = {"world": w, "counts": counts, "events": events, "econ": econ_log,
           "research": research_log, "engine": eng, "price": price,
           "alpha_price0": p0, "turns": turns, "energy0": energy0,
           "phases": phases_per_round, "price_parsed": price,
           "energy_block": [struct.unpack_from(
               "<i", w.sv.data, BLOCK_A_OFF + BLK_STRIDE * f + OFF_ENERGY)[0]
               for f in range(8)]}
    return res


def run_digest(res):
    """Canonical digest of the run's observable log (events + counts + economy +
    research), independent of object identity and dict order."""
    w = res["world"]
    payload = {
        "turns": res["turns"],
        "counts": {str(f): dict(sorted(res["counts"][f].items())) for f in range(8)},
        "events": res["events"],
        "econ": res["econ"],
        "research": res["research"],
        "final": {"energy": w.energy, "bases": len(w.bases),
                  "units": len(w.units), "techs": w.techs},
    }
    blob = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode()).hexdigest()[:16], blob


class Report:
    def __init__(self):
        self.lines = []
        self.gates = []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def accept(out_path=EVID):
    R = Report()
    R.say("B44  AI turn loop: expansion (B14 scan + B13 dispatch + B10 ledger + B35 grant),")
    R.say("     build (B11 queue + B12 completion), research (M99 accrual + M98 threshold);")
    R.say("     50 turns headless, no player input")
    res = simulate()
    w = res["world"]
    counts = res["counts"]
    events = res["events"]
    eng = res["engine"]
    T = res["turns"]

    # ---------------- G0: the recorded oracles parsed ----------------
    m30 = [json.loads(l) for l in open(TRACE_M30, encoding="utf-8") if l.strip()]
    golden = sops.golden_founds(GOLDEN_M289)
    gcounts = [g[3] for g in golden]
    m44d = json.load(open(EVID_M44D, encoding="utf-8"))
    price = res["price_parsed"]
    p0 = res["alpha_price0"]
    R.say("")
    R.say("G0  recorded oracles: m30 rows %d, m289 foundings %d (cnt %s), m56 head-2 price %s, "
          "m44d rounds %d" % (len(m30), len(golden), gcounts, price,
                              len(m44d.get("rounds", []))))
    R.say("    save: year %d bases %d units %d human %d; design table at %d (slot0 %r, "
          "slot2 %r); alpha Colony Pod cost %s"
          % (w.sv.year, w.sv.n_bases, w.sv.n_units, w.sv.own_player, w.design_off,
             w.type_name(0), w.type_name(2), p0))
    R.gate("G0 recorded oracles",
           len(m30) == 67 and len(golden) == 7 and gcounts == [18, 19, 20, 20, 21, 22, 23]
           and price == 9 and len(m44d.get("rounds", [])) > 0
           and w.sv.year == 2150 and w.sv.n_bases == 18 and w.type_name(0) == "Colony Pod"
           and p0 == 8, "m30 67 rows; m289 7 foundings cnt [18,19,20,20,21,22,23]; head 2 price %s; "
           "design slot 0 = Colony Pod; alpha cost %s" % (price, p0))

    # ---------------- G1: the round walk (B3 parity + the 50-turn run) ----------------
    rec = [(r["cur"], r["tf"], r["year"]) for r in m30]
    body = rec[1:]
    tf0 = [i for i, s in enumerate(rec) if s[1] == 0]
    cycles = len(tf0) - 1
    e3 = soturn.Engine(rec[0][2])
    emitted = []
    for _ in range(cycles):
        emitted.extend(e3.press())
    matched, missing, _used = soturn.match(emitted, body)
    n_match = (1 if e3.state() and rec[0] == (soturn.HUMAN, 0, rec[0][2]) else 0) + matched
    R.say("")
    R.say("G1  m30 replay through sim.turn: matched %d/%d rows (cycles %d, emitted %d)"
          % (n_match, len(rec), cycles, len(emitted)))
    R.say("    run: %d presses, year %d -> %d, final (cur, tf) = (%d, %d), phases/round %s"
          % (T, w.sv.year, eng.year, eng.cur, eng.tf,
             "all 8 slots" if all(p == list(range(8)) for p in res["phases"])
             else res["phases"][:2]))
    R.gate("G1 round walk",
           n_match == len(rec) and len(missing) == 0 and eng.year - w.sv.year == T
           and (eng.cur, eng.tf) == (w.sv.own_player, 0)
           and all(p == list(range(8)) for p in res["phases"]),
           "B3 trace %d/%d; %d turns, year %d->%d, every round walks all 8 slots"
           % (n_match, len(rec), T, w.sv.year, eng.year))

    # ---------------- G2: human idle + per-faction action counts ----------------
    kinds = ["found", "walk", "continue", "msg", "queue", "complete", "discover"]
    R.say("")
    R.say("PER-FACTION ACTION COUNTS over %d turns (human = slot %d, NO player input):"
          % (T, w.sv.own_player))
    R.say("  fac  " + " ".join("%8s" % k for k in kinds) + "   bases  units  energy")
    for f in range(8):
        nb = sum(1 for b in w.bases if b["owner"] == f)
        nu = sum(1 for u in w.units if u["owner"] == f)
        R.say("  %3d  " % f + " ".join("%8d" % counts[f].get(k, 0) for k in kinds)
              + "   %5d  %5d  %6d" % (nb, nu, w.energy[f]))
    human_acts = sum(counts[w.sv.own_player].values())
    ai_active = [f for f in range(8) if f != w.sv.own_player
                 and any(counts[f].get(k, 0) for k in kinds)]
    R.gate("G2 human idle",
           human_acts == 0 and len(ai_active) == 6
           and sum(counts[f].get("queue", 0) for f in ai_active) >= T,
           "human actions %d; %d AI factions acted; human base pop %d"
           % (human_acts, len(ai_active),
              [b["pop"] for b in w.bases if b["owner"] == w.sv.own_player][0]))

    # ---------------- G3: expansion law (self-argmax + founder signature + golden) --------
    founds = [e for e in events if e["kind"] == "found"]
    walks_n = sum(counts[f].get("walk", 0) for f in range(8))
    # count-strict ledger replay over the recorded golden foundings (B14 G8's law)
    occ0 = set((w.sv.base(i)["x"], w.sv.base(i)["y"]) for i in range(w.sv.n_bases))
    gold_hits, gold_loses, gold_cnts = [], [], []
    cnt = w.sv.n_bases
    for ln in open(GOLDEN_M289, encoding="utf-8"):
        wds = ln.split()
        if not wds:
            continue
        if wds[0] == "FOUND" and len(wds) >= 6 and wds[1] == "ret=0x4ccbe2":
            d = dict(kv.split("=", 1) for kv in wds[2:])
            fac, x, y, c = int(d["fac"]), int(d["x"]), int(d["y"]), int(d["cnt"])
            gold_cnts.append(c)
            if c != cnt:
                gold_loses.append("cnt%d!=%d" % (c, cnt))
            if sops.scan_esi(w.grid, x, y, occ0) == 0:
                gold_hits.append((fac, x, y))
            else:
                gold_loses.append("fac%d(%d,%d)" % (fac, x, y))
            occ0.add((x, y))
            cnt += 1
        elif wds[0] == "DESTROY" and len(wds) >= 2:
            d = dict(kv.split("=", 1) for kv in wds[1:])
            if int(d["cnt"]) != cnt:
                gold_loses.append("destroy cnt%d!=%d" % (int(d["cnt"]), cnt))
            cnt -= 1
    sig_ok = (set(FOUNDER_SIG) == {1, 3, 6, 7, 26}
              and all(set(b["facilities"]) == {1, 3, 6, 7, 26}
                      for b in w.bases[w.sv.n_bases:]))
    pod_ok = all(e["unit_type"] == "Colony Pod" for e in founds)
    chain_ok = all(e["count_before"] == w.sv.n_bases + i for i, e in enumerate(founds))
    R.say("")
    R.say("G3  foundings in run: %d (all esi==0: %s, all from a Colony Pod: %s); golden m289 "
          "7 foundings self-argmax %d/7 (pre-op counts %s, ledger %d->%d, %s); "
          "founder sig %s"
          % (len(founds), all(e["esi"] == 0 for e in founds), pod_ok, len(gold_hits),
             gold_cnts, w.sv.n_bases, cnt, "ok" if not gold_loses else gold_loses,
             sig_ok))
    R.say("    founds: " + ", ".join("t%d fac%d (%d,%d)" % (e["turn"], e["faction"],
                                                            e["x"], e["y"])
                                     for e in founds[:12]))
    R.gate("G3 expansion law",
           len(founds) >= 1 and len(founds) < len(events) and chain_ok and pod_ok
           and gold_cnts == [18, 19, 20, 20, 21, 22, 23] and cnt == 23
           and all(e["esi"] == 0 for e in founds)
           and len(gold_hits) == 7 and not gold_loses and sig_ok,
           "%d founds at esi==0 from Colony Pods, ledger count-strict; golden %d/7 "
           "self-argmax pre-op counts %s ledger 18->%d; founder signature {1,3,6,7,26} "
           "on every new base" % (len(founds), len(gold_hits), gold_cnts, cnt))

    # ---------------- G4: build law (recorded trace fit + loop completions) ----------------
    rounds, created, recorded, _ma = soprod.replay(TRACE_M56)
    r0 = sorted(created.get(0, set()))
    later = sum(len(created.get(r, set())) for r in rounds if r != 0)
    _r2, created_noinc, _rec2, _ma2 = soprod.replay(TRACE_M56, income_term=False)
    noinc_arr = sorted(created_noinc.get(0, set()))
    comps = [e for e in events if e["kind"] == "complete"]
    comp_ok = all(e["storage_before"] + e["income"] >= e["price"]
                  and e["storage_after"] == e["storage_before"] + e["income"] - e["price"]
                  and e["pending_after"] == e["pending_before"] - 1
                  for e in comps)
    rec_ok = all(e["record_len"] == sosave.UNIT_LEN
                 and e["created"] == [e["tile"][0], e["tile"][1], e["item"],
                                      e["faction"], 0]
                 for e in comps)
    units_ok = len(w.units) == w.sv.n_units - len(founds) + len(comps)
    price_ok = all(e["price"] == (price if e["item"] == 2 else p0) for e in comps)
    queues = [e for e in events if e["kind"] == "queue"]
    q_ok = all(e["pending"] == 1 for e in queues)
    R.say("")
    R.say("G4  recorded m56 fit: r0 arrival %s (recorded %s), r1..r9 arrivals %d, "
          "no-income rival r0 %s" % (r0, sorted(recorded.get(0, {}).keys()), later,
                                     noinc_arr))
    R.say("    loop: %d queued (pending 1 each: %s), %d completions (gate/pay/pop ok: %s, "
          "record 52 B + fields == B12: %s, unit array %d == %d-%d+%d: %s, price 2->%s "
          "0->%s: %s)"
          % (len(queues), q_ok, len(comps), comp_ok, rec_ok, len(w.units),
             w.sv.n_units, len(founds), len(comps), units_ok, price, p0, price_ok))
    R.gate("G4 build law",
           r0 == [(29, 42, 2, 3, 0)] and later == 0 and not noinc_arr
           and len(comps) == 52 and comp_ok and rec_ok and units_ok and price_ok and q_ok,
           "recorded r0 (29,42,2,3,0) only; no-income rival reproduces 0; "
           "%d loop completions gate+pay+pop+52-B record; price 9 (parsed) / 8 (alpha)"
           % len(comps))

    # ---------------- G5: research law ----------------
    rl = res["research"]
    acc_ok = all(r["acc_after"] == (0 if r["discover"] else r["acc_before"] + r["param"])
                 for r in rl)
    # the iff law: for every nonnegative threshold a discovery fires exactly when the
    # accrued total reaches it; a -1 memo (M98 invalidation, aab70 recompute UNMODELED)
    # suppresses discovery until the recompute is modelled (declared).
    iff_ok = all(r["discover"] == (r["threshold"] >= 0
                                   and r["acc_before"] + r["param"] >= r["threshold"])
                 for r in rl)
    disc = [e for e in events if e["kind"] == "discover"]
    tech_rows = w.rules.section("TECHNOLOGY")
    R.say("")
    R.say("G5  research rows %d, discoveries %d: %s"
          % (len(rl), len(disc),
             ", ".join("t%d fac%d %s" % (e["turn"], e["faction"],
                                         tech_rows[e["tech_index"]]["fields"][0]
                                         if 0 <= e["tech_index"] < len(tech_rows)
                                         else "?") for e in disc)))
    R.gate("G5 research law",
           len(disc) >= 1 and acc_ok and iff_ok,
           "acc += param (M99 scaled/100, rem at +0x3d8); discovery iff threshold>=0 and "
           "acc>=threshold (-1 memo suppresses); acc zeroed after discovery; %d discoveries"
           % len(disc))

    # ---------------- G6: economy law ----------------
    econ = res["econ"]
    econ_ok = all(r["after"] == max(0, r["before"] + r["gross"] - r["upkeep"])
                  and r["after"] >= 0 and r["net"] == r["gross"] - r["upkeep"]
                  for r in econ)
    init_ok = (res["energy0"] == res["energy_block"]
               and all(econ[f]["before"] == res["energy0"][f] for f in range(8)))
    n_rows = len(econ)
    gross_nz = sum(1 for r in econ if r["gross"] > 0)
    up_nz = sum(1 for r in econ if r["upkeep"] > 0)
    R.say("")
    R.say("G6  economy rows %d (8 x %d), gross>0 %d, upkeep>0 %d; energy0 == block A "
          "0x220: %s %s; energy end %s"
          % (n_rows, T, gross_nz, up_nz, init_ok, res["energy0"], w.energy))
    R.gate("G6 economy law",
           n_rows == 8 * T and econ_ok and init_ok and gross_nz > 0 and up_nz > 0,
           "energy_next = max(0, before+gross-upkeep) on %d rows; energy0 read from "
           "block A +0x220; gross = SUM base+0xfc, upkeep B29 table" % n_rows)

    # ---------------- G7: rivals fail on the printed numbers ----------------
    # measure each rival on the same run's numbers
    walk_ev = [e for e in events if e["kind"] == "walk"]
    r_walk = len(walk_ev)
    r_walk_ok = all(e["esi"] >= 9 for e in walk_ev) and r_walk == walks_n
    _r, created_noinc2, _a, _b = soprod.replay(TRACE_M56, income_term=False)
    r_noinc = len(created_noinc2.get(0, set()))   # 0 arrivals, vs model 1
    r_eager = sum(1 for r in rl if not r["discover"] and r["threshold"] >= 0)
    # a human-driven rival: the human owns 1 base and 6 units -> would act
    human_units = [u for u in w.units if u["owner"] == w.sv.own_player]
    R.say("")
    R.say("G7  rivals: walk-as-found would found %d times at tiles whose scan returned "
          "esi>=9 (%s, model founds 0 there); no-income-term completion reproduces %d of "
          "the recorded r0 arrivals (model 1); eager-discover rival fires on %d rows "
          "below/with-invalid threshold (model 0); human-driven rival has %d units to act "
          "(model human actions 0)"
          % (r_walk, r_walk_ok, r_noinc, r_eager, len(human_units)))
    R.gate("G7 rivals fail",
           r_walk > 0 and r_walk_ok and r_noinc == 0 and r_eager > 0
           and len(human_units) > 0 and human_acts == 0,
           "each rival scores differently on the printed numbers")

    # ---------------- G8: determinism (two runs, identical digest) ----------------
    d1, blob1 = run_digest(res)
    res2 = simulate()
    d2, blob2 = run_digest(res2)
    R.say("")
    R.say("digest %s / %s  (%d B observable log)" % (d1, d2, len(blob1)))
    R.gate("G8 determinism",
           d1 == d2 and blob1 == blob2,
           "two full runs give the identical digest %s" % d1)

    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        R.say("FAIL B44: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc = 1
    else:
        R.say("PASS B44: %d/%d gates  digest %s" % (n_ok, n_all, d1))
        rc = 0
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return rc


def main(argv=None):
    global DEFAULT_SAV, DEFAULT_MAP, DEFAULT_RULES
    ap = argparse.ArgumentParser(prog="sim.ai")
    ap.add_argument("--sav", default=DEFAULT_SAV)
    ap.add_argument("--map", dest="map_path", default=DEFAULT_MAP)
    ap.add_argument("--rules", default=DEFAULT_RULES)
    ap.add_argument("--turns", type=int, default=TURNS)
    ap.add_argument("--out", default=EVID)
    a = ap.parse_args(argv)
    DEFAULT_SAV, DEFAULT_MAP, DEFAULT_RULES = a.sav, a.map_path, a.rules
    return accept(a.out)


if __name__ == "__main__":
    sys.exit(main())

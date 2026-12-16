"""sim.orderplay - rung B67 (slice P26): human order injection in sim.play.

Accept: python3 -u -m sim.orderplay -> PASS B67: n/n gates  digest <hex>
        writes evidence/b67_orderplay.txt + evidence/b67_plan.json

A smac-order-plan/1 JSON document gives the human slot (own_player 3) per-turn unit
orders (move_to / terraform) executed through the B54 sim.orders.OrderUnit layer inside
the B44/B59 turn loop (sim.ai.simulate human_hook, called once per round at the human
press before the AI phases).  The no-orders run (plan=None, human_hook=None) stays
byte-identical to the shipped traces.

  {"schema": "smac-order-plan/1",
   "orders": [{"turn": 0, "unit": 0, "order": "move_to", "dest": [36, 42]},
              {"turn": 0, "unit": 1, "order": "terraform", "mode": 0}]}

`unit` is the ordinal in the faction's (i,x,y)-sorted unit list.  move_to requires a
dest in bounds with the same (x+y)%2 parity as the unit's tile (STEP_TABLE preserves
parity).  terraform mode is an alpha #TERRAIN index 0..19, executed on the unit's own
tile through the B47 +2 work/round ladder.

NO /proc, NO gdb, NO Wine, NO game-binary load.
"""
import hashlib
import json
import os
import struct
import sys

from . import orders as O
from . import terrain as T

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b67_orderplay.txt")
PLAN_EVID = os.path.join(ROOT, "evidence", "b67_plan.json")
SCHEMA = "smac-order-plan/1"
ALLOWED_ORDERS = ("move_to", "terraform")
HUMAN_TILE = (28, 42)
PINS = {"sav": "74d0f44ab9b9290b", "map": "24b1a6b018f0aadd",
        "rules": "bac04f33eb692085", "golden": "0af0c4bdce180038"}
B45_NEW_PIN = "c3d0bb8416f0f16f"      # shipped --new 50-turn trace (evidence/b59_play.txt:44)
B45_SAV_PIN = "2d24f3c11964dcc9"      # shipped --sav 50-turn trace (evidence/b59_play.txt:42)
ANCHOR_PLAN = "0000000000000000"      # pinned digest of the plan run (filled from measure)
PLAN = {"schema": SCHEMA, "orders": [
    {"turn": 0, "unit": 0, "order": "move_to", "dest": [36, 42]},
    {"turn": 0, "unit": 1, "order": "terraform", "mode": 0},
    {"turn": 2, "unit": 2, "order": "move_to", "dest": [22, 42]},
]}
EXPECT_MOVES = {0: (36, 42), 7: (22, 42)}      # cid -> final tile in PLAN
EXPECT_UNMOVED = {3: (28, 42), 11: (28, 42), 15: (28, 42), 21: (28, 42)}


class PlanError(ValueError):
    pass


def plan_sha16(plan):
    blob = json.dumps(plan, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


def fixture_plan():
    return json.loads(json.dumps(PLAN))


def load_plan(path):
    try:
        with open(path, encoding="utf-8") as fh:
            plan = json.load(fh)
    except (OSError, ValueError) as exc:
        raise PlanError("unreadable plan %s: %s" % (path, exc))
    if not isinstance(plan, dict) or plan.get("schema") != SCHEMA:
        raise PlanError("plan schema must be %s" % SCHEMA)
    if not isinstance(plan.get("orders"), list) or not plan.get("orders"):
        raise PlanError("plan orders must be a non-empty list")
    return plan


def tile_at(sv, x, y, owner):
    """The tile at (x,y) as a sim.terrain.Tile from the save's 22-B grid cell."""
    c = sv.tile(x, y)
    return T.Tile(elev=c[0] >> 5, rain=(c[0] & 0x18) >> 3, class5=c[5] >> 6,
                  mask=struct.unpack_from("<I", c, 8)[0] | 0x1,
                  features=struct.unpack_from("<I", c, 12)[0], owner=owner)


def human_units(w, human):
    hu = [u for u in w.units if u["owner"] == human]
    hu.sort(key=lambda u: (u["i"], u["x"], u["y"]))
    return hu


def validate_plan(plan, w, turns, human=None):
    human = w.sv.own_player if human is None else human
    if not isinstance(plan, dict) or plan.get("schema") != SCHEMA:
        raise PlanError("schema")
    orders = plan.get("orders")
    if not isinstance(orders, list) or not orders:
        raise PlanError("orders")
    hu = human_units(w, human)
    seen = set()
    for e in orders:
        if not isinstance(e, dict):
            raise PlanError("entry")
        turn, unit, order = e.get("turn"), e.get("unit"), e.get("order")
        if not isinstance(turn, int) or isinstance(turn, bool) or turn < 0 or turn >= turns:
            raise PlanError("turn %r" % (turn,))
        if not isinstance(unit, int) or isinstance(unit, bool) or unit < 0 or unit >= len(hu):
            raise PlanError("unit %r" % (unit,))
        if order not in ALLOWED_ORDERS:
            raise PlanError("order %r" % (order,))
        if (turn, unit) in seen:
            raise PlanError("duplicate turn/unit %r" % ((turn, unit),))
        seen.add((turn, unit))
        u = hu[unit]
        if order == "move_to":
            dest = e.get("dest")
            if not (isinstance(dest, (list, tuple)) and len(dest) == 2
                    and all(isinstance(v, int) and not isinstance(v, bool) for v in dest)):
                raise PlanError("dest %r" % (dest,))
            dx, dy = dest
            if not (0 <= dx < w.W and 0 <= dy < w.H):
                raise PlanError("dest bounds %r" % (dest,))
            if (dx + dy) % 2 != (u["x"] + u["y"]) % 2:
                raise PlanError("parity dest %r" % (dest,))
        else:
            mode = e.get("mode")
            if (not isinstance(mode, int) or isinstance(mode, bool) or mode < 0
                    or mode + O.TERRAFORM_BASE > 0x17):
                raise PlanError("mode %r" % (mode,))
    return True


class HumanOrders:
    """The human-slot order driver: issue the turn's plan orders, execute active ones."""

    def __init__(self, plan, turns=50, validate=True):
        self.plan = plan
        self.turns = turns
        self.validate = validate
        self.by_turn = {}
        if isinstance(plan, dict) and isinstance(plan.get("orders"), list):
            for e in plan["orders"]:
                self.by_turn.setdefault(e.get("turn"), []).append(e)
        self.state = {}
        self.human = None
        self.sv = None
        self.inited = False

    def init(self, w, human):
        self.human = human
        self.sv = w.sv
        if self.validate:
            validate_plan(self.plan, w, self.turns, human)
        self.inited = True

    def __call__(self, w, human, rnd, counts, events):
        if not self.inited:
            self.init(w, human)
        for e in self.by_turn.get(rnd, ()):
            self.issue(w, rnd, e, counts, events)
        for cid in sorted(list(self.state)):
            self.execute(w, rnd, cid, counts, events)

    def _find(self, w, cid):
        for u in w.units:
            if u["i"] == cid and u["owner"] == self.human:
                return u
        return None

    def issue(self, w, rnd, e, counts, events):
        hu = human_units(w, self.human)
        k = e.get("unit")
        if not (isinstance(k, int) and 0 <= k < len(hu)) or e.get("order") not in ALLOWED_ORDERS:
            raise PlanError("bad entry %r" % (e,))
        u = hu[k]
        cid, kind = u["i"], e["order"]
        params = {}
        if kind == "move_to":
            params["dest"] = (int(e["dest"][0]), int(e["dest"][1]))
        else:
            params["mode"] = int(e.get("mode", 0))
        tile = tile_at(self.sv, u["x"], u["y"], self.human)
        ou = O.OrderUnit(cid, u["x"], u["y"], width=w.W, height=w.H, tile=tile)
        byte = ou.issue(kind, **params)
        self.state[cid] = {"kind": kind, "ou": ou, "params": params}
        counts[self.human]["order"] += 1
        pp = {kk: (list(vv) if isinstance(vv, tuple) else vv) for kk, vv in params.items()}
        events.append({"turn": rnd, "faction": self.human, "kind": "human_order",
                       "unit": cid, "ordinal": k, "order": kind, "byte": byte,
                       "params": pp})

    def execute(self, w, rnd, cid, counts, events):
        st = self.state[cid]
        ou, kind = st["ou"], st["kind"]
        wu = self._find(w, cid)
        if wu is None:
            del self.state[cid]
            return
        ou.spent = 0
        fx, fy, b0 = ou.x, ou.y, ou.byte
        accum_before = ou.accum
        mask_before = ou.tile.mask if kind == "terraform" else None
        tb = T.threshold(int(st["params"].get("mode", 0)), ou.tile) if kind == "terraform" else None
        ev = ou.apply_round()
        out_move = ev.get("moved", [])
        arrived = bool(ev.get("arrived"))
        completed = bool(ev.get("completed"))
        wu["x"], wu["y"] = ou.x, ou.y
        counts[self.human][kind] += 1
        events.append({"turn": rnd, "faction": self.human, "kind": "human_exec",
                       "unit": cid, "order": kind, "from": [fx, fy], "to": [ou.x, ou.y],
                       "byte_before": b0, "byte_after": ou.byte,
                       "moved": [[a, b] for a, b in out_move], "spent": ou.spent,
                       "arrived": arrived, "completed": completed,
                       "accum_before": accum_before, "accum_after": ou.accum,
                       "threshold": tb, "mask_before": mask_before,
                       "mask_after": (ou.tile.mask if kind == "terraform" else None)})
        if ou.byte == 0 and not (ou.flags & O.EXPLORE_FLAG):
            del self.state[cid]


def make_hook(plan, turns=50, validate=True):
    return HumanOrders(plan, turns=turns, validate=validate)

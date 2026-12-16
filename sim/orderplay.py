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
B45_NEW_PIN = "953df090e2ab3b41"      # shipped --new 50-turn trace (B66: B65 exp + human slot)
B45_SAV_PIN = "cacf0e33cf43875d"      # shipped --sav 50-turn trace (B66: B59 exp + human slot)
B44_PIN = "4c5edb1a92011258"          # unhooked B44 50-turn simulate digest (sim.ai)
ANCHOR_PLAN = "42777f9416aea1db"      # pinned digest of the PLAN run on --sav (G5, B66 trace)
PLAN_PIN = "f4253de71d44f5c8"         # canonical plan sha256[:16] (G0)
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


def _write_plan_file(path):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(PLAN, fh, sort_keys=True, indent=2)
        fh.write("\n")


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def accept(out_path=EVID, turns=50):
    import re
    import subprocess
    from collections import Counter
    from . import ai as AI
    from . import play as P
    LINES, FAIL = [], []

    def say(msg=""):
        LINES.append(msg)
        print(msg)

    def gate(gid, ok, msg):
        ok = bool(ok)
        say("%s %s %s" % ("ok  " if ok else "BAD ", gid, msg))
        if not ok:
            FAIL.append(gid)
        return ok

    say("B67  human order injection in sim.play - smac-order-plan/1 through sim.orders")
    say("     plan fixture evidence/b67_plan.json; human slot = own_player 3; "
        "no-orders runs pinned to the shipped B45/B59 traces")
    if not os.path.exists(PLAN_EVID):
        _write_plan_file(PLAN_EVID)

    # ---------------- G0: pins, start human units, plan fixture ----------------
    paths = {"sav": P.DEFAULT_SAV, "map": P.DEFAULT_MAP, "rules": P.DEFAULT_RULES,
             "golden": P.GOLDEN}
    bad_pins = [k for k in PINS if sha16(paths[k]) != PINS[k]]
    tw = AI.World(P.DEFAULT_SAV, P.DEFAULT_MAP, P.DEFAULT_RULES)
    human = tw.sv.own_player
    hu0 = human_units(tw, human)
    t0 = tile_at(tw.sv, HUMAN_TILE[0], HUMAN_TILE[1], human)
    alpha = json.load(open(P.DEFAULT_RULES, encoding="utf-8"))["ORDERS"]
    rows_ok = (len(alpha) == len(O.ROWS) == 9
               and [r["fields"][0] for r in alpha] == [nm for nm, _hk, _k, _b in O.ROWS])
    plan_file_ok = os.path.exists(PLAN_EVID) and load_plan(PLAN_EVID) == PLAN
    plan_ok = plan_sha16(PLAN) == PLAN_PIN and plan_file_ok
    say("")
    say("G0  pins bad: %s | human=%d units %d cids %s at %s type %s | tile(%d,%d) mask 0x%x | "
        "alpha ORDERS rows %d move_to=0x%x TERR_BASE=%d | plan sha %s orders %d"
        % (bad_pins, human, len(hu0), [u["i"] for u in hu0],
           sorted({(u["x"], u["y"]) for u in hu0}), sorted({u["type"] for u in hu0}),
           HUMAN_TILE[0], HUMAN_TILE[1], t0.mask, len(alpha), O.ORDER_BYTE["move_to"],
           O.TERRAFORM_BASE, plan_sha16(PLAN), len(PLAN["orders"])))
    gate("G0", not bad_pins and len(hu0) == 6
         and [u["i"] for u in hu0] == [0, 3, 7, 11, 15, 21]
         and all((u["x"], u["y"]) == HUMAN_TILE and u["type"] == 2 for u in hu0)
         and t0.mask == 0x101003 and rows_ok and O.ORDER_BYTE["move_to"] == 0x18
         and O.TERRAFORM_BASE == 4 and plan_ok,
         "4 inputs sha256[:16]-pinned; 6 human Scout Patrols (cids [0,3,7,11,15,21]) at "
         "(28,42), own_player 3; tile mask 0x101003; alpha #ORDERS 9 rows, move_to byte 0x18, "
         "terraform base 4; plan fixture sha %s in %d orders" % (plan_sha16(PLAN), len(PLAN["orders"])))

    # ---------------- G1: the no-orders run is byte-identical ----------------
    new = P.play("new", turns=turns)
    sav = P.play("sav", turns=turns)
    hk_new = Counter(e["kind"] for e in new["trace"]["events"] if e["faction"] == human)
    hk_sav = Counter(e["kind"] for e in sav["trace"]["events"] if e["faction"] == human)
    hev_new = sum(hk_new.values())
    hev_sav = sum(hk_sav.values())
    d0, b0 = AI.run_digest(AI.simulate(P.DEFAULT_SAV, P.DEFAULT_MAP, P.DEFAULT_RULES, turns))
    d1, b1 = AI.run_digest(AI.simulate(P.DEFAULT_SAV, P.DEFAULT_MAP, P.DEFAULT_RULES,
                                        turns, human_hook=None))
    nohook_same = (d0 == d1 and b0 == b1)
    say("")
    say("G1  no-orders: --new digest %s (pin %s) human events %d %s; --sav digest %s (pin %s) "
        "human events %d %s; unhooked simulate digest %s / %s (B44 pin %s, equal %s)"
        % (new["digest"], B45_NEW_PIN, hev_new, dict(sorted(hk_new.items())), sav["digest"],
           B45_SAV_PIN, hev_sav, dict(sorted(hk_sav.items())), d0, d1, B44_PIN, nohook_same))
    gate("G1", new["digest"] == B45_NEW_PIN and sav["digest"] == B45_SAV_PIN
         and hev_new == 9 and hev_sav == 9
         and dict(hk_new) == dict(hk_sav) == {"complete": 6, "loss": 3}
         and d0 == B44_PIN and d1 == B44_PIN,
         "the no-orders run is byte-identical to the shipped B66 trace: --new %s == pin %s "
         "and --sav %s == pin %s, 9 human slot events in both (6 complete + 3 loss, 0 "
         "human_order/human_exec), and the unhooked 50-turn simulate digest is the pinned "
         "B44 digest %s both with the argument omitted and with human_hook=None"
         % (new["digest"], B45_NEW_PIN, sav["digest"], B45_SAV_PIN, B44_PIN))

    # ---------------- G2: the plan drives the human slot ----------------
    hook = make_hook(PLAN, turns=turns)
    plan_sav = P.play("sav", turns=turns, plan=PLAN, human_hook=hook)
    hev = [e for e in plan_sav["trace"]["events"] if e["faction"] == human]
    ords = [e for e in hev if e["kind"] == "human_order"]
    execs = [e for e in hev if e["kind"] == "human_exec"]
    ord_match = ([(e["turn"], e["ordinal"], e["order"]) for e in ords]
                 == [(0, 0, "move_to"), (0, 1, "terraform"), (2, 2, "move_to")]
                 and [e["unit"] for e in ords] == [0, 3, 7]
                 and [e["byte"] for e in ords] == [0x18, 4, 0x18])
    kinds_ok = (sorted(set(e["kind"] for e in hev) - {"complete", "loss"})
                == ["human_exec", "human_order"]
                and dict(Counter(e["kind"] for e in hev if e["kind"] in ("complete", "loss")))
                == {"complete": 6, "loss": 3})
    ocnt = plan_sav["res"]["counts"][human].get("order", 0)
    cp = subprocess.run([sys.executable, "-u", "-m", "sim.play", "--sav", P.DEFAULT_SAV,
                         "--turns", "5", "--orders-file", PLAN_EVID], cwd=ROOT,
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
    ctxt = cp.stdout.decode("utf-8", "replace")
    cm = re.search(r"orders (\d+)\s+human events (\d+)", ctxt)
    cli_ok = (cp.returncode == 0 and "Traceback" not in ctxt and cm is not None
              and int(cm.group(1)) == 3 and int(cm.group(2)) > 0)
    bad_plans = [
        ("schema", {"schema": "x", "orders": PLAN["orders"]}),
        ("unit", {"schema": SCHEMA, "orders": [{"turn": 0, "unit": 9, "order": "move_to",
                                                "dest": [36, 42]}]}),
        ("parity", {"schema": SCHEMA, "orders": [{"turn": 1, "unit": 0, "order": "move_to",
                                                  "dest": [37, 42]}]}),
        ("order", {"schema": SCHEMA, "orders": [{"turn": 0, "unit": 0, "order": "fly"}]}),
        ("turn", {"schema": SCHEMA, "orders": [{"turn": 999, "unit": 0, "order": "move_to",
                                                "dest": [36, 42]}]}),
        ("mode", {"schema": SCHEMA, "orders": [{"turn": 0, "unit": 1, "order": "terraform",
                                                "mode": 99}]}),
        ("dup", {"schema": SCHEMA, "orders": [
            {"turn": 0, "unit": 0, "order": "move_to", "dest": [36, 42]},
            {"turn": 0, "unit": 0, "order": "move_to", "dest": [32, 42]}]}),
    ]
    rejected = []
    for nm, bp in bad_plans:
        try:
            validate_plan(bp, tw, turns, human)
            rejected.append(None)
        except PlanError:
            rejected.append(nm)
    rejected_ok = rejected == [nm for nm, _ in bad_plans] and len(bad_plans) == 7
    say("")
    say("G2  plan: human events %d (%d orders + %d execs), issued %s cids %s bytes %s, "
        "counts.order %d; CLI rc %d 'orders %d human events %d'; invalid plans rejected %s"
        % (len(hev), len(ords), len(execs),
           [(e["turn"], e["order"]) for e in ords], [e["unit"] for e in ords],
           [hex(e["byte"]) for e in ords], ocnt, cp.returncode,
           int(cm.group(1)) if cm else -1, int(cm.group(2)) if cm else -1,
           rejected))
    gate("G2", len(hev) > 0 and len(ords) == 3 and ord_match and kinds_ok and ocnt == 3
         and cli_ok and rejected_ok,
         "the plan drives the human slot: %d human events (%d human_order + %d human_exec), "
         "issued events match the 3 plan entries (cids [0,3,7], bytes [0x18,4,0x18], turns "
         "[0,0,2]); counts[3].order=3; sim.play --sav --orders-file prints 'orders 3 human "
         "events >0'; all 7 invalid plans (schema, unit, parity, order, turn, mode, dup) "
         "rejected with PlanError" % (len(hev), len(ords), len(execs)))

    # ---------------- G3: move_to law over the human orders ----------------
    mov = [e for e in execs if e["order"] == "move_to"]
    W, H = tw.W, tw.H
    badm = Counter()
    for e in mov:
        steps = len(e["moved"])
        if steps > 2:
            badm["steps"] += 1
        if e["spent"] != 3 * steps or e["spent"] > 6:
            badm["spent"] += 1
        prev = tuple(e["from"])
        for p in e["moved"]:
            ddx = p[0] - prev[0]
            if ddx > W // 2:
                ddx -= W
            elif ddx < -W // 2:
                ddx += W
            ddy = p[1] - prev[1]
            if (ddx, ddy) not in O.STEP_TABLE:
                badm["step"] += 1
            if not (0 <= p[0] < W and 0 <= p[1] < H):
                badm["bounds"] += 1
            if ((p[0] + p[1]) & 1) != ((e["from"][0] + e["from"][1]) & 1):
                badm["parity"] += 1
            prev = tuple(p)
        if list(prev) != e["to"]:
            badm["end"] += 1
        if e["arrived"] != (list(e["to"]) == list(EXPECT_MOVES[e["unit"]])):
            badm["arrived"] += 1
    series = {cid: [(e["turn"], e["from"], e["to"], e["moved"], e["byte_before"],
                     e["byte_after"], e["spent"], e["arrived"])
                    for e in mov if e["unit"] == cid] for cid in EXPECT_MOVES}
    want0 = [(0, [28, 42], [32, 42], [[30, 42], [32, 42]], 24, 24, 6, False),
             (1, [32, 42], [36, 42], [[34, 42], [36, 42]], 24, 0, 6, True)]
    want7 = [(2, [28, 42], [24, 42], [[26, 42], [24, 42]], 24, 24, 6, False),
             (3, [24, 42], [22, 42], [[22, 42]], 24, 0, 3, True)]
    replay_ok = True
    for e in mov:
        ou = O.OrderUnit(e["unit"], e["from"][0], e["from"][1], width=W, height=H)
        ou.issue("move_to", dest=tuple(EXPECT_MOVES[e["unit"]]))
        ev = ou.apply_round()
        if ([ou.x, ou.y] != e["to"]
                or [list(p) for p in ev.get("moved", [])] != e["moved"]
                or bool(ev.get("arrived")) != e["arrived"]):
            replay_ok = False
    say("")
    say("G3  move_to execs %d violations %s replay_ok=%s; cid0 %s; cid7 %s"
        % (len(mov), dict(sorted(badm.items())), replay_ok,
           [(r[0], r[1], r[2], r[3]) for r in series[0]],
           [(r[0], r[1], r[2], r[3]) for r in series[7]]))
    gate("G3", len(mov) == 4 and not badm and series[0] == want0 and series[7] == want7
         and replay_ok,
         "every human move_to follows the B54/B25 law: <= 2 steps, spent == 3*steps <= 6, "
         "every delta in STEP_TABLE, bounds, parity preserved, end == dest iff arrived; "
         "cid 0 (28,42)->(32,42) t0 -> (36,42) t1 arrival (6 MP each) and cid 7 (28,42)->"
         "(24,42) t2 -> (22,42) t3 arrival (6 then 3 MP); fresh OrderUnit replay equals both")

    # ---------------- G4: terraform law over the human orders ----------------
    terra = [e for e in execs if e["unit"] == 3 and e["order"] == "terraform"]
    series3 = [(e["turn"], e["byte_before"], e["byte_after"], e["accum_before"],
                e["accum_after"], e["threshold"], e["mask_before"], e["mask_after"],
                e["completed"]) for e in terra]
    want3 = [
        (0, 4, 4, 0, 2, 8, 0x101003, 0x101003, False),
        (1, 4, 4, 2, 4, 8, 0x101003, 0x101003, False),
        (2, 4, 4, 4, 6, 8, 0x101003, 0x101003, False),
        (3, 4, 0, 6, 0, 8, 0x101003, 0x109003, True),
    ]
    terra_cids = sorted({e["unit"] for e in execs if e["order"] == "terraform"})
    grid_same = bytes(plan_sav["res"]["world"].sv.data) == bytes(tw.sv.data)
    n_done = sum(1 for e in terra if e["completed"])
    say("")
    say("G4  terraform cid3 mode 0 execs %d completions %d: %s; terra cids %s; save grid "
        "bytes unchanged %s"
        % (len(terra), n_done,
           [(r[0], hex(r[1]), hex(r[2]), r[3], r[4], r[5], hex(r[6]), hex(r[7]), r[8])
            for r in series3], terra_cids, grid_same))
    gate("G4", series3 == want3 and len(terra) == 4 and n_done == 1
         and terra_cids == [3] and grid_same,
         "terraform follows the B47/B54 ladder: issued byte 4 (mode 0 + base 4), threshold 8 "
         "on tile mask 0x101003, +2 work/round accum 0->2->4->6 -> complete at turn 3 "
         "(mask 0x101003 -> 0x109003, byte 4 -> 0), exactly one completion, only cid 3 "
         "terraforms and the save grid bytes are unchanged (tile edits stay on the OrderUnit "
         "model, DECLARED UNMODELED)")

    # ---------------- G5: determinism + plan isolation ----------------
    plan_sav2 = P.play("sav", turns=turns, plan=PLAN, human_hook=make_hook(PLAN, turns=turns))
    plan_new = P.play("new", turns=turns, plan=PLAN, human_hook=make_hook(PLAN, turns=turns))
    hev_new_plan = sum(1 for e in plan_new["trace"]["events"] if e["faction"] == human)
    obs_eq = P.trace_obs(plan_sav["snaps"]) == P.trace_obs(sav["snaps"])
    pos = {u["i"]: (u["x"], u["y"]) for u in plan_sav["res"]["world"].units
           if u["owner"] == human}
    pos_base = {u["i"]: (u["x"], u["y"]) for u in sav["res"]["world"].units
                if u["owner"] == human}
    n_exec_plan = sum(1 for e in hev if e["kind"] == "human_exec")
    base_pos_ok = len(pos_base) == 9 and all(v == HUMAN_TILE for v in pos_base.values())
    blob_sha = hashlib.sha256(plan_sav["blob"].encode("utf-8")).hexdigest()[:16]
    blob_sha2 = hashlib.sha256(plan_sav2["blob"].encode("utf-8")).hexdigest()[:16]
    say("")
    say("G5  digest %s / %s anchor %s, raw blob sha %s / %s (blobs equal %s); --new plan "
        "digest %s human events %d; observables equal no-plan %s; final human units %d pos %s "
        "(baseline %d all (28,42) %s); plan execs %d; plan != baseline %s"
        % (plan_sav["digest"], plan_sav2["digest"], ANCHOR_PLAN, blob_sha, blob_sha2,
           plan_sav["blob"] == plan_sav2["blob"], plan_new["digest"], hev_new_plan, obs_eq,
           len(pos), sorted(pos.items()), len(pos_base), base_pos_ok, n_exec_plan,
           plan_sav["digest"] != sav["digest"]))
    gate("G5", plan_sav["digest"] == plan_sav2["digest"]
         and plan_sav["blob"] == plan_sav2["blob"] and plan_sav["digest"] == ANCHOR_PLAN
         and blob_sha == blob_sha2 == ANCHOR_PLAN
         and hev_new_plan > 0 and obs_eq and pos == pos_base and base_pos_ok
         and n_exec_plan == 8
         and plan_sav["digest"] != sav["digest"],
         "two in-process plan runs give identical blob/digest %s == anchor; --new plan also "
         "drives the human slot (%d human events); all 4 observables x 50 turns equal the "
         "no-plan run (the plan only moves human units); %d execs issued; the moved cids 0 "
         "and 7 are the B66 attrition's first two losses (rounds 17,19), so the final 9 "
         "human units are all at (28,42) == baseline; plan digest differs from baseline"
         % (plan_sav["digest"], hev_new_plan, n_exec_plan))

    # ---------------- G6: rivals fail on the printed numbers ----------------
    class IssueOnly(HumanOrders):
        def execute(self, w, rnd, cid, counts, events):
            pass

    ios = P.play("sav", turns=6, plan=PLAN,
                 human_hook=IssueOnly(PLAN, turns=6))
    io_ev = [e for e in ios["trace"]["events"] if e["faction"] == human]
    io_ords = sum(1 for e in io_ev if e["kind"] == "human_order")
    io_exec = sum(1 for e in io_ev if e["kind"] == "human_exec")
    io_pos_ok = all((u["x"], u["y"]) == HUMAN_TILE
                    for u in ios["res"]["world"].units if u["owner"] == human)
    badp = {"schema": SCHEMA, "orders": [{"turn": 0, "unit": 0, "order": "move_to",
                                          "dest": [37, 42]}]}
    try:
        validate_plan(badp, tw, 8, human)
        badp_rejected = False
    except PlanError:
        badp_rejected = True
    rawp = P.play("sav", turns=8, plan=badp,
                  human_hook=make_hook(badp, turns=8, validate=False))
    rp_ev = [e for e in rawp["trace"]["events"] if e["faction"] == human]
    rp_exec = [e for e in rp_ev if e["kind"] == "human_exec"]
    rp_arrived = sum(1 for e in rp_exec if e["arrived"])
    rp_pos = [(u["i"], u["x"], u["y"]) for u in rawp["res"]["world"].units
              if u["owner"] == human and u["i"] == 0]
    rp_last_byte = rp_exec[-1]["byte_after"] if rp_exec else None
    wrongp = {"schema": SCHEMA, "orders": [{"turn": 0, "unit": 9, "order": "move_to",
                                            "dest": [36, 42]}]}
    try:
        P.play("sav", turns=2, plan=wrongp,
               human_hook=make_hook(wrongp, turns=2, validate=False))
        wrong_raised = False
    except PlanError:
        wrong_raised = True
    ord_sav = sum(1 for e in sav["trace"]["events"]
                  if e["faction"] == human and e["kind"] in ("human_order", "human_exec"))
    say("")
    say("G6  rivals: no-orders order-events %d pos-all-(28,42) %s; issue-only orders %d execs %d "
        "positions unchanged %s; odd-parity dest rejected %s, raw hook arrived %d pos %s "
        "last byte 0x%x; wrong-unit raw raised PlanError %s; invalid plans rejected %d/7"
        % (ord_sav, base_pos_ok, io_ords, io_exec, io_pos_ok, badp_rejected, rp_arrived,
           rp_pos, rp_last_byte or 0, wrong_raised,
           sum(1 for x in rejected if x is not None)))
    gate("G6", ord_sav == 0 and base_pos_ok and io_ords == 3 and io_exec == 0 and io_pos_ok
         and len(io_ev) == 3 and badp_rejected and rp_arrived == 0
         and rp_pos == [(0, 36, 42)] and rp_last_byte == 24 and wrong_raised,
         "each rival's printed numbers fail the model: no-orders run has 0 human_order/"
         "human_exec events (only the B66 slot events) and all 9 human units at (28,42); "
         "issue-only 3 orders / 0 execs / positions unchanged; odd-parity dest rejected "
         "by validation and a raw unvalidated hook never arrives (0 arrived, stuck at (36,42), "
         "byte still 0x18); wrong-unit raw hook raises PlanError")

    say("DECLARED UNMODELED: human UI issuing the orders; human home/morale/combat; tile edits "
        "held on the OrderUnit model only (save grid bytes not rewritten); terraform not fed "
        "into yields/economy; road/tube_to/explore for the human; AI reacting to human "
        "positions; real-game placement of the human phase beyond the press-before-AI call "
        "site; seed/RNG header-only")
    dig = hashlib.sha256("\n".join(LINES).encode("utf-8")).hexdigest()[:16]
    gl = [l for l in LINES if l.startswith(("ok  ", "BAD "))]
    n_ok = sum(1 for l in gl if l.startswith("ok  "))
    if FAIL:
        code = "FAIL B67: %d/%d gates  red=%s  digest %s" % (n_ok, len(gl), sorted(set(FAIL)), dig)
        LINES.append(code)
        print(code)
        return 1
    code = "PASS B67: %d/%d gates  digest %s" % (n_ok, len(gl), dig)
    LINES.append(code)
    print(code)
    if not os.environ.get("B67_NOEVID"):
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(LINES) + "\n")
    return 0


def main(argv=None):
    return accept()


if __name__ == "__main__":
    sys.exit(main())

"""sim.playcli - rung B73 (slice P32): scripted end-to-end play CLI.

    python3 -u -m sim.playcli --plan plan.json --turns N --out state.json
                                   [--save-image img.SAV] [--seed S]

Runs a NEW GAME through the settled legs and writes a `smac-playcli-state/1` document:
B58 start image -> B65 recorded expansion -> B67 human_hook = sim.orderplay.HumanOrders
issuing/executing sim.orders.OrderUnit bytes at the human press -> B66 human slot ->
B44 AI loop.  The HUD text summary is printed (year, bases, units, energy, techs);
`--save-image` optionally writes the B8 savewriter image over the start bytes with the
modeled header (year/cur/tf) and the moved x/y of surviving human units.

  plan.json = the B67 smac-order-plan/1 document (move_to / terraform, validated).
  No args  = the accept: prints `PASS B73: <n>/<n> gates  digest <hex16>` and writes
             evidence/b73_playcli.txt + the plan fixture evidence/b73_plan.json.

NO /proc, NO gdb, NO Wine, NO game-binary load.
"""
import argparse
import hashlib
import json
import os
import re
import struct
import subprocess
import sys
import tempfile
from collections import Counter

from . import newgame as sonew
from . import orderplay as soop
from . import orders as soO
from . import play as soP
from . import save as sosave
from . import savewriter as sow

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b73_playcli.txt")
PLAN_EVID = os.path.join(ROOT, "evidence", "b73_plan.json")
STATE_SCHEMA = "smac-playcli-state/1"
SCHEMA = soop.SCHEMA
TURNS = 50
SEED = soP.SEED
PLAN_TURNS = 6
B45_NEW_PIN = "953df090e2ab3b41"   # B66-pinned sim.play --new 50-turn trace digest
PLAN_PIN = "515732d2f8a128cd"      # canonical sha16 of the 3-order fixture plan
PINS = {"sav": "74d0f44ab9b9290b", "map": "24b1a6b018f0aadd",
        "rules": "bac04f33eb692085", "golden": "0af0c4bdce180038"}
PATHS = {"sav": soP.DEFAULT_SAV, "map": soP.DEFAULT_MAP,
         "rules": soP.DEFAULT_RULES, "golden": soP.GOLDEN}
PLAN = {"schema": SCHEMA, "orders": [
    {"turn": 0, "unit": 0, "order": "move_to", "dest": [34, 42]},
    {"turn": 0, "unit": 1, "order": "terraform", "mode": 0},
    {"turn": 1, "unit": 2, "order": "move_to", "dest": [22, 42]},
]}

HUD_RX = re.compile(r"HUD year=(\d+) turn=(\d+) player=(\d+) bases=(\d+) "
                    r"bases_ours=(\d+) units=(\d+) units_ours=(\d+) "
                    r"energy=(\d+) techs=(\d+)")
HUD2_RX = re.compile(r"HUD2 totals energy=(\d+) techs=(\d+) "
                     r"human_order=(\d+) human_exec=(\d+)")
STATE_RX = re.compile(r"state \S+ digest ([0-9a-f]{16})")
MODULE = getattr(__spec__, "name", "sim.playcli") or "sim.playcli"


def sha16_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def sha16_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def fixture_plan():
    return json.loads(json.dumps(PLAN))


def write_plan_file(path=PLAN_EVID):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(PLAN, fh, sort_keys=True, indent=2)
        fh.write("\n")


def hud_of(trace, plan=None):
    """The HUD text-summary numbers from the run's final snapshot + events."""
    last = trace["observables"][-1]
    human = int(trace["start"]["own_player"])
    fac = last["factions"][str(human)]
    ev = [e for e in trace["events"] if int(e["faction"]) == human]
    hc = Counter(e["kind"] for e in ev)
    return {
        "schema": "smac-hud/1",
        "year": last["year"],
        "turn": len(trace["observables"]),
        "player": human,
        "bases": sum(v["bases"] for v in last["factions"].values()),
        "bases_ours": fac["bases"],
        "units": sum(v["units"] for v in last["factions"].values()),
        "units_ours": fac["units"],
        "energy": fac["energy"],
        "techs": fac["techs"],
        "totals_energy": sum(v["energy"] for v in last["factions"].values()),
        "totals_techs": sum(v["techs"] for v in last["factions"].values()),
        "human_order": hc.get("human_order", 0),
        "human_exec": hc.get("human_exec", 0),
        "events": dict(sorted(hc.items())),
        "plan_orders": len(plan["orders"]) if plan else 0,
    }


def hud_lines(h):
    return ("HUD year=%d turn=%d player=%d bases=%d bases_ours=%d units=%d "
            "units_ours=%d energy=%d techs=%d"
            % (h["year"], h["turn"], h["player"], h["bases"], h["bases_ours"],
               h["units"], h["units_ours"], h["energy"], h["techs"]),
            "HUD2 totals energy=%d techs=%d human_order=%d human_exec=%d"
            % (h["totals_energy"], h["totals_techs"], h["human_order"],
               h["human_exec"]))


def build_state(r, plan, turns, seed):
    """The smac-playcli-state/1 document + canonical blob and its sha16 digest."""
    tr = r["trace"]
    hud = hud_of(tr, plan)
    human = tr["start"]["own_player"]
    hev = [e for e in tr["events"] if e["faction"] == human]
    orders = [{"turn": e["turn"], "ordinal": e["ordinal"], "unit": e["unit"],
               "order": e["order"], "byte": e["byte"], "params": e.get("params")}
              for e in hev if e["kind"] == "human_order"]
    execs = [{k: e.get(k) for k in
              ("turn", "unit", "order", "from", "to", "moved", "arrived",
               "completed", "byte_before", "byte_after", "spent", "accum_before",
               "accum_after", "threshold", "mask_before", "mask_after")}
             for e in hev if e["kind"] == "human_exec"]
    units = [[u["i"], u["x"], u["y"]]
             for u in sorted((u for u in r["res"]["world"].units
                              if u["owner"] == human), key=lambda u: u["i"])]
    per_turn = []
    for s in tr["observables"]:
        f3 = s["factions"][str(human)]
        per_turn.append({
            "turn": s["turn"] + 1, "year": s["year"],
            "bases": sum(v["bases"] for v in s["factions"].values()),
            "units": sum(v["units"] for v in s["factions"].values()),
            "energy": f3["energy"], "techs": f3["techs"]})
    state = {
        "schema": STATE_SCHEMA,
        "mode": "new",
        "turns": turns,
        "seed": seed,
        "plan": None if plan is None else {
            "sha16": soop.plan_sha16(plan), "orders": len(plan["orders"]),
            "entries": plan["orders"]},
        "trace_digest": r["digest"],
        "start": tr["start"],
        "hud": hud,
        "per_turn": per_turn,
        "human": {"faction": human, "events": hud["events"], "orders": orders,
                  "execs": execs, "units": units},
        "final": tr["final"],
    }
    blob = json.dumps(state, sort_keys=True, separators=(",", ":")) + "\n"
    return state, blob, sha16_bytes(blob.encode("utf-8"))


def save_image_bytes(res):
    """B8 savewriter image over the start bytes: modeled header (year/cur/tf) +
    the final x/y of surviving human units that moved (nothing else rewritten)."""
    w, eng = res["world"], res["engine"]
    sv = w.sv
    moves = {}
    for u in w.units:
        i = u["i"]
        if 0 <= i < len(sv.units):
            base = sv.units[i]
            if (base["owner"] == w.sv.own_player
                    and (base["x"], base["y"]) != (u["x"], u["y"])):
                moves[i] = (u["x"], u["y"])
    return sow.build_image(sv, year=eng.year, cur=eng.cur, tf=eng.tf, moves=moves)


def play_state(plan=None, turns=TURNS, seed=SEED, human_hook=None):
    """Play one scripted new game and build its state document.
    `human_hook` (rung B78): optional already-built hook passed through to
    sim.play.play (None keeps the B73 default plan hook / digest byte-identical)."""
    r = soP.play("new", turns=turns, seed=seed, plan=plan, human_hook=human_hook)
    state, blob, dig = build_state(r, plan, turns, seed)
    return {"state": state, "state_blob": blob, "state_digest": dig,
            "result": r, "hud": state["hud"]}


def run_cli(plan_path=None, turns=TURNS, out_path=None, save_image=None, seed=SEED):
    plan = soop.load_plan(plan_path) if plan_path else None
    res = play_state(plan, turns=turns, seed=seed)
    h = res["hud"]
    print("PLAY mode new turns %d seed %d plan %s orders %d trace_digest %s"
          % (turns, seed, res["state"]["plan"]["sha16"] if plan else "none",
             h["plan_orders"], res["state"]["trace_digest"]))
    l1, l2 = hud_lines(h)
    print(l1)
    print(l2)
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(res["state_blob"])
        print("state %s digest %s" % (out_path, res["state_digest"]))
    if save_image:
        img = save_image_bytes(res["result"]["res"])
        with open(save_image, "wb") as fh:
            fh.write(img)
        print("save-image %s %d B sha %s"
              % (save_image, len(img), sha16_bytes(img)))
    return res


def _cli(args):
    cp = subprocess.run([sys.executable, "-u", "-m", MODULE] + args,
                        cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                        timeout=300)
    return cp.returncode, cp.stdout.decode("utf-8", "replace")


def _load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def accept(out_path=EVID, turns=TURNS):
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

    say("B73  sim.playcli: scripted end-to-end play CLI (new game + order plan -> sim.orders"
        " -> B44 loop -> HUD text summary -> optional save image)")
    say("     plan fixture evidence/b73_plan.json; no-plan parity pin 953df090e2ab3b41 "
        "(B66 sim.play --new 50-turn trace, evidence/b45_play.txt:12,48)")
    if not os.path.exists(PLAN_EVID):
        write_plan_file()

    with tempfile.TemporaryDirectory(prefix="b73_") as tmp:
        # ---------------- G0: pins + fixture + alpha ----------------
        bad_pins = [k for k in PINS if sha16_file(PATHS[k]) != PINS[k]]
        plan_file = _load(PLAN_EVID)
        alpha = json.load(open(soP.DEFAULT_RULES, encoding="utf-8"))["ORDERS"]
        alpha_ok = (len(alpha) == len(soO.ROWS) == 9
                    and [r["fields"][0] for r in alpha]
                    == [nm for nm, _hk, _k, _b in soO.ROWS]
                    and soO.ORDER_BYTE["move_to"] == 0x18
                    and soO.TERRAFORM_BASE == 4)
        plan_ok = (plan_file == PLAN and soop.plan_sha16(PLAN) == PLAN_PIN
                   and len(PLAN["orders"]) == 3)
        say("")
        say("G0  pins bad: %s | plan sha %s orders %d fixture==PLAN %s | alpha ORDERS %d "
            "move_to=0x%x TERR_BASE=%d | schema %s"
            % (bad_pins, soop.plan_sha16(PLAN), len(PLAN["orders"]),
               plan_file == PLAN, len(alpha), soO.ORDER_BYTE["move_to"],
               soO.TERRAFORM_BASE, STATE_SCHEMA))
        gate("G0", not bad_pins and alpha_ok and plan_ok and STATE_SCHEMA == "smac-playcli-state/1",
             "4 inputs sha256[:16]-pinned; plan fixture sha %s in 3 orders; alpha #ORDERS 9 "
             "rows, move_to byte 0x18, terraform base 4; state schema %s"
             % (soop.plan_sha16(PLAN), STATE_SCHEMA))

        # ---------------- G1: no-plan run == B66-pinned sim.play --new trace ----------------
        np_path = os.path.join(tmp, "noplan.json")
        rc_np, out_np = _cli(["--turns", "50", "--out", np_path])
        st_np = _load(np_path) if os.path.exists(np_path) else {}
        d_play = soP.play("new", turns=50)["digest"]
        hc_np = st_np.get("hud", {}).get("events")
        say("")
        say("G1  no-plan CLI 50t rc %d: trace_digest %s (pin %s, sim.play --new %s), plan %s, "
            "start 2150/%d bases/player %d, final year %s, human events %s"
            % (rc_np, st_np.get("trace_digest"), B45_NEW_PIN, d_play,
               st_np.get("plan"), st_np.get("start", {}).get("n_bases", -1),
               st_np.get("start", {}).get("own_player", -1),
               st_np.get("final", {}).get("year"), hc_np))
        gate("G1", rc_np == 0 and "Traceback" not in out_np
             and st_np.get("schema") == STATE_SCHEMA and st_np.get("mode") == "new"
             and st_np.get("turns") == 50 and st_np.get("seed") == SEED
             and st_np.get("plan") is None
             and st_np.get("trace_digest") == B45_NEW_PIN == d_play
             and st_np.get("start", {}).get("year") == 2150
             and st_np.get("start", {}).get("n_bases") == 18
             and st_np.get("start", {}).get("own_player") == 3
             and st_np.get("final", {}).get("year") == 2200
             and hc_np == {"complete": 6, "loss": 3},
             "the no-plan CLI run equals the B66-pinned sim.play --new trace: trace_digest "
             "%s == pin %s == sim.play.play('new') %s; 50 turns 2150->2200, start 18 bases, "
             "player 3, plan null, 9 human slot events (6 complete + 3 loss)"
             % (st_np.get("trace_digest"), B45_NEW_PIN, d_play))

        # ---------------- G2: plan drives the human slot through sim.orders ----------------
        p1_path = os.path.join(tmp, "plan1.json")
        img1_path = os.path.join(tmp, "plan1.SAV")
        rc_p, out_p = _cli(["--plan", PLAN_EVID, "--turns", "6", "--out", p1_path,
                            "--save-image", img1_path])
        st_p = _load(p1_path) if os.path.exists(p1_path) else {}
        orders = st_p.get("human", {}).get("orders", [])
        execs = st_p.get("human", {}).get("execs", [])
        ord_match = ([(o["turn"], o["ordinal"], o["unit"], o["order"], o["byte"])
                      for o in orders]
                     == [(0, 0, 0, "move_to", 0x18), (0, 1, 3, "terraform", 4),
                         (1, 2, 7, "move_to", 0x18)])
        mov = [e for e in execs if e["order"] == "move_to"]
        terra = [e for e in execs if e["order"] == "terraform"]

        def mser(cid):
            return [(e["turn"], e["from"], e["to"], e["moved"], e["arrived"],
                     e["spent"], e["byte_before"], e["byte_after"])
                    for e in mov if e["unit"] == cid]

        want0 = [(0, [28, 42], [32, 42], [[30, 42], [32, 42]], False, 6, 24, 24),
                 (1, [32, 42], [34, 42], [[34, 42]], True, 3, 24, 0)]
        want7 = [(1, [28, 42], [24, 42], [[26, 42], [24, 42]], False, 6, 24, 24),
                 (2, [24, 42], [22, 42], [[22, 42]], True, 3, 24, 0)]
        tser = [(e["turn"], e["byte_before"], e["byte_after"], e["accum_before"],
                 e["accum_after"], e["threshold"], e["mask_before"], e["mask_after"],
                 e["completed"]) for e in terra]
        want3 = [(0, 4, 4, 0, 2, 8, 0x101003, 0x101003, False),
                 (1, 4, 4, 2, 4, 8, 0x101003, 0x101003, False),
                 (2, 4, 4, 4, 6, 8, 0x101003, 0x101003, False),
                 (3, 4, 0, 6, 0, 8, 0x101003, 0x109003, True)]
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
                if ddx > 40:
                    ddx -= 80
                elif ddx < -40:
                    ddx += 80
                if (ddx, p[1] - prev[1]) not in soO.STEP_TABLE:
                    badm["step"] += 1
                if ((p[0] + p[1]) & 1) != ((e["from"][0] + e["from"][1]) & 1):
                    badm["parity"] += 1
                prev = tuple(p)
            if list(prev) != e["to"]:
                badm["end"] += 1
        pos = {u[0]: (u[1], u[2]) for u in st_p.get("human", {}).get("units", [])}
        want_pos = {0: (34, 42), 3: (28, 42), 7: (22, 42), 11: (28, 42),
                    15: (28, 42), 21: (28, 42)}
        bad_plans = [
            ("parity", {"schema": SCHEMA, "orders": [
                {"turn": 0, "unit": 0, "order": "move_to", "dest": [35, 42]}]}),
            ("unit", {"schema": SCHEMA, "orders": [
                {"turn": 0, "unit": 9, "order": "move_to", "dest": [34, 42]}]}),
            ("mode", {"schema": SCHEMA, "orders": [
                {"turn": 0, "unit": 1, "order": "terraform", "mode": 99}]}),
        ]
        rej = []
        for nm, bp in bad_plans:
            bp_path = os.path.join(tmp, "bad_%s.json" % nm)
            with open(bp_path, "w", encoding="utf-8") as fh:
                json.dump(bp, fh)
            brc, bout = _cli(["--plan", bp_path, "--turns", "6",
                              "--out", os.path.join(tmp, "bad_out.json")])
            rej.append(nm if (brc != 0 and "PlanError" in bout) else None)
        plan_state_ok = (st_p.get("plan") is not None
                         and st_p["plan"].get("sha16") == PLAN_PIN
                         and st_p["plan"].get("orders") == 3)
        hc_p = st_p.get("human", {}).get("events")
        say("")
        say("G2  plan CLI 6t rc %d: plan sha %s orders 3; human events %s; issued %s; "
            "cid0 %s; cid7 %s; terra %s; badm %s; pos %s; invalid rejected %s"
            % (rc_p, (st_p.get("plan") or {}).get("sha16"), hc_p,
               [(o["turn"], o["ordinal"], o["unit"], o["order"], hex(o["byte"]))
                for o in orders],
               [(r[0], r[2], r[3], r[4], r[5]) for r in mser(0)],
               [(r[0], r[2], r[3], r[4], r[5]) for r in mser(7)],
               [(r[0], hex(r[2]), r[3], r[4], hex(r[7]), r[8]) for r in tser],
               dict(sorted(badm.items())), sorted(pos.items()), rej))
        gate("G2", rc_p == 0 and "Traceback" not in out_p and plan_state_ok
             and hc_p == {"human_exec": 8, "human_order": 3}
             and ord_match and len(mov) == 4 and len(terra) == 4
             and not badm and mser(0) == want0 and mser(7) == want7
             and tser == want3 and pos == want_pos
             and rej == ["parity", "unit", "mode"],
             "the plan drives the human slot through sim.orders: 11 human events (3 "
             "human_order ordinals [0,1,2] cids [0,3,7] bytes [0x18,4,0x18] + 8 human_exec); "
             "cid0 t0->(32,42), t1 arrived (34,42); cid7 t1->(24,42), t2 arrived (22,42) "
             "(<=2 steps, spent 3*steps<=6, parity preserved); cid3 terraform accum 2/4/6, "
             "complete t3 mask 0x101003->0x109003; state plan sha %s; 3 invalid plans "
             "(parity, unit, mode) rejected with nonzero rc + PlanError"
             % PLAN_PIN)

        # ---------------- G3: printed HUD text summary ----------------
        FIELDS = ("year", "turn", "player", "bases", "bases_ours", "units",
                  "units_ours", "energy", "techs")
        TFIELDS = ("totals_energy", "totals_techs", "human_order", "human_exec")
        mn, m2n = HUD_RX.search(out_np), HUD2_RX.search(out_np)
        mp, m2p = HUD_RX.search(out_p), HUD2_RX.search(out_p)
        got_np = dict(zip(FIELDS, map(int, mn.groups()))) if mn else None
        got_p = dict(zip(FIELDS, map(int, mp.groups()))) if mp else None
        tot_np = dict(zip(TFIELDS, map(int, m2n.groups()))) if m2n else None
        tot_p = dict(zip(TFIELDS, map(int, m2p.groups()))) if m2p else None
        exp_np = {"year": 2200, "turn": 50, "player": 3, "bases": 23, "bases_ours": 1,
                  "units": 122, "units_ours": 9, "energy": 119, "techs": 0}
        exp2_np = {"totals_energy": 1508, "totals_techs": 6, "human_order": 0,
                   "human_exec": 0}
        exp_p = {"year": 2156, "turn": 6, "player": 3, "bases": 18, "bases_ours": 1,
                 "units": 118, "units_ours": 6, "energy": 75, "techs": 0}
        exp2_p = {"totals_energy": 791, "totals_techs": 3, "human_order": 3,
                  "human_exec": 8}

        def hud_state_ok(st, got, tot):
            h = st.get("hud", {})
            pt = (st.get("per_turn") or [{}])[-1]
            ok_h = all(h.get(k) == got[k] for k in FIELDS) and \
                all(h.get(k) == tot[k] for k in TFIELDS)
            ok_pt = all(pt.get(k) == got[k] for k in
                        ("turn", "year", "bases", "units", "energy", "techs"))
            return ok_h and ok_pt

        say("")
        say("G3  HUD no-plan 50t %s | HUD2 %s | plan 6t %s | HUD2 %s | state/trace match %s/%s"
            % (got_np, tot_np, got_p, tot_p,
               bool(got_np and tot_np and hud_state_ok(st_np, got_np, tot_np)),
               bool(got_p and tot_p and hud_state_ok(st_p, got_p, tot_p))))
        gate("G3", got_np == exp_np and tot_np == exp2_np and got_p == exp_p
             and tot_p == exp2_p
             and hud_state_ok(st_np, got_np, tot_np)
             and hud_state_ok(st_p, got_p, tot_p)
             and "HUD2" in out_np and "HUD2" in out_p,
             "the printed HUD summary equals the run state: no-plan 50t year 2200 turn 50 "
             "player 3 bases 23/ours 1 units 122/ours 9 energy 119 techs 0, HUD2 totals "
             "energy 1508 techs 6 human_order 0 human_exec 0; plan 6t year 2156 turn 6 "
             "bases 18/1 units 118/6 energy 75 techs 0, HUD2 totals energy 791 techs 3 "
             "human_order 3 human_exec 8; all 9 parsed HUD fields == state hud; the last "
             "per_turn row matches its 6 fields (turn, year, bases, units, energy, techs)")

        # ---------------- G4: optional save image ----------------
        p2_path = os.path.join(tmp, "plan2.json")
        img2_path = os.path.join(tmp, "plan2.SAV")
        rc_p2, out_p2 = _cli(["--plan", PLAN_EVID, "--turns", "6",
                              "--out", p2_path, "--save-image", img2_path])
        img1 = open(img1_path, "rb").read() if os.path.exists(img1_path) else b""
        img2 = open(img2_path, "rb").read() if os.path.exists(img2_path) else b""
        start_img = sonew.start_image(sonew.DEFAULTS)
        sv0 = sosave.parse(soP.DEFAULT_SAV)
        start_eq = start_img == sv0.data
        sv1 = sosave.parse(img1_path) if os.path.exists(img1_path) else None
        img_parse_ok = (sv1 is not None and len(img1) == len(start_img) == 242539
                        and sv1.year == 2156 and sv1.own_player == 3
                        and sv1.n_units == 67 and sv1.n_bases == 18
                        and (sv1.units[0]["x"], sv1.units[0]["y"]) == (34, 42)
                        and (sv1.units[7]["x"], sv1.units[7]["y"]) == (22, 42)
                        and (sv1.units[3]["x"], sv1.units[3]["y"]) == (28, 42)
                        and (sv1.units[11]["x"], sv1.units[11]["y"]) == (28, 42))
        other_ok = sv1 is not None and all(
            (sv1.units[i]["x"], sv1.units[i]["y"])
            == (sv0.units[i]["x"], sv0.units[i]["y"])
            for i in range(sv0.n_units) if i not in (0, 7))
        allowed = []
        for a0, b0 in sow.modeled_spans():
            allowed.extend(range(a0, b0))
        uoff = sv0.units_off
        for cid in (0, 7):
            allowed.extend(range(uoff + 52 * cid, uoff + 52 * cid + 4))
        diffs = [i for i in range(len(img1)) if i < len(start_img)
                 and img1[i] != start_img[i]]
        diff_ok = bool(diffs) and all(i in allowed for i in diffs)
        raw_cur = struct.unpack_from("<I", img1, sow.OFF_CUR)[0] if img1 else -1
        tf_in = struct.unpack_from("<I", img1, sow.OFF_TF)[0] if img1 else -1
        tf_st = struct.unpack_from("<I", start_img, sow.OFF_TF)[0]
        cur_ok = raw_cur == 3
        tf_ok = ((tf_in & ~sow.TF_MODEL_BIT) == (tf_st & ~sow.TF_MODEL_BIT)
                 and (tf_in & sow.TF_MODEL_BIT) == 0)
        no6_path = os.path.join(tmp, "no6.json")
        imgno_path = os.path.join(tmp, "no6.SAV")
        rc_no6, out_no6 = _cli(["--turns", "6", "--out", no6_path,
                                "--save-image", imgno_path])
        imgno = open(imgno_path, "rb").read() if os.path.exists(imgno_path) else b""
        svn = sosave.parse(imgno_path) if os.path.exists(imgno_path) else None
        noplan_diff = bool(imgno) and (hashlib.sha256(imgno).hexdigest()
                                       != hashlib.sha256(img1).hexdigest())
        noplan_img_ok = (rc_no6 == 0 and svn is not None and svn.year == 2156
                         and all((svn.units[i]["x"], svn.units[i]["y"])
                                 == (sv0.units[i]["x"], sv0.units[i]["y"])
                                 for i in range(sv0.n_units))
                         and noplan_diff)
        sm = re.search(r"save-image \S+ (\d+) B sha ([0-9a-f]{16})", out_p)
        print_ok = (sm is not None and int(sm.group(1)) == 242539
                    and sm.group(2) == sha16_bytes(img1))
        opt_dir = os.path.join(tmp, "opt")
        os.makedirs(opt_dir)
        rc_o, out_o = _cli(["--plan", PLAN_EVID, "--turns", "6",
                            "--out", os.path.join(opt_dir, "state.json")])
        opt_ok = (rc_o == 0 and sorted(os.listdir(opt_dir)) == ["state.json"]
                  and "save-image" not in out_o)
        say("")
        say("G4  save image: img1 %d B sha %s == img2 %s; parse %s; start bytes == save %s; "
            "other-units unchanged %s; diffs %d in modeled spans %s; cur %d ok %s tf bit %d "
            "ok %s; no-plan 6t image all-units-start %s sha differs %s; printed %s; omitted "
            "flag writes no image %s"
            % (len(img1), sha16_bytes(img1), img1 == img2, img_parse_ok, start_eq, other_ok,
               len(diffs), diff_ok, raw_cur, cur_ok,
               tf_in & sow.TF_MODEL_BIT if tf_in >= 0 else -1, tf_ok,
               noplan_img_ok, noplan_diff, print_ok, opt_ok))
        gate("G4", rc_p == 0 and rc_p2 == 0 and img1 == img2 and img_parse_ok
             and start_eq and other_ok and diff_ok and cur_ok and tf_ok
             and noplan_img_ok and print_ok and opt_ok
             and "Traceback" not in out_p and "Traceback" not in out_p2,
             "the optional save image is a B8 savewriter image over the start bytes (B58 "
             "identity, equal to the parsed DEFAULT_SAV): 242,539 B, "
             "parses as year 2156 / own 3 / 67 units / 18 bases, cid0 (34,42), cid7 (22,42), "
             "cid3 and cid11 at (28,42), every other unit at its start tile; all differing bytes "
             "fall in modeled header spans or the two moved unit x/y spans; header cur == 3 "
             "and tf bit == 0 with pass-through bits preserved; identical bytes "
             "twice; the no-plan 6-turn image leaves every unit at its start tile and differs (sha16); "
             "printed sha == file sha; without --save-image no image is written")

        # ---------------- G5: determinism x2 ----------------
        n2_path = os.path.join(tmp, "noplan2.json")
        rc_np2, out_np2 = _cli(["--turns", "50", "--out", n2_path])
        bp = open(p1_path, "rb").read()
        bp2 = open(p2_path, "rb").read()
        bn = open(np_path, "rb").read()
        bn2 = open(n2_path, "rb").read()
        mdp1, mdp2 = STATE_RX.search(out_p), STATE_RX.search(out_p2)
        mdn1, mdn2 = STATE_RX.search(out_np), STATE_RX.search(out_np2)
        dp1 = mdp1.group(1) if mdp1 else None
        dp2 = mdp2.group(1) if mdp2 else None
        dn1 = mdn1.group(1) if mdn1 else None
        dn2 = mdn2.group(1) if mdn2 else None
        ip = [play_state(PLAN, PLAN_TURNS, SEED) for _ in range(2)]
        inproc_ok = (ip[0]["state_blob"] == ip[1]["state_blob"]
                     and ip[0]["state_digest"] == ip[1]["state_digest"]
                     and ip[0]["state_blob"].encode("utf-8") == bp)
        printed_ok = (dp1 == dp2 == sha16_bytes(bp) == sha16_bytes(bp2)
                      and dn1 == dn2 == sha16_bytes(bn) == sha16_bytes(bn2))
        say("")
        say("G5  plan printed digest %s / %s (file sha16 %s / %s); no-plan printed %s / %s "
            "(file sha16 %s / %s); bytes equal plan %s no-plan %s; in-process blob/digest x2 "
            "%s (== CLI plan state %s)"
            % (dp1, dp2, sha16_bytes(bp), sha16_bytes(bp2),
               dn1, dn2, sha16_bytes(bn), sha16_bytes(bn2),
               bp == bp2, bn == bn2, inproc_ok, ip[0]["state_blob"].encode("utf-8") == bp))
        gate("G5", rc_p2 == 0 and rc_np2 == 0 and bp == bp2 and bn == bn2
             and printed_ok and inproc_ok
             and "Traceback" not in out_p2 and "Traceback" not in out_np2,
             "determinism x2: the same plan twice gives identical state.json bytes and digest "
             "(printed digest == file sha256[:16]; plan %s x2, no-plan %s x2); two in-process "
             "builds equal the CLI plan state blob byte-for-byte" % (dp1, dn1))

        say("DECLARED UNMODELED: the UI issuer of orders (plan is the scripted input, B67 "
            "schema); human home/morale/combat; the save image is the B8 writer over the "
            "start bytes with only the modeled header (year/cur/tf) and moved surviving "
            "human-unit x/y - grid/terraform edits, base/queue records, grown/lost unit "
            "records and block-A energy are pass-through of the start image; the HUD is "
            "printed text derived from the run state, not the rendered B68 panes; AI ignores "
            "human unit positions; RNG/seed is header-only; expansion/combat/diplo remain "
            "B59/B65/B61/B57")

    dig = hashlib.sha256("\n".join(LINES).encode("utf-8")).hexdigest()[:16]
    gl = [l for l in LINES if l.startswith(("ok  ", "BAD "))]
    n_ok = sum(1 for l in gl if l.startswith("ok  "))
    if FAIL:
        code = "FAIL B73: %d/%d gates  red=%s  digest %s" % (n_ok, len(gl),
                                                             sorted(set(FAIL)), dig)
        LINES.append(code)
        print(code)
        return 1
    code = "PASS B73: %d/%d gates  digest %s" % (n_ok, len(gl), dig)
    LINES.append(code)
    print(code)
    if not os.environ.get("B73_NOEVID"):
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(LINES) + "\n")
    return 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else list(argv)
    if not argv:
        return accept()
    ap = argparse.ArgumentParser(prog="sim.playcli")
    ap.add_argument("--plan", default=None)
    ap.add_argument("--turns", type=int, default=TURNS)
    ap.add_argument("--out", default=None)
    ap.add_argument("--save-image", dest="save_image", default=None)
    ap.add_argument("--seed", type=int, default=SEED)
    a = ap.parse_args(argv)
    run_cli(plan_path=a.plan, turns=a.turns, out_path=a.out,
            save_image=a.save_image, seed=a.seed)
    return 0


if __name__ == "__main__":
    sys.exit(main())


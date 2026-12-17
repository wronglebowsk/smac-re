#!/usr/bin/env python3
"""B78 - click-to-order session: the human turn wired end to end (slice P37).

    python3 -u -m sim.session

Drives a fresh sim.uiflow.UI through the B68 17-step new-game plan with
sim.uiinput.resolve -> INGAME_HUD, then a scripted 3-turn click sequence:

  turn 1  chip BUILD item 2 (Formers); LABS/cancel; TURN COMPLETE/ok/ok
  turn 2  chip MOVE unit 0 -> (34,42); ENERGY/cancel; TURN COMPLETE/ok/ok
  turn 3  COMM/cancel; TURN COMPLETE/ok/ok

Every click resolves to exactly one named region and yields an action code.
The session order-chip strip (SESSION_CHIPS, declared fixture: the B68 HUD
model has no unit/base widgets) emits CMD:BUILD:<item> / CMD:MOVE:<unit>:x,y;
sim.session.dispatch turns ONLY those codes into an orders plan (a build
change on the human base + a smac-order-plan/1 move_to).  The plan is applied
through sim.playcli.play_state(plan, turns=3, human_hook=SessionOrders): the
build is the B11 queue insert law on University Base (row_click(0), insert,
clear_cursor; human_build event) and the move is B67 sim.orders (0x18).  Each
per-turn HUD row of the applied smac-playcli-state/1 drives a B68 HUD redraw
(render_hud_screen, INGAME_HUD_T2) to evidence/b78_session_t<k>.png.

NO box, NO /proc, NO gdb, NO game-binary load.
"""
import hashlib
import json
import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import hud as H  # noqa: E402
from sim import orderplay as soop  # noqa: E402
from sim import playcli as soC  # noqa: E402
from sim import queue as soq  # noqa: E402
from sim import uiinput as I  # noqa: E402
from sim import uiflow as u  # noqa: E402
from sim import uiwalk as w  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
EVID_PATH = os.path.join(EVID, "b78_session.txt")
TRANS_PATH = os.path.join(EVID, "b78_session_transcript.txt")
PNG_PATHS = [os.path.join(EVID, "b78_session_t%d.png" % k) for k in (1, 2, 3)]
TURNS = 3
SETUP_STEPS = len(w.PLAN)                    # 17: TOPMENU .. INGAME_HUD
HUD_KEY = "INGAME_HUD_T2"
SCHEMA = soop.SCHEMA

# declared session order-chip strip (800x600 HUD, below the B68 chrome bar)
CHIPS = [
    {"name": "BUILD item 3 Scout Patrol", "rect": (4, 26, 150, 44),
     "action": "CMD:BUILD:3"},
    {"name": "MOVE unit 0 -> 34,42", "rect": (154, 26, 298, 44),
     "action": "CMD:MOVE:0:34,42"},
    {"name": "MOVE unit 1 -> 26,42", "rect": (302, 26, 446, 44),
     "action": "CMD:MOVE:1:26,42"},
]

# the scripted 3-turn click sequence: (pane, kind, ident) per click,
# kind "chip" -> the declared order-chip strip (ident = chip index)
SCRIPT = [
    [("INGAME_HUD", "chip", 0),
     ("INGAME_HUD", "button", "LABS"), ("STATUSLABS", "cancel", None),
     ("INGAME_HUD", "button", "TURN COMPLETE"),
     ("ENDYOURTURN", "ok", None), ("FINISHINGTURN", "ok", None)],
    [("INGAME_HUD", "chip", 1),
     ("INGAME_HUD", "button", "ENERGY"), ("STATUSENERGY", "cancel", None),
     ("INGAME_HUD", "button", "TURN COMPLETE"),
     ("ENDYOURTURN", "ok", None), ("FINISHINGTURN", "ok", None)],
    [("INGAME_HUD", "button", "COMM"), ("STATUSCOMM", "cancel", None),
     ("INGAME_HUD", "button", "TURN COMPLETE"),
     ("ENDYOURTURN", "ok", None), ("FINISHINGTURN", "ok", None)],
]

# pins (measured; see evidence/b78_session.txt)
PINS = {"sav": "74d0f44ab9b9290b", "map": "24b1a6b018f0aadd",
        "rules": "bac04f33eb692085", "golden": "0af0c4bdce180038"}
PATHS = {"sav": soC.soP.DEFAULT_SAV, "map": soC.soP.DEFAULT_MAP,
         "rules": soC.soP.DEFAULT_RULES, "golden": soC.soP.GOLDEN}
PANES_PIN = 1357
B74_REGION_SHA = "6095c89db236b367"
HUD_REGION_SHA = "80e5d28ed97b2365"
REGION_TABLE_SHA = I.REGION_TABLE_SHA
REGION_SEQ = ["SESSION/chip:0", "INGAME_HUD/button:LABS", "STATUSLABS/cancel",
              "INGAME_HUD/button:TURN COMPLETE", "ENDYOURTURN/ok",
              "FINISHINGTURN/ok", "SESSION/chip:1",
              "INGAME_HUD/button:ENERGY", "STATUSENERGY/cancel",
              "INGAME_HUD/button:TURN COMPLETE", "ENDYOURTURN/ok",
              "FINISHINGTURN/ok", "INGAME_HUD/button:COMM",
              "STATUSCOMM/cancel", "INGAME_HUD/button:TURN COMPLETE",
              "ENDYOURTURN/ok", "FINISHINGTURN/ok"]
ACTION_SEQ = ["CMD:BUILD:3", "GOTO:STATUSLABS", "TERMINAL:INGAME_HUD",
              "GOTO:ENDYOURTURN", "GOTO:FINISHINGTURN", "TERMINAL:INGAME_HUD",
              "CMD:MOVE:0:34,42", "GOTO:STATUSENERGY", "TERMINAL:INGAME_HUD",
              "GOTO:ENDYOURTURN", "GOTO:FINISHINGTURN", "TERMINAL:INGAME_HUD",
              "GOTO:STATUSCOMM", "TERMINAL:INGAME_HUD", "GOTO:ENDYOURTURN",
              "GOTO:FINISHINGTURN", "TERMINAL:INGAME_HUD"]
CHIP_SHA = "954b15786480d578"
PLAN_SHA = "18a49a5e899638a0"
TRACE_PIN = "c2dc503ca3a79b82"
PNG_PINS = ["5ff04ef688885f28", "3d27314e400ce393", "a0e1eb7671f856ab"]
TRANSCRIPT_PIN = "5206c7b1815ba41e"


def sha16_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def sha16_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def chip_table_sha():
    rows = ["%s|%s|%s" % (c["rect"], c["action"], c["name"]) for c in CHIPS]
    return sha16_bytes("\n".join(rows).encode())


def chip_at(x, y):
    for i, c in enumerate(CHIPS):
        r = c["rect"]
        if r[0] <= x < r[2] and r[1] <= y < r[3]:
            return i
    return None


def click(ui, pane, kind, ident):
    """Resolve one session click against the current UI state.

    Widget clicks go through sim.uiinput.resolve at the widget rect centre
    (hit-test + route action code + uiflow.UI.click); chip clicks hit-test the
    declared SESSION_CHIPS strip (only on INGAME_HUD)."""
    if kind == "chip":
        r = ui.cur
        if r != "INGAME_HUD":
            return {"ok": False, "pane": r, "region": "", "action": "NONE",
                    "status": "REJECT", "reason": "OFF_PANE", "label": "",
                    "out": "", "target": None}
        c = CHIPS[ident]
        x, y = u.center(c["rect"])
        return {"ok": True, "pane": r, "x": x, "y": y,
                "region": "SESSION/chip:%d" % ident, "label": c["name"],
                "action": c["action"], "status": "OK", "out": "CMD",
                "target": "INGAME_HUD"}
    before = ui.cur
    if before != pane:
        return {"ok": False, "pane": before, "region": "", "action": "NONE",
                "status": "REJECT", "reason": "WRONG_PANE", "label": "",
                "out": "", "target": None}
    m = ui.model()
    rect = w._rect_of(m, kind, ident)
    if rect is None:
        return {"ok": False, "pane": before, "region": "", "action": "NONE",
                "status": "REJECT", "reason": "NO_WIDGET", "label": "",
                "out": "", "target": None}
    x, y = u.center(rect)
    r = I.resolve(ui, x, y)
    ok = (r["status"] == "OK" and r["pane"] == pane
          and r["region"] == I.expected_region(pane, kind, ident)
          and r["log_match"] and r["out"] != "NOOP")
    return {"ok": ok, "pane": pane, "x": x, "y": y,
            "region": r.get("region", ""), "label": r.get("label", ""),
            "action": r.get("action", "NONE"), "status": r["status"],
            "out": r.get("out", ""), "reason": r.get("reason", ""),
            "target": r.get("target")}


def dispatch(action, ui_turn, base_i=None):
    """Action code -> plan entry. ONLY CMD: codes become plan entries; every
    navigation/terminal/select code returns None (counted, no plan effect)."""
    if not isinstance(action, str) or not action.startswith("CMD:"):
        return None
    parts = action.split(":")
    if parts[1] == "BUILD" and len(parts) == 3:
        return {"kind": "build", "turn": ui_turn - 1, "base": base_i,
                "item": int(parts[2])}
    if parts[1] == "MOVE" and len(parts) == 4:
        x, y = parts[3].split(",")
        return {"kind": "order", "turn": ui_turn - 1, "unit": int(parts[2]),
                "order": "move_to", "dest": [int(x), int(y)]}
    return None


def plan_of(entries):
    orders = [{"turn": e["turn"], "unit": e["unit"], "order": e["order"],
               "dest": list(e["dest"])}
              for e in entries if e["kind"] == "order"]
    builds = [{"turn": e["turn"], "base": e["base"], "item": e["item"]}
              for e in entries if e["kind"] == "build"]
    return {"schema": SCHEMA, "orders": orders}, builds


class SessionOrders(soop.HumanOrders):
    """B67 HumanOrders + the session's build change at the human press.

    A build entry is the B11 queue-insert law on the human base: row_click(0)
    (M70 cursor), insert(item) (M69; duplicate refusal), clear_cursor() (0x4d00).
    Recorded as one human_build event with the before/after queue snapshot."""

    def __init__(self, plan, builds, turns=TURNS, validate=True):
        super().__init__(plan, turns=turns, validate=validate)
        self.builds_by_turn = {}
        for b in builds:
            self.builds_by_turn.setdefault(b["turn"], []).append(b)
        self.build_events = []

    def apply_build(self, w, human, rnd, b, counts, events):
        base = next((x for x in w.bases if x["i"] == b["base"]), None)
        if base is None:
            raise soop.PlanError("bad build base %r" % (b,))
        q = base["q"]
        before = q.snapshot()
        q.row_click(0)
        ok = q.insert(int(b["item"]))
        q.clear_cursor()
        after = q.snapshot()
        ev = {"turn": rnd, "faction": human, "kind": "human_build",
              "base": base["name"], "base_i": base["i"],
              "item": int(b["item"]), "duplicate": not ok,
              "pending_before": before["pending"],
              "pending_after": after["pending"],
              "slots_before": before["slots"], "slots_after": after["slots"],
              "head_before": before["slots"][0], "head_after": after["slots"][0]}
        events.append(ev)
        self.build_events.append(ev)
        counts[human]["build"] += 1
        return ev

    def __call__(self, w, human, rnd, counts, events):
        if not self.inited:
            self.init(w, human)
        for b in self.builds_by_turn.get(rnd, ()):
            self.apply_build(w, human, rnd, b, counts, events)
        super().__call__(w, human, rnd, counts, events)


# ------------------------------------------------------------ the session

def human_base_i(sav_path):
    sv = soC.sosave.parse(sav_path)
    for i in range(sv.n_bases):
        b = sv.base(i)
        if b["fac"] == sv.own_player:
            return i
    return None


def run_session(panes, alpha):
    """Setup walk + 3-turn click script -> entries -> playcli apply -> HUD redraw."""
    ui = w.fresh(panes, alpha)
    setup = []
    for n, (pane, kind, ident, exp_t, exp_o) in enumerate(w.PLAN, 1):
        r = click(ui, pane, kind, ident)
        ok = (r["ok"] and r["out"] == exp_o and
          r.get("target") == exp_t)
        setup.append({"step": n, "pane": pane, "kind": kind, "ident": ident,
                      "region": r["region"], "label": r["label"],
                      "action": r["action"], "out": r["out"], "ok": ok,
                      "exp_t": exp_t, "exp_o": exp_o})
    base_i = human_base_i(PATHS["sav"])
    setup_hud = dict(ui.hud)
    entries, turns = [], []
    for t_idx, steps in enumerate(SCRIPT, 1):
        trows = []
        for n, (pane, kind, ident) in enumerate(steps, 1):
            ui_turn = ui.hud["turn"]           # UI turn at the click
            r = click(ui, pane, kind, ident)
            e = dispatch(r["action"], ui_turn, base_i)
            if e is not None:
                entries.append(e)
            trows.append({"turn": t_idx, "step": n, "pane": pane,
                          "kind": kind, "ident": ident, "region": r["region"],
                          "label": r["label"], "action": r["action"],
                          "out": r["out"], "ok": r["ok"], "ui_turn": ui_turn,
                          "entry": e is not None, "status": r["status"]})
        turns.append(trows)
    ui_hud_after_clicks = dict(ui.hud)
    plan, builds = plan_of(entries)
    hook = SessionOrders(plan, builds, turns=TURNS)
    res = soC.play_state(plan, turns=TURNS, seed=soC.SEED, human_hook=hook)
    state = res["state"]
    huds = []
    for k, row in enumerate(state["per_turn"], 1):
        ui.hud = {"turn": row["turn"], "year": row["year"],
                  "energy": row["energy"]}
        png = H.render_hud_screen(panes, alpha, ui, HUD_KEY)
        huds.append({"k": k, "row": row, "hud": dict(ui.hud), "png": png,
                     "sha16": sha16_bytes(png), "ui": ui})
    tr = transcript_text(setup, turns, entries, plan, builds, res, huds,
                         ui_hud_after_clicks, list(hook.build_events))
    return {"ui": ui, "setup": setup, "turns": turns, "entries": entries,
            "plan": plan, "builds": builds, "res": res, "state": state,
            "huds": huds, "ui_hud_after_clicks": ui_hud_after_clicks,
            "setup_hud": setup_hud,
            "transcript": tr, "transcript_sha16": sha16_bytes(tr.encode()),
            "build_events": list(hook.build_events), "base_i": base_i}


def transcript_text(setup, turns, entries, plan, builds, res, huds,
                    ui_hud_after_clicks, build_events):
    L = ["# B78 click-to-order session transcript (setup %d + 3 turns)" % len(setup),
         "# phase step pane region action out ok | label"]
    for s in setup:
        L.append("setup %02d pane=%s region=%s action=%s out=%s ok=%d | %s"
                 % (s["step"], s["pane"], s["region"], s["action"], s["out"],
                    1 if s["ok"] else 0, s["label"]))
    for trows in turns:
        for s in trows:
            L.append("turn%d %02d pane=%s region=%s action=%s out=%s ui_turn=%d "
                     "ok=%d | %s" % (s["turn"], s["step"], s["pane"],
                                     s["region"], s["action"], s["out"],
                                     s["ui_turn"], 1 if s["ok"] else 0,
                                     s["label"]))
    L.append("hud_after_clicks %r" % (ui_hud_after_clicks,))
    for e in entries:
        L.append("entry %s" % json.dumps(e, sort_keys=True))
    L.append("plan sha16 %s orders %d builds %d"
             % (soop.plan_sha16(plan), len(plan["orders"]), len(builds)))
    st = res["state"]
    L.append("apply schema %s turns %d seed %d trace_digest %s state_digest %s"
             % (st["schema"], st["turns"], st["seed"], st["trace_digest"],
                res["state_digest"]))
    for e in st["human"]["orders"]:
        L.append("human_order turn=%d ordinal=%d unit=%d order=%s byte=0x%x"
                 % (e["turn"], e["ordinal"], e["unit"], e["order"], e["byte"]))
    for e in st["human"]["execs"]:
        L.append("human_exec turn=%d unit=%d order=%s from=%s to=%s moved=%s "
                 "spent=%d arrived=%s" % (e["turn"], e["unit"], e["order"],
                                          e["from"], e["to"], e["moved"],
                                          e["spent"], e["arrived"]))
    for e in build_events:
        L.append("human_build turn=%d base=%r base_i=%d item=%d duplicate=%s "
                 "pending=%d->%d head=%d->%d slots=%s->%s"
                 % (e["turn"], e["base"], e["base_i"], e["item"],
                    e["duplicate"], e["pending_before"], e["pending_after"],
                    e["head_before"], e["head_after"],
                    e["slots_before"][:4], e["slots_after"][:4]))
    for h in huds:
        r = h["row"]
        L.append("hud t%d turn=%d year=%d bases=%d units=%d energy=%d techs=%d "
                 "png %s" % (h["k"], r["turn"], r["year"], r["bases"],
                             r["units"], r["energy"], r["techs"], h["sha16"]))
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- gates

def gate_g0(panes, alpha, s):
    bad_pins = [k for k in PINS if sha16_file(PATHS[k]) != PINS[k]]
    tsha = hashlib.sha256("\n".join(
        sorted("%s|%s|%s" % (nm, rect, act)
               for nm, _l, _ki, rect, act in I.region_table(s["ui"], "INGAME_HUD"))
    ).encode()).hexdigest()[:16]
    chip_ok = (len(CHIPS) == 3 and chip_table_sha() == CHIP_SHA
               and all(0 <= c["rect"][0] < c["rect"][2] <= u.SCREEN_W
                       and 0 <= c["rect"][1] < c["rect"][3] <= u.SCREEN_H
                       for c in CHIPS)
               and all(CHIPS[i]["rect"][2] <= CHIPS[j]["rect"][0]
                       or CHIPS[j]["rect"][2] <= CHIPS[i]["rect"][0]
                       for i in range(3) for j in range(i + 1, 3)))
    ok = (not bad_pins and len(panes) == PANES_PIN
          and tsha == HUD_REGION_SHA and REGION_TABLE_SHA == B74_REGION_SHA
          and chip_ok and SCHEMA == "smac-order-plan/1"
          and soC.STATE_SCHEMA == "smac-playcli-state/1"
          and len(w.PLAN) == SETUP_STEPS and TURNS == 3
          and s["base_i"] == 0)
    rows = ["g0 pins bad=%s panes=%d hud_region_sha=%s pinned=%s b74_table_sha=%s "
            "chip_sha=%s pinned=%s chips=%d chip_ok=%s schemas=%s/%s setup=%d "
            "turns=%d human_base=%s ok=%s"
            % (bad_pins, len(panes), tsha, HUD_REGION_SHA, REGION_TABLE_SHA,
               chip_table_sha(), CHIP_SHA, len(CHIPS), chip_ok, SCHEMA,
               soC.STATE_SCHEMA, SETUP_STEPS, TURNS, s["base_i"], ok)]
    return ok, rows


def gate_g1(s, alpha):
    setup = s["setup"]
    hits = sum(1 for x in setup if x["ok"])
    names = [x["region"] for x in setup]
    acts = [x["action"] for x in setup]
    want_n, want_a = I.PATH_NAMES[:SETUP_STEPS], I.PATH_ACTIONS[:SETUP_STEPS]
    ui = s["ui"]
    fname = alpha["FACTIONS"][ui.faction]["fields"][0] if ui.faction is not None else "?"
    upto = {"cur": "INGAME_HUD", "steps": len(setup),
            "faction": w.FACTION_PIN, "hud_turn1": 1, "year": u.HUD_YEAR}
    hud1 = {"turn": 1, "year": u.HUD_YEAR, "energy": u.HUD_ENERGY}
    ok = (len(setup) == SETUP_STEPS and hits == SETUP_STEPS
          and names == want_n and acts == want_a
          and s["setup_hud"] == hud1
          and len(s["ui_hud_after_clicks"]) == 3
          and [x for x in s["turns"][0] if x["step"] == 1][0]["ui_turn"] == 1
          and fname == "UNIV"
          and upto["faction"] == 2
          and all(x["action"] != "NONE" for x in setup))
    rows = ["g1 setup steps=%d resolved=%d/%d names_ok=%s actions_ok=%s "
            "faction=%d(%s) setup_hud=%r first_click_ui_turn=%d region0=%s "
            "action0=%s final=%s ok=%s"
            % (len(setup), hits, SETUP_STEPS, names == want_n, acts == want_a,
               ui.faction, fname, s["setup_hud"],
               [x for x in s["turns"][0] if x["step"] == 1][0]["ui_turn"],
               names[0], acts[0], ui.cur, ok)]
    return ok, rows


def gate_g2(s):
    steps = [x for trows in s["turns"] for x in trows]
    hits = sum(1 for x in steps if x["ok"])
    regions = [x["region"] for x in steps]
    acts = [x["action"] for x in steps]
    cmd = [(x["ui_turn"], x["action"]) for x in steps
           if x["action"].startswith("CMD:")]
    nav = [x for x in steps
           if x["action"].startswith(("GOTO:", "TERMINAL:"))]
    boundaries = [x for x in steps if x["pane"] == "FINISHINGTURN"
                  and x["action"] == "TERMINAL:INGAME_HUD"]
    entries_from_nav = sum(1 for x in steps if x["entry"] and
                           not x["action"].startswith("CMD:"))
    ok = (len(steps) == sum(len(t) for t in SCRIPT) and hits == len(steps)
          and regions == REGION_SEQ and acts == ACTION_SEQ
          and cmd == [(1, "CMD:BUILD:3"), (2, "CMD:MOVE:0:34,42")]
          and len(nav) == len(steps) - len(cmd)
          and entries_from_nav == 0
          and len(boundaries) == TURNS
          and s["ui_hud_after_clicks"] == {"turn": 4, "year": u.HUD_YEAR + 3,
                                           "energy": u.HUD_ENERGY}
          and s["ui"].cur == "INGAME_HUD")
    rows = ["g2 turns=%d steps=%d resolved=%d/%d region_seq_ok=%s action_seq_ok=%s "
            "cmd=%s nav=%d boundaries=%d nav_entries=%d hud_after_clicks=%r "
            "final=%s ok=%s"
            % (len(s["turns"]), len(steps), hits, len(steps),
               regions == REGION_SEQ, acts == ACTION_SEQ, cmd, len(nav),
               len(boundaries), entries_from_nav, s["ui_hud_after_clicks"],
               s["ui"].cur, ok)]
    return ok, rows


def gate_g3(s):
    st = s["state"]
    entries = s["entries"]
    hev = st["human"]["events"]
    orders = st["human"]["orders"]
    execs = st["human"]["execs"]
    be = s["build_events"]
    units = {u[0]: (u[1], u[2]) for u in st["human"]["units"]}
    want_entries = [
        {"kind": "build", "turn": 0, "base": 0, "item": 3},
        {"kind": "order", "turn": 1, "unit": 0, "order": "move_to",
         "dest": [34, 42]}]
    b_ok = (len(be) == 1 and be[0]["base"] == "University Base"
            and be[0]["item"] == 3 and not be[0]["duplicate"]
            and be[0]["base_i"] == s["base_i"]
            and be[0]["pending_before"] == 0 and be[0]["pending_after"] == 1
            and be[0]["head_before"] == 2
            and be[0]["head_after"] == 3
            and be[0]["slots_before"][:2] == [2, 0]
            and be[0]["slots_after"][:3] == [3, 2, 0])
    o_ok = (len(orders) == 1 and orders[0]["unit"] == 0
            and orders[0]["order"] == "move_to" and orders[0]["byte"] == 0x18
            and orders[0]["turn"] == 1 and orders[0]["ordinal"] == 0)
    ex_ok = (len(execs) == 2
             and execs[0]["turn"] == 1 and execs[0]["from"] == [28, 42]
             and execs[0]["to"] == [32, 42]
             and execs[0]["moved"] == [[30, 42], [32, 42]]
             and execs[0]["spent"] == 6 and not execs[0]["arrived"]
             and execs[1]["turn"] == 2 and execs[1]["from"] == [32, 42]
             and execs[1]["to"] == [34, 42] and execs[1]["arrived"])
    ok = (entries == want_entries
          and all(e["kind"] in ("build", "order") for e in entries)
          and soop.plan_sha16(s["plan"]) == PLAN_SHA
          and len(s["builds"]) == 1
          and st["schema"] == soC.STATE_SCHEMA and st["turns"] == TURNS
          and st["seed"] == soC.SEED and st["plan"]["sha16"] == PLAN_SHA
          and st["trace_digest"] == TRACE_PIN
          and st["plan"]["orders"] == 1 and len(plan_orders(st)) == 1
          and hev == {"human_build": 1, "human_order": 1, "human_exec": 2}
          and b_ok and o_ok and ex_ok and units.get(0) == (34, 42))
    rows = ["g3 entries=%s plan_sha=%s pinned=%s builds=%d trace_digest=%s "
            "pinned=%s state_digest=%s human_events=%s build=(%r item %d "
            "pending %d->%d head %d->%d slots %s) order=(turn %d unit %d byte "
            "0x%x) execs=%d cid0=%s ok=%s"
            % (len(entries), soop.plan_sha16(s["plan"]), PLAN_SHA,
               len(s["builds"]), st["trace_digest"], TRACE_PIN,
               s["res"]["state_digest"], hev,
               be[0]["base"], be[0]["item"], be[0]["pending_before"],
               be[0]["pending_after"], be[0]["head_before"],
               be[0]["head_after"], be[0]["slots_after"][:3],
               orders[0]["turn"], orders[0]["unit"], orders[0]["byte"],
               len(execs), units.get(0), ok)]
    return ok, rows


def plan_orders(st):
    return [e for e in st["human"]["orders"]]


def gate_g4(s, panes, alpha):
    from PIL import Image
    import io
    huds = s["huds"]
    st = s["state"]
    pngs = [h["png"] for h in huds]
    sizes = []
    for p in pngs:
        try:
            sizes.append(Image.open(io.BytesIO(p)).size)
        except Exception:
            sizes.append(None)
    triples = [(h["hud"]["turn"], h["hud"]["year"], h["hud"]["energy"])
               for h in huds]
    want = [(r["turn"], r["year"], r["energy"]) for r in st["per_turn"]]
    final_ok = (s["ui"].hud == {"turn": st["hud"]["turn"],
                                "year": st["hud"]["year"],
                                "energy": st["hud"]["energy"]}
                and triples[-1] == (st["hud"]["turn"], st["hud"]["year"],
                                    st["hud"]["energy"]))
    ctrl_ui = huds[-1]["ui"]
    ctrl_ui.hud = dict(huds[-1]["hud"], energy=huds[-1]["hud"]["energy"] + 1)
    ctrl = H.render_hud_screen(panes, alpha, ctrl_ui, HUD_KEY)
    ctrl_ui.hud = dict(huds[-1]["hud"])
    ok = (len(huds) == TURNS and sizes == [(800, 600)] * TURNS
          and triples == want
          and triples == [(1, 2151, 70), (2, 2152, 71), (3, 2153, 72)]
          and [h["sha16"] for h in huds] == PNG_PINS
          and len(set(pngs)) == TURNS and final_ok
          and ctrl != pngs[-1])
    rows = ["g4 pngs=%d sizes=%s hud_triples=%s state_rows=%r png_sha=%s "
            "pinned=%s distinct=%d final_ok=%s ctrl_energy_diff=%s ok=%s"
            % (len(pngs), sizes, triples, want,
               [h["sha16"] for h in huds], PNG_PINS, len(set(pngs)),
               final_ok, ctrl != pngs[-1], ok)]
    return ok, rows


def gate_g5(c1, c2):
    d1, d2 = c1["transcript_sha16"], c2["transcript_sha16"]
    same_tr = c1["transcript"] == c2["transcript"]
    same_plan = c1["plan"] == c2["plan"] and c1["builds"] == c2["builds"]
    same_state = (c1["res"]["state_blob"] == c2["res"]["state_blob"]
                  and c1["res"]["state_digest"] == c2["res"]["state_digest"])
    same_png = [h["sha16"] for h in c1["huds"]] == [h["sha16"] for h in c2["huds"]]
    same_png = same_png and [h["png"] for h in c1["huds"]] == \
        [h["png"] for h in c2["huds"]]
    ok = (d1 == d2 and same_tr and same_plan and same_state and same_png)
    rows = ["g5 transcript_sha=%s/%s x2=%s plan_same=%s state_same=%s "
            "png_same=%s ok=%s"
            % (d1, d2, d1 == d2, same_plan, same_state, same_png, ok)]
    return ok, rows


def gate_g6(panes, alpha, s):
    from collections import Counter
    nav_none = (dispatch("GOTO:MAPMENU", 1, 0) is None
                and dispatch("TERMINAL:INGAME_HUD", 2, 0) is None
                and dispatch("SELECT:2", 1, 0) is None
                and dispatch("CMD:FROB:1", 1, 0) is None
                and dispatch("CMD:MOVE:0", 1, 0) is None)
    ui = w.fresh(panes, alpha)
    rc = click(ui, "INGAME_HUD", "chip", 0)
    chip_refused = (not rc["ok"] and rc["action"] == "NONE"
                    and rc["status"] == "REJECT" and ui.cur == "TOPMENU")
    ui2 = w.fresh(panes, alpha)
    for pane, kind, ident, _t, _o in w.PLAN:
        click(ui2, pane, kind, ident)
    r_out = I.resolve(ui2, 800, 600)
    r_gap = I.resolve(ui2, 621, 570)
    offpane = (r_out["status"] == "REJECT" and r_out["reason"] == "OFF_PANE"
               and r_gap["status"] == "REJECT" and r_gap["reason"] == "GAP"
               and ui2.cur == "INGAME_HUD")
    # duplicate build item: the B11 queue law refuses, state unchanged.
    # Seeded from the main run's pre-build queue state so the first apply
    # reproduces G3's build event (pending 0->1, slots [2,0..]->[3,2,0..]).
    be = s["build_events"][0]
    q = soq.Queue(slots=list(be["slots_before"]), pending=be["pending_before"])
    import types
    stub = types.SimpleNamespace(
        bases=[{"i": be["base_i"], "name": be["base"], "q": q}])
    so = SessionOrders({"schema": SCHEMA, "orders": []}, [], turns=TURNS)
    so.human, so.inited = 3, True
    counts, events = [Counter() for _ in range(8)], []
    ev1 = so.apply_build(stub, 3, 0, {"turn": 0, "base": be["base_i"],
                                      "item": be["item"]}, counts, events)
    snap1 = q.snapshot()
    ev2 = so.apply_build(stub, 3, 1, {"turn": 1, "base": be["base_i"],
                                      "item": be["item"]}, counts, events)
    snap2 = q.snapshot()
    dup_ok = (not ev1["duplicate"] and snap1["slots"] == be["slots_after"]
              and snap1["pending"] == be["pending_after"]
              and ev2["duplicate"] and snap1 == snap2
              and snap2["pending"] == 1)
    ok = nav_none and chip_refused and offpane and dup_ok
    rows = ["g6 nav_none=%s chip_refused=%s offpane=%s dup_refused=%s "
            "slots_after=%s ok=%s"
            % (nav_none, chip_refused, offpane, dup_ok,
               snap2["slots"][:3], ok)]
    return ok, rows


def evaluate(panes, alpha):
    c1 = run_session(panes, alpha)
    c2 = run_session(panes, alpha)
    gates, rows = [], []
    ok, r = gate_g0(panes, alpha, c1); gates.append(("G0", ok)); rows += r
    ok, r = gate_g1(c1, alpha); gates.append(("G1", ok)); rows += r
    ok, r = gate_g2(c1); gates.append(("G2", ok)); rows += r
    ok, r = gate_g3(c1); gates.append(("G3", ok)); rows += r
    ok, r = gate_g4(c1, panes, alpha); gates.append(("G4", ok)); rows += r
    ok, r = gate_g5(c1, c2); gates.append(("G5", ok)); rows += r
    ok, r = gate_g6(panes, alpha, c1); gates.append(("G6", ok)); rows += r
    digest = hashlib.sha256("\n".join(rows).encode()).hexdigest()[:16]
    return gates, rows, digest, c1


def main(argv):
    panes = u.load_panes()
    alpha = u.load_alpha()
    gates, rows, digest, c1 = evaluate(panes, alpha)
    os.makedirs(EVID, exist_ok=True)
    with open(TRANS_PATH, "w", encoding="utf-8") as fh:
        fh.write(c1["transcript"])
    for h, path in zip(c1["huds"], PNG_PATHS):
        with open(path, "wb") as fh:
            fh.write(h["png"])
    with open(EVID_PATH, "w", encoding="utf-8") as fh:
        for g, o in gates:
            fh.write("%s %s\n" % (g, "PASS" if o else "FAIL"))
        fh.write("\n".join(rows) + "\ndigest %s\n" % digest)
    print("\n".join(rows))
    n_ok = sum(1 for _, o in gates if o)
    good = n_ok == len(gates)
    print("PASS B78: %d/%d gates  digest %s" % (n_ok, len(gates), digest)
          if good else "FAIL B78: %d/%d gates  digest %s" % (n_ok, len(gates), digest))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

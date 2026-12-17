#!/usr/bin/env python3
"""B99 core - unit/status screen model from the live sim World (slice P57).

Same harness as B93: the live state is one simulated round of the B44 AI loop
over m54b_clean.SAV; the FIRST unit of the live World (unit 0, the human
owner 3's garrison Scout Patrol at University Base) is rendered as an 800x600
unit/status screen:
  * background: shipped programs/Icons.pcx (800x600, B68 pinned sha16)
  * measured chrome from evidence/fixtures/m45a_post.png (B93: top menu
    EXPLORE/DISCOVER/GOVERNOR/BUILD/CONQUER, tabs RESOURCE/SUPPORT/PSYCH,
    left NUTRIENTS/MINERALS/ENERGY from base 0, right panel retitled
    OWNER UNIT STATUS here)
  * parsed Script.txt UNITSELECT pane (props xs=440, caption `Unit Status
    $UNITNAME0 Supported from $BASENAME1 Current Orders: $ORDERS4`) laid out
    with the B55/B68/B93 pane stacking convention, centred on the screen,
    its listbox rows = the live owner's 6-unit sheet
  * labels parsed: unit name world.type_name(type), support base from the
    unit record home base +46 (sentinel 0xffff -> base on the unit's tile),
    orders from the +17 order byte via sim.orders.ROWS.
No box, no /proc, no gdb, no game-binary load.
"""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from . import basescreencore as BC  # noqa: E402
from . import orders as SO  # noqa: E402

SAV = BC.SAV
MAP = BC.MAP
RULES = BC.RULES
PANES = BC.PANES
FIXTURE = BC.FIXTURE
OCRSCAN = BC.OCRSCAN
PLAY = BC.PLAY

SCREEN_W, SCREEN_H = 800, 600
TURNS = 1
UNIT_INDEX = 0
PANE_ID = "UNITSELECT"
ALT_PANE_ID = "SUPPORTEDSELECT"
PANE_XS = 440
SENTINEL16 = 0xFFFF
N_BASES = 18
N_UNITS = 81
OWNER_UNITS = 6
OWNER_IDS = (0, 3, 7, 11, 15, 21)
PANEL_TITLE = ("OWNER UNIT STATUS", (604, 40, 748, 69))
PANEL_ROW0 = (608, 61)
PANEL_PITCH = 11
PANEL_ROWS = ("TYPE", "OWNER", "LOCATION", "ORDERS", "SUPPORTED FROM")


def sha16_file(path):
    return BC.sha16_file(path)


def sha16_bytes(b):
    return BC.sha16_bytes(b)


def load_panes():
    return BC.load_panes()


def load_alpha():
    return BC.load_alpha()


def live_state(turns=TURNS, sav=SAV):
    """The live sim model state: one round of the B44 loop's World."""
    return BC.live_state(turns, sav)


def faction_label(alpha, owner):
    return BC.faction_label(alpha, owner)


def record_of(world, u):
    o = u["off"]
    return world.sv.data[o:o + 52]


def home_base(world, u):
    """u16 at unit record +46: home base index or 0xffff sentinel."""
    rec = record_of(world, u)
    return rec[46] | (rec[47] << 8)


def support_base(world, u):
    """Home base index when valid, else the own base on the unit's tile."""
    hb = home_base(world, u)
    if hb != SENTINEL16 and 0 <= hb < len(world.bases):
        return world.bases[hb]
    for b in world.bases:
        if (b["x"], b["y"]) == (u["x"], u["y"]) and b["owner"] == u["owner"]:
            return b
    return None


def order_name(b):
    """Order byte -> alpha #ORDERS row name (sim.orders.ROWS table)."""
    for name, _hk, _kind, by in SO.ROWS:
        if by == b:
            return name
    if SO.TERRAFORM_BASE <= b <= 0x17:
        return "Terraform %d" % (b - SO.TERRAFORM_BASE)
    return "ORDER 0x%02x" % b


def unit_view(world, alpha, u):
    rec = record_of(world, u)
    ob = rec[17]
    sup = support_base(world, u)
    tname = world.type_name(u["type"]) or "TYPE %d" % u["type"]
    return {"i": u["i"], "x": u["x"], "y": u["y"], "flag": u["flag"],
            "type": u["type"], "name": tname, "owner": u["owner"],
            "faction": faction_label(alpha, u["owner"]),
            "order_byte": ob, "order_name": order_name(ob),
            "home_base": home_base(world, u),
            "support": sup["name"] if sup else "(none)",
            "support_index": sup["i"] if sup else -1}


def owner_units(world):
    return [u for u in world.units if u["owner"] == world.sv.own_player]


def owner_sheet(world, alpha):
    return [unit_view(world, alpha, u) for u in owner_units(world)]


def subst_caption(cap, view):
    return (cap.replace("$UNITNAME0", view["name"])
               .replace("$BASENAME1", view["support"])
               .replace("$ORDERS4", view["order_name"]))


def pane_geometry(pane, view, rows, origin=None):
    """Script.txt UNITSELECT pane, B55/B68/B93 stacking, centred by default."""
    from . import uiflow as u
    props = pane.get("props", {})
    w = int(props.get("xs", PANE_XS))
    cap = next((x["text"] for x in pane.get("widgets", [])
                if x.get("kind") == "caption"), None)
    if cap:
        cap = subst_caption(cap, view)
    btns = [x["text"] for x in pane.get("widgets", []) if x.get("kind") == "button"]
    h = (2 * u.PAD + (u.HDR if cap else 0) + len(rows) * u.ROW_H
         + len(btns) * u.ROW_H + 2 * u.ROW_H)
    if origin is None:
        origin = ((SCREEN_W - w) // 2, (SCREEN_H - h) // 2)
    x0, y0 = origin
    bx0, bx1 = x0 + u.PAD, x0 + w - u.PAD
    cur = y0 + u.PAD + (u.HDR if cap else 0)
    text_r = []
    for _ in rows:
        text_r.append((bx0, cur, bx1, cur + u.ROW_H - 2))
        cur += u.ROW_H
    btn_r = []
    for _ in btns:
        btn_r.append((bx0, cur, bx0 + min(160, w - 2 * u.PAD), cur + u.ROW_H - 4))
        cur += u.ROW_H
    ok_r = (bx0, cur, (bx0 + bx1) // 2 - 2, cur + u.ROW_H - 2)
    cur += u.ROW_H
    cancel_r = ((bx0 + bx1) // 2 + 2, cur, bx1, cur + u.ROW_H - 2)
    return {"id": pane["id"], "xs": w, "rect": (x0, y0, x0 + w, y0 + h),
            "caption": cap, "rows": list(rows), "text_r": text_r,
            "buttons": btns, "btn_r": btn_r, "ok_r": ok_r, "cancel_r": cancel_r}


def sheet_rows(sheet):
    return ["UNIT %d %s %d,%d %s" % (s["i"], s["name"], s["x"], s["y"],
                                     s["order_name"]) for s in sheet]


def panel_rows(view):
    out = ["TYPE %s" % view["name"],
           "OWNER %d %s" % (view["owner"], view["faction"]),
           "LOCATION %d,%d" % (view["x"], view["y"]),
           "ORDERS %s" % view["order_name"],
           "SUPPORTED FROM %s" % view["support"]]
    return out


def stat_value(lab, b0):
    """Left-panel stat strings from the live base-0 record (NUTRIENTS unmodeled)."""
    if lab == "NUTRIENTS":
        return "-"
    return str(b0["storage"]) if lab == "MINERALS" else str(b0["gross"])


def build_model(world=None, alpha=None, panes=None, index=UNIT_INDEX):
    if world is None:
        world, _res = live_state()
    alpha = alpha or load_alpha()
    panes = panes or load_panes()
    u = world.units[index]
    view = unit_view(world, alpha, u)
    sheet = owner_sheet(world, alpha)
    rows = sheet_rows(sheet)
    pane_def = next((p for p in panes if p["id"] == PANE_ID), None)
    pane = pane_geometry(pane_def, view, rows)
    b0 = world.bases[0]
    stats = []
    for lab, r in BC.STAT_RECTS:
        stats.append({"label": lab, "value": stat_value(lab, b0), "rect": list(r)})
    prow = panel_rows(view)
    prows = [{"text": t, "rect": [PANEL_ROW0[0], PANEL_ROW0[1] + PANEL_PITCH * i,
                                  PANEL_ROW0[0] + 180, PANEL_ROW0[1] + PANEL_PITCH * i + 11]}
             for i, t in enumerate(prow)]
    model = {"schema": "smac-unitscreen/1", "screen": [SCREEN_W, SCREEN_H],
             "source": {"sav": os.path.basename(SAV), "turns": TURNS,
                        "unit_index": view["i"], "year": world.sv.year},
             "unit": view, "sheet": sheet,
             "menu": [{"text": t, "rect": list(r)} for t, r in BC.MENU],
             "tabs": [{"text": t, "rect": list(r)} for t, r in BC.TABS],
             "stats": stats,
             "panel": {"title": PANEL_TITLE[0], "rect": list(PANEL_TITLE[1]),
                       "rows": prows},
             "pane": {"id": pane["id"], "xs": pane["xs"], "caption": pane["caption"],
                      "rect": list(pane["rect"]), "rows": list(pane["rows"]),
                      "buttons": list(pane["buttons"]),
                      "text_r": [list(r) for r in pane["text_r"]],
                      "btn_r": [list(r) for r in pane["btn_r"]],
                      "ok_r": list(pane["ok_r"]),
                      "cancel_r": list(pane["cancel_r"])}}
    return model, pane


def digest_of(model):
    blob = json.dumps(model, sort_keys=True, separators=(",", ":"))
    return sha16_bytes(blob.encode("utf-8")), blob


def text_lines(model):
    u = model["unit"]
    out = ["UNIT %s owner=%d faction=%s type=%d x=%d y=%d flag=0x%08x "
           "order_byte=%d orders=%s home_base=%d support=%s"
           % (u["name"], u["owner"], u["faction"], u["type"], u["x"], u["y"],
              u["flag"], u["order_byte"], u["order_name"], u["home_base"],
              u["support"]),
           "SHEET " + "; ".join("%d:%s@%d,%d:%s" % (s["i"], s["name"], s["x"],
                                                    s["y"], s["order_name"])
                                for s in model["sheet"]),
           "MENU " + " ".join(x["text"] for x in model["menu"]),
           "TABS " + " ".join(x["text"] for x in model["tabs"]),
           "STATS " + " ".join("%s=%s" % (s["label"], s["value"])
                               for s in model["stats"]),
           "PANEL %s | " % model["panel"]["title"]
           + " | ".join(r["text"] for r in model["panel"]["rows"]),
           "PANE %s xs=%d caption=%r rect=%s buttons=%s"
           % (model["pane"]["id"], model["pane"]["xs"], model["pane"]["caption"],
              ",".join(str(v) for v in model["pane"]["rect"]),
              ",".join(model["pane"]["buttons"]))]
    for r in model["pane"]["rows"]:
        out.append("ROW " + r)
    return out

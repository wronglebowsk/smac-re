#!/usr/bin/env python3
"""B105 core - city/report list screen model from the live sim World (slice P63).

Same harness as B93/B99: the live state is one simulated round of the B44 AI
loop over m54b_clean.SAV; the OWNER's bases (own_player = 3, UNIV) are rendered
as an 800x600 city/report list view:
  * background: shipped programs/Icons.pcx (800x600, B68 pinned sha16)
  * measured chrome from evidence/fixtures/m45a_post.png (B93: top menu
    EXPLORE/DISCOVER/GOVERNOR/BUILD/CONQUER, tabs RESOURCE/SUPPORT/PSYCH,
    left NUTRIENTS/MINERALS/ENERGY from base 0, right panel retitled
    CITY REPORT here)
  * parsed Script.txt PRODQUEUE listbox pane (props xs=500, `listbox` +
    buttons Help/Workshop/Design Unit) laid out with the B55/B68/B93 pane
    stacking convention at B93's queue origin (139,402); the caption is the
    report header `City Report <FACTION> - <n> base(s)`
  * listbox rows: one row per live base owned by the player, carrying the
    base name, its SIZE (live pop) and its PRODUCTION (item_name).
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

SAV = BC.SAV
MAP = BC.MAP
RULES = BC.RULES
PANES = BC.PANES
FIXTURE = BC.FIXTURE
OCRSCAN = BC.OCRSCAN
PLAY = BC.PLAY

SCREEN_W, SCREEN_H = 800, 600
TURNS = 1
PANE_ID = "PRODQUEUE"
PANE_XS = 500
N_BASES = 18
N_UNITS = 81
OWNER_ID = 3
OWNER_FACTION = "UNIV"
OWNER_BASES = (0,)
ALT_OWNER = 2
ALT_OWNER_IDS = (1, 2, 6, 10)
ALT5_OWNER_IDS = (4, 12, 16)
PANEL_TITLE = ("CITY REPORT", (604, 40, 748, 69))
PANEL_ROW0 = (608, 61)
PANEL_PITCH = 11
PANEL_ROWS = ("OWNER", "BASES", "POPULATION", "PRODUCTION", "ENERGY")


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


def owner_bases(world, owner):
    """Live World bases owned by `owner`, in World order."""
    return [b for b in world.bases if b["owner"] == owner]


def owner_rows(world, alpha, owner):
    """The city-report rows for `owner`: name, live size (pop), production."""
    out = []
    for b in owner_bases(world, owner):
        q = b.get("queue")
        out.append({"i": b["i"], "name": b["name"], "size": b["pop"],
                    "queue": q, "production": BC.item_name(world, alpha, q),
                    "x": b["x"], "y": b["y"]})
    return out


def row_text(r):
    return "%s size %d production %s" % (r["name"].upper(), r["size"],
                                         r["production"])


def caption_for(alpha, owner, n_bases):
    return "City Report %s - %d base%s" % (faction_label(alpha, owner),
                                           n_bases,
                                           "" if n_bases == 1 else "s")


def pane_geometry(pane, caption, rows, origin=None):
    """Script.txt PRODQUEUE listbox pane, B55/B68/B93 stacking."""
    from . import uiflow as u
    props = pane.get("props", {})
    w = int(props.get("xs", PANE_XS))
    btns = [x["text"] for x in pane.get("widgets", []) if x.get("kind") == "button"]
    if origin is None:
        origin = BC.QUEUE_ORIGIN
    x0, y0 = origin
    h = (2 * u.PAD + (u.HDR if caption else 0) + len(rows) * u.ROW_H
         + len(btns) * u.ROW_H + 2 * u.ROW_H)
    bx0, bx1 = x0 + u.PAD, x0 + w - u.PAD
    cur = y0 + u.PAD + (u.HDR if caption else 0)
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
            "caption": caption, "rows": list(rows), "text_r": text_r,
            "buttons": btns, "btn_r": btn_r, "ok_r": ok_r, "cancel_r": cancel_r}


def stat_value(lab, b0):
    """Left-panel stat strings from the live base-0 record (NUTRIENTS unmodeled)."""
    if lab == "NUTRIENTS":
        return "-"
    return str(b0["storage"]) if lab == "MINERALS" else str(b0["gross"])


def panel_rows(alpha, owner, bases, rows):
    """The right-panel summary rows for the city report."""
    pop = sum(r["size"] for r in rows)
    prod = rows[0]["production"] if rows else "(none)"
    return ["OWNER %d %s" % (owner, faction_label(alpha, owner)),
            "BASES %d" % len(rows),
            "POPULATION %d" % pop,
            "PRODUCTION %s" % prod,
            "ENERGY %d" % bases[0]["gross"]]


def build_model(world=None, alpha=None, panes=None, owner=None):
    if world is None:
        world, _res = live_state()
    alpha = alpha or load_alpha()
    panes = panes or load_panes()
    if owner is None:
        owner = world.sv.own_player
    bases = owner_bases(world, owner)
    rows = owner_rows(world, alpha, owner)
    rtexts = [row_text(r) for r in rows]
    pane_def = next((p for p in panes if p["id"] == PANE_ID), None)
    cap = caption_for(alpha, owner, len(rows))
    pane = pane_geometry(pane_def, cap, rtexts)
    b0 = world.bases[0]
    stats = []
    for lab, r in BC.STAT_RECTS:
        stats.append({"label": lab, "value": stat_value(lab, b0), "rect": list(r)})
    prow = panel_rows(alpha, owner, bases, rows)
    prows = [{"text": t, "rect": [PANEL_ROW0[0], PANEL_ROW0[1] + PANEL_PITCH * i,
                                  PANEL_ROW0[0] + 180, PANEL_ROW0[1] + PANEL_PITCH * i + 11]}
             for i, t in enumerate(prow)]
    model = {"schema": "smac-reportscreen/1", "screen": [SCREEN_W, SCREEN_H],
             "source": {"sav": os.path.basename(SAV), "turns": TURNS,
                        "owner": owner, "year": world.sv.year},
             "owner": {"id": owner, "faction": faction_label(alpha, owner),
                       "n_bases": len(rows),
                       "population": sum(r["size"] for r in rows),
                       "production": rows[0]["production"] if rows else "(none)",
                       "energy": bases[0]["gross"] if bases else 0},
             "bases": rows,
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
    o = model["owner"]
    out = ["CITY REPORT owner=%d faction=%s bases=%d population=%d "
           "production=%s energy=%d"
           % (o["id"], o["faction"], o["n_bases"], o["population"],
              o["production"], o["energy"])]
    for b in model["bases"]:
        out.append("BASE %d %s size=%d production=%s x=%d y=%d"
                   % (b["i"], b["name"], b["size"], b["production"],
                      b["x"], b["y"]))
    out.append("MENU " + " ".join(x["text"] for x in model["menu"]))
    out.append("TABS " + " ".join(x["text"] for x in model["tabs"]))
    out.append("STATS " + " ".join("%s=%s" % (s["label"], s["value"])
                                   for s in model["stats"]))
    out.append("PANEL %s | " % model["panel"]["title"]
               + " | ".join(r["text"] for r in model["panel"]["rows"]))
    out.append("PANE %s xs=%d caption=%r rect=%s buttons=%s"
               % (model["pane"]["id"], model["pane"]["xs"], model["pane"]["caption"],
                  ",".join(str(v) for v in model["pane"]["rect"]),
                  ",".join(model["pane"]["buttons"])))
    for r in model["pane"]["rows"]:
        out.append("ROW " + r)
    return out

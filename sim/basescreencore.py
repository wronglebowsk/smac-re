#!/usr/bin/env python3
"""B93 core - base/status screen model from the live sim World (slice P51).

The live state is one simulated round of the B44 AI loop over m54b_clean.SAV;
the FIRST base of the live World is rendered as an 800x600 base/status screen:
  * background: shipped programs/Icons.pcx (800x600, B68 pinned sha16)
  * measured base-screen chrome from evidence/fixtures/m45a_post.png
    (top menu EXPLORE/DISCOVER/GOVERNOR/BUILD/CONQUER, tabs RESOURCE/SUPPORT/
    PSYCH, left NUTRIENTS/MINERALS/ENERGY labels, right BASE FACILITIES)
  * the parsed Script.txt PRODQUEUE pane (props xs=500, caption
    `$BASENAME0 Production Orders`, buttons Help/Workshop/Design Unit) laid
    out with sim.uiflow PAD/HDR/ROW_H stacking and anchored at the fixture
    queue origin (139,402)
  * labels parsed from alpha.json (FACTIONS/FACILITIES) + the save design
    table (world.type_name).
No box, no /proc, no gdb, no game-binary load.
"""
import hashlib
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

SAV = os.path.join(ROOT, "programs", "saves", "m54b_clean.SAV")
MAP = os.path.join(ROOT, "programs", "maps", "planet.MP")
RULES = os.path.join(ROOT, "data", "alpha.json")
PANES = os.path.join(ROOT, "script_parsed.json")
FIXTURE = os.path.join(ROOT, "evidence", "fixtures", "m45a_post.png")
OCRSCAN = os.path.join(ROOT, "evidence", "m54a", "ocrscan.json")
PLAY = os.path.join(ROOT, "scripts", "smac_play.py")

SCREEN_W, SCREEN_H = 800, 600
TURNS = 1
BASE_INDEX = 0
QUEUE_ORIGIN = (139, 402)
SENTINELS = (-39, -38, 0xFFFFFFDA)

# measured from evidence/fixtures/m45a_post.png (tesseract psm 6 tsv, 1x pixels)
MENU = [("EXPLORE", (56, 2, 157, 22)), ("DISCOVER", (198, 11, 275, 22)),
        ("GOVERNOR", (355, 10, 430, 22)), ("BUILD", (486, 8, 583, 22)),
        ("CONQUER", (639, 11, 713, 25))]
TABS = [("RESOURCE", (228, 238, 311, 249)), ("SUPPORT", (364, 238, 436, 249)),
        ("PSYCH", (505, 238, 554, 249))]
STAT_RECTS = [("NUTRIENTS", (88, 40, 171, 51)),
              ("MINERALS", (235, 289, 300, 299)),
              ("ENERGY", (242, 310, 297, 320))]
FAC_TITLE = ("BASE FACILITIES", (604, 40, 748, 69))
FAC_ROW0 = (608, 61)


def sha16_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def sha16_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def load_panes():
    with open(PANES, encoding="utf-8") as fh:
        return json.load(fh)


def load_alpha():
    with open(RULES, encoding="utf-8") as fh:
        return json.load(fh)


def live_state(turns=TURNS, sav=SAV):
    """The live sim model state: one round of the B44 loop's World."""
    from . import ai as soai
    res = soai.simulate(sav, MAP, RULES, turns)
    return res["world"], res


def faction_label(alpha, owner):
    rows = alpha.get("FACTIONS") or []
    if 1 <= int(owner) <= len(rows):
        return rows[int(owner) - 1]["fields"][0]
    return "FACTION %d" % owner


def facility_labels(alpha, ids):
    rows = alpha.get("FACILITIES") or []
    out = []
    for i in ids:
        out.append(rows[i]["fields"][0] if 0 <= i < len(rows) else "FACILITY %d" % i)
    return out


def item_name(world, alpha, q):
    if q in SENTINELS:
        return "(none)"
    if 0 <= q < 64:
        nm = world.type_name(q)
        return nm if nm else "TYPE %d" % q
    rows = alpha.get("FACILITIES") or []
    j = q - 1                      # ALPHA_SHIFT = 1 (sim.economy.item_name)
    if 0 <= j < len(rows):
        return rows[j]["fields"][0]
    return "ITEM %d" % q


def pane_geometry(pane, base_name, rows, origin=QUEUE_ORIGIN):
    """Script.txt PRODQUEUE pane laid out with the B55/B68 stacking convention."""
    from . import uiflow as u
    props = pane.get("props", {})
    w = int(props.get("xs", 400))
    cap = next((x["text"] for x in pane.get("widgets", [])
                if x.get("kind") == "caption"), None)
    if cap:
        cap = cap.replace("$BASENAME0", base_name)
    btns = [x["text"] for x in pane.get("widgets", []) if x.get("kind") == "button"]
    x0, y0 = origin
    h = (2 * u.PAD + (u.HDR if cap else 0) + len(rows) * u.ROW_H
         + len(btns) * u.ROW_H + 2 * u.ROW_H)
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


def build_model(world=None, alpha=None, panes=None, index=BASE_INDEX):
    if world is None:
        world, _res = live_state()
    alpha = alpha or load_alpha()
    panes = panes or load_panes()
    b = world.bases[index]
    fac_ids = list(b.get("facilities") or [])
    fac_names = facility_labels(alpha, fac_ids)
    prod = item_name(world, alpha, b.get("queue"))
    base = {"name": b["name"], "owner": b["owner"],
            "faction": faction_label(alpha, b["owner"]),
            "pop": b["pop"], "growth": b["growth"], "storage": b["storage"],
            "queue": b["queue"], "production": prod,
            "facilities": fac_ids, "facility_labels": fac_names,
            "gross": b["gross"], "c4": b["c4"], "x": b["x"], "y": b["y"],
            "index": b["i"]}
    pane_def = next((p for p in panes if p["id"] == "PRODQUEUE"), None)
    rows = ["POP %d  GROWTH %d  STORAGE %d" % (b["pop"], b["growth"], b["storage"]),
            "PRODUCTION: %s" % prod]
    pane = pane_geometry(pane_def, b["name"], rows)
    stats = []
    for lab, r in STAT_RECTS:
        val = ("-" if lab == "NUTRIENTS" else
               str(b["storage"]) if lab == "MINERALS" else str(b["gross"]))
        stats.append({"label": lab, "value": val, "rect": list(r)})
    fac_rows = [{"name": nm, "rect": [FAC_ROW0[0], FAC_ROW0[1] + 11 * i,
                                      FAC_ROW0[0] + 180, FAC_ROW0[1] + 11 * i + 11]}
                for i, nm in enumerate(fac_names)]
    model = {"schema": "smac-basescreen/1", "screen": [SCREEN_W, SCREEN_H],
             "source": {"sav": os.path.basename(SAV), "turns": TURNS,
                        "base_index": base["index"], "year": world.sv.year},
             "base": base,
             "menu": [{"text": t, "rect": list(r)} for t, r in MENU],
             "tabs": [{"text": t, "rect": list(r)} for t, r in TABS],
             "stats": stats,
             "facilities_panel": {"title": FAC_TITLE[0], "rect": list(FAC_TITLE[1]),
                                  "rows": fac_rows},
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
    b = model["base"]
    out = ["BASE %s owner=%d faction=%s pop=%d growth=%d storage=%d queue=%d "
           "production=%s gross=%d c4=%d x=%d y=%d"
           % (b["name"], b["owner"], b["faction"], b["pop"], b["growth"],
              b["storage"], b["queue"], b["production"], b["gross"], b["c4"],
              b["x"], b["y"]),
           "FACILITIES " + " ".join("%d:%s" % (i, n) for i, n in
                                    zip(b["facilities"], b["facility_labels"])),
           "MENU " + " ".join(x["text"] for x in model["menu"]),
           "TABS " + " ".join(x["text"] for x in model["tabs"]),
           "STATS " + " ".join("%s=%s" % (s["label"], s["value"])
                               for s in model["stats"]),
           "FACPANEL %s | " % model["facilities_panel"]["title"]
           + " | ".join(r["name"] for r in model["facilities_panel"]["rows"]),
           "PANE %s xs=%d caption=%r rect=%s buttons=%s"
           % (model["pane"]["id"], model["pane"]["xs"], model["pane"]["caption"],
              ",".join(str(v) for v in model["pane"]["rect"]),
              ",".join(model["pane"]["buttons"]))]
    for r in model["pane"]["rows"]:
        out.append("ROW " + r)
    return out

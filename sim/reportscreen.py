#!/usr/bin/env python3
"""B105 - city/report list screen from live state (slice P63); Tier B
(runnable accept + discriminating assertions, named mutants in
scripts/b105_mutate.py).

    python3 -u -m sim.reportscreen
prints `PASS B105: <n>/<n> gates  digest <hex16>` and writes
evidence/b105_reportscreen.txt (+ text digest lines) and
evidence/b105_reportscreen.png.

The live state is one round of the B44 loop's World over m54b_clean.SAV; the
OWNER's bases (own_player 3, UNIV) are rendered as a city/report list view
with the shipped Icons.pcx asset, the B93 measured chrome and the parsed
Script.txt PRODQUEUE listbox pane geometry.
No box, no /proc, no gdb, no game-binary load.
"""
import hashlib
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import basescreencore as BC  # noqa: E402
from sim import reportscreencore as RC  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
EVID_TXT = os.path.join(EVID, "b105_reportscreen.txt")
EVID_PNG = os.path.join(EVID, "b105_reportscreen.png")

PINS = {"script": "3bd5acf76a8bbfe8", "alpha": "bac04f33eb692085",
        "fixture": "f9d1a85e04ee71bc", "icons": "e1e7e213717bb350",
        "sav": "74d0f44ab9b9290b"}
DIGEST_PIN = "7833abaa032e0863"
PNG_PIN = "9d6048fdec54048f"
OCR_LABELS = ("explore", "discover", "governor", "build", "conquer",
              "resource", "support", "psych", "nutrients", "minerals",
              "energy", "base", "facilities")
# independent pinned label expectations (NOT read from BC.MENU/BC.TABS, so a
# mutation of the layout constants cannot move both sides of the G3 compare)
EXPECT_MENU = ("EXPLORE", "DISCOVER", "GOVERNOR", "BUILD", "CONQUER")
EXPECT_TABS = ("RESOURCE", "SUPPORT", "PSYCH")
EXPECT_CAPTION = "City Report UNIV - 1 base"
EXPECT_ROW = ["UNIVERSITY BASE size 3 production Scout Patrol"]
EXPECT_PANEL = ["OWNER 3 UNIV", "BASES 1", "POPULATION 3",
                "PRODUCTION Scout Patrol", "ENERGY 2"]


def _in_screen(r):
    return len(r) == 4 and 0 <= r[0] < r[2] <= BC.SCREEN_W and 0 <= r[1] < r[3] <= BC.SCREEN_H


def _in_rect(r, outer):
    return (outer[0] <= r[0] and r[2] <= outer[2]
            and outer[1] <= r[1] and r[3] <= outer[3])


def gate_g0():
    pans = BC.load_panes()
    pq = next((p for p in pans if p["id"] == "PRODQUEUE"), None)
    kinds = [w["kind"] for w in pq["widgets"]] if pq else []
    cap = next((w["text"] for w in pq["widgets"]
                if w["kind"] == "caption"), None) if pq else None
    btns = [w["text"] for w in pq["widgets"]
            if w["kind"] == "button"] if pq else []
    p_ok = (len(pans) == 1357 and pq is not None
            and pq.get("props", {}).get("xs") == 500
            and cap == "$BASENAME0 Production Orders"
            and kinds == ["caption", "listbox", "button", "button", "button"]
            and btns == ["Help", "Workshop", "Design Unit"])
    alpha = BC.load_alpha()
    a_ok = (len(alpha["FACTIONS"]) == 7 and len(alpha["FACILITIES"]) == 71
            and RC.faction_label(alpha, 3) == "UNIV")
    shas = {"script": BC.sha16_file(BC.PANES), "alpha": BC.sha16_file(BC.RULES),
            "fixture": BC.sha16_file(BC.FIXTURE), "icons": BC.sha16_file(
                os.path.join(ROOT, "programs", "Icons.pcx")),
            "sav": BC.sha16_file(BC.SAV)}
    pin_ok = all(shas[k] == PINS[k] for k in PINS)
    from PIL import Image
    sz_ok = (Image.open(BC.FIXTURE).size == (800, 600)
             and Image.open(os.path.join(ROOT, "programs", "Icons.pcx")).size == (800, 600))
    ocr = json.load(open(BC.OCRSCAN, encoding="utf-8"))
    rec = next((r for r in ocr if r.get("png") == "m45a_post.png"), {})
    txt = (rec.get("text") or "").lower()
    ocr_ok = bool(rec) and all(w in txt for w in OCR_LABELS)
    src = open(BC.PLAY, encoding="utf-8", errors="replace").read()
    m = re.search(r"^BASE_WORDS = \(([^)]*)\)", src, re.M)
    bw = tuple(re.findall(r'"([a-z]+)"', m.group(1))) if m else ()
    bw_ok = bw == ("governor", "nutrients", "conquer", "discover")
    ok = (p_ok and a_ok and pin_ok and sz_ok and ocr_ok and bw_ok)
    row = ("g0 panes=%d prodqueue=%s alpha=%s pins=%s sizes=%s ocr_labels=%s "
           "base_words=%s ok=%s"
           % (len(pans), p_ok, a_ok, pin_ok, sz_ok, ocr_ok, bw, ok))
    return ok, row


def gate_g1(alpha, model0, digest0):
    from sim import save as sosave, base as sobase
    world, _res = RC.live_state()
    sv = sosave.parse(BC.SAV)
    dec = sobase.decode(sv.data, sv.bases[0]["off"], 0)
    own = RC.owner_bases(world, RC.OWNER_ID)
    b0 = model0["bases"][0] if model0["bases"] else {}
    field_ok = (len(world.bases) == RC.N_BASES and len(world.units) == RC.N_UNITS
                and world.sv.year == 2150
                and world.sv.own_player == RC.OWNER_ID == sv.own_player == 3
                and tuple(b["i"] for b in own) == RC.OWNER_BASES
                and len(own) == 1 and b0.get("i") == 0
                and own[0]["name"] == dec["name"] == b0["name"] == "University Base"
                and own[0]["owner"] == dec["owner"] == 3
                and own[0]["pop"] == dec["pop"] == b0["size"] == 3
                and own[0]["queue"] == dec["queue"] == b0["queue"] == 2
                and own[0]["growth"] == dec["growth"]
                and own[0]["storage"] == dec["storage"]
                and own[0]["gross"] == dec["gross"]
                and (own[0]["x"], own[0]["y"]) == (28, 42) == (b0["x"], b0["y"]))
    prod_ok = (b0.get("production") == "Scout Patrol"
               and b0["production"] == world.type_name(2)
               and b0.get("queue") == own[0]["queue"] == 2
               and b0["production"] == BC.item_name(world, alpha, own[0]["queue"]))
    # item decoder semantics: sentinel ids -> (none); alpha FACILITIES ids (>=64, shift 1)
    # -> the facility row; unknown ids -> ITEM <q>
    q_ok = (BC.item_name(world, alpha, -39) == BC.item_name(world, alpha, -38)
            == BC.item_name(world, alpha, 0xFFFFFFDA) == "(none)"
            and BC.item_name(world, alpha, 65) == alpha["FACILITIES"][64]["fields"][0]
            and BC.item_name(world, alpha, -1) == "ITEM -1")
    # save baseline: the live World keeps the save's year 2150 and own_player 3
    base_ok = (sv.year == 2150 and world.sv.year == sv.year
               and sv.own_player == world.sv.own_player == 3)
    rows2 = RC.owner_rows(world, alpha, RC.ALT_OWNER)
    alt_ok = (tuple(r["i"] for r in rows2) == RC.ALT_OWNER_IDS
              and [r["name"] for r in rows2] ==
              ["Gaia's Landing", "The Hive", "U.N. Headquarters",
               "People's Endeavor"]
              and [r["size"] for r in rows2] == [3, 4, 3, 4]
              and [r["production"] for r in rows2] ==
              ["ITEM 130", "ITEM -6", "ITEM 128", "ITEM 131"]
              and tuple(b["i"] for b in RC.owner_bases(world, 5)) ==
              RC.ALT5_OWNER_IDS)
    model_alt, _p = RC.build_model(world, alpha, None, owner=RC.ALT_OWNER)
    dig_alt, _blob_alt = RC.digest_of(model_alt)
    alt_diff = (len(model0["bases"]) == 1 and len(model_alt["bases"]) == 4
                and model_alt["owner"]["faction"] == RC.faction_label(alpha, 2)
                and dig_alt != digest0)
    ok = field_ok and prod_ok and q_ok and base_ok and alt_ok and alt_diff
    row = ("g1 bases=%d units=%d year=%d owner=%d own_bases=%s base0=%s "
           "size=%d queue=%d prod=%s xy=%d,%d faction=%s qsem=%s base=%s "
           "alt2=%d alt5=%s alt_diff=%s ok=%s"
           % (len(world.bases), len(world.units), world.sv.year,
              world.sv.own_player, tuple(b["i"] for b in own), b0.get("name"),
              b0.get("size", -1), b0.get("queue", -1), b0.get("production"),
              b0.get("x", -1), b0.get("y", -1),
              RC.faction_label(alpha, 3), q_ok, base_ok, len(rows2),
              tuple(b["i"] for b in RC.owner_bases(world, 5)), alt_diff, ok))
    return ok, row


def gate_g2(alpha, model0):
    pans = BC.load_panes()
    pq = next(p for p in pans if p["id"] == "PRODQUEUE")
    pn = model0["pane"]
    x0, y0 = BC.QUEUE_ORIGIN
    h = 2 * 8 + 30 + len(EXPECT_ROW) * 20 + 3 * 20 + 2 * 20
    exp_rect = [x0, y0, x0 + 500, y0 + h]
    cap_ok = pn["caption"] == EXPECT_CAPTION
    rect_ok = pn["rect"] == exp_rect
    btn_ok = pn["buttons"] == ["Help", "Workshop", "Design Unit"]
    chrome_ok = bool(pn["ok_r"]) and bool(pn["cancel_r"])
    child_rects = [t for t in pn["text_r"]] + [b for b in pn["btn_r"]] + [pn["ok_r"], pn["cancel_r"]]
    inside = all(_in_rect(r, pn["rect"]) and _in_screen(r) for r in child_rects)
    alt_cap = (RC.pane_geometry(pq, RC.caption_for(alpha, 2, 1), pn["rows"])["caption"]
               == "City Report HIVE - 1 base")
    alt_rect = (RC.pane_geometry(pq, pn["caption"], pn["rows"] + ["extra row"])["rect"][3]
                != pn["rect"][3])
    alt_cap2 = (RC.caption_for(alpha, 3, 4) == "City Report UNIV - 4 bases"
                and RC.caption_for(alpha, 3, 1) != RC.caption_for(alpha, 3, 2))
    # the geometry must READ the parsed pane props/widgets (not hardcoded 500/3 buttons)
    wide = RC.pane_geometry(dict(pq, props={"xs": 600}), pn["caption"], pn["rows"])
    wide_ok = (wide["rect"][2] - wide["rect"][0] == 600
               and wide["rect"][2] == x0 + 600 and wide["rect"][3] == pn["rect"][3])
    pqb = dict(pq, widgets=list(pq["widgets"]) + [{"kind": "button", "text": "Extra"}])
    ext = RC.pane_geometry(pqb, pn["caption"], pn["rows"])
    btn_read_ok = (ext["rect"][3] == pn["rect"][3] + 20
                   and ext["buttons"][-1] == "Extra" and len(ext["btn_r"]) == 4)
    ok = (cap_ok and rect_ok and btn_ok and chrome_ok and inside and alt_cap
          and alt_rect and alt_cap2 and wide_ok and btn_read_ok)
    row = ("g2 caption=%r xs=%d rect=%s buttons=%s okcancel=%s children_in=%s "
           "alt_caption=%s alt_rows_changes_height=%s alt_plural=%s xs600=%s "
           "btn_read=%s ok=%s"
           % (pn["caption"], pn["xs"], pn["rect"], pn["buttons"], chrome_ok,
              inside, alt_cap, alt_rect, alt_cap2, wide_ok, btn_read_ok, ok))
    return ok, row


def gate_g3(alpha, model0, digest0):
    menu_ok = tuple(x["text"] for x in model0["menu"]) == EXPECT_MENU
    tabs_ok = tuple(x["text"] for x in model0["tabs"]) == EXPECT_TABS
    st = {s["label"]: s["value"] for s in model0["stats"]}
    stats_ok = st == {"NUTRIENTS": "-", "MINERALS": "0", "ENERGY": "2"}
    pnl = model0["panel"]
    rows = [r["text"] for r in pnl["rows"]]
    exp_rects = [[608, 61 + 11 * i, 788, 72 + 11 * i] for i in range(len(EXPECT_PANEL))]
    rects_ok = [r["rect"] for r in pnl["rows"]] == exp_rects
    panel_ok = (pnl["title"] == "CITY REPORT" and rows == EXPECT_PANEL
                and rects_ok)
    pane = model0["pane"]
    rows_ok = (pane["rows"] == EXPECT_ROW and pane["caption"] == EXPECT_CAPTION)
    # panel rows are DERIVED from the live list: a perturbed size moves POPULATION,
    # a 2-row list moves BASES/POPULATION, and PRODUCTION = the FIRST (selected) base
    fx = [{"gross": 2}]
    prow4 = RC.panel_rows(alpha, 3, fx, [dict(model0["bases"][0], size=4)])
    prowt = RC.panel_rows(alpha, 3, fx, [model0["bases"][0],
                                         {"size": 7, "production": "X"}])
    live_ok = (prow4 == ["OWNER 3 UNIV", "BASES 1", "POPULATION 4",
                         "PRODUCTION Scout Patrol", "ENERGY 2"]
               and prowt[1] == "BASES 2" and prowt[2] == "POPULATION 10"
               and prowt[3] == "PRODUCTION Scout Patrol"
               and RC.panel_rows(alpha, 2, [{"gross": 0}], []) ==
               ["OWNER 2 HIVE", "BASES 0", "POPULATION 0",
                "PRODUCTION (none)", "ENERGY 0"])
    all_r = ([*(x["rect"] for x in model0["menu"]), *(x["rect"] for x in model0["tabs"]),
              *(s["rect"] for s in model0["stats"]), pnl["rect"],
              *(r["rect"] for r in pnl["rows"]), pane["rect"]]
             + [*pane["text_r"], *pane["btn_r"], pane["ok_r"], pane["cancel_r"]])
    bounds_ok = all(_in_screen(r) for r in all_r)
    model_alt = json.loads(json.dumps(model0))
    model_alt["bases"][0]["size"] += 1
    d_alt, _ = RC.digest_of(model_alt)
    alt_diff = d_alt != digest0
    ok = (menu_ok and tabs_ok and stats_ok and panel_ok and rows_ok
          and live_ok and bounds_ok and alt_diff)
    row = ("g3 menu=%s tabs=%s stats=%s panel=%s rows=%s live_panel=%s "
           "rects_in=%d alt_digest_differs=%s ok=%s"
           % (menu_ok, tabs_ok, stats_ok, panel_ok, rows_ok, live_ok, len(all_r),
              alt_diff, ok))
    return ok, row


def render_png(model):
    from PIL import ImageDraw, ImageFont
    from sim import hud as sohud
    img, _sha = sohud.load_icons()
    d = ImageDraw.Draw(img)
    font = ImageFont.load_default()
    for it in model["menu"]:
        r = it["rect"]
        d.rectangle([r[0], r[1], r[2], r[3]], fill=(26, 38, 58), outline=(120, 140, 180))
        d.text((r[0] + 4, r[1] + 3), it["text"], fill=(245, 238, 180), font=font)
    for it in model["tabs"]:
        r = it["rect"]
        d.rectangle([r[0], r[1], r[2], r[3]], fill=(40, 56, 80), outline=(140, 160, 190))
        d.text((r[0] + 2, r[1] + 1), it["text"], fill=(235, 240, 220), font=font)
    for s in model["stats"]:
        r = s["rect"]
        d.text((r[0], r[1]), s["label"], fill=(245, 238, 180), font=font)
        d.text((r[0] + 110, r[1]), s["value"], fill=(190, 230, 190), font=font)
    pnl = model["panel"]
    r = pnl["rect"]
    d.rectangle([r[0], r[1], r[2], r[3]], fill=(26, 38, 58), outline=(120, 140, 180))
    d.text((r[0] + 4, r[1] + 9), pnl["title"], fill=(245, 238, 180), font=font)
    for row in pnl["rows"]:
        d.text((row["rect"][0], row["rect"][1]), row["text"], fill=(225, 230, 215), font=font)
    pn = dict(model["pane"])
    pn["rect"] = tuple(pn["rect"])
    pn["text_r"] = [tuple(x) for x in pn["text_r"]]
    pn["btn_r"] = [tuple(x) for x in pn["btn_r"]]
    pn["ok_r"] = tuple(pn["ok_r"])
    pn["cancel_r"] = tuple(pn["cancel_r"])
    sohud._draw_pane(d, pn, model["pane"]["rows"])
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue(), img


def gate_g4(model0, digest0, alpha):
    png1, img = render_png(model0)
    png2, _ = render_png(model0)
    from PIL import ImageChops
    from sim import hud as sohud
    base_img, _ = sohud.load_icons()
    bbox = ImageChops.difference(img, base_img).getbbox()
    # the render actually paints every declared region (menu/tabs/stats/panel/pane):
    # each region's pixels must differ from the bare Icons.pcx background
    regs = [model0["menu"][0]["rect"], model0["tabs"][0]["rect"],
            model0["stats"][0]["rect"], model0["panel"]["rect"],
            model0["pane"]["rect"]]
    region_ok = all(
        ImageChops.difference(img.crop(tuple(r)), base_img.crop(tuple(r))).getbbox()
        is not None for r in regs)
    # a content change (a different list row / panel row) must change the rendered bytes
    alt_m = json.loads(json.dumps(model0))
    alt_m["pane"]["rows"][0] = "UNIVERSITY BASE size 4 production Scout Patrol"
    alt_m["panel"]["rows"][0]["text"] = "OWNER X"
    png_alt, _img_alt = render_png(alt_m)
    png_sensitive = png_alt != png1
    png_sha = BC.sha16_bytes(png1)
    got_dig, blob = RC.digest_of(model0)
    lines = RC.text_lines(model0)
    txt_ok = (len(lines) == 8
              and lines[0].startswith("CITY REPORT owner=3 faction=UNIV bases=1 ")
              and any(l.startswith("BASE 0 University Base size=3 production=Scout Patrol")
                      for l in lines)
              and any(l == "ROW UNIVERSITY BASE size 3 production Scout Patrol"
                      for l in lines)
              and any("OWNER 3 UNIV | BASES 1 | POPULATION 3 | "
                      "PRODUCTION Scout Patrol | ENERGY 2" in l for l in lines))
    ok = (png1 == png2 and img.size == (800, 600) and img.mode == "RGB"
          and bbox is not None and region_ok and png_sensitive
          and png_sha == PNG_PIN
          and got_dig == digest0 and got_dig == DIGEST_PIN
          and hashlib.sha256(blob.encode()).hexdigest()[:16] == got_dig and txt_ok)
    row = ("g4 png_bytes=%d png_sha=%s pin=%s size=%s mode=%s differs_from_icons=%s "
           "regions_painted=%s png_sensitive=%s digest=%s pin=%s text_lines=%d ok=%s"
           % (len(png1), png_sha, PNG_PIN, img.size, img.mode, bbox is not None,
              region_ok, png_sensitive, got_dig, DIGEST_PIN, len(lines), ok))
    return ok, row, png1, lines


def gate_g5(model0, digest0, png1):
    world, _res = RC.live_state()
    alpha = BC.load_alpha()
    pn = BC.load_panes()
    model_b, _p = RC.build_model(world, alpha, pn)
    dig_b, blob_b = RC.digest_of(model_b)
    png_b, _img = render_png(model_b)
    same_model = (json.dumps(model_b, sort_keys=True) ==
                  json.dumps(model0, sort_keys=True))
    lines_a = RC.text_lines(model0)
    lines_b = RC.text_lines(model_b)
    ok = (same_model and dig_b == digest0 and blob_b == RC.digest_of(model0)[1]
          and png_b == png1 and lines_a == lines_b and digest0 == DIGEST_PIN)
    row = ("g5 same_model=%s digest1=%s digest2=%s x2=%s png_same=%s lines=%d ok=%s"
           % (same_model, digest0, dig_b, dig_b == digest0, png_b == png1,
              len(lines_a), ok))
    return ok, row


def evaluate():
    gates, rows = [], []
    alpha = BC.load_alpha()
    world, _res = RC.live_state()
    model0, _pane = RC.build_model(world, alpha, None)
    digest0, _blob = RC.digest_of(model0)
    checks = []
    try:
        ok, row = gate_g0()
    except Exception as e:
        ok, row = False, "g0 EXC %r" % e
    checks.append(("G0", ok, row))
    try:
        ok, row = gate_g1(alpha, model0, digest0)
    except Exception as e:
        ok, row = False, "g1 EXC %r" % e
    checks.append(("G1", ok, row))
    try:
        ok, row = gate_g2(alpha, model0)
    except Exception as e:
        ok, row = False, "g2 EXC %r" % e
    checks.append(("G2", ok, row))
    try:
        ok, row = gate_g3(alpha, model0, digest0)
    except Exception as e:
        ok, row = False, "g3 EXC %r" % e
    checks.append(("G3", ok, row))
    try:
        ok, row, png1, lines = gate_g4(model0, digest0, alpha)
    except Exception as e:
        ok, row, png1, lines = False, "g4 EXC %r" % e, b"", RC.text_lines(model0)
    checks.append(("G4", ok, row))
    try:
        ok, row = gate_g5(model0, digest0, png1)
    except Exception as e:
        ok, row = False, "g5 EXC %r" % e
    checks.append(("G5", ok, row))
    for g, ok, row in checks:
        gates.append((g, ok))
        rows.append(row)
    return gates, rows, digest0, png1, lines


def main(argv=None):
    gates, rows, digest, png, lines = evaluate()
    os.makedirs(EVID, exist_ok=True)
    with open(EVID_PNG, "wb") as fh:
        fh.write(png)
    with open(EVID_TXT, "w", encoding="utf-8") as fh:
        for g, o in gates:
            fh.write("%s %s\n" % (g, "PASS" if o else "FAIL"))
        fh.write("TEXT DIGEST\n")
        for ln in lines:
            fh.write(ln + "\n")
        fh.write("MODEL DIGEST %s\n" % digest)
        fh.write("PNG SHA16 %s\n" % BC.sha16_bytes(png))
        fh.write("\n".join(rows) + "\ndigest %s\n" % digest)
    print("\n".join(rows))
    n_ok = sum(1 for _, o in gates if o)
    good = n_ok == len(gates)
    print(("PASS B105: %d/%d gates  digest %s" if good else
           "FAIL B105: %d/%d gates  digest %s") % (n_ok, len(gates), digest))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())

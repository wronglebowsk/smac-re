#!/usr/bin/env python3
"""B99 - unit/status screen from live state (slice P57); Tier B (runnable
accept + discriminating assertions, named mutants in scripts/b99_mutate.py).

    python3 -u -m sim.unitscreen
prints `PASS B99: <n>/<n> gates  digest <hex16>` and writes
evidence/b99_unitscreen.txt (+ text digest lines) and evidence/b99_unitscreen.png.

The live state is one round of the B44 loop's World over m54b_clean.SAV; the
FIRST unit of the live World (the human's Scout Patrol at University Base) is
rendered with the shipped Icons.pcx asset, the B93 measured chrome and the
parsed Script.txt UNITSELECT pane + the live owner's unit sheet.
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
from sim import unitscreencore as UC  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
EVID_TXT = os.path.join(EVID, "b99_unitscreen.txt")
EVID_PNG = os.path.join(EVID, "b99_unitscreen.png")

PINS = {"script": "3bd5acf76a8bbfe8", "alpha": "bac04f33eb692085",
        "fixture": "f9d1a85e04ee71bc", "icons": "e1e7e213717bb350",
        "sav": "74d0f44ab9b9290b"}
DIGEST_PIN = "e97a6b4caf4dd977"
PNG_PIN = "b722271395684180"
OCR_LABELS = ("explore", "discover", "governor", "build", "conquer",
              "resource", "support", "psych", "nutrients", "minerals",
              "energy", "base", "facilities")
# independent pinned label expectations (NOT read from BC.MENU/BC.TABS, so a
# mutation of the layout constants cannot move both sides of the G3 compare)
EXPECT_MENU = ("EXPLORE", "DISCOVER", "GOVERNOR", "BUILD", "CONQUER")
EXPECT_TABS = ("RESOURCE", "SUPPORT", "PSYCH")
EXPECT_CAPTION = ("Unit Status Scout Patrol Supported from University Base "
                  "Current Orders: No Orders")
EXPECT_PANEL = ["TYPE Scout Patrol", "OWNER 3 UNIV", "LOCATION 28,42",
                "ORDERS No Orders", "SUPPORTED FROM University Base"]
EXPECT_ROWS = ["UNIT %d Scout Patrol 28,42 No Orders" % i
               for i in (0, 3, 7, 11, 15, 21)]


def _in_screen(r):
    return len(r) == 4 and 0 <= r[0] < r[2] <= BC.SCREEN_W and 0 <= r[1] < r[3] <= BC.SCREEN_H


def _in_rect(r, outer):
    return (outer[0] <= r[0] and r[2] <= outer[2]
            and outer[1] <= r[1] and r[3] <= outer[3])


def gate_g0():
    pans = BC.load_panes()
    un = next((p for p in pans if p["id"] == "UNITSELECT"), None)
    su = next((p for p in pans if p["id"] == "SUPPORTEDSELECT"), None)
    cap_un = next((w["text"] for w in un["widgets"]
                   if w["kind"] == "caption"), None) if un else None
    cap_su = next((w["text"] for w in su["widgets"]
                   if w["kind"] == "caption"), None) if su else None
    p_ok = (len(pans) == 1357 and un is not None and su is not None
            and un.get("props", {}).get("xs") == 440
            and su.get("props", {}).get("xs") == 440
            and cap_un == "Unit Status $UNITNAME0 Supported from $BASENAME1 "
                          "Current Orders: $ORDERS4"
            and cap_su == "Supported Unit Status $TYPENAME0 $LOCATION1 "
                          "Current Orders: $ORDERS3")
    alpha = BC.load_alpha()
    o_ok = (len(alpha["ORDERS"]) == 9
            and [r["fields"][0] for r in alpha["ORDERS"]] ==
            ["No Orders", "Sentry/Board Transport", "Hold", "Convoy",
             "Move to", "Move", "Explore", "Road to", "Tube to"])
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
    ok = (p_ok and o_ok and pin_ok and sz_ok and ocr_ok and bw_ok
          and len(alpha["FACTIONS"]) == 7 and len(alpha["FACILITIES"]) == 71)
    row = ("g0 panes=%d unitselect=%s pins=%s sizes=%s ocr_labels=%s base_words=%s "
           "orders=%d factions=%d facilities=%d ok=%s"
           % (len(pans), p_ok, pin_ok, sz_ok, ocr_ok, bw, len(alpha["ORDERS"]),
              len(alpha["FACTIONS"]), len(alpha["FACILITIES"]), ok))
    return ok, row


def gate_g1(alpha, model0, digest0):
    from sim import save as sosave
    world, _res = UC.live_state()
    sv = sosave.parse(BC.SAV)
    su = sv.unit(0)
    u = world.units[0]
    rec = UC.record_of(world, u)
    dec = sv.data[su["off"]:su["off"] + 52]
    field_ok = (len(world.bases) == UC.N_BASES and len(world.units) == UC.N_UNITS
                and (u["x"], u["y"]) == (su["x"], su["y"]) == (28, 42)
                and u["type"] == su["type"] == 2
                and u["owner"] == su["owner"] == sv.own_player == 3
                and u["flag"] == su["flag"] == 0x04000000
                and rec == dec and rec[17] == 0)
    v = model0["unit"]
    view_ok = (v["name"] == "Scout Patrol" and v["faction"] == "UNIV"
               and v["order_byte"] == 0 and v["order_name"] == "No Orders"
               and v["home_base"] == UC.SENTINEL16
               and v["support"] == "University Base" and v["support_index"] == 0
               and v["name"] == world.type_name(su["type"]))
    sheet = model0["sheet"]
    sheet_ok = (len(sheet) == UC.OWNER_UNITS
                and tuple(s["i"] for s in sheet) == UC.OWNER_IDS
                and all(s["name"] == "Scout Patrol" and (s["x"], s["y"]) == (28, 42)
                        and s["order_name"] == "No Orders"
                        and s["support"] == "University Base" for s in sheet)
                and all(s["home_base"] == 0 for s in sheet[1:]))
    rival_v = UC.unit_view(world, alpha, world.units[1])
    model1, _p1 = UC.build_model(world, alpha, None, index=1)
    dig1, _blob1 = UC.digest_of(model1)
    rival_ok = (rival_v["name"] != v["name"] and rival_v["owner"] != v["owner"]
                and rival_v["name"] == "Unity Rover" and rival_v["owner"] == 5
                and rival_v["faction"] == "SPARTANS"
                and rival_v["order_name"] == "Hold"
                and rival_v["support"] == "Fort Survivalist"
                and rival_v["support_index"] == 12 and dig1 != digest0)
    ok = field_ok and view_ok and sheet_ok and rival_ok
    row = ("g1 bases=%d units=%d unit0=%s owner=%d type=%d xy=%d,%d flag=0x%08x "
           "orders=%r home=%d support=%s sheet=%d ids=%s rival=%s ok=%s"
           % (len(world.bases), len(world.units), v["name"], v["owner"], v["type"],
              v["x"], v["y"], v["flag"], v["order_name"], v["home_base"],
              v["support"], len(sheet),
              ",".join(str(s["i"]) for s in sheet), rival_ok, ok))
    return ok, row


def gate_g2(alpha, model0):
    pans = BC.load_panes()
    un = next(p for p in pans if p["id"] == "UNITSELECT")
    pn = model0["pane"]
    h = 2 * 8 + 30 + len(EXPECT_ROWS) * 20 + 2 * 20
    exp_rect = [(BC.SCREEN_W - 440) // 2, (BC.SCREEN_H - h) // 2,
                (BC.SCREEN_W - 440) // 2 + 440, (BC.SCREEN_H - h) // 2 + h]
    cap_ok = pn["caption"] == EXPECT_CAPTION
    rect_ok = pn["rect"] == exp_rect
    btn_ok = pn["buttons"] == []
    chrome_ok = bool(pn["ok_r"]) and bool(pn["cancel_r"])
    child_rects = [t for t in pn["text_r"]] + [b for b in pn["btn_r"]] + [pn["ok_r"], pn["cancel_r"]]
    inside = all(_in_rect(r, pn["rect"]) and _in_screen(r) for r in child_rects)
    view = model0["unit"]
    alt_view = dict(view, name="Z")
    obs = UC.pane_geometry(un, alt_view, pn["rows"])
    alt_cap = obs["caption"] == ("Unit Status Z Supported from University Base "
                                 "Current Orders: No Orders")
    alt_rect = (UC.pane_geometry(un, view, pn["rows"] + ["extra row"])["rect"][3]
                != pn["rect"][3])
    ok = cap_ok and rect_ok and btn_ok and chrome_ok and inside and alt_cap and alt_rect
    row = ("g2 caption=%r xs=%d rect=%s buttons=%s okcancel=%s children_in=%s "
           "alt_caption=%s alt_rows_changes_height=%s ok=%s"
           % (pn["caption"], pn["xs"], pn["rect"], pn["buttons"], chrome_ok,
              inside, alt_cap, alt_rect, ok))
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
    panel_ok = (pnl["title"] == "OWNER UNIT STATUS" and rows == EXPECT_PANEL
                and rects_ok)
    pane = model0["pane"]
    cap_ok = (pane["caption"] == EXPECT_CAPTION
              and all(w in pane["caption"] for w in
                      ("Scout Patrol", "University Base", "No Orders")))
    rows_ok = (pane["rows"] == EXPECT_ROWS
               and [s["i"] for s in model0["sheet"]] == list(UC.OWNER_IDS))
    all_r = ([*(x["rect"] for x in model0["menu"]), *(x["rect"] for x in model0["tabs"]),
              *(s["rect"] for s in model0["stats"]), pnl["rect"],
              *(r["rect"] for r in pnl["rows"]), pane["rect"]]
             + [*pane["text_r"], *pane["btn_r"], pane["ok_r"], pane["cancel_r"]])
    bounds_ok = all(_in_screen(r) for r in all_r)
    model_alt = json.loads(json.dumps(model0))
    model_alt["sheet"] = list(reversed(model_alt["sheet"]))
    d_alt, _ = UC.digest_of(model_alt)
    alt_diff = d_alt != digest0
    ok = (menu_ok and tabs_ok and stats_ok and panel_ok and cap_ok and rows_ok
          and bounds_ok and alt_diff)
    row = ("g3 menu=%s tabs=%s stats=%s panel=%s caption=%s rows=%s rects_in=%d "
           "alt_digest_differs=%s ok=%s"
           % (menu_ok, tabs_ok, stats_ok, panel_ok, cap_ok, rows_ok, len(all_r),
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
    png_sha = BC.sha16_bytes(png1)
    got_dig, blob = UC.digest_of(model0)
    lines = UC.text_lines(model0)
    txt_ok = (len(lines) == 7 + len(EXPECT_ROWS)
              and any(l.startswith("UNIT Scout Patrol") for l in lines)
              and any("ORDERS No Orders" in l for l in lines)
              and any("SUPPORTED FROM University Base" in l for l in lines))
    ok = (png1 == png2 and img.size == (800, 600) and img.mode == "RGB"
          and bbox is not None and png_sha == PNG_PIN
          and got_dig == digest0 and got_dig == DIGEST_PIN
          and hashlib.sha256(blob.encode()).hexdigest()[:16] == got_dig and txt_ok)
    row = ("g4 png_bytes=%d png_sha=%s pin=%s size=%s mode=%s differs_from_icons=%s "
           "digest=%s pin=%s text_lines=%d ok=%s"
           % (len(png1), png_sha, PNG_PIN, img.size, img.mode, bbox is not None,
              got_dig, DIGEST_PIN, len(lines), ok))
    return ok, row, png1, lines


def gate_g5(model0, digest0, png1):
    world, _res = UC.live_state()
    alpha = BC.load_alpha()
    pn = BC.load_panes()
    model_b, _p = UC.build_model(world, alpha, pn)
    dig_b, blob_b = UC.digest_of(model_b)
    png_b, _img = render_png(model_b)
    same_model = (json.dumps(model_b, sort_keys=True) ==
                  json.dumps(model0, sort_keys=True))
    lines_a = UC.text_lines(model0)
    lines_b = UC.text_lines(model_b)
    ok = (same_model and dig_b == digest0 and blob_b == UC.digest_of(model0)[1]
          and png_b == png1 and lines_a == lines_b and digest0 == DIGEST_PIN)
    row = ("g5 same_model=%s digest1=%s digest2=%s x2=%s png_same=%s lines=%d ok=%s"
           % (same_model, digest0, dig_b, dig_b == digest0, png_b == png1,
              len(lines_a), ok))
    return ok, row


def evaluate():
    gates, rows = [], []
    alpha = BC.load_alpha()
    world, _res = UC.live_state()
    model0, _pane = UC.build_model(world, alpha, None)
    digest0, _blob = UC.digest_of(model0)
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
        ok, row, png1, lines = False, "g4 EXC %r" % e, b"", UC.text_lines(model0)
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
    print(("PASS B99: %d/%d gates  digest %s" if good else
           "FAIL B99: %d/%d gates  digest %s") % (n_ok, len(gates), digest))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())

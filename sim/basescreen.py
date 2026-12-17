#!/usr/bin/env python3
"""B93 - base screen from live state (slice P51); Tier B (runnable accept +
discriminating assertions, named mutants in scripts/b93_mutate.py).

    python3 -u -m sim.basescreen
prints `PASS B93: <n>/<n> gates  digest <hex16>` and writes
evidence/b93_basescreen.txt (+ text digest lines) and evidence/b93_basescreen.png.

The live state is one round of the B44 loop's World over m54b_clean.SAV; the
FIRST base is rendered with the shipped Icons.pcx asset, the measured
base-screen chrome (fixture m45a_post.png), the parsed Script.txt PRODQUEUE
pane geometry and labels parsed from alpha.json + the save design table.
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

EVID = os.path.join(ROOT, "evidence")
EVID_TXT = os.path.join(EVID, "b93_basescreen.txt")
EVID_PNG = os.path.join(EVID, "b93_basescreen.png")

PINS = {"script": "3bd5acf76a8bbfe8", "alpha": "bac04f33eb692085",
        "fixture": "f9d1a85e04ee71bc", "icons": "e1e7e213717bb350",
        "sav": "74d0f44ab9b9290b"}
DIGEST_PIN = "4057d1dc377af633"
PNG_PIN = "876aab3935fa5453"
OCR_LABELS = ("explore", "discover", "governor", "build", "conquer",
              "resource", "support", "psych", "nutrients", "minerals",
              "energy", "base", "facilities")
# independent pinned label expectations (NOT read from BC.MENU/BC.TABS, so a
# mutation of the layout constants cannot move both sides of the G3 compare)
EXPECT_MENU = ("EXPLORE", "DISCOVER", "GOVERNOR", "BUILD", "CONQUER")
EXPECT_TABS = ("RESOURCE", "SUPPORT", "PSYCH")


def _in_screen(r):
    return len(r) == 4 and 0 <= r[0] < r[2] <= BC.SCREEN_W and 0 <= r[1] < r[3] <= BC.SCREEN_H


def _in_rect(r, outer):
    return (outer[0] <= r[0] and r[2] <= outer[2]
            and outer[1] <= r[1] and r[3] <= outer[3])


def gate_g0():
    pans = BC.load_panes()
    pq = next((p for p in pans if p["id"] == "PRODQUEUE"), None)
    alpha = BC.load_alpha()
    p_ok = (len(pans) == 1357 and pq is not None
            and pq.get("props", {}).get("xs") == 500
            and next((w["text"] for w in pq["widgets"]
                      if w["kind"] == "caption"), None) == "$BASENAME0 Production Orders"
            and [w["text"] for w in pq["widgets"]
                 if w["kind"] == "button"] == ["Help", "Workshop", "Design Unit"])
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
    ok = p_ok and pin_ok and sz_ok and ocr_ok and bw_ok and len(alpha["FACTIONS"]) == 7 \
        and len(alpha["FACILITIES"]) == 71
    row = ("g0 panes=%d prodqueue=%s pins=%s sizes=%s ocr_labels=%s base_words=%s "
           "factions=%d facilities=%d ok=%s"
           % (len(pans), p_ok, pin_ok, sz_ok, ocr_ok, bw, len(alpha["FACTIONS"]),
              len(alpha["FACILITIES"]), ok))
    return ok, row


def gate_g1(alpha, model0, digest0):
    from sim import save as sosave, base as sobase
    world, _res = BC.live_state()
    sv = sosave.parse(BC.SAV)
    svb = sv.bases[0]
    dec = sobase.decode(sv.data, svb["off"], 0)
    ub = sv.base(0)
    b = world.bases[0]
    field_ok = (len(world.bases) == 18 and b["name"] == dec["name"] == "University Base"
                and b["owner"] == dec["owner"] == sv.own_player == 3
                and b["pop"] == dec["pop"] and b["growth"] == dec["growth"]
                and b["storage"] == dec["storage"] and b["queue"] == dec["queue"]
                and list(b["facilities"]) == list(dec["facilities"])
                and b["gross"] == dec["gross"] and b["c4"] == dec["c4"]
                and (b["x"], b["y"]) == (ub["x"], ub["y"]) == (28, 42))
    prod_ok = (world.type_name(b["queue"]) == "Scout Patrol"
               and BC.item_name(world, alpha, b["queue"]) == "Scout Patrol")
    labels_ok = (BC.faction_label(alpha, b["owner"]) == "UNIV"
                 and BC.facility_labels(alpha, b["facilities"]) ==
                 ["Children's Creche", "Biology Lab"])
    model1, _p1 = BC.build_model(world, alpha, None, index=1)
    dig1, _blob1 = BC.digest_of(model1)
    rival_ok = (model1["base"]["name"] != model0["base"]["name"]
                and model1["base"]["storage"] != model0["base"]["storage"]
                and model1["base"]["queue"] != model0["base"]["queue"]
                and dig1 != digest0)
    ok = field_ok and prod_ok and labels_ok and rival_ok
    row = ("g1 bases=%d base0=%s owner=%d pop=%d growth=%d storage=%d queue=%d "
           "fac=[%s] gross=%d xy=%d,%d prod=%s faction=%s facs=%s rival=%s ok=%s"
           % (len(world.bases), b["name"], b["owner"], b["pop"], b["growth"],
              b["storage"], b["queue"], ",".join(map(str, b["facilities"])),
              b["gross"], b["x"], b["y"], BC.item_name(world, alpha, b["queue"]),
              BC.faction_label(alpha, b["owner"]),
              "+".join(BC.facility_labels(alpha, b["facilities"])), rival_ok, ok))
    return ok, row


def gate_g2(alpha, model0):
    pans = BC.load_panes()
    pq = next(p for p in pans if p["id"] == "PRODQUEUE")
    pn = model0["pane"]
    exp_rect = [BC.QUEUE_ORIGIN[0], BC.QUEUE_ORIGIN[1],
                BC.QUEUE_ORIGIN[0] + 500, BC.QUEUE_ORIGIN[1] + 16 + 30 + 2 * 20 + 3 * 20 + 2 * 20]
    cap_ok = pn["caption"] == "University Base Production Orders"
    rect_ok = pn["rect"] == exp_rect
    btn_ok = pn["buttons"] == ["Help", "Workshop", "Design Unit"]
    chrome_ok = bool(pn["ok_r"]) and bool(pn["cancel_r"])
    obs = (BC.pane_geometry(pq, "Z", pn["rows"]))
    child_rects = [t for t in pn["text_r"]] + [b for b in pn["btn_r"]] + [pn["ok_r"], pn["cancel_r"]]
    inside = all(_in_rect(r, pn["rect"]) and _in_screen(r) for r in child_rects)
    alt_cap = obs["caption"] == "Z Production Orders"
    alt_rect = (BC.pane_geometry(pq, "Z", pn["rows"] + ["extra row"])["rect"][3]
                != pn["rect"][3])
    ok = cap_ok and rect_ok and btn_ok and chrome_ok and inside and alt_cap and alt_rect
    row = ("g2 caption=%r xs=%d rect=%s buttons=%s okcancel=%s children_in=%s "
           "alt_caption=%s alt_rows_changes_height=%s ok=%s"
           % (pn["caption"], pn["xs"], pn["rect"], pn["buttons"], chrome_ok,
              inside, alt_cap, alt_rect, ok))
    return ok, row


def gate_g3(alpha, model0, digest0):
    b = model0["base"]
    menu_ok = tuple(x["text"] for x in model0["menu"]) == EXPECT_MENU
    tabs_ok = tuple(x["text"] for x in model0["tabs"]) == EXPECT_TABS
    st = {s["label"]: s["value"] for s in model0["stats"]}
    stats_ok = st == {"NUTRIENTS": "-", "MINERALS": str(b["storage"]),
                      "ENERGY": str(b["gross"])} == {"NUTRIENTS": "-", "MINERALS": "0", "ENERGY": "2"}
    fp = model0["facilities_panel"]
    fac_ok = (fp["title"] == "BASE FACILITIES"
              and [r["name"] for r in fp["rows"]] == b["facility_labels"] ==
              ["Children's Creche", "Biology Lab"]
              and fp["rows"][0]["rect"][:2] == [608, 61])
    pane = model0["pane"]
    name_ok = (b["name"] == "University Base" and b["name"] in pane["caption"]
               and any("Scout Patrol" in r for r in pane["rows"]))
    all_r = ([*(x["rect"] for x in model0["menu"]), *(x["rect"] for x in model0["tabs"]),
              *(s["rect"] for s in model0["stats"]), fp["rect"],
              *(r["rect"] for r in fp["rows"]), pane["rect"]]
             + [*pane["text_r"], *pane["btn_r"], pane["ok_r"], pane["cancel_r"]])
    bounds_ok = all(_in_screen(r) for r in all_r)
    model_alt = json.loads(json.dumps(model0))
    model_alt["base"]["facility_labels"] = list(reversed(model_alt["base"]["facility_labels"]))
    d_alt, _ = BC.digest_of(model_alt)
    alt_diff = d_alt != digest0
    ok = menu_ok and tabs_ok and stats_ok and fac_ok and name_ok and bounds_ok and alt_diff
    row = ("g3 menu=%s tabs=%s stats=%s facpanel=%s name_prod=%s rects_in=%d "
           "alt_digest_differs=%s ok=%s"
           % (menu_ok, tabs_ok, stats_ok, fac_ok, name_ok, len(all_r), alt_diff, ok))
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
    fp = model["facilities_panel"]
    r = fp["rect"]
    d.rectangle([r[0], r[1], r[2], r[3]], fill=(26, 38, 58), outline=(120, 140, 180))
    d.text((r[0] + 4, r[1] + 9), fp["title"], fill=(245, 238, 180), font=font)
    for row in fp["rows"]:
        d.text((row["rect"][0], row["rect"][1]), row["name"], fill=(225, 230, 215), font=font)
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
    got_dig, blob = BC.digest_of(model0)
    lines = BC.text_lines(model0)
    txt_ok = (len(lines) == 9 and any("BASE University Base" in x for x in lines)
              and any("PRODUCTION: Scout Patrol" in x for x in lines))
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
    world, _res = BC.live_state()
    alpha = BC.load_alpha()
    pn = BC.load_panes()
    model_b, _p = BC.build_model(world, alpha, pn)
    dig_b, blob_b = BC.digest_of(model_b)
    png_b, _img = render_png(model_b)
    same_model = (json.dumps(model_b, sort_keys=True) ==
                  json.dumps(model0, sort_keys=True))
    lines_a = BC.text_lines(model0)
    lines_b = BC.text_lines(model_b)
    ok = (same_model and dig_b == digest0 and blob_b == BC.digest_of(model0)[1]
          and png_b == png1 and lines_a == lines_b and digest0 == DIGEST_PIN)
    row = ("g5 same_model=%s digest1=%s digest2=%s x2=%s png_same=%s lines=%d ok=%s"
           % (same_model, digest0, dig_b, dig_b == digest0, png_b == png1,
              len(lines_a), ok))
    return ok, row


def evaluate():
    gates, rows = [], []
    alpha = BC.load_alpha()
    world, _res = BC.live_state()
    model0, _pane = BC.build_model(world, alpha, None)
    digest0, _blob = BC.digest_of(model0)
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
        ok, row, png1, lines = False, "g4 EXC %r" % e, b"", BC.text_lines(model0)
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
    print(("PASS B93: %d/%d gates  digest %s" if good else
           "FAIL B93: %d/%d gates  digest %s") % (n_ok, len(gates), digest))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())

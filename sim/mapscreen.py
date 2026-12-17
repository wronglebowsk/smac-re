#!/usr/bin/env python3
"""B110 - main map screen from live state (slice P68); Tier B (runnable accept
+ discriminating assertions, named mutants in scripts/b110_mutate.py).

    python3 -u -m sim.mapscreen
prints `PASS B110: <n>/<n> gates  digest <hex16>` and writes
evidence/b110_mapscreen.txt (+ text digest lines) and
evidence/b110_mapscreen.png.

The live state is one round of the B44 loop's World over m54b_clean.SAV; the
FULL 64x64 live world is rendered (no camera scroll) at one fixed integer
scale into the map pane rect on the 800x600 Icons.pcx chrome harness, with
overlay precedence base > unit > improvement > terrain and no selection
highlight. No box, no /proc, no gdb, no game-binary load.
"""
import hashlib
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import basescreencore as BC  # noqa: E402
from sim import mapscreencore as MC  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
EVID_TXT = os.path.join(EVID, "b110_mapscreen.txt")
EVID_PNG = os.path.join(EVID, "b110_mapscreen.png")

PINS = {"script": "3bd5acf76a8bbfe8", "alpha": "bac04f33eb692085",
        "fixture": "f9d1a85e04ee71bc", "icons": "e1e7e213717bb350",
        "sav": "74d0f44ab9b9290b"}
DIGEST_PIN = "e9809e13361fa58f"
PNG_PIN = "d8817ae009439c37"
TEXT_PIN = "782a44c0890af59c"
EXPECT_COUNTS = {"base": 18, "unit": 27, "improvement": 926, "terrain": 3125}
EXPECT_OVERLAP = {"base+unit": 18, "unit+improvement": 8,
                  "base+improvement": 2, "unit_tiles": 45}
EXPECT_PREC = ("base", "unit", "improvement", "terrain")
EXPECT_HUD_PROPS = {"STATUSLABS": 500, "STATUSENERGY": 500, "STATUSCOMM": 500,
                    "ENDYOURTURN": 300, "FINISHINGTURN": 300}
# every pane id containing MAP in script_parsed.json: all menus/dialogs, no view pane
EXPECT_MAP_PANE_IDS = ("MAPMENU", "MAPPREFS", "HERESTHEMAP", "REJMAPS",
                       "TRADEMAPS", "ENEMYMAP1", "ENEMYMAP2", "STOLEMAP0",
                       "STOLEMAP1", "SEEMAP", "SEEMAP2", "MAPBATTLEPLANS",
                       "MAPFLAT", "MAPROUND")
MAP_VIEW_NAME_RE = r"(MAPVIEW|MAINMAP|MAPWINDOW|MAPSCREEN|TILEMAP|VIEWMAP|GAMEMAP)"
EXPECT_REV_CHANGED = 971
EXPECT_PNG_COLORS = 31
EXPECT_LINES = 8


def _in_screen(r):
    return len(r) == 4 and 0 <= r[0] < r[2] <= BC.SCREEN_W and 0 <= r[1] < r[3] <= BC.SCREEN_H


def render_png(model, selected=None, hide_tile=None):
    """Composite the 800x600 map screen: Icons.pcx base + B68 top/bottom HUD
    chrome + every tile of the full world at model['scale']."""
    from PIL import ImageDraw
    from sim import hud as sohud
    img, _sha = sohud.load_icons()
    d = ImageDraw.Draw(img)
    # top console bar (B68 chrome) [0,0,799,24]
    d.rectangle([0, 0, MC.SCREEN_W - 1, MC.HUD_TOP_H - 1], fill=(14, 22, 38),
                outline=(90, 110, 150))
    for b in MC.u.HUD_CHROME:
        r = MC.u.HUD_BUTTON_RECTS[b]
        d.rectangle(list(r), fill=(30, 60, 90), outline=(150, 170, 200))
        d.text((r[0] + 4, r[1] + 5), b, fill=(245, 235, 180))
    # bottom status bar (B68 chrome) [0,548,799,591]
    d.rectangle([0, MC.HUD_BOTTOM_Y, MC.SCREEN_W - 1, 591], fill=(10, 28, 24),
                outline=(200, 200, 170))
    d.text((8, 558), "MAP %dx%d  SCALE %d  Mission Year %d"
           % (model["map"]["width"], model["map"]["height"], model["scale"],
              model["source"]["year"]), fill=(245, 235, 180))
    d.text((8, 574), "HUD FACTION %d  OVERLAY %s"
           % (model["source"]["player"], " > ".join(model["precedence"])),
           fill=(190, 230, 190))
    for b in MC.u.HUD_BUTTONS:
        r = MC.u.HUD_BUTTON_RECTS[b]
        d.rectangle(list(r), fill=(40, 84, 66), outline=(170, 200, 170))
        d.text((r[0] + 4, r[1] + 5), b, fill=(240, 245, 220))
    # the full map grid
    gx, gy, _gx1, _gy1 = model["grid_rect"]
    s = model["scale"]
    W, H = model["map"]["width"], model["map"]["height"]
    pal = model["tile_palette"]
    for y in range(H):
        for x in range(W):
            if hide_tile == (x, y):
                continue
            p = int(pal[y][2 * x:2 * x + 2], 16)
            d.rectangle([gx + x * s, gy + y * s,
                         gx + (x + 1) * s - 1, gy + (y + 1) * s - 1],
                        fill=MC.PALETTE[p])
    # NO selection highlight: `selected` is accepted and deliberately ignored
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue(), img


def gate_g0():
    import re
    from sim import hud as sohud
    pans = BC.load_panes()
    byid = {p["id"]: p for p in pans}
    hp = {k: byid.get(k) for k in MC.HUD_PANES}
    hud_ok = (len(pans) == 1357
              and all(hp[k] is not None
                      and int(hp[k].get("props", {}).get("xs", -1)) == v
                      for k, v in EXPECT_HUD_PROPS.items()))
    map_ids = tuple(sorted(p["id"] for p in pans if "MAP" in p["id"].upper()))
    no_view_ok = (map_ids == tuple(sorted(EXPECT_MAP_PANE_IDS))
                  and not any(re.search(MAP_VIEW_NAME_RE, i.upper())
                              for i in map_ids))
    alpha = BC.load_alpha()
    a_ok = (len(alpha["FACTIONS"]) == 7 and len(alpha["FACILITIES"]) == 71
            and len(alpha["TERRAIN"]) == 20)
    shas = {"script": BC.sha16_file(BC.PANES), "alpha": BC.sha16_file(BC.RULES),
            "fixture": BC.sha16_file(BC.FIXTURE),
            "icons": BC.sha16_file(os.path.join(ROOT, "programs", "Icons.pcx")),
            "sav": BC.sha16_file(BC.SAV)}
    pin_ok = all(shas[k] == PINS[k] for k in PINS)
    from PIL import Image
    sz_ok = (Image.open(BC.FIXTURE).size == (800, 600)
             and Image.open(os.path.join(ROOT, "programs", "Icons.pcx")).size
             == (800, 600))
    world, _res = MC.live_state()
    w_ok = (world.W == 64 and world.H == 64 and len(world.bases) == 18
            and len(world.units) == 81 and world.sv.year == 2150
            and world.sv.own_player == 3)
    hudm = MC.u.build_hud_model()
    rect = MC.pane_rect()
    bars = (sohud.HUD_TOP_BAR, sohud.HUD_STATUS_BAR)
    rect_ok = (hudm["rect"] == (0, 0, 800, 600)
               and (MC.u.HUD_W, MC.u.HUD_H) == (800, 600)
               and MC.u.HUD_BAR == (548, 592)
               and bars == ((0, 0, 799, 24), (0, 548, 799, 591))
               and MC.HUD_TOP_H == sohud.HUD_TOP_BAR[3] + 1 == 25
               and MC.HUD_BOTTOM_Y == sohud.HUD_STATUS_BAR[1] == 548
               and MC.MAP_PANE_RECT == (bars[0][0], bars[0][3] + 1,
                                        MC.u.HUD_W, bars[1][1]) == (0, 25, 800, 548)
               and rect == MC.MAP_PANE_RECT)
    imask = 0
    for k in MC.IMPROVEMENT_BITS:
        imask |= MC.soterr.MASK_SET[k]
    im_ok = (imask == 0x81eca87c and MC.IMASK == imask
             and len(MC.soterr.MASK_SET) == 20)
    ok = (hud_ok and no_view_ok and a_ok and pin_ok and sz_ok and w_ok
          and rect_ok and im_ok)
    row = ("g0 panes=%d hud_panes=%s map_ids=%d no_view=%s alpha=%s pins=%s "
           "sizes=%s world=%dx%d bases=%d units=%d rect=%s bars=%s imask=%08x ok=%s"
           % (len(pans), hud_ok, len(map_ids), no_view_ok, a_ok, pin_ok, sz_ok,
              world.W, world.H, len(world.bases), len(world.units), rect, bars,
              imask, ok))
    return ok, row


def gate_g1(model0, png1):
    from PIL import Image
    W, H = model0["map"]["width"], model0["map"]["height"]
    rect = model0["map_pane_rect"]
    s = model0["scale"]
    gw, gh = rect[2] - rect[0], rect[3] - rect[1]
    exp_s = min(gw // W, gh // H)
    scale_ok = (isinstance(s, int) and s >= 1 and s == exp_s == 8
                and gw % s < s and gh % s < s
                and s * W <= gw and s * H <= gh
                and tuple(rect) == MC.MAP_PANE_RECT
                and "camera" not in model0 and "scroll" not in model0)
    gr = model0["grid_rect"]
    exp_gr = MC.grid_rect(W, H, tuple(rect))
    grid_ok = (tuple(gr) == exp_gr
               and gr[0] >= rect[0] and gr[1] >= rect[1]
               and gr[2] <= rect[2] and gr[3] <= rect[3]
               and gr[2] - gr[0] == s * W and gr[3] - gr[1] == s * H
               and (gr[2] - gr[0]) * (gr[3] - gr[1]) == W * H * s * s)
    pal_rows = model0["tile_palette"]
    cls_rows = model0["tile_classes"]
    own_rows = model0["owner_rows"]
    hexset = set("0123456789abcdef")
    fill_ok = (len(pal_rows) == H and len(cls_rows) == H
               and len(own_rows) == H
               and all(len(r) == 2 * W for r in pal_rows)
               and all(len(r) == W for r in cls_rows)
               and all(len(r) == W and set(r) <= hexset for r in own_rows))
    sentinel = 0
    bad_cls = 0
    for y in range(H):
        for x in range(W):
            p = int(pal_rows[y][2 * x:2 * x + 2], 16)
            if p == MC.PALETTE_SENTINEL or not (0 <= p < len(MC.PALETTE)):
                sentinel += 1
            if cls_rows[y][x] not in "BUIT":
                bad_cls += 1
    # every tile's centre pixel in the rendered PNG equals its model colour
    img = Image.open(io.BytesIO(png1)).convert("RGB")
    px = img.load()
    mismatch = 0
    for y in range(H):
        for x in range(W):
            p = int(pal_rows[y][2 * x:2 * x + 2], 16)
            cx = gr[0] + x * s + s // 2
            cy = gr[1] + y * s + s // 2
            if px[cx, cy] != MC.PALETTE[p]:
                mismatch += 1
    # hidden-tile probe: skipping one tile changes the pixels; marking the
    # tile hidden in the model (class "?", palette "ff") fails the tile
    # validity check above and changes the model digest
    hpng, _himg = render_png(model0, hide_tile=(63, 63))
    hidden_ok = (hpng != png1
                 and Image.open(io.BytesIO(hpng)).convert("RGB").load()[
                     gr[0] + 63 * s + s // 2, gr[1] + 63 * s + s // 2]
                 != MC.PALETTE[int(pal_rows[63][126:128], 16)])
    m_hid = json.loads(json.dumps(model0))
    m_hid["tile_palette"][63] = m_hid["tile_palette"][63][:126] + "ff"
    m_hid["tile_classes"][63] = m_hid["tile_classes"][63][:63] + "?"
    hid_invalid = ("?" not in "BUIT"
                   and not (0 <= int(m_hid["tile_palette"][63][126:128], 16)
                            < len(MC.PALETTE)))
    d_hid, _ = MC.digest_of(m_hid)
    digest_ok = d_hid != MC.digest_of(model0)[0] and hid_invalid
    ok = (scale_ok and grid_ok and fill_ok and sentinel == 0 and bad_cls == 0
          and mismatch == 0 and hidden_ok and digest_ok)
    row = ("g1 scale=%d exp=%d grid=%s dims=%dx%d sentinel=%d bad_cls=%d "
           "centre_mismatch=%d hidden_png_differs=%s hidden_invalid+digest=%s ok=%s"
           % (s, exp_s, gr, gr[2] - gr[0], gr[3] - gr[1], sentinel, bad_cls,
              mismatch, hidden_ok, digest_ok, ok))
    return ok, row


def gate_g2(model0, digest0, alpha, world):
    prec_ok = (tuple(model0["precedence"]) == MC.PRECEDENCE == EXPECT_PREC)
    tiles = [[(3, 0x0F, MC.IMASK)]]
    bases = {(0, 0): (0, 3)}
    units = {(0, 0): (1, 5)}
    p4 = MC.overlay_at(0, 0, tiles, bases, units)
    p3 = MC.overlay_at(0, 0, tiles, {}, units)
    p2 = MC.overlay_at(0, 0, tiles, {}, {})
    tiles_t = [[(7, 0x0F, 0)]]
    p1 = MC.overlay_at(0, 0, tiles_t, {}, {})
    pr = MC.overlay_at(0, 0, tiles, bases, units, MC.REVERSED)
    probe_ok = (p4 == ("base", 25 + 3) and p3 == ("unit", 17 + 5)
                and p2 == ("improvement", 16) and p1 == ("terrain", 7)
                and pr == ("terrain", 3))
    oc = model0["overlay_counts"]
    ov = model0["overlap"]
    counts_ok = (oc == EXPECT_COUNTS
                 and sum(oc.values()) == 4096
                 and ov == EXPECT_OVERLAP
                 and model0["bases"] == 18 and model0["units"] == 81
                 and model0["improved_tiles"] == 934)
    # owner selection rule: lowest-index base/unit's OWNER colour per tile,
    # and the save owner nibble is carried row-mass in owner_rows.  The
    # expected rule is computed here independently of MC.occupancy.
    bases_at, units_at = {}, {}
    for b in world.bases:
        k = (b["x"], b["y"])
        if k not in bases_at or b["i"] < bases_at[k][0]:
            bases_at[k] = (b["i"], b["owner"])
    for un in world.units:
        k = (un["x"], un["y"])
        if k not in units_at or un["i"] < units_at[k][0]:
            units_at[k] = (un["i"], un["owner"])
    class _W:
        pass
    sw = _W()
    sw.bases = [{"i": 0, "owner": 7, "x": 1, "y": 1},
                {"i": 5, "owner": 2, "x": 1, "y": 1}]
    sw.units = [{"i": 3, "owner": 7, "x": 2, "y": 2},
                {"i": 1, "owner": 1, "x": 2, "y": 2}]
    sba, sua = MC.occupancy(sw)
    sel_probe = (sba[(1, 1)] == (0, 7) and sua[(2, 2)] == (1, 1))
    td = MC.tile_data(world)
    pal_rows = model0["tile_palette"]
    cls_rows = model0["tile_classes"]
    own_rows = model0["owner_rows"]
    owner_bad = 0
    for y in range(world.H):
        for x in range(world.W):
            exp_own = "%x" % td[y][x][1]
            if own_rows[y][x] != exp_own:
                owner_bad += 1
            cls = cls_rows[y][x]
            p = int(pal_rows[y][2 * x:2 * x + 2], 16)
            if (x, y) in bases_at:
                bi, bo = bases_at[(x, y)]
                if cls != "B" or p != 25 + (bo & 7):
                    owner_bad += 1
            elif (x, y) in units_at:
                ui, uo = units_at[(x, y)]
                if cls != "U" or p != 17 + (uo & 7):
                    owner_bad += 1
            elif (x, y) not in bases_at and (x, y) not in units_at:
                if cls in ("B", "U"):
                    owner_bad += 1
    rev_model, _r = MC.build_model(prec=MC.REVERSED)
    d_rev, _blob = MC.digest_of(rev_model)
    def cls_at(m, x, y):
        return m["tile_classes"][y][x]
    changed = sum(1 for y in range(64) for x in range(64)
                  if cls_at(model0, x, y) != cls_at(rev_model, x, y))
    rev_ok = (d_rev != digest0 and changed == EXPECT_REV_CHANGED
              and cls_at(model0, 28, 42) == "B"
              and cls_at(rev_model, 28, 42) != "B"
              and tuple(rev_model["precedence"]) == MC.REVERSED)
    pal_ok = len(set(MC.PALETTE)) == 33 == len(MC.PALETTE)
    ok = (prec_ok and probe_ok and counts_ok and owner_bad == 0 and sel_probe
          and rev_ok and pal_ok)
    row = ("g2 precedence=%s probes=%s counts=%s overlap=%s owner_bad=%d "
           "sel_probe=%s rev_digest_differs=%s rev_changed_tiles=%d/exp=%d "
           "palette=%d declared_distinct=%d ok=%s"
           % (model0["precedence"], probe_ok, oc, ov, owner_bad, sel_probe,
              d_rev != digest0, changed, EXPECT_REV_CHANGED, len(MC.PALETTE),
              len(set(MC.PALETTE)), ok))
    return ok, row


def gate_g3(model0, png1):
    from PIL import Image
    sel_none = model0.get("selection", "missing") is None
    png_sel, _img = render_png(model0, selected=(28, 42))
    sel_ok = png_sel == png1
    img = Image.open(io.BytesIO(png1)).convert("RGB")
    colors = img.getcolors(maxcolors=1 << 20) or []
    hi_n = sum(n for n, c in colors if c == MC.HIGHLIGHT_RGB)
    hi_ok = (MC.HIGHLIGHT_RGB not in MC.PALETTE and hi_n == 0)
    ok = sel_none and sel_ok and hi_ok
    row = ("g3 selection=%s selected_render_equal=%s highlight_pixels=%d ok=%s"
           % (model0.get("selection"), sel_ok, hi_n, ok))
    return ok, row


def gate_g4(model0, digest0, png1, lines):
    from PIL import Image
    from PIL import ImageChops
    from sim import hud as sohud
    model_b, _p = MC.build_model()
    dig_b, blob_b = MC.digest_of(model_b)
    png_b, img_sel = render_png(model_b)
    png_c, _img_c = render_png(model0)
    same = (json.dumps(model_b, sort_keys=True)
            == json.dumps(model0, sort_keys=True))
    img = Image.open(io.BytesIO(png1)).convert("RGB")
    base_img, _sha = sohud.load_icons()
    diff = ImageChops.difference(img, base_img).getbbox() is not None
    used_idx = set()
    for row in model0["tile_palette"]:
        for x in range(64):
            used_idx.add(int(row[2 * x:2 * x + 2], 16))
    used_rgb = set(MC.PALETTE[p] for p in used_idx)
    img_rgb = set(c for _n, c in (img.getcolors(maxcolors=1 << 20) or []))
    col_ok = (used_idx <= set(range(len(MC.PALETTE)))
              and used_rgb <= img_rgb and len(used_idx) == EXPECT_PNG_COLORS)
    lines_b = MC.text_lines(model_b)
    text_sha = MC.sha16_bytes("\n".join(lines).encode("utf-8"))
    txt_ok = (len(lines) == EXPECT_LINES and lines == lines_b
              and lines[0].startswith("MAP VIEW 64x64 tiles=4096 year=2150 player=3")
              and "WINDOW scale=8 grid=144,30,656,542 (512x512) scroll=none" in lines[2]
              and lines[3] == "OVERLAY base > unit > improvement > terrain"
              and lines[7] == "SELECTION none"
              and text_sha == TEXT_PIN)
    ok = (same and dig_b == digest0 == DIGEST_PIN
          and hashlib.sha256(blob_b.encode()).hexdigest()[:16] == digest0
          and png_b == png1 == png_c and img.size == (800, 600)
          and img.mode == "RGB" and img_sel.size == (800, 600)
          and diff and col_ok
          and MC.sha16_bytes(png1) == PNG_PIN and txt_ok)
    row = ("g4 same_model=%s digest=%s pin=%s png_sha=%s pin=%s size=%s mode=%s "
           "differs_from_icons=%s used_colors=%d/%d in_png=%s text_lines=%d "
           "text_sha=%s ok=%s"
           % (same, dig_b, DIGEST_PIN, MC.sha16_bytes(png1), PNG_PIN, img.size,
              img.mode, diff, len(used_idx), EXPECT_PNG_COLORS,
              used_rgb <= img_rgb, len(lines), text_sha, ok))
    return ok, row


def evaluate():
    gates, rows = [], []
    alpha = BC.load_alpha()
    world, _res = MC.live_state()
    model0, _rect = MC.build_model(world, alpha, None)
    digest0, _blob = MC.digest_of(model0)
    png1, _img = render_png(model0)
    lines = MC.text_lines(model0)
    checks = []
    try:
        ok, row = gate_g0()
    except Exception as e:
        ok, row = False, "g0 EXC %r" % e
    checks.append(("G0", ok, row))
    try:
        ok, row = gate_g1(model0, png1)
    except Exception as e:
        ok, row = False, "g1 EXC %r" % e
    checks.append(("G1", ok, row))
    try:
        ok, row = gate_g2(model0, digest0, alpha, world)
    except Exception as e:
        ok, row = False, "g2 EXC %r" % e
    checks.append(("G2", ok, row))
    try:
        ok, row = gate_g3(model0, png1)
    except Exception as e:
        ok, row = False, "g3 EXC %r" % e
    checks.append(("G3", ok, row))
    try:
        ok, row = gate_g4(model0, digest0, png1, lines)
    except Exception as e:
        ok, row = False, "g4 EXC %r" % e
    checks.append(("G4", ok, row))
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
        fh.write("TEXT SHA16 %s\n" % MC.sha16_bytes("\n".join(lines).encode("utf-8")))
        fh.write("\n".join(rows) + "\ndigest %s\n" % digest)
    print("\n".join(rows))
    n_ok = sum(1 for _, o in gates if o)
    good = n_ok == len(gates)
    print(("PASS B110: %d/%d gates  digest %s" if good else
           "FAIL B110: %d/%d gates  digest %s") % (n_ok, len(gates), digest))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())

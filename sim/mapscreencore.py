#!/usr/bin/env python3
"""B110 core - main map view from the live sim World (slice P68).

Same live fixture as B93/B99/B105: one round of the B44 AI loop over
m54b_clean.SAV. Renders the FULL 64x64 live map (no camera scroll) into the
map pane rect at one fixed integer scale, overlay precedence
base > unit > improvement > terrain, no selection highlight.
No box, no /proc, no gdb, no game-binary load.
"""
import json
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from . import basescreencore as BC  # noqa: E402
from . import hud as sohud  # noqa: E402
from . import terrain as soterr  # noqa: E402
from . import uiflow as u  # noqa: E402

SAV = BC.SAV
MAP = BC.MAP
RULES = BC.RULES
PANES = BC.PANES
FIXTURE = BC.FIXTURE
OCRSCAN = BC.OCRSCAN
PLAY = BC.PLAY

SCREEN_W, SCREEN_H = 800, 600
TURNS = 1
# B68 chrome bars (read from sim.hud constants): top bar ends at y 24 -> map
# starts at y 25; bottom status bar starts at y 548.
HUD_TOP_H = sohud.HUD_TOP_BAR[3] + 1
HUD_BOTTOM_Y = sohud.HUD_STATUS_BAR[1]
# map pane rect (x0, y0, x1, y1): INGAME_HUD 800x600 model inset by the bars
MAP_PANE_RECT = (0, HUD_TOP_H, u.HUD_W, HUD_BOTTOM_Y)
HUD_PANES = ("STATUSLABS", "STATUSENERGY", "STATUSCOMM", "ENDYOURTURN",
             "FINISHINGTURN")
PRECEDENCE = ("base", "unit", "improvement", "terrain")
REVERSED = tuple(reversed(PRECEDENCE))
IMPROVEMENT_BITS = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 19)
IMASK = 0
for _k in IMPROVEMENT_BITS:
    IMASK |= soterr.MASK_SET[_k]
PALETTE_SENTINEL = -1
HIGHLIGHT_RGB = (255, 0, 255)  # reserved: never drawn (selection highlight absent)

# 16 terrain colours (index = terrain type nibble), then improvement 16,
# unit 17..24 (owner 0..7), base 25..32 (owner 0..7): 33 distinct entries
TERRAIN_RGB = [
    (10, 24, 56), (18, 48, 96), (28, 72, 128), (40, 96, 150),
    (30, 74, 36), (46, 98, 44), (64, 120, 50), (86, 138, 62),
    (120, 110, 60), (140, 120, 80), (96, 84, 56), (150, 140, 100),
    (200, 190, 120), (110, 90, 70), (160, 90, 60), (220, 220, 200),
]
IMPROVEMENT_RGB = (240, 140, 40)
UNIT_RGB = [(255, 60, 60), (60, 255, 60), (60, 120, 255), (255, 255, 60),
            (255, 60, 255), (60, 255, 255), (255, 160, 60), (200, 200, 200)]
BASE_RGB = [(255, 120, 120), (120, 255, 120), (120, 180, 255),
            (255, 255, 120), (255, 120, 255), (120, 255, 255),
            (255, 200, 120), (255, 255, 255)]
PALETTE = TERRAIN_RGB + [IMPROVEMENT_RGB] + UNIT_RGB + BASE_RGB
CLASS_CODES = {"base": "B", "unit": "U", "improvement": "I", "terrain": "T"}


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


def pane_rect():
    """Map pane rect derived from the in-game HUD geometry (script_parsed.json
    in-game panes -> uiflow INGAME_HUD 800x600 model) inset by the B68 bars."""
    hud = u.build_hud_model()
    return (hud["rect"][0], HUD_TOP_H, hud["rect"][2], HUD_BOTTOM_Y)


def scale_for(w, h, rect=None):
    r = rect or MAP_PANE_RECT
    return min((r[2] - r[0]) // w, (r[3] - r[1]) // h)


def grid_rect(w, h, rect=None):
    r = rect or MAP_PANE_RECT
    s = scale_for(w, h, r)
    gx = r[0] + ((r[2] - r[0]) - s * w) // 2
    gy = r[1] + ((r[3] - r[1]) - s * h) // 2
    return (gx, gy, gx + s * w, gy + s * h)


def tile_data(world):
    """Read the save grid cells row-major: per tile terrain, owner, mask."""
    sv = world.sv
    W, H = world.W, world.H
    rows = []
    for y in range(H):
        row = []
        for x in range(W):
            rec = (W // 2) * y + (x >> 1)
            off = sv.grid_off + 44 * rec + (x & 1) * 22
            c = sv.data[off:off + 22]
            terr = c[2] >> 4
            own = c[2] & 0x0F
            mask = struct.unpack_from("<I", c, 8)[0]
            row.append((terr, own, mask))
        rows.append(row)
    return rows


def overlay_at(x, y, tiles, bases_at, units_at, prec=PRECEDENCE):
    """Return (class, palette index) for tile (x,y) under overlay precedence.
    bases_at / units_at map (x,y) -> (lowest_index, owner)."""
    terr, own, mask = tiles[y][x]
    cand = {}
    if (x, y) in bases_at:
        cand["base"] = 25 + (bases_at[(x, y)][1] & 7)
    if (x, y) in units_at:
        cand["unit"] = 17 + (units_at[(x, y)][1] & 7)
    if mask & IMASK:
        cand["improvement"] = 16
    cand["terrain"] = terr
    for cls in prec:
        if cls in cand:
            return cls, cand[cls]
    return "terrain", terr


def occupancy(world):
    """(x,y) -> (i, owner) of the lowest-index base / unit on that tile."""
    bases_at = {}
    for b in world.bases:
        k = (b["x"], b["y"])
        if k not in bases_at or b["i"] < bases_at[k][0]:
            bases_at[k] = (b["i"], b["owner"])
    units_at = {}
    for un in world.units:
        k = (un["x"], un["y"])
        if k not in units_at or un["i"] < units_at[k][0]:
            units_at[k] = (un["i"], un["owner"])
    return bases_at, units_at


def build_model(world=None, alpha=None, panes=None, prec=PRECEDENCE):
    if world is None:
        world, _res = live_state()
    alpha = alpha or load_alpha()
    panes = panes or load_panes()
    W, H = world.W, world.H
    rect = pane_rect()
    s = scale_for(W, H, rect)
    gr = grid_rect(W, H, rect)
    tiles = tile_data(world)
    bases_at, units_at = occupancy(world)
    classes = [[None] * W for _ in range(H)]
    pal = [[PALETTE_SENTINEL] * W for _ in range(H)]
    own_rows = []
    codes = []
    counts = {"base": 0, "unit": 0, "improvement": 0, "terrain": 0}
    thist = {}
    improved = 0
    overlap = {"base+unit": 0, "unit+improvement": 0,

               "base+improvement": 0, "unit_tiles": len(units_at)}
    for y in range(H):
        for x in range(W):
            terr, own, mask = tiles[y][x]
            if mask & IMASK:
                improved += 1
            if (x, y) in bases_at and (x, y) in units_at:
                overlap["base+unit"] += 1
            if (x, y) in units_at and (mask & IMASK):
                overlap["unit+improvement"] += 1
            if (x, y) in bases_at and (mask & IMASK):
                overlap["base+improvement"] += 1
            cls, p = overlay_at(x, y, tiles, bases_at, units_at, prec)
            classes[y][x] = cls
            pal[y][x] = p
            counts[cls] += 1
            thist[str(terr)] = thist.get(str(terr), 0) + 1
        codes.append("".join(CLASS_CODES[c] for c in classes[y]))
        own_rows.append("".join("%x" % tiles[y][x][1] for x in range(W)))
    pal_rows = ["".join("%02x" % p for p in pal[y]) for y in range(H)]
    model = {
        "schema": "smac-mapscreen/1",
        "screen": [SCREEN_W, SCREEN_H],
        "source": {"sav": os.path.basename(SAV), "turns": TURNS,
                   "year": world.sv.year, "player": world.sv.own_player},
        "map": {"width": W, "height": H, "tiles": W * H},
        "map_pane_rect": list(rect),
        "scale": s,
        "grid_rect": list(gr),
        "precedence": list(prec),
        "selection": None,
        "hud": {"top_h": HUD_TOP_H, "bottom_y": HUD_BOTTOM_Y,
                "panes": list(HUD_PANES), "screen": [SCREEN_W, SCREEN_H]},
        "overlay_counts": counts,
        "terrain_hist": thist,
        "improved_tiles": improved,
        "improvements": sum(1 for y in range(H) for x in range(W)
                            if tiles[y][x][2] & IMASK),
        "overlap": overlap,
        "owner_rows": own_rows,
        "bases": len(world.bases),
        "units": len(world.units),
        "bases_at": [{"i": b["i"], "owner": b["owner"], "x": b["x"],
                      "y": b["y"]} for b in world.bases],
        "tile_classes": codes,
        "tile_palette": pal_rows,
    }
    return model, rect


def digest_of(model):
    blob = json.dumps(model, sort_keys=True, separators=(",", ":"))
    return sha16_bytes(blob.encode("utf-8")), blob


def text_lines(model):
    m = model["map"]
    o = model["overlay_counts"]
    r = model["map_pane_rect"]
    g = model["grid_rect"]
    h = model["hud"]
    return [
        "MAP VIEW %dx%d tiles=%d year=%d player=%d"
        % (m["width"], m["height"], m["tiles"], model["source"]["year"],
           model["source"]["player"]),
        "PANE rect=%d,%d,%d,%d (%dx%d) top=%d bottom=%d"
        % (r[0], r[1], r[2], r[3], r[2] - r[0], r[3] - r[1], h["top_h"],
           h["bottom_y"]),
        "WINDOW scale=%d grid=%d,%d,%d,%d (%dx%d) scroll=none"
        % (model["scale"], g[0], g[1], g[2], g[3], g[2] - g[0], g[3] - g[1]),
        "OVERLAY " + " > ".join(model["precedence"]),
        "COUNTS base=%d unit=%d improvement=%d terrain=%d"
        % (o["base"], o["unit"], o["improvement"], o["terrain"]),
        "LIVE bases=%d units=%d unit_tiles=%d improved=%d"
        % (model["bases"], model["units"], model["overlap"]["unit_tiles"],
           model["improved_tiles"]),
        "OVERLAP base+unit=%d unit+imp=%d base+imp=%d"
        % (model["overlap"]["base+unit"], model["overlap"]["unit+improvement"],
           model["overlap"]["base+improvement"]),
        "SELECTION none",
    ]

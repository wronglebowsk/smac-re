#!/usr/bin/env python3
"""B68 in-game HUD step: HUD state after the new-game walk, rendered over the
shipped Icons.pcx 800x600 screen asset with the in-game Script.txt panes laid
out from their props{xs,x,y} geometry (sim.uiflow.hud_pane_model).
Tier B (runnable accept + discriminating assertions). Spec: BUILD_SPINE.md B68.
"""
import hashlib
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import uiflow as u  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
ICONS_PATH = os.path.join(ROOT, "programs", "Icons.pcx")

# B68 HUD chrome bar rects (declared harness geometry, read by B110's map pane
# viewport rule): top console bar and bottom status bar on the 800x600 screen.
HUD_TOP_BAR = (0, 0, 799, 24)
HUD_STATUS_BAR = (0, 548, 799, 591)

# (pane, kind, ident, expected target pane, expected outcome)
HUD_PLAN = [
    ("INGAME_HUD", "hud", "LABS", "STATUSLABS", "goto"),
    ("STATUSLABS", "cancel", None, "INGAME_HUD", "terminal"),
    ("INGAME_HUD", "hud", "ENERGY", "STATUSENERGY", "goto"),
    ("STATUSENERGY", "cancel", None, "INGAME_HUD", "terminal"),
    ("INGAME_HUD", "hud", "COMM", "STATUSCOMM", "goto"),
    ("STATUSCOMM", "cancel", None, "INGAME_HUD", "terminal"),
    ("INGAME_HUD", "hud", "TURN COMPLETE", "ENDYOURTURN", "goto"),
    ("ENDYOURTURN", "ok", None, "FINISHINGTURN", "goto"),
    ("FINISHINGTURN", "ok", None, "INGAME_HUD", "terminal"),
]

HUD_KEYS = ["INGAME_HUD", "STATUSLABS", "STATUSENERGY", "STATUSCOMM",
            "ENDYOURTURN", "FINISHINGTURN", "INGAME_HUD_T2"]


def hud_screen_path(key):
    idx = HUD_KEYS.index(key)
    return os.path.join(EVID, "b68_uiwalk_%02d_%s.png" % (14 + idx, key))


_ICONS_CACHE = {}


def load_icons():
    from PIL import Image
    if "im" not in _ICONS_CACHE:
        data = open(ICONS_PATH, "rb").read()
        im = Image.open(ICONS_PATH).convert("RGB")
        _ICONS_CACHE["im"] = im
        _ICONS_CACHE["sha"] = hashlib.sha256(data).hexdigest()
    return _ICONS_CACHE["im"].copy(), _ICONS_CACHE["sha"]


def _fname(alpha, ui):
    if ui.faction is None:
        return "?"
    return alpha["FACTIONS"][ui.faction]["fields"][0]


def hud_state_lines(alpha, ui, key="INGAME_HUD"):
    """State rows carried by the HUD screens (T1 rows for every screen except
    INGAME_HUD_T2 which carries the advanced ui.hud state)."""
    if key == "INGAME_HUD_T2":
        turn, year, en = ui.hud["turn"], ui.hud["year"], ui.hud["energy"]
    else:
        turn, year, en = 1, u.HUD_YEAR, u.HUD_ENERGY
    return ["HUD TURN %d YEAR %d ENERGY %d" % (turn, year, en),
            "HUD FACTION %d %s" % (ui.faction, _fname(alpha, ui)),
            "HUD SCREEN %s" % key]


def _fit(text, width, cp=6):
    n = max(4, width // cp)
    return text[:n]


def _draw_pane(d, m, raw_texts):
    x0, y0, x1, y1 = m["rect"]
    d.rectangle([x0 - 3, y0 - 3, x1 + 3, y1 + 3], fill=(10, 14, 24),
                outline=(90, 110, 150))
    d.rectangle([x0, y0, x1, y1], fill=(18, 26, 42), outline=(120, 140, 180))
    cur = y0 + u.PAD
    if m["caption"]:
        d.rectangle([x0 + 1, cur, x1 - 1, cur + u.HDR],
                    fill=(34, 54, 86))
        d.text((x0 + 6, cur + 9), _fit(m["caption"], x1 - x0 - 10),
               fill=(245, 238, 180))
    for i, r in enumerate(m["text_r"]):
        txt = raw_texts[i] if i < len(raw_texts) else ""
        d.rectangle([r[0], r[1], r[2], r[3]], fill=(26, 38, 58))
        d.text((r[0] + 4, r[1] + 4), _fit(txt, r[2] - r[0] - 6),
               fill=(225, 230, 215))
    for i, b in enumerate(m["buttons"]):
        r = m["btn_r"][i]
        d.rectangle([r[0], r[1], r[2], r[3]], fill=(58, 72, 100))
        d.text((r[0] + 4, r[1] + 4), b[:24], fill=(235, 235, 220))
    r = m["ok_r"]
    d.rectangle([r[0], r[1], r[2], r[3]], fill=(46, 120, 80))
    d.text((r[0] + 4, r[1] + 4), "OK (Enter)", fill=(240, 245, 220))
    r = m["cancel_r"]
    d.rectangle([r[0], r[1], r[2], r[3]], fill=(120, 70, 60))
    d.text((r[0] + 4, r[1] + 4), "Cancel (Esc)", fill=(240, 245, 220))


def render_hud_screen(panes, alpha, ui, key):
    """Composite the 800x600 HUD screen: decoded Icons.pcx base + declared HUD
    chrome over it + the open Script.txt pane (if key is a HUD pane)."""
    from PIL import ImageDraw, ImageFont
    base, _sha = load_icons()
    img = base.copy()
    d = ImageDraw.Draw(img)
    font = ImageFont.load_default()
    d.rectangle(list(HUD_TOP_BAR), fill=(14, 22, 38),
                outline=(90, 110, 150))
    for b in u.HUD_CHROME:
        r = u.HUD_BUTTON_RECTS[b]
        d.rectangle(list(r), fill=(30, 60, 90), outline=(150, 170, 200))
        d.text((r[0] + 4, r[1] + 5), b, fill=(245, 235, 180))
    lines = hud_state_lines(alpha, ui, key)
    d.rectangle(list(HUD_STATUS_BAR), fill=(10, 28, 24),
                outline=(200, 200, 170))
    d.text((8, 558), lines[0], fill=(245, 235, 180))
    d.text((8, 574), lines[1] + "  " + lines[2], fill=(190, 230, 190))
    for b in u.HUD_BUTTONS:
        if b == "TURN COMPLETE":
            continue
        r = u.HUD_BUTTON_RECTS[b]
        d.rectangle(list(r), fill=(40, 84, 66), outline=(170, 200, 170))
        d.text((r[0] + 4, r[1] + 5), b, fill=(240, 245, 220))
    r = u.HUD_BUTTON_RECTS["TURN COMPLETE"]
    d.rectangle(list(r), fill=(30, 110, 96), outline=(240, 230, 150))
    d.text((r[0] + 22, r[1] + 8), "TURN COMPLETE", fill=(250, 245, 190))
    if key in u.HUD_PANES:
        m = ui.hud_models[key]
        p = next((q for q in panes if q["id"] == key), None)
        raw = list(p.get("text_lines") or []) if p else []
        _draw_pane(d, m, raw)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

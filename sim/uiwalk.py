#!/usr/bin/env python3
"""B68 - UI in-game HUD step: extend the B62 scripted new-game walk past
INGAME_HUD into the in-game HUD state machine (sim.hud, declaration in
sim.uiflow): HUD click targets from recorded geometry facts, in-game
Script.txt panes laid out from props geometry over the decoded Icons.pcx
800x600 asset, one PNG per HUD screen, deterministic 26-step transcript.
Tier B (runnable accept + discriminating assertions). Spec: BUILD_SPINE.md B68.
Accept: python3 -u -m sim.uiwalk -> PASS B68: <n>/<n> gates  digest <hex>
        + evidence/b68_uiwalk.txt + evidence/b68_uiwalk_transcript.txt
        + 14 new-game PNGs + 7 HUD PNGs. No box, no /proc, no gdb.
"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import uiflow as u  # noqa: E402
from sim import hud as H  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
TRANSCRIPT_PATH = os.path.join(EVID, "b68_uiwalk_transcript.txt")

NG_SCREENS = ["TOPMENU", "MAPMENU", "WORLDSIZE", "WORLDLAND", "WORLDTIDES",
              "WORLDORBIT", "WORLDCLOUDS", "WORLDLIFE", "DIFFICULTY",
              "USERULES", "RULES", "FACTION", "PLANETFALL", "NEWBASE"]
SCREENS = NG_SCREENS + ["INGAME_HUD"]
HUD_KEYS = H.HUD_KEYS
HUD_SEQ_PIN = ["INGAME_HUD", "STATUSLABS", "INGAME_HUD", "STATUSENERGY",
               "INGAME_HUD", "STATUSCOMM", "INGAME_HUD", "ENDYOURTURN",
               "FINISHINGTURN", "INGAME_HUD"]

# B62 canonical 17-step new-game walk (unchanged)
PLAN = [
    ("TOPMENU", "item", 0, "MAPMENU", "goto"),
    ("MAPMENU", "item", 0, "WORLDSIZE", "goto"),
    ("WORLDSIZE", "item", 2, "WORLDLAND", "goto"),
    ("WORLDLAND", "item", 0, "WORLDTIDES", "goto"),
    ("WORLDTIDES", "item", 0, "WORLDORBIT", "goto"),
    ("WORLDORBIT", "item", 0, "WORLDCLOUDS", "goto"),
    ("WORLDCLOUDS", "item", 0, "WORLDLIFE", "goto"),
    ("WORLDLIFE", "item", 0, "DIFFICULTY", "goto"),
    ("DIFFICULTY", "item", 4, "USERULES", "goto"),
    ("USERULES", "item", 2, "RULES", "goto"),
    ("RULES", "item", 3, "RULES", "TOGGLE"),
    ("RULES", "button", "Standard Rules", "USERULES", "goto"),
    ("USERULES", "ok", None, "FACTION", "goto"),
    ("FACTION", "listbox", 2, "FACTION", "SELECT"),
    ("FACTION", "ok", None, "PLANETFALL", "goto"),
    ("PLANETFALL", "ok", None, "NEWBASE", "goto"),
    ("NEWBASE", "ok", None, "INGAME_HUD", "terminal"),
]
TOTAL_PLAN = PLAN + H.HUD_PLAN

PANES_PIN = 1357
STEPS_PIN = 17
HUD_STEPS_PIN = 9
TOTAL_STEPS_PIN = 26
FACTION_PIN = 2
TOGGLE_IDX_PIN = 3
TRUNCATED_FINAL = "NEWBASE"
TRANSCRIPT_LINES_PIN = 29
FIXTURES = {"live_hud.png": "1ececf76e7adf11e",
            "m37_recovered.png": "88fd56825652cd99"}
ICONS_SHA16 = "e1e7e213717bb350"
HUD_PANE_PINS = {
    "STATUSLABS": ({"xs": 500}, "Status Report: Laboratories", []),
    "STATUSENERGY": ({"xs": 500}, "Status Report: Energy Banks", []),
    "STATUSCOMM": ({"xs": 500}, "Status Report: Communications",
                   ["^Integrity: $INTEG0", "^Might: $MIGHT1"]),
    "ENDYOURTURN": ({"xs": 300}, None,
                    ["Movement phase complete. Press ENTER to end your turn."]),
    "FINISHINGTURN": ({"xs": 300}, None,
                      ["Other players are finishing their turns..."]),
}
TRANSCRIPT_SHA = "e899934ad9a4ef8d08d3ff8f3de30e87f6b9c87709d52ee201b0fb0501516320"
SCREENS_SHA = "f2e23c66bbf5a81b7e1b407c100692ce88e55590eb6d73b06306c21dce7084f6"
HUD_SHA = "b38c3c51f4b326d9df389f7c3d95068f5a0b3075d4b9b037afe54306d5d19e0e"

STEP_RX = re.compile(
    r"^step (\d+) pane=(\S+) kind=(\S+) ident=(.+?) coord=(-?\d+),(-?\d+) "
    r"target=(\S+) out=(\S+) hit=([01]) \|")


def fresh(panes, alpha):
    return u.fresh(panes, alpha)


def _rect_of(m, kind, ident):
    if kind == "item":
        return m["item_r"][ident] if isinstance(ident, int) and \
            0 <= ident < len(m["item_r"]) else None
    if kind == "listbox":
        return m["lb_r"][ident] if isinstance(ident, int) and \
            0 <= ident < len(m["lb_r"]) else None
    if kind == "button":
        return m["btn_r"][m["buttons"].index(ident)] \
            if ident in m["buttons"] else None
    if kind == "hud":
        return m["btn_r"][m["buttons"].index(ident)] \
            if ident in m["buttons"] else None
    if kind == "ok":
        return m["ok_r"]
    if kind == "cancel":
        return m["cancel_r"]
    return None


def _label(m, kind, ident):
    if kind == "item":
        return m["items"][ident] if ident < len(m["items"]) else ""
    if kind == "listbox":
        return m["listbox"][ident] if ident < len(m["listbox"]) else ""
    if kind == "button":
        return ident
    if kind == "hud":
        return ident
    return "OK" if kind == "ok" else "Cancel"


def run_walk(ui, plan=None):
    plan = TOTAL_PLAN if plan is None else plan
    steps = []
    for n, (pane, kind, ident, exp_t, exp_o) in enumerate(plan, 1):
        before = ui.cur
        m = ui.model()
        rect = _rect_of(m, kind, ident)
        if rect is None:
            steps.append({"step": n, "pane": before, "kind": kind, "ident": ident,
                          "ident_s": str(ident), "label": "", "x": -1, "y": -1,
                          "target": before, "out": "MISS", "hit": False,
                          "ok": False, "exp_target": exp_t, "exp_out": exp_o})
            continue
        x, y = u.center(rect)
        out, target, got = ui.click(x, y)
        hit = (out != "NOOP" and target == ui.cur and got == ident)
        ok = (hit and before == pane and ui.cur == exp_t and out == exp_o)
        steps.append({"step": n, "pane": before, "kind": kind, "ident": ident,
                      "ident_s": str(ident), "label": _label(m, kind, ident),
                      "x": x, "y": y, "target": ui.cur, "out": out, "hit": hit,
                      "ok": ok, "exp_target": exp_t, "exp_out": exp_o})
    return steps


def walk_ok(steps):
    return bool(steps) and all(s["ok"] for s in steps)


def visited_screens(steps):
    if not steps:
        return []
    seq = [steps[0]["pane"]] + [s["target"] for s in steps]
    seen = []
    for p in seq:
        if p not in seen:
            seen.append(p)
    return seen


def transcript_text(steps, ui):
    lines = ["# B68 scripted new-game + in-game HUD walkthrough transcript",
             "# columns: step pane kind ident coord target out hit | label"]
    for s in steps:
        lines.append("step %02d pane=%s kind=%s ident=%s coord=%d,%d target=%s "
                     "out=%s hit=%d | %s"
                     % (s["step"], s["pane"], s["kind"], s["ident_s"], s["x"],
                        s["y"], s["target"], s["out"], 1 if s["hit"] else 0,
                        s["label"]))
    toggles = [i for i, v in enumerate(ui.rules) if v]
    fname = (alpha_name(ui))
    lines.append("final pane=%s faction=%s faction_name=%s rules_toggled=%d "
                 "toggle_idx=%s steps=%d hud_turn=%d hud_year=%d"
                 % (ui.cur, ui.faction, fname, len(toggles),
                    ",".join(str(i) for i in toggles), len(steps),
                    ui.hud["turn"], ui.hud["year"]))
    return "\n".join(lines) + "\n"


def alpha_name(ui):
    if ui.faction is None:
        return "?"
    return ui.alpha["FACTIONS"][ui.faction]["fields"][0]


def parse_transcript(text):
    rows = []
    for ln in text.splitlines():
        m = STEP_RX.match(ln)
        if not m:
            continue
        rows.append({"step": int(m.group(1)), "pane": m.group(2),
                     "kind": m.group(3), "ident": m.group(4),
                     "x": int(m.group(5)), "y": int(m.group(6)),
                     "target": m.group(7), "out": m.group(8),
                     "hit": m.group(9) == "1"})
    return rows


def replay(panes, alpha, rows):
    """Replay recorded coordinates on a fresh UI; return (ok, good, first_fail)."""
    ui = fresh(panes, alpha)
    good, first = 0, None
    for r in rows:
        if ui.cur != r["pane"]:
            first = "pane@%s" % r["step"]
            break
        out, target, got = ui.click(r["x"], r["y"])
        ok = (ui.cur == r["target"] and out == r["out"]
              and str(got) == r["ident"])
        if not ok:
            first = "step%d(got=%s cur=%s)" % (r["step"], got, ui.cur)
            break
        good += 1
    return (bool(rows) and good == len(rows)), good, first


def screen_path(pid):
    idx = NG_SCREENS.index(pid)
    return os.path.join(EVID, "b68_uiwalk_%02d_%s.png" % (idx, pid))


def all_screen_items():
    return [(pid, screen_path(pid)) for pid in NG_SCREENS] + \
           [(k, H.hud_screen_path(k)) for k in HUD_KEYS]


def render_screen(panes, alpha, ui, pid, steps):
    from PIL import Image, ImageDraw, ImageFont
    import io
    W, Hh = 1280, 768
    img = Image.new("RGB", (W, Hh))
    d = ImageDraw.Draw(img)
    for y in range(Hh):
        d.line([(0, y), (W, y)], fill=(8 + y * 24 // Hh, 16 + y * 40 // Hh,
                                       40 + y * 80 // Hh))
    font = ImageFont.load_default()
    idx = NG_SCREENS.index(pid)
    d.rectangle([0, 0, W - 1, 44], fill=(14, 22, 38), outline=(90, 110, 150))
    d.text((16, 8), "B68 UI NEW-GAME + IN-GAME HUD  screen %02d/21: %s   "
           "steps 26" % (idx + 1, pid), fill=(246, 240, 190), font=font)
    d.text((16, 26), "26 coordinate clicks  TOPMENU -> MAPMENU -> 6 world-gen "
           "-> DIFFICULTY -> USERULES -> RULES -> FACTION -> PLANETFALL -> "
           "NEWBASE -> INGAME_HUD -> 9 HUD clicks",
           fill=(150, 190, 230), font=font)
    m = ui.models[pid]
    ox, oy = 24, 64
    x0, y0, x1, y1 = m["rect"]
    d.rectangle([ox + x0 - 3, oy + y0 - 3, ox + x1 + 3, oy + y1 + 3],
                fill=(10, 14, 24), outline=(90, 110, 150))
    d.rectangle([ox + x0, oy + y0, ox + x1, oy + y1], fill=(18, 26, 42),
                outline=(120, 140, 180))
    cur = oy + y0 + u.PAD
    if m["caption"]:
        d.rectangle([ox + x0 + 1, cur, ox + x1 - 1, cur + u.HDR],
                    fill=(34, 54, 86))
        d.text((ox + x0 + 6, cur + 9), m["caption"][:56],
               fill=(245, 238, 180), font=font)
        cur += u.HDR
    for i, it in enumerate(m["items"]):
        r = m["item_r"][i]
        fill = (70, 90, 120)
        if pid == "RULES" and i < len(ui.rules) and ui.rules[i]:
            fill = (160, 120, 36)
        d.rectangle([ox + r[0], oy + r[1], ox + r[2], oy + r[3] - 1],
                    fill=fill)
        d.text((ox + r[0] + 4, oy + r[1] + 4), it[:52],
               fill=(235, 235, 220), font=font)
    for i, it in enumerate(m["listbox"]):
        r = m["lb_r"][i]
        fill = (60, 78, 104)
        if pid == "FACTION" and ui.faction == i:
            fill = (70, 120, 96)
        d.rectangle([ox + r[0], oy + r[1], ox + r[2], oy + r[3] - 1],
                    fill=fill)
        d.text((ox + r[0] + 4, oy + r[1] + 4), it[:52],
               fill=(235, 235, 220), font=font)
    for i, b in enumerate(m["buttons"]):
        r = m["btn_r"][i]
        d.rectangle([ox + r[0], oy + r[1], ox + r[2], oy + r[3] - 1],
                    fill=(58, 72, 100))
        d.text((ox + r[0] + 4, oy + r[1] + 4), b[:52],
               fill=(235, 235, 220), font=font)
    if m["ok_r"] is not None:
        r = m["ok_r"]
        d.rectangle([ox + r[0], oy + r[1], ox + r[2], oy + r[3] - 1],
                    fill=(46, 120, 80))
        d.text((ox + r[0] + 4, oy + r[1] + 4), "OK (Enter)",
               fill=(240, 245, 220), font=font)
    if m["cancel_r"] is not None:
        r = m["cancel_r"]
        d.rectangle([ox + r[0], oy + r[1], ox + r[2], oy + r[3] - 1],
                    fill=(120, 70, 60))
        d.text((ox + r[0] + 4, oy + r[1] + 4), "Cancel (Esc)",
               fill=(240, 245, 220), font=font)
    tx = 880
    d.rectangle([tx, 64, 1264, 746], fill=(16, 20, 34), outline=(160, 180, 220))
    d.text((tx + 8, 72), "B68 transcript (coordinate clicks)", fill=(245, 245, 210),
           font=font)
    y = 90
    for s in steps:
        d.text((tx + 8, y), "%02d %-10s %s %s @%d,%d -> %s"
               % (s["step"], s["pane"], s["kind"], s["ident_s"], s["x"], s["y"],
                  s["target"]), fill=(180, 220, 240), font=font)
        y += 15
    d.text((tx + 8, y + 6), "state: faction=%s rules=%s hud_turn=%d hud_year=%d"
           % (ui.faction, [i for i, v in enumerate(ui.rules) if v],
              ui.hud["turn"], ui.hud["year"]),
           fill=(255, 230, 90), font=font)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def collect(panes, alpha):
    ui = fresh(panes, alpha)
    steps = run_walk(ui, TOTAL_PLAN)
    tr = transcript_text(steps, ui)
    screens = {pid: render_screen(panes, alpha, ui, pid, steps)
               for pid in NG_SCREENS}
    huds = {k: H.render_hud_screen(panes, alpha, ui, k) for k in HUD_KEYS}
    return ui, steps, tr, screens, huds


def gate_g0(panes, alpha, ui):
    icons, isha = H.load_icons()
    iw, ih = icons.size
    isha16 = isha[:16]
    icon_sha_ok = (isha16 == ICONS_SHA16)
    fix = {}
    for name, sha16 in FIXTURES.items():
        path = os.path.join(EVID, "fixtures", name)
        data = open(path, "rb").read()
        from PIL import Image
        im = Image.open(path)
        im.load()
        gsha = hashlib.sha256(data).hexdigest()[:16]
        fix[name] = (im.size, gsha, gsha == sha16)
    hud_ok = True
    for pid, (props, cap, tls) in HUD_PANE_PINS.items():
        p = ui.byid.get(pid)
        if p is None:
            hud_ok = False
            continue
        w_ = u.widget_of(p, "caption")
        got_cap = w_.get("text") if w_ else None
        if (p.get("props") or {}) != props or got_cap != cap \
                or list(p.get("text_lines") or []) != tls \
                or pid not in ui.hud_models:
            hud_ok = False
    fname_ok = (alpha["FACTIONS"][FACTION_PIN]["fields"][0] == "UNIV"
                and len(alpha["FACTIONS"]) == 7)
    geo_ok = (u.HUD_BAR == (548, 592) and u.HUD_TC_BAND == (380, 450)
              and u.HUD_TC_Y == 416
              and u.HUD_TC_BAND[0] <= u.HUD_TC_Y <= u.HUD_TC_BAND[1]
              and (u.HUD_W, u.HUD_H) == (800, 600)
              and u.HUD_YEAR == 2101 and u.HUD_ENERGY == 11)
    hm = ui.hud_model
    hud_defs = (list(u.HUD_BUTTONS) == ["LABS", "ENERGY", "COMM",
                                        "TURN COMPLETE"]
                and set(u.HUD_ROUTES) == set(u.HUD_BUTTONS)
                and set(u.HUD_BUTTONS) <= set(u.HUD_BUTTON_RECTS)
                and all(u.HUD_ROUTES[b] in ui.byid for b in u.HUD_BUTTONS)
                and hm["buttons"] == u.HUD_BUTTONS
                and list(hm["btn_r"]) == [u.HUD_BUTTON_RECTS[b]
                                          for b in u.HUD_BUTTONS]
                and len(hm["rects"]) == len(u.HUD_BUTTONS)
                and [r[1] for r in hm["rects"]] == u.HUD_BUTTONS)
    plan_ok = (len(NG_SCREENS) == 14 and len(HUD_KEYS) == 7
               and len(PLAN) == STEPS_PIN and len(H.HUD_PLAN) == HUD_STEPS_PIN
               and len(TOTAL_PLAN) == TOTAL_STEPS_PIN)
    ok = (len(panes) == PANES_PIN and (iw, ih) == (800, 600)
          and icon_sha_ok and all(v[0] == (800, 600) and v[2]
                                  for v in fix.values())
          and hud_ok and fname_ok and geo_ok and hud_defs and plan_ok)
    rows = ["g0 pins panes=%d icons=%s sha16=%s pinned=%s sha_ok=%s "
            "fixtures=%s hud_panes=%s faction=%s geo=%s hud_defs=%s "
            "plans=(%d,%d,%d) ok=%s"
            % (len(panes), icons.size, isha16, ICONS_SHA16, icon_sha_ok,
               fix, hud_ok, fname_ok, geo_ok, hud_defs,
               len(PLAN), len(H.HUD_PLAN), len(TOTAL_PLAN), ok)]
    return ok, rows


def gate_g1(ui, steps):
    ng_steps, hud_steps = steps[:STEPS_PIN], steps[STEPS_PIN:]
    visited = visited_screens(ng_steps)
    hud_seq = ([hud_steps[0]["pane"]] + [s["target"] for s in hud_steps]
               if hud_steps else [])
    hits = sum(1 for s in steps if s["hit"])
    toggles = [i for i, v in enumerate(ui.rules) if v]
    ok = (walk_ok(steps) and hits == TOTAL_STEPS_PIN
          and len(steps) == TOTAL_STEPS_PIN and len(hud_steps) == HUD_STEPS_PIN
          and visited == SCREENS and hud_seq == HUD_SEQ_PIN
          and ui.cur == "INGAME_HUD" and ui.faction == FACTION_PIN
          and toggles == [TOGGLE_IDX_PIN] and ui.hud["turn"] == 2
          and ui.hud["year"] == u.HUD_YEAR + 1)
    rows = ["g1 walk steps=%d hits=%d/%d ng_visited=%d hud_seq=%d==%s "
            "final=%s faction=%r rules=%r hud=(turn %d, year %d) ok=%s"
            % (len(steps), hits, len(steps), len(visited),
               hud_seq == HUD_SEQ_PIN, hud_seq == HUD_SEQ_PIN, ui.cur,
               ui.faction, toggles, ui.hud["turn"], ui.hud["year"], ok)]
    return ok, rows


def gate_g2(panes, alpha, ui, steps):
    text = transcript_text(steps, ui)
    disk = open(TRANSCRIPT_PATH, encoding="utf-8").read()
    sha = hashlib.sha256(disk.encode()).hexdigest()
    nlines = len(disk.splitlines())
    rows_p = parse_transcript(disk)
    r_ok, good, first = replay(panes, alpha, rows_p)
    t1 = parse_transcript(disk)
    t1[0]["x"] += 500
    t2 = parse_transcript(disk)
    t2[0]["target"] = "SCENARIOMENU"
    t3 = parse_transcript(disk)
    t3[17]["x"] += 500
    o1, _, f1 = replay(panes, alpha, t1)
    o2, _, f2 = replay(panes, alpha, t2)
    o3, _, f3 = replay(panes, alpha, t3)
    tamper = ((not o1) and str(f1).startswith("step1")
              and (not o2) and str(f2).startswith("step1")
              and (not o3) and str(f3).startswith("step18"))
    ok = (disk == text and sha == TRANSCRIPT_SHA
          and nlines == TRANSCRIPT_LINES_PIN and len(rows_p) == TOTAL_STEPS_PIN
          and r_ok and good == TOTAL_STEPS_PIN and first is None and tamper)
    rows = ["g2 transcript lines=%d parsed=%d disk==mem=%s sha=%s pinned=%s "
            "sha_ok=%s replay=%d/%d tamper=%s fails=(%r,%r,%r) "
            "first_fail=%r"
            % (nlines, len(rows_p), disk == text, sha, TRANSCRIPT_SHA,
               sha == TRANSCRIPT_SHA, good, TOTAL_STEPS_PIN, tamper,
               f1, f2, f3, first)]
    return ok, rows


def gate_g3(panes, alpha, ui, steps, huds):
    from PIL import Image
    shas, bad = [], []
    for pid in NG_SCREENS:
        path = screen_path(pid)
        disk = open(path, "rb").read()
        im = Image.open(path)
        im.load()
        cols = len(im.convert("RGB").getcolors(maxcolors=1 << 24) or [])
        ren = render_screen(panes, alpha, ui, pid, steps)
        if (im.size != (1280, 768) or cols < 24 or len(disk) < 5000
                or disk != ren):
            bad.append(pid)
        shas.append(hashlib.sha256(disk).hexdigest())
    for k in HUD_KEYS:
        path = H.hud_screen_path(k)
        disk = open(path, "rb").read()
        im = Image.open(path)
        im.load()
        cols = len(im.convert("RGB").getcolors(maxcolors=1 << 24) or [])
        ren = H.render_hud_screen(panes, alpha, ui, k)
        if (im.size != (800, 600) or cols < 24 or len(disk) < 5000
                or disk != ren):
            bad.append(k)
        shas.append(hashlib.sha256(disk).hexdigest())
    comb = hashlib.sha256("".join(shas).encode()).hexdigest()
    uniq = len(set(shas))
    ok = (not bad and uniq == len(NG_SCREENS) + len(HUD_KEYS)
          and comb == SCREENS_SHA)
    rows = ["g3 screens=%d (ng=%d hud=%d) unique=%d bad=%r combined=%s "
            "pinned=%s combined_ok=%s"
            % (len(shas), len(NG_SCREENS), len(HUD_KEYS), uniq, bad[:4], comb,
               SCREENS_SHA, comb == SCREENS_SHA)]
    return ok, rows


def gate_g4(panes, alpha):
    ui = fresh(panes, alpha)
    st = run_walk(ui, PLAN[:-1])
    c_trunc = (ui.cur == TRUNCATED_FINAL
               and not (walk_ok(st) and visited_screens(st) == SCREENS
                        and ui.cur == "INGAME_HUD"))
    ui2 = fresh(panes, alpha)
    rival = [("TOPMENU", "item", 2, "SCENARIOMENU", "goto"),
             ("SCENARIOMENU", "item", 0, "ST_TERM", "terminal")]
    st2 = run_walk(ui2, rival)
    c_rival = (ui2.cur == "ST_TERM" and visited_screens(st2) != SCREENS)
    ui3 = fresh(panes, alpha)
    m3 = ui3.model()
    before = ui3.cur
    o3 = ui3.click(m3["rect"][2] + 5, (m3["rect"][1] + m3["rect"][3]) // 2)
    c_noop = (o3[0] == "NOOP" and ui3.cur == before)
    u4 = fresh(panes, alpha)
    run_walk(u4, PLAN)
    o_out = u4.click(10, 300)
    c_hudnoop = (o_out[0] == "NOOP" and u4.cur == "INGAME_HUD"
                 and u4.hud["turn"] == 1)
    rt = u.HUD_BUTTON_RECTS["TURN COMPLETE"]
    m4 = u4.model()
    rE = m4["btn_r"][m4["buttons"].index("ENERGY")]
    cxE, cyE = u.center(rE)
    oE, tE, gE = u4.click(cxE, cyE)
    c_chip = (oE == "goto" and tE == "STATUSENERGY" and gE == "ENERGY"
              and u4.cur == "STATUSENERGY")
    u4b = fresh(panes, alpha)
    run_walk(u4b, PLAN)
    o_band = u4b.click((rt[0] + rt[2]) // 2, 440)
    c_band = (o_band[0] == "NOOP" and u4b.cur == "INGAME_HUD")
    u5 = fresh(panes, alpha)
    run_walk(u5, PLAN + H.HUD_PLAN[:7])
    c_end = (u5.cur == "ENDYOURTURN" and u5.hud["turn"] == 1)
    o5 = u.act(u5, "ok", None)
    c_mid = (o5[2] and u5.cur == "FINISHINGTURN" and u5.hud["turn"] == 1
             and u5.hud["year"] == u.HUD_YEAR)
    o6 = u.act(u5, "cancel", None)
    c_cancel = (o6[2] and u6_cur_ok(u5) and u5.hud["turn"] == 1
                and u5.hud["year"] == u.HUD_YEAR)
    u6 = fresh(panes, alpha)
    run_walk(u6, TOTAL_PLAN)
    c_adv = (u6.hud["turn"] == 2 and u6.hud["year"] == u.HUD_YEAR + 1)
    ok = (c_trunc and c_rival and c_noop and c_hudnoop and c_band and c_chip
          and c_end and c_mid and c_cancel and c_adv)
    rows = ["g4 controls trunc=%s rival=%s noop=%s hud_noop=%s "
            "band_offset_noop=%s chip_energy=%s(%s,%s) no_adv_ok_cancel=(%s,%s,%s) "
            "adv_ok=%s ok=%s"
            % (c_trunc, c_rival, c_noop, c_hudnoop, c_band, c_chip, gE, tE,
               c_end, c_mid, c_cancel, c_adv, ok)]
    return ok, rows


def u6_cur_ok(u5):
    return u5.cur == "INGAME_HUD"


def gate_g5(panes, alpha, ui, steps, huds):
    import io as _io
    from PIL import Image
    path = H.hud_screen_path("INGAME_HUD")
    disk = open(path, "rb").read()
    sha = hashlib.sha256(disk).hexdigest()
    im = Image.open(path)
    im.load()
    cols = len(im.convert("RGB").getcolors(maxcolors=1 << 24) or [])
    lines = H.hud_state_lines(alpha, ui, "INGAME_HUD")
    fname = alpha["FACTIONS"][FACTION_PIN]["fields"][0]
    exp1 = ["HUD TURN 1 YEAR 2101 ENERGY 11",
            "HUD FACTION %d %s" % (FACTION_PIN, fname),
            "HUD SCREEN INGAME_HUD"]
    t2 = H.hud_state_lines(alpha, ui, "INGAME_HUD_T2")
    state_ok = (lines == exp1 and t2[0] == "HUD TURN 2 YEAR 2102 ENERGY 11"
                and ui.faction == FACTION_PIN)
    base, isha = H.load_icons()
    icon_sha_ok = (isha[:16] == ICONS_SHA16)
    ren = Image.open(_io.BytesIO(huds["INGAME_HUD"])).convert("RGB")
    base_ok = (disk == huds["INGAME_HUD"])
    bp, rp = base.load(), ren.load()

    def frac(y0, y1):
        n = d = 0
        for y in range(y0, y1):
            for x in range(800):
                d += 1
                if bp[x, y] != rp[x, y]:
                    n += 1
        return round(n / d, 4)

    bar_diff, top_diff = frac(548, 592), frac(0, 24)
    rt = u.HUD_BUTTON_RECTS["TURN COMPLETE"]
    cy = (rt[1] + rt[3]) // 2
    geo_ok = (cy == u.HUD_TC_Y and u.HUD_TC_BAND[0] <= cy <= u.HUD_TC_BAND[1]
              and 0 <= rt[0] < rt[2] <= 800 and 0 <= rt[1] < rt[3] <= 600)
    pane_bad, pane_sha = [], []
    for pid in u.HUD_PANES:
        props, cap, tls = HUD_PANE_PINS[pid]
        m = ui.hud_models[pid]
        p = ui.byid[pid]
        im2 = Image.open(_io.BytesIO(huds[pid]))
        im2.load()
        c2 = len(im2.convert("RGB").getcolors(maxcolors=1 << 24) or [])
        w_ = u.widget_of(p, "caption")
        gcap = w_.get("text") if w_ else None
        pin_ok = (gcap == cap and list(p.get("text_lines") or []) == tls
                  and m["xs"] == props["xs"]
                  and (m["rect"][0] + m["rect"][2]) == 800
                  and m["texts"] == tls
                  and len(m["text_r"]) == len(tls)
                  and m["buttons"] == u.buttons_for(p))
        if (not pin_ok or im2.size != (800, 600) or c2 < 24
                or huds[pid] == huds["INGAME_HUD"]):
            pane_bad.append(pid)
        pane_sha.append(hashlib.sha256(huds[pid]).hexdigest())
    fix_ok, fix_stats = True, []
    for name in FIXTURES:
        pth = os.path.join(EVID, "fixtures", name)
        fim = Image.open(pth).convert("RGB")
        fp = fim.load()

        def bfrac(y0, y1):
            n = d = 0
            for y in range(y0, y1):
                for x in range(800):
                    d += 1
                    r, g, b = fp[x, y]
                    if (r + g + b) // 3 > 90:
                        n += 1
            return round(n / d, 4)

        bf, tf = bfrac(548, 592), bfrac(380, 450)
        good = fim.size == (800, 600) and bf > 0.02 and tf > 0.05
        fix_ok = fix_ok and good
        fix_stats.append((name, bf, tf, good))
    t2_sha = hashlib.sha256(huds["INGAME_HUD_T2"]).hexdigest()
    ok = (sha == HUD_SHA and im.size == (800, 600) and cols >= 24
          and state_ok and icon_sha_ok and base_ok
          and bar_diff > 0.5 and top_diff > 0.5 and geo_ok
          and not pane_bad and len(set(pane_sha)) == len(pane_sha)
          and t2_sha != sha and fix_ok)
    rows = ["g5 hud sha=%s pinned=%s sha_ok=%s size=%s colors=%d state(T1)=%r "
            "state_ok=%s icon_sha_ok=%s disk==render=%s "
            "diff=(bar %.3f, top %.3f) tc_cy=%d geo_ok=%s "
            "panes_bad=%r t2_distinct=%s fixtures=%s ok=%s"
            % (sha, HUD_SHA, sha == HUD_SHA, im.size, cols, lines, state_ok,
               icon_sha_ok, base_ok, bar_diff, top_diff, cy, geo_ok,
               pane_bad, t2_sha != sha, fix_stats, ok)]
    return ok, rows


def _content_digest(c):
    ui, steps, tr, screens, huds = c
    h = hashlib.sha256()
    h.update(tr.encode())
    for pid in NG_SCREENS:
        h.update(hashlib.sha256(screens[pid]).digest())
    for k in HUD_KEYS:
        h.update(hashlib.sha256(huds[k]).digest())
    h.update(json.dumps(steps, sort_keys=True).encode())
    h.update(json.dumps(ui.hud, sort_keys=True).encode())
    return h.hexdigest()[:16]


def gate_g6(c1, c2):
    d1 = _content_digest(c1)
    d2 = _content_digest(c2)
    same_tr = c1[2] == c2[2]
    same_png = c1[3] == c2[3] and c1[4] == c2[4]
    same_walk = c1[1] == c2[1]
    same_state = (c1[0].cur == c2[0].cur and c1[0].faction == c2[0].faction
                  and c1[0].rules == c2[0].rules and c1[0].hud == c2[0].hud)
    ok = (d1 == d2 and same_tr and same_png and same_walk and same_state)
    rows = ["g6 determinism digest1=%s digest2=%s x2=%s transcript_same=%s "
            "png_same=%s walk_same=%s state_same=%s ok=%s"
            % (d1, d2, d1 == d2, same_tr, same_png, same_walk, same_state,
               ok)]
    return ok, rows


def main(argv):
    panes = u.load_panes()
    alpha = u.load_alpha()
    c1 = collect(panes, alpha)
    ui, steps, tr, screens, huds = c1
    os.makedirs(EVID, exist_ok=True)
    with open(TRANSCRIPT_PATH, "w", encoding="utf-8") as f:
        f.write(tr)
    for pid in NG_SCREENS:
        with open(screen_path(pid), "wb") as f:
            f.write(screens[pid])
    for k in HUD_KEYS:
        with open(H.hud_screen_path(k), "wb") as f:
            f.write(huds[k])
    c2 = collect(panes, alpha)
    gates, rows = [], []
    ok, r = gate_g0(panes, alpha, ui)
    gates.append(("G0", ok)); rows += r
    ok, r = gate_g1(ui, steps)
    gates.append(("G1", ok)); rows += r
    ok, r = gate_g2(panes, alpha, ui, steps)
    gates.append(("G2", ok)); rows += r
    ok, r = gate_g3(panes, alpha, ui, steps, huds)
    gates.append(("G3", ok)); rows += r
    ok, r = gate_g4(panes, alpha)
    gates.append(("G4", ok)); rows += r
    ok, r = gate_g5(panes, alpha, ui, steps, huds)
    gates.append(("G5", ok)); rows += r
    ok, r = gate_g6(c1, c2)
    gates.append(("G6", ok)); rows += r
    digest = hashlib.sha256("\n".join(rows).encode()).hexdigest()[:16]
    with open(os.path.join(EVID, "b68_uiwalk.txt"), "w") as f:
        for g, o in gates:
            f.write("%s %s\n" % (g, "PASS" if o else "FAIL"))
        f.write("\n".join(rows) + "\ndigest %s\n" % digest)
    print("\n".join(rows))
    n_ok = sum(1 for _, o in gates if o)
    good = n_ok == len(gates)
    print("PASS B68: %d/%d gates  digest %s" % (n_ok, len(gates), digest)
          if good else
          "FAIL B68: %d/%d gates  digest %s" % (n_ok, len(gates), digest))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

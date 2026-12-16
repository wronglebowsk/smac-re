#!/usr/bin/env python3
"""B62 - UI full new-game walkthrough: scripted coordinate walk over the B55
pane model (sim.uiflow), one PNG artifact per screen, deterministic transcript.
Tier B (runnable accept + discriminating assertions). Spec: BUILD_SPINE.md "B62".
Accept: python3 -u -m sim.uiwalk -> PASS B62: <n>/<n> gates  digest <hex>
        + evidence/b62_uiwalk.txt + evidence/b62_uiwalk_transcript.txt
        + 15 PNG screens evidence/b62_uiwalk_NN_<PANE>.png. No box, no /proc, no gdb.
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

EVID = os.path.join(ROOT, "evidence")
TRANSCRIPT_PATH = os.path.join(EVID, "b62_uiwalk_transcript.txt")

# 15 distinct screens visited by the 17-step canonical new-game walk
SCREENS = ["TOPMENU", "MAPMENU", "WORLDSIZE", "WORLDLAND", "WORLDTIDES",
           "WORLDORBIT", "WORLDCLOUDS", "WORLDLIFE", "DIFFICULTY", "USERULES",
           "RULES", "FACTION", "PLANETFALL", "NEWBASE", "INGAME_HUD"]

# (pane, kind, ident, expected target pane, expected outcome)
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

PANES_PIN = 1357
STEPS_PIN = 17
FACTION_PIN = 2
TOGGLE_IDX_PIN = 3
TRUNCATED_FINAL = "NEWBASE"
TRANSCRIPT_LINES_PIN = 20
TRANSCRIPT_SHA = "093f04c8d1917524af34c07df5881e107ab5795dd9db17d3b98949c1e61de1ed"
SCREENS_SHA = "a69fa55b6455690c83c4f2abd43034d65f3f99414710cfdd510ce0352600f07b"
HUD_SHA = "dfbe671632dba0ebdacc66335e2861f0a918d4c53ea6c4a46010e862f97d9c0a"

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
    return "OK" if kind == "ok" else "Cancel"


def run_walk(ui, plan=None):
    plan = PLAN if plan is None else plan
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
    lines = ["# B62 scripted new-game UI walkthrough transcript",
             "# columns: step pane kind ident coord target out hit | label"]
    for s in steps:
        lines.append("step %02d pane=%s kind=%s ident=%s coord=%d,%d target=%s "
                     "out=%s hit=%d | %s"
                     % (s["step"], s["pane"], s["kind"], s["ident_s"], s["x"],
                        s["y"], s["target"], s["out"], 1 if s["hit"] else 0,
                        s["label"]))
    toggles = [i for i, v in enumerate(ui.rules) if v]
    fname = (ui.model("FACTION")["listbox"][ui.faction]
             if ui.faction is not None else "?")
    lines.append("final pane=%s faction=%s faction_name=%s rules_toggled=%d "
                 "toggle_idx=%s steps=%d"
                 % (ui.cur, ui.faction, fname, len(toggles),
                    ",".join(str(i) for i in toggles), len(steps)))
    return "\n".join(lines) + "\n"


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
    idx = SCREENS.index(pid)
    return os.path.join(EVID, "b62_uiwalk_%02d_%s.png" % (idx, pid))
def _cof(pid):
    v = int(hashlib.sha1(pid.encode()).hexdigest()[:4], 16)
    return (60 + v % 110, 70 + (v >> 4) % 110, 95 + (v >> 8) % 120)


def hud_state_lines(alpha, ui):
    fname = (ui.model("FACTION")["listbox"][ui.faction]
             if ui.faction is not None else "?")
    toggles = [i for i, v in enumerate(ui.rules) if v]
    return ["FACTION %d %s" % (ui.faction, fname),
            "RULES TOGGLED %d [%s]"
            % (len(toggles), ",".join(str(i) for i in toggles)),
            "SCREEN INGAME_HUD NEW GAME READY"]


def render_screen(panes, alpha, ui, pid, steps):
    from PIL import Image, ImageDraw, ImageFont
    import io
    W, H = 1280, 768
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=(8 + y * 24 // H, 16 + y * 40 // H,
                                       40 + y * 80 // H))
    font = ImageFont.load_default()
    idx = SCREENS.index(pid)
    d.rectangle([0, 0, W - 1, 44], fill=(14, 22, 38), outline=(90, 110, 150))
    d.text((16, 8), "B62 UI NEW-GAME WALKTHROUGH  screen %02d/%d: %s   "
           "step 17/17" % (idx + 1, len(SCREENS), pid),
           fill=(246, 240, 190), font=font)
    d.text((16, 26), "17 coordinate clicks  TOPMENU -> MAPMENU -> 6 world-gen "
           "-> DIFFICULTY -> USERULES -> RULES -> FACTION -> PLANETFALL -> "
           "NEWBASE -> INGAME_HUD", fill=(150, 190, 230), font=font)
    if pid == "INGAME_HUD":
        hx, hy, hw, hh = 20, 64, 840, 682
        d.rectangle([hx, hy, hx + hw, hy + hh], fill=(10, 36, 28),
                    outline=(200, 200, 170))
        d.rectangle([hx, hy, hx + hw, hy + 26], fill=(30, 60, 90))
        d.text((hx + 8, hy + 8), "INGAME HUD  (game pane terminal)   NEW GAME "
               "Year 2101  Energy 11  TURN COMPLETE  MENU  COMMLINK",
               fill=(245, 230, 150), font=font)
        lines = hud_state_lines(alpha, ui)
        for k, ln in enumerate(lines):
            d.text((hx + 8, hy + 34 + k * 14), ln, fill=(190, 230, 190),
                   font=font)
        pal = [(26, 72, 54), (30, 86, 60), (40, 96, 70), (24, 66, 50),
               (54, 104, 76), (44, 82, 96), (70, 92, 70)]
        for gy in range(9):
            for gx in range(26):
                v = int(hashlib.sha1(("hud%d,%d" % (gx, gy)).encode())
                        .hexdigest()[:2], 16)
                cx0, cy0 = hx + 8 + gx * 32, hy + 86 + gy * 30
                d.rectangle([cx0, cy0, cx0 + 30, cy0 + 28],
                            fill=pal[v % len(pal)])
                if v % 9 == 0:
                    d.text((cx0 + 10, cy0 + 9), "b", fill=(250, 240, 180),
                           font=font)
        d.text((hx + 8, hy + 86 + 9 * 30 + 8), "game pane reached by the "
               "scripted new-game walkthrough", fill=(255, 230, 90), font=font)
    else:
        m = ui.model(pid)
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
    # transcript panel
    tx = 880
    d.rectangle([tx, 64, 1264, 746], fill=(16, 20, 34), outline=(160, 180, 220))
    d.text((tx + 8, 72), "B62 transcript (coordinate clicks)", fill=(245, 245, 210),
           font=font)
    y = 90
    for s in steps:
        d.text((tx + 8, y), "%02d %-10s %s %s @%d,%d -> %s"
               % (s["step"], s["pane"], s["kind"], s["ident_s"], s["x"], s["y"],
                  s["target"]), fill=(180, 220, 240), font=font)
        y += 16
    d.text((tx + 8, 92 + 17 * 16 + 8), "state: faction=%s rules_toggled=%s"
           % (ui.faction, [i for i, v in enumerate(ui.rules) if v]),
           fill=(255, 230, 90), font=font)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def gate_g0(panes, alpha, ui):
    seq = []
    for p in [PLAN[0][0]] + [s[3] for s in PLAN]:
        if p not in seq:
            seq.append(p)
    pane_screens = all(p in ui.byid for p in SCREENS[:-1])
    hud_term = (SCREENS[-1] == "INGAME_HUD" and "INGAME_HUD" in u.TERMINALS
                and "INGAME_HUD" not in ui.byid)
    ws_rows = alpha["WORLDSIZE"][1:]
    ws = [r["fields"][0].split("|")[0].strip() for r in ws_rows]
    df = [r["fields"][0] for r in alpha["DIFF"][:6]]
    fc_rows = alpha["FACTIONS"]
    fc = [r["fields"][0] for r in fc_rows]
    am = (len(alpha["WORLDSIZE"]) == 6 and len(ws_rows) == 5
          and len(alpha["DIFF"]) >= 6 and len(fc_rows) == 7
          and ui.model("WORLDSIZE")["items"] == ws
          and ui.model("DIFFICULTY")["items"] == df
          and ui.model("FACTION")["listbox"] == fc)
    ok = (len(panes) == PANES_PIN and pane_screens and hud_term
          and len(SCREENS) == 15 and len(set(SCREENS)) == 15
          and len(PLAN) == STEPS_PIN and seq == SCREENS and am
          and 0 <= FACTION_PIN < len(fc) and 0 <= TOGGLE_IDX_PIN < 18)
    rows = ["g0 pins panes=%d screens=%d unique=%s steps=%d seq_ok=%s "
            "pane_split=%s hud_terminal=%s counts=(%d,%d,%d) alpha_match=%s"
            % (len(panes), len(SCREENS), len(set(SCREENS)) == 15, len(PLAN),
               seq == SCREENS, pane_screens, hud_term, len(ws), len(df),
               len(fc), am)]
    return ok, rows


def gate_g1(ui, steps):
    visited = visited_screens(steps)
    toggles = [i for i, v in enumerate(ui.rules) if v]
    hits = sum(1 for s in steps if s["hit"])
    ok = (walk_ok(steps) and hits == STEPS_PIN and len(steps) == STEPS_PIN
          and visited == SCREENS and ui.cur == "INGAME_HUD"
          and ui.faction == FACTION_PIN and toggles == [TOGGLE_IDX_PIN])
    rows = ["g1 walk steps=%d hits=%d/%d visited=%d=%s final=%s faction=%r "
            "rules_toggled=%r ok=%s"
            % (len(steps), hits, len(steps),
               len(visited), visited == SCREENS, ui.cur, ui.faction, toggles, ok)]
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
    o1, _, f1 = replay(panes, alpha, t1)
    o2, _, f2 = replay(panes, alpha, t2)
    tamper = ((not o1) and str(f1).startswith("step1")
              and (not o2) and str(f2).startswith("step1"))
    ok = (disk == text and sha == TRANSCRIPT_SHA
          and nlines == TRANSCRIPT_LINES_PIN and len(rows_p) == STEPS_PIN
          and r_ok and good == STEPS_PIN and first is None and tamper)
    rows = ["g2 transcript lines=%d parsed=%d disk==mem=%s sha=%s pinned=%s "
            "sha_ok=%s replay=%d/%d tamper_caught=%s tamper_fails=(%r,%r) "
            "first_fail=%r"
            % (nlines, len(rows_p), disk == text, sha, TRANSCRIPT_SHA,
               sha == TRANSCRIPT_SHA, good, STEPS_PIN, tamper, f1, f2, first)]
    return ok, rows


def gate_g3(panes, alpha, ui, steps):
    from PIL import Image
    shas, bad = [], []
    for pid in SCREENS:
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
    comb = hashlib.sha256("".join(shas).encode()).hexdigest()
    uniq = len(set(shas))
    ok = (not bad and uniq == len(SCREENS) and comb == SCREENS_SHA)
    rows = ["g3 screens=%d unique=%d bad=%r combined=%s pinned=%s combined_ok=%s"
            % (len(SCREENS), uniq, bad[:4], comb, SCREENS_SHA,
               comb == SCREENS_SHA)]
    return ok, rows


def path_matches(ui, steps):
    return (walk_ok(steps) and visited_screens(steps) == SCREENS
            and ui.cur == "INGAME_HUD")


def gate_g4(panes, alpha):
    ui = fresh(panes, alpha)
    st = run_walk(ui, PLAN[:-1])
    c_trunc = (ui.cur == TRUNCATED_FINAL and not path_matches(ui, st))
    ui2 = fresh(panes, alpha)
    rival = [("TOPMENU", "item", 2, "SCENARIOMENU", "goto"),
             ("SCENARIOMENU", "item", 0, "ST_TERM", "terminal")]
    st2 = run_walk(ui2, rival)
    c_rival = (ui2.cur == "ST_TERM" and not path_matches(ui2, st2)
               and visited_screens(st2) != SCREENS)
    ui3 = fresh(panes, alpha)
    m3 = ui3.model()
    before = ui3.cur
    o3 = ui3.click(m3["rect"][2] + 5, (m3["rect"][1] + m3["rect"][3]) // 2)
    c_noop = (o3[0] == "NOOP" and ui3.cur == before)
    ui4 = fresh(panes, alpha)
    run_walk(ui4, PLAN[:2])
    m4 = ui4.model()
    r = m4["item_r"][2]
    cx, cy = (r[0] + r[2]) // 2, (r[1] + r[3]) // 2 + u.ROW_H
    o4, t4, got4 = ui4.click(cx, cy)
    c_off = (o4 != "NOOP" and str(got4) == "3" and ui4.cur == "WORLDLAND")
    ok = c_trunc and c_rival and c_noop and c_off
    rows = ["g4 controls truncated_stops=%s rejected=%s | rival_final=%s "
            "path_rejected=%s | outside_noop=%s | offset_got=%s cur=%s "
            "detected=%s ok=%s"
            % (ui.cur, c_trunc, ui2.cur, c_rival, c_noop, got4, ui4.cur,
               c_off, ok)]
    return ok, rows


def gate_g5(panes, alpha, ui, steps):
    from PIL import Image
    path = screen_path("INGAME_HUD")
    disk = open(path, "rb").read()
    sha = hashlib.sha256(disk).hexdigest()
    im = Image.open(path)
    im.load()
    cols = len(im.convert("RGB").getcolors(maxcolors=1 << 24) or [])
    others = set()
    for p in SCREENS:
        if p != "INGAME_HUD":
            others.add(hashlib.sha256(open(screen_path(p), "rb").read())
                       .hexdigest())
    lines = hud_state_lines(alpha, ui)
    fname = alpha["FACTIONS"][FACTION_PIN]["fields"][0]
    model_name = ui.model("FACTION")["listbox"][FACTION_PIN]
    toggles = [i for i, v in enumerate(ui.rules) if v]
    state_ok = (lines[0] == "FACTION %d %s" % (FACTION_PIN, fname)
                and lines[1] == "RULES TOGGLED 1 [%d]" % TOGGLE_IDX_PIN
                and model_name == fname and toggles == [TOGGLE_IDX_PIN])
    ok = (sha == HUD_SHA and im.size == (1280, 768) and cols >= 24
          and sha not in others and state_ok)
    rows = ["g5 hud sha=%s pinned=%s sha_ok=%s size=%s colors=%d distinct=%s "
            "state=%r state_ok=%s"
            % (sha, HUD_SHA, sha == HUD_SHA, im.size, cols,
               sha not in others, lines, state_ok)]
    return ok, rows


def collect(panes, alpha):
    ui = fresh(panes, alpha)
    steps = run_walk(ui)
    tr = transcript_text(steps, ui)
    screens = {pid: render_screen(panes, alpha, ui, pid, steps)
               for pid in SCREENS}
    return ui, steps, tr, screens


def _content_digest(c):
    ui, steps, tr, screens = c
    h = hashlib.sha256()
    h.update(tr.encode())
    for pid in SCREENS:
        h.update(hashlib.sha256(screens[pid]).digest())
    h.update(json.dumps(steps, sort_keys=True).encode())
    return h.hexdigest()[:16]


def gate_g6(c1, c2):
    d1 = _content_digest(c1)
    d2 = _content_digest(c2)
    same_tr = c1[2] == c2[2]
    same_png = c1[3] == c2[3]
    same_walk = c1[1] == c2[1]
    same_state = (c1[0].cur == c2[0].cur and c1[0].faction == c2[0].faction
                  and c1[0].rules == c2[0].rules)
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
    ui, steps, tr, screens = c1
    os.makedirs(EVID, exist_ok=True)
    with open(TRANSCRIPT_PATH, "w", encoding="utf-8") as f:
        f.write(tr)
    for pid in SCREENS:
        with open(screen_path(pid), "wb") as f:
            f.write(screens[pid])
    c2 = collect(panes, alpha)
    gates, rows = [], []
    ok, r = gate_g0(panes, alpha, ui)
    gates.append(("G0", ok)); rows += r
    ok, r = gate_g1(ui, steps)
    gates.append(("G1", ok)); rows += r
    ok, r = gate_g2(panes, alpha, ui, steps)
    gates.append(("G2", ok)); rows += r
    ok, r = gate_g3(panes, alpha, ui, steps)
    gates.append(("G3", ok)); rows += r
    ok, r = gate_g4(panes, alpha)
    gates.append(("G4", ok)); rows += r
    ok, r = gate_g5(panes, alpha, ui, steps)
    gates.append(("G5", ok)); rows += r
    ok, r = gate_g6(c1, c2)
    gates.append(("G6", ok)); rows += r
    digest = hashlib.sha256("\n".join(rows).encode()).hexdigest()[:16]
    with open(os.path.join(EVID, "b62_uiwalk.txt"), "w") as f:
        for g, o in gates:
            f.write("%s %s\n" % (g, "PASS" if o else "FAIL"))
        f.write("\n".join(rows) + "\ndigest %s\n" % digest)
    print("\n".join(rows))
    n_ok = sum(1 for _, o in gates if o)
    good = n_ok == len(gates)
    print("PASS B62: %d/%d gates  digest %s" % (n_ok, len(gates), digest)
          if good else
          "FAIL B62: %d/%d gates  digest %s" % (n_ok, len(gates), digest))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

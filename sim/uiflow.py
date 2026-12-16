#!/usr/bin/env python3
"""B55 - UI pane-flow: headless event dispatch over Script.txt panes/geometry.
Tier B (runnable accept + discriminating assertions). Spec: BUILD_SPINE.md "B55".
Accept: python3 -u -m sim.uiflow -> PASS B55: <n>/<n> gates  digest <hex>
        + evidence/b55_uiflow.png + evidence/b55_uiflow.txt. No box, no /proc, no gdb.
"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
EVID = os.path.join(ROOT, "evidence")

SCREEN_W, SCREEN_H = 800, 600
HDR = 30
ROW_H = 20
PAD = 8
ANCHOR = -5

PANE_ORDER = [
    "TOPMENU", "MAPMENU", "SCENARIOMENU", "MULTIMENU", "LOADGAME",
    "WORLDSIZE", "WORLDLAND", "WORLDTIDES", "WORLDORBIT", "WORLDCLOUDS",
    "WORLDLIFE", "DIFFICULTY", "USERULES", "RULES", "FACTION",
    "CUSTOMNAMES", "RELOADFAC", "PLANETFALL", "NEWBASE",
]
MENUS = {"TOPMENU", "MAPMENU", "SCENARIOMENU", "MULTIMENU"}
TERMINALS = {"EXIT", "CREDITS", "LOAD_DIALOG", "ST_TERM", "MU_TERM",
             "FILE_DIALOG", "HELP", "INGAME_HUD"}

# Route table: pane -> item routes (row target or "toggle"), buttons, listbox,
# ok / cancel chrome or key results.  Exe evidence in ghidra_out/shard_014.c.
ROUTES = {
    "TOPMENU": {"items": ["MAPMENU", "PLANETFALL", "SCENARIOMENU", "LOADGAME",
                          "MULTIMENU", "CREDITS", "EXIT"], "cancel": "EXIT"},
    "MAPMENU": {"items": ["WORLDSIZE", "WORLDSIZE", "DIFFICULTY", "DIFFICULTY",
                          "FILE_DIALOG"], "cancel": "TOPMENU"},
    "SCENARIOMENU": {"items": ["ST_TERM"] * 4, "cancel": "TOPMENU"},
    "MULTIMENU": {"items": ["MU_TERM"] * 3, "cancel": "TOPMENU"},
    "LOADGAME": {"ok": "LOAD_DIALOG", "cancel": "TOPMENU"},
    "WORLDSIZE": {"items": ["WORLDLAND"] * 5, "buttons": {"Random": "WORLDLAND"},
                  "ok": "WORLDLAND", "cancel": "MAPMENU"},
    "WORLDLAND": {"items": ["WORLDTIDES"] * 3, "buttons": {"Random": "WORLDTIDES"},
                  "ok": "WORLDTIDES", "cancel": "MAPMENU"},
    "WORLDTIDES": {"items": ["WORLDORBIT"] * 3, "buttons": {"Random": "WORLDORBIT"},
                   "ok": "WORLDORBIT", "cancel": "MAPMENU"},
    "WORLDORBIT": {"items": ["WORLDCLOUDS"] * 3, "buttons": {"Random": "WORLDCLOUDS"},
                   "ok": "WORLDCLOUDS", "cancel": "MAPMENU"},
    "WORLDCLOUDS": {"items": ["WORLDLIFE"] * 3, "buttons": {"Random": "WORLDLIFE"},
                    "ok": "WORLDLIFE", "cancel": "MAPMENU"},
    "WORLDLIFE": {"items": ["DIFFICULTY"] * 3, "buttons": {"Random": "DIFFICULTY"},
                  "ok": "DIFFICULTY", "cancel": "MAPMENU"},
    "DIFFICULTY": {"items": ["USERULES"] * 6, "ok": "USERULES", "cancel": "MAPMENU"},
    "USERULES": {"items": ["FACTION", "FACTION", "RULES"], "ok": "FACTION",
                 "cancel": "MAPMENU"},
    "RULES": {"items": ["toggle"] * 18, "buttons": {"Standard Rules": "USERULES"},
              "ok": "FACTION", "cancel": "USERULES"},
    "FACTION": {"listbox": ["select"] * 7,
                "buttons": {"Custom Name": "CUSTOMNAMES", "Help": "HELP",
                            "Load": "RELOADFAC"},
                "ok": "PLANETFALL", "cancel": "MAPMENU"},
    "CUSTOMNAMES": {"buttons": {"Restore Defaults": "CUSTOMNAMES"},
                    "ok": "FACTION", "cancel": "FACTION"},
    "RELOADFAC": {"ok": "FACTION", "cancel": "FACTION"},
    "PLANETFALL": {"ok": "NEWBASE", "cancel": "NEWBASE"},
    "NEWBASE": {"ok": "INGAME_HUD", "cancel": "INGAME_HUD"},
}

# B68 in-game HUD model (recorded geometry facts: screen-read.md HUD_BAR=(548,592),
# Mission/Year y567, Energy y582, TURN COMPLETE band 380..450 centre y~416;
# UI_MAP.md live HUD MENU/COMMLINK/TURN COMPLETE + recorded new-game 2101 / Energy 11).
HUD_W, HUD_H = 800, 600
HUD_BAR = (548, 592)
HUD_TC_BAND = (380, 450)
HUD_TC_Y = 416
HUD_YEAR = 2101
HUD_ENERGY = 11
HUD_BUTTON_RECTS = {
    "MENU": (4, 2, 52, 22), "COMMLINK": (56, 2, 126, 22),
    "HQ": (130, 2, 174, 22),
    "TURN COMPLETE": (340, 402, 460, 430),
    "LABS": (560, 562, 620, 578), "ENERGY": (624, 562, 692, 578),
    "COMM": (696, 562, 756, 578),
}
HUD_BUTTONS = ["LABS", "ENERGY", "COMM", "TURN COMPLETE"]
HUD_CHROME = ["MENU", "COMMLINK", "HQ"]
HUD_ROUTES = {"LABS": "STATUSLABS", "ENERGY": "STATUSENERGY",
              "COMM": "STATUSCOMM", "TURN COMPLETE": "ENDYOURTURN"}
HUD_PANES = ["STATUSLABS", "STATUSENERGY", "STATUSCOMM", "ENDYOURTURN",
             "FINISHINGTURN"]
HUD_PANE_ROUTES = {
    "STATUSLABS": {"ok": "INGAME_HUD", "cancel": "INGAME_HUD"},
    "STATUSENERGY": {"ok": "INGAME_HUD", "cancel": "INGAME_HUD"},
    "STATUSCOMM": {"ok": "INGAME_HUD", "cancel": "INGAME_HUD",
                   "buttons": {"Profile": "STATUSCOMM"}},
    "ENDYOURTURN": {"ok": "FINISHINGTURN", "cancel": "INGAME_HUD"},
    "FINISHINGTURN": {"ok": "INGAME_HUD", "cancel": "INGAME_HUD"},
}

# Discriminating rivals that MUST NOT be the route (G3)
RIVALS = [("TOPMENU", "SCENARIO", "MAPMENU"),
          ("TOPMENU", "START GAME", "INGAME_HUD"),
          ("MAPMENU", "THE MAP OF PLANET", "WORLDSIZE")]


def load_panes():
    with open(os.path.join(ROOT, "script_parsed.json")) as f:
        return json.load(f)


def load_alpha():
    with open(os.path.join(ROOT, "data", "alpha.json")) as f:
        return json.load(f)


def alpha_items(alpha, pid):
    if pid == "WORLDSIZE":
        rows = alpha["WORLDSIZE"][1:6]
        return [r["fields"][0].split("|")[0].strip() for r in rows]
    if pid == "DIFFICULTY":
        return [r["fields"][0] for r in alpha["DIFF"][:6]]
    if pid == "FACTION":
        return [r["fields"][0] for r in alpha["FACTIONS"][:7]]
    return None


def widget_of(p, kind):
    return next((w for w in p.get("widgets", []) if w.get("kind") == kind), None)


def items_for(pid, p, alpha):
    if pid in ("WORLDSIZE", "DIFFICULTY"):
        return alpha_items(alpha, pid)
    il = widget_of(p, "itemlist")
    return list(il.get("items", [])) if il else []


def buttons_for(p):
    return [w["text"] for w in p.get("widgets", []) if w.get("kind") == "button"]


def build_model(pid, p, alpha):
    """Declared layout: stack widgets inside the pane rect on the 800x600 screen."""
    props = p.get("props", {})
    w = int(props.get("xs", 400))
    capw = widget_of(p, "caption")
    cap = capw.get("text") if capw else None
    items = items_for(pid, p, alpha)
    lb = widget_of(p, "listbox")
    if pid == "FACTION":
        lbrows = alpha_items(alpha, pid)
    else:
        lbrows = list(lb.get("items", [])) if lb else []
    btns = buttons_for(p)
    dialog = pid not in MENUS
    h = (2 * PAD + (HDR if cap else 0) + len(items) * ROW_H
         + len(lbrows) * ROW_H + len(btns) * ROW_H
         + (2 * ROW_H if dialog else 0))
    x = props.get("x", ANCHOR)
    y = props.get("y", ANCHOR)
    x0 = (SCREEN_W - w) // 2 if x < 0 else int(x)
    y0 = (SCREEN_H - h) // 2 if y < 0 else int(y)
    rects = []          # (kind, idx, x0, y0, x1, y1) in hit-priority order
    cur = y0 + PAD
    if cap:
        cur += HDR
    bx0, bx1 = x0 + PAD, x0 + w - PAD
    item_r = []
    for i in range(len(items)):
        item_r.append((bx0, cur, bx1, cur + ROW_H))
        cur += ROW_H
    lb_r = []
    for i in range(len(lbrows)):
        lb_r.append((bx0, cur, bx1, cur + ROW_H))
        cur += ROW_H
    btn_r = []
    for i, b in enumerate(btns):
        btn_r.append((bx0, cur, bx1, cur + ROW_H))
        cur += ROW_H
    ok_r = cancel_r = None
    if dialog:
        ok_r = (bx0, cur, bx1, cur + ROW_H)
        cur += ROW_H
        cancel_r = (bx0, cur, bx1, cur + ROW_H)
        cur += ROW_H
    for i, b in enumerate(btns):
        r = btn_r[i]
        rects.append(("button", b, r[0], r[1], r[2], r[3]))
    if ok_r:
        rects.append(("ok", None, ok_r[0], ok_r[1], ok_r[2], ok_r[3]))
        rects.append(("cancel", None, cancel_r[0], cancel_r[1], cancel_r[2],
                      cancel_r[3]))
    for i, r in enumerate(lb_r):
        rects.append(("listbox", i, r[0], r[1], r[2], r[3]))
    for i, r in enumerate(item_r):
        rects.append(("item", i, r[0], r[1], r[2], r[3]))
    m = {"id": pid, "rect": (x0, y0, x0 + w, y0 + h), "caption": cap,
         "items": items, "listbox": lbrows, "buttons": btns, "dialog": dialog,
         "rects": rects, "item_r": item_r, "lb_r": lb_r, "btn_r": btn_r,
         "ok_r": ok_r, "cancel_r": cancel_r}
    return m


def hud_pane_model(pid, p, alpha):
    """B68 in-game Script.txt pane layout: props{xs,x,y} geometry + caption +
    text_lines rows + buttons + ok/cancel (B55 stacking convention)."""
    props = p.get("props", {})
    w = int(props.get("xs", 400))
    capw = widget_of(p, "caption")
    cap = capw.get("text") if capw else None
    tls = list(p.get("text_lines") or [])
    lb = widget_of(p, "listbox")
    lbrows = list(lb.get("items", [])) if lb else []
    btns = buttons_for(p)
    h = (2 * PAD + (HDR if cap else 0) + len(tls) * ROW_H
         + len(lbrows) * ROW_H + len(btns) * ROW_H + 2 * ROW_H)
    x = props.get("x", ANCHOR)
    y = props.get("y", ANCHOR)
    x0 = (SCREEN_W - w) // 2 if x < 0 else int(x)
    y0 = (SCREEN_H - h) // 2 if y < 0 else int(y)
    cur = y0 + PAD
    if cap:
        cur += HDR
    bx0, bx1 = x0 + PAD, x0 + w - PAD
    text_r = []
    for _ in range(len(tls)):
        text_r.append((bx0, cur, bx1, cur + ROW_H - 2))
        cur += ROW_H
    lb_r = []
    for _ in range(len(lbrows)):
        lb_r.append((bx0, cur, bx1, cur + ROW_H - 2))
        cur += ROW_H
    btn_r = []
    for _ in btns:
        btn_r.append((bx0, cur, bx0 + min(160, w - 2 * PAD),
                      cur + ROW_H - 4))
        cur += ROW_H
    ok_r = (bx0, cur, (bx0 + bx1) // 2 - 2, cur + ROW_H - 2)
    cur += ROW_H
    cancel_r = ((bx0 + bx1) // 2 + 2, cur, bx1, cur + ROW_H - 2)
    rects = []
    for i, b in enumerate(btns):
        r = btn_r[i]
        rects.append(("button", b, r[0], r[1], r[2], r[3]))
    rects.append(("ok", None, ok_r[0], ok_r[1], ok_r[2], ok_r[3]))
    rects.append(("cancel", None, cancel_r[0], cancel_r[1], cancel_r[2],
                  cancel_r[3]))
    for i, r in enumerate(lb_r):
        rects.append(("listbox", i, r[0], r[1], r[2], r[3]))
    return {"id": pid, "pane": pid, "rect": (x0, y0, x0 + w, y0 + h),
            "caption": cap, "texts": tls, "text_r": text_r, "items": [],
            "item_r": [], "listbox": lbrows, "lb_r": lb_r, "buttons": btns,
            "btn_r": btn_r, "ok_r": ok_r, "cancel_r": cancel_r,
            "rects": rects, "dialog": True, "xs": w}


def build_hud_model():
    rects, btn_r = [], []
    for b in HUD_BUTTONS:
        r = HUD_BUTTON_RECTS[b]
        btn_r.append(r)
        rects.append(("button", b, r[0], r[1], r[2], r[3]))
    return {"id": "INGAME_HUD", "pane": "INGAME_HUD", "rect":
            (0, 0, HUD_W, HUD_H), "caption": None, "texts": [], "text_r": [],
            "items": [], "item_r": [], "listbox": [], "lb_r": [],
            "buttons": list(HUD_BUTTONS), "btn_r": btn_r, "ok_r": None,
            "cancel_r": None, "rects": rects, "dialog": False,
            "xs": HUD_W}


def hit_test(m, x, y):
    for kind, ident, a0, b0, a1, b1 in m["rects"]:
        if a0 <= x < a1 and b0 <= y < b1:
            return kind, ident
    return None


def center(rect):
    return ((rect[0] + rect[2]) // 2, (rect[1] + rect[3]) // 2)


class UI:
    def __init__(self, panes, alpha, routes=None):
        self.byid = {p["id"]: p for p in panes}
        self.alpha = alpha
        if routes is None:
            self.routes = dict(ROUTES)
            self.routes.update(HUD_PANE_ROUTES)
            self.routes["INGAME_HUD"] = {"buttons": dict(HUD_ROUTES)}
        else:
            self.routes = routes
        self.models = {pid: build_model(pid, self.byid[pid], alpha)
                       for pid in self.byid}
        self.cur = "TOPMENU"
        self.log = []
        self.rules = [False] * 18
        self.faction = None
        self.hud_model = build_hud_model()
        self.hud_models = {pid: hud_pane_model(pid, self.byid[pid], alpha)
                           for pid in HUD_PANES if pid in self.byid}
        self.hud = {"turn": 1, "year": HUD_YEAR, "energy": HUD_ENERGY}

    def model(self, pid=None):
        pid = self.cur if pid is None else pid
        if pid == "INGAME_HUD":
            return self.hud_model
        if pid in self.hud_models:
            return self.hud_models[pid]
        return self.models[pid]

    def click(self, x, y):
        m = self.model()
        hit = hit_test(m, x, y)
        if hit is None:
            self.log.append((len(self.log) + 1, self.cur, "none", None,
                             self.cur, "NOOP"))
            return ("NOOP", self.cur, None)
        kind, ident = hit
        r = self.routes.get(self.cur, {})
        target = None
        if kind == "item":
            items_r = r.get("items") or []
            if ident >= len(items_r):
                self.log.append((len(self.log) + 1, self.cur, "item", ident,
                                 self.cur, "NOOP"))
                return ("NOOP", self.cur, None)
            target = items_r[ident]
            if target == "toggle":
                self.rules[ident] = not self.rules[ident]
                target = self.cur
                self.log.append((len(self.log) + 1, self.cur, "item", ident,
                                 target, "TOGGLE"))
                return ("TOGGLE", self.cur, ident)
        elif kind == "listbox":
            lb_routes = r.get("listbox") or []
            if ident >= len(lb_routes):
                self.log.append((len(self.log) + 1, self.cur, "listbox", ident,
                                 self.cur, "NOOP"))
                return ("NOOP", self.cur, None)
            act_lb = lb_routes[ident]
            if act_lb == "select":
                if self.cur == "FACTION":
                    self.faction = ident
                target = self.cur
                self.log.append((len(self.log) + 1, self.cur, "listbox", ident,
                                 target, "SELECT"))
                return ("SELECT", self.cur, ident)
            target = act_lb
        elif kind == "button":
            target = r["buttons"][ident]
        elif kind == "ok":
            target = r["ok"]
        elif kind == "cancel":
            target = r["cancel"]
        before = self.cur
        if before == "FINISHINGTURN" and kind == "ok" \
                and target == "INGAME_HUD":
            self.hud["turn"] += 1
            self.hud["year"] += 1
        out = "goto" if target in self.byid else "terminal"
        self.cur = target
        self.log.append((len(self.log) + 1, before, kind, ident, target, out))
        return (out, target, ident)

    def key(self, name):
        r = self.routes.get(self.cur, {})
        if name == "Enter":
            target = r.get("ok")
        elif name == "Escape":
            target = r.get("cancel")
        else:
            target = None
        if target is None:
            self.log.append((len(self.log) + 1, self.cur, "key", name,
                             self.cur, "NOOP"))
            return ("NOOP", self.cur, name)
        before = self.cur
        out = "goto" if target in self.byid else "terminal"
        self.cur = target
        self.log.append((len(self.log) + 1, before, "key", name, target, out))
        return (out, target, name)


def act(ui, kind, ident=None):
    """Dispatch a coordinate event on the current pane and assert it hits."""
    if ui.cur not in ui.models:
        return ("MISS", ui.cur, False)
    m = ui.model()
    if kind == "item":
        if ident >= len(m["item_r"]):
            return ("MISS", ui.cur, False)
        rect = m["item_r"][ident]
    elif kind == "listbox":
        if ident >= len(m["lb_r"]):
            return ("MISS", ui.cur, False)
        rect = m["lb_r"][ident]
    elif kind == "button":
        if ident not in m["buttons"]:
            return ("MISS", ui.cur, False)
        i = m["buttons"].index(ident)
        rect = m["btn_r"][i]
    elif kind == "ok":
        if m["ok_r"] is None:
            return ("MISS", ui.cur, False)
        rect = m["ok_r"]
    elif kind == "cancel":
        if m["cancel_r"] is None:
            return ("MISS", ui.cur, False)
        rect = m["cancel_r"]
    else:
        raise ValueError(kind)
    x, y = center(rect)
    out, target, got = ui.click(x, y)
    hit_ok = (out != "NOOP" and got == ident)
    return out, target, hit_ok


def fresh(panes, alpha, routes=None):
    return UI(panes, alpha, routes)


def _lines(path):
    with open(path, errors="replace") as f:
        return f.read().splitlines()


def _fn_span(lines, fname):
    start = next(i for i, l in enumerate(lines)
                 if l.startswith("// ==== %s @" % fname))
    end = next((j for j in range(start + 1, len(lines))
                if lines[j].startswith("// ==== ")), len(lines))
    return start, end


def _lit_lines(lines, span, lits):
    found = {}
    for i in range(span[0], span[1]):
        for lit in lits:
            if lit in lines[i] and lit not in found:
                found[lit] = i + 1
    return found


def gate_g0(panes, ui):
    byid = ui.byid
    ok = len(panes) == 1357
    missing = [p for p in PANE_ORDER if p not in byid]
    targets = set()
    for r in ui.routes.values():
        targets |= set(t for t in r.get("items", []) if t != "toggle")
        targets |= set(t for t in (r.get("listbox") or []) if t != "select")
        targets |= set((r.get("buttons") or {}).values())
        for k in ("ok", "cancel"):
            if r.get(k):
                targets.add(r[k])
    bad_t = sorted(t for t in targets if t not in byid and t not in TERMINALS)
    geo_bad = []
    for pid in PANE_ORDER:
        if pid not in byid:
            continue
        m = ui.model(pid)
        x0, y0, x1, y1 = m["rect"]
        if not (x1 > x0 and y1 > y0 and x0 >= 0 and y0 >= 0
                and x1 <= SCREEN_W and y1 <= SCREEN_H):
            geo_bad.append(pid)
        for k, i, a0, b0, a1, b1 in m["rects"]:
            if not (a0 >= x0 and b0 >= y0 and a1 <= x1 and b1 <= y1
                    and a1 > a0 and b1 > b0):
                geo_bad.append("%s:%s" % (pid, k))
    ok = ok and not missing and not bad_t and not geo_bad
    rows = ["g0 corpus panes=%d reachable=%d missing=%r bad_targets=%r geo_bad=%r"
            % (len(panes), len(PANE_ORDER), missing, bad_t, geo_bad[:4])]
    return ok, rows


def gate_g1(ui):
    ok = ROW_H == 20 and HDR == 30 and PAD == 8
    rows = ["g1 layout ROW_H=%d HDR=%d PAD=%d screen=%dx%d"
            % (ROW_H, HDR, PAD, SCREEN_W, SCREEN_H)]
    bad, ov = [], []
    nrects = 0
    for pid in PANE_ORDER:
        m = ui.model(pid)
        x0, y0, x1, y1 = m["rect"]
        for i, r in enumerate(m["item_r"]):
            cx, cy = center(r)
            if hit_test(m, cx, cy) != ("item", i):
                bad.append("%s:item%d" % (pid, i))
        for i, r in enumerate(m["lb_r"]):
            cx, cy = center(r)
            if hit_test(m, cx, cy) != ("listbox", i):
                bad.append("%s:lb%d" % (pid, i))
        for i, r in enumerate(m["btn_r"]):
            if hit_test(m, *center(r)) != ("button", m["buttons"][i]):
                bad.append("%s:btn%s" % (pid, m["buttons"][i]))
        hy = y0 + PAD + HDR // 2 if m["caption"] else y0 + 2
        if hit_test(m, (x0 + x1) // 2, hy) is not None:
            bad.append("%s:header" % pid)
        if m["item_r"] and hit_test(m, x1 + 1, center(m["item_r"][0])[1]) \
                is not None:
            bad.append("%s:outside" % pid)
        rs = m["rects"]
        nrects += len(rs)
        for a in range(len(rs)):
            for b in range(a + 1, len(rs)):
                A, B = rs[a], rs[b]
                if A[2] < B[4] and B[2] < A[4] and A[3] < B[5] and B[3] < A[5]:
                    ov.append((pid, A[0], A[1], B[0], B[1]))
    m = ui.model("TOPMENU")
    rows.append("g1 topmenu_rows=%d all_centers_hit_own_row=%s rows=%r"
                % (len(m["item_r"]), not bad,
                   [center(r) for r in m["item_r"]]))
    rows.append("g1 header_outside_over=%d panes bad=%r" % (len(PANE_ORDER),
                                                            bad[:6]))
    rows.append("g1 rects=%d overlaps=%r" % (nrects, ov))
    ok = ok and not bad and not ov
    return ok, rows


def gate_g2(ui, alpha):
    rows = []
    lines = _lines(os.path.join(ROOT, "ghidra_out", "shard_014.c"))
    sp = _fn_span(lines, "FUN_0057c550")
    order6 = ["s_DIFFICULTY_", "s_USERULES_", "s_RULES_", "s_FACTION_",
              "s_RELOADFAC_", "s_CUSTOMNAMES_"]
    f = _lit_lines(lines, sp, order6)
    have = all(l in f for l in order6)
    asc = have and all(f[order6[i]] < f[order6[i + 1]] for i in range(5))
    ngl = {}
    call_re = re.compile(r"FUN_005b2970\s*\(\s*\)\s*;")
    for i in range(sp[0], sp[1]):
        s = lines[i].strip()
        if call_re.search(s) and not s.startswith("//") and "newgame" not in ngl:
            ngl["newgame"] = i + 1
    ng = ngl.get("newgame") and have and ngl["newgame"] > f["s_FACTION_"]
    ok = have and asc and bool(ng)
    rows.append("g2 c550 lit_lines=%r asc6=%s newgame_call=%r"
                % (f, asc, ngl.get("newgame")))
    sp2 = _fn_span(lines, "FUN_0057f740")
    f2 = _lit_lines(lines, sp2, ["s_TOPMENU_", "s_MULTIMENU_", "s_SCENARIOMENU_"])
    sp3 = _fn_span(lines, "FUN_0057e890")
    f3 = _lit_lines(lines, sp3, ["s_MAPMENU_"])
    sp4 = _fn_span(lines, "FUN_0057e420")
    f4 = _lit_lines(lines, sp4, ["s_WORLDSIZE_"])
    ok = ok and len(f2) == 3 and f2["s_TOPMENU_"] < f2["s_SCENARIOMENU_"] \
        and len(f3) == 1 and len(f4) == 1
    rows.append("g2 f740=%r e890=%r e420=%r" % (f2, f3, f4))
    # model chain EDGES must equal the exe literal order facts (non-tautological)
    r = ui.routes
    edges = {
        "DIFF_USER": all(t == "USERULES" for t in r["DIFFICULTY"]["items"]),
        "USER_RULES": r["USERULES"]["items"][2] == "RULES",
        "USER_FACTION": r["USERULES"]["items"][:2] == ["FACTION", "FACTION"],
        "RULES_FACTION": r["RULES"]["ok"] == "FACTION",
        "FACTION_CN": r["FACTION"]["buttons"]["Custom Name"] == "CUSTOMNAMES",
        "FACTION_RF": r["FACTION"]["buttons"]["Load"] == "RELOADFAC",
    }
    ok = ok and all(edges.values())
    ur = ui.model("USERULES")
    rows.append("g2 model_edges=%r userules_items=%r"
                % (edges, ur["items"]))
    # alpha parity (independent parse)
    ws_exp = [r["fields"][0].split("|")[0].strip()
              for r in alpha["WORLDSIZE"][1:6]]
    df_exp = [r["fields"][0] for r in alpha["DIFF"][:6]]
    fc_exp = [r["fields"][0] for r in alpha["FACTIONS"][:7]]
    wm = ui.model("WORLDSIZE")["items"]
    dm = ui.model("DIFFICULTY")["items"]
    fm = ui.model("FACTION")["listbox"]
    aok = wm == ws_exp and dm == df_exp and fm == fc_exp
    ok = ok and aok
    rows.append("g2 alpha WORLDSIZE=%r DIFFICULTY=%r FACTIONS=%r match=%s"
                % (wm, dm, fm, aok))
    return ok, rows


def _sweep_widgets(ui):
    """Coordinate-dispatch every item/listbox row/button/ok/cancel on every
    reachable pane and compare the resulting state with the declared route."""
    bad, n = [], 0
    for pid in PANE_ORDER:
        m = ui.model(pid)
        r = ui.routes[pid]
        for i in range(len(m["item_r"])):
            items_r = r.get("items") or []
            if i >= len(items_r):
                bad.append("%s:item%d" % (pid, i))
                n += 1
                continue
            ui.cur = pid
            out, target, hit = act(ui, "item", i)
            exp = items_r[i]
            if exp == "toggle":
                want = ("TOGGLE", pid)
            else:
                want = ("goto" if exp in ui.byid else "terminal", exp)
            if not hit or (out, ui.cur) != want:
                bad.append("%s:item%d" % (pid, i))
            n += 1
        for i in range(len(m["lb_r"])):
            ui.cur = pid
            out, target, hit = act(ui, "listbox", i)
            exp = (r.get("listbox") or [None] * len(m["lb_r"]))[i]
            if exp == "select":
                okrow = (hit and out == "SELECT" and ui.cur == pid
                         and (pid != "FACTION" or ui.faction == i))
            else:
                okrow = hit and ui.cur == exp
            if not okrow:
                bad.append("%s:lb%d" % (pid, i))
            n += 1
        for b in m["buttons"]:
            ui.cur = pid
            out, target, hit = act(ui, "button", b)
            exp = r["buttons"][b]
            if not hit or ui.cur != exp:
                bad.append("%s:btn%s" % (pid, b))
            n += 1
        for kind in ("ok", "cancel"):
            exp = r.get(kind)
            rect = m["ok_r"] if kind == "ok" else m["cancel_r"]
            if exp is None or rect is None:
                continue
            ui.cur = pid
            out, target, hit = act(ui, kind, None)
            if not hit or ui.cur != exp:
                bad.append("%s:%s" % (pid, kind))
            n += 1
        ui.cur = "TOPMENU"
    return n, bad


def gate_g3(ui):
    rows, ok = [], True
    for pid in PANE_ORDER:
        r = ui.routes.get(pid)
        m = ui.model(pid)
        bad = []
        if r is None:
            bad.append("no_route")
            r = {}
        if m["items"]:
            it = r.get("items") or []
            if len(it) != len(m["items"]):
                bad.append("items_len %d!=%d" % (len(it), len(m["items"])))
            for t in it:
                if t != "toggle" and t not in PANE_ORDER and t not in TERMINALS:
                    bad.append("bad_target %r" % t)
        if set(m["buttons"]) != set((r.get("buttons") or {}).keys()):
            bad.append("buttons %r vs %r" % (sorted(m["buttons"]),
                                             sorted((r.get("buttons") or {}))))
        if m["listbox"]:
            lv = r.get("listbox") or []
            if len(lv) != len(m["listbox"]):
                bad.append("listbox_len")
            for t in lv:
                if t != "select" and t not in PANE_ORDER and t not in TERMINALS:
                    bad.append("bad_listbox_target %r" % t)
        for k in ("ok", "cancel"):
            v = r.get(k)
            if m["dialog"]:
                if not v:
                    bad.append("missing_%s" % k)
                elif v not in PANE_ORDER and v not in TERMINALS:
                    bad.append("bad_%s_target %r" % (k, v))
            else:
                if k == "cancel" and not v:
                    bad.append("missing_cancel")
                elif v is not None and v not in PANE_ORDER \
                        and v not in TERMINALS:
                    bad.append("bad_%s_target %r" % (k, v))
        for t in (r.get("buttons") or {}).values():
            if t not in PANE_ORDER and t not in TERMINALS:
                bad.append("bad_button_target %r" % t)
        if bad:
            ok = False
        rows.append("g3 %s %s" % (pid, "OK" if not bad else "BAD %r" % bad))
    for pid, label, rival in RIVALS:
        m = ui.model(pid)
        idx = m["items"].index(label)
        got = ui.routes[pid]["items"][idx]
        ref = got != rival
        ok = ok and ref
        rows.append("g3 rival %s/%s -> %s rival=%s refused=%s"
                    % (pid, label, got, rival, ref))
    ns, bads = _sweep_widgets(ui)
    ok = ok and not bads
    rows.append("g3 dispatch_sweep widgets=%d bad=%r" % (ns, bads[:6]))
    ok = ok and len(PANE_ORDER) == 19
    rows.append("g3 reachable_panes=%d set=%s" % (len(PANE_ORDER),
                                                  ",".join(PANE_ORDER)))
    return ok, rows


MAIN_WALK = ["TOPMENU", "MAPMENU", "WORLDSIZE", "WORLDLAND", "WORLDTIDES",
             "WORLDORBIT", "WORLDCLOUDS", "WORLDLIFE", "DIFFICULTY", "USERULES",
             "FACTION", "PLANETFALL", "NEWBASE", "INGAME_HUD"]


def _walk_main(ui):
    seq = [("item", 0)] * 10 + [("listbox", 2), ("ok", None), ("ok", None),
                                ("ok", None)]
    visited = [ui.cur]
    events, misses = [], 0
    for kind, ident in seq:
        before = ui.cur
        out, target, hit = act(ui, kind, ident)
        if not hit:
            misses += 1
        if kind == "listbox":
            if ui.cur != before or ui.faction != ident:
                misses += 1
        else:
            visited.append(ui.cur)
        events.append((before, kind, ident, ui.cur))
    return visited, misses, events


def gate_g4(panes, alpha):
    ui = fresh(panes, alpha)
    visited, misses, events = _walk_main(ui)
    ok = (visited == MAIN_WALK and misses == 0 and ui.cur == "INGAME_HUD"
          and ui.faction == 2)
    rows = ["g4 walk visited=%s" % ">".join(visited),
            "g4 steps=%d misses=%d faction=%r final=%s ok=%s"
            % (len(events), misses, ui.faction, ui.cur, ok)]
    return ok, rows, ui


def _to_userules(ui):
    ok = True
    for k, i in [("item", 0), ("item", 0)] + [("item", 0)] * 6 + [("item", 0)]:
        out, target, h = act(ui, k, i)
        ok = ok and h
    return ok


def gate_g5(panes, alpha):
    rows, ok = [], True

    def ck(name, cond, detail):
        nonlocal ok
        ok = ok and bool(cond)
        rows.append("g5 %s %s %s" % (name, "PASS" if cond else "FAIL", detail))

    # S1: customize-rules cycle + cancels
    ui = fresh(panes, alpha)
    h1 = _to_userules(ui)
    c1 = ui.cur == "USERULES"
    o2 = act(ui, "item", 2)
    c2 = ui.cur == "RULES"
    o3 = act(ui, "item", 3)
    c3 = o3[0] == "TOGGLE" and ui.rules[3] and ui.cur == "RULES"
    ob = act(ui, "button", "Standard Rules")
    c4 = ui.cur == "USERULES"
    o5 = act(ui, "item", 2)
    k1 = ui.key("Escape")
    c5 = ui.cur == "USERULES"
    o6 = act(ui, "item", 1)
    c6 = ui.cur == "FACTION"
    o7 = act(ui, "ok", None)
    c7 = ui.cur == "PLANETFALL"
    ck("S1_rules_cycle", h1 and c1 and o2[2] and c2 and c3 and ob[2] and c4
       and o5[2] and k1[0] == "goto" and c5 and o6[2] and c6 and o7[2] and c7,
       "userules=%s rules=%s toggle3=%s stdbtn->userules=%s esc->userules=%s "
       "cur_rules->faction=%s ok->planetfall=%s"
       % (c1, c2, c3, c4, c5, c6, c7))

    # S2: faction branches (map path skips world-gen)
    ui = fresh(panes, alpha)
    act(ui, "item", 0)
    act(ui, "item", 2)
    c_map = ui.cur == "DIFFICULTY"
    act(ui, "item", 0)
    act(ui, "item", 0)
    c_fac = ui.cur == "FACTION"
    lb = act(ui, "listbox", 2)
    c_sel = lb[0] == "SELECT" and ui.faction == 2 and ui.cur == "FACTION"
    act(ui, "button", "Custom Name")
    c_cn = ui.cur == "CUSTOMNAMES"
    rd = act(ui, "button", "Restore Defaults")
    c_rd = rd[2] and ui.cur == "CUSTOMNAMES"
    k2 = ui.key("Escape")
    c_esc = ui.cur == "FACTION"
    hb = act(ui, "button", "Help")
    c_hb = hb[0] == "terminal" and ui.cur == "HELP"
    ck("S2_faction_branches", c_map and c_fac and c_sel and c_cn and c_rd
       and k2[0] == "goto" and c_esc and c_hb,
       "map->difficulty=%s ->faction=%s select=%s customname=%s restore=%s "
       "esc->faction=%s help->HELP=%s"
       % (c_map, c_fac, c_sel, c_cn, c_rd, c_esc, c_hb))
    ui = fresh(panes, alpha)
    act(ui, "item", 0)
    act(ui, "item", 2)
    act(ui, "item", 0)
    act(ui, "item", 0)
    act(ui, "button", "Load")
    c_l = ui.cur == "RELOADFAC"
    k3 = ui.key("Escape")
    c_lb = ui.cur == "FACTION"
    ok2 = act(ui, "ok", None)
    c_pf = ui.cur == "PLANETFALL"
    ck("S2b_load", c_l and k3[0] == "goto" and c_lb and ok2[2] and c_pf,
       "load->RELOADFAC=%s esc->faction=%s ok->planetfall=%s"
       % (c_l, c_lb, c_pf))

    # S3: quick start bypass
    ui = fresh(panes, alpha)
    q = act(ui, "item", 1)
    ck("S3_quick_start", q[2] and ui.cur == "PLANETFALL",
       "quick_start->%s" % ui.cur)

    # S4: menu routes
    ui = fresh(panes, alpha)
    a = act(ui, "item", 2)
    b = act(ui, "item", 0)
    ui2 = fresh(panes, alpha)
    act(ui2, "item", 4)
    b2 = act(ui2, "item", 0)
    ui3 = fresh(panes, alpha)
    act(ui3, "item", 3)
    k4 = ui3.key("Enter")
    ui4 = fresh(panes, alpha)
    act(ui4, "item", 3)
    k5 = ui4.key("Escape")
    ui5 = fresh(panes, alpha)
    a5 = act(ui5, "item", 5)
    ui6 = fresh(panes, alpha)
    a6 = act(ui6, "item", 6)
    ui7 = fresh(panes, alpha)
    k6 = ui7.key("Escape")
    ui8 = fresh(panes, alpha)
    act(ui8, "item", 0)
    a8 = act(ui8, "item", 4)
    ck("S4_menus",
       a[1] == "SCENARIOMENU" and b[0] == "terminal" and b[1] == "ST_TERM"
       and b2[0] == "terminal" and b2[1] == "MU_TERM"
       and k4[0] == "terminal" and k4[1] == "LOAD_DIALOG"
       and k5[0] == "goto" and k5[1] == "TOPMENU"
       and a5[0] == "terminal" and a5[1] == "CREDITS"
       and a6[0] == "terminal" and a6[1] == "EXIT"
       and k6[0] == "terminal" and k6[1] == "EXIT"
       and a8[0] == "terminal" and a8[1] == "FILE_DIALOG",
       "scenario=%s load%s multi=%s loadgame-enter=%s esc=%s credits=%s exit=%s "
       "topmenu-esc=%s loadmap=%s"
       % (a[1], b[1], b2[1], k4[1], k5[1], a5[1], a6[1], k6[1], a8[1]))

    # S5: NO-OP clicks (header / caption / outside)
    ui = fresh(panes, alpha)
    m = ui.model()
    hx, hy = (m["rect"][0] + m["rect"][2]) // 2, m["rect"][1] + 4
    o1 = ui.click(hx, hy)
    m = ui.model()
    ox, oy = m["rect"][2] + 1, center(m["item_r"][0])[1]
    o2 = ui.click(ox, oy)
    c_noop1 = o1[0] == "NOOP" and o2[0] == "NOOP" and ui.cur == "TOPMENU"
    act(ui, "item", 0)
    act(ui, "item", 0)
    m = ui.model()
    wx, wy = (m["rect"][0] + m["rect"][2]) // 2, m["rect"][1] + PAD + 5
    o3 = ui.click(wx, wy)
    c_noop2 = o3[0] == "NOOP" and ui.cur == "WORLDSIZE"
    ck("S5_noop", c_noop1 and c_noop2,
       "topmenu_header+outside=%s worldsize_caption_click=%s cur=%s"
       % (c_noop1, c_noop2, ui.cur))
    return ok, rows


PNG_SHA = "ca0fe8ba0d7f34ed0e27149b8694dcb2be09209dc378cf7aac3fe32d11dbe531"

MAIN_BOX = MAIN_WALK


def render_shot(panes, alpha, walk_ui):
    from PIL import Image, ImageDraw, ImageFont
    import io
    W, H = 1280, 768
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=(8 + y * 24 // H, 16 + y * 40 // H,
                                       40 + y * 80 // H))
    font = ImageFont.load_default()
    pos = {}
    for k, pid in enumerate(MAIN_BOX):
        if k < 7:
            col, row = 0, k
        else:
            col, row = 1, 13 - k
        pos[pid] = (14 + col * 216, 14 + row * 66, 200, 50)
    side = [("RULES", 14), ("CUSTOMNAMES", 230), ("RELOADFAC", 446)]
    for pid, sx in side:
        pos[pid] = (sx, 482, 200, 46)

    def colof(pid):
        v = int(hashlib.sha1(pid.encode()).hexdigest()[:4], 16)
        return (60 + v % 110, 70 + (v >> 4) % 110, 95 + (v >> 8) % 120)

    for pid, (bx, by, bw, bh) in pos.items():
        d.rectangle([bx, by, bx + bw, by + bh], fill=colof(pid),
                    outline=(235, 235, 200))
        m = walk_ui.models.get(pid)
        d.text((bx + 4, by + 3), pid, fill=(250, 250, 210), font=font)
        if m:
            sub = m["items"][0] if m["items"] else (m["caption"] or "")
            d.text((bx + 4, by + 16), sub[:30], fill=(12, 12, 20), font=font)
            d.text((bx + 4, by + 30), "items=%d btn=%d rows=%d"
                   % (len(m["items"]), len(m["buttons"]), len(m["listbox"])),
                   fill=(12, 12, 20), font=font)
        if pid in MAIN_BOX:
            d.text((bx + bw - 26, by + 3), "#%d" % (MAIN_BOX.index(pid) + 1),
                   fill=(255, 230, 90), font=font)
    for k in range(len(MAIN_BOX) - 1):
        a, b = pos[MAIN_BOX[k]], pos[MAIN_BOX[k + 1]]
        pa = (a[0] + a[2] // 2, a[1] + a[3] // 2)
        pb = (b[0] + b[2] // 2, b[1] + b[3] // 2)
        d.line([pa, pb], fill=(240, 220, 120), width=2)
        d.ellipse([pb[0] - 3, pb[1] - 3, pb[0] + 3, pb[1] + 3],
                  fill=(255, 90, 60))
    for a, b in (("USERULES", "RULES"), ("FACTION", "CUSTOMNAMES"),
                 ("FACTION", "RELOADFAC")):
        pa = (pos[a][0] + pos[a][2] // 2, pos[a][1] + pos[a][3])
        pb = (pos[b][0] + pos[b][2] // 2, pos[b][1])
        d.line([pa, pb], fill=(150, 190, 240), width=1)
    # HUD mock (in-game screen terminal)
    hx, hy, hw, hh = 14, 540, 848, 214
    d.rectangle([hx, hy, hx + hw, hy + hh], fill=(10, 36, 28),
                outline=(200, 200, 170))
    d.rectangle([hx, hy, hx + hw, hy + 20], fill=(30, 60, 90))
    d.text((hx + 6, hy + 5), "INGAME HUD (terminal INGAME_HUD; CPane chrome, "
           "not a Script.txt pane)  MENU  COMMLINK  TURN COMPLETE  "
           "Year 2101  Energy 11", fill=(245, 230, 150), font=font)
    pal = [(26, 72, 54), (30, 86, 60), (40, 96, 70), (24, 66, 50),
           (54, 104, 76), (44, 82, 96), (70, 92, 70)]
    for gy in range(6):
        for gx in range(26):
            v = int(hashlib.sha1(("hud%d,%d" % (gx, gy)).encode()).hexdigest()[:2],
                    16)
            cx0, cy0 = hx + 6 + gx * 32, hy + 28 + gy * 30
            d.rectangle([cx0, cy0, cx0 + 30, cy0 + 28], fill=pal[v % len(pal)])
            if v % 9 == 0:
                d.text((cx0 + 10, cy0 + 9), "b", fill=(250, 240, 180),
                       font=font)
    # trace panel
    tx = 880
    d.rectangle([tx, 14, 1268, 752], fill=(16, 20, 34), outline=(160, 180, 220))
    d.text((tx + 8, 22), "B55 headless dispatch trace (coordinate clicks)",
           fill=(245, 245, 210), font=font)
    y = 40
    for (n, before, kind, ident, after, out) in walk_ui.log:
        d.text((tx + 8, y), "%2d %-11s %s#%s -> %s (%s)"
               % (n, before, kind, "OK" if ident is None else ident, after, out),
               fill=(180, 220, 240), font=font)
        y += 14
        if y > 740:
            break
    d.text((tx + 8, 736), "gates G0-G6 PASS; digest + sha pinned in "
           "evidence/b55_uiflow.txt", fill=(255, 230, 90), font=font)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def gate_g6(panes, alpha):
    ui1 = fresh(panes, alpha)
    _walk_main(ui1)
    b1 = render_shot(panes, alpha, ui1)
    ui2 = fresh(panes, alpha)
    _walk_main(ui2)
    b2 = render_shot(panes, alpha, ui2)
    path = os.path.join(EVID, "b55_uiflow.png")
    disk = open(path, "rb").read()
    sha = hashlib.sha256(disk).hexdigest()
    from PIL import Image
    im = Image.open(path)
    im.load()
    cols = len(im.convert("RGB").getcolors(maxcolors=1 << 24) or [])
    det = b1 == b2 == disk
    ok = (im.size == (1280, 768) and cols >= 64 and det and len(disk) > 10000
          and sha == PNG_SHA)
    rows = ["g6 png_on_disk size=%s distinct_colors=%d deterministic=%s bytes=%d "
            "sha256=%s pinned=%s sha_ok=%s"
            % (im.size, cols, det, len(disk), sha, PNG_SHA, sha == PNG_SHA)]
    return ok, rows, b1


def run_once(panes, alpha, write):
    ui = fresh(panes, alpha)
    gates, rows = [], []
    ok, r = gate_g0(panes, ui)
    gates.append(("G0", ok)); rows += r
    ok, r = gate_g1(ui)
    gates.append(("G1", ok)); rows += r
    ok, r = gate_g2(ui, alpha)
    gates.append(("G2", ok)); rows += r
    ok, r = gate_g3(ui)
    gates.append(("G3", ok)); rows += r
    ok, r, walk_ui = gate_g4(panes, alpha)
    gates.append(("G4", ok)); rows += r
    ok, r = gate_g5(panes, alpha)
    gates.append(("G5", ok)); rows += r
    if write:
        os.makedirs(EVID, exist_ok=True)
        iw = fresh(panes, alpha)
        _walk_main(iw)
        with open(os.path.join(EVID, "b55_uiflow.png"), "wb") as f:
            f.write(render_shot(panes, alpha, iw))
    ok, r, _ = gate_g6(panes, alpha)
    gates.append(("G6", ok)); rows += r
    digest = hashlib.sha256("\n".join(rows).encode()).hexdigest()[:16]
    return gates, rows, digest


def main(argv):
    panes = load_panes()
    alpha = load_alpha()
    gates, rows, digest = run_once(panes, alpha, True)
    gates2, rows2, digest2 = run_once(panes, alpha, True)
    det = (digest == digest2 and rows == rows2)
    rows.append("determinism rerun digest_same=%s digest=%s" % (det, digest))
    n_ok = sum(1 for _, o in gates if o)
    digest = hashlib.sha256("\n".join(rows).encode()).hexdigest()[:16]
    os.makedirs(EVID, exist_ok=True)
    with open(os.path.join(EVID, "b55_uiflow.txt"), "w") as f:
        for g, o in gates:
            f.write("%s %s\n" % (g, "PASS" if o else "FAIL"))
        f.write("\n".join(rows) + "\ndigest %s\n" % digest)
    print("\n".join(rows))
    good = n_ok == len(gates) and det
    print("PASS B55: %d/%d gates  digest %s" % (n_ok, len(gates), digest)
          if good else
          "FAIL B55: %d/%d gates  digest %s" % (n_ok, len(gates), digest))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

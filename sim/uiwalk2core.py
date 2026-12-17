#!/usr/bin/env python3
"""B122 core - scripted input walk over the rendered live screens (slice P78).

A B74-style click dispatch layer over the B115 ScreenStack: for the CURRENT
screen the region table is built from the rendered live model's own geometry
(B93 base, B105 report, B110 map); a raw click coordinate is hit-tested to one
named region with a route-derived action code; a routed control advances the
B115 stack (`enter()`), an unrouted control is a recorded no-op and off-screen
or gap clicks are rejected without touching the stack.

No box, /proc, gdb or game-binary load.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from . import basescreencore as BC  # noqa: E402
from . import screenscore as SC  # noqa: E402
from . import uiinput as UI  # noqa: E402

SCREEN_ORDER = ("base", "report", "map")
SCREEN_W, SCREEN_H = 800, 600
NEXT = {"base": "report", "report": "map"}
ROUTES = {"base": {"cancel": "report"}, "report": {"cancel": "map"},
          "map": {}}
REGION_LABELS = {"ok": "OK", "cancel": "Back"}


def sha16_bytes(b):
    return BC.sha16_bytes(b)


def region_name(screen, kind, ident):
    return UI.region_name(screen, kind, ident)


def action_code(screen, kind, ident):
    target = ROUTES.get(screen, {}).get(kind) if kind in ("ok", "cancel") \
        else None
    if target is None:
        return "NONE"
    return "GOTO:%s" % target


def _region(screen, kind, ident, label, rect):
    return {"name": region_name(screen, kind, ident), "label": label,
            "kind": kind, "ident": ident, "rect": tuple(rect),
            "action": action_code(screen, kind, ident)}


def build_regions(screen, model):
    """Leaf click regions built from the rendered model's own geometry."""
    out = []
    if screen in ("base", "report"):
        for m in model.get("menu") or []:
            out.append(_region(screen, "menu", m["text"], m["text"],
                               m["rect"]))
        for t in model.get("tabs") or []:
            out.append(_region(screen, "tab", t["text"], t["text"],
                               t["rect"]))
        for s in model.get("stats") or []:
            out.append(_region(screen, "stat", s["label"],
                               "%s %s" % (s["label"], s["value"]),
                               s["rect"]))
        if screen == "base":
            rows = (model.get("facilities_panel") or {}).get("rows") or []
            for i, r in enumerate(rows):
                out.append(_region(screen, "facility", i, r["name"],
                                   r["rect"]))
        else:
            for i, r in enumerate((model.get("panel") or {}).get("rows")
                                  or []):
                out.append(_region(screen, "panel", i, r["text"], r["rect"]))
        pane = model["pane"]
        for i, r in enumerate(pane.get("text_r") or []):
            out.append(_region(screen, "row", i, pane["rows"][i], r))
        for i, r in enumerate(pane.get("btn_r") or []):
            out.append(_region(screen, "button", pane["buttons"][i],
                               pane["buttons"][i], r))
        out.append(_region(screen, "ok", None, REGION_LABELS["ok"],
                           pane["ok_r"]))
        out.append(_region(screen, "cancel", None, REGION_LABELS["cancel"],
                           pane["cancel_r"]))
    elif screen == "map":
        hud = model["hud"]
        out.append(_region(screen, "hud", "top", "HUD top",
                           (0, 0, SCREEN_W, hud["top_h"])))
        out.append(_region(screen, "pane", None, "Map",
                           model["map_pane_rect"]))
        out.append(_region(screen, "hud", "bottom", "HUD bottom",
                           (0, hud["bottom_y"], SCREEN_W, SCREEN_H)))
    else:
        raise KeyError(screen)
    return out


def region_table_sha(regions):
    rows = sorted("%s|%s|%s" % (r["name"], list(r["rect"]), r["action"])
                  for r in regions)
    return sha16_bytes("\n".join(rows).encode("utf-8"))


def _hit(regions, x, y):
    return [r for r in regions
            if r["rect"][0] <= x < r["rect"][2]
            and r["rect"][1] <= y < r["rect"][3]]


def resolve(regions, x, y):
    """Hit-test point (x,y) against the current screen's region table."""
    if not (0 <= x < SCREEN_W and 0 <= y < SCREEN_H):
        return {"status": "REJECT", "reason": "OFF_PANE"}
    hits = _hit(regions, x, y)
    if len(hits) > 1:
        return {"status": "AMBIGUOUS", "hits": [h["name"] for h in hits]}
    if not hits:
        return {"status": "REJECT", "reason": "GAP"}
    r = hits[0]
    return {"status": "OK", "region": r["name"], "label": r["label"],
            "kind": r["kind"], "ident": r["ident"], "rect": list(r["rect"]),
            "action": r["action"]}


def region_of(model, screen, kind, ident=None):
    for r in build_regions(screen, model):
        if r["kind"] == kind and r["ident"] == ident:
            return r
    return None


def center(rect):
    return ((rect[0] + rect[2]) // 2, (rect[1] + rect[3]) // 2)


class Dispatcher:
    """B74-style click dispatch driving a B115 ScreenStack."""

    def __init__(self, stack):
        self.stack = stack
        self.log = []

    def regions(self, screen=None):
        s = self.stack.current() if screen is None else screen
        self.stack.ensure_screen(s)
        return build_regions(s, self.stack.models[s])

    def state(self):
        return {"stack": list(self.stack.stack),
                "history": list(self.stack.history)}

    def dispatch(self, x, y):
        screen = self.stack.current()
        regs = self.regions(screen)
        res = resolve(regs, x, y)
        before = self.state()
        ev = {"screen": screen, "x": x, "y": y, "status": res["status"],
              "reason": res.get("reason"), "region": res.get("region", ""),
              "label": res.get("label", ""), "kind": res.get("kind"),
              "ident": res.get("ident"), "rect": res.get("rect"),
              "action": res.get("action", "NONE"), "out": "", "target": None,
              "ok": False}
        if res["status"] == "OK":
            act = res["action"]
            if act.startswith("GOTO:"):
                target = act[5:]
                if NEXT.get(screen) == target:
                    moved = self.stack.enter()
                    ev["out"] = "goto"
                    ev["target"] = target
                    ev["ok"] = bool(moved and self.stack.current() == target)
                else:
                    ev["out"] = "ROUTE_MISS"
                    ev["target"] = target
            else:
                ev["out"] = "noop"
                ev["ok"] = False
        ev["stack_before"] = before
        ev["stack_after"] = self.state()
        self.log.append(ev)
        return ev


def _snap(stack, step, op, ev):
    cur = stack.current()
    stack.ensure_screen(cur)
    f = stack.frames[cur]
    png = stack.pngs[cur]
    return {"step": step, "op": op, "screen": cur,
            "stack": list(stack.stack), "depth": len(stack.stack),
            "event": ev, "frame": dict(f),
            "frame_digest": SC.frame_digest(f),
            "model_digest": f["model_digest"],
            "png_sha16": sha16_bytes(png), "png": png}


def scripted_walk(stack):
    """Click path: base screen -> Back -> city report -> Back -> map.

    Each click is at the centre of the current screen's rendered `cancel`
    (Back) region; the dispatch advances the B115 ScreenStack along its
    canonical order.  Returns (records, dispatcher): one record per screen
    step (0,1,2) carrying the stack and frame digest at that step.
    """
    disp = Dispatcher(stack)
    recs = [_snap(stack, 0, "start", None)]
    for step in (1, 2):
        cur = stack.current()
        reg = region_of(stack.models[cur], cur, "cancel")
        if reg is None:
            break
        x, y = center(reg["rect"])
        ev = disp.dispatch(x, y)
        recs.append(_snap(stack, step, "click", ev))
    return recs, disp


def build_strip(recs):
    return SC.make_strip([r["png"] for r in recs])


def build_artifact(recs, strip_png):
    path = [{"step": r["step"], "screen": r["screen"],
             "region": (r["event"] or {}).get("region", ""),
             "action": (r["event"] or {}).get("action", ""),
             "stack": list(r["stack"]), "depth": r["depth"],
             "frame_digest": r["frame_digest"],
             "model_digest": r["model_digest"],
             "png_sha16": r["png_sha16"]} for r in recs]
    art = {"schema": "smac-uiwalk2/1", "screen": [SCREEN_W, SCREEN_H],
           "path": path, "strip_sha16": sha16_bytes(strip_png),
           "strip_len": len(strip_png)}
    blob = json.dumps(art, sort_keys=True, separators=(",", ":"))
    return art, blob, sha16_bytes(blob.encode("utf-8"))


def text_lines(recs, art):
    out = ["UI WALK2 path=%s steps=%d"
           % (">".join(r["screen"] for r in recs), len(recs))]
    for r in recs:
        ev = r["event"]
        if ev is None:
            out.append("STEP %d op=%-5s screen=%-6s stack=%s depth=%d "
                       "frame=%s model=%s png=%s"
                       % (r["step"], r["op"], r["screen"],
                          ">".join(r["stack"]), r["depth"], r["frame_digest"],
                          r["model_digest"], r["png_sha16"]))
        else:
            out.append("STEP %d op=%-5s screen=%-6s stack=%s depth=%d "
                       "click=%s@%d,%d region=%s action=%s out=%s "
                       "frame=%s model=%s png=%s"
                       % (r["step"], r["op"], r["screen"],
                          ">".join(r["stack"]), r["depth"], ev["status"],
                          ev["x"], ev["y"], ev["region"], ev["action"],
                          ev["out"], r["frame_digest"], r["model_digest"],
                          r["png_sha16"]))
    for p in art["path"]:
        out.append("PATH %d screen=%-6s stack=%s depth=%d region=%s "
                   "action=%s frame=%s"
                   % (p["step"], p["screen"], ">".join(p["stack"]),
                      p["depth"], p["region"], p["action"],
                      p["frame_digest"]))
    out.append("STRIP %dx%d sha16=%s len=%d"
               % (SCREEN_W * len(recs), SCREEN_H, art["strip_sha16"],
                  art["strip_len"]))
    return out

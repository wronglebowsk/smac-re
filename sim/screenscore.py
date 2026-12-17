#!/usr/bin/env python3
"""B115 core - deterministic multi-screen render walk over ONE shared live sim
state (slice P72): base screen (B93) -> city report (B105) -> main map (B110)
with a screen-stack state machine (enter/back), per-screen frame digests and a
PNG strip.  No box, /proc, gdb or game-binary load.
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from . import basescreen as BS  # noqa: E402
from . import basescreencore as BC  # noqa: E402
from . import mapscreen as MS  # noqa: E402
from . import mapscreencore as MC  # noqa: E402
from . import reportscreen as RS  # noqa: E402
from . import reportscreencore as RC  # noqa: E402

SCREEN_ORDER = ("base", "report", "map")
SCREEN_W, SCREEN_H = 800, 600
CALLS = 0
RENDERERS = {"base": BS.render_png, "report": RS.render_png,
             "map": MS.render_png}


def sha16_file(path):
    return BC.sha16_file(path)


def sha16_bytes(b):
    return BC.sha16_bytes(b)


def live_state():
    """ONE live sim World build (counted; the stack uses exactly one call)."""
    global CALLS
    CALLS += 1
    return BC.live_state()


def make_model(name, world, alpha, panes):
    if name == "base":
        m, _ = BC.build_model(world, alpha, panes)
    elif name == "report":
        m, _ = RC.build_model(world, alpha, panes)
    elif name == "map":
        m, _ = MC.build_model(world, alpha, panes)
    else:
        raise KeyError(name)
    return m


def build_models(world, alpha, panes):
    return {name: make_model(name, world, alpha, panes)
            for name in SCREEN_ORDER}


def render_screen(name, model):
    return RENDERERS[name](model)


def digest_of(model):
    blob = json.dumps(model, sort_keys=True, separators=(",", ":"))
    return sha16_bytes(blob.encode("utf-8")), blob


def make_frame(name, model, png):
    md, _blob = digest_of(model)
    return {"screen": name, "model_digest": md,
            "png_sha16": sha16_bytes(png), "png_len": len(png)}


def frame_digest(frame):
    blob = json.dumps(frame, sort_keys=True, separators=(",", ":"))
    return sha16_bytes(blob.encode("utf-8"))


def make_strip(pngs):
    from PIL import Image
    ims = [Image.open(io.BytesIO(p)).convert("RGB") for p in pngs]
    strip = Image.new("RGB", (SCREEN_W * len(ims), SCREEN_H))
    for i, im in enumerate(ims):
        strip.paste(im, (i * SCREEN_W, 0))
    buf = io.BytesIO()
    strip.save(buf, format="PNG")
    return buf.getvalue(), strip


def build_strip(stack):
    return make_strip([stack.pngs[n] for n in SCREEN_ORDER])


def build_artifact(frames, strip_png):
    frames = {n: dict(frames[n]) for n in SCREEN_ORDER}
    payload = json.dumps({"frames": frames,
                          "strip_sha16": sha16_bytes(strip_png)},
                         sort_keys=True, separators=(",", ":"))
    art = {"schema": "smac-screenwalk/1", "screen": [SCREEN_W, SCREEN_H],
           "order": list(SCREEN_ORDER), "frames": frames,
           "walk_digest": sha16_bytes(payload.encode("utf-8")),
           "strip_sha16": sha16_bytes(strip_png), "strip_len": len(strip_png)}
    blob = json.dumps(art, sort_keys=True, separators=(",", ":"))
    return art, blob, sha16_bytes(blob.encode("utf-8"))


class ScreenStack:
    """Screen-stack state machine over one shared live World.

    Screens are modelled and rendered lazily when first entered from the stack
    (init renders the start screen); revisits reuse the cached frame.
    """

    def __init__(self, world, alpha=None, panes=None):
        self.world = world
        self.alpha = alpha or BC.load_alpha()
        self.panes = panes or BC.load_panes()
        self.models = {}
        self.pngs = {}
        self.frames = {}
        self.stack = [SCREEN_ORDER[0]]
        self.history = []
        self.ensure_screen(self.stack[-1])

    def ensure_screen(self, name):
        if name not in self.frames:
            model = make_model(name, self.world, self.alpha, self.panes)
            png, _img = render_screen(name, model)
            self.models[name] = model
            self.pngs[name] = png
            self.frames[name] = make_frame(name, model, png)
        return self.frames[name]

    def current(self):
        return self.stack[-1]

    def current_frame(self):
        return self.ensure_screen(self.current())

    def enter(self):
        name = self.current()
        idx = list(SCREEN_ORDER).index(name)
        if idx + 1 >= len(SCREEN_ORDER):
            self.history.append(("enter-refused", name, len(self.stack), False))
            return False
        self.stack.append(SCREEN_ORDER[idx + 1])
        self.ensure_screen(self.current())
        self.history.append(("enter", self.current(), len(self.stack), True))
        return True

    def back(self):
        if len(self.stack) <= 1:
            self.history.append(("back-refused", self.current(), len(self.stack),
                                 False))
            return False
        self.stack.pop()
        self.ensure_screen(self.current())
        self.history.append(("back", self.current(), len(self.stack), True))
        return True


def walk(stack):
    """Canonical walk: base -(enter)-> report -(enter)-> map -(back)-> report
    -(back)-> base -(back refused).  Records frame digests at each step."""
    out = []
    while True:
        f = stack.current_frame()
        out.append({"op": "start", "screen": stack.current(),
                    "depth": len(stack.stack), "ok": True,
                    "frame": dict(f), "frame_digest": frame_digest(f),
                    "png_sha16": sha16_bytes(stack.pngs[stack.current()]),
                    "png": stack.pngs[stack.current()]})
        break
    for op in ("enter", "enter", "enter", "back", "back", "back"):
        if op == "enter":
            ok = stack.enter()
        else:
            ok = stack.back()
        f = stack.current_frame()
        out.append({"op": op, "screen": stack.current(),
                    "depth": len(stack.stack), "ok": ok, "frame": dict(f),
                    "frame_digest": frame_digest(f),
                    "png_sha16": sha16_bytes(stack.pngs[stack.current()]),
                    "png": stack.pngs[stack.current()],
                    "history": stack.history[-1]})
    return out


def text_lines(records, art):
    out = ["SCREEN WALK order=%s frames=%d"
           % (">".join(art["order"]), len(art["frames"]))]
    for r in records:
        out.append("STEP %-6s screen=%-6s depth=%d ok=%s frame=%s model=%s png=%s"
                   % (r["op"], r["screen"], r["depth"], r["ok"],
                      r["frame_digest"], r["frame"]["model_digest"],
                      r["png_sha16"]))
    for n in SCREEN_ORDER:
        f = art["frames"][n]
        out.append("FRAME %-6s model=%s png=%s len=%d"
                   % (n, f["model_digest"], f["png_sha16"], f["png_len"]))
    out.append("WALK DIGEST %s" % art["walk_digest"])
    out.append("STRIP %dx%d sha16=%s len=%d"
               % (SCREEN_W * len(SCREEN_ORDER), SCREEN_H,
                  art["strip_sha16"], art["strip_len"]))
    return out

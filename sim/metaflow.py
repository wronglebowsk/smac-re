#!/usr/bin/env python3
"""B87 - meta-dialog flow: the original's turn-advance interruptions as a state machine (slice P45).

    python3 -u -m sim.metaflow

Models scripts/smac_play.py's turn-advance handlers: the screen classifier
`classify()` returns a kind -> the driver's route for that kind (confirm-after-
press dialogs, message-bar OK clicks, unknown panes).  A scripted 5-turn session
feeds kind frames to the machine and asserts the right action each time and the
year advancing 2101..2106; an unknown pane (a classify `unknown` frame with a
modal bar present / chrome absent, or any unrouted kind) is REJECTED, never
pressed blindly.  Tier B (runnable accept + discriminating assertions); named
mutants per gate in scripts/b87_mutate.py.

NO box, NO /proc, NO gdb, NO game-binary load.
"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAY = os.path.join(ROOT, "scripts", "smac_play.py")
EVID = os.path.join(ROOT, "evidence")
EVID_PATH = os.path.join(EVID, "b87_metaflow.txt")
TRANS_PATH = os.path.join(EVID, "b87_metaflow_transcript.txt")

SCREEN_W, SCREEN_H = 800, 600
TURN_BTN = (650, 410)            # smac_play.py:33
HUD_BLIND_S = 25.0               # smac_play.py:1998
YES_Y = 196                      # smac_play.py find_yes_row default

# classify() kind -> (handler name, declared route table)
ROUTES = {
    "hud": ("hud_press", "our-phase press TURN COMPLETE; ai phase waits"),
    "confirm": ("answer_confirm", "select Yes row then OK bar (400, y+26)"),
    "dialog": ("dialog_return", "Return (default button = OK)"),
    "base": ("base_escape", "Escape"),
    "movie": ("movie_route", "Return (no bar) / click bottom close bar"),
    "unknown": ("unknown_route", "clean-HUD our-phase blind TURN BTN only; else reject"),
    "comm": ("answer_communication", "click midpoint of OK bar row y~347"),
    "help": ("answer_help_page", "click EXIT bar (525,344); Escape fallback"),
    "dest-chooser": ("answer_dest_chooser", "ok bar y~162 (fourth centre)"),
    "name-pane": ("name_pane_return", "Return accepts generated base name"),
    "artwork-close": ("close_bar", "click red CLOSE bar bottom-right"),
    "quit-prompt": ("quit_escape", "Escape = Oops no wait; NEVER OK"),
    "title": ("title_stop", "driver stops, never clicks"),
    "loaded-game": ("answer_loaded_game", "click LOAD OK bar (fallback 290,391)"),
    "cdrom": ("cdrom_return", "Return"),
}
PANE_ROUTES = {
    "vote": ("handle_pane_vote", "click leftmost YEA bar of the >=3-bar row y~498"),
    "council": ("handle_pane_council", "answer_council_dialog: option row + OK bar"),
    "hive": ("handle_pane_hive", "Escape closes, Return advances"),
}
# the kinds the scripted 5-turn session must exercise; the rest are non-turn panes
SESSION_KINDS = {"hud", "confirm", "dialog", "base", "movie", "unknown", "comm",
                 "help", "dest-chooser", "name-pane", "artwork-close", "quit-prompt"}
NON_TURN_KINDS = {"title", "loaded-game", "cdrom"}


def act(kind, target=None, note="", **extra):
    d = {"kind": kind, "note": note}
    if target is not None:
        d["target"] = target
    d.update(extra)
    return d


class MetaFlow:
    """The turn-advance interruption router.  state: HUD_OUR, WAIT_CONFIRM,
    AI_PHASE, ADVANCED, STOP, REJECTED."""

    def __init__(self):
        self.state = "HUD_OUR"
        self.turn = 1
        self.year = 2101
        self.pressed = False
        self.log = []

    def _reject(self, why):
        self.state = "REJECTED"
        return act("reject", None, why)

    def _do_pane(self, pane, f):
        if pane not in PANE_ROUTES:
            return self._reject("unrouted pane %r" % pane)
        if pane == "vote":
            return act("click", (310, 495), "vote row: click leftmost YEA")
        if pane == "council":
            return act("click", (393, 495), "council: OK bar")
        if pane == "hive":
            return act("keys", ["Escape", "Return"], "hive bribe: Escape then Return")
        return self._reject("unrouted pane %r" % pane)

    def step(self, frame):
        kind = frame.get("kind")
        phase = frame.get("phase", "our")
        pane = frame.get("pane")
        if frame.get("flipped") and self.state not in ("REJECTED", "STOP"):
            self.year += 1
            self.turn += 1
            self.pressed = False
            self.state = "HUD_OUR"
            r = act("wait", None, "year flipped -> next turn", flipped=True)
        else:
            r = self._route(kind, phase, pane, frame)
        row = {"turn": self.turn, "year": self.year, "kind": kind, "phase": phase,
               "pane": pane, "action": r["kind"], "target": r.get("target"),
               "note": r["note"], "state": self.state}
        if r.get("select") is not None:
            row["select"] = r["select"]
        if r.get("flipped"):
            row["flipped"] = True
        self.log.append(row)
        return r

    def _route(self, kind, phase, pane, f):
        if pane is not None:
            return self._do_pane(pane, f)
        if kind not in ROUTES:
            return self._reject("unrouted kind %r" % kind)
        if phase == "ai":
            self.state = "AI_PHASE"
            # driver ai_phase gate: never press TURN COMPLETE in the AI round
            if kind in ("dialog", "unknown"):
                return act("key", "Return", "ai-phase %s: Return, no press" % kind)
            if kind == "base":
                return act("key", "Escape", "ai-phase base: Escape, no press")
            if kind == "hud":
                return act("wait", None, "ai-phase hud: wait for our phase, no press")
            return self._reject("ai-phase %r has no route" % kind)
        if phase != "our":
            return self._reject("unknown phase %r" % phase)
        if kind == "title":
            self.state = "STOP"
            return act("stop", None, "title screen: driver stops, never clicks")
        if kind == "unknown":
            if f.get("modal_bars") or not f.get("hud_chrome"):
                return self._reject("unknown pane with modal bars / chrome absent: rejected")
            if self.pressed:
                return act("wait", None, "already pressed; waiting for year")
            self.pressed = True
            self.state = "WAIT_CONFIRM"
            return act("press", TURN_BTN, "unknown clean HUD our-phase: blind TURN BTN click")
        if kind == "hud":
            if self.pressed:
                return act("wait", None, "already pressed; let the wait decide")
            self.pressed = True
            self.state = "WAIT_CONFIRM"
            return act("press", TURN_BTN, "our-phase hud: click TURN COMPLETE -> WAIT_CONFIRM")
        if kind == "confirm":
            y = int(f.get("yes_y", YES_Y))
            self.pressed = True
            self.state = "WAIT_CONFIRM"
            return act("click", (400, y + 26), "confirm: Yes row then OK bar",
                       select=(400, y))
        if kind == "dialog":
            return act("key", "Return", "dialog: Return (default OK)")
        if kind == "base":
            return act("key", "Escape", "base screen: Escape")
        if kind == "movie":
            bars = [b for b in (f.get("bars") or []) if b[1] >= 560]
            if bars:
                b = max(bars, key=lambda c: c[2])
                return act("click", (b[0], b[1]), "movie: click bottom close bar")
            return act("key", "Return", "movie: Return")
        if kind == "comm":
            return act("click", (400, 347), "comm: click midpoint of OK bar row y~347")
        if kind == "help":
            return act("click", (525, 344), "help: click EXIT bar")
        if kind == "dest-chooser":
            return act("click", (497, 162), "dest-chooser: OK bar y~162")
        if kind == "name-pane":
            return act("key", "Return", "name-pane: Return accepts generated name")
        if kind == "artwork-close":
            return act("click", (690, 577), "artwork-close: click red CLOSE bar")
        if kind == "quit-prompt":
            return act("key", "Escape", "quit-prompt: Escape = Oops no wait; never OK")
        if kind == "loaded-game":
            return act("click", (290, 391), "loaded-game: click LOAD OK bar")
        if kind == "cdrom":
            return act("key", "Return", "cdrom nag: Return")
        return self._reject("no route for %r" % kind)


def F(kind, **kw):
    d = {"kind": kind, "phase": "our"}
    d.update(kw)
    return d


SCRIPT = [
    [F("hud"), F("confirm", yes_y=YES_Y), F("hud", flipped=True)],
    [F("hud"), F("comm"), F("dialog"), F("confirm", yes_y=YES_Y),
     F("hud", flipped=True)],
    [F("hud"), F("movie"), F("quit-prompt"), F("help"), F("hud", flipped=True)],
    [F("hud"), F("base"), F("dest-chooser"), F("artwork-close"),
     F("hud", flipped=True)],
    [F("hud", phase="ai"), F("dialog", phase="ai"),
     F("unknown", phase="ai", modal_bars=True), F("name-pane"),
     F("unknown", hud_chrome=True, modal_bars=False), F("confirm", yes_y=YES_Y),
     F("hud", flipped=True)],
]
BAD_FRAME = F("unknown", modal_bars=True, hud_chrome=True)


def run_session(script, inject=None):
    """Drive the machine over a frame script.  Returns the transcript (every
    frame -> action row), turns advanced, final year/state, and the rejected row
    if an unknown pane was hit."""
    m = MetaFlow()
    transcript = []
    for ti, frames in enumerate(script):
        for fi, fr in enumerate(frames):
            if inject == (ti, fi):
                fr = dict(BAD_FRAME)
            r = m.step(fr)
            transcript.append(m.log[-1])
            if r["kind"] in ("reject", "stop"):
                return {"turns": ti, "year": m.year, "state": m.state,
                        "transcript": transcript,
                        "rejected": m.log[-1] if r["kind"] == "reject" else None,
                        "stopped": m.log[-1] if r["kind"] == "stop" else None,
                        "presses": sum(1 for x in transcript if x["action"] == "press")}
    return {"turns": m.turn - 1, "year": m.year, "state": m.state,
            "transcript": transcript, "rejected": None, "stopped": None,
            "presses": sum(1 for x in transcript if x["action"] == "press")}


def trans_text(transcript):
    return "\n".join(json.dumps(r, sort_keys=True) for r in transcript)


def sha16(s):
    return hashlib.sha256(s.encode()).hexdigest()[:16]


def source_kinds():
    src = open(PLAY, encoding="utf-8", errors="replace").read()
    i = src.index("def classify(")
    j = src.find("\ndef ", i + 10)
    body = src[i:j]
    return set(re.findall(r'return "([a-z-]+)"', body)), src


def _trace_hist():
    import glob
    hist = {}
    for p in sorted(glob.glob(os.path.join(EVID, "trace_*.jsonl"))):
        for line in open(p, encoding="utf-8", errors="replace"):
            try:
                r = json.loads(line)
            except Exception:
                continue
            h = r.get("handled")
            if isinstance(h, list):
                for x in h:
                    k = str(x).split("@")[0].split(":")[0]
                    hist[k] = hist.get(k, 0) + 1
    return hist


def gate_g0():
    kinds, src = source_kinds()
    h = {v[0] for v in ROUTES.values()}
    anchor = (re.search(r"^TURN_BTN = \(650, 410\)", src, re.M) is not None
              and re.search(r"^HUD_BLIND_S = 25\.0", src, re.M) is not None
              and "click((400, y + 26))" in src
              and re.search(r"def find_yes_row.*?return 196", src, re.S) is not None
              and "(290, 391)" in src
              and all(("def %s(" % n) in src for n in
                      ("answer_confirm", "answer_communication", "answer_help_page",
                       "answer_dest_chooser", "answer_loaded_game", "close_bar",
                       "handle_pane")))
    tr = os.path.join(EVID, "trace_20261020_160616.jsonl")
    rows = [json.loads(l) for l in open(tr, encoding="utf-8")][:3]
    t03 = all(r.get("handled") == ["hud", "confirm-after-press"] for r in rows)
    hist = _trace_hist()
    need = {"hud", "confirm-after-press", "unknown", "dialog", "base", "movie",
            "close-bar", "artwork-close", "comm", "help", "quit-prompt", "hive-bribe"}
    hist_ok = need.issubset(hist) and len(hist) >= 12
    ok = (kinds == set(ROUTES) and anchor and t03 and hist_ok
          and ROUTES["title"][0] == "title_stop" and ROUTES["quit-prompt"][0] == "quit_escape")
    row = ("g0 classify_kinds=%d routes=%d set_equal=%s anchors=%s trace_t0-2_confirm=%s "
           "hist_kinds=%d hist_need=%s handlers=%d ok=%s"
           % (len(kinds), len(ROUTES), kinds == set(ROUTES), anchor, t03,
              len(hist), need.issubset(hist), len(h), ok))
    return ok, row


def gate_g1():
    chk = []

    def C(name, frame, akind, target, state=None, select=None):
        m = MetaFlow()
        r = m.step(frame)
        ok = (r["kind"] == akind and r.get("target") == target
              and (state is None or m.state == state))
        if select is not None:
            ok = ok and r.get("select") == select
        if akind in ("press", "click"):
            t = r.get("target")
            ok = ok and isinstance(t, tuple) and 0 <= t[0] < SCREEN_W and 0 <= t[1] < SCREEN_H
        if akind == "key":
            ok = ok and r.get("target") in ("Return", "Escape")
        chk.append((name, ok))

    C("hud_our", F("hud"), "press", (650, 410), "WAIT_CONFIRM")
    C("hud_ai", F("hud", phase="ai"), "wait", None, "AI_PHASE")
    C("confirm", F("confirm", yes_y=196), "click", (400, 222), "WAIT_CONFIRM",
      select=(400, 196))
    C("dialog", F("dialog"), "key", "Return")
    C("base", F("base"), "key", "Escape")
    C("movie_nobar", F("movie"), "key", "Return")
    C("movie_bar", F("movie", bars=[(400, 587, 60)]), "click", (400, 587))
    C("unknown_clean", F("unknown", hud_chrome=True, modal_bars=False), "press",
      (650, 410), "WAIT_CONFIRM")
    C("comm", F("comm"), "click", (400, 347))
    C("help", F("help"), "click", (525, 344))
    C("dest", F("dest-chooser"), "click", (497, 162))
    C("name", F("name-pane"), "key", "Return")
    C("artwork", F("artwork-close"), "click", (690, 577))
    C("quit", F("quit-prompt"), "key", "Escape")
    C("title", F("title"), "stop", None, "STOP")
    C("loaded", F("loaded-game"), "click", (290, 391))
    C("cdrom", F("cdrom"), "key", "Return")
    C("ai_dialog", F("dialog", phase="ai"), "key", "Return", "AI_PHASE")
    C("ai_base", F("base", phase="ai"), "key", "Escape", "AI_PHASE")
    C("ai_unknown", F("unknown", phase="ai", modal_bars=True), "key", "Return", "AI_PHASE")
    C("vote", F("hud", pane="vote"), "click", (310, 495))
    C("council", F("hud", pane="council"), "click", (393, 495))
    C("hive", F("hud", pane="hive"), "keys", ["Escape", "Return"])
    m = MetaFlow()
    rq = m.step(F("quit-prompt"))
    no_ok = "click" not in rq["kind"] and "OK" not in str(rq.get("target"))
    bad = [n for n, o in chk if not o]
    ok = not bad and no_ok and len(chk) == 23
    row = ("g1 routes_checked=%d bad=%r quit_prompt_no_ok=%s ok=%s"
           % (len(chk), bad, no_ok, ok))
    return ok, row


def gate_g2():
    m = MetaFlow()
    r = m.step(F("unknown", modal_bars=True, hud_chrome=True))
    rej_bars = r["kind"] == "reject" and r.get("target") is None and m.state == "REJECTED"
    m2 = MetaFlow()
    r2 = m2.step(F("unknown", hud_chrome=False))
    rej_chrome = r2["kind"] == "reject" and m2.state == "REJECTED"
    m3 = MetaFlow()
    r3 = m3.step(F("bogus"))
    rej_kind = r3["kind"] == "reject" and m3.state == "REJECTED"
    sess = run_session(SCRIPT, inject=(2, 1))
    inj_ok = (sess["rejected"] is not None and sess["turns"] == 2
              and sess["year"] == 2103 and sess["state"] == "REJECTED"
              and sess["rejected"]["turn"] == 3
              and sess["rejected"]["kind"] == "unknown")
    ok = rej_bars and rej_chrome and rej_kind and inj_ok
    row = ("g2 rej_modal_bars=%s rej_no_chrome=%s rej_unrouted_kind=%s "
           "inject_turn3=%s turns=%d year=%d state=%s ok=%s"
           % (rej_bars, rej_chrome, rej_kind, inj_ok, sess["turns"], sess["year"],
              sess["state"], ok))
    return ok, row


def sig(r):
    t = r.get("target")
    if isinstance(t, (list, tuple)):
        t = ",".join(str(x) for x in t)
    out = "%s:%s" % (r["action"], "-" if t is None else t)
    sel = r.get("select")
    if sel:
        out += "+sel:%d,%d" % tuple(sel)
    return out


EXPECT_SIG = [
    ["press:650,410", "click:400,222+sel:400,196", "wait:-"],
    ["press:650,410", "click:400,347", "key:Return", "click:400,222+sel:400,196", "wait:-"],
    ["press:650,410", "key:Return", "key:Escape", "click:525,344", "wait:-"],
    ["press:650,410", "key:Escape", "click:497,162", "click:690,577", "wait:-"],
    ["wait:-", "key:Return", "key:Return", "key:Return", "press:650,410",
     "click:400,222+sel:400,196", "wait:-"],
]


def gate_g3(sess):
    tr = sess["transcript"]
    per = []
    cur = []
    for r in tr:
        cur.append(sig(r))
        if r.get("flipped"):
            per.append(cur)
            cur = []
    sig_ok = per == EXPECT_SIG
    clicks_in = all(0 <= r["target"][0] < SCREEN_W and 0 <= r["target"][1] < SCREEN_H
                    for r in tr if r["action"] in ("press", "click"))
    ai_no_press = all(r["action"] != "press" for r in tr if r["phase"] == "ai")
    ai_n = sum(1 for r in tr if r["phase"] == "ai")
    flip_years = [r["year"] for r in tr if r.get("flipped")]
    conf22 = all(r["target"] == (400, 222) for r in tr
                 if r["kind"] == "confirm" and r["action"] == "click")
    confsel = all(r.get("select") == (400, 196) for r in tr
                  if r["kind"] == "confirm" and r["action"] == "click")
    n_conf = sum(1 for r in tr if r["kind"] == "confirm")
    one_press = sess["presses"] == 5
    ok = (sess["turns"] == 5 and sess["year"] == 2106 and sig_ok and clicks_in
          and ai_no_press and flip_years == [2102, 2103, 2104, 2105, 2106]
          and conf22 and confsel and n_conf == 3 and one_press
          and sess["rejected"] is None)
    row = ("g3 turns=%d year=%d sig_ok=%s clicks_in=%s ai_frames=%d ai_no_press=%s "
           "flip_years=%r confirm@400,222=%s sel@400,196=%s presses=%d ok=%s"
           % (sess["turns"], sess["year"], sig_ok, clicks_in, ai_n, ai_no_press,
              flip_years, conf22, confsel, sess["presses"], ok))
    return ok, row


def gate_g4(sess):
    kinds = {r["kind"] for r in sess["transcript"]}
    ok = (kinds == SESSION_KINDS
          and set(ROUTES) == (SESSION_KINDS | NON_TURN_KINDS)
          and len(PANE_ROUTES) == 3)
    row = ("g4 session_kinds=%d expected=%d equal=%s routes=%d split=%s panes=%d ok=%s"
           % (len(kinds), len(SESSION_KINDS), kinds == SESSION_KINDS, len(ROUTES),
              set(ROUTES) == (SESSION_KINDS | NON_TURN_KINDS), len(PANE_ROUTES), ok))
    return ok, row


TRANSCRIPT_PIN = "04caca13fdfbe27c"


def gate_g5(s1, s2):
    t1, t2 = trans_text(s1["transcript"]), trans_text(s2["transcript"])
    d1, d2 = sha16(t1), sha16(t2)
    m = MetaFlow()
    m.pressed = True
    rc = m.step(F("hud"))
    ctl = rc["kind"] == "wait" and rc.get("target") is None
    ok = d1 == d2 and t1 == t2 and d1 == TRANSCRIPT_PIN and ctl
    row = ("g5 digest1=%s digest2=%s x2=%s pin=%s pressed_ctl_no_reclick=%s ok=%s"
           % (d1, d2, d1 == d2, d1 == TRANSCRIPT_PIN, ctl, ok))
    return ok, row, d1


def evaluate():
    gates, rows = [], []
    s1 = run_session(SCRIPT)
    s2 = run_session(SCRIPT)
    for name, fn in (("G0", gate_g0), ("G1", gate_g1), ("G2", gate_g2)):
        try:
            ok, row = fn()
        except Exception as e:  # a mutant may break a lookup: red, not a crash
            ok, row = False, "%s EXC %r" % (name.lower(), e)
        gates.append((name, ok))
        rows.append(row)
    try:
        ok, row = gate_g3(s1)
    except Exception as e:
        ok, row = False, "g3 EXC %r" % e
    gates.append(("G3", ok))
    rows.append(row)
    try:
        ok, row = gate_g4(s1)
    except Exception as e:
        ok, row = False, "g4 EXC %r" % e
    gates.append(("G4", ok))
    rows.append(row)
    try:
        ok, row, digest = gate_g5(s1, s2)
    except Exception as e:
        ok, row, digest = False, "g5 EXC %r" % e, "0" * 16
    gates.append(("G5", ok))
    rows.append(row)
    return gates, rows, digest, trans_text(s1["transcript"])


def main(argv=None):
    gates, rows, digest, ttext = evaluate()
    os.makedirs(EVID, exist_ok=True)
    with open(TRANS_PATH, "w") as f:
        f.write(ttext + "\n")
    with open(EVID_PATH, "w") as f:
        for g, o in gates:
            f.write("%s %s\n" % (g, "PASS" if o else "FAIL"))
        f.write("\n".join(rows) + "\ndigest %s\n" % digest)
    print("\n".join(rows))
    n_ok = sum(1 for _, o in gates if o)
    good = n_ok == len(gates)
    print(("PASS B87: %d/%d gates  digest %s" if good else
           "FAIL B87: %d/%d gates  digest %s") % (n_ok, len(gates), digest))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())

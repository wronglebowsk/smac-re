#!/usr/bin/env python3
"""B122 - scripted input walk over the rendered screens (slice P78).

    python3 -u -m sim.uiwalk2
prints `PASS B122: <n>/<n> gates  digest <hex16>` and writes
evidence/b122_uiwalk2.txt + evidence/b122_strip.png.

Drives the B115 ScreenStack with B74-style click events resolved by
hit-testing the rendered live screen geometry: base screen -> Back ->
city report -> Back -> map, asserting the stack and frame digest per step.
No box, /proc, gdb or game-binary load.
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
from sim import screenscore as SC  # noqa: E402
from sim import uiwalk2core as UW  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
EVID_TXT = os.path.join(EVID, "b122_uiwalk2.txt")
EVID_PNG = os.path.join(EVID, "b122_strip.png")
B115_PNG = os.path.join(EVID, "b115_strip.png")

PINS = {"script": "3bd5acf76a8bbfe8", "alpha": "bac04f33eb692085",
        "fixture": "f9d1a85e04ee71bc", "icons": "e1e7e213717bb350",
        "sav": "74d0f44ab9b9290b"}
MODEL_PINS = {"base": "4057d1dc377af633", "report": "7833abaa032e0863",
              "map": "e9809e13361fa58f"}
PNG_PINS = {"base": "876aab3935fa5453", "report": "9d6048fdec54048f",
            "map": "d8817ae009439c37"}
FRAME_PINS = {"base": "fa069aac01a92f57", "report": "54c9e8986fdc7556",
              "map": "ae6fa2ce5f2f8f78"}
STRIP_PIN = "c01ebe0470e0bbc7"
STRIP_LEN = 76047
ART_PIN = "34440123d7078470"
REGION_COUNTS = {"base": 20, "report": 22, "map": 3}
REGION_SHA = {"base": "32ae8996c183917f", "report": "a9a548c0a6ad90c6",
              "map": "c0a7afb9b3fcfc0a"}
B74_PATH_LEN = 26
SWEEP_STEP = 8
CANON = ["base", "report", "map"]
STACKS = [["base"], ["base", "report"], ["base", "report", "map"]]
DEPTHS = [1, 2, 3]


def gate_g0(alpha, panes):
    shas = {"script": BC.sha16_file(BC.PANES), "alpha": BC.sha16_file(BC.RULES),
            "fixture": BC.sha16_file(BC.FIXTURE),
            "icons": BC.sha16_file(os.path.join(ROOT, "programs", "Icons.pcx")),
            "sav": BC.sha16_file(BC.SAV)}
    pin_ok = all(shas[k] == PINS[k] for k in PINS)
    same = (BC.SAV == SC.RC.SAV == SC.MC.SAV
            and BC.PANES == SC.RC.PANES == SC.MC.PANES
            and BC.RULES == SC.RC.RULES == SC.MC.RULES
            and BC.FIXTURE == SC.RC.FIXTURE == SC.MC.FIXTURE
            and SC.BC.SCREEN_W == SC.RC.SCREEN_W == SC.MC.SCREEN_W == 800
            and SC.BC.SCREEN_H == SC.RC.SCREEN_H == SC.MC.SCREEN_H == 600
            and UW.SCREEN_W == 800 and UW.SCREEN_H == 600)
    diff_pins = (SC.BS.DIGEST_PIN == MODEL_PINS["base"]
                 and SC.RS.DIGEST_PIN == MODEL_PINS["report"]
                 and SC.MS.DIGEST_PIN == MODEL_PINS["map"]
                 and SC.BS.PNG_PIN == PNG_PINS["base"]
                 and SC.RS.PNG_PIN == PNG_PINS["report"]
                 and SC.MS.PNG_PIN == PNG_PINS["map"])
    b74_ok = UW.UI.PATH_LEN == B74_PATH_LEN
    ok = pin_ok and same and diff_pins and b74_ok
    row = ("g0 pins=%s same_sources=%s diff_pins=%s b74_path=%d/%d ok=%s "
           "shas=%s" % (pin_ok, same, diff_pins, UW.UI.PATH_LEN, B74_PATH_LEN,
                        ok, shas))
    return ok, row


def gate_g1(stack):
    counts, sha_ok, bounds_bad, disp_bad, centre_bad = {}, True, [], [], []
    sweep_bad = []
    for s in CANON:
        stack.ensure_screen(s)
        regs = UW.build_regions(s, stack.models[s])
        counts[s] = len(regs)
        names = [r["name"] for r in regs]
        if len(names) != len(set(names)):
            bounds_bad.append("%s dup" % s)
        sha_ok = sha_ok and UW.region_table_sha(regs) == REGION_SHA[s]
        m = stack.models[s]
        for r in regs:
            x0, y0, x1, y1 = r["rect"]
            if not (0 <= x0 < x1 <= 800 and 0 <= y0 < y1 <= 600):
                bounds_bad.append(r["name"])
            if s in ("base", "report"):
                pr = m["pane"]["rect"]
                if r["kind"] in ("row", "button", "ok", "cancel"):
                    if not (pr[0] <= x0 < x1 <= pr[2]
                            and pr[1] <= y0 < y1 <= pr[3]):
                        bounds_bad.append("pane " + r["name"])
        for i in range(len(regs)):
            a = regs[i]["rect"]
            for j in range(i + 1, len(regs)):
                b = regs[j]["rect"]
                if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                    disp_bad.append("%s+%s" % (regs[i]["name"], regs[j]["name"]))
            cx, cy = UW.center(a)
            res = UW.resolve(regs, cx, cy)
            if res["status"] != "OK" or res["region"] != regs[i]["name"]:
                centre_bad.append(regs[i]["name"])
        for x in range(0, 800, SWEEP_STEP):
            for y in range(0, 600, SWEEP_STEP):
                if len(UW._hit(regs, x, y)) > 1:
                    sweep_bad.append((s, x, y))
    ok = (counts == REGION_COUNTS and sha_ok and not bounds_bad
          and not disp_bad and not centre_bad and not sweep_bad)
    row = ("g1 counts=%s/%s sha=%s bounds_bad=%d disjoint_bad=%d "
           "centre_bad=%d sweep_bad=%d ok=%s"
           % (counts, REGION_COUNTS, sha_ok, len(bounds_bad), len(disp_bad),
              len(centre_bad), len(sweep_bad), ok))
    return ok, row


def gate_g2(stack, recs, disp):
    screens = [r["screen"] for r in recs]
    stacks = [r["stack"] for r in recs]
    depths = [r["depth"] for r in recs]
    e1 = recs[1]["event"] or {}
    e2 = recs[2]["event"] or {}
    stack.ensure_screen("base")
    stack.ensure_screen("report")
    regs_b = {r["kind"]: r for r in UW.build_regions("base",
                                                     stack.models["base"])}
    regs_r = {r["kind"]: r for r in UW.build_regions(
        "report", stack.models["report"])}
    c1 = UW.center(regs_b["cancel"]["rect"])
    c2 = UW.center(regs_r["cancel"]["rect"])
    path_ok = (len(recs) == 3 and screens == CANON and stacks == STACKS
               and depths == DEPTHS
               and recs[0]["op"] == "start" and recs[0]["event"] is None
               and recs[1]["op"] == "click" and recs[2]["op"] == "click")
    click1_ok = (e1.get("status") == "OK" and e1.get("region") == "base/cancel"
                 and e1.get("label") == "Back"
                 and e1.get("action") == "GOTO:report"
                 and e1.get("out") == "goto" and e1.get("target") == "report"
                 and e1.get("ok") is True and (e1.get("x"), e1.get("y")) == c1
                 and e1.get("stack_before", {}).get("stack") == ["base"]
                 and e1.get("stack_after", {}).get("stack")
                 == ["base", "report"])
    click2_ok = (e2.get("status") == "OK" and e2.get("region") == "report/cancel"
                 and e2.get("label") == "Back"
                 and e2.get("action") == "GOTO:map"
                 and e2.get("out") == "goto" and e2.get("target") == "map"
                 and e2.get("ok") is True and (e2.get("x"), e2.get("y")) == c2
                 and e2.get("stack_before", {}).get("stack")
                 == ["base", "report"]
                 and e2.get("stack_after", {}).get("stack")
                 == ["base", "report", "map"])
    hist = [h[0] for h in stack.history]
    hist_ok = (hist == ["enter", "enter"]
               and stack.history == [("enter", "report", 2, True),
                                     ("enter", "map", 3, True)]
               and stack.stack == ["base", "report", "map"]
               and stack.current() == "map"
               and len(disp.log) == 2 and disp.log[0] is e1
               and disp.log[1] is e2)
    ok = path_ok and click1_ok and click2_ok and hist_ok
    row = ("g2 screens=%s stacks=%s depths=%s c1=%s/%s c2=%s/%s history=%s "
           "final=%s ok=%s"
           % (screens, [len(s) for s in stacks], depths,
              (e1.get("x"), e1.get("y")), (c1 == (e1.get("x"), e1.get("y"))),
              (e2.get("x"), e2.get("y")), (c2 == (e2.get("x"), e2.get("y"))),
              hist, stack.current(), ok))
    return ok, row


def gate_g3(stack, recs):
    fp_ok = all(recs[i]["frame_digest"] == FRAME_PINS[s]
                and recs[i]["model_digest"] == MODEL_PINS[s]
                and recs[i]["png_sha16"] == PNG_PINS[s]
                and recs[i]["frame"] == stack.frames[s]
                and recs[i]["png"] == stack.pngs[s]
                for i, s in enumerate(CANON))
    f0, f1 = dict(recs[0]["frame"]), dict(recs[1]["frame"])
    p0, p1 = recs[0]["png"], recs[1]["png"]
    d0, d1 = recs[0]["frame_digest"], recs[1]["frame_digest"]
    # back returns the identical frame (digest + PNG bytes) at each pop
    ok1 = stack.back()
    cur1 = stack.current()
    fr1 = stack.current_frame()
    pb1 = stack.pngs[cur1]
    back1 = (ok1 is True and cur1 == "report" and fr1 == f1
             and pb1 == p1 and SC.frame_digest(fr1) == d1)
    ok2 = stack.back()
    cur2 = stack.current()
    fr2 = stack.current_frame()
    pb2 = stack.pngs[cur2]
    back2 = (ok2 is True and cur2 == "base" and fr2 == f0
             and pb2 == p0 and SC.frame_digest(fr2) == d0)
    ok3 = stack.back()
    back3 = (ok3 is False and stack.current() == "base"
             and stack.current_frame() == f0 and stack.pngs["base"] == p0)
    ok = fp_ok and back1 and back2 and back3
    row = ("g3 pins=%s back_report=%s(%s/%s) back_base=%s(%s/%s) "
           "root_refused=%s ok=%s"
           % (fp_ok, back1, cur1, d1, back2, cur2, d0, back3, ok))
    return ok, row


def gate_g4(stack, recs):
    st0 = ["base"]
    stack.ensure_screen("report")
    st_main = SC.ScreenStack(stack.world, stack.alpha, stack.panes)
    checks = []
    # off-screen clicks reject OFF_PANE, state + log unchanged
    d = UW.Dispatcher(st_main)
    r_off = [d.dispatch(-1, 300), d.dispatch(800, 100)]
    off_ok = (all(e["status"] == "REJECT" and e["reason"] == "OFF_PANE"
                  for e in r_off)
              and list(st_main.stack) == st0 and st_main.history == [])
    checks.append(("off", off_ok))
    # gap points inside the pane on base and report reject GAP
    gaps = []
    for s in ("base", "report"):
        rows = stack.models[s]["pane"]["text_r"]
        gaps.append((s, 400, rows[0][3] + 1))
    gap_res = [(s, UW.resolve(UW.build_regions(s, stack.models[s]), x, y))
               for s, x, y in gaps]
    gap_ok = all(r["status"] == "REJECT" and r["reason"] == "GAP"
                 for _s, r in gap_res)
    gap_ev_ok = True
    for s, x, y in gaps:
        stg = SC.ScreenStack(stack.world, stack.alpha, stack.panes)
        if s == "report":
            stg.enter()
        hist_before = list(stg.history)
        ev_gap = UW.Dispatcher(stg).dispatch(x, y)
        gap_ev_ok = (gap_ev_ok and ev_gap["status"] == "REJECT"
                     and ev_gap["reason"] == "GAP"
                     and list(stg.stack) == (["base", "report"]
                                             if s == "report" else ["base"])
                     and list(stg.history) == hist_before)
    gap_ok = gap_ok and gap_ev_ok
    d2 = UW.Dispatcher(st_main)
    checks.append(("gap", gap_ok))
    # non-routed regions resolve OK with action NONE and do not navigate
    non = [("base", "menu", "EXPLORE"), ("base", "ok", None),
           ("base", "row", 0)]
    non_ok = True
    for s, kind, ident in non:
        r = UW.region_of(st_main.models[s], s, kind, ident)
        x, y = UW.center(r["rect"])
        before = len(d2.log)
        st_before = list(st_main.stack)
        ev = d2.dispatch(x, y)
        non_ok = (non_ok and ev["status"] == "OK" and ev["region"] == r["name"]
                  and ev["action"] == "NONE" and ev["out"] == "noop"
                  and ev["ok"] is False and list(st_main.stack) == st_before
                  and st_main.history == [] and len(d2.log) == before + 1)
    checks.append(("nonrouted", non_ok))
    # report screen: base/cancel coords do not navigate (and are not base's)
    st = SC.ScreenStack(stack.world, stack.alpha, stack.panes)
    st.enter()                       # report current, stack ["base","report"]
    d3 = UW.Dispatcher(st)
    bc = UW.region_of(stack.models["base"], "base", "cancel")
    bx, by = UW.center(bc["rect"])
    ev_x = d3.dispatch(bx, by)
    rr = UW.resolve(UW.build_regions("report", st.models["report"]), bx, by)
    # positive control: the same coordinate on base IS the routed Back control
    st_base = SC.ScreenStack(stack.world, stack.alpha, stack.panes)
    ev_pos = UW.Dispatcher(st_base).dispatch(bx, by)
    cross_ok = (ev_x["status"] == "REJECT" and ev_x["reason"] == "GAP"
                and ev_x["region"] != "base/cancel"
                and ev_x["out"] != "goto"
                and list(st.stack) == ["base", "report"]
                and st.history == [("enter", "report", 2, True)]
                and rr["status"] == "REJECT" and rr["reason"] == "GAP"
                and ev_pos["status"] == "OK"
                and ev_pos["region"] == "base/cancel"
                and ev_pos["action"] == "GOTO:report"
                and ev_pos["out"] == "goto" and ev_pos["ok"] is True
                and list(st_base.stack) == ["base", "report"])
    checks.append(("cross", cross_ok))
    # report/listbox row non-routed
    st2 = SC.ScreenStack(stack.world, stack.alpha, stack.panes)
    st2.enter()
    d4 = UW.Dispatcher(st2)
    rrow = UW.region_of(st2.models["report"], "report", "row", 0)
    rx, ry = UW.center(rrow["rect"])
    ev_r = d4.dispatch(rx, ry)
    row_ok = (ev_r["status"] == "OK" and ev_r["region"] == "report/row:0"
              and ev_r["action"] == "NONE" and ev_r["out"] == "noop"
              and list(st2.stack) == ["base", "report"]
              and st2.history == [("enter", "report", 2, True)])
    checks.append(("report_row", row_ok))
    ok = all(v for _k, v in checks)
    row = ("g4 checks=%s gap_pts=%s cross=(%s,%s)->%s/%s ok=%s"
           % (dict(checks), [(s, x, y) for s, x, y in gaps], bx, by,
              rr["status"], rr.get("reason"), ok))
    return ok, row


def gate_g5(recs, strip_png, strip_img):
    from PIL import Image
    size_ok = strip_img.size == (2400, 600)
    pin_ok = (UW.sha16_bytes(strip_png) == STRIP_PIN
              and len(strip_png) == STRIP_LEN)
    b115 = open(B115_PNG, "rb").read()
    b115_ok = (b115 == strip_png and UW.sha16_bytes(b115) == STRIP_PIN)
    cols_ok = True
    for i, r in enumerate(recs):
        fr = Image.open(io.BytesIO(r["png"])).convert("RGB")
        crop = strip_img.crop((i * 800, 0, (i + 1) * 800, 600))
        if crop.tobytes() != fr.tobytes():
            cols_ok = False
    sp2, _im2 = UW.build_strip(recs)
    det_ok = sp2 == strip_png
    ok = size_ok and pin_ok and b115_ok and cols_ok and det_ok
    row = ("g5 size=%s pin=%s/%s b115=%s cols=%s det=%s ok=%s"
           % (strip_img.size, UW.sha16_bytes(strip_png), STRIP_PIN, b115_ok,
              cols_ok, det_ok, ok))
    return ok, row


def gate_g6(recs, strip_png, blob, digest, lines):
    calls_before = SC.CALLS
    w2, _r2 = SC.live_state()
    st2 = SC.ScreenStack(w2, None, None)
    recs2, disp2 = UW.scripted_walk(st2)
    sp2, _im2 = UW.build_strip(recs2)
    art2, blob2, dig2 = UW.build_artifact(recs2, sp2)
    det_ok = (len(recs2) == len(recs)
              and all((a["screen"], a["stack"], a["depth"], a["frame_digest"],
                       a["model_digest"], a["png_sha16"], a["frame"], a["png"])
                      == (b["screen"], b["stack"], b["depth"],
                          b["frame_digest"], b["model_digest"],
                          b["png_sha16"], b["frame"], b["png"])
                      for a, b in zip(recs2, recs))
              and [ (r["event"] or {}).get("region") for r in recs2 ]
              == [ (r["event"] or {}).get("region") for r in recs ]
              and sp2 == strip_png and blob2 == blob and dig2 == digest
              and SC.CALLS == calls_before + 1)
    sha_ok = (hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16] == digest
              and digest == ART_PIN)
    art = json.loads(blob)
    shape_ok = (art.get("schema") == "smac-uiwalk2/1"
                and set(art.keys()) == {"schema", "screen", "path",
                                        "strip_sha16", "strip_len"}
                and art["screen"] == [800, 600]
                and len(art["path"]) == 3
                and all(set(p.keys()) == {"step", "screen", "region", "action",
                                          "stack", "depth", "frame_digest",
                                          "model_digest", "png_sha16"}
                        for p in art["path"])
                and [p["screen"] for p in art["path"]] == CANON
                and [p["action"] for p in art["path"]]
                == ["", "GOTO:report", "GOTO:map"]
                and [p["region"] for p in art["path"]]
                == ["", "base/cancel", "report/cancel"]
                and [p["frame_digest"] for p in art["path"]]
                == [FRAME_PINS[s] for s in CANON])
    txt_ok = (len(lines) == 8
              and lines[0] == "UI WALK2 path=base>report>map steps=3"
              and lines[1].startswith("STEP 0 op=start screen=base")
              and FRAME_PINS["base"] in lines[1]
              and PNG_PINS["base"] in lines[1]
              and lines[2].startswith("STEP 1 op=click screen=report")
              and "region=base/cancel action=GOTO:report" in lines[2]
              and FRAME_PINS["report"] in lines[2]
              and lines[3].startswith("STEP 2 op=click screen=map")
              and "region=report/cancel action=GOTO:map" in lines[3]
              and FRAME_PINS["map"] in lines[3]
              and lines[-1].startswith("STRIP 2400x600 sha16=" + STRIP_PIN)
              and (" len=%d" % STRIP_LEN) in lines[-1])
    ok = det_ok and sha_ok and shape_ok and txt_ok
    row = ("g6 det=%s calls=%d sha=%s/%s shape=%s lines=%d txt=%s ok=%s"
           % (det_ok, SC.CALLS, sha_ok, digest, shape_ok, len(lines), txt_ok,
              ok))
    return ok, row


def evaluate():
    SC.CALLS = 0
    alpha = BC.load_alpha()
    panes = BC.load_panes()
    world, _res = SC.live_state()
    stack = SC.ScreenStack(world, alpha, panes)
    recs, disp = UW.scripted_walk(stack)
    strip_png, strip_img = UW.build_strip(recs)
    art, blob, digest = UW.build_artifact(recs, strip_png)
    lines = UW.text_lines(recs, art)
    checks = []
    for name, fn in [
        ("G0", lambda: gate_g0(alpha, panes)),
        ("G1", lambda: gate_g1(stack)),
        ("G2", lambda: gate_g2(stack, recs, disp)),
        ("G3", lambda: gate_g3(stack, recs)),
        ("G4", lambda: gate_g4(stack, recs)),
        ("G5", lambda: gate_g5(recs, strip_png, strip_img)),
        ("G6", lambda: gate_g6(recs, strip_png, blob, digest, lines)),
    ]:
        try:
            ok, row = fn()
        except Exception as e:
            ok, row = False, "%s EXC %r" % (name.lower(), e)
        checks.append((name, ok, row))
    gates = [(g, ok) for g, ok, _row in checks]
    rows = [row for _g, _ok, row in checks]
    return gates, rows, digest, strip_png, lines, blob


def main(argv=None):
    gates, rows, digest, png, lines, blob = evaluate()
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
        fh.write("STRIP SHA16 %s\n" % UW.sha16_bytes(png))
        fh.write("\n".join(rows) + "\ndigest %s\n" % digest)
        disk = open(EVID_PNG, "rb").read()
        disk_ok = (disk == png and UW.sha16_bytes(disk) == STRIP_PIN
                   and len(disk) == STRIP_LEN)
        fh.write("DISK strip_readback=%s sha=%s len=%d ok=%s\n"
                 % (disk == png, UW.sha16_bytes(disk), len(disk), disk_ok))
    print("\n".join(rows))
    n_ok = sum(1 for _, o in gates if o)
    good = n_ok == len(gates) and disk_ok
    print("DISK strip_readback=%s sha=%s len=%d ok=%s"
          % (disk == png, UW.sha16_bytes(disk), len(disk), disk_ok))
    print(("PASS B122: %d/%d gates  digest %s" if good else
           "FAIL B122: %d/%d gates  digest %s") % (n_ok, len(gates), digest))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())

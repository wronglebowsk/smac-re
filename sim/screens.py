#!/usr/bin/env python3
"""B115 - deterministic multi-screen render walk from live state (slice P72).

    python3 -u -m sim.screens
prints `PASS B115: <n>/<n> gates  digest <hex16>` and writes
evidence/b115_screens.txt (+ text digest lines) and evidence/b115_strip.png.

One shared live sim World feeds the B93 base screen, B105 city report and B110
main map models; a ScreenStack walks base -> report -> map and backs out with
enter/back.  Tier B: runnable accept + discriminating assertions, named mutants
in scripts/b115_mutate.py.  No box, /proc, gdb or game-binary load.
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

EVID = os.path.join(ROOT, "evidence")
EVID_TXT = os.path.join(EVID, "b115_screens.txt")
EVID_PNG = os.path.join(EVID, "b115_strip.png")

PINS = {"script": "3bd5acf76a8bbfe8", "alpha": "bac04f33eb692085",
        "fixture": "f9d1a85e04ee71bc", "icons": "e1e7e213717bb350",
        "sav": "74d0f44ab9b9290b"}
MODEL_PINS = {"base": "4057d1dc377af633", "report": "7833abaa032e0863",
              "map": "e9809e13361fa58f"}
PNG_PINS = {"base": "876aab3935fa5453", "report": "9d6048fdec54048f",
            "map": "d8817ae009439c37"}
FRAME_PINS = {"base": "fa069aac01a92f57", "report": "54c9e8986fdc7556",
              "map": "ae6fa2ce5f2f8f78"}
WALK_PIN = "dbe547525197dde4"
STRIP_PIN = "c01ebe0470e0bbc7"
STRIP_LEN = 76047
ART_PIN = "524938965f524c18"
CANON_ORDER = ["base", "report", "map"]
WALK_SEQ = ["base", "report", "map", "map", "report", "base", "base"]
WALK_OK = [True, True, True, False, True, True, False]
WALK_DEPTH = [1, 2, 3, 3, 2, 1, 1]


def gate_g0(alpha, panes):
    shas = {"script": BC.sha16_file(BC.PANES), "alpha": BC.sha16_file(BC.RULES),
            "fixture": BC.sha16_file(BC.FIXTURE),
            "icons": BC.sha16_file(os.path.join(ROOT, "programs", "Icons.pcx")),
            "sav": BC.sha16_file(BC.SAV)}
    pin_ok = all(shas[k] == PINS[k] for k in PINS)
    same = (BC.SAV == SC.RC.SAV == SC.MC.SAV and BC.PANES == SC.RC.PANES == SC.MC.PANES
            and BC.RULES == SC.RC.RULES == SC.MC.RULES
            and BC.FIXTURE == SC.RC.FIXTURE == SC.MC.FIXTURE
            and BC.OCRSCAN == SC.RC.OCRSCAN == SC.MC.OCRSCAN
            and SC.BC.SCREEN_W == SC.RC.SCREEN_W == SC.MC.SCREEN_W == 800
            and SC.BC.SCREEN_H == SC.RC.SCREEN_H == SC.MC.SCREEN_H == 600)
    diff_pins = (SC.BS.DIGEST_PIN == "4057d1dc377af633"
                 and SC.RS.DIGEST_PIN == "7833abaa032e0863"
                 and SC.MS.DIGEST_PIN == "e9809e13361fa58f"
                 and SC.BS.PNG_PIN == "876aab3935fa5453"
                 and SC.RS.PNG_PIN == "9d6048fdec54048f"
                 and SC.MS.PNG_PIN == "d8817ae009439c37")
    ok = pin_ok and same and diff_pins
    row = ("g0 pins=%s same_sources=%s diff_pins=%s shas=%s ok=%s"
           % (pin_ok, same, diff_pins, shas, ok))
    return ok, row


def gate_g1(world, stack, alpha, panes, frames0):
    calls_ok = SC.CALLS == 1
    ident_ok = stack.world is world
    w_ok = (len(world.bases) == 18 and len(world.units) == 81
            and world.sv.year == 2150 and world.sv.own_player == 3)
    src_ok = all(stack.models[n]["source"]["year"] == world.sv.year == 2150
                 and stack.models[n]["source"]["sav"] == "m54b_clean.SAV"
                 for n in SC.SCREEN_ORDER)
    rep = stack.models["report"]["owner"]
    mp = stack.models["map"]
    base_ok = (stack.models["base"].get("base") is not None
               and rep["id"] == 3 and rep["faction"] == "UNIV"
               and rep["n_bases"] == 1 and rep["population"] == 3
               and rep["production"] == "Scout Patrol" and rep["energy"] == 2
               and mp["bases"] == 18 and mp["units"] == 81)
    w2, _r2 = BC.live_state()
    m2 = SC.build_models(w2, alpha, panes)
    rebuild_ok = all(SC.digest_of(m2[n]) == SC.digest_of(stack.models[n])
                     for n in SC.SCREEN_ORDER)
    ok = calls_ok and ident_ok and w_ok and src_ok and base_ok and rebuild_ok
    row = ("g1 calls=%d ident=%s world=%s src=%s report+map=%s rebuild=%s ok=%s"
           % (SC.CALLS, ident_ok, w_ok, src_ok, base_ok, rebuild_ok, ok))
    return ok, row


def gate_g2(stack, rec):
    seq = [r["screen"] for r in rec]
    oks = [bool(r["ok"]) for r in rec]
    depths = [r["depth"] for r in rec]
    ops = [r["op"] for r in rec]
    order_ok = (seq == WALK_SEQ and SC.SCREEN_ORDER == tuple(CANON_ORDER)
                and SC.SCREEN_W == 800 and SC.SCREEN_H == 600)
    state_ok = (oks == WALK_OK and depths == WALK_DEPTH
                and ops == ["start", "enter", "enter", "enter", "back", "back",
                            "back"]
                and stack.stack == ["base"]
                and [h[0] for h in stack.history]
                == ["enter", "enter", "enter-refused", "back", "back",
                    "back-refused"]
                and all(h[2] == d for h, d in zip(stack.history,
                                                 [2, 3, 3, 2, 1, 1])))
    ok = order_ok and state_ok
    row = ("g2 order=%s seq=%s ok=%s depths=%s stack_end=%s history=%d ok=%s"
           % (order_ok, seq, oks, depths, stack.stack, len(stack.history), ok))
    return ok, row


def gate_g3(rec, stack, frames0):
    def same(a, b):
        return (a["frame"] == b["frame"]
                and a["frame_digest"] == b["frame_digest"]
                and a["png_sha16"] == b["png_sha16"]
                and a["frame"].get("png_len") == b["frame"].get("png_len")
                and a["png"] == b["png"])
    rep_ok = same(rec[4], rec[1]) and rec[4]["screen"] == rec[1]["screen"]
    base_ok = same(rec[5], rec[0]) and rec[5]["screen"] == rec[0]["screen"]
    root_ok = same(rec[6], rec[0]) and rec[6]["ok"] is False
    fwd_ok = all(rec[i]["frame_digest"]
                 == SC.frame_digest(frames0[rec[i]["screen"]])
                 for i in (0, 1))
    png_ok = (rec[4]["png_sha16"] == SC.sha16_bytes(stack.pngs[rec[4]["screen"]])
              and rec[5]["png_sha16"] == SC.sha16_bytes(stack.pngs[rec[5]["screen"]]))
    ok = rep_ok and base_ok and root_ok and fwd_ok and png_ok
    row = ("g3 back_report=%s back_base=%s root_refused=%s fwd=%s png=%s "
           "rep=%s/%s base=%s/%s ok=%s"
           % (rep_ok, base_ok, root_ok, fwd_ok, png_ok,
              rec[4]["frame_digest"], rec[1]["frame_digest"],
              rec[5]["frame_digest"], rec[0]["frame_digest"], ok))
    return ok, row


def gate_g4(rec, stack, frames0, strip_png, strip_img, art):
    from PIL import Image
    fp_ok = all(SC.frame_digest(frames0[n]) == FRAME_PINS[n]
                and frames0[n]["model_digest"] == MODEL_PINS[n]
                and frames0[n]["png_sha16"] == PNG_PINS[n]
                for n in SC.SCREEN_ORDER)
    fwd = [rec[0], rec[1], rec[2]]
    rec_ok = ([r["screen"] for r in fwd] == CANON_ORDER
              and all(SC.frame_digest(r["frame"]) == FRAME_PINS[r["screen"]]
                      and r["frame"] == frames0[r["screen"]]
                      and r["png"] == stack.pngs[r["screen"]]
                      and r["png_sha16"] == PNG_PINS[r["screen"]]
                      for r in fwd))
    walk_ok = art["walk_digest"] == WALK_PIN
    strip_pin_ok = (art["strip_sha16"] == SC.sha16_bytes(strip_png) == STRIP_PIN
                    and len(strip_png) == STRIP_LEN
                    and strip_img.size == (2400, 600))
    cols_ok = True
    for i, n in enumerate(SC.SCREEN_ORDER):
        fr = Image.open(io.BytesIO(stack.pngs[n])).convert("RGB")
        crop = strip_img.crop((i * SC.SCREEN_W, 0, (i + 1) * SC.SCREEN_W,
                               SC.SCREEN_H))
        if crop.tobytes() != fr.tobytes():
            cols_ok = False
    sp2, _im2 = SC.build_strip(stack)
    det_ok = sp2 == strip_png
    lines = SC.text_lines(rec, art)
    txt_ok = (len(lines) == 13
              and lines[0] == "SCREEN WALK order=base>report>map frames=3"
              and any(l.startswith("FRAME base ") and MODEL_PINS["base"] in l
                      and PNG_PINS["base"] in l for l in lines)
              and any(l.startswith("FRAME report ") and MODEL_PINS["report"] in l
                      for l in lines)
              and any(l.startswith("FRAME map ") and MODEL_PINS["map"] in l
                      for l in lines)
              and ("WALK DIGEST " + WALK_PIN) in lines
              and any(l.startswith("STRIP 2400x600 sha16=" + STRIP_PIN)
                      for l in lines))
    ok = (fp_ok and rec_ok and walk_ok and strip_pin_ok and cols_ok
          and det_ok and txt_ok)
    row = ("g4 frame_pins=%s rec=%s walk=%s/%s strip_pin=%s size=%s cols=%s "
           "det=%s lines=%d ok=%s"
           % (fp_ok, rec_ok, art["walk_digest"], WALK_PIN, strip_pin_ok,
              strip_img.size, cols_ok, det_ok, len(lines), ok))
    return ok, row


def gate_g5(world, stack, rec, frames0, alpha, panes, strip_png, art, blob,
            digest):
    w2, _r2 = SC.live_state()
    st2 = SC.ScreenStack(w2, alpha, panes)
    rec2 = SC.walk(st2)
    fwd2 = rec2[:3]
    det_ok = ([r["screen"] for r in fwd2] == [x["screen"] for x in rec[:3]]
              and all(SC.frame_digest(r["frame"])
                      == SC.frame_digest(frames0[r["screen"]])
                      and r["png"] == stack.pngs[r["screen"]] for r in fwd2)
              and tuple(st2.stack) == tuple(stack.stack))
    frames2 = {r["screen"]: dict(r["frame"]) for r in fwd2}
    sp2, _im2 = SC.build_strip(st2)
    art2, blob2, dig2 = SC.build_artifact(frames2, sp2)
    same_ok = (sp2 == strip_png and blob2 == blob and dig2 == digest)
    sha_ok = (hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16] == digest
              and digest == ART_PIN)
    shape_ok = (art.get("schema") == "smac-screenwalk/1"
                and set(art.keys()) == {"schema", "screen", "order", "frames",
                                        "walk_digest", "strip_sha16",
                                        "strip_len"}
                and art["screen"] == [800, 600]
                and art["order"] == CANON_ORDER
                and set(art["frames"].keys()) == set(SC.SCREEN_ORDER)
                and all(set(f.keys()) == {"screen", "model_digest", "png_sha16",
                                          "png_len"}
                        for f in art["frames"].values()))
    ok = det_ok and same_ok and sha_ok and shape_ok
    row = ("g5 det=%s same=%s sha=%s/%s shape=%s calls=%d ok=%s"
           % (det_ok, same_ok, sha_ok, digest, shape_ok, SC.CALLS, ok))
    return ok, row


def evaluate():
    gates, rows = [], []
    SC.CALLS = 0
    alpha = BC.load_alpha()
    panes = BC.load_panes()
    world, _res = SC.live_state()
    stack = SC.ScreenStack(world, alpha, panes)
    rec = SC.walk(stack)
    frames0 = {r["screen"]: dict(r["frame"]) for r in rec[:3]}
    strip_png, strip_img = SC.build_strip(stack)
    art, blob, digest = SC.build_artifact(frames0, strip_png)
    checks = []
    try:
        ok, row = gate_g0(alpha, panes)
    except Exception as e:
        ok, row = False, "g0 EXC %r" % e
    checks.append(("G0", ok, row))
    try:
        ok, row = gate_g1(world, stack, alpha, panes, frames0)
    except Exception as e:
        ok, row = False, "g1 EXC %r" % e
    checks.append(("G1", ok, row))
    try:
        ok, row = gate_g2(stack, rec)
    except Exception as e:
        ok, row = False, "g2 EXC %r" % e
    checks.append(("G2", ok, row))
    try:
        ok, row = gate_g3(rec, stack, frames0)
    except Exception as e:
        ok, row = False, "g3 EXC %r" % e
    checks.append(("G3", ok, row))
    try:
        ok, row = gate_g4(rec, stack, frames0, strip_png, strip_img, art)
    except Exception as e:
        ok, row = False, "g4 EXC %r" % e
    checks.append(("G4", ok, row))
    try:
        ok, row = gate_g5(world, stack, rec, frames0, alpha, panes, strip_png,
                          art, blob, digest)
    except Exception as e:
        ok, row = False, "g5 EXC %r" % e
    checks.append(("G5", ok, row))
    for g, ok, row in checks:
        gates.append((g, ok))
        rows.append(row)
    lines = SC.text_lines(rec, art)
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
        fh.write("STRIP SHA16 %s\n" % SC.sha16_bytes(png))
        fh.write("\n".join(rows) + "\ndigest %s\n" % digest)
        disk = open(EVID_PNG, "rb").read()
        disk_ok = (disk == png
                   and SC.sha16_bytes(disk) == STRIP_PIN
                   and len(disk) == STRIP_LEN)
        fh.write("DISK strip_readback=%s sha=%s len=%d ok=%s\n"
                 % (disk == png, SC.sha16_bytes(disk), len(disk), disk_ok))
    print("\n".join(rows))
    n_ok = sum(1 for _, o in gates if o)
    good = n_ok == len(gates) and disk_ok
    print("DISK strip_readback=%s sha=%s len=%d ok=%s"
          % (disk == png, SC.sha16_bytes(disk), len(disk), disk_ok))
    print(("PASS B115: %d/%d gates  digest %s" if good else
           "FAIL B115: %d/%d gates  digest %s") % (n_ok, len(gates), digest))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())

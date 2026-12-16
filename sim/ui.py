#!/usr/bin/env python3
"""B46 - UI skeleton: Script.txt panes + decoded PCX/FLIC/CVR -> main menu ->
new game screen, headless render. Tier B (runnable accept + discriminating
assertions, no V rows). Spec: BUILD_SPINE.md section "B46".
Accept: python3 -u -m sim.ui --shot  -> PASS B46: n/n gates digest <hex>
        + evidence/b46_ui.png (+ b46_ui.txt gate rows). No box, no /proc, no gdb."""
import hashlib, json, os, struct, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
PROG = os.path.join(ROOT, "programs")
EVID = os.path.join(ROOT, "evidence")

TOPMENU_ITEMS = ["START GAME", "QUICK START", "SCENARIO", "LOAD GAME",
                 "MULTIPLAYER", "VIEW CREDITS", "EXIT GAME"]
SETUP_CHAIN = [("WORLDSIZE", "SELECT SIZE OF PLANET"),
               ("WORLDLAND", "SELECT OCEAN COVERAGE"),
               ("WORLDTIDES", "ADJUST EROSIVE FORCES"),
               ("WORLDORBIT", "SELECT PLANETARY ORBIT"),
               ("WORLDCLOUDS", "SELECT CLOUD COVER"),
               ("WORLDLIFE", "NATIVE LIFE FORMS"),
               ("DIFFICULTY", "PICK A DIFFICULTY LEVEL"),
               ("GENDER", "Indicate Your Gender"),
               ("NAME", "ENTER YOUR NAME"),
               ("FACTION", "CHOOSE YOUR FACTION")]
MENU_TARGETS = {"START GAME": "WORLDSIZE", "SCENARIO": "SCENARIOMENU",
                "LOAD GAME": "LOADGAME", "MULTIPLAYER": "MULTIMENU"}
TERMINALS = {"QUICK START", "VIEW CREDITS", "EXIT GAME"}
RIVALS = {"SCENARIO": "MAPMENU"}
KNOWN_KINDS = {"caption", "directive", "itemlist", "button", "listbox"}


def load_panes():
    with open(os.path.join(ROOT, "script_parsed.json")) as f:
        return json.load(f)


def items_of(p, kind="itemlist"):
    return next((w["items"] for w in p.get("widgets", [])
                 if w.get("kind") == kind), None)


def caption_of(p):
    return next((w["text"] for w in p.get("widgets", [])
                 if w.get("kind") == "caption"), None)


def gate_g0(panes):
    ok = len(panes) == 1357
    kinds = set()
    for p in panes:
        kinds |= {w.get("kind") for w in p.get("widgets", [])}
        if not p["id"].replace("_", "0").isalnum() or p["id"] != p["id"].upper():
            ok = False
    ok = ok and kinds <= KNOWN_KINDS
    return ok, ["panes=%d g0_ok=%s kinds=%s" % (len(panes), ok, sorted(kinds))]


def gate_g1(byid):
    got = items_of(byid["TOPMENU"])
    return got == TOPMENU_ITEMS, ["topmenu_items=%r" % (got,)]


def gate_g2(byid):
    rows, ok = [], True
    for pid, cap in SETUP_CHAIN:
        p = byid.get(pid)
        c = caption_of(p) if p else None
        if c != cap:
            ok = False
        rows.append("chain %s caption=%r match=%s" % (pid, c, c == cap))
    return ok, rows


def gate_g3():
    from PIL import Image
    rows, ok = [], True
    for name, size in (("openinga.pcx", (1024, 768)), ("monzoom2.pcx", (1024, 768))):
        im = Image.open(os.path.join(PROG, name))
        pal = im.getpalette() is not None
        if im.size != size or im.mode != "P" or not pal:
            ok = False
        rows.append("pcx %s size=%s mode=%s palette=%s" % (name, im.size, im.mode, pal))
    return ok, rows


def gate_g4():
    import flc_decode
    path = os.path.join(PROG, "turn.flc")
    data = open(path, "rb").read()
    rows, ok = [], len(data) == 4473
    magic = struct.unpack_from("<H", data, 4)[0]
    w, h = struct.unpack_from("<H", data, 8)[0], struct.unpack_from("<H", data, 10)[0]
    ok = ok and magic == 0xAF12 and (w, h) == (233, 23)
    sizes, pos = [], 128
    while pos + 16 <= len(data):
        sz = struct.unpack_from("<I", data, pos)[0]
        ty = struct.unpack_from("<H", data, pos + 4)[0]
        if ty != 0xF1FA or sz < 16:
            break
        sizes.append(sz)
        pos += sz
    want = [1081] + [196] * 5 + [132, 120] + [196] * 4 + [120, 132] + [196] * 5 + [16]
    tiled = pos == len(data) and sizes == want
    ok = ok and tiled
    rows.append("flic magic=%#x wh=%dx%d chain_tiled_eof=%s sizes_head_tail=%r n=%d"
                % (magic, w, h, tiled, sizes[:2] + sizes[-1:], len(sizes)))
    W, H, frames = flc_decode.decode(path, os.path.join(PROG, "palette.pcx"))
    f0 = hashlib.sha256(bytes(frames[0])).hexdigest()[:16]
    ok = ok and len(frames) == 20 and (W, H) == (233, 23) and f0 == "ddf0b9bc6b8b7dc1"
    rows.append("flic frame0 %dx%d nframes=%d sha16=%s" % (W, H, len(frames), f0))
    return ok, rows, frames[0], W, H


def gate_g5():
    import cvr_decode
    m = cvr_decode.load(os.path.join(PROG, "Ni.cvr"))
    o0 = m["objects"][0]
    vox = o0["voxels"]["voxels"]
    ncol = len({v[3] for v in vox})
    ok = (round(m["version"], 1) == 10.1 and m["scene_name"] == "ACNISL.MAX"
          and m["obj_count"] == 5 == len(m["objects"]) and m["frame_count"] == 12
          and o0["name"] == "pile01" and len(vox) == 22550 and ncol == 149)
    row = ("cvr version=%.1f scene=%r objects=%d/%d frames=%d pile01_voxels=%d colors=%d"
           % (m["version"], m["scene_name"], len(m["objects"]), m["obj_count"],
              m["frame_count"], len(vox), ncol))
    return ok, [row]


def gate_g6(byid):
    rows, ok = [], True
    for item, target in sorted(MENU_TARGETS.items()):
        hit = target in byid
        ok = ok and hit
        rows.append("route %s -> %s exists=%s" % (item, target, hit))
    covered = set(MENU_TARGETS) | TERMINALS == set(TOPMENU_ITEMS)
    rival = any(MENU_TARGETS.get(k) == v for k, v in RIVALS.items())
    ok = ok and covered and not rival and byid.get("MAPMENU") is not None
    rows.append("items_covered=%s rival_SCENARIO_MAPMENU=%s" % (covered, rival))
    return ok, rows


def draw_shot(panes_by_id, flc0, FW, FH):
    import io
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default()
    W, H = 1280, 768
    img = Image.new("RGB", (W, H), (14, 18, 30))
    d = ImageDraw.Draw(img)

    def bg(name, x):
        im = Image.open(os.path.join(PROG, name)).convert("RGB").resize((640, 480))
        img.paste(im, (x, 0))
    bg("openinga.pcx", 0)
    bg("monzoom2.pcx", 640)
    d.rectangle([24, 80, 424, 300], fill=(8, 12, 26), outline=(150, 170, 210))
    d.text((36, 92), "MAIN MENU", fill=(240, 240, 240), font=font)
    for i, it in enumerate(TOPMENU_ITEMS):
        y = 124 + i * 20
        if i == 0:
            d.rectangle([32, y - 2, 416, y + 14], fill=(210, 190, 60))
            d.text((38, y), it, fill=(10, 10, 10), font=font)
        else:
            d.text((38, y), it, fill=(225, 225, 225), font=font)
    d.rectangle([664, 80, 1256, 500], fill=(8, 12, 26), outline=(150, 170, 210))
    d.text((676, 92), "NEW GAME - PLANET SETUP", fill=(240, 240, 240), font=font)
    for i, (pid, cap) in enumerate(SETUP_CHAIN):
        y = 124 + i * 20
        cur = " > " if i == 0 else "   "
        d.text((676, y), cur + pid + "  " + caption_of(panes_by_id[pid]),
               fill=(255, 230, 90) if i == 0 else (200, 200, 210), font=font)
    li = items_of(panes_by_id["WORLDLAND"]) or []
    for j, it in enumerate(li):
        d.text((700, 344 + j * 18), "   " + it, fill=(180, 200, 230), font=font)
    f0 = Image.new("P", (FW, FH))
    f0.putpalette([c for v in [Image.open(os.path.join(PROG, "palette.pcx")).getpalette()]
                   for c in (v or [0] * 768)[:768]])
    f0.putdata(flc0)
    img.paste(f0.convert("RGB").resize((FW * 2, FH * 2)), (664, 520))
    return img


def gate_g7(panes_by_id, shot_pack):
    rows, ok = [], True
    os.makedirs(EVID, exist_ok=True)
    import hashlib
    png = os.path.join(EVID, "b46_ui.png")
    b1 = None
    import io
    img = draw_shot(panes_by_id, *shot_pack)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b1 = buf.getvalue()
    with open(png, "wb") as f:
        f.write(b1)
    buf2 = io.BytesIO()
    draw_shot(panes_by_id, *shot_pack).save(buf2, format="PNG")
    b2 = buf2.getvalue()
    from PIL import Image
    im = Image.open(png)
    im.load()
    cols = len(im.convert("RGB").getcolors(maxcolors=1 << 24) or [])
    sha = hashlib.sha256(b1).hexdigest()
    det = b1 == b2
    more = im.size == (1280, 768) and cols >= 64 and det and len(b1) > 10000
    ok = more and sha == "11154e5e39255bfc5201a5219a64e81237f038c802b70e08eac67f5be7de03a4"
    rows.append("png size=%s distinct_colors=%d deterministic=%s bytes=%d sha256=%s"
                % (im.size, cols, det, len(b1), sha[:32]))
    return ok, rows


def main(argv):
    if "--shot" not in argv:
        print("usage: python3 -u -m sim.ui --shot")
        return 2
    panes = load_panes()
    byid = {p["id"]: p for p in panes}
    gates, all_rows = [], []
    ok, rows = gate_g0(panes)
    gates.append(("G0", ok)); all_rows += rows
    ok, rows = gate_g1(byid)
    gates.append(("G1", ok)); all_rows += rows
    ok, rows = gate_g2(byid)
    gates.append(("G2", ok)); all_rows += rows
    ok, rows = gate_g3()
    gates.append(("G3", ok)); all_rows += rows
    ok, rows, f0, fw, fh = gate_g4()
    gates.append(("G4", ok)); all_rows += rows
    ok, rows = gate_g5()
    gates.append(("G5", ok)); all_rows += rows
    ok, rows = gate_g6(byid)
    gates.append(("G6", ok)); all_rows += rows
    ok, rows = gate_g7(byid, (f0, fw, fh))
    gates.append(("G7", ok)); all_rows += rows
    digest = hashlib.sha256("\n".join(all_rows).encode()).hexdigest()[:16]
    os.makedirs(EVID, exist_ok=True)
    with open(os.path.join(EVID, "b46_ui.txt"), "w") as f:
        for g, o in gates:
            f.write("%s %s\n" % (g, "PASS" if o else "FAIL"))
        f.write("\n".join(all_rows) + "\ndigest %s\n" % digest)
    n_ok = sum(1 for _, o in gates if o)
    print("\n".join(all_rows))
    print("PASS B46: %d/%d gates  digest %s" % (n_ok, len(gates), digest)
          if n_ok == len(gates) else
          "FAIL B46: %d/%d gates  digest %s" % (n_ok, len(gates), digest))
    return 0 if n_ok == len(gates) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

#!/usr/bin/env python3
"""B74 - UI click dispatch: hit-test the rendered pane geometry (B68 screens
over sim.uiflow models built from script_parsed.json) into named regions with
action codes; a scripted click path walks TOPMENU -> FACTION -> INGAME_HUD,
every click resolving to exactly one region; off-pane clicks are rejected.
Tier B (runnable accept + discriminating assertions). Spec: BUILD_SPINE.md B74.
Accept: python3 -u -m sim.uiinput -> PASS B74: <n>/<n> gates  digest <hex>
        + evidence/b74_uiinput.txt + evidence/b74_uiinput_path.txt.
No box, no /proc, no gdb, no game-binary load.
"""
import hashlib
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import uiflow as u  # noqa: E402
from sim import uiwalk as w  # noqa: E402

EVID = os.path.join(ROOT, "evidence")
PATH_EVID = os.path.join(EVID, "b74_uiinput_path.txt")
EVID_PATH = os.path.join(EVID, "b74_uiinput.txt")

PANES_PIN = 1357
SWEEP_STEP = 8
PATH_LEN = len(w.TOTAL_PLAN)
# per-screen region counts measured from the B68 screen models (G0 pins)
REGION_COUNTS = {"TOPMENU": 7, "MAPMENU": 5, "WORLDSIZE": 8, "WORLDLAND": 6,
                 "WORLDTIDES": 6, "WORLDORBIT": 6, "WORLDCLOUDS": 6,
                 "WORLDLIFE": 6, "DIFFICULTY": 8, "USERULES": 5, "RULES": 21,
                 "FACTION": 12, "PLANETFALL": 2, "NEWBASE": 2,
                 "INGAME_HUD": 4, "STATUSLABS": 2, "STATUSENERGY": 2,
                 "STATUSCOMM": 3, "ENDYOURTURN": 2, "FINISHINGTURN": 2}
REGION_TABLE_SHA = "6095c89db236b367"
PATH_NAMES = [
    "TOPMENU/item:0", "MAPMENU/item:0", "WORLDSIZE/item:2", "WORLDLAND/item:0",
    "WORLDTIDES/item:0", "WORLDORBIT/item:0", "WORLDCLOUDS/item:0",
    "WORLDLIFE/item:0", "DIFFICULTY/item:4", "USERULES/item:2",
    "RULES/item:3", "RULES/button:Standard Rules", "USERULES/ok",
    "FACTION/listbox:2", "FACTION/ok", "PLANETFALL/ok", "NEWBASE/ok",
    "INGAME_HUD/button:LABS", "STATUSLABS/cancel", "INGAME_HUD/button:ENERGY",
    "STATUSENERGY/cancel", "INGAME_HUD/button:COMM", "STATUSCOMM/cancel",
    "INGAME_HUD/button:TURN COMPLETE", "ENDYOURTURN/ok", "FINISHINGTURN/ok"]
PATH_ACTIONS = [
    "GOTO:MAPMENU", "GOTO:WORLDSIZE", "GOTO:WORLDLAND", "GOTO:WORLDTIDES",
    "GOTO:WORLDORBIT", "GOTO:WORLDCLOUDS", "GOTO:WORLDLIFE",
    "GOTO:DIFFICULTY", "GOTO:USERULES", "GOTO:RULES", "TOGGLE:3",
    "GOTO:USERULES", "GOTO:FACTION", "SELECT:2", "GOTO:PLANETFALL",
    "GOTO:NEWBASE", "TERMINAL:INGAME_HUD", "GOTO:STATUSLABS",
    "TERMINAL:INGAME_HUD", "GOTO:STATUSENERGY", "TERMINAL:INGAME_HUD",
    "GOTO:STATUSCOMM", "TERMINAL:INGAME_HUD", "GOTO:ENDYOURTURN",
    "GOTO:FINISHINGTURN", "TERMINAL:INGAME_HUD"]


def label_of(m, kind, ident):
    if kind == "item":
        return m["items"][ident] if isinstance(ident, int) and \
            0 <= ident < len(m["items"]) else ""
    if kind == "listbox":
        return m["listbox"][ident] if isinstance(ident, int) and \
            0 <= ident < len(m["listbox"]) else ""
    if kind in ("button", "hud"):
        return ident
    return "OK" if kind == "ok" else ("Cancel" if kind == "cancel" else "")


def region_name(pid, kind, ident):
    if ident is None:
        return "%s/%s" % (pid, kind)
    return "%s/%s:%s" % (pid, kind, ident)


def action_code(ui, pid, kind, ident):
    """Route-derived action code for a widget on pid (NONE if un-routed)."""
    r = ui.routes.get(pid, {})
    target = None
    if kind == "item":
        items_r = r.get("items") or []
        if not (isinstance(ident, int) and 0 <= ident < len(items_r)):
            return "NONE"
        tg = items_r[ident]
        if tg == "toggle":
            return "TOGGLE:%d" % ident
        target = tg
    elif kind == "listbox":
        lb_r = r.get("listbox") or []
        if not (isinstance(ident, int) and 0 <= ident < len(lb_r)):
            return "NONE"
        a = lb_r[ident]
        if a == "select":
            return "SELECT:%d" % ident
        target = a
    elif kind in ("button", "hud"):
        b = r.get("buttons") or {}
        target = b.get(ident)
    elif kind == "ok":
        target = r.get("ok")
    elif kind == "cancel":
        target = r.get("cancel")
    if target is None:
        return "NONE"
    if target in ui.byid:
        return "GOTO:%s" % target
    return "TERMINAL:%s" % target


def region_table(ui, pid=None):
    """[(name, label, (kind, ident), rect, action)] in hit priority order."""
    pid = ui.cur if pid is None else pid
    m = ui.model(pid)
    out = []
    for kind, ident, x0, y0, x1, y1 in m["rects"]:
        out.append((region_name(pid, kind, ident),
                    label_of(m, kind, ident), (kind, ident),
                    (x0, y0, x1, y1), action_code(ui, pid, kind, ident)))
    return out


def resolve(ui, x, y):
    """Hit-test point (x,y) against the current pane geometry.
    Returns dict: status OK -> region/action/out/target/got; REJECT -> reason
    OFF_PANE|GAP; AMBIGUOUS when >1 region contains the point."""
    pid = ui.cur
    m = ui.model(pid)
    px0, py0, px1, py1 = m["rect"]
    if not (0 <= x < u.SCREEN_W and 0 <= y < u.SCREEN_H):
        return {"status": "REJECT", "reason": "OFF_PANE", "pane": pid}
    if not (px0 <= x < px1 and py0 <= y < py1):
        return {"status": "REJECT", "reason": "OFF_PANE", "pane": pid}
    hits = [r for r in region_table(ui, pid)
            if r[3][0] <= x < r[3][2] and r[3][1] <= y < r[3][3]]
    if len(hits) > 1:
        return {"status": "AMBIGUOUS", "pane": pid, "hits": [h[0] for h in hits]}
    if not hits:
        return {"status": "REJECT", "reason": "GAP", "pane": pid}
    name, label, (kind, ident), rect, action = hits[0]
    before = ui.cur
    out, target, got = ui.click(x, y)
    ent = ui.log[-1] if ui.log else None
    same = (ent is not None and ent[1] == before and ent[2] == kind
            and ent[3] == ident)
    return {"status": "OK", "pane": before, "x": x, "y": y,
            "region": name, "label": label, "kind": kind, "ident": ident,
            "rect": rect, "action": action, "out": out, "target": target,
            "got": got, "log_match": same}


def expected_region(pane, kind, ident):
    k = "button" if kind == "hud" else kind
    return region_name(pane, k, ident)


def run_path(ui):
    steps = []
    for n, (pane, kind, ident, exp_t, exp_o) in enumerate(w.TOTAL_PLAN, 1):
        before = ui.cur
        m = ui.model()
        rect = w._rect_of(m, kind, ident)
        if rect is None or before != pane:
            steps.append({"step": n, "pane": before, "ok": False,
                          "region": "", "action": "", "target": before,
                          "out": "MISS", "log_match": False, "plan_match": False})
            continue
        x, y = u.center(rect)
        r = resolve(ui, x, y)
        exp_reg = expected_region(pane, kind, ident)
        plan_match = (r.get("region") == exp_reg)
        ok = (r["status"] == "OK" and r["pane"] == pane
              and r["out"] == exp_o and r["target"] == exp_t
              and ui.cur == exp_t and r["log_match"] and plan_match)
        steps.append({"step": n, "pane": pane, "x": x, "y": y,
                      "region": r.get("region", ""), "label": r.get("label", ""),
                      "action": r.get("action", ""), "out": r.get("out", ""),
                      "target": r.get("target", ""), "ok": ok,
                      "plan_match": plan_match,
                      "ident": r.get("ident"), "log_match": r.get("log_match", False)})
    return steps


def path_text(ui, steps):
    lines = ["# B74 click dispatch path transcript (26 steps, B68 plan)",
             "# columns: step pane coord region action target out | label"]
    for s in steps:
        lines.append("step %02d pane=%s coord=%d,%d region=%s action=%s "
                     "target=%s out=%s ok=%d | %s"
                     % (s["step"], s["pane"], s.get("x", -1), s.get("y", -1),
                        s["region"], s["action"], s["target"], s["out"],
                        1 if s["ok"] else 0, s.get("label", "")))
    lines.append("final pane=%s faction=%s rules=%s hud=(turn %d, year %d) "
                 "steps=%d"
                 % (ui.cur, ui.faction,
                    [i for i, v in enumerate(ui.rules) if v],
                    ui.hud["turn"], ui.hud["year"], len(steps)))
    return "\n".join(lines) + "\n"


def state_of(ui):
    return {"cur": ui.cur, "faction": ui.faction, "rules": list(ui.rules),
            "hud": dict(ui.hud), "log": list(ui.log)}


def collect(panes, alpha):
    ui = w.fresh(panes, alpha)
    steps = run_path(ui)
    return ui, steps, path_text(ui, steps)


# ---------------------------------------------------------------- gates

def gate_g0(ui, panes, alpha):
    names_all, tables_bad, disp_bad = {}, [], []
    screens = w.NG_SCREENS + ["INGAME_HUD"] + u.HUD_PANES
    counts = {}
    rows_sha = []
    for pid in screens:
        regs = region_table(ui, pid)
        counts[pid] = len(regs)
        m = ui.model(pid)
        pr = m["rect"]
        seen = set()
        for name, label, (kind, ident), rect, act in regs:
            if name in names_all or name in seen:
                tables_bad.append("dup %s" % name)
            seen.add(name); names_all[name] = 1
            if not (pr[0] <= rect[0] < rect[2] <= pr[2]
                    and pr[1] <= rect[1] < rect[3] <= pr[3]):
                tables_bad.append("outside pane %s" % name)
            if not (0 <= rect[0] < rect[2] <= u.SCREEN_W
                    and 0 <= rect[1] < rect[3] <= u.SCREEN_H):
                tables_bad.append("outside screen %s" % name)
            rows_sha.append("%s|%s|%s" % (name, rect, act))
        for i in range(len(regs)):
            a = regs[i][3]
            for j in range(i + 1, len(regs)):
                b = regs[j][3]
                if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                    disp_bad.append("%s+%s" % (regs[i][0], regs[j][0]))
    tsha = hashlib.sha256("\n".join(sorted(rows_sha)).encode()).hexdigest()[:16]
    counts_ok = (counts == REGION_COUNTS)
    ok = (len(panes) == PANES_PIN and panes and counts_ok and not tables_bad
          and not disp_bad and tsha == REGION_TABLE_SHA
          and len(PATH_NAMES) == PATH_LEN and len(PATH_ACTIONS) == PATH_LEN)
    rows = ["g0 pins panes=%d screens=%d counts=%s expected=%s counts_ok=%s "
            "names=%d table_bad=%d disjoint_bad=%d table_sha=%s pinned=%s "
            "sha_ok=%s names=%d actions=%d ok=%s"
            % (len(panes), len(screens), counts, REGION_COUNTS, counts_ok,
               len(names_all), len(tables_bad), len(disp_bad), tsha,
               REGION_TABLE_SHA, tsha == REGION_TABLE_SHA, len(PATH_NAMES),
               len(PATH_ACTIONS), ok)]
    return ok, rows


def gate_g1(ui, steps, ctl, ctl_res):
    hits = sum(1 for s in steps if s["ok"])
    lm = sum(1 for s in steps if s["log_match"])
    pm = sum(1 for s in steps if s["plan_match"])
    ctl_ok = 0
    for s, cr in zip(steps, ctl_res):
        if s["ok"] and (cr[0], cr[1], cr[2]) == (s["out"], s["target"],
                                                 s["ident"]):
            ctl_ok += 1
    rel = 0
    for s in steps:
        o, a, t, i = s["out"], s["action"], s["target"], s["ident"]
        if o == "goto":
            ok_a = (a == "GOTO:%s" % t)
        elif o == "terminal":
            ok_a = (a == "TERMINAL:%s" % t)
        elif o in ("TOGGLE", "SELECT"):
            ok_a = (a == "%s:%s" % (o, i))
        else:
            ok_a = False
        rel += 1 if ok_a else 0
    a, b = state_of(ui), state_of(ctl)
    same = (a == b)
    seq = [steps[0]["pane"]] + [s["target"] for s in steps] if steps else []
    def idx(x):
        return seq.index(x) if x in seq else -1
    order = (idx("TOPMENU") == 0 and 0 <= idx("TOPMENU") < idx("FACTION")
             < idx("INGAME_HUD"))
    ok = (len(steps) == PATH_LEN and hits == PATH_LEN and lm == PATH_LEN
          and rel == PATH_LEN and pm == PATH_LEN and ctl_ok == PATH_LEN
          and same and order and ui.cur == "INGAME_HUD"
          and ui.faction == w.FACTION_PIN
          and [i for i, v in enumerate(ui.rules) if v] == [w.TOGGLE_IDX_PIN]
          and ui.hud["turn"] == 2 and ui.hud["year"] == u.HUD_YEAR + 1
          and ui.hud["energy"] == u.HUD_ENERGY)
    fname = (ui.alpha["FACTIONS"][ui.faction]["fields"][0]
             if ui.faction is not None else "?")
    rows = ["g1 dispatch steps=%d resolved=%d/%d log_match=%d plan_region=%d/%d "
            "action_rel=%d/%d ctl_match=%d/%d ==control_same=%s "
            "order=%s final=%s faction=%r name=%s rules=%r hud=%r ok=%s"
            % (len(steps), hits, PATH_LEN, lm, pm, PATH_LEN, rel, PATH_LEN,
               ctl_ok, PATH_LEN, same, order, ui.cur, ui.faction, fname,
               [i for i, v in enumerate(ui.rules) if v], ui.hud, ok)]
    return ok, rows


def gate_g2(steps):
    names = [s["region"] for s in steps]
    acts = [s["action"] for s in steps]
    labels = [s["label"] for s in steps]
    ok = (names == PATH_NAMES and acts == PATH_ACTIONS
          and len(PATH_NAMES) == PATH_LEN
          and labels[0] == "START GAME"
          and names[13] == "FACTION/listbox:2" and labels[13] == "UNIV"
          and names[17] == w.HUD_KEYS[0] + "/button:LABS"
          and names[23] == "INGAME_HUD/button:TURN COMPLETE"
          and all(a != "NONE" for a in acts)
          and len(set(names)) > 10)
    rows = ["g2 names=%d pinned=%s names_ok=%s actions=%d pinned=%s "
            "act_ok=%s topmenu=%s faction=%s(%s) hud=%s label_ok=%s ok=%s"
            % (len(names), len(PATH_NAMES), names == PATH_NAMES, len(acts),
               len(PATH_ACTIONS), acts == PATH_ACTIONS, names[0], names[13],
               labels[13], names[17],
               labels[0] == "START GAME" and labels[13] == "UNIV", ok)]
    return ok, rows


def gate_g3(panes, alpha):
    ui = w.fresh(panes, alpha)
    probes = []
    # TOPMENU rect (190,222,610,378); items start x0+8, y0+8
    probes += [("screen_left", ui.cur, -1, 300),
               ("screen_right", ui.cur, 1200, 100),
               ("outside_pane", ui.cur, 20, 20),
               ("pane_pad_top", ui.cur, 400, 224),
               ("pane_pad_left", ui.cur, 192, 300)]
    res = []
    st_ok = True
    for nm, _, x, y in probes:
        before = state_of(ui)
        r = resolve(ui, x, y)
        same = state_of(ui) == before
        res.append((nm, r["status"], r.get("reason", ""), same))
        st_ok = st_ok and r["status"] == "REJECT" and same
    noop_ok = True
    for nm, _, x, y in probes:
        r_raw, _, _ = ui.click(x, y)
        noop_ok = noop_ok and r_raw == "NOOP" and ui.cur == "TOPMENU"
    ui2 = w.fresh(panes, alpha)
    # a real click first, then an off-pane click must leave the log length
    m = ui2.model()
    xc, yc = u.center(m["item_r"][0])
    r0 = resolve(ui2, xc, yc)
    n1 = len(ui2.log); st1 = state_of(ui2)
    r1 = resolve(ui2, 192, 300)
    unchanged = (len(ui2.log) == n1 and state_of(ui2) == st1
                 and r0["status"] == "OK" and r1["status"] == "REJECT")
    # HUD: outside-screen rejected; TURN COMPLETE chip gap 620..623 rejected
    ui3 = w.fresh(panes, alpha)
    ui3.cur = "INGAME_HUD"
    hud_b = state_of(ui3)
    rh = [resolve(ui3, -5, 10), resolve(ui3, 800, 600),
          resolve(ui3, 621, 570), resolve(ui3, 500, 300)]
    hud_rej = (all(r["status"] == "REJECT" for r in rh)
               and state_of(ui3) == hud_b
               and rh[2].get("reason") == "GAP"
               and rh[0].get("reason") == "OFF_PANE")
    ok = bool(st_ok and noop_ok and unchanged and hud_rej) and len(res) == 5
    rows = ["g3 rejects=%d all_reject=%s reasons=%r noop_raw=%s "
            "unchanged_after_click=%s hud_rejects=%s hud_reasons=%r ok=%s"
            % (len(res), st_ok, [(a, b, c) for a, b, c, _ in res], noop_ok,
               unchanged, hud_rej, [r.get("reason") for r in rh], ok)]
    return ok, rows


def gate_g4(panes, alpha):
    ui = w.fresh(panes, alpha)
    screens = w.NG_SCREENS + ["INGAME_HUD"] + u.HUD_PANES
    centre_bad, sweep_overlap, cover_bad = [], [], []
    for pid in screens:
        regs = region_table(ui, pid)
        for name, label, (kind, ident), (x0, y0, x1, y1), act in regs:
            pts = [((x0 + x1) // 2, (y0 + y1) // 2),
                   (x0, y0), (x1 - 1, y1 - 1)]
            for (x, y) in pts:
                hits = [r[0] for r in regs
                        if r[3][0] <= x < r[3][2] and r[3][1] <= y < r[3][3]]
                if hits != [name]:
                    centre_bad.append((name, (x, y), hits))
        # lattice sweep over the full 800x600 screen: no point in two regions
        for x in range(0, u.SCREEN_W, SWEEP_STEP):
            for y in range(0, u.SCREEN_H, SWEEP_STEP):
                n = sum(1 for r in regs
                        if r[3][0] <= x < r[3][2]
                        and r[3][1] <= y < r[3][3])
                if n > 1:
                    sweep_overlap.append((pid, x, y, n))
    # region area sanity: per-screen region areas <= pane area
    for pid in screens:
        regs = region_table(ui, pid)
        m = ui.model(pid)
        pr = m["rect"]
        area = (pr[2] - pr[0]) * (pr[3] - pr[1])
        tot = sum((r[3][2] - r[3][0]) * (r[3][3] - r[3][1]) for r in regs)
        if tot > area:
            cover_bad.append(pid)
    ok = (not centre_bad and not sweep_overlap and not cover_bad)
    rows = ["g4 regions_checked=%d centre_bad=%d sweep_overlap=%d cover_bad=%d "
            "window=0,0,%d,%d step=%d ok=%s"
            % (sum(len(region_table(ui, p)) for p in screens),
               len(centre_bad), len(sweep_overlap), len(cover_bad),
               u.SCREEN_W, u.SCREEN_H, SWEEP_STEP, ok)]
    return ok, rows


def gate_g5(c1, c2):
    d1 = hashlib.sha256(c1[2].encode()).hexdigest()[:16]
    d2 = hashlib.sha256(c2[2].encode()).hexdigest()[:16]
    same_steps = c1[1] == c2[1]
    same_state = state_of(c1[0]) == state_of(c2[0])
    ok = (d1 == d2 and c1[2] == c2[2] and same_steps and same_state)
    rows = ["g5 determinism digest1=%s digest2=%s x2=%s steps_same=%s "
            "state_same=%s ok=%s"
            % (d1, d2, d1 == d2, same_steps, same_state, ok)]
    return ok, rows


def evaluate(panes, alpha):
    c1 = collect(panes, alpha)
    c2 = collect(panes, alpha)
    ui, steps, ptxt = c1
    ctl = w.fresh(panes, alpha)
    ctl_res = [ctl.click(s.get("x", -1), s.get("y", -1)) for s in steps]
    gates, rows = [], []
    ok, r = gate_g0(ui, panes, alpha); gates.append(("G0", ok)); rows += r
    ok, r = gate_g1(ui, steps, ctl, ctl_res); gates.append(("G1", ok)); rows += r
    ok, r = gate_g2(steps); gates.append(("G2", ok)); rows += r
    ok, r = gate_g3(panes, alpha); gates.append(("G3", ok)); rows += r
    ok, r = gate_g4(panes, alpha); gates.append(("G4", ok)); rows += r
    ok, r = gate_g5(c1, c2); gates.append(("G5", ok)); rows += r
    digest = hashlib.sha256("\n".join(rows).encode()).hexdigest()[:16]
    return gates, rows, digest, ptxt


def main(argv):
    panes = u.load_panes()
    alpha = u.load_alpha()
    gates, rows, digest, ptxt = evaluate(panes, alpha)
    os.makedirs(EVID, exist_ok=True)
    with open(PATH_EVID, "w", encoding="utf-8") as f:
        f.write(ptxt)
    with open(EVID_PATH, "w") as f:
        for g, o in gates:
            f.write("%s %s\n" % (g, "PASS" if o else "FAIL"))
        f.write("\n".join(rows) + "\ndigest %s\n" % digest)
    print("\n".join(rows))
    n_ok = sum(1 for _, o in gates if o)
    good = n_ok == len(gates)
    print("PASS B74: %d/%d gates  digest %s" % (n_ok, len(gates), digest)
          if good else "FAIL B74: %d/%d gates  digest %s" % (n_ok, len(gates), digest))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

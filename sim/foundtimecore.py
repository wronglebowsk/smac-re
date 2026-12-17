"""sim.foundtimecore - B111 (slice P58): founding TIMING law from the captured
production state (P58-ANS box capture, evidence/p58_prod.txt pin 9e0f1a60694070c7).

The production state is the boundary BASESNAP stream in the forced-seed capture
(evidence/p58_gdb_a.log, sha16 fcbec079caa07052): 574 base snapshots over 30
boundaries 2151..2180.  The TIMING LAW (timing_law) derives the complete
founding/destroy calendar from the base-presence state alone:

  * boundary year Y is the state after live turn Y-2151 (round = Y-2101,
    year = Y-1); a tile present at Y and absent at Y-1 is a founder at that
    live turn; a tile absent at Y and present at Y-1 is a destroy; a tile
    present both years with a new owner is an owner transfer.
  * n_bases per live turn t (0..29) is len(snapshot 2151+t).

timing_law reads ONLY the snapshot rows (no trace rows, no FOUND* rows).
The captured founder-call chain (AIPOD FUN_0056cdf0 -> PODCALL FUN_0055f650 ->
FOUNDCALL FUN_004cca50 at caller 0x563d8b -> FOUNDRES) and the QUEUE chains are
separate oracles cross-checked by the gates.

Zero box, /proc, gdb or game-binary load: pure text reads of committed evidence.
"""
import hashlib
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P58_PROD = "evidence/p58_prod.txt"
GDB_A = "evidence/p58_gdb_a.log"
GDB_B = "evidence/p58_gdb_b.log"
TRACE_A = "evidence/trace_b82a.jsonl"
TRACE_B = "evidence/trace_b82b.jsonl"
HOOK = "evidence/p58_hook.gdb"
SHARD12 = "ghidra_out/shard_012.c"
SHARD13 = "ghidra_out/shard_013.c"
SHARD14 = "ghidra_out/shard_014.c"
SHARD15 = "ghidra_out/shard_015.c"

PINS = {
    "p58_prod": "9e0f1a60694070c7",
    "hook": "d4c33a22c540d2ce",
    "gdb_a": "fcbec079caa07052",
    "gdb_b": "be82c7d23cdbb472",
    "trace_b82a": "e4bf6767cc3168ec",
    "trace_b82b": "f31ddcfcd3f649be",
    "shard_012.c": "d24d8a7353bbfb21",
    "shard_013.c": "96c24279b0fe7a31",
    "shard_014.c": "f2d37c1231a38f1b",
    "shard_015.c": "fcfcc641560d1d64",
}
YEAR0 = 2151
LIVE0 = 0
EV = ("TIMEHOOK", "LCG_INIT", "BOUNDARY", "BASESNAP", "QUEUE", "AIPOD",
      "PODCALL", "FOUNDCALL", "FOUNDRES", "CRT_SRAND", "LCG_SEED", "LCG_CLIMATE")
BLOCK_RE = re.compile(r"^// ==== (FUN_[0-9A-Fa-f]+) @")


def sha16(rel):
    h = hashlib.sha256()
    with open(os.path.join(ROOT, rel), "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def parse_log(rel):
    out = []
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        for ln in fh:
            toks = ln.split()
            if not toks or toks[0] not in EV:
                continue
            d = {"k": toks[0]}
            for t in toks[1:]:
                if "=" in t:
                    a, b = t.split("=", 1)
                    d[a] = b
            out.append(d)
    return out


def snapshots(ev):
    """Boundary base snapshots: year -> {tile: (index, owner, pop, head, min)}."""
    snap = {}
    for d in ev:
        if d["k"] != "BASESNAP":
            continue
        y = int(d["y"])
        snap.setdefault(y, {})[(int(d["x"]), int(d["y2"]))] = (
            int(d["i"]), int(d["owner"]), int(d["pop"]), int(d["head"]), int(d["min"]))
    return snap


def snap_rows(snap):
    """The ONLY input timing_law sees: per-year list of {i,owner,x,y2}."""
    return {y: [{"i": v[0], "owner": v[1], "xy": t} for t, v in sorted(b.items())]
            for y, b in snap.items()}


def queue_events(ev):
    return [{"y": int(d["y"]), "r": int(d["r"]), "base": int(d["base"]),
             "owner": int(d["owner"]), "item": int(d["item"]),
             "hb": int(d["head_before"]), "min": int(d["min"]),
             "xy": (int(d["bx"]), int(d["by"]))}
            for d in ev if d["k"] == "QUEUE"]


def queue_calendar(qs):
    """Per base per turn QUEUE head_before->item chains + item0 counts."""
    chains = {}
    item0 = []
    links = []
    for e in qs:
        key = (e["y"], e["xy"])
        chains.setdefault(key, []).append((e["hb"], e["item"], e["owner"], e["min"]))
        if e["item"] == 0:
            item0.append((e["y"], e["base"], e["owner"], e["xy"], e["hb"]))
    for key, seq in chains.items():
        for a, b in zip(seq, seq[1:]):
            links.append((a[1], b[0]))
    switch = [t for t in item0 if t[4] != 0]
    return {"events": len(qs), "chains": len(chains), "item0": item0,
            "item0_n": len(item0), "switch_n": len(switch),
            "links": len(links),
            "links_bad": sum(1 for a, b in links if a != b),
            "item0_y2151": [t for t in item0 if t[0] >= YEAR0]}


def founder_chain(ev):
    """Captured founder-call chain AIPOD->PODCALL->FOUNDCALL->FOUNDRES."""
    aip = [d for d in ev if d["k"] == "AIPOD"]
    pod = [d for d in ev if d["k"] == "PODCALL"]
    fc = [d for d in ev if d["k"] == "FOUNDCALL"]
    fr = [d for d in ev if d["k"] == "FOUNDRES"]
    rows = []
    for c, r in zip(fc, fr):
        u, o = int(c["unit"]), int(c["owner"])
        rd, x, y2 = int(c["r"]), int(c["x"]), int(c["y2"])
        a_ok = any(int(a["r"]) == rd and int(a["unit"]) == u and int(a["owner"]) == o
                   and int(a["x"]) == x and int(a["y2"]) == y2 for a in aip)
        p_ok = any(int(a["r"]) == rd and int(a["unit"]) == u and int(a["owner"]) == o
                   and int(a["x"]) == x and int(a["y2"]) == y2 for a in pod)
        rows.append({"y": int(c["y"]), "r": rd, "unit": u, "owner": o,
                     "xy": (x, y2), "result": int(r["result"]),
                     "caller": c.get("caller"), "aipod": a_ok, "podcall": p_ok,
                     "order_ok": int(c["y"]) - 2100 == rd,
                     "res_ok": r["unit"] == c["unit"] and r["r"] == c["r"]})
    return {"aipod": len(aip), "podcall": len(pod), "foundcall": len(fc),
            "foundres": len(fr), "rows": rows}


def parse_prod(rel=P58_PROD):
    """Parse the pinned P58-ANS summary: FOUNDERS table + PER-TURN calendar."""
    txt = open(os.path.join(ROOT, rel), encoding="utf-8").read()
    lines = txt.splitlines()
    founders = []
    cal = {}
    cur = None
    in_cal = False
    in_found = False
    item0 = []
    trans = {}
    drops = []
    for ln in lines:
        s = ln.strip()
        if s.startswith("FOUNDERS"):
            in_found = True
            continue
        if s.startswith("PER-TURN"):
            in_found = False
            in_cal = True
            continue
        if s.startswith("ITEM0"):
            in_cal = False
            item0 = re.findall(r"\((\d+|\d+) (b\d+) (o\d+) \((\d+),(\d+)\) hb(-?\d+)\)", s)
            continue
        if s.startswith("SNAPSHOT TRANSITIONS:"):
            m = re.search(r"counts (\{[^}]*\})", s)
            if m:
                trans = eval(m.group(1), {"__builtins__": {}})
            m = re.search(r"destroy drops (\[[^\]]*\])", s)
            if m:
                drops = eval(m.group(1), {"__builtins__": {}})
            continue
        if in_found and s.startswith("y="):
            m = re.match(r"y=(\d+) r=(\d+) unit=(\d+) owner=(\d+) tile=\((\d+),(\d+)\) "
                         r"result=(\d+) aipod=(\d+) podcall=(\d+) caller=(\S+)", s)
            if m:
                g = m.groups()
                founders.append({"y": int(g[0]), "r": int(g[1]), "unit": int(g[2]),
                                 "owner": int(g[3]), "xy": (int(g[4]), int(g[5])),
                                 "result": int(g[6]), "aipod": int(g[7]),
                                 "podcall": int(g[8]), "caller": g[9]})
            continue
        if in_cal:
            m = re.match(r"y=(\d+) bases=(\d+) queue_events=(\d+)(?: FOUND result=(\d+) "
                         r"unit=(\d+) owner=(\d+) tile=\((\d+),(\d+)\))?$", s)
            if m:
                g = m.groups()
                cur = {"bases": int(g[1]), "qe": int(g[2]), "found": None, "rows": []}
                if g[3] is not None:
                    cur["found"] = {"result": int(g[3]), "unit": int(g[4]),
                                    "owner": int(g[5]), "xy": (int(g[6]), int(g[7]))}
                cal[int(g[0])] = cur
                continue
            m = re.match(r"b(\d+) tile=\((\d+),(\d+)\) owner=(\d+) (.+)$", s)
            if m and cur is not None:
                chain = re.findall(r"(-?\d+)->(-?\d+)", m.group(5))
                cur["rows"].append({"base": int(m.group(1)),
                                    "xy": (int(m.group(2)), int(m.group(3))),
                                    "owner": int(m.group(4)), "chain": chain})
    return {"founders": founders, "cal": cal, "item0": item0,
            "trans": trans, "drops": drops}


def timing_law(rows, years):
    """THE B111 LAW.  Input rows: {year: [{i, owner, xy}, ...]} snapshots only.

    Returns the complete founding/destroy/transfer event calendar and the
    per-live-turn base count series.  Reads no trace rows and no FOUND* rows.
    """
    events = []
    series = []
    prev = None
    for y in years:
        cur = rows[y]
        series.append(len(cur))
        if prev is not None:
            p = {b["xy"]: b for b in prev}
            c = {b["xy"]: b for b in cur}
            for t in sorted(c):
                if t not in p:
                    events.append({"kind": "add", "live": y - YEAR0,
                                   "boundary": y, "round": y - 2101,
                                   "year": y - 1, "owner": c[t]["owner"],
                                   "xy": t, "result": c[t]["i"]})
                elif p[t]["owner"] != c[t]["owner"]:
                    events.append({"kind": "transfer", "live": y - YEAR0,
                                   "boundary": y, "round": y - 2101,
                                   "owner": [p[t]["owner"], c[t]["owner"]],
                                   "xy": t, "result": c[t]["i"]})
            for t in sorted(p):
                if t not in c:
                    events.append({"kind": "drop", "live": y - YEAR0,
                                   "boundary": y, "round": y - 2101,
                                   "year": y - 1, "owner": p[t]["owner"],
                                   "xy": t, "result": None})
        prev = cur
    return {"events": events, "series": series}


def load_trace(rel):
    import json
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def trace_target(rows, series):
    """The pinned 30-row trace target in LIVE year/round labels.

    rows: the 30 turn rows of trace_b82a; series: timing_law live boundary
    counts L[0..29].  A trace row whose n_bases change equals L[t] is attributed
    to live turn t; one that equals L[t+1] (and not L[t]) is the recorded
    one-turn-early misattribution and is attributed to live turn t+1.
    """
    events = []
    for r in rows:
        t = int(r["turn"])
        a = int(r["state_before"]["n_bases"])
        b = int(r["state_after"]["n_bases"])
        if a == b:
            continue
        if series[t] == b:
            live = t
        elif t + 1 < len(series) and series[t + 1] == b and series[t] != b:
            live = t + 1
        else:
            live = None
        events.append({"turn": t, "live": live, "sign": 1 if b > a else -1,
                       "nb": [a, b], "state_after_year": int(r["state_after"]["year"])})
    return events


def law_bytes():
    """Static anchors for the founder-call timing chain in the decoded bytes."""
    def body(rel, name):
        out, on = [], False
        for ln in open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace"):
            m = BLOCK_RE.match(ln)
            if m:
                if on:
                    break
                on = m.group(1) == name
                continue
            if on:
                out.append(ln)
        return "".join(out)

    cdf = body(SHARD14, "FUN_0056cdf0")
    pred = body(SHARD14, "FUN_0055f650")
    sites = []
    for fn in sorted(os.listdir(os.path.join(ROOT, "ghidra_out"))):
        if not (fn.startswith("shard_") and fn.endswith(".c")):
            continue
        rel = os.path.join("ghidra_out", fn)
        for i, ln in enumerate(open(os.path.join(ROOT, rel), encoding="utf-8",
                                    errors="replace"), 1):
            t = ln.strip()
            if "FUN_0055f650(" in t and not t.startswith("undefined4 FUN_0055f650"):
                sites.append("%s:%d" % (fn, i))
    cdf_sites = [i + 1 for i, ln in enumerate(cdf.splitlines())
                 if "FUN_0055f650(param_1)" in ln]
    p = {
        "cdf_calls_pred": "FUN_0055f650(param_1)" in cdf,
        "pred_plan_load": "local_48 = (uint)(byte)(&DAT_0098adb2)" in pred,
        "pred_plan8": "(local_48 == 8)" in pred,
        "pred_ring_loop": "local_30 < 0x19" in pred,
        "pred_ring_tables": "(&DAT_0067850c)" in pred and "(&DAT_00678990)" in pred,
        "pred_founder_call": "FUN_004cca50(param_1,0)" in pred,
        "pred_own_tile": bool(re.search(
            r"local_88[^\n]{0,60}==\s*\([^\n]+\)0x0\)[^\n]+&& \(local_48 == 8\)", pred)),
        "pred_zero_rng": not any(t in pred for t in ("_rand(", "FUN_00625af1", "0x999fa0")),
        "cdf_dispatch_order": pred.find("(local_48 == 8)") >= 0
        and pred.find("FUN_004cca50(param_1,0)") > pred.find("(local_48 == 8)"),
    }
    return {"facts": p, "sites": len(sites), "site_list": sites,
            "cdf_call_lines": len(cdf_sites),
            "shards": len([f for f in os.listdir(os.path.join(ROOT, "ghidra_out"))
                           if f.startswith("shard_") and f.endswith(".c")])}

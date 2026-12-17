#!/usr/bin/env python3
"""P58-ANS gates: forced-seed production calendar + founder-call capture (box n100).

Six Tier-A gates over the two independent 30-turn forced-clock runs (m54b_clean,
tags p58a2/p58b2):
  G0 pins + capture shape: hook sha16, 5 evidence sha16 pins, forced clock
     (0x12345678 = 305419896) at CRT/LCG seed, 15 breakpoints, 1159-event A==B,
     counts (31 boundaries 2151..2180, 574 snapshots, 216 QUEUE, 5 founders)
  G1 run equality: A==B event stream; traces 30 rows 2151..2180, 9 aggregate
     state keys only, canonical turn series equal, deltas at 12,14,16,19,25,28
  G2 founder table + chain: 5 FUN_004cca50 founders with AIPOD -> PODCALL
     (caller 0x56cf17) -> FOUNDCALL (0x563d8b) -> FOUNDRES; result == next
     boundary snapshot index/owner/tile
  G3 production calendar: 30 boundary snapshots, count transitions, 1 destroy,
     4 owner transfers; 216 QUEUE events join snapshots; head reconciliation
     152/153 + 1 completion break at y=2170 (5,11); 21 Colony Pod (item 0)
     choices, 14 switches; item names resolved from sim/ai.py POLICY_ITEMS
  G4 trace attribution: live founder turns round-50 = 12,16,19,25,29 and destroy
     turn 15 vs trace deltas 12,14,16,19,25,28; rows 14/28 state_after.year ==
     event year (one turn early), other 4 rows == event year + 1; boundary
     snapshots 2179=21/2180=22, 2165=19/2166=18
  G5 determinism/digest: two independent canonical blob builds equal and pinned
     (smac-p58prod/1 sha16 + length)

  python3 -u scripts/p58-ans_probe.py            # writes evidence/p58_prod.txt
  P58_NOEVID=1 python3 -u scripts/p58-ans_probe.py   # mutant runs: no write
"""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPECT = {
    "hook_sha16": "d4c33a22c540d2ce",
    "gdb_a_sha16": "fcbec079caa07052",
    "gdb_b_sha16": "be82c7d23cdbb472",
    "trace_a_sha16": "53d98f53832f6b44",
    "trace_b_sha16": "b9283909573a23e8",
    "clock": 0x12345678,
    "events": 1159,
    "boundaries": [2151 + i for i in range(30)],
    "n_boundary": 31,
    "snap_rows": 574,
    "queue_total": 216,
    "queue_run": 212,
    "aipod": 149,
    "podcall": 128,
    "foundcall": 5,
    "foundres": 5,
    "founders": [
        # year, round, unit, owner, x, y, result
        (2162, 62, 62, 6, 20, 48, 18),
        (2166, 66, 61, 1, 48, 26, 18),
        (2169, 69, 55, 1, 43, 25, 19),
        (2175, 75, 75, 5, 27, 25, 20),
        (2179, 79, 85, 1, 46, 30, 21),
    ],
    "trace_deltas": [12, 14, 16, 19, 25, 28],
    "live_founder_turns": [12, 16, 19, 25, 29],
    "live_destroy_turn": 15,
    "destroy_round": 65,
    "snap_counts": {2163: 19, 2165: 19, 2166: 18, 2179: 21, 2180: 22},
    "trans": {2163: 1, 2166: -1, 2167: 1, 2170: 1, 2176: 1, 2180: 1},
    "drops": [(2166, 16, 4, 5)],
    "trans_own": [(2156, 15, 11, 1, 2), (2164, 20, 10, 1, 2),
                  (2167, 12, 6, 5, 2), (2174, 4, 4, 5, 2)],
    "n_first": 153,
    "first_bad": [(2170, (5, 11), 130, 135)],
    "item0": 21,
    "item0_switch": 14,
    "item2": 19,
    "blob_sha16": "aa1e59b6acb68ae4",
    "blob_len": 1410,
}
EV = ("TIMEHOOK", "LCG_INIT", "BOUNDARY", "BASESNAP", "QUEUE", "AIPOD",
      "PODCALL", "FOUNDCALL", "FOUNDRES", "CRT_SRAND", "LCG_SEED", "LCG_CLIMATE")
STATE_KEYS = ["bases_ours", "cur_player", "mode_flags", "n_bases", "player",
              "turn_flags", "turn_no", "units_ours", "year"]


def sha16(rel):
    with open(os.path.join(ROOT, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def parse_log(rel):
    ev = []
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        for ln in f:
            toks = ln.split()
            if not toks or toks[0] not in EV:
                continue
            d = {"k": toks[0]}
            for t in toks[1:]:
                if "=" in t:
                    a, b = t.split("=", 1)
                    d[a] = b
            ev.append(d)
    return ev


def load_trace(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def canon_trace(rows):
    out = []
    for r in rows[1:]:
        sb, sa = r["state_before"], r["state_after"]
        out.append((r["turn"], r["year_before"], r["year_after"], sb["year"],
                    sb["n_bases"], sa["year"], sa["n_bases"],
                    tuple(r.get("delta", {}).get("n_bases", []))))
    return out


def snapshots(ev):
    snap = {}
    for d in ev:
        if d["k"] != "BASESNAP":
            continue
        y = int(d["y"])
        snap.setdefault(y, []).append({
            "i": int(d["i"]), "owner": int(d["owner"]), "pop": int(d["pop"]),
            "x": int(d["x"]), "y2": int(d["y2"]), "head": int(d["head"]),
            "min": int(d["min"])})
    return snap


def queues(ev):
    q = {}
    for d in ev:
        if d["k"] != "QUEUE":
            continue
        q.setdefault(int(d["y"]), []).append({
            "base": int(d["base"]), "owner": int(d["owner"]),
            "item": int(d["item"]), "hb": int(d["head_before"]),
            "min": int(d["min"]), "x": int(d["bx"]), "y2": int(d["by"])})
    return q


def event_stream(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return [l.strip() for l in f if l.split() and l.split()[0] in EV]


def g0():
    pins = {k: sha16(v) for k, v in (
        ("hook_sha16", "evidence/p58_hook.gdb"), ("gdb_a_sha16", "evidence/p58_gdb_a.log"),
        ("gdb_b_sha16", "evidence/p58_gdb_b.log"), ("trace_a_sha16", "evidence/trace_p58a.jsonl"),
        ("trace_b_sha16", "evidence/trace_p58b.jsonl"))}
    hook = open(os.path.join(ROOT, "evidence/p58_hook.gdb"), encoding="utf-8").read()
    nbp = hook.count("break *0x")
    nforce = hook.count("set $eax = 0x12345678")
    ea, eb = event_stream("evidence/p58_gdb_a.log"), event_stream("evidence/p58_gdb_b.log")
    cnt = {}
    for l in ea:
        cnt[l.split()[0]] = cnt.get(l.split()[0], 0) + 1
    clock = "0x%08x" % EXPECT["clock"]
    forced = (hook.count("break *0x5804b6") == 1 and hook.count("break *0x5804c7") == 1
              and hook.count("break *0x5b0a01") == 1 and nforce >= 3)
    seed_ok = all(any(n in l for l in ea) for n in (
        "TIMEHOOK site=5804b6 forced=%s" % clock,
        "CRT_SRAND state=%s (%d)" % (clock, EXPECT["clock"]),
        "LCG_INIT state0x999fa0=%s (%d)" % (clock, EXPECT["clock"]),
        "LCG_SEED call=625ad4 arg=%s (%d)" % (clock, EXPECT["clock"]),
        "BOUNDARY t=0 year=0 round=0 crt=%s" % clock))
    bnd = sorted(set(int(d["year"]) for d in parse_log("evidence/p58_gdb_a.log")
                     if d["k"] == "BOUNDARY" and d.get("src") == "yearstore"))
    ok = (pins == {k: EXPECT[k] for k in pins}
          and nbp == 15 and forced and seed_ok
          and len(ea) == len(eb) == EXPECT["events"] and ea == eb
          and cnt.get("BOUNDARY") == EXPECT["n_boundary"] and cnt.get("BASESNAP") == EXPECT["snap_rows"]
          and cnt.get("QUEUE") == EXPECT["queue_total"] and cnt.get("AIPOD") == EXPECT["aipod"]
          and cnt.get("PODCALL") == EXPECT["podcall"] and cnt.get("FOUNDCALL") == EXPECT["foundcall"]
          and cnt.get("FOUNDRES") == EXPECT["foundres"] and bnd == EXPECT["boundaries"])
    return ok, ("pins %s; bps %d forced %s seed %s; events A/B %d/%d eq %s; BOUNDARY %d "
                "BASESNAP %d QUEUE %d AIPOD %d PODCALL %d FOUNDCALL %d FOUNDRES %d years %d..%d"
                % (",".join("%s=%s" % (k.split("_")[0], v) for k, v in pins.items()),
                   nbp, forced, seed_ok, len(ea), len(eb), ea == eb,
                   cnt.get("BOUNDARY", 0), cnt.get("BASESNAP", 0), cnt.get("QUEUE", 0),
                   cnt.get("AIPOD", 0), cnt.get("PODCALL", 0), cnt.get("FOUNDCALL", 0),
                   cnt.get("FOUNDRES", 0), bnd[0] if bnd else 0, bnd[-1] if bnd else 0))


def g1():
    ta, tb = load_trace("evidence/trace_p58a.jsonl"), load_trace("evidence/trace_p58b.jsonl")
    ca, cb = canon_trace(ta), canon_trace(tb)
    hdr = ta[0]
    keys_ok = all(sorted(r["state_before"]) == STATE_KEYS and
                  sorted(r["state_after"]) == STATE_KEYS for r in ta[1:] + tb[1:])
    years = [r["year_after"] for r in ta[1:]]
    deltas = [r["turn"] for r in ta[1:] if "n_bases" in r.get("delta", {})]
    deltas_b = [r["turn"] for r in tb[1:] if "n_bases" in r.get("delta", {})]
    ok = (len(ca) == len(cb) == 30 and ca == cb and keys_ok
          and hdr["type"] == "start" and hdr["state"]["year"] == 2150
          and hdr["state"]["n_bases"] == 18 and hdr["state"]["player"] == 3
          and years == [2151 + i for i in range(30)]
          and [r["turn"] for r in ta[1:]] == list(range(30))
          and deltas == deltas_b == EXPECT["trace_deltas"]
          and ta[0]["seed"] != tb[0]["seed"] and ta[0]["state"]["pid"] != tb[0]["state"]["pid"])
    return ok, ("A==B canonical turns %d/%d eq %s; 9-key state only %s; header y2150 n18 p3; "
                "years %d..%d; deltas %s; independent runs seeds/pid differ %s"
                % (len(ca), len(cb), ca == cb, keys_ok, years[0], years[-1], deltas,
                   ta[0]["seed"] != tb[0]["seed"] and ta[0]["state"]["pid"] != tb[0]["state"]["pid"]))


def g2():
    ev = parse_log("evidence/p58_gdb_a.log")
    snap = snapshots(ev)
    fc = [d for d in ev if d["k"] == "FOUNDCALL"]
    fr = [d for d in ev if d["k"] == "FOUNDRES"]
    aip = [d for d in ev if d["k"] == "AIPOD"]
    pod = [d for d in ev if d["k"] == "PODCALL"]
    rows = []
    chain_ok = True
    order_ok = True
    snap_ok = True
    for c, r in zip(fc, fr):
        row = (int(r["y"]), int(r["r"]), int(r["unit"]), int(c["owner"]),
               int(c["x"]), int(c["y2"]), int(r["result"]))
        rows.append(row)
        y, rd, u, ow, x, y2, res = row
        aips = [d for d in aip if int(d["r"]) == rd and int(d["unit"]) == u
                and int(d["owner"]) == ow and int(d["plan"]) == 8
                and int(d["x"]) == x and int(d["y2"]) == y2]
        pods = [d for d in pod if int(d["r"]) == rd and int(d["unit"]) == u
                and int(d["owner"]) == ow and int(d["x"]) == x and int(d["y2"]) == y2
                and d.get("caller") == "0x0056cf17"]
        chain_ok = chain_ok and bool(aips) and bool(pods) and len(aips) >= 1
        chain_ok = chain_ok and c.get("caller") == "0x00563d8b" and c.get("nameptr") == "0x00000000"
        ci, ri = ev.index(c), ev.index(r)
        ai = [ev.index(d) for d in aips]
        pi = [ev.index(d) for d in pods]
        order_ok = order_ok and bool(ai) and bool(pi) and min(ai) < max(pi) < ci and ri == ci + 1
        nxt = snap.get(y + 1, [])
        hit = [s for s in nxt if s["i"] == res]
        snap_ok = snap_ok and len(hit) == 1 and hit[0]["owner"] == ow and hit[0]["x"] == x and hit[0]["y2"] == y2
        snap_ok = snap_ok and int(r["unit"]) == int(c["unit"]) and int(r["r"]) == int(c["r"])
    # every PODCALL traces to an AIPOD of the same round+unit; all callers 0x56cf17
    apk = set((int(d["r"]), int(d["unit"])) for d in aip)
    pod_ok = all((int(d["r"]), int(d["unit"])) in apk for d in pod) and \
             all(d.get("caller") == "0x0056cf17" for d in pod)
    years_ok = all(y - 2100 == rd for y, rd, *_ in rows)
    ok = (rows == EXPECT["founders"] and len(fc) == EXPECT["foundcall"] and len(fr) == EXPECT["foundres"]
          and chain_ok and order_ok and snap_ok and pod_ok and years_ok)
    return ok, ("founders %s; AIPOD->PODCALL->FOUNDCALL(0x563d8b)->FOUNDRES chain %s order %s; "
                "result==next snapshot index/owner/tile %s; %d PODCALL all in %d AIPOD r/u %s; round==year-2100 %s"
                % (rows, chain_ok, order_ok, snap_ok, len(pod), len(aip), pod_ok, years_ok))


def prod_model(ev):
    snap = snapshots(ev)
    q = queues(ev)
    years = sorted(snap)
    counts = {y: len(snap[y]) for y in years}
    trans = {y: counts[y] - counts[y - 1] for y in years[1:] if counts[y] != counts[y - 1]}
    # owner transfers: same tile present both years, owner differs
    trans_own = []
    for y in years[1:]:
        b = {(s["x"], s["y2"]): s["owner"] for s in snap[y - 1]}
        a = {(s["x"], s["y2"]): s["owner"] for s in snap[y]}
        for t in sorted(set(a) & set(b)):
            if a[t] != b[t]:
                trans_own.append((y, t[0], t[1], b[t], a[t]))
    # destroy: tile present year-1 absent year (exclude founder adds)
    drops = []
    for y in years[1:]:
        b = {(s["x"], s["y2"]): s["owner"] for s in snap[y - 1]}
        a = {(s["x"], s["y2"]): s["owner"] for s in snap[y]}
        for t in sorted(set(b) - set(a)):
            drops.append((y, t[0], t[1], b[t]))
    # queue joins + head reconciliation by tile
    bad_join = []
    first_bad = []
    chain_bad = []
    n_first = n_chain = n_run = n_chg = n_unc = 0
    item0 = []
    item_counts = {}
    for y in sorted(q):
        for d in q[y]:
            item_counts[d["item"]] = item_counts.get(d["item"], 0) + 1
            if y >= 2151:
                n_run += 1
                if d["hb"] != d["item"]:
                    n_chg += 1
                else:
                    n_unc += 1
                if d["item"] == 0:
                    item0.append((y, d["base"], d["owner"], d["x"], d["y2"], d["hb"]))
        # join: y>=2151 -> boundary snapshot of the same year; y=2150 (pre-boundary load calls) -> snapshot 2151
        tsnap = snap.get(y, []) if y >= 2151 else snap.get(years[0], [])
        for d in q[y]:
            if not any(s["owner"] == d["owner"] and s["x"] == d["x"] and s["y2"] == d["y2"]
                       for s in tsnap):
                bad_join.append((y, (d["x"], d["y2"]), d["item"]))
        if y < 2151:
            continue
        bytile = {}
        for d in q[y]:
            key = (d["x"], d["y2"])
            if key not in bytile:
                bytile[key] = []
            bytile[key].append(d)
        sh = {(s["x"], s["y2"]): s["head"] for s in snap.get(y, [])}
        for key, evs in bytile.items():
            n_first += 1
            if sh.get(key) != evs[0]["hb"]:
                first_bad.append((y, key, sh.get(key), evs[0]["hb"]))
            for x, z in zip(evs, evs[1:]):
                n_chain += 1
                if x["item"] != z["hb"]:
                    chain_bad.append((y, key, x["item"], z["hb"]))
    rounds = {int(d["year"]): int(d["round"]) for d in ev
              if d["k"] == "BOUNDARY" and d.get("src") == "yearstore"}
    drop_round = rounds.get(drops[0][0], 0) - 1 if drops else 0
    ai = open(os.path.join(ROOT, "sim/ai.py"), encoding="utf-8").read()
    policy = 'POLICY_ITEMS = {0: "Colony Pod", 2: "Scout Patrol"}' in ai
    model = {
        "years": years, "counts": counts, "trans": trans, "trans_own": trans_own,
        "drops": drops, "bad_join": bad_join, "first_bad": first_bad, "n_first": n_first,
        "n_chain": n_chain, "chain_bad": chain_bad, "n_run": n_run, "n_chg": n_chg,
        "n_unc": n_unc, "item0": item0, "item_counts": item_counts, "policy": policy,
        "destroy_round": drop_round,
        "q_total": sum(len(v) for v in q.values()), "q_2150": len(q.get(2150, []))}
    return model, snap, q


def g3():
    ev = parse_log("evidence/p58_gdb_a.log")
    m, snap, q = prod_model(ev)
    ok = (m["years"] == EXPECT["boundaries"]
          and sum(m["counts"].values()) == EXPECT["snap_rows"]
          and m["counts"][2151] == 18 and m["counts"][2180] == 22
          and m["trans"] == EXPECT["trans"]
          and all(m["counts"][y] == v for y, v in EXPECT["snap_counts"].items())
          and m["drops"] == EXPECT["drops"] and m["destroy_round"] == EXPECT["destroy_round"]
          and m["trans_own"] == EXPECT["trans_own"]
          and m["q_total"] == EXPECT["queue_total"] and m["q_2150"] == 4
          and m["n_run"] == EXPECT["queue_run"] and not m["bad_join"]
          and m["first_bad"] == EXPECT["first_bad"]
          and m["n_first"] == EXPECT["n_first"] and m["n_chain"] == 59 and not m["chain_bad"]
          and len(m["item0"]) == EXPECT["item0"]
          and sum(1 for e in m["item0"] if e[5] != 0) == EXPECT["item0_switch"]
          and m["item_counts"].get(2) == EXPECT["item2"] and m["policy"])
    return ok, ("%d snapshots over %d boundaries %d..%d; counts 18->22 trans %s; destroy r%d %s at boundary %d; "
                "owner transfers %s; QUEUE %d (%d y2150 + %d run) all %d join boundary snapshots (bad %d); "
                "heads %d/%d match, break %s; intra-year chains %d bad %d; item0 Colony Pod %d (switch %d); "
                "item2 %d; POLICY %s"
                % (sum(m["counts"].values()), len(m["years"]), m["years"][0], m["years"][-1],
                   m["trans"], m["destroy_round"], m["drops"], (m["drops"][0][0] if m["drops"] else 0),
                   m["trans_own"], m["q_total"], m["q_2150"], m["n_run"], m["q_total"],
                   len(m["bad_join"]), m["n_first"] - len(m["first_bad"]), m["n_first"],
                   m["first_bad"], m["n_chain"], len(m["chain_bad"]), len(m["item0"]),
                   sum(1 for e in m["item0"] if e[5] != 0), m["item_counts"].get(2, 0), m["policy"]))


def g4():
    ev = parse_log("evidence/p58_gdb_a.log")
    m, snap, q = prod_model(ev)
    ta = load_trace("evidence/trace_p58a.jsonl")
    tb = load_trace("evidence/trace_p58b.jsonl")
    fc = [d for d in ev if d["k"] == "FOUNDCALL"]
    live_found = [int(d["r"]) - 50 for d in fc]
    # destroy: boundary 2165 has base, 2166 lacks it; round 65 = boundary year-1? boundary y=2166 follows round 65
    drops = m["drops"]
    drop_y = drops[0][0] if drops else 0
    live_destr = drop_y - 1 - 2100 - 50
    deltas = [r["turn"] for r in ta[1:] if "n_bases" in r.get("delta", {})]
    deltas_b = [r["turn"] for r in tb[1:] if "n_bases" in r.get("delta", {})]
    sa_years = {r["turn"]: r["state_after"]["year"] for r in ta[1:]}
    founder_years = [int(d["y"]) for d in fc]
    norm = []
    early = []
    for r in ta[1:]:
        if "n_bases" not in r.get("delta", {}):
            continue
        t = r["turn"]
        if t in live_found:
            # event year: normal trace rows read state_after at event year + 1
            norm.append((t, sa_years[t], founder_years[live_found.index(t)]))
        else:
            # early rows read state_after at the event year itself
            ey = founder_years[live_found.index(t + 1)] if t + 1 in live_found else drop_y - 1
            early.append((t, sa_years[t], ey))
    counts = m["counts"]
    sc = EXPECT["snap_counts"]
    ok = (live_found == EXPECT["live_founder_turns"] and live_destr == EXPECT["live_destroy_turn"]
          and deltas == deltas_b == EXPECT["trace_deltas"]
          and early == [(14, 2165, 2165), (28, 2179, 2179)]
          and all(sa == ey for _t, sa, ey in early)
          and norm == [(12, 2163, 2162), (16, 2167, 2166), (19, 2170, 2169), (25, 2176, 2175)]
          and all(sa == ey + 1 for _t, sa, ey in norm)
          and set(deltas) ^ set(live_found + [live_destr]) == {14, 28, 29, 15}
          and all(counts[y] == sc[y] for y in (2165, 2166, 2179, 2180)))
    return ok, ("live founder turns %s destroy turn %d; trace deltas %s; early rows (turn,state_after.year,event.year) %s "
                "state_after.year==event year (one turn early); normal founder rows (turn,state_after.year,event.year) %s "
                "state_after.year==event year+1; boundary 2179=%d 2180=%d, 2165=%d 2166=%d"
                % (live_found, live_destr, deltas, early, norm,
                   counts[2179], counts[2180], counts[2165], counts[2166]))


def build_blob(m, snap, fc_rows):
    blob = {
        "shape": "smac-p58prod/1",
        "founders": [list(r) for r in fc_rows],
        "snap_counts": [[y, m["counts"][y]] for y in m["years"]],
        "trans": [[y, m["trans"][y]] for y in sorted(m["trans"])],
        "drops": [list(d) for d in m["drops"]],
        "trans_own": [list(t) for t in m["trans_own"]],
        "queue_total": m["q_total"], "queue_run": m["n_run"],
        "queue_changed": m["n_chg"], "queue_unchanged": m["n_unc"],
        "item0": [list(e) for e in m["item0"]],
        "item_counts": [[k, m["item_counts"][k]] for k in sorted(m["item_counts"])],
    }
    return json.dumps(blob, sort_keys=True, separators=(",", ":"))


def founder_rows(ev):
    fc = [d for d in ev if d["k"] == "FOUNDCALL"]
    fr = [d for d in ev if d["k"] == "FOUNDRES"]
    return [(int(r["y"]), int(r["r"]), int(r["unit"]), int(c["owner"]),
             int(c["x"]), int(c["y2"]), int(r["result"])) for c, r in zip(fc, fr)]


def g5():
    out = []
    for rel in ("evidence/p58_gdb_a.log", "evidence/p58_gdb_b.log"):
        ev = parse_log(rel)
        m, snap, q = prod_model(ev)
        blob = build_blob(m, snap, founder_rows(ev))
        out.append((blob, hashlib.sha256(blob.encode()).hexdigest()[:16]))
    (ba, da), (bb, db) = out
    ok = (ba == bb and da == db and da == EXPECT["blob_sha16"] and len(ba) == EXPECT["blob_len"])
    return ok, ("runs A/B blobs equal %s; digest %s len %d pin %s/%d" %
                (ba == bb, da, len(ba), EXPECT["blob_sha16"], EXPECT["blob_len"]))


GATES = [("G0", g0), ("G1", g1), ("G2", g2), ("G3", g3), ("G4", g4), ("G5", g5)]


def table_text(ev, snap, q, m):
    out = []
    aip = [d for d in ev if d["k"] == "AIPOD"]
    pod = [d for d in ev if d["k"] == "PODCALL"]
    fc = [d for d in ev if d["k"] == "FOUNDCALL"]
    fr = [d for d in ev if d["k"] == "FOUNDRES"]
    out.append("FOUNDERS (year round unit owner tile result; AIPOD/PODCALL same round+unit; FOUNDCALL 0x563d8b)")
    for (y, rd, u, ow, x, y2, res), c, r in zip(founder_rows(ev), fc, fr):
        na = sum(1 for d in aip if int(d["r"]) == rd and int(d["unit"]) == u)
        npd = sum(1 for d in pod if int(d["r"]) == rd and int(d["unit"]) == u)
        out.append("  y=%d r=%d unit=%d owner=%d tile=(%d,%d) result=%d aipod=%d podcall=%d caller=%s nameptr=%s"
                   % (y, rd, u, ow, x, y2, res, na, npd, c["caller"], c["nameptr"]))
    out.append("PER-TURN PRODUCTION CALENDAR (boundary snapshot bases; QUEUE head_before->item chain per tile; item names: 0 Colony Pod, 2 Scout Patrol else item#N)")
    byq = {}
    for y in q:
        for d in q[y]:
            byq.setdefault((y, d["x"], d["y2"]), []).append(d)
    for y in m["years"]:
        fs = [e for e in founder_rows(ev) if e[0] == y]
        fstr = ""
        if fs:
            fstr = " FOUND result=%d unit=%d owner=%d tile=(%d,%d)" % (
                fs[0][6], fs[0][2], fs[0][3], fs[0][4], fs[0][5])
        out.append("  y=%d bases=%d queue_events=%d%s" % (y, m["counts"][y], len(q.get(y, [])), fstr))
        tiles = sorted(set((d["x"], d["y2"]) for d in q.get(y, [])))
        for t in tiles:
            evs = byq[(y, t[0], t[1])]
            name = lambda it: "Colony Pod" if it == 0 else ("Scout Patrol" if it == 2 else "item#%d" % it)
            seq = "%d" % evs[0]["hb"]
            for e in evs:
                seq += "->%d(%s)" % (e["item"], name(e["item"]))
            d0 = evs[0]
            out.append("    b%d tile=(%d,%d) owner=%d %s" % (d0["base"], t[0], t[1], d0["owner"], seq))
    out.append("QUEUE SUMMARY item counts: " + ", ".join("%d:%d" % (k, m["item_counts"][k])
                                                         for k in sorted(m["item_counts"])))
    out.append("ITEM0 Colony Pod choices (y base owner tile hb): " +
               "; ".join("(%d b%d o%d (%d,%d) hb%d)" % e for e in m["item0"]))
    out.append("SNAPSHOT TRANSITIONS: counts %s; owner transfers %s; destroy drops %s"
               % (m["trans"], m["trans_own"], m["drops"]))
    out.append("HEADS: %d tile-years first-event head_before vs boundary snapshot; breaks %s; intra-year chain %d bad %d; run changed %d unchanged %d (all %d changed/%d unchanged)"
               % (m["n_first"], m["first_bad"], m["n_chain"], len(m["chain_bad"]),
                  m["n_chg"], m["n_unc"], m["n_chg"] + 1, m["n_unc"] + 3))
    return "\n".join(out)


def main():
    out = ["P58-ANS: forced-seed production calendar + founder-call capture (box n100 Wine+gdb; "
           "evidence/p58_gdb_a.log sha16 %s, evidence/trace_p58a.jsonl sha16 %s)"
           % (EXPECT["gdb_a_sha16"], EXPECT["trace_a_sha16"])]
    nok = 0
    for gid, fn in GATES:
        ok, detail = fn()
        nok += bool(ok)
        out.append("%s %-4s %s" % ("ok  " if ok else "FAIL", gid, detail))
    ev = parse_log("evidence/p58_gdb_a.log")
    m, snap, q = prod_model(ev)
    out.append(table_text(ev, snap, q, m))
    body = "\n".join(out) + "\n"
    digest = hashlib.sha256(body.encode()).hexdigest()[:16]
    line = "%s P58-ANS: %d/%d gates  digest %s" % (
        "PASS" if nok == len(GATES) else "FAIL", nok, len(GATES), digest)
    print(body, end="")
    print(line)
    if not os.environ.get("P58_NOEVID"):
        with open(os.path.join(ROOT, "evidence/p58_prod.txt"), "w", encoding="utf-8") as f:
            f.write(body + line + "\n")
    return 0 if nok == len(GATES) else 1


if __name__ == "__main__":
    sys.exit(main())

"""B116 (P73) gates: forced-seed 50-turn production/founder capture (box n100).

Six Tier-A gates over the two independent 50-turn forced-clock runs (m54b_clean,
same P58 hook evidence/p58_hook.gdb sha16 d4c33a22c540d2ce, tags p5850a/p5850b):
  G0 pins + capture shape: hook sha16, both raw capture + both trace sha16 pins,
     15 breakpoints, 5 forced-clock sites, forced clock 0x12345678 seed rows,
     event streams A==B, BOUNDARY 51 (years 2151..2200), event counts pinned
  G1 run equality: traces 50 rows 2151..2200, 9 aggregate state keys only,
     canonical turn series equal, distinct seeds/pids, trace deltas pinned
  G2 founder table + chain: every FOUNDCALL 0x00563d8b nameptr 0 with same-round
     AIPOD(plan 8) -> PODCALL(0x0056cf17) -> FOUNDCALL -> FOUNDRES; result ==
     next boundary snapshot index/owner/tile; round == year - 2100
  G3 production calendar: 51 boundary snapshots, counts/transitions/destroys/
     owner transfers, QUEUE chains join snapshots, head reconciliation, item0
  G4 30t->50t live mapping: P58 founders at LIVE turns 12,16,19,25,29 and the
     r65 destroy at LIVE turn 15 inside the 50-turn window, same owner/tile/
     result as evidence/p58_prod.txt, mapping carries its own derived digest
  G5 determinism/digest: two independent canonical smac-cal50/1 blobs equal,
     sha16 + length pinned

  python3 -u -m sim.cal50                # writes evidence/b116_cal50.txt
  CAL50_NOEVID=1 python3 -u -m sim.cal50 # mutant runs: no write
"""
import hashlib
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPECT = {
    "hook_sha16": "d4c33a22c540d2ce",
    "log_a_sha16": "4d7ec26c3ff5aeaa",
    "log_b_sha16": "65a4cf008fbcce87",
    "trace_a_sha16": "ba1229b18a67a8d1",
    "trace_b_sha16": "9c1cf07d64f25908",
    "p58_prod_sha16": "9e0f1a60694070c7",
    "clock": 0x12345678,
    "events": 2428,
    "n_boundary": 51,
    "snap_rows": 1089,
    "queue_total": 554,
    "aipod": 326,
    "podcall": 273,
    "foundcall": 12,
    "foundres": 12,
    "founders": [
        (2162, 62, 62, 6, 20, 48, 18),
        (2166, 66, 61, 1, 48, 26, 18),
        (2169, 69, 55, 1, 43, 25, 19),
        (2175, 75, 75, 5, 27, 25, 20),
        (2179, 79, 85, 1, 46, 30, 21),
        (2180, 80, 67, 5, 33, 23, 22),
        (2180, 80, 95, 7, 18, 24, 23),
        (2184, 84, 75, 6, 63, 51, 24),
        (2185, 85, 77, 6, 12, 48, 25),
        (2189, 89, 91, 1, 42, 32, 25),
        (2189, 89, 81, 6, 32, 50, 26),
        (2196, 96, 25, 6, 63, 51, 26),
    ],
    "trace_deltas": [12, 14, 16, 19, 25, 28, 30, 34, 35, 36, 38, 39, 40, 46],
    "live_founder_turns": [12, 16, 19, 25, 29],
    "live_destroy_turn": 15,
    "destroy_round": 65,
    "snap_counts": {2163: 19, 2165: 19, 2166: 18, 2179: 21, 2180: 22, 2200: 27},
    "count_first": 18,
    "count_last": 27,
    "trans": {2163: 1, 2166: -1, 2167: 1, 2170: 1, 2176: 1, 2180: 1, 2181: 2,
              2185: 1, 2186: 1, 2188: -1, 2190: 2, 2192: -1, 2197: 1},
    "drops": [(2166, 16, 4, 5), (2188, 63, 51, 6), (2192, 12, 48, 6)],
    "trans_own": [(2156, 15, 11, 1, 2), (2164, 20, 10, 1, 2),
                  (2167, 12, 6, 5, 2), (2174, 4, 4, 5, 2), (2181, 57, 13, 7, 2)],
    "n_first": 356,
    "first_bad": [(2170, (5, 11), 130, 135)],
    "n_chain": 194,
    "queue_run": 550,
    "q_2150": 4,
    "item0": 30,
    "item0_switch": 22,
    "item2": 22,
    "mapping_sha16": "010268e08e132711",
    "blob_sha16": "dcab7782a95a9306",
    "blob_len": 2824,
}
EV = ("TIMEHOOK", "LCG_INIT", "BOUNDARY", "BASESNAP", "QUEUE", "AIPOD",
      "PODCALL", "FOUNDCALL", "FOUNDRES", "CRT_SRAND", "LCG_SEED", "LCG_CLIMATE")
STATE_KEYS = ["bases_ours", "cur_player", "mode_flags", "n_bases", "player",
              "turn_flags", "turn_no", "units_ours", "year"]
LOG_A = "evidence/p58_50t_a.log"
LOG_B = "evidence/p58_50t_b.log"
TRACE_A = "evidence/trace_p58_50t_a.jsonl"
TRACE_B = "evidence/trace_p58_50t_b.jsonl"
P58_PROD = "evidence/p58_prod.txt"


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


def founder_rows(ev):
    fc = [d for d in ev if d["k"] == "FOUNDCALL"]
    fr = [d for d in ev if d["k"] == "FOUNDRES"]
    return [(int(r["y"]), int(r["r"]), int(r["unit"]), int(c["owner"]),
             int(c["x"]), int(c["y2"]), int(r["result"])) for c, r in zip(fc, fr)]


def g0():
    pins = {"hook_sha16": sha16("evidence/p58_hook.gdb"),
            "log_a_sha16": sha16(LOG_A), "log_b_sha16": sha16(LOG_B),
            "trace_a_sha16": sha16(TRACE_A), "trace_b_sha16": sha16(TRACE_B),
            "p58_prod_sha16": sha16(P58_PROD)}
    hook = open(os.path.join(ROOT, "evidence/p58_hook.gdb"), encoding="utf-8").read()
    nbp = hook.count("break *0x")
    nforce = hook.count("set $eax = 0x12345678")
    forced = (nforce == 5 and all(hook.count("break *0x" + a) == 1
                                  for a in ("5804b6", "5804c7", "5804c1",
                                            "5b0a01", "5907f5", "591051"))
              and hook.count("break *0x56cdf0") == 1 and hook.count("break *0x4e5560") == 1
              and hook.count("break *0x4cca50") == 1 and hook.count("break *0x563d8b") == 1)
    ea, eb = event_stream(LOG_A), event_stream(LOG_B)
    cnt = {}
    for l in ea:
        cnt[l.split()[0]] = cnt.get(l.split()[0], 0) + 1
    clock = "0x%08x" % EXPECT["clock"]
    seed_ok = all(any(n in l for l in ea) for n in (
        "TIMEHOOK site=5804b6 forced=%s" % clock,
        "CRT_SRAND state=%s (%d)" % (clock, EXPECT["clock"]),
        "LCG_INIT state0x999fa0=%s (%d)" % (clock, EXPECT["clock"]),
        "LCG_SEED call=625ad4 arg=%s (%d)" % (clock, EXPECT["clock"]),
        "BOUNDARY t=0 year=0 round=0 crt=%s" % clock))
    bnd = sorted(set(int(d["year"]) for d in parse_log(LOG_A)
                     if d["k"] == "BOUNDARY" and d.get("src") == "yearstore"))
    ok = (pins == {k: EXPECT[k] for k in pins}
          and nbp == 15 and forced and seed_ok
          and len(ea) == len(eb) == EXPECT["events"] and ea == eb
          and cnt.get("BOUNDARY") == EXPECT["n_boundary"]
          and cnt.get("BASESNAP") == EXPECT["snap_rows"]
          and cnt.get("QUEUE") == EXPECT["queue_total"]
          and all(cnt.get(k.upper()) == EXPECT[k] for k in
                  ("aipod", "podcall", "foundcall", "foundres"))
          and bnd == [2151 + i for i in range(50)])
    return ok, ("pins %s; bps %d forced %s seed %s; events A/B %d/%d eq %s; BOUNDARY %d "
                "BASESNAP %d QUEUE %d AIPOD %d PODCALL %d FOUNDCALL %d FOUNDRES %d years %d..%d"
                % (",".join("%s=%s" % (k.split("_")[0], v) for k, v in pins.items()),
                   nbp, forced, seed_ok, len(ea), len(eb), ea == eb,
                   cnt.get("BOUNDARY", 0), cnt.get("BASESNAP", 0), cnt.get("QUEUE", 0),
                   cnt.get("AIPOD", 0), cnt.get("PODCALL", 0), cnt.get("FOUNDCALL", 0),
                   cnt.get("FOUNDRES", 0), bnd[0] if bnd else 0, bnd[-1] if bnd else 0))


def g1():
    ta, tb = load_trace(TRACE_A), load_trace(TRACE_B)
    ca, cb = canon_trace(ta), canon_trace(tb)
    hdr = ta[0]
    keys_ok = all(sorted(r["state_before"]) == STATE_KEYS and
                  sorted(r["state_after"]) == STATE_KEYS for r in ta[1:] + tb[1:])
    years = [r["year_after"] for r in ta[1:]]
    deltas = [r["turn"] for r in ta[1:] if "n_bases" in r.get("delta", {})]
    deltas_b = [r["turn"] for r in tb[1:] if "n_bases" in r.get("delta", {})]
    ok = (len(ca) == len(cb) == 50 and ca == cb and keys_ok
          and hdr["type"] == "start" and hdr["state"]["year"] == 2150
          and hdr["state"]["n_bases"] == 18 and hdr["state"]["player"] == 3
          and years == [2151 + i for i in range(50)]
          and [r["turn"] for r in ta[1:]] == list(range(50))
          and deltas == deltas_b == EXPECT["trace_deltas"]
          and ta[0]["seed"] != tb[0]["seed"] and ta[0]["state"]["pid"] != tb[0]["state"]["pid"])
    return ok, ("A==B canonical turns %d/%d eq %s; 9-key state only %s; header y2150 n18 p3; "
                "years %d..%d; deltas %s; independent runs seeds/pid differ %s"
                % (len(ca), len(cb), ca == cb, keys_ok, years[0], years[-1], deltas,
                   ta[0]["seed"] != tb[0]["seed"] and ta[0]["state"]["pid"] != tb[0]["state"]["pid"]))


def g2():
    ev = parse_log(LOG_A)
    snap = snapshots(ev)
    fc = [d for d in ev if d["k"] == "FOUNDCALL"]
    fr = [d for d in ev if d["k"] == "FOUNDRES"]
    aip = [d for d in ev if d["k"] == "AIPOD"]
    pod = [d for d in ev if d["k"] == "PODCALL"]
    rows = founder_rows(ev)
    chain_ok = order_ok = snap_ok = True
    for c, r in zip(fc, fr):
        y, rd, u, ow, x, y2, res = (int(r["y"]), int(r["r"]), int(r["unit"]), int(c["owner"]),
                                    int(c["x"]), int(c["y2"]), int(r["result"]))
        aips = [d for d in aip if int(d["r"]) == rd and int(d["unit"]) == u
                and int(d["owner"]) == ow and int(d["plan"]) == 8
                and int(d["x"]) == x and int(d["y2"]) == y2]
        pods = [d for d in pod if int(d["r"]) == rd and int(d["unit"]) == u
                and int(d["owner"]) == ow and int(d["x"]) == x and int(d["y2"]) == y2
                and d.get("caller") == "0x0056cf17"]
        chain_ok = chain_ok and bool(aips) and bool(pods)
        chain_ok = chain_ok and c.get("caller") == "0x00563d8b" and c.get("nameptr") == "0x00000000"
        ci, ri = ev.index(c), ev.index(r)
        ai = [ev.index(d) for d in aips]
        pi = [ev.index(d) for d in pods]
        order_ok = order_ok and bool(ai) and bool(pi) and max(ai) < min(pi) < ci and ri == ci + 1
        nxt = snap.get(y + 1, [])
        hit = [s for s in nxt if s["i"] == res]
        snap_ok = snap_ok and len(hit) == 1 and hit[0]["owner"] == ow and hit[0]["x"] == x and hit[0]["y2"] == y2
        snap_ok = snap_ok and int(r["unit"]) == int(c["unit"]) and int(r["r"]) == int(c["r"])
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
    trans_own = []
    for y in years[1:]:
        b = {(s["x"], s["y2"]): s["owner"] for s in snap[y - 1]}
        a = {(s["x"], s["y2"]): s["owner"] for s in snap[y]}
        for t in sorted(set(a) & set(b)):
            if a[t] != b[t]:
                trans_own.append((y, t[0], t[1], b[t], a[t]))
    drops = []
    for y in years[1:]:
        b = {(s["x"], s["y2"]): s["owner"] for s in snap[y - 1]}
        a = {(s["x"], s["y2"]): s["owner"] for s in snap[y]}
        for t in sorted(set(b) - set(a)):
            drops.append((y, t[0], t[1], b[t]))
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
    return {
        "years": years, "counts": counts, "trans": trans, "trans_own": trans_own,
        "drops": drops, "bad_join": bad_join, "first_bad": first_bad, "n_first": n_first,
        "n_chain": n_chain, "chain_bad": chain_bad, "n_run": n_run, "n_chg": n_chg,
        "n_unc": n_unc, "item0": item0, "item_counts": item_counts, "policy": policy,
        "destroy_round": drop_round,
        "q_total": sum(len(v) for v in q.values()), "q_2150": len(q.get(2150, []))}


def g3():
    m = prod_model(parse_log(LOG_A))
    ok = (m["years"] == [2151 + i for i in range(50)]
          and sum(m["counts"].values()) == EXPECT["snap_rows"]
          and m["counts"][2151] == EXPECT["count_first"] and m["counts"][2200] == EXPECT["count_last"]
          and m["trans"] == EXPECT["trans"]
          and all(m["counts"][y] == v for y, v in EXPECT["snap_counts"].items())
          and m["drops"] == EXPECT["drops"] and m["destroy_round"] == EXPECT["destroy_round"]
          and m["trans_own"] == EXPECT["trans_own"]
          and m["q_total"] == EXPECT["queue_total"] and m["q_2150"] == EXPECT["q_2150"]
          and m["n_run"] == EXPECT["queue_run"] and not m["bad_join"]
          and m["first_bad"] == EXPECT["first_bad"]
          and m["n_first"] == EXPECT["n_first"] and m["n_chain"] == EXPECT["n_chain"]
          and not m["chain_bad"]
          and len(m["item0"]) == EXPECT["item0"]
          and sum(1 for e in m["item0"] if e[5] != 0) == EXPECT["item0_switch"]
          and m["item_counts"].get(2) == EXPECT["item2"] and m["policy"])
    return ok, ("%d snapshots over %d boundaries %d..%d; counts %d->%d trans %s; destroy r%d %s at boundary %d; "
                "owner transfers %s; QUEUE %d (%d y2150 + %d run) all %d join boundary snapshots (bad %d); "
                "heads %d/%d match, break %s; intra-year chains %d bad %d; item0 Colony Pod %d (switch %d); "
                "item2 %d; POLICY %s"
                % (sum(m["counts"].values()), len(m["years"]), m["years"][0], m["years"][-1],
                   m["counts"][2151], m["counts"][2200], m["trans"], m["destroy_round"], m["drops"],
                   (m["drops"][0][0] if m["drops"] else 0), m["trans_own"], m["q_total"], m["q_2150"],
                   m["n_run"], m["q_total"], len(m["bad_join"]), m["n_first"] - len(m["first_bad"]),
                   m["n_first"], m["first_bad"], m["n_chain"], len(m["chain_bad"]), len(m["item0"]),
                   sum(1 for e in m["item0"] if e[5] != 0), m["item_counts"].get(2, 0), m["policy"]))


def p58_parse():
    import re
    txt = open(os.path.join(ROOT, P58_PROD), encoding="utf-8").read()
    fnd = []
    for mm in re.finditer(r"^  y=(\d+) r=(\d+) unit=(\d+) owner=(\d+) tile=\((\d+),(\d+)\) result=(\d+) aipod=",
                          txt, re.M):
        fnd.append(tuple(int(x) for x in mm.groups()))
    dm = re.search(r"destroy drops \[\((\d+), (\d+), (\d+), (\d+)\)\]", txt)
    drop = tuple(int(x) for x in dm.groups()) if dm else None
    return fnd, drop


def build_mapping(ev):
    rows = founder_rows(ev)
    m = prod_model(ev)
    p_fnd, p_drop = p58_parse()
    map_rows = []
    for (y, rd, u, ow, x, y2, res) in p_fnd:
        hit = [r for r in rows if (r[1], r[2], r[3], r[4], r[5], r[6]) == (rd, u, ow, x, y2, res)]
        live = rd - 50 if hit else None
        map_rows.append({"kind": "found", "live_turn": live, "year": hit[0][0] if hit else None,
                         "round": rd, "owner": ow, "tile": [x, y2], "result": res,
                         "in_50t": bool(hit)})
    d50 = m["drops"][0] if m["drops"] else None
    dlive = (d50[0] - 2151) if d50 else None
    map_rows.append({"kind": "destroy", "live_turn": dlive, "year": d50[0] if d50 else None,
                     "owner": d50[3] if d50 else None, "tile": [d50[1], d50[2]] if d50 else None,
                     "matches_p58": d50 == p_drop})
    lines = []
    for r in map_rows:
        if r["kind"] == "found":
            lines.append("found live=%s year=%s r=%s owner=%s tile=%s result=%s in_50t=%s"
                         % (r["live_turn"], r["year"], r["round"], r["owner"], tuple(r["tile"]),
                            r["result"], r["in_50t"]))
        else:
            lines.append("destroy live=%s year=%s owner=%s tile=%s matches_p58=%s"
                         % (r["live_turn"], r["year"], r["owner"], tuple(r["tile"]), r["matches_p58"]))
    text = "; ".join(lines)
    mdig = hashlib.sha256(json.dumps(map_rows, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16]
    return map_rows, text, mdig


def g4():
    m = prod_model(parse_log(LOG_A))
    rows = founder_rows(parse_log(LOG_A))
    p_fnd, p_drop = p58_parse()
    mrows, mtext, mdig = build_mapping(parse_log(LOG_A))
    found_map = [r for r in mrows if r["kind"] == "found"]
    dest_map = [r for r in mrows if r["kind"] == "destroy"]
    live_found = [r["live_turn"] for r in found_map]
    live_destr = dest_map[0]["live_turn"]
    all_in = all(r["in_50t"] and r["year"] == r["round"] + 2100 and
                 r["live_turn"] == r["year"] - 2150 for r in found_map)
    first5 = rows[:len(p_fnd)]
    sc = EXPECT["snap_counts"]
    ok = (len(p_fnd) == 5 and len(p_drop) == 4
          and live_found == EXPECT["live_founder_turns"]
          and live_destr == EXPECT["live_destroy_turn"]
          and all_in and first5 == p_fnd
          and dest_map[0]["matches_p58"] and m["drops"][0] == p_drop
          and m["counts"][2165] == 19 and m["counts"][2166] == 18
          and m["counts"][2179] == 21 and m["counts"][2180] == 22
          and all(m["counts"][y] == sc[y] for y in (2165, 2166, 2179, 2180))
          and mdig == EXPECT["mapping_sha16"])
    return ok, ("30t->50t live founder turns %s destroy turn %d; mapping %s; digest %s "
                "first5==p58 %s snap 2165=%d 2166=%d 2179=%d 2180=%d"
                % (live_found, live_destr, mtext, mdig, first5 == p_fnd,
                   m["counts"][2165], m["counts"][2166], m["counts"][2179], m["counts"][2180]))


def build_blob(rel):
    ev = parse_log(rel)
    m = prod_model(ev)
    mrows, mtext, mdig = build_mapping(ev)
    blob = {
        "shape": "smac-cal50/1",
        "founders": [list(r) for r in founder_rows(ev)],
        "snap_counts": [[y, m["counts"][y]] for y in m["years"]],
        "trans": [[y, m["trans"][y]] for y in sorted(m["trans"])],
        "drops": [list(d) for d in m["drops"]],
        "trans_own": [list(t) for t in m["trans_own"]],
        "queue_total": m["q_total"], "queue_run": m["n_run"],
        "queue_changed": m["n_chg"], "queue_unchanged": m["n_unc"],
        "item0": [list(e) for e in m["item0"]],
        "item_counts": [[k, m["item_counts"][k]] for k in sorted(m["item_counts"])],
        "mapping": mrows, "mapping_digest": mdig,
    }
    return json.dumps(blob, sort_keys=True, separators=(",", ":"))


def g5():
    out = []
    for rel in (LOG_A, LOG_B):
        blob = build_blob(rel)
        out.append((blob, hashlib.sha256(blob.encode()).hexdigest()[:16]))
    (ba, da), (bb, db) = out
    ok = (ba == bb and da == db and da == EXPECT["blob_sha16"] and len(ba) == EXPECT["blob_len"])
    return ok, ("runs A/B blobs equal %s; digest %s len %d pin %s/%d"
                % (ba == bb, da, len(ba), EXPECT["blob_sha16"], EXPECT["blob_len"]))


GATES = [("G0", g0), ("G1", g1), ("G2", g2), ("G3", g3), ("G4", g4), ("G5", g5)]


def table_text(ev, m):
    out = []
    rows = founder_rows(ev)
    out.append("FOUNDERS (year round unit owner tile result; AIPOD/PODCALL same round+unit; FOUNDCALL 0x563d8b)")
    for (y, rd, u, ow, x, y2, res) in rows:
        out.append("  y=%d r=%d unit=%d owner=%d tile=(%d,%d) result=%d live_turn=%d"
                   % (y, rd, u, ow, x, y2, res, rd - 50))
    mrows, mtext, mdig = build_mapping(ev)
    out.append("30T->50T LIVE MAPPING (P58 founder/destroy rows re-found inside the 50-turn window) digest %s" % mdig)
    out.append("  " + mtext)
    out.append("PER-TURN PRODUCTION CALENDAR (boundary snapshot bases; QUEUE head_before->item chain per tile; item names: 0 Colony Pod, 2 Scout Patrol else item#N)")
    q = queues(ev)
    byq = {}
    for y in q:
        for d in q[y]:
            byq.setdefault((y, d["x"], d["y2"]), []).append(d)
    for y in m["years"]:
        fs = [e for e in rows if e[0] == y]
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
    out.append("HEADS: %d tile-years first-event head_before vs boundary snapshot; breaks %s; intra-year chain %d bad %d; run changed %d unchanged %d"
               % (m["n_first"], m["first_bad"], m["n_chain"], len(m["chain_bad"]),
                  m["n_chg"], m["n_unc"]))
    return "\n".join(out)


def main():
    out = ["B116: forced-seed 50-turn production/founder capture (box n100 Wine+gdb; "
           "%s sha16 %s, %s sha16 %s)" % (LOG_A, sha16(LOG_A), TRACE_A, sha16(TRACE_A))]
    nok = 0
    for gid, fn in GATES:
        ok, detail = fn()
        nok += bool(ok)
        out.append("%s %-4s %s" % ("ok  " if ok else "FAIL", gid, detail))
    ev = parse_log(LOG_A)
    m = prod_model(ev)
    out.append(table_text(ev, m))
    body = "\n".join(out) + "\n"
    digest = hashlib.sha256(body.encode()).hexdigest()[:16]
    line = "%s B116: %d/%d gates  digest %s" % (
        "PASS" if nok == len(GATES) else "FAIL", nok, len(GATES), digest)
    print(body, end="")
    print(line)
    if not os.environ.get("CAL50_NOEVID"):
        with open(os.path.join(ROOT, "evidence/b116_cal50.txt"), "w", encoding="utf-8") as f:
            f.write(body + line + "\n")
    return 0 if nok == len(GATES) else 1


if __name__ == "__main__":
    raise SystemExit(main())

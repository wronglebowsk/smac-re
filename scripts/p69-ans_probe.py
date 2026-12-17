#!/usr/bin/env python3
"""P69-ANS gates: per-visit governor input snapshot capture (box n100, forced clock 0x12345678).

Question answered (P69 blocked_on, B112): the governor FUN_004f6030 reads per-base buildings
(0x95da9c), faction tech/strategy/energy (0x94e7a8 / 0x927a68 / 0x94d828) and player state
DAT_008f0d60 that the P58 capture did not record.  This capture extends the P58 hook
(evidence/p69_hook.gdb, same 15 breakpoints + 5 forced-clock sites) to snapshot, at every
QUEUE visit (0x4e5560):
  - the visited base record (0x130 B @ 0x95da10 + b*0x130) incl. the buildings bitset
    (0x95da9c, 1 bit per building id via FUN_00507410 id>>3 / 1<<(id&7)), flags 0x95da40
    and the 0x95daa4 int;
  - the owner faction record (0x20bc B @ 0x94d434 + o*0x20bc) incl. the 128-entry tech
    table (0x94e7a8 += 0x1374) and energy (0x94d828 += 0x3f4);
  - the owner strategy block (0x59c B @ 0x927a68 + o*0x59c; asm 4fcd58 confirms stride);
  - the "player state" DAT_008f0d60: DAT_008f0d60 is a POINTER variable (asm 4f612f
    loads it, 4f6134 reads [ptr+0x38] == pseudo +0x1c, 4f96a7 [ptr+6] == pseudo [3]) and
    the pointer VALUE is the visited base record address 0x95da10 + b*0x130: its first
    0x130 bytes equal the base record and 0x140 B from it are captured;
  - cross-faction slices (all 8 records at the offsets read by the other-faction loops);
and at every BOUNDARY (0x51f554): player state, all 8 faction records, unit table
(0x933278, n_units @ 0x985af0, stride 0x34); once at y=2151: static item table
(0x984d38, 0xdc4 B) and unit design table (0x98ada8, 512*0x34 B).

Six Tier-A gates over the two independent 30-turn forced-clock runs (m54b_clean, tags p69a/p69b):
  G0 pins + capture shape: hook sha16, log A/B sha16, P58 pins unchanged, 15 bps, forced
     clock 0x12345678 at CRT/LCG seed, raw event streams A==B, token counts, years
  G1 per-visit join: 216 P69 rows join the 216 QUEUE rows in order (y,r,b,owner); decoded
     base record x/y/head/min equal the QUEUE fields; visited (owner,tile) present in the
     year's BASESNAP (212) and in 2151 for the 4 y2150 pre-boundary events
  G2 buildings: printed bld == record 0x8c..0x9c (bitset 8 B + 0x95daa4 int 4 B); flags
     0x95da40 == record +0x30; building ids tested by the governor (FUN_00507410 calls in
     shard) all < 64; bitcount histogram pinned
  G3 faction inputs: frec 0x20bc, stz 0x59c; printed en == frec[0x3f4]; printed strategy
     ints == stz[0],stz[8],stz[12]; 128-word tech table at frec[0x1374] has per-owner
     states and pinned distinct count; owners {1,2,4,5,6,7}; shard stride anchors
  G4 player state + boundary/static: DAT_008f0d60 pointer == 0x95da10+b*0x130 and its first
     0x130 B == brec for all 216 events; P69S 30 rows 2151..2180: fall 8*0x20bc, unit
     nunit*0x34, nunit pinned; P69T 1 row: item 0xdc4, des 0x6800, digests + first design
     types pinned; trap asm anchors present in evidence/p69_playerstate_asm.txt
  G5 determinism/digest: canonical smac-p69inputs/1 blob built from each run equal and
     sha16+length pinned

  python3 -u scripts/p69-ans_probe.py            # writes evidence/p69_inputs.txt
  P69_NOEVID=1 python3 -u scripts/p69-ans_probe.py   # mutant runs: no write
"""
import base64
import hashlib
import json
import os
import re
import struct
import sys
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPECT = {
    "hook_sha16": "3f878986a838392c",
    "gdb_a_sha16": "624e86b3f3594c76",
    "gdb_b_sha16": "cb422e7a22ab51d7",
    "p58_hook_sha16": "d4c33a22c540d2ce",
    "p58_prod_sha16": "9e0f1a60694070c7",
    "clock": 0x12345678,
    "events": 1406,
    "n_boundary": 31,
    "n_snap": 574,
    "n_queue": 216,
    "n_p69": 216,
    "n_p69s": 30,
    "n_p69t": 1,
    "n_aipod": 149,
    "n_podcall": 128,
    "n_foundcall": 5,
    "n_foundres": 5,
    "years": [2151 + i for i in range(30)],
    "owners": {"1": 29, "2": 59, "4": 21, "5": 34, "6": 58, "7": 15},
    "bld_ids": [1, 2, 3, 10, 27, 28, 29, 30, 31, 32, 33],
    "bld_bits_hist": {"0": 43, "1": 83, "2": 33, "3": 19, "4": 36, "5": 2},
    "a4_nonzero": 216,
    "n_tech_tuples": 29,
    "tech_nonzero_words": 247,
    "en_range": [7, 30],
    "strat_nonzero_events": 15,
    "nunit": [67, 70, 73, 72, 71, 73, 73, 71, 76, 75, 76, 73, 68, 74, 76, 73,
              72, 74, 77, 79, 78, 80, 80, 83, 86, 86, 86, 89, 92, 93],
    "nunit_sum": 2316,
    "psp_distinct": 21,
    "ps_event_distinct": 214,
    "ps_boundary_distinct": 30,
    "item_sha16": "c02bdff4b173e72c",
    "des_sha16": "cbea1ba0c79358d5",
    "types16": [8, 9, 3, 7, 9, 10, 11, 12, 1, 7, 4, 3, 4, 7, 0, 0],
    "blob_sha16": "24afd6b99b005234",
    "blob_len": 39514,
}
EV = ("P69", "P69S", "P69T", "TIMEHOOK", "LCG_INIT", "BOUNDARY", "BASESNAP", "QUEUE",
      "AIPOD", "PODCALL", "FOUNDCALL", "FOUNDRES", "CRT_SRAND", "LCG_SEED", "LCG_CLIMATE")
SHARD = os.path.join(ROOT, "ghidra_out", "shard_012.c")


def sha16(rel):
    with open(os.path.join(ROOT, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def s16(b):
    return hashlib.sha256(b).hexdigest()[:16]


def zb(d, k):
    return zlib.decompress(base64.b64decode(d[k]))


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


def event_stream(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return [l.strip() for l in f if l.split() and l.split()[0] in EV]


def shard_text():
    with open(SHARD, encoding="utf-8", errors="replace") as f:
        return f.read()


def bld_ids_from_shard():
    lines = shard_text().splitlines()
    start = next((i for i, l in enumerate(lines)
                  if l.startswith("// ==== FUN_004f6030 @ 0x4f6030")), None)
    if start is None:
        return []
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("// ==== ")),
               len(lines))
    ids = []
    for i in range(start + 1, end):
        if "FUN_00507410" in lines[i]:
            for j in range(max(start + 1, i - 8), i):
                m = re.search(r"local_1c = \(byte \*\)(0x[0-9a-f]+|\d+)", lines[j])
                if m:
                    ids.append(int(m.group(1), 0))
                    break
    return ids


def g0():
    pins = {k: sha16(v) for k, v in (
        ("hook_sha16", "evidence/p69_hook.gdb"), ("gdb_a_sha16", "evidence/p69_gdb_a.log"),
        ("gdb_b_sha16", "evidence/p69_gdb_b.log"))}
    p58 = {k: sha16(v) for k, v in (
        ("p58_hook_sha16", "evidence/p58_hook.gdb"),
        ("p58_prod_sha16", "evidence/p58_prod.txt"))}
    hook = open(os.path.join(ROOT, "evidence/p69_hook.gdb"), encoding="utf-8").read()
    nbp = hook.count("break *0x")
    nforce = hook.count("set $eax = 0x12345678")
    ea, eb = event_stream("evidence/p69_gdb_a.log"), event_stream("evidence/p69_gdb_b.log")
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
    bnd = sorted(set(int(d["year"]) for d in parse_log("evidence/p69_gdb_a.log")
                     if d["k"] == "BOUNDARY" and d.get("src") == "yearstore"))
    ok = (pins == {k: EXPECT[k] for k in pins} and p58 == {k: EXPECT[k] for k in p58}
          and nbp == 15 and forced and seed_ok
          and len(ea) == len(eb) == EXPECT["events"] and ea == eb
          and cnt.get("BOUNDARY") == EXPECT["n_boundary"] and cnt.get("BASESNAP") == EXPECT["n_snap"]
          and cnt.get("QUEUE") == EXPECT["n_queue"] and cnt.get("P69") == EXPECT["n_p69"]
          and cnt.get("P69S") == EXPECT["n_p69s"] and cnt.get("P69T") == EXPECT["n_p69t"]
          and cnt.get("AIPOD") == EXPECT["n_aipod"] and cnt.get("PODCALL") == EXPECT["n_podcall"]
          and cnt.get("FOUNDCALL") == EXPECT["n_foundcall"] and cnt.get("FOUNDRES") == EXPECT["n_foundres"]
          and bnd == EXPECT["years"])
    return ok, ("pins hook=%s a=%s b=%s; p58 hook=%s prod=%s; bps %d forced %s seed %s; events A/B "
                "%d/%d eq %s; BOUNDARY %d BASESNAP %d QUEUE %d P69 %d P69S %d P69T %d AIPOD %d "
                "PODCALL %d FOUNDCALL %d FOUNDRES %d years %d..%d"
                % (pins["hook_sha16"], pins["gdb_a_sha16"], pins["gdb_b_sha16"],
                   p58["p58_hook_sha16"], p58["p58_prod_sha16"], nbp, forced, seed_ok,
                   len(ea), len(eb), ea == eb, cnt.get("BOUNDARY", 0), cnt.get("BASESNAP", 0),
                   cnt.get("QUEUE", 0), cnt.get("P69", 0), cnt.get("P69S", 0), cnt.get("P69T", 0),
                   cnt.get("AIPOD", 0), cnt.get("PODCALL", 0), cnt.get("FOUNDCALL", 0),
                   cnt.get("FOUNDRES", 0), bnd[0] if bnd else 0, bnd[-1] if bnd else 0))


def g1():
    ev = parse_log("evidence/p69_gdb_a.log")
    Q = [d for d in ev if d["k"] == "QUEUE"]
    P = [d for d in ev if d["k"] == "P69"]
    snap = {}
    for d in ev:
        if d["k"] == "BASESNAP":
            snap.setdefault(int(d["y"]), set()).add((int(d["owner"]), int(d["x"]), int(d["y2"])))
    join_bad = []
    for q, d in zip(Q, P):
        br = zb(d, "brec")
        x, y2 = struct.unpack("<hh", br[0:4])
        if (q["y"], q["r"], q["base"]) != (d["y"], d["r"], d["b"]):
            join_bad.append(("key", q["y"], q["base"]))
        if int(q["owner"]) != int(d["o"]) or br[4] != int(d["o"]):
            join_bad.append(("owner", q["y"], q["base"]))
        if (x, y2) != (int(q["bx"]), int(q["by"])):
            join_bad.append(("xy", q["y"], q["base"]))
        if struct.unpack("<i", br[0x50:0x54])[0] != int(q["head_before"]):
            join_bad.append(("head", q["y"], q["base"]))
        if struct.unpack("<i", br[0x40:0x44])[0] != int(q["min"]):
            join_bad.append(("min", q["y"], q["base"]))
    snap_bad = []
    n_join = 0
    for q, d in zip(Q, P):
        yy = int(q["y"])
        key = (int(q["owner"]), int(q["bx"]), int(q["by"]))
        ss = snap.get(yy if yy >= 2151 else 2151, set())
        if key in ss:
            n_join += 1
        else:
            snap_bad.append((yy, key))
    ok = (len(Q) == len(P) == EXPECT["n_queue"] and not join_bad and n_join == EXPECT["n_queue"]
          and not snap_bad)
    return ok, ("%d QUEUE vs %d P69 ordered join (bad %d); decoded brec x/y/head/min/owner == QUEUE; "
                "visited (owner,tile) in year BASESNAP %d/%d (bad %d; 4 y2150 vs 2151)"
                % (len(Q), len(P), len(join_bad), n_join, len(Q), len(snap_bad)))


def g2():
    ev = parse_log("evidence/p69_gdb_a.log")
    P = [d for d in ev if d["k"] == "P69"]
    bad = 0
    hist = {}
    a4 = []
    for d in P:
        br = zb(d, "brec")
        if d["bld"] != br[0x8c:0x9c].hex():
            bad += 1
        bits = br[0x8c:0x94]
        n = sum((b >> k) & 1 for b in bits for k in range(8))
        hist[str(n)] = hist.get(str(n), 0) + 1
        a4.append(struct.unpack("<i", br[0x94:0x98])[0])
        if struct.unpack("<I", br[0x30:0x34])[0] != int(d["bf"], 16):
            bad += 1
    ids = sorted(set(bld_ids_from_shard()))
    sh = shard_text()
    anchors = ["(&DAT_0095da9c)[local_18c + (int)pbVar10 * 0x130]",
               "*param_2 = (int)(param_1 + (param_1 >> 0x1f & 7U)) >> 3;",
               "*param_3 = 1 << ((byte)param_1 & 7);",
               "(&DAT_0095da40)[(int)param_1 * 0x4c]"]
    hanch = all(a in sh for a in anchors)
    ok = (not bad and ids == EXPECT["bld_ids"] and max(ids) < 64 and hanch
          and hist == EXPECT["bld_bits_hist"] and sum(1 for v in a4 if v != 0) == EXPECT["a4_nonzero"])
    return ok, ("bld16 == brec[0x8c:0x9c] and bf == brec[0x30:0x34] for %d events (bad %d); "
                "governor FUN_00507410 building ids %s (max %d < 64); bitset bitcount hist %s; "
                "0x95daa4 int nonzero %d/%d; shard layout anchors %s"
                % (len(P), bad, ids, max(ids) if ids else 0, hist,
                   sum(1 for v in a4 if v != 0), len(a4), hanch))


def g3():
    ev = parse_log("evidence/p69_gdb_a.log")
    P = [d for d in ev if d["k"] == "P69"]
    bad = 0
    owners = {}
    techs = set()
    nz = 0
    ens = []
    strat_nz = 0
    for d in P:
        fr = zb(d, "frec")
        st = zb(d, "stz")
        if len(fr) != 0x20bc or len(st) != 0x59c:
            bad += 1
            continue
        o = int(d["o"])
        owners[str(o)] = owners.get(str(o), 0) + 1
        if fr[0] != 0:  # record base byte is base-owner's 0x94d434 int low byte
            pass
        if struct.unpack("<i", fr[0x3f4:0x3f8])[0] != int(d["en"]):
            bad += 1
        s0, s8, s12 = struct.unpack("<i", st[0:4])[0], struct.unpack("<i", st[8:12])[0], struct.unpack("<i", st[12:16])[0]
        if "%d,%d,%d" % (s0, s8, s12) != d["strat"]:
            bad += 1
        if any((s0, s8, s12)):
            strat_nz += 1
        tw = struct.unpack("<128H", fr[0x1374:0x1474])
        techs.add((o, tw))
        nz += sum(1 for x in tw if x)
        ens.append(int(d["en"]))
    sh = shard_text()
    anchors = ["*(int *)(&DAT_0094d828 + iVar7)",
               "*(int *)(&DAT_00927a68 + (int)pbVar19 * 0x59c)",
               "(int)&DAT_0094e7a8 + (int)(local_14 + (int)pbVar19 * 0x105e) * 2 + 1) &",
               "iVar7 = (int)pbVar19 * 0x20bc;"]
    anch = [a for a in anchors if a in sh]
    asm = open(os.path.join(ROOT, "evidence/p69_playerstate_asm.txt"), encoding="utf-8").read()
    astr = "mov    edx,DWORD PTR [eax*4+0x927a68]" in asm
    ok = (not bad and owners == EXPECT["owners"] and len(techs) == EXPECT["n_tech_tuples"]
          and nz == EXPECT["tech_nonzero_words"] and [min(ens), max(ens)] == EXPECT["en_range"]
          and strat_nz == EXPECT["strat_nonzero_events"] and len(anch) == len(anchors) and astr)
    return ok, ("frec 0x20bc + stz 0x59c for %d events (bad %d); en==frec[0x3f4], strat==stz[0,8,12] "
                "(%d nonzero events); owners %s; distinct (owner,tech128) %d, nonzero tech words %d; "
                "energy %d..%d; shard anchors %d/%d; asm strategy stride %s"
                % (len(P), bad, strat_nz, owners, len(techs), nz, min(ens), max(ens),
                   len(anch), len(anchors), astr))


def g4():
    ev = parse_log("evidence/p69_gdb_a.log")
    P = [d for d in ev if d["k"] == "P69"]
    S = [d for d in ev if d["k"] == "P69S"]
    T = [d for d in ev if d["k"] == "P69T"]
    bad = 0
    psps = set()
    psd = set()
    ptr_ok = 0
    for d in P:
        ps = zb(d, "ps")
        br = zb(d, "brec")
        if len(ps) != 0x140 or not any(ps):
            bad += 1
        psp = int(d["psp"], 16)
        if not (0x950000 <= psp <= 0x960000):
            bad += 1
        # DAT_008f0d60 points AT the visited base record: psp == 0x95da10 + b*0x130 and
        # the first 0x130 bytes of the pointer struct are the base record itself.
        if psp == 0x95da10 + int(d["b"]) * 0x130 and ps[:0x130] == br:
            ptr_ok += 1
        psps.add(psp)
        psd.add(s16(ps))
    syears = []
    sbad = 0
    nun = []
    bpsd = set()
    for d in S:
        syears.append(int(d["y"]))
        f = zb(d, "fall")
        u = zb(d, "unit")
        ps = zb(d, "ps")
        n = int(d["nunit"])
        nun.append(n)
        bpsd.add(s16(ps))
        if len(f) != 8 * 0x20bc or len(u) != n * 0x34 or len(ps) != 0x140:
            sbad += 1
        if not any(ps):
            sbad += 1
        if not (0x950000 <= int(d["psp"], 16) <= 0x960000):
            sbad += 1
    tbad = 0
    if len(T) != 1 or int(T[0]["y"]) != 2151:
        tbad += 1
    it = zb(T[0], "item") if T else b""
    des = zb(T[0], "des") if T else b""
    types = [des[i * 0x34 + 0xa] for i in range(16)] if len(des) >= 16 * 0x34 else []
    if len(it) != 0xdc4 or len(des) != 0x6800:
        tbad += 1
    if s16(it) != EXPECT["item_sha16"] or s16(des) != EXPECT["des_sha16"]:
        tbad += 1
    if types != EXPECT["types16"]:
        tbad += 1
    asm = open(os.path.join(ROOT, "evidence/p69_playerstate_asm.txt"), encoding="utf-8").read()
    aanch = ["mov    eax,ds:0x8f0d60", "mov    eax,DWORD PTR [eax+0x38]",
             "movsx  ecx,BYTE PTR [edx+0x6]", "mov    edx,DWORD PTR [eax*4+0x927a68]"]
    aok = all(a in asm for a in aanch)
    ok = (not bad and 0x950000 <= int(P[0]["psp"], 16) <= 0x960000 and ptr_ok == len(P)
          and len(psps) == EXPECT["psp_distinct"] and len(psd) == EXPECT["ps_event_distinct"]
          and syears == EXPECT["years"] and not sbad
          and len(bpsd) == EXPECT["ps_boundary_distinct"]
          and nun == EXPECT["nunit"] and sum(nun) == EXPECT["nunit_sum"]
          and not tbad and aok)
    return ok, ("DAT_008f0d60 is a POINTER to the visited base record: psp == 0x95da10+b*0x130 and "
                "ps[:0x130]==brec for %d/%d events; ps 0x140 B (%d distinct ptrs; %d distinct event ps "
                "digests); P69S %d boundaries %d..%d fall 8*0x20bc unit nunit*0x34 "
                "(bad %d, %d distinct boundary ps digests); nunit min %d max %d sum %d; P69T %d: item "
                "0xdc4 sha16 %s, des 0x6800 sha16 %s, design types16 %s (bad %d); trap asm anchors %s"
                % (ptr_ok, len(P), len(psps), len(psd), len(S), syears[0] if syears else 0,
                   syears[-1] if syears else 0, sbad, len(bpsd), min(nun) if nun else 0,
                   max(nun) if nun else 0, sum(nun), len(T), s16(it), s16(des), types, tbad, aok))


def canon(rel):
    ev = parse_log(rel)
    rows, bnds, stat = [], [], []
    for d in ev:
        if d["k"] == "P69":
            rows.append([int(d["y"]), int(d["r"]), int(d["b"]), int(d["o"]), d["bld"],
                         int(d["bf"], 16), d["strat"], int(d["en"]), int(d["psp"], 16),
                         s16(zb(d, "brec")), s16(zb(d, "frec")), s16(zb(d, "stz")),
                         s16(zb(d, "ps")), s16(zb(d, "fo"))])
        elif d["k"] == "P69S":
            bnds.append([int(d["y"]), int(d["r"]), int(d["nunit"]), int(d["psp"], 16),
                         s16(zb(d, "ps")), s16(zb(d, "fall")), s16(zb(d, "unit"))])
        elif d["k"] == "P69T":
            stat.append([int(d["y"]), int(d["r"]), s16(zb(d, "item")), s16(zb(d, "des"))])
    blob = {"shape": "smac-p69inputs/1", "events": rows, "boundaries": bnds, "static": stat}
    return json.dumps(blob, sort_keys=True, separators=(",", ":"))


def g5():
    ba, bb = canon("evidence/p69_gdb_a.log"), canon("evidence/p69_gdb_b.log")
    da = hashlib.sha256(ba.encode()).hexdigest()[:16]
    db = hashlib.sha256(bb.encode()).hexdigest()[:16]
    ok = (ba == bb and da == db and da == EXPECT["blob_sha16"] and len(ba) == EXPECT["blob_len"])
    return ok, ("runs A/B canonical smac-p69inputs/1 blobs equal %s; digest %s len %d pin %s/%d"
                % (ba == bb, da, len(ba), EXPECT["blob_sha16"], EXPECT["blob_len"]))


GATES = [("G0", g0), ("G1", g1), ("G2", g2), ("G3", g3), ("G4", g4), ("G5", g5)]


def table_text():
    ev = parse_log("evidence/p69_gdb_a.log")
    P = [d for d in ev if d["k"] == "P69"]
    S = [d for d in ev if d["k"] == "P69S"]
    T = [d for d in ev if d["k"] == "P69T"]
    out = []
    out.append("PER-VISIT INPUT SNAPSHOTS (216 QUEUE visits in order; base record 0x130 B @0x95da10+b*0x130;"
               " owner faction record 0x20bc @0x94d434+o*0x20bc; strategy 0x59c @0x927a68+o*0x59c;"
               " ps = 0x140 B at *(uint*)0x8f0d60 whose pointer == the visited base record address (asm offsets"
               " = 2*pseudocode); bld16 = 8 B buildings bitset + 0x95daa4 int + 4 more B)")
    out.append("  y    r   b  o bld16(bitset8+a4int4) bf         strat       en  tech_nz=[(idx,word..)] psp        ps16")
    for d in P:
        fr = zb(d, "frec")
        ps = zb(d, "ps")
        tw = struct.unpack("<128H", fr[0x1374:0x1474])
        tz = [(i, hex(w)) for i, w in enumerate(tw) if w]
        out.append("  %4s %3s %2d %2d %s 0x%08x %-11s %2s  %s %s %s"
                   % (d["y"], d["r"], int(d["b"]), int(d["o"]), d["bld"], int(d["bf"], 16),
                      d["strat"], d["en"], tz, d["psp"], s16(ps)))
    out.append("BOUNDARY SNAPSHOTS (30 year boundaries 2151..2180; fall = 8 faction records 0x20bc each;"
               " unit = nunit*0x34 B @0x933278; ps = 0x140 B at *(uint*)0x8f0d60)")
    out.append("  y    r  nunit psp        ps16             fall16           unit16")
    for d in S:
        out.append("  %4s %3s %5s %s %s %s %s"
                   % (d["y"], d["r"], d["nunit"], d["psp"], s16(zb(d, "ps")),
                      s16(zb(d, "fall")), s16(zb(d, "unit"))))
    out.append("STATIC TABLES (dumped once at y=2151 boundary): item 0x984d38 0xdc4 B;"
               " unit design 0x98ada8 512*0x34 B (type byte at record +0xa)")
    for d in T:
        it, des = zb(d, "item"), zb(d, "des")
        types = [des[i * 0x34 + 0xa] for i in range(16)]
        out.append("  y=%s r=%s item_sha16=%s len=%d des_sha16=%s len=%d design_types0_15=%s"
                   % (d["y"], d["r"], s16(it), len(it), s16(des), len(des), types))
    return "\n".join(out)


def main():
    out = ["P69-ANS: per-visit governor input snapshot capture (box n100 Wine+gdb; "
           "evidence/p69_hook.gdb sha16 %s; evidence/p69_gdb_a.log sha16 %s, evidence/p69_gdb_b.log sha16 %s)"
           % (EXPECT["hook_sha16"], EXPECT["gdb_a_sha16"], EXPECT["gdb_b_sha16"]),
           "ANSWER P69-ANS: base buildings (0x95da9c bitset + 0x95daa4 int), owner faction record "
           "0x94d434+o*0x20bc (tech 128x16 @+0x1374, energy @+0x3f4, strategy/int tables), owner "
           "strategy block 0x927a68+o*0x59c, cross-faction slices and the DAT_008f0d60 pointer "
           "(base=*(uint*)0x8f0d60 == visited base record 0x95da10+b*0x130, asm field offsets = "
           "2*pseudocode; evidence/p69_playerstate_asm.txt:5-6) are snapshotted at every one of the "
           "216 QUEUE visits, twice equal, pinned below."]
    nok = 0
    for gid, fn in GATES:
        ok, detail = fn()
        nok += bool(ok)
        out.append("%s %-4s %s" % ("ok  " if ok else "FAIL", gid, detail))
    out.append(table_text())
    body = "\n".join(out) + "\n"
    digest = hashlib.sha256(body.encode()).hexdigest()[:16]
    line = "%s P69-ANS: %d/%d gates  digest %s" % (
        "PASS" if nok == len(GATES) else "FAIL", nok, len(GATES), digest)
    print(body, end="")
    print(line)
    if not os.environ.get("P69_NOEVID"):
        with open(os.path.join(ROOT, "evidence/p69_inputs.txt"), "w", encoding="utf-8") as f:
            f.write(body + line + "\n")
    return 0 if nok == len(GATES) else 1


if __name__ == "__main__":
    sys.exit(main())

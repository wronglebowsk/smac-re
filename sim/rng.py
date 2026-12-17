"""sim.rng - rung B83 (slice P41): the original's RNG law (BUILD_SPINE.md B83).

Both clock-seeded LCGs byte-anchored, their srand/reseed sites and the
timeGetTime() seed flow, plus the live-probe numbers (evidence/p29_rng.txt:50-54):
  CRT _rand @ 0x64c6f0 (ghidra_out/shard_023.c:213-220): state*0x343fd + 0x269ec3,
      return (state >> 16) & 0x7fff; srand shard_023.c:195-202; default 1 :4795-4800.
  Game LCG @ ds:0x999fa0 (shard_020.c:15694-15707): state*0x19660d + 0x3c6ef35f,
      draw = ((state & 0xffff)*(hi-lo) >> 16) + lo; wrappers shard_021.c:1-39.
  Seed flow FUN_005804a0 shard_014.c:25938-25941; docs/golden-policy.md.

  python3 -u -m sim.rng  ->  PASS B83: <n>/<n> gates  digest <hex16>
  writes evidence/b83_rng.txt.  Pure text reads; no box, no external process.
"""
import argparse
import hashlib
import json
import os
import re
import sys

from . import rngcore as rc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b83_rng.txt")
PROBE_EV = "evidence/p29_rng.txt"
POLICY_MD = "docs/golden-policy.md"
SCHEMA = "smac-rng/1"
DIGEST_PIN = "3d66ad0dffa70970"
BLOB_BYTES_PIN = 4142

CRT_SEEDS = (1, 0, 12345, 0xffffffff, 0xdeadbeef)
LCG_SEEDS = (1, 0, 0x12345678, 0xffffffff, 0x999fa0)
DRAW_RANGES = ((0, 0x7fff), (0, 1), (10, 100), (100, 10), (0, 0x10000), (5, 5), (1, 6))
POLICY_CLAIMS = (
    "Both are seeded from the wall clock (`timeGetTime`, ms)",
    "Neither RNG state is in the .SAV",
    "DECLARED UNMODELED",
    "3613281997 (load A) and 2381211618 (load B)",
    "3882359551 ms and 3882405436 ms",
    "6 steps",
)
# Gate-local byte constants (independent of the module under test).
B_CRT_MUL, B_CRT_ADD, B_CRT_SHIFT, B_CRT_MASK = 0x343fd, 0x269ec3, 0x10, 0x7fff
B_LCG_MUL, B_LCG_ADD = 0x19660d, 0x3c6ef35f

FORBIDDEN = ("/pro" + "c", "g" + "db", "sub" + "process", "cty" + "pes",
             "programs" + "/", "." + "exe", "wi" + "ne", "sock" + "et")


def rd(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def lines(rel, a, b):
    ls = rd(rel).splitlines()
    return "\n".join(ls[a - 1:b])


def _sh(name, a, b):
    return lines("ghidra_out/" + name, a, b)


def _exp_crt(seed, n=3):
    s, row = seed & 0xffffffff, []
    for _ in range(n):
        s = (s * B_CRT_MUL + B_CRT_ADD) & 0xffffffff
        row.append((s, (s >> B_CRT_SHIFT) & B_CRT_MASK))
    return row


def _exp_lcg_states(seed, n=3):
    s, row = seed & 0xffffffff, []
    for _ in range(n):
        s = (s * B_LCG_MUL + B_LCG_ADD) & 0xffffffff
        row.append(s)
    return row


def _exp_lcg_draw(seed, lo, hi):
    if hi < lo:
        lo, hi = hi, lo
    s = (seed * B_LCG_MUL + B_LCG_ADD) & 0xffffffff
    return s, (((s & 0xffff) * (hi - lo)) >> 16) + lo


def _exp_crt_inverse(state):
    return ((state - B_CRT_ADD) * pow(B_CRT_MUL, -1, 1 << 32)) & 0xffffffff


def _exp_lcg_inverse(state):
    return ((state - B_LCG_ADD) * pow(B_LCG_MUL, -1, 1 << 32)) & 0xffffffff


def crt_vectors():
    out = []
    for seed in CRT_SEEDS:
        r = rc.CrtRand(seed)
        steps = []
        for _ in range(3):
            o = r.rand()
            steps.append({"state": r.state, "out": o})
        out.append({"seed": seed, "steps": steps})
    return out


def lcg_vectors():
    seeds, draws = [], []
    for seed in LCG_SEEDS:
        g = rc.GameLcg(seed)
        seeds.append({"seed": seed, "states": [g.step(), g.step(), g.step()]})
        for lo, hi in DRAW_RANGES:
            d = rc.GameLcg(seed)
            o = d.draw(lo, hi)
            draws.append({"seed": seed, "lo": lo, "hi": hi, "state": d.state, "out": o})
    return {"seeds": seeds, "draws": draws}


def probe_measure():
    ev = rd(PROBE_EV)
    loads = {}
    for tag in ("loadA", "loadB"):
        m = re.search(r"^[ \t]*%s: year (\d+) n_bases (\d+) turn (\d+)\s+lcg_999fa0 (\d+)\s+"
                      r"dat_92a380 (\d+)\s+uptime_ms (\d+) \(\+3s same (\d+)\)" % tag, ev, re.M)
        mi = re.search(r"%s: (\d+) inverse steps from (\d+) -> (\d+) ms, ([\d,]+) ms before "
                       r"the HUD read \(uptime (\d+)\)" % tag, ev)
        row = {}
        if m:
            row.update({"year": int(m.group(1)), "n_bases": int(m.group(2)),
                        "turn": int(m.group(3)), "state": int(m.group(4)),
                        "dat": int(m.group(5)), "uptime": int(m.group(6)),
                        "same3s": int(m.group(7))})
        if mi:
            steps = int(mi.group(1))
            row["steps"] = steps
            row["printed_state"] = int(mi.group(2))
            row["printed_clock"] = int(mi.group(3))
            row["printed_before"] = int(mi.group(4).replace(",", ""))
            row["printed_uptime"] = int(mi.group(5))
            if m:
                state, uptime = row["state"], row["uptime"]
                clock = rc.lcg_inverse_n(state, steps)
                row["clock"] = clock
                row["forward"] = rc.lcg_forward_n(clock, steps)
                row["before_ms"] = uptime - clock
        loads[tag] = row
    return loads


def seed_measure():
    out = {}
    p1 = rc.RngPair(rc.scripted_clock([1000, 1007]))
    out["scene1"] = {"calls": list(p1.calls), "crt_state": p1.crt.state,
                     "lcg_state": p1.lcg.state}
    p2 = rc.RngPair(rc.scripted_clock([2000, 2050]))
    out["scene2"] = {"calls": list(p2.calls), "crt_state": p2.crt.state,
                     "lcg_state": p2.lcg.state}
    p3 = rc.RngPair(rc.scripted_clock([1000, 1007]))
    p3.clock_fn = rc.scripted_clock([3000])
    t = p3.reseed_lcg()
    out["reseed"] = {"clock": t, "lcg_state": p3.lcg.state}
    p4 = rc.RngPair(rc.scripted_clock([1000, 1007]))
    v = p4.resrand_crt_from_92a380()
    out["dat_92a380"] = {"value": v, "crt_state": p4.crt.state,
                         "lcg_after": p4.lcg.state}
    p5 = rc.RngPair(rc.scripted_clock([1000, 1007]))
    p5.clock_fn = rc.scripted_clock([111, 222])
    o, t1, t2 = p5.decision_draw(0, 9)
    out["decision"] = {"out": o, "t1": t1, "t2": t2, "lcg_state": p5.lcg.state}
    return out


def blob_of(art):
    return json.dumps(art, sort_keys=True, separators=(",", ":"))


def digest_of(art):
    return rc.sha16(blob_of(art))


def build_all():
    crt, lcg = crt_vectors(), lcg_vectors()
    probe, seed = probe_measure(), seed_measure()
    art = {
        "schema": SCHEMA,
        "constants": {"crt_mul": rc.CRT_MUL, "crt_add": rc.CRT_ADD,
                      "crt_shift": rc.CRT_SHIFT, "crt_out_mask": rc.CRT_OUT_MASK,
                      "crt_default": rc.CRT_DEFAULT, "lcg_mul": rc.LCG_MUL,
                      "lcg_add": rc.LCG_ADD, "inv_crt": rc.inv_crt(), "inv_lcg": rc.inv_lcg()},
        "crt_vectors": crt, "lcg_vectors": lcg, "probe": probe, "seed_flow": seed,
    }
    return {"crt": crt, "lcg": lcg, "probe": probe, "seed": seed,
            "art": art, "blob": blob_of(art), "digest": digest_of(art)}


def gate_g0():
    t = {
        "srand": _sh("shard_023.c", 195, 202),
        "rand": _sh("shard_023.c", 213, 220),
        "default": _sh("shard_023.c", 4795, 4800),
        "xor": _sh("shard_020.c", 15677, 15690),
        "fn": _sh("shard_020.c", 15694, 15708),
        "step": _sh("shard_021.c", 1, 10),
        "wseed": _sh("shard_021.c", 13, 18),
        "wread": _sh("shard_021.c", 20, 28),
        "wdraw": _sh("shard_021.c", 31, 38),
    }
    anchors_ok = (
        "void FUN_0064c6e0(undefined4 param_1)" in t["srand"]
        and "*(undefined4 *)(iVar1 + 0x14) = param_1;" in t["srand"]
        and "int __cdecl _rand(void)" in t["rand"]
        and "* 0x343fd + 0x269ec3" in t["rand"]
        and ">> 0x10 & 0x7fff" in t["rand"]
        and "void FUN_00651c90(int param_1)" in t["default"]
        and "*(undefined4 *)(param_1 + 0x14) = 1;" in t["default"]
        and "uint FUN_006259da(uint param_1)" in t["xor"]
        and "*in_ECX = *in_ECX ^ param_1;" in t["xor"]
        and "*in_ECX = *in_ECX ^ param_1 ^ uVar1;" in t["xor"]
        and "return param_1 ^ uVar1;" in t["xor"]
        and "int FUN_00625a0f(int param_1,int param_2)" in t["fn"]
        and "if (param_2 < param_1)" in t["fn"]
        and "*in_ECX = *in_ECX * 0x19660d + 0x3c6ef35f;" in t["fn"]
        and "return ((*in_ECX & 0xffff) * (param_2 - param_1) >> 0x10) + param_1;" in t["fn"]
        and "void FUN_00625a89(void)" in t["step"]
        and "*in_ECX = *in_ECX * 0x19660d + 0x3c6ef35f;" in t["step"]
        and "FUN_00625ad4(undefined4 param_1)" in t["wseed"]
        and "FUN_006259da(param_1);" in t["wseed"]
        and "return DAT_00999fa0;" in t["wread"]
        and "FUN_00625af1(undefined4 param_1,undefined4 param_2)" in t["wdraw"]
        and "FUN_00625a0f(param_1,param_2);" in t["wdraw"]
    )
    m1 = re.search(r"\* 0x([0-9a-f]+) \+ 0x([0-9a-f]+)", t["rand"])
    m2 = re.search(r">> 0x([0-9a-f]+) & 0x([0-9a-f]+)", t["rand"])
    m3 = re.search(r"\* 0x([0-9a-f]+) \+ 0x([0-9a-f]+)", t["fn"])
    parsed_ok = bool(m1 and m2 and m3) and (
        (int(m1.group(1), 16), int(m1.group(2), 16)) == (rc.CRT_MUL, rc.CRT_ADD)
        and (int(m2.group(1), 16), int(m2.group(2), 16)) == (rc.CRT_SHIFT, rc.CRT_OUT_MASK)
        and (int(m3.group(1), 16), int(m3.group(2), 16)) == (rc.LCG_MUL, rc.LCG_ADD))
    pins_ok = (rc.CRT_DEFAULT == 1 and rc.CRT_MUL == 0x343fd and rc.CRT_ADD == 0x269ec3
               and rc.CRT_SHIFT == 0x10 and rc.CRT_OUT_MASK == 0x7fff
               and rc.LCG_MUL == 0x19660d and rc.LCG_ADD == 0x3c6ef35f)
    ok = anchors_ok and parsed_ok and pins_ok
    detail = ("anchors shard_023:195-202,213-220,4795-4800 shard_020:15677-15690,"
              "15694-15708 shard_021:1-10,13-18,20-28,31-38 %s; parsed CRT(%#x,%#x,>>%d & %#x) "
              "LCG(%#x,%#x) %s; pins %s" % (anchors_ok, int(m1.group(1), 16) if m1 else 0,
                                            int(m1.group(2), 16) if m1 else 0,
                                            int(m2.group(1), 16) if m2 else 0,
                                            int(m2.group(2), 16) if m2 else 0,
                                            int(m3.group(1), 16) if m3 else 0,
                                            int(m3.group(2), 16) if m3 else 0, parsed_ok, pins_ok))
    return ok, detail


def gate_g1(st):
    rows = st["crt"]
    vec_ok, bad = True, []
    for row in rows:
        exp = _exp_crt(row["seed"])
        got = [(x["state"], x["out"]) for x in row["steps"]]
        if got != exp:
            vec_ok = False
            bad.append(row["seed"])
    d = rc.CrtRand()
    d0 = d.state
    first = d.rand()
    d_ok = (d0 == 1 and first == 41 and d.state == 0x29e2c0)
    r = rc.CrtRand(999)
    r2 = r.srand(12345)
    srand_ok = (r2 is r and r.state == 12345 and r.rand() == _exp_crt(12345, 1)[0][1])
    q = rc.CrtRand(0xdeadbeef)
    outs = [q.rand() for _ in range(1000)]
    range_ok = all(0 <= o <= 0x7fff for o in outs) and len(set(outs)) > 100
    inv_ok = True
    for row in rows:
        for k, x in enumerate(row["steps"]):
            prev = row["seed"] if k == 0 else row["steps"][k - 1]["state"]
            if rc.crt_inverse(x["state"]) != prev or _exp_crt_inverse(x["state"]) != prev:
                inv_ok = False
    pin_ok = (rows[0]["seed"] == 1 and [x["out"] for x in rows[0]["steps"]] == [41, 18467, 6334]
              and rows[1]["steps"][0]["out"] == 38
              and rc.inv_crt() == pow(B_CRT_MUL, -1, 1 << 32) == 0xb9b33155)
    ok = vec_ok and d_ok and srand_ok and range_ok and inv_ok and pin_ok
    detail = ("default state %d first %d/18467/6334; %d seeds x3 vectors %s bad %s; srand %s; "
              "range 1000 draws %s; inverse %s; pin %s"
              % (d0, first, len(rows), vec_ok, bad, srand_ok, range_ok, inv_ok, pin_ok))
    return ok, detail


def gate_g2(st):
    lv = st["lcg"]
    step_ok, bad = True, []
    for row in lv["seeds"]:
        if row["states"] != _exp_lcg_states(row["seed"]):
            step_ok = False
            bad.append(row["seed"])
    draw_ok, bounds_ok = True, True
    for row in lv["draws"]:
        exp = _exp_lcg_draw(row["seed"], row["lo"], row["hi"])
        if (row["state"], row["out"]) != exp:
            draw_ok = False
        lo, hi = sorted((row["lo"], row["hi"]))
        if not (lo <= row["out"] <= hi):
            bounds_ok = False
    by = {(r["seed"], r["lo"], r["hi"]): (r["state"], r["out"]) for r in lv["draws"]}
    swap_ok = all(by[(s, 10, 100)] == by[(s, 100, 10)] for s in LCG_SEEDS)
    deg_ok = all(by[(s, 5, 5)][1] == 5 for s in LCG_SEEDS)
    low16_ok = all(by[(s, 0, 0x10000)] == (by[(s, 0, 0x10000)][0],
                                          by[(s, 0, 0x10000)][0] & 0xffff) for s in LCG_SEEDS)
    step_fn_ok = all(rc.lcg_step(sd) == _exp_lcg_states(sd, 1)[0] for sd in LCG_SEEDS)
    g = rc.GameLcg(0xaaaa)
    old = g.seed(0x1234)
    seed_ok = (old == 0xaaaa and g.state == 0x1234)
    inv_ok = (rc.inv_lcg() == pow(B_LCG_MUL, -1, 1 << 32) == 0xfee058c5)
    for row in lv["seeds"]:
        for k in range(3):
            if _exp_lcg_inverse(row["states"][k]) != (row["seed"] if k == 0 else row["states"][k - 1]):
                inv_ok = False
            if rc.lcg_inverse(row["states"][k]) != (row["seed"] if k == 0 else row["states"][k - 1]):
                inv_ok = False
    for i in range(20):
        s = (i * 2654435761 + 12345) & 0xffffffff
        for n in (1, 6):
            if rc.lcg_forward_n(rc.lcg_inverse_n(s, n), n) != s:
                inv_ok = False
            if rc.lcg_inverse_n(rc.lcg_forward_n(s, n), n) != s:
                inv_ok = False
    ok = (step_ok and draw_ok and bounds_ok and swap_ok and deg_ok and low16_ok
          and step_fn_ok and seed_ok and inv_ok)
    detail = ("seeds %d x3 %s bad %s; draws %d ranges %s bounds %s swap %s deg %s low16 %s; "
              "step-only %s; seed-old %s; inverse ng20x2 + inv %s"
              % (len(lv["seeds"]), step_ok, bad, len(lv["draws"]), draw_ok, bounds_ok,
                 swap_ok, deg_ok, low16_ok, step_fn_ok, seed_ok, inv_ok))
    return ok, detail


def gate_g3(st):
    sf = _sh("shard_014.c", 25938, 25941)
    ng = lines("ghidra_out/shard_013.c", 12763, 12763)
    ld = lines("ghidra_out/shard_014.c", 25092, 25092)
    l2 = lines("ghidra_out/shard_014.c", 25554, 25554)
    l3 = lines("ghidra_out/shard_014.c", 25665, 25665)
    l4 = lines("ghidra_out/shard_014.c", 26008, 26008)
    rcseed = _sh("shard_015.c", 26568, 26569)
    d1 = _sh("shard_015.c", 6817, 6824)
    d2 = _sh("shard_015.c", 7490, 7493)
    a1 = _sh("shard_012.c", 11710, 11711)
    a2 = _sh("shard_012.c", 11769, 11770)
    sres = lines("ghidra_out/shard_013.c", 12539, 12539)
    wrap = _sh("shard_013.c", 20521, 20528)
    i_t1 = sf.find("DVar1 = timeGetTime();")
    i_crt = sf.find("FUN_00530510(DVar1);")
    i_t2 = sf.rfind("DVar1 = timeGetTime();")
    i_lcg = sf.find("FUN_00625ad4(DVar1);")
    anchors_ok = (
        sf.count("timeGetTime()") == 2 and 0 <= i_t1 < i_crt < i_t2 < i_lcg
        and "FUN_005804a0(0,1)" in ng and "FUN_005804a0(1,0)" in ld
        and "FUN_005804a0()" in l2 and "FUN_005804a0()" in l3 and "FUN_005804a0(1,param_2)" in l4
        and "DVar1 = timeGetTime();" in rcseed and "FUN_00625ad4(DVar1);" in rcseed
        and "FUN_00625ad4();" in d1 and "FUN_00625af1();" in d1 and "timeGetTime();" in d1
        and d1.find("FUN_00625ad4();") < d1.find("FUN_00625af1();") < d1.find("timeGetTime();")
        < d1.rfind("FUN_00625ad4();")
        and "FUN_00625ad4();" in d2 and "FUN_00625af1();" in d2 and "timeGetTime();" in d2
        and d2.find("FUN_00625ad4();") < d2.find("FUN_00625af1();") < d2.find("timeGetTime();")
        < d2.rfind("FUN_00625ad4();")
        and "FUN_00625af1(0,0x7fff);" in a1 and "DAT_0092a380 = iVar1 + 1;" in a1
        and "FUN_00625af1(0,0x7fff);" in a2 and "DAT_0092a380 = iVar5 + 1;" in a2
        and "FUN_00530510(DAT_0092a380);" in sres
        and "void FUN_00530510(undefined4 param_1)" in wrap
        and "FUN_0062732a(s_Reseed_to_0069014c,param_1,0,0);" in wrap
        and "FUN_0064c6e0(param_1);" in wrap
    )
    s1, s2, rs, dt, dc = (st["seed"]["scene1"], st["seed"]["scene2"], st["seed"]["reseed"],
                          st["seed"]["dat_92a380"], st["seed"]["decision"])
    exp_v = _exp_lcg_draw(1007, 0, 0x7fff)[1] + 1
    exp_d = _exp_lcg_draw(111, 0, 9)[1]
    model_ok = (
        s1["calls"] == [1000, 1007] and s1["crt_state"] == 1000 and s1["lcg_state"] == 1007
        and s2["calls"] == [2000, 2050] and s2["crt_state"] == 2000 and s2["lcg_state"] == 2050
        and s1["crt_state"] != s2["crt_state"] and s1["lcg_state"] != s2["lcg_state"]
        and rs["clock"] == 3000 and rs["lcg_state"] == 3000
        and 1 <= dt["value"] <= 0x8000 and dt["value"] == exp_v
        and dt["crt_state"] == dt["value"]
        and dc["t1"] == 111 and dc["t2"] == 222 and dc["out"] == exp_d and dc["lcg_state"] == 222
    )
    ok = anchors_ok and model_ok
    detail = ("FUN_005804a0 order %s; callers 5, reseed 26568 + brackets 6817/7490 (call "
              "sequence only), 92a380 x2, 12539, 30510 full fn %s; scene1 clock %s -> crt %d "
              "lcg %d; scene2 crt %d lcg %d; reseed lcg %d; dat_92a380 %d (exp %d) crt %d; "
              "decision %d (exp %d) t %d/%d lcg %d; %s"
              % (anchors_ok, anchors_ok, s1["calls"], s1["crt_state"], s1["lcg_state"],
                 s2["crt_state"], s2["lcg_state"], rs["lcg_state"], dt["value"], exp_v,
                 dt["crt_state"], dc["out"], exp_d, dc["t1"], dc["t2"], dc["lcg_state"],
                 model_ok))
    return ok, detail


def gate_g4(st):
    ev_lines = rd(PROBE_EV).splitlines()
    l50, l51, l53, l54 = (ev_lines[i - 1].strip() for i in (50, 51, 53, 54))
    line_ok = (
        l50.startswith("loadA: year 2150 n_bases 18 turn 0  lcg_999fa0 3613281997  "
                       "dat_92a380 9661  uptime_ms 3882395430 (+3s same 3613281997)")
        and l51.startswith("loadB: year 2150 n_bases 18 turn 0  lcg_999fa0 2381211618  "
                           "dat_92a380 9661  uptime_ms 3882446300 (+3s same 2381211618)")
        and l53.startswith("loadA: 6 inverse steps from 3613281997 -> 3882359551 ms, 35,879 ms "
                           "before the HUD read (uptime 3882395430)")
        and l54.startswith("loadB: 6 inverse steps from 2381211618 -> 3882405436 ms, 40,864 ms "
                           "before the HUD read (uptime 3882446300)")
    )
    pins = {"loadA": (3613281997, 3882359551, 3882395430, 35879),
            "loadB": (2381211618, 3882405436, 3882446300, 40864)}
    ok = line_ok
    parts = []
    for tag, (state, clock, uptime, before) in pins.items():
        d = st["probe"].get(tag, {})
        ok = ok and (
            d.get("state") == state and d.get("printed_state") == state
            and d.get("clock") == clock and d.get("printed_clock") == clock
            and d.get("uptime") == uptime and d.get("printed_uptime") == uptime
            and d.get("same3s") == state and d.get("dat") == 9661
            and d.get("steps") == 6 and d.get("forward") == state
            and d.get("before_ms") == before and d.get("printed_before") == before
            and 0 < clock < uptime and uptime - clock == before
        )
        parts.append("%s %d -> %d (%d steps, %d ms before HUD %d, forward %d)"
                     % (tag, d.get("state", 0), d.get("clock", 0), d.get("steps", 0),
                        d.get("before_ms", 0), d.get("uptime", 0), d.get("forward", 0)))
    ok = ok and st["probe"]["loadA"].get("clock") != st["probe"]["loadB"].get("clock")
    ok = ok and st["probe"]["loadA"].get("state") != st["probe"]["loadB"].get("state")
    detail = ("lines 50/51/53/54 %s; %s; two loads differ %s"
              % (line_ok, "; ".join(parts),
                 st["probe"]["loadA"].get("state") != st["probe"]["loadB"].get("state")))
    return ok, detail


def _save_counts():
    """Record counts for the variable save sections, read from evidence/p29_rng.txt:43."""
    ev = rd(PROBE_EV)
    l43 = ev.splitlines()[42]
    m1 = re.search(r"units 0x[0-9a-f]+\+52\*(\d+)", l43)
    m2 = re.search(r"bases 0x[0-9a-f]+\+304\*(\d+)", l43)
    n_units = int(m1.group(1)) if m1 else 0
    n_bases = int(m2.group(1)) if m2 else 0
    return n_units, n_bases


def _save_spans():
    tbl = lines("SAVE_FORMAT.md", 103, 127)
    if "| offset | size | section | destination |" not in tbl:
        return 0, []
    n_units, n_bases = _save_counts()
    rows, spans = 0, []
    for ln in tbl.splitlines():
        if not ln.startswith("|"):
            continue
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if len(cells) != 4 or cells[0] in ("offset", "---") or set(cells[0]) <= {"-"}:
            continue
        rows += 1
        sz, dst = cells[1], cells[3]
        if sz == "52·n":
            n = 52 * n_units
        elif sz == "304·m":
            n = 304 * n_bases
        elif re.fullmatch(r"[\d,]+", sz):
            n = int(sz.replace(",", ""))
        else:
            continue
        m = re.search(r"`(?:DAT_|0x)([0-9a-f]+)`", dst)
        if m:
            a = int(m.group(1), 16)
            spans.append((a, a + n))
    return rows, spans


def _static_hits():
    hits = []
    for name in ("sim/rng.py", "sim/rngcore.py"):
        src = rd(name)
        for tok in FORBIDDEN:
            if tok in src:
                hits.append(name + ":" + tok)
    return hits


def gate_g5():
    pol = rd(POLICY_MD)
    missing = [c for c in POLICY_CLAIMS if c not in pol]
    n_units, n_bases = _save_counts()
    rows, spans = _save_spans()
    cover = lambda x: any(a <= x < b for a, b in spans)
    ends = [b for a, b in spans if a == 0x927590]
    save_ok = (rows == 23 and len(spans) >= 14 and cover(0x985ab8)
               and not cover(0x999fa0) and not cover(0x92a380) and ends == [0x92a270]
               and n_units == 119 and n_bases == 37
               and (0x933278, 0x934aa4) in spans and (0x95da10, 0x960600) in spans)
    hits = _static_hits()
    ok = not missing and save_ok and not hits
    detail = ("policy claims %d/%d missing %s; SAVE_FORMAT rows %d spans %d counts 52*%d/304*%d "
              "from p29_rng.txt:43 (unit end 0x934aa4 base end 0x960600); covers "
              "985ab8/999fa0/92a380 %s/%s/%s blockB end %s; static token hits %s"
              % (len(POLICY_CLAIMS) - len(missing), len(POLICY_CLAIMS), missing, rows,
                 len(spans), n_units, n_bases, cover(0x985ab8), cover(0x999fa0),
                 cover(0x92a380), hex(ends[0]) if ends else "?", hits))
    return ok, detail


def gate_g6(st, st2):
    blob, digest = st["blob"], st["digest"]
    dec = rc.sha16(blob)
    sha_ok = (digest == dec == DIGEST_PIN and len(blob) == BLOB_BYTES_PIN)
    det_ok = (st2["blob"] == blob and st2["digest"] == digest)
    rt = json.loads(blob)
    shape_ok = (
        rt == st["art"] and rt.get("schema") == SCHEMA
        and set(rt) == {"schema", "constants", "crt_vectors", "lcg_vectors", "probe", "seed_flow"}
        and rt["constants"] == {
            "crt_mul": 0x343fd, "crt_add": 0x269ec3, "crt_shift": 16,
            "crt_out_mask": 0x7fff, "crt_default": 1, "lcg_mul": 0x19660d,
            "lcg_add": 0x3c6ef35f, "inv_crt": 0xb9b33155, "inv_lcg": 0xfee058c5}
        and len(rt["crt_vectors"]) == 5
        and all(set(x) == {"seed", "steps"} and len(x["steps"]) == 3
                and all(set(st_) == {"state", "out"} for st_ in x["steps"])
                for x in rt["crt_vectors"])
        and rt["crt_vectors"][0]["steps"][0] == {"state": 0x29e2c0, "out": 41}
        and len(rt["lcg_vectors"]["seeds"]) == 5
        and all(set(x) == {"seed", "states"} and len(x["states"]) == 3
                for x in rt["lcg_vectors"]["seeds"])
        and rt["lcg_vectors"]["seeds"][0]["states"] == [0x3c88596c, 0x5e8885db, 0x8116017e]
        and len(rt["lcg_vectors"]["draws"]) == 35
        and all(set(x) == {"seed", "lo", "hi", "state", "out"}
                for x in rt["lcg_vectors"]["draws"])
        and set(rt["probe"]) == {"loadA", "loadB"}
        and all({"year", "n_bases", "turn", "state", "dat", "uptime", "same3s", "steps",
                 "clock", "forward", "before_ms", "printed_state", "printed_clock",
                 "printed_before", "printed_uptime"} == set(rt["probe"][t]) for t in ("loadA", "loadB"))
        and rt["probe"]["loadA"]["steps"] == 6 and rt["probe"]["loadB"]["steps"] == 6
        and rt["probe"]["loadA"]["clock"] == 3882359551
        and rt["probe"]["loadB"]["clock"] == 3882405436
        and set(rt["seed_flow"]) == {"scene1", "scene2", "reseed", "dat_92a380", "decision"}
        and rt["seed_flow"]["scene1"] == {"calls": [1000, 1007], "crt_state": 1000,
                                          "lcg_state": 1007}
        and rt["seed_flow"]["scene2"] == {"calls": [2000, 2050], "crt_state": 2000,
                                          "lcg_state": 2050}
        and rt["seed_flow"]["reseed"] == {"clock": 3000, "lcg_state": 3000}
        and set(rt["seed_flow"]["dat_92a380"]) == {"value", "crt_state", "lcg_after"}
        and rt["seed_flow"]["dat_92a380"]["value"] == 12353
        and rt["seed_flow"]["dat_92a380"]["crt_state"] == 12353
        and set(rt["seed_flow"]["decision"]) == {"out", "t1", "t2", "lcg_state"}
        and rt["seed_flow"]["decision"] == {"out": 1, "t1": 111, "t2": 222, "lcg_state": 222}
    )
    ok = det_ok and sha_ok and shape_ok
    detail = ("build1 digest %s build2 digest %s blob identical %s | sha256(blob)[:16] %s pin %s | "
              "artifact %s %d B (pin %d) crt %d lcg %d/%d probe %d shape %s"
              % (digest, st2["digest"], st2["blob"] == blob, dec, DIGEST_PIN,
                 rt.get("schema"), len(blob), BLOB_BYTES_PIN,
                 len(rt.get("crt_vectors", [])),
                 len(rt.get("lcg_vectors", {}).get("seeds", [])),
                 len(rt.get("lcg_vectors", {}).get("draws", [])),
                 len(rt.get("probe", {})), shape_ok))
    return ok, detail


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def evaluate():
    R = Report()
    R.say("B83  sim.rng: the original's RNG law - CRT _rand + game LCG byte-anchored, "
          "srand/reseeds and the")
    R.say("     timeGetTime() seed flow; live probe evidence/p29_rng.txt:50-54 reproduced.")
    R.say("UNMODELED: decision-site arg registers, CRT TLS block, DAT_0092a380 other uses, RNG")
    R.say("consumption order; seed-controlled replay (P40/B82 sim.seedpin). No box, no game binary; "
          "static token guard.")
    st = build_all()
    st2 = build_all()
    checks = [
        ("G0 byte anchors + constants", gate_g0()),
        ("G1 CRT _rand vectors", gate_g1(st)),
        ("G2 game LCG vectors + inverse", gate_g2(st)),
        ("G3 timeGetTime seed flow + reseeds", gate_g3(st)),
        ("G4 live probe parity", gate_g4(st)),
        ("G5 golden policy + save spans + static guard", gate_g5()),
        ("G6 determinism + artifact", gate_g6(st, st2)),
    ]
    for name, (ok, detail) in checks:
        R.gate(name, ok, detail)
    return st["art"], st["digest"], R


def accept(out_path=EVID):
    art, digest, R = evaluate()
    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        R.say("FAIL B83: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc_ = 1
    else:
        R.say("PASS B83: %d/%d gates  digest %s" % (n_ok, n_all, digest))
        rc_ = 0
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return rc_


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.rng")
    ap.add_argument("--out", default=EVID)
    a = ap.parse_args(argv)
    return accept(out_path=a.out)


if __name__ == "__main__":
    sys.exit(main())


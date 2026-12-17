#!/usr/bin/env python3
"""P29-ANS gates: the golden-policy answer re-checked from the cited lines/files.

Six Tier-A gates, one per NAMED ## P29-ANS V row; each reads the cited source
ranges / raw probe lines / trace rows (not whole-file string search):
  G0 smac_play.py:2994 and :3047-3049 carry the harness run seed; smac_state.py exposes no RNG
  G1 the two RNGs' cited line ranges: CRT _rand/srand/default (shard_023.c), LCG 0x999fa0 (shard_020/021)
  G2 FUN_005804a0 (:25938-25941) seeds both RNGs from timeGetTime; new-game :12763 and load :25092 callers
  G3 SAVE_FORMAT.md:103-127 table parsed completely (incl. 52·n/304·m) covers neither 0x999fa0 nor 0x92a380
  G4 evidence/p29_rng.txt raw loadA/loadB lcg+uptime lines: computed inverse-step count == 6 and
     preimage == the printed clock value, within the HUD-read window
  G5 trace_b70_50t sha16/rows/years/start + turns 31-50 + sim/play.py SCORE pins still 30 (not
     ratcheted) + b70 evidence score 5 both modes + policy/queue text

  python3 -u scripts/p29-ans_probe.py        # writes evidence/p29-ans.txt
  P29_NOEVID=1 python3 -u scripts/p29-ans_probe.py   # mutant runs: no evidence write
"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPECT = {
    "trace_sha16": "7e9a0c60b2b30c43",
    "lcg_a": 0x19660d,
    "lcg_c": 0x3c6ef35f,
    "steps": 6,
    "rows": 50,
    "score50": 5,
    "score_m289": 30,
    "block_b_end": 0x92a270,
}


def rd(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def lines(rel, a, b):
    """1-based inclusive line range of a repo file."""
    ls = rd(rel).splitlines()
    return "\n".join(ls[a - 1:b])


def g0():
    sp1 = lines("scripts/smac_play.py", 2994, 2994)
    sp2 = lines("scripts/smac_play.py", 3047, 3049)
    st = rd("scripts/smac_state.py").lower()
    ok = ("run_seed = random.randrange(1 << 31)" in sp1
          and "smac_state.py exposes no game RNG seed" in sp2
          and "0x999fa0" not in st and "0x92a380" not in st
          and "seed" not in st)
    return ok, "smac_play.py:2994 + :3047-3049 seed comment; smac_state has no seed/RNG addr"


def g1():
    b23 = lines("ghidra_out/shard_023.c", 195, 220)
    d1 = lines("ghidra_out/shard_023.c", 4795, 4800)
    b20 = lines("ghidra_out/shard_020.c", 15694, 15708)
    b21 = lines("ghidra_out/shard_021.c", 13, 38)
    ok = ("void FUN_0064c6e0(undefined4 param_1)" in b23
          and "*(undefined4 *)(iVar1 + 0x14) = param_1;" in b23
          and "int __cdecl _rand(void)" in b23
          and "* 0x343fd + 0x269ec3" in b23
          and "*(undefined4 *)(param_1 + 0x14) = 1;" in d1
          and "int FUN_00625a0f(int param_1,int param_2)" in b20
          and "* 0x19660d + 0x3c6ef35f" in b20
          and "void FUN_00625ad4(undefined4 param_1)" in b21
          and "return DAT_00999fa0;" in b21
          and "void FUN_00625af1(undefined4 param_1,undefined4 param_2)" in b21)
    return ok, "shard_023.c:195-220,4795-4800 + shard_020.c:15694-15708 + shard_021.c:13-38"


def g2():
    fn = lines("ghidra_out/shard_014.c", 25930, 25941)
    ng = lines("ghidra_out/shard_013.c", 12763, 12763)
    ld = lines("ghidra_out/shard_014.c", 25092, 25092)
    rc = lines("ghidra_out/shard_015.c", 26568, 26569)
    ok = ("undefined4 FUN_005804a0(int param_1,undefined4 param_2)" in fn
          and "DVar1 = timeGetTime();" in fn
          and "FUN_00530510(DVar1);" in fn
          and "FUN_00625ad4(DVar1);" in fn
          and "FUN_005804a0(0,1)" in ng
          and "FUN_005804a0(1,0)" in ld
          and "DVar1 = timeGetTime();" in rc and "FUN_00625ad4(DVar1);" in rc)
    return ok, "FUN_005804a0 :25938-25941; callers shard_013.c:12763, shard_014.c:25092; reseed :26568-26569"


def g3():
    tbl = lines("SAVE_FORMAT.md", 103, 127)
    if "| offset | size | section | destination |" not in tbl:
        return False, "SAVE_FORMAT.md:103-127 has no section table header"
    rows = 0
    spans = []
    for ln in tbl.splitlines():
        if not ln.startswith("|"):
            continue
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if len(cells) != 4 or cells[0] in ("offset", "---") or set(cells[0]) <= {"-"}:
            continue
        rows += 1
        sz, dst = cells[1], cells[3]
        if sz == "52·n":
            n = 119
        elif sz == "304·m":
            n = 37
        elif re.fullmatch(r"[\d,]+", sz):
            n = int(sz.replace(",", ""))
        else:
            continue
        m = re.search(r"`(?:DAT_|0x)([0-9a-f]+)`", dst)
        if m:
            a = int(m.group(1), 16)
            spans.append((a, a + n))
    cover = lambda x: any(a <= x < b for a, b in spans)
    ends = [b for a, b in spans if a == 0x927590]
    ok = (rows == 23 and len(spans) >= 14 and cover(0x985ab8)
          and not cover(0x999fa0) and not cover(0x92a380)
          and ends == [EXPECT["block_b_end"]])
    return ok, "table rows=%d spans=%d blockB_end=%s covers 0x999fa0/0x92a380=%s/%s" % (
        rows, len(spans), hex(ends[0]) if ends else "?", cover(0x999fa0), cover(0x92a380))


def g4():
    ev = rd("evidence/p29_rng.txt")
    mod = 1 << 32
    a, c = EXPECT["lcg_a"], EXPECT["lcg_c"]
    inv = pow(a, -1, mod)
    raw = {}
    for tag in ("loadA", "loadB"):
        m = re.search(r"%s: year \d+ n_bases \d+ turn \d+\s+lcg_999fa0 (\d+)\s+dat_92a380 \d+"
                      r"\s+uptime_ms (\d+)" % tag, ev)
        if not m:
            return False, "no raw %s line in evidence/p29_rng.txt" % tag
        raw[tag] = (int(m.group(1)), int(m.group(2)))
    ok = True
    detail = []
    for tag, (state, uptime) in raw.items():
        cur, steps, pre = state, 0, None
        while steps < 60:
            cur = ((cur - c) * inv) % mod
            steps += 1
            if uptime - 300000 <= cur <= uptime:
                pre = cur
                break
        mi = re.search(r"%s: (\d+) inverse steps from %d -> (\d+) ms, ([\d,]+) ms before"
                       r" the HUD read \(uptime (\d+)\)" % (tag, state), ev)
        ok = ok and pre is not None and steps == EXPECT["steps"] and mi is not None
        if mi:
            ok = ok and (int(mi.group(1)), int(mi.group(2)), int(mi.group(4))) == (steps, pre, uptime)
        detail.append("%s %d = %d steps past %s" % (tag, state, steps, pre))
    ok = ok and raw["loadA"][0] != raw["loadB"][0]
    return ok, "; ".join(detail)


def g5():
    tb = open(os.path.join(ROOT, "evidence/trace_b70_50t.jsonl"), "rb").read()
    sha = hashlib.sha256(tb).hexdigest()[:16]
    ls = tb.decode().splitlines()
    h = json.loads(ls[0])
    rows = [json.loads(l) for l in ls[1:]]
    ys = [r["year_after"] for r in rows]
    pol = rd("docs/golden-policy.md")
    q = rd("SLICE_QUEUE.md")
    p29 = next((l for l in q.splitlines() if l.startswith("P29 |")), "")
    b70 = rd("evidence/b70_blocked.txt")
    play = rd("sim/play.py")
    pins = dict(re.findall(r"^(SCORE_NEW|SCORE_SAV)\s*=\s*(\d+)", play, re.M))
    b70line = next((l for l in b70.splitlines() if ("sim --new/--sav score %d vs fresh trace" % EXPECT["score50"]) in l), "")
    ok = (sha == EXPECT["trace_sha16"] and len(rows) == EXPECT["rows"]
          and ys[0] == 2151 and ys[-1] == 2200
          and ys[30] == 2181 and len(ys[30:]) == 20
          and h["state"]["year"] == 2150 and h["state"]["n_bases"] == 18
          and h["state"]["player"] == 3
          and pins == {"SCORE_NEW": str(EXPECT["score_m289"]),
                       "SCORE_SAV": str(EXPECT["score_m289"])}
          and b70line != "" and "30/30 vs m289" in b70line
          and "Primary golden stays m289" in pol and "never a regression bar" in pol
          and "DECLARED UNMODELED" in pol
          and "| READY |" in p29 and "B81" in p29 and p29.rstrip().endswith("blocked_on: -"))
    return ok, "sha16 %s rows %d %d..%d tail %d; pins %s; b70 score %d/m289 %d; policy+queue" % (
        sha, len(rows), ys[0], ys[-1], len(ys[30:]), pins, EXPECT["score50"], EXPECT["score_m289"])


GATES = [("G0", g0), ("G1", g1), ("G2", g2), ("G3", g3), ("G4", g4), ("G5", g5)]


def main():
    out = ["P29-ANS: golden policy under the original's clock-seeded RNG (evidence/p29_rng.txt, docs/golden-policy.md)"]
    nok = 0
    for gid, fn in GATES:
        ok, detail = fn()
        nok += bool(ok)
        out.append("%s  %-4s %s" % ("ok  " if ok else "FAIL", gid, detail))
    verdict = "PASS" if nok == len(GATES) else "FAIL"
    body = "\n".join(out) + "\n"
    digest = hashlib.sha256(body.encode()).hexdigest()[:16]
    line = "%s P29-ANS: %d/%d gates  digest %s" % (verdict, nok, len(GATES), digest)
    print(body, end="")
    print(line)
    if not os.environ.get("P29_NOEVID"):
        with open(os.path.join(ROOT, "evidence/p29-ans.txt"), "w", encoding="utf-8") as f:
            f.write(body + line + "\n")
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())

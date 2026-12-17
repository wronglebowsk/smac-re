#!/usr/bin/env python3
"""P29-ANS gates: the golden-policy answer re-checked from committed repo files.

Six Tier-A gates, one per NAMED ## P29-ANS V row:
  G0 trace-header seed is the harness's (smac_play.py) and smac_state exposes no game seed
  G1 the two RNGs' constants exist in the Ghidra exports (CRT 0x343fd / LCG ds:0x999fa0 0x19660d)
  G2 timeGetTime seeds them at FUN_005804a0 and FUN_005804a0 is called at new-game/load paths
  G3 the .SAV section spans (SAVE_FORMAT table) cover neither 0x999fa0 nor 0x92a380
  G4 the two live HUD LCG states equal 6 inverse LCG steps from the clock (evidence numbers)
  G5 trace_b70_50t sha16 + 50 rows + policy text/queue row (m289 30/30 stays primary, score 5)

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
    "stateA": 3613281997,
    "clockA": 3882359551,
    "stateB": 2381211618,
    "clockB": 3882405436,
    "rows": 50,
}


def rd(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def g0():
    sp = rd("scripts/smac_play.py")
    st = rd("scripts/smac_state.py").upper()
    ok = ("run_seed = random.randrange(1 << 31)" in sp
          and "smac_state.py exposes no game RNG seed" in sp
          and "0X999FA0" not in st and "0X92A380" not in st)
    return ok, "seed harness-only + no RNG addr in smac_state"


def g1():
    s23 = rd("ghidra_out/shard_023.c")
    s20 = rd("ghidra_out/shard_020.c")
    s21 = rd("ghidra_out/shard_021.c")
    ok = ("* 0x343fd + 0x269ec3" in s23 and "*(undefined4 *)(param_1 + 0x14) = 1;" in s23
          and "* 0x19660d + 0x3c6ef35f" in s20 and "DAT_00999fa0" in s21)
    return ok, "CRT _rand + LCG 0x999fa0 constants present"


def g2():
    s14 = rd("ghidra_out/shard_014.c")
    s13 = rd("ghidra_out/shard_013.c")
    s15 = rd("ghidra_out/shard_015.c")
    i = s14.index("// ==== FUN_005804a0 @")
    blk = s14[i:i + 1600]
    ok = ("DVar1 = timeGetTime();" in blk and "FUN_00530510(DVar1);" in blk
          and "FUN_00625ad4(DVar1);" in blk
          and "FUN_005804a0(0,1)" in s13 and "FUN_005804a0(1,0)" in s14
          and "FUN_00625ad4(DVar1);" in s15)
    return ok, "timeGetTime seeds both RNGs at scene entry (new-game + load)"


def g3():
    sf = rd("SAVE_FORMAT.md")
    spans = []
    for m in re.finditer(r"\|\s*`0x[0-9a-f]+`\s*\|\s*([\d,]+)\s*\|\s*`(0x[0-9a-f]+)`\s*\|", sf):
        n = int(m.group(1).replace(",", ""))
        a = int(m.group(2), 16)
        spans.append((a, a + n))
    if not spans:
        return False, "no section spans parsed"
    cover = lambda x: any(a <= x < b for a, b in spans)
    ends = [b for a, b in spans if a == 0x927590]
    ok = (len(spans) >= 10 and cover(0x985ab8)
          and not cover(0x999fa0) and not cover(0x92a380)
          and ends == [0x92a270])
    return ok, "spans=%d blockB_end=%s covers 0x999fa0/0x92a380=%s/%s" % (
        len(spans), hex(ends[0]) if ends else "?", cover(0x999fa0), cover(0x92a380))


def g4():
    mod = 1 << 32
    a, c = EXPECT["lcg_a"], EXPECT["lcg_c"]
    inv = pow(a, -1, mod)

    def back(s, n):
        for _ in range(n):
            s = ((s - c) * inv) % mod
        return s

    ev = rd("evidence/p29_rng.txt")
    ok = (back(EXPECT["stateA"], EXPECT["steps"]) == EXPECT["clockA"]
          and back(EXPECT["stateB"], EXPECT["steps"]) == EXPECT["clockB"]
          and EXPECT["stateA"] != EXPECT["stateB"]
          and back(EXPECT["stateA"], EXPECT["steps"] - 1) != EXPECT["clockA"]
          and all(str(x) in ev for x in (EXPECT["stateA"], EXPECT["stateB"],
                                         EXPECT["clockA"], EXPECT["clockB"])))
    return ok, "%d/%d are %d inverse steps past %d/%d" % (
        EXPECT["stateA"], EXPECT["stateB"], EXPECT["steps"], EXPECT["clockA"], EXPECT["clockB"])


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
    ok = (sha == EXPECT["trace_sha16"] and len(rows) == EXPECT["rows"]
          and ys[0] == 2151 and ys[-1] == 2200
          and h["state"]["year"] == 2150 and h["state"]["n_bases"] == 18
          and h["state"]["player"] == 3
          and "never a regression bar" in pol and "Primary golden stays m289" in pol
          and "| READY |" in p29 and "B81" in p29 and p29.rstrip().endswith("blocked_on: -")
          and "score 5" in b70 and "30/30" in b70)
    return ok, "trace sha16 %s rows %d %d..%d; policy + P29 READY B81" % (sha, len(rows), ys[0], ys[-1])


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

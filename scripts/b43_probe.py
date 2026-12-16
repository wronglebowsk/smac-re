#!/usr/bin/env python3
"""B43 blocked probe (s346-b43): the provable half of slice P3/B43.

What is proved here (three gates, no game binary, no /proc, no gdb):
  G0  six recorded live order transitions agree with the alpha `#ORDERS` row:
      key `l` -> unit order byte 0 -> 1, label/name `sentry`, `verified true`.
  G1  the alpha combat-rule inputs exist with their exact row counts:
      #ORDERS 9 (row 1 = Sentry/Board Transport, hotkey L), #MORALE 7,
      #WEAPONS 21, and the 21 `Combat ...` RULES rows are indices 21..41.
  G2  NO fight oracle exists to pin attack resolution: scripts/smac_play.py has
      0 `attack` occurrences, none of the 392 evidence/*.jsonl records carries an
      hp/damage/morale/fight field, and docs/pick-archive.md:1288 says no footing
      exists for a combat pick.

The slice stays BLOCKED on the attack-resolution law (see SLICE_QUEUE.md P3).

  python3 -u scripts/b43_probe.py        # probe: PASS B43-PROBE n/n
"""
import glob
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

EXPECT_FILES = 6
EXPECT_KEY = "l"
EXPECT_BEFORE = 0
EXPECT_AFTER = 1
EXPECT_NAME = "sentry"
EXPECT_ORDERS = 9
EXPECT_ORDER1 = ["Sentry/Board Transport", "L"]
EXPECT_MORALE = 7
EXPECT_WEAPONS = 21
EXPECT_COMBAT_ROWS = list(range(21, 42))
EXPECT_PLAY_ATTACK = 0
EXPECT_FIGHT_JSONL = 0
EXPECT_PICK_LINE = 1288
PICK_QUOTE = "Generate a combat/tech/victory pick before taking one: no footing exists"


def load_traces():
    rows = []
    for path in sorted(glob.glob(os.path.join(ROOT, "evidence", "trace_m102hit*.jsonl"))):
        rel = os.path.relpath(path, ROOT)
        for n, line in enumerate(open(path, encoding="utf-8", errors="replace"), 1):
            if "order_before" not in line:
                continue
            try:
                obj = json.loads(line)
            except ValueError:
                continue
            for o in obj.get("orders") or []:
                if "order_before" in o:
                    rows.append((rel, n, o))
    return rows


def gate_g0():
    alpha = json.load(open(os.path.join(ROOT, "data", "alpha.json"), encoding="utf-8"))
    order1 = alpha["ORDERS"][1].get("fields", [])
    rows = load_traces()
    for rel, n, o in rows:
        print("    %s:%d unit=%s key=%r label=%r before=%s after=%s order_name=%r verified=%s"
              % (rel, n, o.get("unit"), o.get("key"), o.get("label"),
                 o.get("order_before"), o.get("order_after"), o.get("order_name"),
                 o.get("verified")))
    bad = [r for r in rows if not (
        r[2].get("key") == EXPECT_KEY
        and r[2].get("order_before") == EXPECT_BEFORE
        and r[2].get("order_after") == EXPECT_AFTER
        and r[2].get("order_name") == EXPECT_NAME
        and r[2].get("label") == EXPECT_NAME
        and r[2].get("verified") is True)]
    nfiles = len(set(r[0] for r in rows))
    ok = (len(rows) == EXPECT_FILES and nfiles == EXPECT_FILES and not bad
          and order1[:2] == EXPECT_ORDER1
          and EXPECT_KEY.upper() in [str(x) for x in order1])
    print("%s   G0 %d/%d recorded transitions: key %r order %d->%d %r verified; "
          "alpha #ORDERS[1] = %r hotkey %r"
          % ("ok" if ok else "BAD", len(rows), EXPECT_FILES, EXPECT_KEY,
             EXPECT_BEFORE, EXPECT_AFTER, EXPECT_NAME, order1, order1[1] if len(order1) > 1 else ""))
    return ok, rows


def gate_g1():
    alpha = json.load(open(os.path.join(ROOT, "data", "alpha.json"), encoding="utf-8"))
    combat = [i for i, r in enumerate(alpha["RULES"])
              if any("Combat" in str(x) for x in (r.get("names") or []))]
    ok = (len(alpha["ORDERS"]) == EXPECT_ORDERS
          and alpha["ORDERS"][1].get("fields", [])[:2] == EXPECT_ORDER1
          and len(alpha["MORALE"]) == EXPECT_MORALE
          and len(alpha["WEAPONS"]) == EXPECT_WEAPONS
          and combat == EXPECT_COMBAT_ROWS)
    print("    #ORDERS=%d row1=%r #MORALE=%d #WEAPONS=%d combat RULES rows=%d (indices %s..%s)"
          % (len(alpha["ORDERS"]), alpha["ORDERS"][1].get("fields", [])[:2],
             len(alpha["MORALE"]), len(alpha["WEAPONS"]), len(combat),
             combat[0] if combat else "-", combat[-1] if combat else "-"))
    print("%s   G1 alpha combat inputs: ORDERS %d (row1 %r), MORALE %d, WEAPONS %d, "
          "combat RULES %d rows == %d..%d"
          % ("ok" if ok else "BAD", len(alpha["ORDERS"]), EXPECT_ORDER1,
             len(alpha["MORALE"]), len(alpha["WEAPONS"]), len(combat),
             EXPECT_COMBAT_ROWS[0], EXPECT_COMBAT_ROWS[-1]))
    return ok, {"combat": combat, "ord1": alpha["ORDERS"][1].get("fields", [])[:2]}


def gate_g2():
    play = open(os.path.join(ROOT, "scripts", "smac_play.py"), encoding="utf-8",
                errors="replace").read()
    play_lines = len(play.splitlines())
    attacks = play.lower().count("attack")
    jsonls = sorted(glob.glob(os.path.join(ROOT, "evidence", "*.jsonl")))
    hit_jsonl = []
    for p in jsonls:
        txt = open(p, encoding="utf-8", errors="replace").read()
        if any(tok in txt for tok in ('"hp"', '"damage"', '"morale"', '"fight"')):
            hit_jsonl.append(os.path.relpath(p, ROOT))
    pack = open(os.path.join(ROOT, "docs", "pick-archive.md"), encoding="utf-8",
                errors="replace").read().splitlines()
    pick_ok = len(pack) >= EXPECT_PICK_LINE and PICK_QUOTE in pack[EXPECT_PICK_LINE - 1]
    shard = open(os.path.join(ROOT, "ghidra_out", "shard_012.c"), encoding="utf-8",
                 errors="replace").read().splitlines()
    shard_ok = ("FUN_004cffa0 @ 0x4cffa0" in "\n".join(shard[:2300])
                and "FUN_004cdc70 @ 0x4cdc70" in "\n".join(shard[:1200]))
    ok = (attacks == EXPECT_PLAY_ATTACK and len(hit_jsonl) == EXPECT_FIGHT_JSONL
          and pick_ok and shard_ok)
    print("    smac_play.py lines=%d attack-occurrences=%d; jsonl with hp/damage/morale/fight=%d/%d; "
          "pick-archive:%d combat quote=%s; shard_012 FUN_004cffa0/FUN_004cdc70=%s"
          % (play_lines, attacks, len(hit_jsonl), len(jsonls),
             EXPECT_PICK_LINE, pick_ok, shard_ok))
    print("%s   G2 no fight oracle: smac_play attack occurrences %d (expect %d), "
          "fight-outcome jsonl %d (expect %d), pick-archive:%d quote %s, shard_012 names %s"
          % ("ok" if ok else "BAD", attacks, EXPECT_PLAY_ATTACK, len(hit_jsonl),
             EXPECT_FIGHT_JSONL, EXPECT_PICK_LINE, pick_ok, shard_ok))
    return ok, {"lines": play_lines, "attacks": attacks, "jsonl": len(jsonls),
                "hits": hit_jsonl}


def main():
    print("B43  unit orders + combat - BLOCKED PROBE (s346-b43)")
    print("what is proved: order bytes + alpha combat inputs; what is blocked: attack resolution")
    ok0, rows = gate_g0()
    ok1, a = gate_g1()
    ok2, b = gate_g2()
    payload = json.dumps({"g0": [[r[0], r[1], r[2].get("unit"), r[2].get("order_after")] for r in rows],
                          "g1": a, "g2": b}, sort_keys=True)
    d1 = hashlib.sha256(payload.encode()).hexdigest()[:16]
    d2 = hashlib.sha256(payload.encode()).hexdigest()[:16]
    print("\ndigest %s / %s" % (d1, d2))
    n_ok = sum(1 for x in (ok0, ok1, ok2) if x)
    print("%s B43-PROBE: %d/3 gates  digest %s"
          % ("PASS" if n_ok == 3 else "FAIL", n_ok, d1))
    print("STATUS: BLOCKED - no recorded fight exists to pin attack resolution "
          "(see SLICE_QUEUE.md P3 blocked_on; rung B43 in BUILD_SPINE.md)")
    return 0 if n_ok == 3 else 1


if __name__ == "__main__":
    sys.exit(main())

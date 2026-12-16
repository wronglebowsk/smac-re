#!/usr/bin/env python3
"""B43 blocked probe (s346-b43): the provable half of slice P3/B43.

Three gates, no game binary, no /proc, no gdb:
  G0  six recorded live order transitions agree with the alpha `#ORDERS` row:
      key `l` -> unit order byte 0 -> 1, label/name `sentry`, `verified true`;
      alpha `#ORDERS[1]` = Sentry/Board Transport, hotkey L.
  G1  alpha combat-rule inputs with exact row counts: #ORDERS 9, #MORALE 7,
      #WEAPONS 21, and the 21 `Combat ...` RULES rows are indices 21..41.
  G2  NO fight oracle exists to pin attack resolution: scripts/smac_play.py's
      ORDER_* tables carry no attack/combat/fight label and the source has 0
      `attack` occurrences; no evidence/*.jsonl carries a quoted hp/damage/
      morale/fight key; docs/pick-archive.md:1288 says no footing exists; the
      names FUN_004cffa0 / FUN_004cdc70 are present in ghidra_out/shard_012.c.

The digest is over the rendered gate lines (the exact text in evidence), and the
probe reads the artifacts twice, requiring both readings to agree.

The slice stays BLOCKED on the attack-resolution law (see SLICE_QUEUE.md P3).

  python3 -u scripts/b43_probe.py        # probe: PASS B43-PROBE n/n
"""
import ast
import glob
import hashlib
import json
import os
import re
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
SHARD_NAMES = ("FUN_004cffa0 @ 0x4cffa0", "FUN_004cdc70 @ 0x4cdc70")
FIGHT_KEY_RX = re.compile(r"""["'](?:hp|damage|morale|fight)[A-Za-z0-9_]*["']\s*:""", re.I)
ORDER_VARS = ("ORDER_KEYS", "ORDER_TRY_KEYS", "ORDER_SIMPLE", "ORDER_SIMPLE_NO_MOVE",
              "FOUND_KEY", "ORDER_MOVE")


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


def order_label_tables(play_src):
    """All string literals assigned to ORDER_* / FOUND_* names in smac_play.py."""
    tree = ast.parse(play_src)
    labels = []
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        names = [t.id for t in node.targets if isinstance(t, ast.Name)]
        for name in names:
            if not (name.startswith("ORDER_") or name.startswith("FOUND_")):
                continue
            for sub in ast.walk(node.value):
                if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                    labels.append((name, sub.value))
    return names, labels


def measure_once():
    """Read every artifact from disk and render the three gate reports."""
    lines = []
    alpha = json.load(open(os.path.join(ROOT, "data", "alpha.json"), encoding="utf-8"))
    order1 = alpha["ORDERS"][1].get("fields", [])
    rows = load_traces()
    for rel, n, o in rows:
        lines.append("    %s:%d unit=%s key=%r label=%r before=%s after=%s order_name=%r verified=%s"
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
    ok0 = (len(rows) == EXPECT_FILES and nfiles == EXPECT_FILES and not bad
           and order1[:2] == EXPECT_ORDER1)
    lines.append("%s   G0 %d/%d recorded transitions: key %r order %d->%d %r verified; "
                 "alpha #ORDERS[1] = %r hotkey %r"
                 % ("ok" if ok0 else "BAD", len(rows), EXPECT_FILES, EXPECT_KEY,
                    EXPECT_BEFORE, EXPECT_AFTER, EXPECT_NAME, order1,
                    order1[1] if len(order1) > 1 else ""))

    combat = [i for i, r in enumerate(alpha["RULES"])
              if any("Combat" in str(x) for x in (r.get("names") or []))]
    ok1 = (len(alpha["ORDERS"]) == EXPECT_ORDERS
           and alpha["ORDERS"][1].get("fields", [])[:2] == EXPECT_ORDER1
           and len(alpha["MORALE"]) == EXPECT_MORALE
           and len(alpha["WEAPONS"]) == EXPECT_WEAPONS
           and combat == EXPECT_COMBAT_ROWS)
    lines.append("    #ORDERS=%d row1=%r #MORALE=%d #WEAPONS=%d combat RULES rows=%d (indices %s..%s)"
                 % (len(alpha["ORDERS"]), alpha["ORDERS"][1].get("fields", [])[:2],
                    len(alpha["MORALE"]), len(alpha["WEAPONS"]), len(combat),
                    combat[0] if combat else "-", combat[-1] if combat else "-"))
    lines.append("%s   G1 alpha combat inputs: ORDERS %d (row1 %r), MORALE %d, WEAPONS %d, "
                 "combat RULES %d rows == %d..%d"
                 % ("ok" if ok1 else "BAD", len(alpha["ORDERS"]), EXPECT_ORDER1,
                    len(alpha["MORALE"]), len(alpha["WEAPONS"]), len(combat),
                    EXPECT_COMBAT_ROWS[0], EXPECT_COMBAT_ROWS[-1]))

    play = open(os.path.join(ROOT, "scripts", "smac_play.py"), encoding="utf-8",
                errors="replace").read()
    play_lines = len(play.splitlines())
    attacks = play.lower().count("attack")
    _, labels = order_label_tables(play)
    bad_labels = [(v, s) for v, s in labels if any(w in s.lower() for w in ("attack", "combat", "fight"))]
    jsonls = sorted(glob.glob(os.path.join(ROOT, "evidence", "*.jsonl")))
    hit_jsonl = []
    for p in jsonls:
        txt = open(p, encoding="utf-8", errors="replace").read()
        if FIGHT_KEY_RX.search(txt):
            hit_jsonl.append(os.path.relpath(p, ROOT))
    pack = open(os.path.join(ROOT, "docs", "pick-archive.md"), encoding="utf-8",
                errors="replace").read().splitlines()
    pick_ok = len(pack) >= EXPECT_PICK_LINE and PICK_QUOTE in pack[EXPECT_PICK_LINE - 1]
    shard = open(os.path.join(ROOT, "ghidra_out", "shard_012.c"), encoding="utf-8",
                 errors="replace").read()
    shard_ok = all(nm in shard for nm in SHARD_NAMES)
    ok2 = (attacks == EXPECT_PLAY_ATTACK and not bad_labels
           and len(hit_jsonl) == EXPECT_FIGHT_JSONL and pick_ok and shard_ok)
    lines.append("    smac_play.py lines=%d attack-occurrences=%d order-labels=%d bad-labels=%s; "
                 "jsonl with hp/damage/morale/fight keys=%d/%d; pick-archive:%d quote=%s; "
                 "shard_012 names present=%s"
                 % (play_lines, attacks, len(labels), bad_labels[:3], len(hit_jsonl),
                    len(jsonls), EXPECT_PICK_LINE, pick_ok, shard_ok))
    lines.append("%s   G2 no fight oracle: smac_play attack occurrences %d (expect %d), "
                 "order-label attack/combat/fight=%d (expect 0), fight-key jsonl %d (expect %d), "
                 "pick-archive:%d quote %s, shard_012 names %s"
                 % ("ok" if ok2 else "BAD", attacks, EXPECT_PLAY_ATTACK, len(bad_labels),
                    len(hit_jsonl), EXPECT_FIGHT_JSONL, EXPECT_PICK_LINE, pick_ok, shard_ok))
    return [ok0, ok1, ok2], lines


def main():
    head = ["B43  unit orders + combat - BLOCKED PROBE (s346-b43)",
            "what is proved: order bytes + alpha combat inputs; what is blocked: attack resolution"]
    oks_a, lines_a = measure_once()
    oks_b, lines_b = measure_once()
    body = "\n".join(lines_a)
    d1 = hashlib.sha256(body.encode()).hexdigest()[:16]
    d2 = hashlib.sha256("\n".join(lines_b).encode()).hexdigest()[:16]
    same = (oks_a == oks_b and lines_a == lines_b and d1 == d2)
    oks = oks_a if same else [False, False, False]
    for l in head + lines_a:
        print(l)
    print("\ndigest %s / %s" % (d1, d2))
    n_ok = sum(1 for x in oks if x)
    print("%s B43-PROBE: %d/%d gates  digest %s"
          % ("PASS" if (n_ok == 3 and same) else "FAIL", n_ok if same else 0, 3, d1))
    print("STATUS: BLOCKED - no recorded fight exists to pin attack resolution "
          "(see SLICE_QUEUE.md P3 blocked_on; rung B43 in BUILD_SPINE.md)")
    return 0 if (n_ok == 3 and same) else 1


if __name__ == "__main__":
    sys.exit(main())

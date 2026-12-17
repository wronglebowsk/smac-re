# NAMED.md `## B86` - ROTATED VERBATIM (byte-exact) by scripts/b93_named_rotate.py (s353 lane b46, B93 merge headroom rotation)

~~~B86
## B86 (s352-b41, P44, 7/7, 9mut NO-OP MU9) — movement pathfinder (`sim/pathfindcore.py`, `sim/pathfind.py`). `python3 -u -m sim.pathfind` -> **`PASS B86: 7/7 gates  digest a5b065dbbf679437`** (`evidence/b86_pathfind.txt:18`); 9mut NO-OP MU9 (`evidence/b86_mutate.txt:10`); rot B38+B29 (`evidence/b86_named_rotate.txt:2`).
| claim | ev | conf |
|---|---|---|
| G0 alpha RULES[0]=3 Road/MagTube/Fungus, 45 anchors in shard ranges, save sha 74d0f44ab9b9290b | `evidence/b86_pathfind.txt:2` | V MU1 |
| G1 FUN_00584640 cost table: plain/water 3 road 1 tube/base 0 forest/rough 6/9 fungus 9/1/6 | `:4` | V MU2 |
| G2 FIFO == pq ref 0 mism, 2 steps/round, wrap, reverse, parity no-arrive, flags | `:6` | V MU3 |
| G3 m54b 2048-tile grid 4 dests 0 mism, route (28,42)->(36,42) | `:8` | V MU3 MU4 |
| G4 ZOC 100/500/2500/1000, base-entry 1000/3000 + doubling, friendly ring 100/500/2500, end-to-end | `:10` | V MU5 MU6 |
| G5 determinism x2; G6 B77 artifact==live digest 603e23280967a1e3 | `:12` `:14` | V MU7 MU8 |
| OPEN param flags 0x200/400/800/1000/2000, 0x2/0x4, spend, relation, AI/UI, RNG | `:19` | OPEN |
~~~B86

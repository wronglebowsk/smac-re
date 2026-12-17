# NAMED.md `## B77` - ROTATED VERBATIM (byte-exact) by s357 lane b46 (B115 merge headroom rotation)

~~~B77
## B77 (s351-b42, P36, 6/6, 20mut NO-OP MU20) — `sim/orders3.py`: road/tube-to 0x1b/0x1c + crawler branch-A yield + per-visit fold. `python3 -u -m sim.orders3` -> **`PASS B77: 6/6 gates  digest 603e23280967a1e3`** (`evidence/b77_orders3.txt:40`).
| claim | ev | conf |
|---|---|---|
| G0 alpha ORDERS 7/8, TERRAIN 5/6, tech 18, 24 shard anchors, m53m/n counts, sha16 | `:5` | V MU16 |
| G1 road-to ROADTODONE 2 rounds (+2/round), fungus mode10/tech_a/walk, gates | `:9` | V MU2 MU3 MU4 MU5 MU6 MU9 MU18 MU19 |
| G2 tube-to Magnets 5->6 TUBETODONE, roadless chain, silent refusal | `:12` | V MU1 MU2 MU6 MU7 MU8 MU9 MU19 |
| G3 branch-A B47 yield/slot (7 tiles d1b9719fe45ad4eb), slot3 0, branch B +1 | `:15` | V MU10 MU11 MU12 MU15 |
| G4 per-visit fold 11,7,4->12,7,4 x2 (13 per-pass rejected); 2-crawler 13; c4/c0 | `:18` | V MU10 MU12 MU13 MU14 |
| G5 17-row batch d4e51cc09cb27291 x2, rival differs | `:37` | V MU1 MU2 MU6 MU7 MU8 MU9 MU10 MU12 MU13 MU14 MU17 MU19 |
| OPEN: fungus tech ids, greedy pathfinder, chooser pane, 4e78e0 baseline | `:41` | OPEN |
- path tokens: `evidence/b77_orders3.txt:40,:5,:9,:12,:15,:18,:37,:41` `evidence/b77_mutate.txt:21`
~~~B77

# NAMED.md blocks B110, B100, B77 - ROTATED VERBATIM (byte-exact) by scripts/b113_named_rotate.py (s357 lane p0, B113)

~~~B110
## B110 (s356-b46, P68, 5/5, 8mut NO-OP MU8) — `sim.mapscreen` main map screen from live state: full 64x64 world, scale 8 into pane (0,25,800,548)=HUD inset, overlay base>unit>imp>terrain, no selection. `python3 -u -m sim.mapscreen` -> **`PASS B110: 5/5 gates  digest e9809e13361fa58f`** (`evidence/b110_mapscreen.txt:23`; mut `evidence/b110_mutate.txt:10`).
|claim|ev|conf|
|---|---|---|
|G0 pins 1357 panes, 14 MAP ids no view pane, bars->rect, 64x64/18b/81u|`evidence/b110_mapscreen.txt:18`|V MU1 MU7|
|G1 scale 8 grid 144,30,656,542 512x512, 4096 centres, hidden (63,63)|`:19`|V MU2 MU7|
|G2 order, probes, owner lowest-index+rows, counts 18/27/926/3125, rev 971|`:20`|V MU3 MU9|
|G3 selection None, hi pixels 0|`:21`|V MU4|
|G4 x2 digest e9809e13361fa58f, PNG d8817ae009439c37, text 782a44c0890af59c|`:22`|V MU5 MU6|
|OPEN no map pane in Script; flat tiles, no art/fog/cursor|§B110|OPEN|
~~~B110
~~~B100
## B100 (s355-b42, P58, BLOCKED) — sim.foundtime: digest 6ceb163b990935f0 (`evidence/b100_foundtime.txt:26`).
|claim|ev|conf|
|---|---|---|
|G0 pins+oracle founds 12,16,19,25,28 destroy 14|`evidence/b100_foundtime.txt:4-6`|V MU1|
|G1 42sh; 0055f650 callers 0050d140:2170, 0056cdf0:13716|`evidence/b100_foundtime.txt:8-9`|V MU2|
|G2 005aa030 callers 48b9a0/59ce10/59ec90; caps 3/4/5|`evidence/b100_foundtime.txt:11-12`|V MU3|
|G3 visit 00520540<00556690; 005208f0<0056d0c0|`evidence/b100_foundtime.txt:14-15`|V MU4|
|G4 gov 004e5ae0->004f6030+004e5560 30475B 0RNG; pend 0x18|`evidence/b100_foundtime.txt:17-18`|V MU5|
|G5 derived BLOCKED unavailable (probe); None|`evidence/b100_foundtime.txt:20-21`|V MU6|
|G6 x2 digest 6ceb163b990935f0 2578 B|`evidence/b100_foundtime.txt:23`|V MU7|
|OPEN BLOCKED FUN_004f6030; no per-base state|§B100|OPEN|
~~~B100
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

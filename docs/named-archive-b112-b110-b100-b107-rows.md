# NAMED.md blocks B110, B100, B107 - ROTATED VERBATIM (byte-exact) by scripts/b112_named_rotate2.py (s357-b44)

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
~~~B107
## B107 (s356-b42, P65, 8/8, 9mut NO-OP MU10) — sim.prodvisit: static visit phase, digest c58c2c752b8271fe (`evidence/b107_prodvisit.txt:33`).
|claim|ev|conf|
|---|---|---|
|G0 pins+17 anchors; G1 order 520540<556690<5a1ad0|`:4-8`|V MU1 MU2|
|G2 4ef6d0->4e5ae0->4f6030+4e5560; G3 caps 3/4/5|`:10-14`|V MU3 MU4|
|G4 2 callers 0050d140/0056cdf0; G5 5 trace cases|`:16-25`|V MU5 MU6 MU9|
|G6 x2 digest c58c2c752b8271fe 6403B; G7 gov UNMODELED|`:27-31`|V MU7 MU8|
|OPEN governor choice/founder capture (P58-ANS/B111)|§B107|OPEN|
~~~B107

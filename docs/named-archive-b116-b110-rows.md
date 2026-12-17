# NAMED.md `## B110` - ROTATED VERBATIM (byte-exact) by scripts/b116_named_rotate_b110.py (s357 lane b43, B116 headroom rotation)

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

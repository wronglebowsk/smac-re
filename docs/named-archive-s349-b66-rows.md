# NAMED.md blocks B56, M292 - ROTATED VERBATIM (byte-exact) by scripts/b66_named_rotate.py (s349-b42)

~~~B56
## B56 (s347-b44, P15, 8/8, 9 mutants NO-OP MU9) — faction SE settings in the turn loop: save block-A SE state (choices +0x228, ratings +0x24c, D +0x2d0) -> `sim.socio` 4x4x11 grid + D -> economy/growth/support terms (`sim/se.py`). `python3 -u -m sim.se` -> **`PASS B56: 8/8 gates`** `digest 484499232196af3f` (`evidence/b56_se.txt:51`), x2 (`:50`); 9/9 (`evidence/b56_mutate.txt:10`).
| claim | evidence | conf |
|---|---|---|
| G0 pins alpha sha1 `955d147a67031da6`, B38 sha256, save sha256, grid `e0bb2deb53ecb96c` | `evidence/b56_se.txt:7` | V MU1 |
| G1 B38 field-for-field: settings (1,2,1,3) -> `[0,-4,1,0,4,4,2,0,2,-1,0]` == `evidence/b38_socio.txt:50` | `evidence/b56_se.txt:12` | V MU2 |
| G2 M100/M102 rebuild law `ratings == Socio.apply(choices)+D` 136/136 rows, 17 saves, digest `68fd5fcc19aa09ee` (59 choices-nonzero / 119 D-nonzero) | `evidence/b56_se.txt:18` | V MU3 |
| G3 `#SOCECONOMY` 9 rows parsed: Wealth +1/base -> net +3; -3 -2/base; -1 HQ; +2 square; clamps | `evidence/b56_se.txt:25` | V MU4 MU8 |
| G4 growth term: GROWTH=+2 moves factor 10->8, threshold 20->16, step accrue->grow | `evidence/b56_se.txt:29` | V MU5 |
| G5 support/morale: SUPPORT=+1 charge 2->1; MORALE=+4 level 1->4; clamps 4->3, 9->4 | `evidence/b56_se.txt:33` | V MU6 |
| G6 turn loop (`sim.se.apply_round` via `headless.simulate(se=True, se_impl=...)`): economy 2 rows, growth 32 boxes, support 10 bases, morale 14 rows; default sha `fd60b343c0aa82c2` pinned | `evidence/b56_se.txt:43` | V MU3 MU7 MU8 |
| G7 rivals fail: D-dropped 17/136, sign-only, alphabetical, rating-ignored, term dropped | `evidence/b56_se.txt:47` | V MU8 |
| OPEN: D-accrual writer (read only), era/clamp legs, per-square count 0, support home=tile ASSUMED, storage floor 0, round order | `evidence/b56_se.txt:51` | OPEN |
~~~B56
~~~M292
## M292 (s239, 5/5, BOX) - the POD MOVEMENT law
Hub vector FUN_0055f650 arg1 = UNIT INDEX (negative args normalize -u-1);
52-B unit record at 0x933278+52u (x u16@+0, y u16@+2, owner byte@+14);
"own" flag = owner == ds:0x91b5b4, live value 3 = the HUMAN faction.
Exactly two callers image-wide: 0x50dd84 in FUN_0050d140 (live: 26 rows =
once per round, negative-form args) and 0x56cf12 in FUN_0056cdf0 (live:
2282 rows = per-unit). The founding dispatch at 0x563d46 keys on esi = the
M291 RING ENTRY INDEX (0-24): esi==0 not-own -> 0x563d82-86 push u, call
FUN_004cca50 (FOUND leg - founds where the pod stands); esi==0 + second
gate [ebp-0xa4] set -> push 0x2408 / call FUN_00583fa0 (MSG leg - s240:
the gate is (ds:0x920434!=0 AND owner==ds:0x91b5b4), NOT own-ness alone;
live 0x920434=0 -> msg leg INERT in solo, so "0 live rows" is structural,
not our-side-inert); 1<=esi<9 ->
dec esi at 0x563e06, continue, NO order; esi>=9 -> ring tables
0x678990[esi]/0x67850c[esi] + own tile, wrap FUN_00469010, then 0x563e3b
FUN_005560f0(u, 0x62, tile) = issue order b at the ring tile = the pod
WALK. Live 26-turn window (m54b_clean t0): FOUND=9 ALL via the hub leg
(ret 0x4ccbe2), cnt 18->27, every FOUND paired same-segment with its
HUBFOUND tile, 2 walked pods, own-flag law 29/29.
Instrument: scripts/m292_pod_movement.py.

~~~M292

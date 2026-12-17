# NAMED.md `## B105`/`## B102`/`## B108` - ROTATED VERBATIM (byte-exact) by scripts/b116_named_rotate.py (s357 lane b43, B116 headroom rotation)

~~~B105
## B105 (s355-b46, P63, 6/6, 9mut NO-OP MU6) — `sim/reportscreen`: `python3 -u -m sim.reportscreen` -> **`PASS B105: 6/6 gates  digest 7833abaa032e0863`** (`evidence/b105_reportscreen.txt:24`; mut `evidence/b105_mutate.txt:11`).
| claim | ev | conf |
|---|---|---|
| G0 pins script/alpha/fixture/Icons/sav, PRODQUEUE xs500 listbox, OCR, BASE_WORDS | `:18` | V MU1 |
| G1 18b/81u/2150/own3: base0 University Base size3 queue2 Scout Patrol 28,42 == decode; owner2 4 rows | `:19` | V MU2 MU10 |
| G2 PRODQUEUE pane rect 139,402,639,568 caption `City Report UNIV - 1 base` | `:20` | V MU2 MU3 |
| G3 menu/tabs, stats, CITY REPORT panel+5 rects, ROW UNIVERSITY BASE size 3 prod | `:21` | V MU4 MU7 MU8 MU9 |
| G4 PNG 800x600 x2!=Icons, 5 regions painted, png sensitive, png 9d6048fdec54048f; G5 x2 | `:22-24` | V MU5 |
| OPEN no Script.txt report pane (PRODQUEUE geometry, declared header); CPane not copied | §B105 | OPEN |

~~~B105
~~~B102
## B102 (s355-b44, P60, 5/5, 8mut NO-OP MU9) — `sim.rngreplay`: `python3 -u -m sim.rngreplay` -> **`PASS B102: 5/5 gates  digest 9a6a9efdeb249dbd`** (`evidence/b102_rngreplay.txt:39`; mut `evidence/b102_mutate.txt:10`).
| claim | ev | conf |
|---|---|---|
| G0 pins B95 sha16 32e1a29713db9966, 12 rows/13 states/totals, seed law, 15 ranges 46 sites | `:34` | V MU1 MU2 MU6 |
| G1 chain 12/12 == B95 lcg_steps total 107; inverse walk; 7 reseeds load-bearing | `:35` | V MU3 MU4 |
| G2 collapse 107x16=1712 checks; (0,2)->{0,1}, (0,1)->{0} | `:36` | V MU5 |
| G3 table 12 rows counts == lcg_steps; table sha16 c7723491282380c1 | `:37` | V MU7 |
| G4 x2 digest 9a6a9efdeb249dbd blob 2828 B shape smac-rngreplay/1 | `evidence/b102_rngreplay.txt:38` | V MU8 |
| OPEN per-call args/attribution (B101), CRT, step-only calls; optional B101 join line | §B102 | OPEN |

~~~B102
~~~B108
## B108 (s356-p0, P66, 5/5, 7mut NO-OP MU8) — `sim.rngledger`: `python3 -u -m sim.rngledger` -> **`PASS B108: 5/5 gates  digest e7b72ac44cf32bde`** (`evidence/b108_rngledger.txt:123`; mut `evidence/b108_mutate.txt:9`).
| claim | ev | conf |
|---|---|---|
| G0 pins B95 32e1a29713db9966, B101 hist 3ceab8711f8105d7, B102 9a6a9efdeb249dbd; 23 rows/6 sites | `:118` | V MU1 MU2 MU3 |
| G1 107 events per-interval per-site counts == B101 hist 23 blocks | `:119` | V MU3 MU4 |
| G2 ledger values == B102 reconstruction; 12 values sha16 rows | `:120` | V MU5 |
| G3 12 intervals positions contiguous; R-ORD1 ascending-site blocks | `:121` | V MU6 |
| G4 x2 digest e7b72ac44cf32bde blob 10116 B shape smac-rngledger/1 | `evidence/b108_rngledger.txt:122` | V MU7 |
| OPEN within-interval order is R-ORD1 reconstruction, NOT hook-log order | `:6` | OPEN |

~~~B108

# NAMED.md `## B106`/`## B105`/`## B95` - ROTATED VERBATIM (byte-exact) by scripts/b116_named_rotate.py (s357 lane b43, B116 headroom rotation)

~~~B106
## B106 (s356-b44, P64, 5/5, 7mut NO-OP MU8) — `sim.lcguse`: six live LCG draw sites byte-decoded. `python3 -u -m sim.lcguse` -> **`PASS B106: 5/5 gates  digest 6be3af3f2bdf58cb`** (`evidence/b106_lcguse.txt:47`; mut `evidence/b106_mutate.txt:9`; rot B55/M314/M343/B26).
| claim | ev | conf |
|---|---|---|
| G0 bytes b106_sites sha16 dcce6143a65b5280; 6/6 call+5->625af1; B101/B102 pins | `:42` | V MU1 MU6 |
| G1 args/range raw push + def-chain: 588577 slot -0x50<-call 0x584640; 519d54 max(0x985af4,100); 5aa212 slot -4+1<-call 0x5a90a0; literals | `evidence/b106_lcguse.txt:17-22,:43` | V MU2 MU7 |
| G2 loops/consumers (per-site rows) + 36 exact body anchors: reject-zero 0x400; switch 22; ring fallback 9; argmax 0..0x58 | `:17-22,:44` | V MU3 |
| G3 per-interval per-site 12x6 == B101 evidence hist 3ceab8711f8105d7/B95/B102; table b077ad705c71e392 | `:24-40,:45` | V MU4 MU6 |
| G4 x2 digest 6be3af3f2bdf58cb 3762 B smac-lcguse/1 | `:46` | V MU5 |
| OPEN static-only; computed bound runtime values; non-live sites | `:11-14` | OPEN |

~~~B106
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
~~~B95
## B95 (s354-b43, P53, 5/5, 12mut NO-OP MU13) — `sim/drawsched*.py` `python3 -u -m sim.drawsched` -> **`PASS B95: 5/5 gates  digest 4969e47eb6ed5dd7`** (`evidence/b95_draws.txt:34`); mut `evidence/b95_mutate.txt:14`.
| claim | ev | conf |
|---|---|---|
| G0 clock 0x12345678; CRT+LCG 305419896; hook bd3e8ac8332019ce 10 bps; logs b16b8b2d44b1348a/f35dcbda1800b887; traces dc9fea0436b09f97/81f3801123f2cbd5 | `evidence/b95_draws.txt:29` | V MU1 MU2 MU3 MU9 MU12 |
| G1 13 boundary states (incl. ptd/src) + 9 LCG_SEED events (lcg_before key, per-boundary) equal 2 runs | `:30` | V MU4 MU11 |
| G2 12/12 intervals invert+re-derive; all 9 seeds law-checked (boot arg=clock ret 0x5804c7; reseed 9661+round*13 r>=55 ret 0x519d3a) | `:31` | V MU1 MU5 MU8 MU10 MU11 |
| G3 crt/lcg t0..11: 171/9 449/6 529/12 583/11 579/7 745/11 572/5 663/14 620/7 709/5 656/16 816/4 | `:14-25` | V MU6 |
| G4 blob 4969e47eb6ed5dd7 8264B | `:33` | V MU7 |
| OPEN boundaries only; boot+load turn 0; reseed post-state not re-read; TIMEHOOK 2 of 5 seed bps hit; no replay | `:10` | OPEN |

~~~B95

# NAMED.md `## B61`/`## B75`/`## B115`/`## B88`/`## B91`/`## B99` - ROTATED VERBATIM (byte-exact) by scripts/b119_named_rotate.py (s358 lane b44, B119 headroom rotation)

~~~B61
## B61 (s348-b43, P20, 7/7, 15mut NO-OP MU10) — combat in B44 50-turn run: B54 orders + B52 law (`sim/aicombat.py`). `python3 -u -m sim.aicombat` -> **`PASS B61: 7/7 gates`** `digest 849cb36490d8aa38` (`evidence/b61_aicombat.txt:58`); 15/15 (`evidence/b61_mutate.txt:16`).
| claim | ev | conf |
|---|---|---|
| G0 offsets 0x24-0x2a, alpha 21/10/7/4/13/3, ring8==STEP_TABLE[:8], save m54b_clean 2150/18/67/human 3, B44 4c5edb1a92011258 | `evidence/b61_aicombat.txt:6` | V MU2 |
| G1-G4 256 orders, 115 fights (66/49), 0 inv, 67+52-2-115==2, dead probe | `evidence/b61_aicombat.txt:41`, `:50` | V MU4 MU7 MU8 MU9 MU14 MU15 |
| G2-G3 A/D, indep maxHP, promote cap 6, persist, 0x18 <=2 steps replay, arrived==fights | `evidence/b61_aicombat.txt:44`, `:47` | V MU5 MU6 MU11 MU12 |
| G5-G6 digest x2 bbfea0776373c7b0; rivals friendly 149, unarmed 45, silent 0, human 14/14, teleport 8 | `evidence/b61_aicombat.txt:53`, `:56` | V MU1 MU3 MU13 |
| OPEN: ring/stack/base, artillery, triggers, morale 2, AI, LCG | `:57` | OPEN |

~~~B61
~~~B75
## B75 (s350-b44, P34, 7/7, 8mut NO-OP MU8) — checkpoint/resume (`sim/checkpoint.py`). `sim.checkpoint` -> **`PASS B75: 7/7 gates  digest 953df090e2ab3b41`** (`evidence/b75_checkpoint.txt:22`); `b75_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU8`.
| claim | ev | conf |
|---|---|---|
| G0 pins/schema N=20; G1 live @20 y2170 nb22 uo3 ev140 slot3 == prefix | `evidence/b75_checkpoint.txt:3`, `:6` | V MU1 MU2 |
| G2 resume digest/blob == uninterrupted: new 953df090e2ab3b41 sav cacf0e33cf43875d | `evidence/b75_checkpoint.txt:9` | V MU3 |
| G3 Tier A resumed SCORE 30 div None nb/uo 30/30 comp [23,28,32,37,41,46] loss [17,18,19] | `evidence/b75_checkpoint.txt:12` | V MU4 |
| G4 alt N=1/45 sav digest; G5 noop==digest, tampers differ, bad schema/mode/sha rejected | `evidence/b75_checkpoint.txt:15`, `:18` | V MU5 MU6 |
| G6 cp sha 9815f0206c5f0a52 x2; resume x2 same | `evidence/b75_checkpoint.txt:21` | V MU7 |
| OPEN: sim JSON only; no .SAV/orders/combat/diplo/UI | `evidence/b75_checkpoint.txt:1` | OPEN |

~~~B75
~~~B115
## B115 (s357-b46, P72, 6/6, 7mut NO-OP MU8) — `sim.screens` walk ONE shared World base(B93)->report(B105)->map(B110), enter/back; `python3 -u -m sim.screens` -> **`PASS B115: 6/6 gates  digest 524938965f524c18`** (`evidence/b115_screens.txt:29`; `evidence/b115_mutate.txt:9`; strip `:20,:22`).
- G0 pins + B93/105/110 pins [V MU1]; G1 1 live_state call shared world rebuild== [V MU2]
- G2 walk base>report>map>refused [V MU3]; G3 back==first visit png root refused [V MU4]
- G4 frames fa069aac/54c9e898/ae6fa2ce walk dbe547525197dde4 strip c01ebe0470e0bbc7 76047B cols== x2 [V MU3 MU5 MU6]
- G5 fresh equal sha 524938965f524c18 smac-screenwalk/1 [V MU7]; OPEN transitions/anim, B93/105/110 inherited

~~~B115
~~~B88
## B88 (s353-b43, P46, 5/5, 9mut NO-OP MU10) — `sim/seedpin50*.py` forced-seed 50t recording. `python3 -u -m sim.seedpin50` -> **`PASS B88: 5/5 gates  digest 86125120165cd9c7`** (`evidence/b88_seedpin50.txt:31`); mut `evidence/b88_mutate.txt:11`.
| claim | ev | conf |
|---|---|---|
| G0 clock 0x12345678; CRT+LCG 305419896; hook 6ed3e3bffa37d518; traces 53605b446190f342/812c486a6280db34; gdb 8d7d0732a09e72ae/95183eccfeb2e578 | `:14-17` | V MU1 MU2 MU3 |
| G1 two fresh 50t runs equal 50/50, NORM_KEYS 9 asserted | `:19-21` | V MU4 MU9 |
| G2 comparator identity, 4 probes, drop/extra | `:23-24` | V MU5 MU8 |
| G3 sim vs forced50 6/50 both div t7 n_bases 19v18; m289 30/30 | `:26-27` | V MU6 |
| G4 blob 86125120165cd9c7 x2 11586 B, row0/50 cells | `:29-30` | V MU7 MU9 |
| OPEN not ratcheted; t/dt/handled/screens excl | `:10-12` | OPEN |

~~~B88
~~~B91
## B91 (s353-p0, P49, 6/6, 6mut NO-OP MU7) — `sim/board2.py`+`board2core.py`. `sim.board2` -> **`PASS B91: 6/6 gates  digest 4bf04dc2a609cf41`** (`evidence/b91_board2.txt:38`).
| claim | ev | conf |
|---|---|---|
| G0 4 traces pins: m289 0af0c4bdce180038, b70 7e9a0c60b2b30c43, b82a e4bf6767cc3168ec, b82b f31ddcfcd3f649be | `:22` | V MU1 |
| G1 board: m289 30/30; b70 5 div t6 nb18!=19; b82a/b 6 div t7 nb19!=18 | `:25` | V MU2 |
| G2 comparator identity/perturb/drop/extra (synthetic varying bases_ours) | `:28` | V MU3 |
| G3 band 129/31/40; t31 nb23!=24 gap1; t50 uo9!=5 gap4; work 79/57 | `:31` | V MU4 |
| G4 m289 30/30 ratchet only; 0 SCORE_ writes | `:34` | V MU5 |
| G5 rendered-block digest 4bf04dc2a609cf41 x2, persisted txt readback, blob 3424 B | `:37` | V MU6 |
| OPEN no RNG; band-only; 4 fields only | `:1` | OPEN |

~~~B91
~~~B99
## B99 (s354-b46, P57, 6/6, 8mut NO-OP MU6) — `sim/unitscreen` -> **`PASS B99: 6/6 gates  digest e97a6b4caf4dd977`** (`evidence/b99_unitscreen.txt:28`, `:N` = that file's line); mut `evidence/b99_mutate.txt:10`.
| claim | ev | conf |
|---|---|---|
| G0 pins script/alpha/fixture/Icons/sav + OCR + BASE_WORDS + ORDERS | `:23` | V MU1 |
| G1 18b/81u; unit0 Scout Patrol owner3 28,42 home0xffff->University Base No Orders; sheet 6 ids 0,3,7,11,15,21; rival Unity Rover | `:24` | V MU2 |
| G2 UNITSELECT xs440 caption subst rect 180,197,620,403 6 rows | `:25` | V MU3 |
| G3 menu/tabs literals, stats, panel+5 rects, sheet rows | `:26` | V MU4 MU7 MU8 MU9 |
| G4 PNG 800x600 RGB x2 != Icons, png b722271395684180; digest e97a6b4caf4dd977; G5 x2 | `evidence/b99_unitscreen.txt:27-28` | V MU5 |
| OPEN CPane dialog not Script.txt; origin inferred; stats/HUD unrendered | BUILD_SPINE.md §B99 | OPEN |

~~~B99

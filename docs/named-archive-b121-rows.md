# NAMED.md settled blocks - ROTATED VERBATIM (byte-exact) by scripts/b121_named_rotate.py (s358 lane b41, B121 headroom rotation)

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
~~~B97
## B97 (s354-p0, 5/5, 10mut MU9) — `python3 -u -m sim.regress` -> **`PASS B97: 5/5 gates  digest 1bc9caf8dae6b694`** (`evidence/b97_regress.txt:63`); mut `evidence/b97_mutate.txt:12`.
| claim | ev | conf |
|---|---|---|
| G0 manifest 48 rungs B42-B93 sha16 be03a096fc89607f; NEXT_PROMPT digest/gates 46/48; drift 11/11 | `:58` | V MU1 |
| G1 8/8 OK/CHANGED(digest|rung)/FAIL(nonzero,noPASS,timeout,malformed) | `:59` | V MU2 MU3 |
| G2 corrupt pin CHANGED, exit-nonzero FAIL, control OK | `:60` | V MU2 MU3 MU4 MU5 |
| G3 live 48: 37/9/2 OK/CHANGED/FAIL==pin, derived 0, ledger==drift, new-red caught | `:61` | V MU6 MU7 MU11 |
| G4 model digest 1bc9caf8dae6b694 x2; live pin fed0b5deada0e14b | `evidence/b97_regress.txt:62` | V MU8 MU10 |
| drift: B49/B56 FAIL autosaves; B45/B53/B58/B64/B65/B67 stale; B60/B62/B63 superseded | `:11` | V MU7 |
~~~B97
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
~~~P3-ANS
## P3-ANS (s347) — `PASS P3-ANS: 6/6 gates` `digest 440291e9f8cff72e` (`evidence/p3_attack_law.txt:36`); 9/9 mutants.
| 0x4cffa0>0x502c40>0x502cd0; A=32W(m+6); D=32armor(m+6) | `evidence/p3_attack_law.txt:2-13` | V MU1 MU2 MU7 MU8 |
| RULES 21..41->0x92a2f8..0x92a364 psi 3:2/1:1/1:1; rand%A vs rand%D hit rA>rD P=.498 | `:14-24` | V MU3 MU4 |
| maxHP 10*clamp(reactor,1,3); psi hit=reactor; HP<=0 dies; no 0x93329c store; winner +1 <6, >2 50% | `:25-34` | V MU5 MU6 MU9 |
| OPEN: modifiers, stacks/retreat/artillery; no oracle | `docs/attack-resolution-law.md:174` | OPEN |

~~~P3-ANS
~~~M272
## M272 (STUB - block VERBATIM: `docs/named-archive-m357-rows.md`, sha1 `aa685936e83c6e4f`)
| fact / evidence / status | archive:6 | archived |
| LOAD window (ROUND sentinel -39 -> 50 read back, counts == m104 image) | archive:7 | archived |
| the .SAV opener `FUN_00597ee0` fires INSIDE the load (event prints round=-39, the live sentinel | archive:8 | archived |
| entry bps at 0x597ee0 / 0x596850 never fire although the chain runs | archive:9 | archived |
| boot window control | archive:10 | archived |
| new-game generation and save-load are DISJOINT paths | archive:11 | archived |
~~~M272
~~~M273
## M273 (STUB - block VERBATIM: `docs/named-archive-m357-rows.md`, sha1 `22154fba5a8d33fe`)
| fact / evidence / status | archive:7 | archived |
| live region count DAT_0092ada4 = 91, stable pre AND post the window, == save-derived ((64+4)/5+1)/2×13 = 91 | archive:8 | archived |
| 188 = 2×94 slots is a FIXED capacity | archive:9 | archived |
| scaled-indexing identity | archive:10 | archived |
| the UNSCALED row register is a per-faction TABLE CURSOR (LIVE) | archive:11 | archived |
| the full region loop was NOT exercised in the window | archive:12 | archived |
| acceptance is OFFLINE over the recorded window | archive:13 | archived |
~~~M273
~~~B101
## B101 (s355-b43, P59, 6/6, 8mut NO-OP MU10) — `sim.drawcalls`: LCG draw-call attribution on box. `python3 -u -m sim.drawcalls` -> **`PASS B101: 6/6 gates  digest c57ca2bad13f76be`** (`evidence/b101_drawcalls.txt:51`; mut `evidence/b101_mutate.txt:10`).
| claim | ev | conf |
|---|---|---|
| G0 hook 4a3d7aecc1492fac 12 bps ecx guard; logs/traces pins; 13 bounds | `:45` | V MU1 MU2 |
| G1 129 events + 9 seeds + bounds equal A==B; probes | `:46` | V MU3 |
| G2 per-turn [9,6,12,11,7,11,5,14,7,5,16,4] == B95 lcg 107 | `:47` | V MU4 |
| G3 6 sites 4 fns call+5 in census `:42`; site sha 110ab5cf hist 3ceab871; wrapper probe | `:15-37,40,48` | V MU4 MU5 MU9 |
| G4 chain 12/12 one step each, walked 107+7 | `:41,49` | V MU6 |
| G5 digest x2, blob 51017 B | `:50` | V MU7 |
| UNMODELED: pre/post draws 18/4, CRT, 2-level stack | `:11` | OPEN |
~~~B101
~~~B81
## B81 (s351-b43, P29, 5/5, 5mut NO-OP MU6) — 50-turn golden (`sim/golden50*.py`). `python3 -u -m sim.golden50` -> **`PASS B81: 5/5 gates  digest 37f295086f36d554`** (`evidence/b81_golden50.txt:72`); 5mut NO-OP MU6 (`evidence/b81_mutate.txt:7`); rot M369 (`evidence/b81_named_rotate.txt:2`).
| claim | ev | conf |
|---|---|---|
| G0 pins 50t 7e9a0c60b2b30c43 50 rows, m289 rows, 4-field pin | `evidence/b81_golden50.txt:59` | V MU1 |
| G1 identity self 50; 4 one-cell perts stop+name field; drop/extra rows | `:62` | V MU2 |
| G2 sim 5 both modes div t6 nb 18!=19; m289 prefix 10/30 mismatch 6; tail 20 rows | `:65` | V MU3 |
| G3 default sim.play 30/30 trace digest 953df090e2ab3b41; pins 30 both | `:68` | V MU4 |
| G4 digest 37f295086f36d554 == sha256(blob)[:16], 15914 B pin, shape pinned | `:71` | V MU5 |
| OPEN seed replay, band B79, tail 31-50 no separate target pin | `:4` | OPEN |

~~~B81
~~~B79
## B79 (s351-b44, P38, 7/7, 8mut NO-OP MU9) — dist parity (`sim/goldenband.py`). `sim.goldenband` -> **`PASS B79: 7/7 gates  digest 858fc50b0870dd2b`** (`evidence/b79_goldenband.txt:96`); mutants (`evidence/b79_mutate.txt:10`).
| claim | ev | conf |
|---|---|---|
| G0 traces sha16+headers; band m289/b70/retry; unbanded m294adv/m292/m294; G1 band 50t n=3/2/1, b70 n=2 t0-7 sha 8a2076ec277570fb | `evidence/b79_goldenband.txt:81`, `:83` | V MU1 MU2 |
| G2 det year/bases_ours 30/0; var n_bases 12/18, units_ours 17/13 | `evidence/b79_goldenband.txt:85` | V MU3 |
| G3 exact m289 30, b70 5, retry 6; in-band 30t/160c; 2-launch 8/8; G4 t6/t10 out, 30->29 | `evidence/b79_goldenband.txt:87`, `:90` | V MU4 MU5 |
| G5 blob digest 858fc50b0870dd2b pinned; G6 determinism | `evidence/b79_goldenband.txt:92` | V MU6 MU7 MU8 |
| OPEN band only, no RNG; t30+ n=1 | `evidence/b79_goldenband.txt:1` | OPEN |

~~~B79
~~~B72
## B72 (s350-b42, P31, 6/6, 15mut NO-OP MU15) — orders batch 2 (`sim/orders2.py`). `e3c5f704d867e175` (`evidence/b72_orders2.txt:51`); 15/15 NO-OP MU15 (`evidence/b72_mutate.txt:16`).
| claim | ev | conf |
|---|---|---|
| G0 alpha + PLANS[8] + tech cols + B47/16 sha16 + cost 9/16 + m53m x10/x9 + m54g (29,42) 18->19 1->2 69->69 | `evidence/b72_orders2.txt:6` | V MU1 MU2 |
| G1 20-row effect table mode+4/thr/rounds/mask b360b3fa608de168 + 9 tile thr | `evidence/b72_orders2.txt:13` | V MU3 MU4 MU5 |
| G2 cost 9/16/25, raise-only pay, non-pay 0, tech gates, remaps 0xa/5/0xe, class gate | `evidence/b72_orders2.txt:19` | V MU3 MU4 MU6 MU7 MU8 MU9 |
| G3 founding (29,42) 304B head 1d002a000303 18->19 1->2 69->69; save heads 4f917df60d346ba3; 6 refusals | `evidence/b72_orders2.txt:27` | V MU10 MU11 |
| G4 crawler +0xbc 6->7 +0xc0 3->4; 4 negatives | `evidence/b72_orders2.txt:33` | V MU12 MU13 |
| G5 12 actions alpha+diff; e8a6c613b23b7d8d | `evidence/b72_orders2.txt:48` | V MU3 MU4 MU6 MU7 MU8 MU11 MU13 MU14 |
~~~B72
~~~M372
## M372 (s337-c3 SEMAPHORE 8/8). ACCEPT `scripts/m372_semaphore_cell.py` -> **`PASS M372: 8/8`** `b699a30c05573575` (`evidence/m372_semaphore_cell.txt:89`); harness **20/20, cov 8/8** (`evidence/m372_mutate.txt:34`).
| 8 refs text==byte; 5 STORE/3 READ; 4 stores `x&0x1800000`, 0 shifts | `:19,:55` | V MU7 A1 A2 |
| BINARY string: 0x58f030 flag=1 loops 31..0 min 8; emulation == INI `Semaphore=00000000` | `:28` | V MU1 MU2 A3 |
| parse: 5 base-2 / 6 base-16 (0x628720/0x62876b); counts GATED; round-trip | `:46` | V MU3 MU13 A4 |
| NOT packed: restore clears ~0x1800000 then ORs the cell; bits stay 23/24 | `:55` | V MU4 MU5 MU6 MU11 A5 |
| "Semaphore": 2 image-wide strings, referenced once (push); 0 data pointers | `:62` | V MU2 MU12 |
| bit23 0x59ef11+0x5a1446, bit24 0x5a1150; owners 59ec90/5a0fa0 GATED | `:71` | V MU4 MU8 MU9 |
| 0x92bdf0: 0 refs; 0 address dwords unaligned or aligned | `:78` | V MU10 A6 |
| OPEN: the bits' NOUNS; 4dc77c/57cb1e=zero | - | INF |

~~~M372
~~~B94
## B94 (s354-b42, P52, 6/6, 8mut NO-OP MU9) — B90 law `sim/playai*.py`: `sim.playai` **`PASS B94: 6/6 gates  digest 08b19713d110adbf`** (`evidence/b94_playai.txt:29`); mut `evidence/b94_mutate.txt:10`.
| claim | ev | conf |
|---|---|---|
| G0 pins f30/f50 m289 sav shards; start 2150 nb18 74d0f44ab9b9290b | `evidence/b94_playai.txt:7-8` | V MU1 |
| G1 FUN_0055f650 0 RNG, caps 3/4/5, (8,0) found; chooser 26/0 | `:10-11` | V MU2 |
| G2 law series [18,18,18,20,21,23,24] 6 founds f6 r3-6; f30 div t4 nb20v18 | `:13-16` | V MU3 |
| G3 sim.play m289 30/30 both; lit 30/30; dig 60350ca38ad13e3d/dc80dd91bdec42ad | `:18-19` | V MU4 |
| G4 f30 3/30, f50 3/50 div t4 nb20v18; m289 3 | `:21-24` | V MU5 |
| G5 blob 08b19713d110adbf 2828 B | `:26-27` | V MU6 |
| OPEN no RNG; caps decoded not run; plan=design; no destroys | BUILD_SPINE.md §B94 | OPEN |

~~~B94

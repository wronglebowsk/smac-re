# NAMED.md settled blocks - ROTATED VERBATIM (byte-exact) by scripts/b120_named_rotate.py (s358 B120 merge headroom)

~~~B113
## B113 (s357-p0, P70, 7/7, 8mut NO-OP MU8) — `python3 -u -m sim.calendar` -> `PASS B113: 7/7 gates` `88f4713ae2b865af` (`evidence/b113_calendar.txt:27`); `RUN PASS 8 mutants, NO-OP MU8` (`evidence/b113_mutate.txt:10`).
|claim|ev|conf|
|---|---|---|
|G0 pins 3 sha16; 30y, 574 sum, 153 rows, 212 ev|`evidence/b113_calendar.txt:2`|V MU1|
|G1 counts 18..22; trans 2163:1 2166:-1 2167/2170/2176/2180:1; drop (16,4,5); 4 transfers|`:5`|V MU2|
|G2 212 ev, item0 21/switch 14, item2 17, footer 216=212+4, 59 cont|`:8`|V MU3|
|G3 founders 62,66,69,75,79 res 18,18,19,20,21; destroy r65 live15|`:11`|V MU4 MU9|
|G4 dg 51d086960e067434; series dg d301c514c4a1ab59|`:14,16`|V MU5|
|G5 trace 28/30; t14/t28 early (2165,2179)|`:20-21`|V MU6|
|G6 x2 88f4713ae2b865af 3323B|`:24`|V MU7|
rotated B110+B100+B77 VERBATIM (evidence/b113_named_rotate.txt:4)

~~~B113
~~~B115
## B115 (s357-b46, P72, 6/6, 7mut NO-OP MU8) — `sim.screens` walk ONE shared World base(B93)->report(B105)->map(B110), enter/back; `python3 -u -m sim.screens` -> **`PASS B115: 6/6 gates  digest 524938965f524c18`** (`evidence/b115_screens.txt:29`; `evidence/b115_mutate.txt:9`; strip `:20,:22`).
- G0 pins + B93/105/110 pins [V MU1]; G1 1 live_state call shared world rebuild== [V MU2]
- G2 walk base>report>map>refused [V MU3]; G3 back==first visit png root refused [V MU4]
- G4 frames fa069aac/54c9e898/ae6fa2ce walk dbe547525197dde4 strip c01ebe0470e0bbc7 76047B cols== x2 [V MU3 MU5 MU6]
- G5 fresh equal sha 524938965f524c18 smac-screenwalk/1 [V MU7]; OPEN transitions/anim, B93/105/110 inherited

~~~B115
~~~B111
## B111 (s357-b42, P58->DONE) — `sim.foundtime` founding TIMING law: `PASS B111: 7/7  digest 123bf955e3225459` (`evidence/b111_foundtime.txt:28`); mut 8 MU8 (`evidence/b111_mutate.txt:10`); rot B67+B52+P29+B106 (`evidence/b111_named_rotate.txt:9`).
|claim|ev|conf|
|---|---|---|
|G0 pins p58_prod 9e0f1a60694070c7; 574 snaps 30b; QUEUE 216 item0 21|`evidence/b111_foundtime.txt:5`|V MU1|
|G1 law bytes 0056cdf0->0055f650->004cca50 plan8 zero RNG|`evidence/b111_foundtime.txt:8`|V MU2|
|G3 law founders 12,16,19,25,29 + destroy 15; series 30 turns|`evidence/b111_foundtime.txt:16`|V MU4|
|G4 trace live map 14->15, 28->29; 0 missing/extra|`evidence/b111_foundtime.txt:19`|V MU5|
|G5 anti-copy state only; G6 digest 123bf955e3225459 1805 B|`evidence/b111_foundtime.txt:22`,`evidence/b111_foundtime.txt:25`|V MU6 MU7|

~~~B111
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
~~~B73
## B73 (s350-b41, P32, 6/6) — `sim.playcli` play CLI: new game + plan via sim.orders -> B44 loop -> HUD text + B8 image. `python3 -u -m sim.playcli` -> **`PASS B73: 6/6 gates`** `digest 73128ed88c67f8ad` (`evidence/b73_playcli.txt:22`); 7mut.
| claim | ev | conf |
|---|---|---|
| G0 pins, plan 515732d2f8a128cd, ORDERS 0x18/4 | `evidence/b73_playcli.txt:5` | V MU1 |
| G1 no-plan trace_digest 953df090e2ab3b41 == play --new pin | `evidence/b73_playcli.txt:8` | V MU2 |
| G2 plan 6t 3 order+8 exec cid0(34,42) cid7(22,42) terra 0x109003 | `evidence/b73_playcli.txt:11` | V MU3 |
| G3 HUD 50t 2200 23/1 122/9 119 0; plan 2156 18/1 118/6 75 0 | `evidence/b73_playcli.txt:14` | V MU4 |
| G4 image 242539 B 2156 cid0/7 moved, 3 diffs x2 | `evidence/b73_playcli.txt:17` | V MU5 |
| G5 state digest d1381b300aba68a5 x2 == sha16 file | `evidence/b73_playcli.txt:20` | V MU6 |
| OPEN: UI issuer; image pass-through grid/bases/block-A; HUD text; AI pos | `evidence/b73_playcli.txt:21` | OPEN |
~~~B73
~~~M287
## M287 — VERBATIM at `docs/named-archive-m376-rows2.md` (sha1 `723e6eebf7c77ff80793a5cb69a29e7bfa2014e0`, 1853 B); this stub governs: the in-game MENU pane is NOT the dialog family (four click paths, zero +0x4c dispatch, static 5/5); the LIVE half is INSTRUMENT-INVALID per M293

~~~M287
~~~M286
## M286 — VERBATIM at `docs/named-archive-m376-rows.md` (sha1 `25eb67cd987ee7825bf1f90568f4b056ebae42c9`, 1465 B); this stub governs: the REALLYQUIT message dialog is family 0x67164c but does NOT dispatch +0x4c on clicks (static 5/5); the LIVE half is INSTRUMENT-INVALID per M293

~~~M286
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
~~~M309
## M309 (s271, STATIC, zero box; mutation-tested) - FUN_0056d350 is the GOAL-list insert-or-max of the same 8380-B block record; its -1 6th argument is the entry's +0C OWNER dword, and -1 = unbound
  — VERBATIM at `docs/named-archive-m364-rows.md` (sha1 `52950c428be9`, 2812 B); this stub governs.


~~~M309
~~~M364
## M364 (s334-chain2, STATIC 24/24) — the faction-relations bits have NOUNS: 0x1 = PACT, 0x8 = AT WAR (V, string-keyed); the other 11 are standing flags (INF). ev `evidence/m364_bitnouns.txt:131` - FULL rows VERBATIM at `docs/named-archive-m385-m364-rows.md` (sha1 `09e3ab976eac1c1e47bfca55e930439b54501bb2`, 1967 B); this stub governs.
~~~M364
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

# NAMED.md blocks P29-ANS/B70/B98/B93/B110/B52/B85/B80/B77/M335/B106/B92/B104/B96 - ROTATED VERBATIM (byte-exact) by scripts/b114_named_rotate.py (s357 lane b41, B114 merge headroom rotation)

~~~P29-ANS
## P29-ANS (s351-b43, P29 -> READY B81) — original RNG is clock-seeded. `python3 -u scripts/p29-ans_probe.py` -> **`PASS P29-ANS: 6/6 gates  digest 2b8d5d0f72f90a9d`** (`evidence/p29-ans.txt:8`); `scripts/p29-ans_mutate.py` -> `RUN PASS 7 mutants, NO-OP MU7` (`evidence/p29-ans_mutate.txt:8`).
| claim | ev | conf |
|---|---|---|
| G0 trace `seed` = harness `random.randrange`; no game seed | `scripts/smac_play.py:2994,3047-3049` | V MU1 |
| G1 two RNGs: CRT *0x343fd+0x269ec3 TLS; LCG ds:0x999fa0 *0x19660d+0x3c6ef35f | `ghidra_out/shard_023.c:195-220,4795-4800`, `shard_020.c:15694-15708`, `shard_021.c:13-38` | V MU2 |
| G2 seeded from timeGetTime at FUN_005804a0 (new-game/load) | `ghidra_out/shard_014.c:25938-25941,25092`, `shard_013.c:12763`, `shard_015.c:26568-26569` | V MU3 |
| G3 not in .SAV (B ends 0x92a270; no section 0x999fa0/0x92a380) | `SAVE_FORMAT.md:103-127`, `evidence/p29_rng.txt:39-44` | V MU4 |
| G4 x2 loads 0x999fa0 3613281997 vs 2381211618 = 6 steps past clock 3882359551/3882405436 | `evidence/p29_rng.txt:50-54` | V MU5 |
| G5 m289 30/30 pins stand; 50t 7e9a0c60b2b30c43 secondary score 5 not ratcheted; seed replay UNMODELED | `docs/golden-policy.md:62`, `evidence/b70_blocked.txt:5-10` | V MU6 |

~~~P29-ANS
~~~B70
## B70 (s350-b43, P29, BLOCKED, probe 4/4, 7mut MU7) — golden-50 recording does not extend m289: original non-deterministic (`scripts/b70_probe.py`).
`scripts/b70_probe.py` -> **`PASS B70-PROBE: 4/4 gates`** `digest d495ef0d17ab2fa8` (`evidence/b70_blocked.txt:11`), `scripts/b70_mutate.py` -> `RUN PASS 7 mutants, NO-OP MU7` (`evidence/b70_mutate.txt:9`).
| claim | evidence | conf |
|---|---|---|
| G0 4 pins + seeds 1610377107/310993344/137844099: 50 rows 2150->2200 from 2150/18/pl3/1/6; retry 8 rows | `evidence/b70_blocked.txt:3` | V MU1 MU8 |
| G1 prefix 10/30 rows; first mismatch k6 2156 b70 nb 19 vs m289 18; uo k10 2160 7 vs 6 | `evidence/b70_blocked.txt:5` | V MU2 MU3 |
| G2 retry vs m289 6/8 k7 year 2157 18 vs 19; retry vs b70 5/8 k6 year 2156 18 vs 19 | `evidence/b70_blocked.txt:7` | V MU4 MU5 |
| G3 sim score vs fresh trace 5 both modes (k6 2156 nb 18 vs 19); vs m289 30/30 | `evidence/b70_blocked.txt:9` | V MU6 |
| OPEN: extend golden past t30, keep 30/30 m289 | `evidence/b70_blocked.txt:9` | OPEN |

~~~B70
~~~B98
## B98 (s354-b41, P56, 8/8, 12mut NO-OP MU13) — `sim.combat5`: fe310 base factor + cf4c0 8-ring tail. `python3 -u -m sim.combat5` -> **`PASS B98: 8/8 gates  digest 2f7904f935ffe721`** (`evidence/b98_combat5.txt:20`); `b98_mutate.txt:15`; rot Method (`b98_named_rotate.txt:2`).
| claim | ev | conf |
|---|---|---|
| G0 pins spans/anchors/ring/alpha | `:3` | V MU1 |
| G1 fe310 arms 2/3/4; B92 2/4 vs 3 | `:5` | V MU2 MU3 MU4 |
| G2 febe0_5 d=2*f*ap(d0,26) md50/100 | `:7` | V MU3 MU5 |
| G3 8-ring classes/tie/bounds/wrap/base offsets | `:9` | V MU6 MU7 |
| G4 no-base dmg 2/9/29/19; foreign capture MP bit | `:11` | V MU8 MU9 |
| G5 local_8/14, 985ab8 4/0x8000, msgs, preview | `:13` | V MU10 |
| G6 x2; G7 B52/B69/B76/B85/B92 ca850e1e579de04b | `:15`,`:17` | V MU11 MU12 |
| OPEN road/anim/UI, 25-ring, 985* globals, rand | `:21` | OPEN |

~~~B98
~~~B93
## B93 (s353-b46, P51, 6/6, 6mut NO-OP MU6) — base screen from live state `sim/basescreen*.py`; `python3 -u -m sim.basescreen` -> **`PASS B93: 6/6 gates  digest 4057d1dc377af633`** (`evidence/b93_basescreen.txt:25`); PNG sha16 876aab3935fa5453 (`:18`); 6mut NO-OP MU6 (`evidence/b93_mutate.txt:8`).
| claim | ev | conf |
|---|---|---|
| G0 pins script/alpha/fixture/Icons/sav + OCR labels + BASE_WORDS | `:19` | V MU1 |
| G1 live World base0 University Base pop3 queue2 fac[1,8] gross2 vs save decode; rival base1 | `:20` | V MU2 |
| G2 PRODQUEUE xs500 caption substituted rect 139,402,639,588 3 buttons | `:21` | V MU3 |
| G3 pinned menu/tabs literals, stats, facpanel names + rects in screen | `:22` | V MU4 MU7 |
| G4 PNG 800x600 RGB x2 differs Icons; png sha16 876aab3935fa5453; model digest 4057d1dc377af633 | `evidence/b93_basescreen.txt:23` | V MU5 |
| G5 determinism x2 same model/digest/PNG | `:24` | V MU5 |
| OPEN CPane base screen not Script.txt; NUTRIENTS/etc unrendered | BUILD_SPINE.md §B93 | OPEN |

~~~B93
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
~~~B52
## B52 (s347-b43, P3, 6/6, 13 mutants NO-OP MU11) — combat resolution (`sim/combat.py`): attack-resolution law. `python3 -u -m sim.combat` -> **`PASS B52: 6/6 gates`** `digest 2269ba678d88a622` (`evidence/b52_combat.txt:23`), x2 (`:21-22`); 13/13 (`evidence/b52_mutate.txt:14`).
| claim | evidence | conf |
|---|---|---|
| G0 alpha tables 21/10/7/4/3/13 + function-scoped binary anchors | `evidence/b52_combat.txt:2-4` | V MU1 MU12 |
| G1 A=32W(m+6) D=32A(m+6) 256/256, 1152/576; psi 3:2/1:1/1:1; plan 0x0c D=1 HP=1; maxHP 10*clamp(reactor,1,3) | `:5-8` | V MU2 MU7 MU9 MU13 |
| G2 RULES 21..41 == alpha sum 810; mod ((100+rule)*x)//100, penalty (100-rule) | `:9-11` | V MU3 MU8 |
| G3 hit P(rand()%A>rand()%D): P(256,256)=32640/65536, P(384,256)=65408/98304 | `:12-14` | V MU4 |
| G4 normal 1 HP (10 hits), tie->defender, alternation 19 rounds, psi hit=reactor, plan12 1 round | `:15-17` | V MU5 MU9 |
| G5 no 0x93329c store; promotion <6/plan<8 or armor>1, <=2 auto else 50%, +1 cap 6 | `:18-20` | V MU6 MU10 |
| OPEN UNMODELED: modifier triggers, stacks, retreat, artillery/airdrop, AI odds, rescaled gate, no fight oracle | `:24` | OPEN |

~~~B52
~~~B85
## B85 (s352-b42, P43, 9/9, 9mut MU10) — `sim/combat3.py`: `sim.combat3` -> **`PASS B85: 9/9 gates  digest 6bf7ba511743b5ee`** (`evidence/b85_combat3.txt:22`); mut `evidence/b85_mutate.txt:12`; rot M307/M325/B12 (`evidence/b85_named_rotate.txt:2`, rotate2/rotate3 same `.txt:2`).
| claim | ev | conf |
|---|---|---|
| G0 alpha+anchors+spans+B69 | `:3` | V MU1 |
| G1 probe 0x0b parsed 0x5a6cd0/fe5b0 | `:5` | V MU2 |
| G2 facility 0x927a68/trunc/0x8000 | `:7` | V MU3 |
| G3 FUN_00501fc0 capture/flags/score | `:9` | V MU4 |
| G4 retreat 0x40000/0x1000/notify | `:11` | V MU5 |
| G5 overrun flags|=8 pop-1 nerve//2 | `:13` | V MU6 |
| G6 SURVIVE/WIN/LOSS/RETREAT 6 args | `:15` | V MU7 |
| G7 determinism rows+digest | `:17` | V MU9 |
| G8 B52/B69/B76 regress unchanged | `:19` | V MU8 |
| OPEN text/tables/FUN_0047fa90/chooser | `:23` | OPEN |

~~~B85
~~~B80
## B80 (s351-b41, P39, 8/8, 12mut NO-OP MU12) — mid-run SAV save/reload (`sim/savemid.py`, `sim/savemidcore.py`; `savewriter.build_image` +`unit_records=`). `python3 -u -m sim.savemid` -> **`PASS B80: 8/8 gates  digest 33e0d9c0c51a0d90`** (`evidence/b80_savemid.txt:26`); 12mut NO-OP MU12 (`evidence/b80_mutate.txt:14`); rot B71 (`evidence/b80_named_rotate.txt:2`).
| claim | ev | conf |
|---|---|---|
| G0 pins; G1 live @20 y2170 nb22 nu116 uo3 | `evidence/b80_savemid.txt:3`, `:7` | V MU1 MU2 |
| G2 re-parse field-for-field | `evidence/b80_savemid.txt:10` | V MU3 MU4 MU5 MU6 |
| G3 reload==live; G4 continue 33e0d9c0c51a0d90 | `evidence/b80_savemid.txt:13-16` | V MU7 MU8 |
| G5 controls; G6 mid 54620cfe5c38e7a0 x2; G7 SCORE 30 | `evidence/b80_savemid.txt:19-25` | V MU9 MU10 MU11 |
| OPEN: loop-read fields only; expansion re-installed; trace re-attached | `evidence/b80_savemid.txt:4` | OPEN |

~~~B80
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
~~~M335
## M335 (s317-chain2, pick (x6), STATIC 7/7) — the difficulty LADDER: `ds:0x985aec` indexes alpha.txt's six `#DIFF` names at `0x94d2ac` in file order; 4 = Thinker, 5 = Transcend - FULL rows VERBATIM at `docs/named-archive-m387-m335-rows.md` (sha1 `3414cbfc831e5ffd1e9df8ed54757cb2061a8ee2`, 2355 B); this stub governs.
~~~M335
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
~~~B92
## B92 (P50, 8/8, 10mut MU11) — `sim.combat4` -> **`PASS B92: 8/8 gates  digest ca850e1e579de04b`** (`evidence/b92_combat4.txt:20`); `b92_mutate.txt:13`; rot B25 (`b92_named_rotate.txt:2`).
| claim | ev | conf |
|---|---|---|
| G0 RULES21..41, ABIL bits, CHASSIS, 12 spans, 30 febe0 lines order | `:3` | V MU1 |
| G1 att arms 28/33/29/41/27/25/31, x3/2, rows 22-24/26 | `:5` | V MU2 MU3 |
| G2 def arms 21/32/34/35/36/37/38/39/40, mirror 30/31, probe+psi x4, bf 3 | `:7` | V MU4 MU5 |
| G3 air-drop: 5 refusals, flag 0x20, MP, msgs, dmg cap, row 28 | `:9` | V MU6 |
| G4 rating 5ac550/650 + cap 256/85/256/0 | `:11` | V MU7 |
| G5 native: thr, psi raw, se bit2 4/0/2, 27/41 off, opp0 +1 | `:13` | V MU8 |
| G6 x2; G7 B52/B69/B76/B85 pin | `:15`,`:17` | V MU9 MU10 |
| OPEN dialog, fe310, landing tail, tables, scramble, PRNG | `:21` | OPEN |

~~~B92
~~~B104
## B104 (s355-b41, P62, 8/8, 11mut NO-OP MU12) — `sim.combat6`: air-drop dir `local_c^4` + combat message layer. `PASS B104: 8/8 gates  digest 8c95574833afef75` (`evidence/b104_combat6.txt:20`; mut `b104_mutate.txt:14`).
| claim | ev | conf |
|---|---|---|
| G0 spans/anchors/17 sites; live ADVISOR/PANE id | `:3` | V MU1 |
| G1 dir=ring^4; arrival->target; facing 0x9332a1 | `:5` | V MU2 MU3 |
| G2 16 tokens sink/dur/pcx; captions 15/16 | `:7` | V MU4 MU7 |
| G3 4 COMBAT* 5000 6 slots flag_920434&def | `:9` | V MU5 |
| G4 6 refusals -5000 iff marks&1&human; AI script pane | `:11` | V MU6 MU7 |
| G5 MORALE/2, SURPRISE, AIRSCRAMBLE, HUSKS | `:13` | V MU8 MU9 |
| G6 x2; G7 B52..B98 unchanged | `:15`,`:17` | V MU10 MU11 |
| OPEN DAT_00920434 label; 0x8f7944 lists | `:21` | OPEN |

~~~B104
~~~B96
## B96 (s354-b44, P54, 4/4, 4mut MU5) — `python3 -u -m sim.rngattr` -> **`PASS B96: 4/4 gates  digest 9a4ac988e66311e2`** (mut `evidence/b96_mutate.txt:6`; `evidence/b96_rngattr.txt:149`).
| claim | ev | conf |
|---|---|---|
| G0 census pins 42 shards/10284/272/91 fns digest ae0194d0912143e7 | `:145` | V MU1 |
| G1 graph bytes 10284/10268 names/25645 edges/8927 out, edge digest 44da037321a3e574; anchors roots posctrl | `:146` | V MU2 |
| G2 roots 2436/77, 2666/84, 2371/69, 2358/67; reach 2666; 91=84+7; roles 170/92/9/1 | `:9,11-15,147` | V MU3 |
| G2 unr 7: 4da2c0 4e1280 4e12f0 583c70 5aa310 5b1f80 625ae7; CRT 56df40 22, 59ec90 19; LCG 546800 22, 519b00 11 | `:16-30,135-142` | V MU3 |
| G3 digest 9a4ac988e66311e2 x2, blob 24917 B | `:148` | V MU4 |
| B95 optional skipped (not merged) | `evidence/b96_b95_optional.txt:1-2` | OPEN |
~~~B96

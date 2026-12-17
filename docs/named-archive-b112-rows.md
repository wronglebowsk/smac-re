# NAMED.md blocks B106 B103 B107 P29-ANS B98 B93 M308 B70 B52 B58 B80 B82 - ROTATED VERBATIM (byte-exact) by scripts/b112_named_rotate*.py (s357-b44)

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
~~~B103
## B103 (s355-p0, P61, 6/6, 25mut NO-OP MU14) — `sim.regress` drift triage: 11/11 dispositions from frozen B97; rot B65 (`evidence/b103_named_rotate.txt:1`). `python3 -u -m sim.regress` -> **`PASS B103: 6/6 gates  digest 195261c7dac6917b`** (`evidence/b103_drift.txt:80`); mut `evidence/b103_mutate.txt:27`.
| claim | ev | conf |
|---|---|---|
| G0 frozen man+table pins; 9 applied | `evidence/b103_drift.txt:7-8,:73` | V MU1-3 MU9 MU10 |
| G1 classifier 8 + selfchecks 3 green | `evidence/b103_drift.txt:74` | V MU15 |
| G2 11 rows stale6/superseded3/env2/unexp0; digest fbaa5038a83e276e | `evidence/b103_drift.txt:9-21,:75` | V MU4-7 DR* |
| G3 live 43/3/2, digest 6d6346881f2e6c02 | `evidence/b103_drift.txt:71,:76` | V MU3 MU8-10 |
| G4 autosaves 2168..2172!=2208..2212, sig0/17, SE 9a574116c6fb750d | `evidence/b103_drift.txt:77` | V MU11 |
| G5 digest 195261c7dac6917b x2 | `evidence/b103_drift.txt:78-79` | V MU12 MU13 |
| OPEN autosave corpus NOT restored; 3 superseded stay CHANGED | `evidence/b103_drift.txt:12,14,16-18` | OPEN |

~~~B103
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
~~~M308
## M308 (s268, STATIC, zero box; s269 review) — FULL rows VERBATIM at `docs/named-archive-m339-rows.md:8` (§rotation-1 marker at `:7`, s320-chain2 headroom rotation, sha1 `07cec1770614`; re-asserted by `scripts/m339_named_rotate.py --verify`); this stub governs. `0x4ddcf1`'s UNATTRIBUTED edge is CLOSED by `## M339`: nonzero `jge` = callee 0x5f1394's result cell `[obj+0xa40]`.

~~~M308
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
~~~B58
## B58 (s348-b41, P17, 7/7, 9mut NO-OP MU9) — start parity: `--new` at m289 turn-0 (`sim/startparity.py`). ACCEPT `sim.startparity` -> **`PASS B58: 7/7 gates`** `digest c3d0bb8416f0f16f` (`evidence/b58_startparity.txt:26`), 9/9 (`evidence/b58_mutate.txt:11`); play 3 (`evidence/b45_play.txt:44`), pipe (`evidence/b53_pipeline.txt:77`).
| claim | evidence | conf |
|---|---|---|
| G0-G2 pins; hdr 2150/18/3/1/6, t1 2151/18/1/6 == seed/PRE 18 | `evidence/b58_startparity.txt:5`, `:8`, `:11` | V MU1 MU2 MU3 |
| G3 POST 23 == PRE 18 + 7F - 2D, 5 surv, 77d48caeb9fe3213; G4 start==seed bytes 74d0f44ab9b9290b, +5x304B | `evidence/b58_startparity.txt:14`, `:17` | V MU4 MU5 |
| G5 t1 18/1/6, score 3 (t4 nb 20!=18), POST rival 0; G6 digest x2 | `evidence/b58_startparity.txt:20`, `:23` | V MU6 MU7 MU8 |
| RATCHET SCORE_NEW 0->3, BASELINE 0->3; shift reddens | `evidence/b45_play.txt:17`, `evidence/b53_pipeline.txt:73` | V MU7 |
| OPEN: POST end-state; founder replay B59; seed header-only | `evidence/b58_startparity.txt:25` | OPEN |

~~~B58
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
~~~B82
## B82 (s346-b43, P40, 5/5, 8mut NO-OP MU9) — seed-pin recording (`sim/seedpin*.py`). **`PASS B82: 5/5 gates  digest 24aa5a033cd060ac`** (`evidence/b82_seedpin.txt:29`), 8mut NO-OP MU9 (`evidence/b82_mutate.txt:10`); rot M302+B33 (`evidence/b82_named_rotate.txt:3`).
| claim | ev | conf |
|---|---|---|
| G0 forced 0x12345678 (305419896) sites 5804b6/5804c1/5b0a01; CRT srand+LCG 0x999fa0 305419896; traces e4bf6767cc3168ec/f31ddcfcd3f649be | `evidence/b82_seedpin.txt:15`, `evidence/b82_gdb_a.log:38-43`, `evidence/b82_hook.gdb:16` | V MU1 MU2 MU3 |
| G1 2 launches (seeds 1018183755/327814152) 30/30 rows equal; probe | `evidence/b82_seedpin.txt:19` | V MU4 |
| G2 identity 30; 4 perts; drop/extra | `evidence/b82_seedpin.txt:22` | V MU5 MU8 |
| G3 sim 6/30 both modes t7 nb 19!=18; m289 30/30 pins 30 | `evidence/b82_seedpin.txt:25` | V MU6 |
| G4 digest 24aa5a033cd060ac, 7652 B pin | `evidence/b82_seedpin.txt:27` | V MU7 |
| OPEN new sample; t/dt/handled/screens excluded; 11109 unforced | `evidence/b82_seedpin.txt:9` | OPEN |

~~~B82

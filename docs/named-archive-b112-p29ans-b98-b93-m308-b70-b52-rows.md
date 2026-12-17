# NAMED.md blocks P29-ANS, B98, B93, M308, B70, B52 - ROTATED VERBATIM (byte-exact) by scripts/b112_named_rotate3.py (s357-b44)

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

# NAMED.md `## B67`/`## B52`/`## P29-ANS`/`## B106` - ROTATED VERBATIM (byte-exact) by scripts/b111_named_rotate.py (s357 lane b42, B111 headroom rotation)

~~~B67
## B67 (s349-b41, P26, 7/7, 11mut NO-OP MU8) — human order injection in sim.play: `--orders-file` plan via sim.orders. `python3 -u -m sim.orderplay` -> **`PASS B67: 7/7`** `digest ef48ba6df93b94a8` (`evidence/b67_orderplay.txt:25`); 11/11 (`evidence/b67_mutate.txt:11`).
| claim | ev | conf |
|---|---|---|
| G0 pins; 6 Scouts cids [0,3,7,11,15,21] (28,42) tile 0x101003; ORDERS 9 move_to 0x18; plan f4253de71d44f5c8 | `evidence/b67_orderplay.txt:5` | V MU1 |
| G1 no-orders byte-identical: c3d0bb8416f0f16f / 2d24f3c11964dcc9, 0 human events | `evidence/b67_orderplay.txt:8` | V MU2 |
| G2 plan: 11 events (3 order+8 exec), ordinals [0,1,2] cids [0,3,7] bytes [0x18,4,0x18], CLI >0, 7 bad plans rejected | `evidence/b67_orderplay.txt:11` | V MU3 MU9 |
| G3 move_to law <=2 steps 3MP parity; cid0->(36,42) t0-1, cid7->(22,42) t2-3; replay equal | `evidence/b67_orderplay.txt:14` | V MU4 MU10 |
| G4 terraform byte 4 thr 8 accum 2/4/6 t3 mask 0x101003->0x109003, grid unchanged | `evidence/b67_orderplay.txt:17` | V MU5 |
| G5 digest x2 795cce4643ae1a80; obs==no-plan; G6 rivals no-hook 0, issue-only 3/0, parity stuck | `evidence/b67_orderplay.txt:20`, `:23` | V MU3 MU6 MU7 MU11 |
| OPEN: UI issuer, human combat/home, save grid not rewritten, terraform not yields, AI ignores human pos | `evidence/b67_orderplay.txt:24` | OPEN |

~~~B67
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

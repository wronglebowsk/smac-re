# NAMED.md blocks B47, B41 - ROTATED VERBATIM (byte-exact) by scripts/b53_named_rotate3.py (s347, B53 merge headroom)

~~~B47
## B47 (s346, P7, Tier A 9/9, 20 mutants + NO-OP MU10 MU11) — `sim/terrain.py`: `python3 -u -m sim.terrain` -> **`PASS B47: 9/9 gates`** `35b4451418c28f5f` (`evidence/b47_terrain.txt:39`); harness (`evidence/b47_mutate.txt:25`); oracle `evidence/b47_table.txt:22`.
| claim | evidence | conf |
|---|---|---|
| template 0x6938e0 20x32: road 0x4/magtube 0x8/forest 0x200000/borehole 0x1000000/monolith 0x2000; SET&CLR self-overlap rows [2,3,4,12,13,14] clear-then-set (CLR-disjoint RETRACTED); oracle digest | `evidence/b47_terrain.txt:12-14` | V MU2 MU2b MU2c MU2d G1 |
| threshold 2*work all 20; solar 8/12/16; road 4; magtube 8 | `:17-20` | V MU4 G3 |
| 17 CHECK pairs pinned (digest e01537ba6924ba27, per-file counts, landmark lines); landmarks 24/4/8 | `:21-23` | V MU5 MU5b MU5c MU5d G4 |
| recorded-chain replay: raise 10 ev 4..24, m37c2, road 2/C ->0x108006, magtube 2,4,6,C ->0x10800e; class5=1 inferred | `:24-27` | V MU6 MU6b MU6c G5 |
| RESOURCEINFO ocean/base/forest/monolith/borehole; no-cap borehole (0,6,2) +4 psi | `:28-33` | V MU7 G6 |
| bonus special k -> resource k only (full matrix), farm +1, improved sea 2,1,3, adv-eco +1, recycling bits 3/0x1a (1,1,1); remaps; STORE 0x9/0xa/0x14/0xe | `:15-16`, `:34-37` | V MU3 MU3b MU3c MU8 MU8b G2/G7 |

~~~B47
~~~B41
## B41 (s346, slice P1, BUILD 10/10, 12 mutants: 11 killers + NO-OP MU10; every gate G0-G9 has a killer) — new game from scratch in sim: `sim/newgame.py` composes B14 scan -> B13 dispatch -> B10 ledger -> B8 writer (`bases_override`) -> B2 re-parse -> B6 headless 5-turn play. `python3 -u -m sim.newgame` -> **`PASS B41: 10/10 gates`** `digest 77d48caeb9fe3213` (`evidence/b41_newgame.txt:49`), two builds identical; harness 12/12 (`evidence/b41_mutate.txt:13`).
| claim | evidence | conf |
|---|---|---|
| G0 pins: 6 inputs sha256[:16]-pinned (sav/log/census/trace/map/rules) | `evidence/b41_newgame.txt:38` | V MU9 |
| G1 seed == golden start: save (18,2150,3) == census PRE, trace start 2150/18 | `:39` | V MU7 |
| G2 pod 52-B round-trip: x/y/owner read back from the record 7/7; events' FOUND == golden | `:40` | V MU6 |
| G3 B14 scan: self-argmax esi==0 own site value>0 7/7; ungated loses fac1(27,29) | `:41` | V MU1 |
| G4 B13 dispatch: gated founds own tile 7/7 == golden; distant never; ungated at FAR_TARGET (not own tile) | `:42` | V MU2/MU6/MU12 |
| G5 op stream 9/9 pre-counts == recorded cnt, all landed, peak 24 end 23 == POST 23 | `:43` | V MU3 |
| G6 write -> re-parse: +5x304 B = 244,059 B, tail identical, 23/23 records | `:44` | V MU3/MU5 |
| G7 m289 post-founding parity: count 23, 5 survivors present, 2 destroyed absent, 7 factions | `:45` | V MU3/MU4/MU5 |
| G8 B6 plays the re-parsed image 5 turns 2150->2155, validate 4/4, 7x5 rounds | `:46` | V MU8 |
| G9 determinism: digest 77d48caeb9fe3213 x2, image sha 1be1d97caa11e29d x2 | `:47` | V MU11 |
~~~B41

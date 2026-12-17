# NAMED.md blocks B70/B98/B93/B85/B80/M335/B92/B104/B96 - ROTATED VERBATIM (byte-exact) by scripts/b114_named_rotate.py (s357 lane b41, B114 merge headroom rotation)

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
~~~M335
## M335 (s317-chain2, pick (x6), STATIC 7/7) — the difficulty LADDER: `ds:0x985aec` indexes alpha.txt's six `#DIFF` names at `0x94d2ac` in file order; 4 = Thinker, 5 = Transcend - FULL rows VERBATIM at `docs/named-archive-m387-m335-rows.md` (sha1 `3414cbfc831e5ffd1e9df8ed54757cb2061a8ee2`, 2355 B); this stub governs.
~~~M335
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

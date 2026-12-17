## B114 (s357-b41, P71, 7/7, 14mut NO-OP MU16) — sim.destroy PASS 7/7 fd8ae4a37bb8affe (`evidence/b114_destroy.txt:32`; `evidence/b114_mutate.txt:16`).
- G1 `evidence/b114_destroy.txt:7` guard pop--/0->FUN_004e4e10 else owner,g18:=0,prev,g7=0x32 [V MU2 MU3 MU13]
- G2 `evidence/b114_destroy.txt:10` FUN_004e4e10 shift-left; RETRACTS B10 [V MU4]
- G3 `evidence/b114_destroy.txt:13` census 15/13 re-read [V MU5 MU15]
- G4 `evidence/b114_destroy.txt:18` 574 rows: 4 transfers, destroy (2166,16,4,5), cede no pop [V MU6 MU7 MU14]
- G5 `evidence/b114_destroy.txt:27` destroy=pop-1 starve; (2174,4,4) resid -1 OPEN [V MU8 MU9]
- G6 `evidence/b114_destroy.txt:31` replay 574/30, pop drift {-1,0,+1} [V MU10 MU11]
## B111 (s357-b42, P58->DONE) — `sim.foundtime` founding TIMING law: `PASS B111: 7/7  digest 123bf955e3225459` (`evidence/b111_foundtime.txt:28`); mut 8 MU8 (`evidence/b111_mutate.txt:10`); rot B67+B52+P29+B106 (`evidence/b111_named_rotate.txt:9`).
|claim|ev|conf|
|---|---|---|
|G0 pins p58_prod 9e0f1a60694070c7; 574 snaps 30b; QUEUE 216 item0 21|`evidence/b111_foundtime.txt:5`|V MU1|
|G1 law bytes 0056cdf0->0055f650->004cca50 plan8 zero RNG|`evidence/b111_foundtime.txt:8`|V MU2|
|G3 law founders 12,16,19,25,29 + destroy 15; series 30 turns|`evidence/b111_foundtime.txt:16`|V MU4|
|G4 trace live map 14->15, 28->29; 0 missing/extra|`evidence/b111_foundtime.txt:19`|V MU5|
|G5 anti-copy state only; G6 digest 123bf955e3225459 1805 B|`evidence/b111_foundtime.txt:22`,`evidence/b111_foundtime.txt:25`|V MU6 MU7|

## B115 (s357-b46, P72, 6/6, 7mut NO-OP MU8) — `sim.screens` walk ONE shared World base(B93)->report(B105)->map(B110), enter/back; `python3 -u -m sim.screens` -> **`PASS B115: 6/6 gates  digest 524938965f524c18`** (`evidence/b115_screens.txt:29`; `evidence/b115_mutate.txt:9`; strip `:20,:22`).
- G0 pins + B93/105/110 pins [V MU1]; G1 1 live_state call shared world rebuild== [V MU2]
- G2 walk base>report>map>refused [V MU3]; G3 back==first visit png root refused [V MU4]
- G4 frames fa069aac/54c9e898/ae6fa2ce walk dbe547525197dde4 strip c01ebe0470e0bbc7 76047B cols== x2 [V MU3 MU5 MU6]
- G5 fresh equal sha 524938965f524c18 smac-screenwalk/1 [V MU7]; OPEN transitions/anim, B93/105/110 inherited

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

## P58-ANS (s356-b43, P58->READY B111) — n100 prod calendar: `PASS P58-ANS: 6/6  digest 5eca84b5e553b6ee` (`evidence/p58_prod.txt:202`); mut 25 NO-OP MU7 (`evidence/p58_mutate.txt:26`).
|claim|ev|conf|
|---|---|---|
|G0 pins 5 files, clock 0x12345678, A==B 1159|`evidence/p58_prod.txt:2`|V MU1|
|G1 traces 30r A==B; deltas 12,14,16,19,25,28|`evidence/p58_prod.txt:3`|V MU5|
|G2 5 founders r62,66,69,75,79 res 18,18,19,20,21; AIPOD>PODCALL>FOUNDCALL|`evidence/p58_prod.txt:4`|V MU3|
|G3 574 snap/216 QUEUE; 21 Colony/14 switch; head 152/153, destroy r65|`evidence/p58_prod.txt:5,200-201`|V MU2 MU4 MU9|
|G4 live founders 12,16,19,25,29, destroy 15; trace 14/28 early|`evidence/p58_prod.txt:6`|V MU5|
|G5 A/B blob digest aa1e59b6acb68ae4 1410B|`evidence/p58_prod.txt:7`|V MU6|

## B110 - ROTATED VERBATIM to `docs/named-archive-b113-b110-b100-b77-rows.md` (sha1 `7a33bacdcf046c22f3cf18bdeaf8c4c9ab5a939e`, 896 B): (s356-b46, P68, 5/5, 8mut NO-OP MU8) — `sim.mapscreen` main map screen from live state: full 64x64 world, scale 8 into pane (0,25,800,548)=H. One line per archived claim:
- path tokens: `evidence/b110_mapscreen.txt:23` `evidence/b110_mutate.txt:10` `evidence/b110_mapscreen.txt:18`

## B109 (s356-b41, P67, 8/8) — sim.diplo2. PASS B109 8/8 digest 5243883b33d00232 (evidence/b109_mutate.txt:12; evidence/b109_diplo2.txt:70).
| claim | ev | conf |
|---|---|---|
| G0 161i b20f5818dee2d861 pins | `:3` | V MU1 |
| G1 30/30 dfa17ce451cf8b29==bytes;16/16 | `:36` | V MU2 MU3 |
| G2 2560w;G3 16ev | `:38`,`:56` | V MU4 MU5 |
| G4 lease50/expelS1; G5 B57 digest e309f628c0c0e92a 270r | `:60`,`:63` | V MU5 MU6 MU7 |
| G6 x2 5243883b33d00232; G7 B36/B51/B57 | `:68-69`,`:65` | V MU8 MU9 |
| OPEN AI=B57; B-bits | `:70` | OPEN |

## B107 (s356-b42, P65, 8/8, 9mut NO-OP MU10) — sim.prodvisit: static visit phase, digest c58c2c752b8271fe (`evidence/b107_prodvisit.txt:33`).
|claim|ev|conf|
|---|---|---|
|G0 pins+17 anchors; G1 order 520540<556690<5a1ad0|`:4-8`|V MU1 MU2|
|G2 4ef6d0->4e5ae0->4f6030+4e5560; G3 caps 3/4/5|`:10-14`|V MU3 MU4|
|G4 2 callers 0050d140/0056cdf0; G5 5 trace cases|`:16-25`|V MU5 MU6 MU9|
|G6 x2 digest c58c2c752b8271fe 6403B; G7 gov UNMODELED|`:27-31`|V MU7 MU8|
|OPEN governor choice/founder capture (P58-ANS/B111)|§B107|OPEN|
## B106 - ROTATED VERBATIM to `docs/named-archive-b111-s357-rows.md` (sha1 `b741568dc512695ecc7b0b2f4402cea5a27156ff`, 1045 B): (s356-b44, P64, 5/5, 7mut NO-OP MU8) — `sim.lcguse`: six live LCG draw sites byte-decoded. `python3 -u -m sim.lcguse` ->. One line per archived claim:
- G0 bytes b106_sites sha16 dcce6143a65b5280; 6/6 call+5->625a [V MU1 MU6]
- G1 args/range raw push + def-chain: 588577 slot -0x50<-call [V MU2 MU7]
- G2 loops/consumers (per-site rows) + 36 exact body anchors: [V MU3]
- G3 per-interval per-site 12x6 == B101 evidence hist 3ceab871 [V MU4 MU6]
- G4 x2 digest 6be3af3f2bdf58cb 3762 B smac-lcguse/1 [V MU5]
- OPEN static-only; computed bound runtime values; non-live si [OPEN]
- path tokens: `evidence/b106_lcguse.txt:47` `evidence/b106_mutate.txt:9` `evidence/b106_lcguse.txt:17-22,:43`

## B108 (s356-p0, P66, 5/5, 7mut NO-OP MU8) — `sim.rngledger`: `python3 -u -m sim.rngledger` -> **`PASS B108: 5/5 gates  digest e7b72ac44cf32bde`** (`evidence/b108_rngledger.txt:123`; mut `evidence/b108_mutate.txt:9`).
| claim | ev | conf |
|---|---|---|
| G0 pins B95 32e1a29713db9966, B101 hist 3ceab8711f8105d7, B102 9a6a9efdeb249dbd; 23 rows/6 sites | `:118` | V MU1 MU2 MU3 |
| G1 107 events per-interval per-site counts == B101 hist 23 blocks | `:119` | V MU3 MU4 |
| G2 ledger values == B102 reconstruction; 12 values sha16 rows | `:120` | V MU5 |
| G3 12 intervals positions contiguous; R-ORD1 ascending-site blocks | `:121` | V MU6 |
| G4 x2 digest e7b72ac44cf32bde blob 10116 B shape smac-rngledger/1 | `evidence/b108_rngledger.txt:122` | V MU7 |
| OPEN within-interval order is R-ORD1 reconstruction, NOT hook-log order | `:6` | OPEN |

## B100 - ROTATED VERBATIM to `docs/named-archive-b113-b110-b100-b77-rows.md` (sha1 `c955dc06cfd3f0df929601de2eca019ba58c6678`, 845 B): (s355-b42, P58, BLOCKED) — sim.foundtime: digest 6ceb163b990935f0 (`evidence/b100_foundtime.txt:26`).. One line per archived claim:
- path tokens: `evidence/b100_foundtime.txt:4-6` `evidence/b100_foundtime.txt:8-9` `evidence/b100_foundtime.txt:11-12` `evidence/b100_foundtime.txt:14-15` `evidence/b100_foundtime.txt:17-18` `evidence/b100_foundtime.txt:20-21` `evidence/b100_foundtime.txt:23`

## B102 (s355-b44, P60, 5/5, 8mut NO-OP MU9) — `sim.rngreplay`: `python3 -u -m sim.rngreplay` -> **`PASS B102: 5/5 gates  digest 9a6a9efdeb249dbd`** (`evidence/b102_rngreplay.txt:39`; mut `evidence/b102_mutate.txt:10`).
| claim | ev | conf |
|---|---|---|
| G0 pins B95 sha16 32e1a29713db9966, 12 rows/13 states/totals, seed law, 15 ranges 46 sites | `:34` | V MU1 MU2 MU6 |
| G1 chain 12/12 == B95 lcg_steps total 107; inverse walk; 7 reseeds load-bearing | `:35` | V MU3 MU4 |
| G2 collapse 107x16=1712 checks; (0,2)->{0,1}, (0,1)->{0} | `:36` | V MU5 |
| G3 table 12 rows counts == lcg_steps; table sha16 c7723491282380c1 | `:37` | V MU7 |
| G4 x2 digest 9a6a9efdeb249dbd blob 2828 B shape smac-rngreplay/1 | `evidence/b102_rngreplay.txt:38` | V MU8 |
| OPEN per-call args/attribution (B101), CRT, step-only calls; optional B101 join line | §B102 | OPEN |

## B105 (s355-b46, P63, 6/6, 9mut NO-OP MU6) — `sim/reportscreen`: `python3 -u -m sim.reportscreen` -> **`PASS B105: 6/6 gates  digest 7833abaa032e0863`** (`evidence/b105_reportscreen.txt:24`; mut `evidence/b105_mutate.txt:11`).
| claim | ev | conf |
|---|---|---|
| G0 pins script/alpha/fixture/Icons/sav, PRODQUEUE xs500 listbox, OCR, BASE_WORDS | `:18` | V MU1 |
| G1 18b/81u/2150/own3: base0 University Base size3 queue2 Scout Patrol 28,42 == decode; owner2 4 rows | `:19` | V MU2 MU10 |
| G2 PRODQUEUE pane rect 139,402,639,568 caption `City Report UNIV - 1 base` | `:20` | V MU2 MU3 |
| G3 menu/tabs, stats, CITY REPORT panel+5 rects, ROW UNIVERSITY BASE size 3 prod | `:21` | V MU4 MU7 MU8 MU9 |
| G4 PNG 800x600 x2!=Icons, 5 regions painted, png sensitive, png 9d6048fdec54048f; G5 x2 | `:22-24` | V MU5 |
| OPEN no Script.txt report pane (PRODQUEUE geometry, declared header); CPane not copied | §B105 | OPEN |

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
## B104 - ROTATED VERBATIM to `docs/named-archive-b114-rows.md` (sha1 `8b8e21b5ae0d831f9a89294ba259aefb716e9a1e`, 788 B): (s355-b41, P62, 8/8, 11mut NO-OP MU12) — `sim.combat6`: air-drop dir `local_c^4` + combat message layer [PASS 8/8 8c95574833afef75]; claims:
- G0 spans/anchors/17 sites; live ADVISOR/PANE id [V MU1]
- G1 dir=ring^4; arrival->target; facing 0x9332a1 [V MU2 MU3]
- G2 16 tokens sink/dur/pcx; captions 15/16 [V MU4 MU7]
- G3 4 COMBAT* 5000 6 slots flag_920434&def [V MU5]
- G4 6 refusals -5000 iff marks&1&human; AI script pane [V MU6 MU7]
- G5 MORALE/2, SURPRISE, AIRSCRAMBLE, HUSKS [V MU8 MU9]
- G6 x2; G7 B52..B98 unchanged [V MU10 MU11]
- OPEN DAT_00920434 label; 0x8f7944 lists [OPEN]
- path tokens: `evidence/b104_combat6.txt:20`

## B98 - ROTATED VERBATIM to `docs/named-archive-b114-rows.md` (sha1 `f1ecae0f28589b3adf9c97f2590f40babdf9753a`, 843 B): (s354-b41, P56, 8/8, 12mut NO-OP MU13) — `sim.combat5`: fe310 base factor + cf4c0 8-ring tail [PASS 8/8 2f7904f935ffe721]; claims:
- G0 pins spans/anchors/ring/alpha [V MU1]
- G1 fe310 arms 2/3/4; B92 2/4 vs 3 [V MU2 MU3 MU4]
- G2 febe0_5 d=2*f*ap(d0,26) md50/100 [V MU3 MU5]
- G3 8-ring classes/tie/bounds/wrap/base offsets [V MU6 MU7]
- G4 no-base dmg 2/9/29/19; foreign capture MP bit [V MU8 MU9]
- G5 local_8/14, 985ab8 4/0x8000, msgs, preview [V MU10]
- G6 x2; G7 B52/B69/B76/B85/B92 ca850e1e579de04b [V MU11 MU12]
- OPEN road/anim/UI, 25-ring, 985* globals, rand [OPEN]
- path tokens: `evidence/b98_combat5.txt:20`

## B96 - ROTATED VERBATIM to `docs/named-archive-b114-rows.md` (sha1 `0deeee58e77606a39608c7f2dbcc95f8cda40ec1`, 844 B): (s354-b44, P54, 4/4, 4mut MU5) — `python3 -u -m sim.rngattr` -> **`PASS B96: 4/4 gates digest 9a4ac988e66311e2`**; claims:
- G0 census pins 42 shards/10284/272/91 fns digest ae0194d0912143e7 [V MU1]
- G1 graph bytes 10284/10268 names/25645 edges/8927 out, edge digest 44da037321a3e574; anchors roots posctrl [V MU2]
- G2 roots 2436/77, 2666/84, 2371/69, 2358/67; reach 2666; 91=84+7; roles 170/92/9/1 [V MU3]
- G2 unr 7: 4da2c0 4e1280 4e12f0 583c70 5aa310 5b1f80 625ae7; CRT 56df40 22, 59ec90 19; LCG 546800 22, 519b00 11 [V MU3]
- G3 digest 9a4ac988e66311e2 x2, blob 24917 B [V MU4]
- B95 optional skipped (not merged) [OPEN]
- path tokens: `evidence/b96_mutate.txt:6` `evidence/b96_rngattr.txt:149` `evidence/b96_b95_optional.txt:1-2`

## B99 (s354-b46, P57, 6/6, 8mut NO-OP MU6) — `sim/unitscreen` -> **`PASS B99: 6/6 gates  digest e97a6b4caf4dd977`** (`evidence/b99_unitscreen.txt:28`, `:N` = that file's line); mut `evidence/b99_mutate.txt:10`.
| claim | ev | conf |
|---|---|---|
| G0 pins script/alpha/fixture/Icons/sav + OCR + BASE_WORDS + ORDERS | `:23` | V MU1 |
| G1 18b/81u; unit0 Scout Patrol owner3 28,42 home0xffff->University Base No Orders; sheet 6 ids 0,3,7,11,15,21; rival Unity Rover | `:24` | V MU2 |
| G2 UNITSELECT xs440 caption subst rect 180,197,620,403 6 rows | `:25` | V MU3 |
| G3 menu/tabs literals, stats, panel+5 rects, sheet rows | `:26` | V MU4 MU7 MU8 MU9 |
| G4 PNG 800x600 RGB x2 != Icons, png b722271395684180; digest e97a6b4caf4dd977; G5 x2 | `evidence/b99_unitscreen.txt:27-28` | V MU5 |
| OPEN CPane dialog not Script.txt; origin inferred; stats/HUD unrendered | BUILD_SPINE.md §B99 | OPEN |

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

## B97 (s354-p0, 5/5, 10mut MU9) — `python3 -u -m sim.regress` -> **`PASS B97: 5/5 gates  digest 1bc9caf8dae6b694`** (`evidence/b97_regress.txt:63`); mut `evidence/b97_mutate.txt:12`.
| claim | ev | conf |
|---|---|---|
| G0 manifest 48 rungs B42-B93 sha16 be03a096fc89607f; NEXT_PROMPT digest/gates 46/48; drift 11/11 | `:58` | V MU1 |
| G1 8/8 OK/CHANGED(digest|rung)/FAIL(nonzero,noPASS,timeout,malformed) | `:59` | V MU2 MU3 |
| G2 corrupt pin CHANGED, exit-nonzero FAIL, control OK | `:60` | V MU2 MU3 MU4 MU5 |
| G3 live 48: 37/9/2 OK/CHANGED/FAIL==pin, derived 0, ledger==drift, new-red caught | `:61` | V MU6 MU7 MU11 |
| G4 model digest 1bc9caf8dae6b694 x2; live pin fed0b5deada0e14b | `evidence/b97_regress.txt:62` | V MU8 MU10 |
| drift: B49/B56 FAIL autosaves; B45/B53/B58/B64/B65/B67 stale; B60/B62/B63 superseded | `:11` | V MU7 |
## B95 ROTATED VERBATIM `docs/named-archive-b115-b95-rows.md` sha1 `c83aedeaf45a1e0fb36840283ca2c1b9e2b5ce4f` 1063B (s354-b43 P53 5/5 NO-OP MU13 `sim/drawsched` 4969e47eb6ed5dd7).
- G0 clock 0x12345678 CRT+LCG 10bps logs/traces; G1 13 boundary states+9 LCG_SEED x2; G2 12/12 invert+re-derive 9 seeds; G3 crt/lcg t0..11; G4 blob; G5 x2.
- `sim/drawsched` `evidence/b95_draws.txt:34` `evidence/b95_mutate.txt:14`

## B88 (s353-b43, P46, 5/5, 9mut NO-OP MU10) — `sim/seedpin50*.py` forced-seed 50t recording. `python3 -u -m sim.seedpin50` -> **`PASS B88: 5/5 gates  digest 86125120165cd9c7`** (`evidence/b88_seedpin50.txt:31`); mut `evidence/b88_mutate.txt:11`.
| claim | ev | conf |
|---|---|---|
| G0 clock 0x12345678; CRT+LCG 305419896; hook 6ed3e3bffa37d518; traces 53605b446190f342/812c486a6280db34; gdb 8d7d0732a09e72ae/95183eccfeb2e578 | `:14-17` | V MU1 MU2 MU3 |
| G1 two fresh 50t runs equal 50/50, NORM_KEYS 9 asserted | `:19-21` | V MU4 MU9 |
| G2 comparator identity, 4 probes, drop/extra | `:23-24` | V MU5 MU8 |
| G3 sim vs forced50 6/50 both div t7 n_bases 19v18; m289 30/30 | `:26-27` | V MU6 |
| G4 blob 86125120165cd9c7 x2 11586 B, row0/50 cells | `:29-30` | V MU7 MU9 |
| OPEN not ratcheted; t/dt/handled/screens excl | `:10-12` | OPEN |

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

## B93 - ROTATED VERBATIM to `docs/named-archive-b114-rows.md` (sha1 `c1576ab1f6729874a7e32df7c736ef6d59e1d07e`, 1019 B): (s353-b46, P51, 6/6, 6mut NO-OP MU6) — base screen from live state `sim/basescreen*.py` [PASS 6/6 4057d1dc377af633]; claims:
- G0 pins script/alpha/fixture/Icons/sav + OCR labels + BASE_WORDS [V MU1]
- G1 live World base0 University Base pop3 queue2 fac[1,8] gross2 vs save decode; rival base1 [V MU2]
- G2 PRODQUEUE xs500 caption substituted rect 139,402,639,588 3 buttons [V MU3]
- G3 pinned menu/tabs literals, stats, facpanel names + rects in screen [V MU4 MU7]
- G4 PNG 800x600 RGB x2 differs Icons; png sha16 876aab3935fa5453; model digest 4057d1dc377af633 [V MU5]
- G5 determinism x2 same model/digest/PNG [V MU5]
- OPEN CPane base screen not Script.txt; NUTRIENTS/etc unrendered [OPEN]
- path tokens: `evidence/b93_basescreen.txt:25` `evidence/b93_mutate.txt:8` `evidence/b93_basescreen.txt:23`

## B89 (s353-b44, P47, 6/6, 6mut NO-OP MU7) — `sim.rngcensus` RNG draw census; **`PASS B89: 6/6 gates  digest ae0194d0912143e7`** (`evidence/b89_rngcensus.txt:283`); mut `evidence/b89_mutate.txt:8`.
| claim | ev | conf |
|---|---|---|
| G0 defs shard_021/023; 3 defs excluded | `evidence/b89_rngcensus.txt:277` | V MU1 |
| G1 census==pin 272 (9/92/170/1) | `evidence/b89_rngcensus.txt:278` | V MU2 MU3 MU5 |
| G2 re-derived; ctx sha 237cf8e0fe8e8f9b | `evidence/b89_rngcensus.txt:279` | V MU3 MU5 |
| G3 raw 272+3 defs+4 comments residual 0; 999fa0 1 | `evidence/b89_rngcensus.txt:280` | V MU2 MU3 MU5 |
| G4 91 fns; ctx top 15/cond 257 | `evidence/b89_rngcensus.txt:281` | V MU3 MU4 MU5 |
| G5 digest 48266 B x2 shape | `evidence/b89_rngcensus.txt:282` | V MU6 |
| OPEN static only; 272 sites/91 fns/42 shards | `evidence/b89_rngcensus.txt:1` | OPEN |
## B90 (s353-b42, P48, 6/6, 10mut NO-OP MU11) — `sim/aifound*.py`; **`PASS B90: 6/6 gates  digest ac9f2ef69a4b6e72`** (`evidence/b90_aifound.txt:30`); mut `evidence/b90_mutate.txt:12`.
| claim | ev | conf |
|---|---|---|
| G0 pins trace/sav/shards sha16 | `evidence/b90_aifound.txt:7` | V MU1 |
| G1 FUN_0055f650 plan8, 25-ring chooser, own-tile founder, 0 RNG | `evidence/b90_aifound.txt:10` | V MU2 MU3 |
| G1 FUN_0059ce10 tuples caps 3/4/5 parsed, %8 slot, AI CRT / human LCG | `evidence/b90_aifound.txt:11-12` | V MU4 |
| G2 m289 7/7 self-argmax; ungated 6/7; chooser parity 26t diff (13,1,15,2) | `evidence/b90_aifound.txt:15` | V MU5 MU6 |
| G3 forced n_bases 30/30; founds r12,16,19,25,28; destroy r14; old m289 div t7 19v18 | `evidence/b90_aifound.txt:18-20` | V MU7 MU8 |
| G4 sim.play m289 30/30 both + literals | `evidence/b90_aifound.txt:23` | V MU9 |
| G5 x2 digest ac9f2ef69a4b6e72 2240 B | `evidence/b90_aifound.txt:27-28` | V MU10 |
| OPEN timing from deltas; startup static | `evidence/b90_aifound.txt:4-5` | OPEN |
## B92 - ROTATED VERBATIM to `docs/named-archive-b114-rows.md` (sha1 `90013abe38bde512fb39a4777ab151943f6722a5`, 845 B): (P50, 8/8, 10mut MU11) — `sim.combat4` -> **`PASS B92: 8/8 gates digest ca850e1e579de04b`**; claims:
- G0 RULES21..41, ABIL bits, CHASSIS, 12 spans, 30 febe0 lines order [V MU1]
- G1 att arms 28/33/29/41/27/25/31, x3/2, rows 22-24/26 [V MU2 MU3]
- G2 def arms 21/32/34/35/36/37/38/39/40, mirror 30/31, probe+psi x4, bf 3 [V MU4 MU5]
- G3 air-drop: 5 refusals, flag 0x20, MP, msgs, dmg cap, row 28 [V MU6]
- G4 rating 5ac550/650 + cap 256/85/256/0 [V MU7]
- G5 native: thr, psi raw, se bit2 4/0/2, 27/41 off, opp0 +1 [V MU8]
- G6 x2; G7 B52/B69/B76/B85 pin [V MU9 MU10]
- OPEN dialog, fe310, landing tail, tables, scramble, PRNG [OPEN]
- path tokens: `evidence/b92_combat4.txt:20`

## B84 (s352-p0, P42, 7/7, 7mut NO-OP MU8) — bandwork `sim/bandwork.py`. `sim.bandwork` -> **`PASS B84: 7/7 gates  digest 34c1de2152ea57ee`** (`evidence/b84_bandwork.txt:47`).
| claim | ev | conf |
|---|---|---|
| G0 B79 blob 858fc50b0870dd2b 50t n3/2/1 200c sum352 pins | `:34` | V MU1 |
| G1 129 agree/31 in-band/40 out (nb18/20 uo13/20); t31 nb23!=24 | `:36` | V MU2 |
| G2 det year/bases_ours 30/0; n_bases 12/18 uo 17/13; band=var | `:38` | V MU3 |
| G3 worklist #1 n_bases gap79; #2 units_ours gap57 | `:40` | V MU4 |
| G4 synth out rejected at cell; boundary in; clean->one fails | `:42` | V MU5 |
| G5 digest 34c1de2152ea57ee 15338 B; G6 x2 sha 091dd604042cbfa1 | `:44`,`:46` | V MU6 MU7 |
| OPEN band-only, no RNG, t30+ n=1 | `:1` | OPEN |

## B85 - ROTATED VERBATIM to `docs/named-archive-b114-rows.md` (sha1 `b77ed6be124b4bcfd5af9a203b39479ee513cdaa`, 848 B): (s352-b42, P43, 9/9, 9mut MU10) — `sim/combat3.py`: `sim.combat3` [PASS 9/9 6bf7ba511743b5ee]; claims:
- G0 alpha+anchors+spans+B69 [V MU1]
- G1 probe 0x0b parsed 0x5a6cd0/fe5b0 [V MU2]
- G2 facility 0x927a68/trunc/0x8000 [V MU3]
- G3 FUN_00501fc0 capture/flags/score [V MU4]
- G4 retreat 0x40000/0x1000/notify [V MU5]
- G5 overrun flags|=8 pop-1 nerve//2 [V MU6]
- G6 SURVIVE/WIN/LOSS/RETREAT 6 args [V MU7]
- G7 determinism rows+digest [V MU9]
- G8 B52/B69/B76 regress unchanged [V MU8]
- OPEN text/tables/FUN_0047fa90/chooser [OPEN]
- path tokens: `evidence/b85_combat3.txt:22` `evidence/b85_mutate.txt:12` `evidence/b85_named_rotate.txt:2`

## B83 (s352-b44, P41, 7/7, 9mut NO-OP MU10) — RNG law `sim/rng*.py`; `sim.rng` -> **`PASS B83: 7/7 gates  digest 3d66ad0dffa70970`** (`evidence/b83_rng.txt:12`); `evidence/b83_mutate.txt:11`; rot B28+M346 `evidence/b83_named_rotate.txt:2`.
| claim | ev | conf |
|---|---|---|
| G0 anchors+constants 0x343fd/0x269ec3, 0x19660d/0x3c6ef35f | `evidence/b83_rng.txt:5` | V MU1 |
| G1+G2 vectors 41/18467/6334, srand, swap/low16, inverse | `:6-7` | V MU2 MU3 MU5 |
| G3 clock flow + decompiled call-sequence bracket | `:8` | V MU4 |
| G4 live 3613281997/2381211618 ->6 inv 3882359551/3882405436, 35879/40864ms | `:9` | V MU5 |
| G5 policy+save spans(52*119,304*37) lack 0x999fa0/0x92a380; G6 digest 4142 B | `:10-11` | V MU6 MU7 MU8 MU9 |
| OPEN decision args, CRT TLS, 92a380 uses, RNG order, seed replay | `:4` | OPEN |

## B86 - ROTATED VERBATIM to `docs/named-archive-b93-b86-rows.md` (sha1 `0c3b3d710a78dc2e82397e397ac3a158e8e0c931`, 1109 B): (s352-b41, P44, 7/7, 9mut NO-OP MU9) — movement pathfinder (`sim/pathfindcore.py`, `sim/pathfind.py`). `python3 -u -m sim.pathfind` -> **. One line per archived claim:
- G0 alpha RULES[0]=3 Road/MagTube/Fungus, 45 anchors in shard ranges, save sha 74d0f44ab9b9290b [V MU1]
- G1 FUN_00584640 cost table: plain/water 3 road 1 tube/base 0 forest/rough 6/9 fungus 9/1/6 [V MU2]
- G2 FIFO == pq ref 0 mism, 2 steps/round, wrap, reverse, parity no-arrive, flags [V MU3]
- G3 m54b 2048-tile grid 4 dests 0 mism, route (28,42)->(36,42) [V MU3 MU4]
- G4 ZOC 100/500/2500/1000, base-entry 1000/3000 + doubling, friendly ring 100/500/2500, end-to-end [V MU5 MU6]
- G5 determinism x2; G6 B77 artifact==live digest 603e23280967a1e3 [V MU7 MU8]
- OPEN param flags 0x200/400/800/1000/2000, 0x2/0x4, spend, relation, AI/UI, RNG [OPEN]
- path tokens: `evidence/b86_pathfind.txt:18` `evidence/b86_mutate.txt:10` `evidence/b86_named_rotate.txt:2` `evidence/b86_pathfind.txt:2`

## B87 (s352-b46, P45, 6/6 14mut) — meta-dialog (`sim/metaflow.py`). `sim.metaflow` -> **`PASS B87: 6/6 gates  digest 04caca13fdfbe27c`** (`evidence/b87_metaflow.txt:13`); 14mut NO-OP MU8 (`evidence/b87_mutate.txt:16`); rot M289 (`evidence/b87_named_rotate.txt:2`).
| claim | ev | conf |
|---|---|---|
| G0 15 kinds==ROUTES; anchors | `evidence/b87_metaflow.txt:7` | V MU1 MU9 |
| G1 23 routes: hud 650,410; confirm 400,222+sel 400,196; comm 400,347 | `evidence/b87_metaflow.txt:8` | V MU2 MU4 MU10 MU11 MU12 MU15 |
| G2 unknown bars/no-chrome/unrouted rejected; inject t3 y2103 | `evidence/b87_metaflow.txt:9` | V MU3 MU13 MU14 |
| G3 5 turns 2101->2106; 5 presses; 3 ai no press; sel pin | `evidence/b87_metaflow.txt:10` | V MU5 MU10 MU11 MU12 |
| G4 kinds 12==SESSION; 15 split; panes 3 | `evidence/b87_metaflow.txt:11` | V MU6 MU9 MU15 |
| G5 digest x2 pin; pressed ctl no re-click | `evidence/b87_metaflow.txt:12` | V MU5 MU7 MU10 MU11 MU12 |
## B82 (s346-b43, P40, 5/5, 8mut NO-OP MU9) — seed-pin recording (`sim/seedpin*.py`). **`PASS B82: 5/5 gates  digest 24aa5a033cd060ac`** (`evidence/b82_seedpin.txt:29`), 8mut NO-OP MU9 (`evidence/b82_mutate.txt:10`); rot M302+B33 (`evidence/b82_named_rotate.txt:3`).
| claim | ev | conf |
|---|---|---|
| G0 forced 0x12345678 (305419896) sites 5804b6/5804c1/5b0a01; CRT srand+LCG 0x999fa0 305419896; traces e4bf6767cc3168ec/f31ddcfcd3f649be | `evidence/b82_seedpin.txt:15`, `evidence/b82_gdb_a.log:38-43`, `evidence/b82_hook.gdb:16` | V MU1 MU2 MU3 |
| G1 2 launches (seeds 1018183755/327814152) 30/30 rows equal; probe | `evidence/b82_seedpin.txt:19` | V MU4 |
| G2 identity 30; 4 perts; drop/extra | `evidence/b82_seedpin.txt:22` | V MU5 MU8 |
| G3 sim 6/30 both modes t7 nb 19!=18; m289 30/30 pins 30 | `evidence/b82_seedpin.txt:25` | V MU6 |
| G4 digest 24aa5a033cd060ac, 7652 B pin | `evidence/b82_seedpin.txt:27` | V MU7 |
| OPEN new sample; t/dt/handled/screens excluded; 11109 unforced | `evidence/b82_seedpin.txt:9` | OPEN |

## B81 (s351-b43, P29, 5/5, 5mut NO-OP MU6) — 50-turn golden (`sim/golden50*.py`). `python3 -u -m sim.golden50` -> **`PASS B81: 5/5 gates  digest 37f295086f36d554`** (`evidence/b81_golden50.txt:72`); 5mut NO-OP MU6 (`evidence/b81_mutate.txt:7`); rot M369 (`evidence/b81_named_rotate.txt:2`).
| claim | ev | conf |
|---|---|---|
| G0 pins 50t 7e9a0c60b2b30c43 50 rows, m289 rows, 4-field pin | `evidence/b81_golden50.txt:59` | V MU1 |
| G1 identity self 50; 4 one-cell perts stop+name field; drop/extra rows | `:62` | V MU2 |
| G2 sim 5 both modes div t6 nb 18!=19; m289 prefix 10/30 mismatch 6; tail 20 rows | `:65` | V MU3 |
| G3 default sim.play 30/30 trace digest 953df090e2ab3b41; pins 30 both | `:68` | V MU4 |
| G4 digest 37f295086f36d554 == sha256(blob)[:16], 15914 B pin, shape pinned | `:71` | V MU5 |
| OPEN seed replay, band B79, tail 31-50 no separate target pin | `:4` | OPEN |

## B79 (s351-b44, P38, 7/7, 8mut NO-OP MU9) — dist parity (`sim/goldenband.py`). `sim.goldenband` -> **`PASS B79: 7/7 gates  digest 858fc50b0870dd2b`** (`evidence/b79_goldenband.txt:96`); mutants (`evidence/b79_mutate.txt:10`).
| claim | ev | conf |
|---|---|---|
| G0 traces sha16+headers; band m289/b70/retry; unbanded m294adv/m292/m294; G1 band 50t n=3/2/1, b70 n=2 t0-7 sha 8a2076ec277570fb | `evidence/b79_goldenband.txt:81`, `:83` | V MU1 MU2 |
| G2 det year/bases_ours 30/0; var n_bases 12/18, units_ours 17/13 | `evidence/b79_goldenband.txt:85` | V MU3 |
| G3 exact m289 30, b70 5, retry 6; in-band 30t/160c; 2-launch 8/8; G4 t6/t10 out, 30->29 | `evidence/b79_goldenband.txt:87`, `:90` | V MU4 MU5 |
| G5 blob digest 858fc50b0870dd2b pinned; G6 determinism | `evidence/b79_goldenband.txt:92` | V MU6 MU7 MU8 |
| OPEN band only, no RNG; t30+ n=1 | `evidence/b79_goldenband.txt:1` | OPEN |

## B76 - ROTATED VERBATIM to `docs/named-archive-b110-m389-rows.md` (sha1 `d310e82ec023cb292dcb7ef0d200f00f59828fe4`, 1397 B): (s351, P35, 9/9, 8mut NO-OP MU9) — combat depth (`sim/combat2.py`, arms `sim/combat.py`). `python3 -u -m sim.combat2` -> **.

- G0 alpha probe mode11/PLANS[11]/RULES[2]=3,2/missile ch8/PB99, B69 sha, body anchors [V MU1]
- G1 missile W12 144 vs 96, no-opp 18/12, PB 792; probe-probe 16/16; dir checks 0/8, 8, 8; psi no-opp 3/2 [V MU2]
- G2 se_spread map; socio MORALE 2->+1 4->0; clamp 1..6; psi raw [V MU3]
- G3 stack list order/size, reversed tie picks other, probe->0x0b, dead removed [V MU4]
- G4 bombard n 2/7/999; floor cap 5/0/5; air skip/0x20; no att dmg [V MU5]
- G5 COMBATRETREATED netplay human alive only [V MU6]
- G6 B69 parity 47/47; A 8/47 D 17/47; 0 probe/missile fights [V MU7]
- G7 determinism x2; G8 live re-measure B52 2269ba678d88a622, B69 5867277359c94474 [V MU8]
- OPEN: modifier triggers, dialog flow, facility morale, stack cleanup, PRNG, messages [OPEN]
- path tokens: `evidence/b76_combat2.txt:23` `evidence/b76_mutate.txt:11` `evidence/b76_combat2.txt:4` `evidence/b76_combat2.txt:6` `evidence/b76_combat2.txt:8` `evidence/b76_combat2.txt:10` `evidence/b76_combat2.txt:12` `evidence/b76_combat2.txt:14` `evidence/b76_combat2.txt:16` `evidence/b76_combat2.txt:18` `evidence/b76_combat2.txt:24`

## B80 - ROTATED VERBATIM to `docs/named-archive-b114-rows.md` (sha1 `cbc206321613e996a5a76371c2efb712afd5e4d2`, 904 B): (s351-b41, P39, 8/8, 12mut NO-OP MU12) — mid-run SAV save/reload (`sim/savemid.py` [PASS 8/8 33e0d9c0c51a0d90]; claims:
- G0 pins; G1 live @20 y2170 nb22 nu116 uo3 [V MU1 MU2]
- G2 re-parse field-for-field [V MU3 MU4 MU5 MU6]
- G3 reload==live; G4 continue 33e0d9c0c51a0d90 [V MU7 MU8]
- G5 controls; G6 mid 54620cfe5c38e7a0 x2; G7 SCORE 30 [V MU9 MU10 MU11]
- OPEN: loop-read fields only; expansion re-installed; trace re-attached [OPEN]
- path tokens: `sim/savemidcore.py` `evidence/b80_savemid.txt:26` `evidence/b80_mutate.txt:14` `evidence/b80_named_rotate.txt:2` `evidence/b80_savemid.txt:3` `evidence/b80_savemid.txt:10` `evidence/b80_savemid.txt:13-16` `evidence/b80_savemid.txt:19-25` `evidence/b80_savemid.txt:4`

## B77 - ROTATED VERBATIM to `docs/named-archive-b113-b110-b100-b77-rows.md` (sha1 `0b7dfe939d540d3541d0aad2c669f288841df7a1`, 1164 B): s351-b42 P36 6/6 20mut NO-OP MU20 `sim/orders3.py` road/tube/crawler/fold. One line per archived claim:
- G0 alpha ORDERS 7/8, TERRAIN 5/6, tech 18, 24 shard anchors, m53m/n counts, sha16 [V MU16]
- G1 road-to ROADTODONE 2 rounds (+2/round), fungus mode10/tech_a/walk, gates [V MU2 MU3 MU4 MU]
- G2 tube-to Magnets 5->6 TUBETODONE, roadless chain, silent refusal [V MU1 MU2 MU6 MU]
- G3 branch-A B47 yield/slot (7 tiles d1b9719fe45ad4eb), slot3 0, branch B +1 [V MU10 MU11 MU12]
- G4 per-visit fold 11,7,4->12,7,4 x2 (13 per-pass rejected); 2-crawler 13; c4/c0 [V MU10 MU12 MU13]
- G5 17-row batch d4e51cc09cb27291 x2, rival differs [V MU1 MU2 MU6 MU]
- OPEN: fungus tech ids, greedy pathfinder, chooser pane, 4e78e0 baseline [OPEN]
- path tokens: `evidence/b77_orders3.txt:40` `evidence/b77_orders3.txt:40,:5,:9,:12,:15,:18,:37,:41` `evidence/b77_mutate.txt:21`

## B78 - ROTATED VERBATIM to `docs/named-archive-b110-b26-m343-m314-b78-rows.md` (sha1 `7636d54cb7b22e328f782dca0af9bd43e50afe6a`, 622 B): (s351-b46, P37) — **`PASS B78: 7/7 gates digest 1638da348cc1b66e`** (`evidence/b78_session.txt:15`); `b78_mutate.txt:9`. One line per archived claim:
- G0 pins 1357 panes, HUD+chip sha; G1 setup fac 2 UNIV t1 2101 [V MU1 MU2]
- G2 17 clicks; BUILD:3 t1, MOVE t2; 3 bounds [V MU3]
- G3 18a49a5e899638a0 trace c2dc503ca3a79b82; cid0 (34,42) [V MU4]
- G4 PNGs pinned/ctrl; G5 x2 sha 5206c7b1815ba41e [V MU5 MU6]
- G6 nav no entry; chip off-HUD refused; dup refused; OPEN chip fixture [V MU7]
- path tokens: `evidence/b78_session.txt:8` `evidence/b78_session.txt:10` `evidence/b78_session.txt:11` `evidence/b78_session.txt:12` `evidence/b78_session.txt:14`

## P29-ANS - ROTATED VERBATIM to `docs/named-archive-b111-s357-rows.md` (sha1 `18583b4278829cfbfc7ab486fb07f7a2e19bcf2e`, 1230 B): (s351-b43, P29 -> READY B81) — original RNG is clock-seeded. `python3 -u scripts/p29-ans_probe.py` -> **`PASS P29-ANS: 6. One line per archived claim:
- G0 trace `seed` = harness `random.randrange`; no game seed [V MU1]
- G1 two RNGs: CRT *0x343fd+0x269ec3 TLS; LCG ds:0x999fa0 *0x1 [V MU2]
- G2 seeded from timeGetTime at FUN_005804a0 (new-game/load) [V MU3]
- G3 not in .SAV (B ends 0x92a270; no section 0x999fa0/0x92a38 [V MU4]
- G4 x2 loads 0x999fa0 3613281997 vs 2381211618 = 6 steps past [V MU5]
- G5 m289 30/30 pins stand; 50t 7e9a0c60b2b30c43 secondary sco [V MU6]
- path tokens: `evidence/p29-ans.txt:8` `scripts/p29-ans_mutate.py` `evidence/p29-ans_mutate.txt:8` `scripts/smac_play.py:2994,3047-3049` `evidence/p29_rng.txt:39-44` `evidence/p29_rng.txt:50-54` `docs/golden-policy.md:62` `evidence/b70_blocked.txt:5-10`

## B75 (s350-b44, P34, 7/7, 8mut NO-OP MU8) — checkpoint/resume (`sim/checkpoint.py`). `sim.checkpoint` -> **`PASS B75: 7/7 gates  digest 953df090e2ab3b41`** (`evidence/b75_checkpoint.txt:22`); `b75_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU8`.
| claim | ev | conf |
|---|---|---|
| G0 pins/schema N=20; G1 live @20 y2170 nb22 uo3 ev140 slot3 == prefix | `evidence/b75_checkpoint.txt:3`, `:6` | V MU1 MU2 |
| G2 resume digest/blob == uninterrupted: new 953df090e2ab3b41 sav cacf0e33cf43875d | `evidence/b75_checkpoint.txt:9` | V MU3 |
| G3 Tier A resumed SCORE 30 div None nb/uo 30/30 comp [23,28,32,37,41,46] loss [17,18,19] | `evidence/b75_checkpoint.txt:12` | V MU4 |
| G4 alt N=1/45 sav digest; G5 noop==digest, tampers differ, bad schema/mode/sha rejected | `evidence/b75_checkpoint.txt:15`, `:18` | V MU5 MU6 |
| G6 cp sha 9815f0206c5f0a52 x2; resume x2 same | `evidence/b75_checkpoint.txt:21` | V MU7 |
| OPEN: sim JSON only; no .SAV/orders/combat/diplo/UI | `evidence/b75_checkpoint.txt:1` | OPEN |

## B74 - ROTATED VERBATIM to `docs/named-archive-b78-b74-rows.md` (sha1 `c5ac16b510694b3641d9d3e2b10ec2c654552665`, 1768 B): (s350-b46, P33, Tier B 6/6, 6 mutants NO-OP MU7) — UI click dispatch (`sim/uiinput.py` over B68 `sim.uiflow` models from. One line per archived claim:
- G0 pins 1357 panes, 20 screens, 115 regions, per-screen counts (TOPMENU 7, FACTION 12, INGAME_HUD 4), table sha [V MU1 MU3 MU]
- G1 26/26 path clicks resolve to one region (plan_region 26/26), log match 26, action relation 26/26, ctl_match 26/26 == [V MU3]
- G2 26 region-name + 26 action-code pins (TOPMENU/item:0 START GAME; FACTION/listbox:2 UNIV; INGAME_HUD/button:TURN [V MU2 MU3]
- G3 off-pane rejected: outside screen/pane OFF_PANE, pane padding/adjacent-chip gap GAP, state+log unchanged, raw click [V MU4 MU5]
- G4 115 region centres+inner corners resolve own region; step-8 lattice sweep over full 800x600 screen 0 overlaps; [V MU5]
- G5 determinism content digest 45267ddb7c5eca09 x2; ACCEPT digest c3443ba32d057216 [V MU6]
- OPEN UNMODELED: pure coordinate->region mapping; widget rows only; un-routed panes action NONE; off-pane no feedback; [OPEN]
- path tokens: `evidence/b74_uiinput.txt:13` `evidence/b74_mutate.txt:8` `evidence/b74_uiinput.txt:7` `evidence/b74_uiinput.txt:8` `evidence/b74_uiinput.txt:9` `evidence/b74_uiinput_path.txt:3` `evidence/b74_uiinput.txt:10` `evidence/b74_uiinput.txt:11` `evidence/b74_uiinput.txt:12-13`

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
## B71 - ROTATED VERBATIM to `docs/named-archive-b80-b71-rows.md` (sha1 `c281421df2805a279bb2e47051e0f27bb939367a`, 1018 B): (s350-p0, P30, 7/7, 11mut) — second golden runs: generic loader/comparator `sim.goldens` (`sim/goldens.py`). `python3 -u. One line per archived claim:
- G0 sha16 d58f76dec2609890/c4db56cf3ca9bb7f/f2ee36fe5fabb6cf + headers (seed 915003633/533343815/1230858161, start [V MU1 MU2]
- G1 structure 0 viol, distinct; G2 comparator identity [V MU3 MU9]
- G3 sav/new timelines 2150/18/1/6 -> 2212 agree; anchors sav@2151 18/1/6, @2162 20/1/6 (nb +1), @2188 23/1/7 (nb -3 uo [V MU4 MU5 MU]
- G4 scores m294adv 5 (t6 19/18), m292 0 (t1 20/21), m294 0 (t1 23/26); G5 blob; G6 determinism x2 [V MU6 MU7 MU]
- path tokens: `evidence/b71_goldens.txt:37` `evidence/b71_mutate.txt:13` `evidence/b71_goldens.txt:14` `evidence/b71_goldens.txt:17` `evidence/b71_goldens.txt:23-27` `evidence/b71_goldens.txt:6,8,10`

## B72 (s350-b42, P31, 6/6, 15mut NO-OP MU15) — orders batch 2 (`sim/orders2.py`). `e3c5f704d867e175` (`evidence/b72_orders2.txt:51`); 15/15 NO-OP MU15 (`evidence/b72_mutate.txt:16`).
| claim | ev | conf |
|---|---|---|
| G0 alpha + PLANS[8] + tech cols + B47/16 sha16 + cost 9/16 + m53m x10/x9 + m54g (29,42) 18->19 1->2 69->69 | `evidence/b72_orders2.txt:6` | V MU1 MU2 |
| G1 20-row effect table mode+4/thr/rounds/mask b360b3fa608de168 + 9 tile thr | `evidence/b72_orders2.txt:13` | V MU3 MU4 MU5 |
| G2 cost 9/16/25, raise-only pay, non-pay 0, tech gates, remaps 0xa/5/0xe, class gate | `evidence/b72_orders2.txt:19` | V MU3 MU4 MU6 MU7 MU8 MU9 |
| G3 founding (29,42) 304B head 1d002a000303 18->19 1->2 69->69; save heads 4f917df60d346ba3; 6 refusals | `evidence/b72_orders2.txt:27` | V MU10 MU11 |
| G4 crawler +0xbc 6->7 +0xc0 3->4; 4 negatives | `evidence/b72_orders2.txt:33` | V MU12 MU13 |
| G5 12 actions alpha+diff; e8a6c613b23b7d8d | `evidence/b72_orders2.txt:48` | V MU3 MU4 MU6 MU7 MU8 MU11 MU13 MU14 |
## B70 - ROTATED VERBATIM to `docs/named-archive-b114-rows.md` (sha1 `e6d7db71265ea66bb1ca06d52b0ed7e930bf7df5`, 1025 B): (s350-b43, P29, BLOCKED, probe 4/4, 7mut MU7) — golden-50 recording does not extend m289: original; claims:
- G0 4 pins + seeds 1610377107/310993344/137844099: 50 rows 2150->2200 from 2150/18/pl3/1/6; retry 8 rows [V MU1 MU8]
- G1 prefix 10/30 rows; first mismatch k6 2156 b70 nb 19 vs m289 18; uo k10 2160 7 vs 6 [V MU2 MU3]
- G2 retry vs m289 6/8 k7 year 2157 18 vs 19; retry vs b70 5/8 k6 year 2156 18 vs 19 [V MU4 MU5]
- G3 sim score vs fresh trace 5 both modes (k6 2156 nb 18 vs 19); vs m289 30/30 [V MU6]
- OPEN: extend golden past t30, keep 30/30 m289 [OPEN]
- path tokens: `scripts/b70_probe.py` `evidence/b70_blocked.txt:11` `scripts/b70_mutate.py` `evidence/b70_mutate.txt:9` `evidence/b70_blocked.txt:3` `evidence/b70_blocked.txt:5` `evidence/b70_blocked.txt:7` `evidence/b70_blocked.txt:9`

## B66 - ROTATED VERBATIM to `docs/named-archive-b101-b66-rows.md` (sha1 `705878dd1fee0729c28e67f529082e0f644f133c`, 1576 B): (s349-b42, P25, 8/8, 9mut NO-OP MU10) — human-slot units_ours parity BOTH modes (`sim/humanparity.py` `HumanSlot.apply_round` as `sim.ai` `s. One line per archived claim:
- G0-G2 start 2150/18/human3 base (28,42) pop3 head2 box5 cc0 c0 3 f0 3 d0 0, 6 units 5 homed; growth inert [V MU1 MU2 MU3]
- G3 --sav SCORE 30 == SCORE_SAV div None; uo/nb series 30/30 (`:16-17`) and ok at `:18`; G4 --new uo/nb 30/30 (`:21-22`) score 30 = [V MU4 MU5 MU6 MU]
- G5 50t: 6 complete r23,28,32,37,41,46 + 3 loss r17-19; == B60 standalone; final 9 [V MU4 MU5 MU6]
- G6 rivals no-slot 17 / price+1 23 / produced-homed 28 / pod-scan 3 / idle 6; G7 digest [V MU8 MU9]
- sim.play pins SCORE_SAV 17->30; --sav 30 div None; --new 30 div None (B65 nb closed) [V MU4 MU5 MU6 MU]
- B59 still 17 (FOUND_SCORE); regress b45m 15/15, b66m 9/9, b59m 8/8, b53m 10/10, b58m 9/9, b65m 9/9, b67m 11/11, 5 accepts PASS [V MU4 MU8]
- OPEN: loss target; produced +0x2e exempt; SE 0; price 9 parsed [OPEN]
- path tokens: `evidence/b66_humanparity.txt:36` `evidence/b66_mutate.txt:11` `evidence/b66_humanparity.txt:7` `evidence/b66_humanparity.txt:18` `evidence/b66_humanparity.txt:29` `evidence/b66_humanparity.txt:32` `evidence/b45_play.txt:18` `evidence/b66_regress.txt:3`

## B65 - ROTATED VERBATIM to `docs/named-archive-b103-b65-rows.md` (sha1 `c6b98574aa7b3b1d5c23bb99214138a411aecc01`): (s349-b44, P24, 7/7, 9mut NO-OP MU9) — `--new` n_bases timeline (`sim/play.py`, `sim/newfound.py`). Claims:
- G0 6 input shas; golden 30 rows 2150->2180 18->23; log 7 FOUND cnt [18..23] + 2 DESTROY cnt [21,24]; POST 23 [V MU1]
- G1 --new expansion wiring: start 2150/18/pl3/1/6, image 74d0f44ab9b9290b, POST 1be1d97caa11e29d, expansion True; 7 found == record [V MU8 MU2]
- G2 trace_m289:2-31 n_bases == GOLDEN_NB30 == play.GOLDEN_NB 30/30; --new 30/30 (18 t1-6, t4 18, 23@30); rounds 30-49 23 [V MU3 MU2]
- G3 SLICE SCORE --new 17 == SCORE_NEW == lead; div turn 18 units_ours 6 vs 5; year/bo/nb 30/30 [V MU4 MU2 MU3]
- G4 rivals: pod-scan 3 div turn 4 nb 20/18 first found r3; idle 6; dropped 17/30/30; 4 distinct scores [V MU5 MU2]
- G5 determinism x2 digest 05d26b780c6ecb14 (trace 4549ce44f7dbe3a7); G6 --new == --sav 30-turn obs + streams + start bytes==seed [V MU6 MU7]
- ACCEPT: play --new SLICE SCORE 17 == SCORE_NEW 3->17, n_bases 30/30, B45 9/9 4549ce44f7dbe3a7 [V MU2]
- OPEN: units_ours t18 = P25/B66 (`evidence/b65_newfound.txt:17`); expansion law/destroy-last = B59 UNMODELED; board pins = P23/B64 [OPEN]
- path tokens: `evidence/b65_newfound.txt:27` `evidence/b65_shell_twice.txt:1-2` `scripts/b65_mutate.py` `evidence/b65_mutate.txt:11` `evidence/b65_newfound.txt:5` `evidence/b65_newfound.txt:10` `evidence/b65_newfound.txt:14` `evidence/b65_newfound.txt:20` `evidence/b65_newfound.txt:23` `evidence/b65_play.txt:43`

## B67 - ROTATED VERBATIM to `docs/named-archive-b111-s357-rows.md` (sha1 `850ff3a238d340c22798cb75218d3a5ef18ce834`, 1334 B): (s349-b41, P26, 7/7, 11mut NO-OP MU8) — human order injection in sim.play: `--orders-file` plan via sim.orders. `python3. One line per archived claim:
- G0 pins; 6 Scouts cids [0,3,7,11,15,21] (28,42) tile 0x10100 [V MU1]
- G1 no-orders byte-identical: c3d0bb8416f0f16f / 2d24f3c11964 [V MU2]
- G2 plan: 11 events (3 order+8 exec), ordinals [0,1,2] cids [ [V MU3 MU9]
- G3 move_to law <=2 steps 3MP parity; cid0->(36,42) t0-1, cid [V MU4 MU10]
- G4 terraform byte 4 thr 8 accum 2/4/6 t3 mask 0x101003->0x10 [V MU5]
- G5 digest x2 795cce4643ae1a80; obs==no-plan; G6 rivals no-ho [V MU3 MU6 MU7 MU11]
- OPEN: UI issuer, human combat/home, save grid not rewritten, [OPEN]
- path tokens: `evidence/b67_orderplay.txt:25` `evidence/b67_mutate.txt:11` `evidence/b67_orderplay.txt:5` `evidence/b67_orderplay.txt:8` `evidence/b67_orderplay.txt:11` `evidence/b67_orderplay.txt:14` `evidence/b67_orderplay.txt:17` `evidence/b67_orderplay.txt:20` `evidence/b67_orderplay.txt:24`

## B64 (s349-p0, P23) — board health + live worklist: derived pins. `python3 -u -m sim.board` -> `PASS B64: 7/7 gates` `1069dfa3c5a25bd6` (`evidence/b64_board.txt:110`); 8/8 NO-OP MU9 (`evidence/b64_mutate.txt:10`).
| claim | evidence | conf |
|---|---|---|
| G0 pins+golden | `evidence/b64_board.txt:87` | V MU5 |
| G1 new 3==pin==cmp, 34 mism, t4 nb 20/18 P24/B65 | `evidence/b64_board.txt:92` | V MU1 MU3 MU6 |
| G2 sav 17==pin==cmp, 13 mism, t18 uo 6/5 P25/B66 | `evidence/b64_board.txt:97` | V MU2 MU3 MU6 |
| G3 board==board_of; synthetic selftest; one-cell controls | `evidence/b64_board.txt:100` | V MU1 MU2 MU6 |
| G4 wl==OWNER_SLICE P24/B65@4 new, P25/B66@18 both; cmp/cells | `evidence/b64_board.txt:103` | V MU1 MU2 MU7 |
| G5 JSON round-trip, contents==board_of, digest def | `evidence/b64_board.txt:106` | V MU1 MU2 MU3 MU7 MU8 |
| G6 determinism x2 1069dfa3c5a25bd6; 60 rows/2 MODE/2 wl | `evidence/b64_board.txt:109` | V MU4 MU8 |
| OPEN: reporter; routing | `evidence/b64_board.txt:83` | OPEN |
## B69 - ROTATED VERBATIM to `docs/named-archive-p29-rows.md` (sha1 `a83a52170cd58b21c13f035a774954507b687fda`, 1372 B): (s349-b43, P28, 5/5, 9mut NO-OP MU9) — combat law vs a recorded live fight (`sim/combatrecord.py`). `python3 -u -m sim.c. One line per archived claim:
- G0 capture 55/689/264/18 shape, stride 52, sha16 0d837676bce64596 + provenance header, [V MU1 MU2]
- G1 hit rule rA>rD -> defender damaged else attacker, struck byte +1, 2 live ties -> [V MU3]
- G2 per-hit dmg == hit_damage (25 psi fights, 173 hits), maxHP == 10*clamp(reactor,1,3) + [V MU4 MU5]
- G3 combat.resolve replays recorded designs/morale/rolls (exact roll consumption) -> [V MU6]
- G4 unmodified base visible live: A==attack_strength 8/47, D==defense_strength 17/47; rest [V MU7 MU8]
- OPEN: caller modifiers (SE (SE+8)/16), all reactor 1, 7 blank-design + 1 retreat excluded [OPEN]
- path tokens: `evidence/b69_combatrecord.txt:17` `evidence/b69_mutate.txt:10` `evidence/b69_named_rotate.txt:2` `evidence/b69_named_rotate2.txt:2` `evidence/b69_combatrecord.txt:6` `evidence/b69_combatrecord.txt:8` `evidence/b69_combatrecord.txt:10` `evidence/b69_combatrecord.txt:12` `evidence/b69_combatrecord.txt:14` `evidence/b69_combatrecord.txt:18`

## B68 - ROTATED VERBATIM to `docs/named-archive-b73-b68-rows.md` (sha1 `d3a55335a7480ee1e765d0546c4734dd58895731`, 1783 B): (s349-b46, P27, Tier B 7/7, 12 mutants NO-OP MU13) — UI in-game HUD step (`sim/hud.py` + `sim/uiwalk.py` over. One line per archived claim:
- G0 pins 1357 panes; Icons.pcx 800x600 sha16 e1e7e213717bb350; fixtures 800x600 sha16 printed; 5 HUD panes Script.txt [V MU6 MU9]
- G1 26/26 coordinate hits, B62 15-screen path unchanged, HUD seq [V MU5 MU9 MU]
- G2 transcript 29 lines disk==mem sha pinned, replay 26/26; tampered step1 coord/target fail step1, HUD step18 fail [V MU1 MU7]
- G3 21 fresh PNGs (14 1280x768 + 7 HUD 800x600) 21/21 unique combined sha; G5 INGAME_HUD sha + T1 rows + disk==render + [V MU2 MU3 MU]
- G4 controls trunc/rival/outside/HUD NOOP, TC band-offset y440 NOOP, ENERGY chip, FINISHINGTURN ok/cancel no-advance [V MU4 MU12]
- G6 determinism content digest 70be6cfa5bb0caeb x2; ACCEPT digest ddc72b9598435a01 [V MU10]
- OPEN UNMODELED: HUD chrome rects declared (MENU/COMMLINK/HQ/status chips); Icons.pcx base only; PIL font; $subst raw; [OPEN]
- path tokens: `sim/uiflow.py` `evidence/b68_uiwalk.txt:15` `evidence/b68_mutate.txt:14` `evidence/b68_uiwalk.txt:8` `evidence/b68_uiwalk.txt:9` `evidence/b68_uiwalk.txt:10` `evidence/b68_uiwalk.txt:11,13` `evidence/b68_uiwalk.txt:12` `evidence/b68_uiwalk.txt:14-15`

## B61 (s348-b43, P20, 7/7, 15mut NO-OP MU10) — combat in B44 50-turn run: B54 orders + B52 law (`sim/aicombat.py`). `python3 -u -m sim.aicombat` -> **`PASS B61: 7/7 gates`** `digest 849cb36490d8aa38` (`evidence/b61_aicombat.txt:58`); 15/15 (`evidence/b61_mutate.txt:16`).
| claim | ev | conf |
|---|---|---|
| G0 offsets 0x24-0x2a, alpha 21/10/7/4/13/3, ring8==STEP_TABLE[:8], save m54b_clean 2150/18/67/human 3, B44 4c5edb1a92011258 | `evidence/b61_aicombat.txt:6` | V MU2 |
| G1-G4 256 orders, 115 fights (66/49), 0 inv, 67+52-2-115==2, dead probe | `evidence/b61_aicombat.txt:41`, `:50` | V MU4 MU7 MU8 MU9 MU14 MU15 |
| G2-G3 A/D, indep maxHP, promote cap 6, persist, 0x18 <=2 steps replay, arrived==fights | `evidence/b61_aicombat.txt:44`, `:47` | V MU5 MU6 MU11 MU12 |
| G5-G6 digest x2 bbfea0776373c7b0; rivals friendly 149, unarmed 45, silent 0, human 14/14, teleport 8 | `evidence/b61_aicombat.txt:53`, `:56` | V MU1 MU3 MU13 |
| OPEN: ring/stack/base, artillery, triggers, morale 2, AI, LCG | `:57` | OPEN |

## B60 - ROTATED VERBATIM to `docs/named-archive-s349-b68-rows.md` (sha1 `554c9a3c2ca0c3e75b7395828aadd21e5dd845a8`, 1344 B): (s348-b42, P19, 7/7 8mut NO-OP MU8) — human-slot no-orders parity (`sim/humanparity.py`). `python3 -u -m sim.humanparity` -> **`PASS B60: 7/. One line per archived claim:
- G0-G1 pins golden/save/alpha/m56; start 2150/18/human 3 base pop 3 head 2 box 5 cc 0 c0 3 f0 3 d0 0; 6 units 5 homed (+0x2e) 1 unh [V MU1 MU2]
- G2 growth inert: B49 step box 5 cc 0 T 40 -> 0 grows, pop 3 [V MU3]
- G3-G4 series == golden 6->3->5 field-for-field: losses r17-19 (unhomed first) -> 3 homed d0 2; builds r23,28 5 apart == ceil(9/2); [V MU4 MU5]
- G5 capture audit: mid-turn state_after turns [5,10,15,16,18,26,30]; rises 24,29 + drops 19,20 clean; turn-18 drop corroborated [V MU6]
- G6 rivals (units/bases comparator) 23/21/28/27/19 all <30, five distinct scores; digest x2 [V MU7 MU8]
- OPEN: combat target rule, produced-unit home +0x2e support-exempt (inferred), SE rating 0, no sim.ai/play wiring [OPEN]
- path tokens: `evidence/b60_humanparity.txt:57` `evidence/b60_mutate.txt:9` `evidence/b60_humanparity.txt:7` `evidence/b60_humanparity.txt:13` `evidence/b60_humanparity.txt:47` `evidence/b60_humanparity.txt:53` `evidence/b60_humanparity.txt:56`

## B63 - ROTATED VERBATIM to `docs/named-archive-s349-b68-rows.md` (sha1 `0ff19ea443b57016acb037f3f8f226870cf64054`, 1466 B): (s348-p0, P22, Tier B 7/7, 9 mut NO-OP MU10) — campaign board `sim/board.py`: 30-turn x 4-field sim vs golden table BOTH modes via `sim.play. One line per archived claim:
- G0 B45 pins + golden 30 rows seed 137844099 [V MU9]
- G1 --new: 43 mismatched, score 0, div t1 n_bases 23/18 P17/B58; units_ours t18 6/5 P19/B60 [V MU1 MU2]
- G2 --sav: 34 mismatched, score 3, t1-3 ok, div t4 n_bases 20/18 P18/B59 [V MU1]
- G3 board == sim.play.score (2 modes + 8 fields) + perturbs t11/t6/t18 [V MU1]
- G4 worklist: n_bases P17/B58@1, n_bases P18/B59@4, units_ours P19/B60@18 [V MU2 MU3 MU4 MU]
- G5 JSON smac-board/1 round-trip, digest=sha256(blob)[:16] [V MU4 MU5 MU6]
- G6 determinism x2, txt 60 rows / 2 MODE / 3 worklist [V MU4 MU5 MU8]
- OPEN: reporter only; slice map = declared table; NAMED M304+M306 rotated verbatim [OPEN]
- path tokens: `evidence/b63_board.json:1` `evidence/b63_board.txt:111` `evidence/b63_shell_twice.txt:1-2` `scripts/b63_mutate.py` `evidence/b63_mutate.txt:11` `evidence/b63_board.txt:88` `evidence/b63_board.txt:93` `evidence/b63_board.txt:98` `evidence/b63_board.txt:101` `evidence/b63_board.txt:104` `evidence/b63_board.txt:107` `evidence/b63_board.txt:110`

## B62 - ROTATED VERBATIM to `docs/named-archive-b110-m389-rows.md` (sha1 `1f2e9c354af5e9b8d31f21acb70311dbedcd9dbd`, 1362 B): (s348-b46, P21, Tier B 7/7, 10 mutants NO-OP MU11) — UI full new-game walkthrough (`sim/uiwalk.py` over `sim/uiflow.py`).

- G0 pins 1357 panes/15 screens/17 steps/alpha counts (5,6,7); pane split 14+terminal; G1 17/17 coordinate hits, 15-screen path, faction 2 UNIV, toggle [V MU5 MU6 MU9]
- G2 transcript 20 lines disk==mem sha pinned, replay 17/17, tampered coord/target fail at step1 [V MU1 MU7]
- G3 15 fresh-rendered PNG screens 1280x768 15/15 unique, combined sha pinned; G5 HUD sha + state ['FACTION 2 UNIV','RULES TOGGLED 1 [3]'] [V MU2 MU3 MU8 MU9]
- G4 controls: truncated stops NEWBASE rejected; rival SCENARIO->ST_TERM rejected; outside NOOP; row+20 got 3 cur WORLDLAND detected [V MU4]
- G6 determinism content digest 43a8953c4d341b91 x2; ACCEPT 7/7 digest a9f7770701159c28 x2 [V MU10]
- OPEN UNMODELED: declared monospace render no PCX/animation/sound; HUD terminal mock; non-canonical branches in B55 G5; no persistence [OPEN]
- path tokens: `evidence/b62_uiwalk.txt:15` `evidence/b62_mutate.txt:12` `evidence/b62_uiwalk.txt:8-9` `evidence/b62_uiwalk.txt:10` `evidence/b62_uiwalk.txt:11,13` `evidence/b62_uiwalk.txt:12` `evidence/b62_uiwalk.txt:14-15` `evidence/b62_uiwalk.txt:8`

## B58 (s348-b41, P17, 7/7, 9mut NO-OP MU9) — start parity: `--new` at m289 turn-0 (`sim/startparity.py`). ACCEPT `sim.startparity` -> **`PASS B58: 7/7 gates`** `digest c3d0bb8416f0f16f` (`evidence/b58_startparity.txt:26`), 9/9 (`evidence/b58_mutate.txt:11`); play 3 (`evidence/b45_play.txt:44`), pipe (`evidence/b53_pipeline.txt:77`).
| claim | evidence | conf |
|---|---|---|
| G0-G2 pins; hdr 2150/18/3/1/6, t1 2151/18/1/6 == seed/PRE 18 | `evidence/b58_startparity.txt:5`, `:8`, `:11` | V MU1 MU2 MU3 |
| G3 POST 23 == PRE 18 + 7F - 2D, 5 surv, 77d48caeb9fe3213; G4 start==seed bytes 74d0f44ab9b9290b, +5x304B | `evidence/b58_startparity.txt:14`, `:17` | V MU4 MU5 |
| G5 t1 18/1/6, score 3 (t4 nb 20!=18), POST rival 0; G6 digest x2 | `evidence/b58_startparity.txt:20`, `:23` | V MU6 MU7 MU8 |
| RATCHET SCORE_NEW 0->3, BASELINE 0->3; shift reddens | `evidence/b45_play.txt:17`, `evidence/b53_pipeline.txt:73` | V MU7 |
| OPEN: POST end-state; founder replay B59; seed header-only | `evidence/b58_startparity.txt:25` | OPEN |

## B59 - ROTATED VERBATIM to `docs/named-archive-b110-b26-m343-m314-b78-rows.md` (sha1 `1b02690a9a43815bb8568fe496df5c53ce22074a`, 1193 B): (s348-b44, P18, 7/7, 8 mut NO-OP MU8) — AI founding/expansion parity: B44 loop applies the recorded m289 FOUND/DESTROY stream on the derived schedule. One line per archived claim:
- G0 pins; 30 rows 2150/18->2180/23; log 7 FOUND cnt 18..23 + 2 DESTROY 21,24; POST 23 [V MU1]
- G1 K=11; earliest rounds 6,9,18,19(3),22,23,29; pref[k(t)]==GOLDEN_NB 30/30 [V MU2]
- G2 7 founds == recorded order; 2 destroys tail (6,12,48),(6,1,43); esi 0; POST 23 [V MU3 MU4]
- G3 nb == GOLDEN_NB 30/30; first found round 6 not 3; turn 4 nb 18 (was 20) [V MU4]
- G4 SCORE 17 == leading 17 == SCORE_SAV; div t18 units_ours (B60) [V MU4 MU5]
- G5 det x2; G6 rivals pod-scan 3, no-destroy 19/30 end 25, idle 6 [V MU6 MU7]
- ACCEPT 7/7, 8/8 NO-OP MU8; sim.play --sav 17 (`:28`), PASS B45 9/9 (`:45`) [V MU1-MU8]
- path tokens: `sim/foundparity.py` `sim/ai.py` `evidence/b59_foundparity.txt:28` `evidence/b59_mutate.txt:9` `evidence/b59_play.txt:28`

## B53 - ROTATED VERBATIM to `docs/named-archive-b79-rows.md` (sha1 `e294c56730594063be27ae54ba3fea767f1c1591`, 849 B): (s347, P12, 8/8 10mut NO-OP MU9) — pipeline terrain+growth+support/research+AI (`sim/pipeline.py`); re-measured at B58 over the 18-base turn. One line per archived claim:
- G0-G3 pins/start/50-turn e/p/t/b/u; start 18 bases; yields==sim.terrain 5 recycling; 66 grows 10/9 pop 49->120 [V MU1 MU2 MU3 MU]
- G4-G7 6 discovers/6 factions; 350 rows 794 chg 2446/61 deb; score 3==base rival 4; digest 1bc8ac41eb2bdf7c x2 [V MU5 MU6 MU7 MU]
- OPEN: base-tile only, special=0, home +0x2e assumed, SE 0, no RNG [OPEN]
- ACCEPT 8/8, 10/10 NO-OP MU9 [V MU1-MU8 MU10]
- path tokens: `evidence/b53_pipeline.txt:77` `evidence/b53_pipeline.txt:5` `evidence/b53_pipeline.txt:67` `evidence/b53_mutate.txt:11`

## B52 - ROTATED VERBATIM to `docs/named-archive-b111-s357-rows.md` (sha1 `f9471ca2de1086e5ffc6a98fe5c1eac264d3bcbe`, 1146 B): (s347-b43, P3, 6/6, 13 mutants NO-OP MU11) — combat resolution (`sim/combat.py`): attack-resolution law. `python3 -u -m. One line per archived claim:
- G0 alpha tables 21/10/7/4/3/13 + function-scoped binary anch [V MU1 MU12]
- G1 A=32W(m+6) D=32A(m+6) 256/256, 1152/576; psi 3:2/1:1/1:1; [V MU2 MU7 MU9 MU13]
- G2 RULES 21..41 == alpha sum 810; mod ((100+rule)*x)//100, p [V MU3 MU8]
- G3 hit P(rand()%A>rand()%D): P(256,256)=32640/65536, P(384,2 [V MU4]
- G4 normal 1 HP (10 hits), tie->defender, alternation 19 roun [V MU5 MU9]
- G5 no 0x93329c store; promotion <6/plan<8 or armor>1, <=2 au [V MU6 MU10]
- OPEN UNMODELED: modifier triggers, stacks, retreat, artiller [OPEN]
- path tokens: `evidence/b52_combat.txt:23` `evidence/b52_mutate.txt:14` `evidence/b52_combat.txt:2-4`

## P3-ANS (s347) — `PASS P3-ANS: 6/6 gates` `digest 440291e9f8cff72e` (`evidence/p3_attack_law.txt:36`); 9/9 mutants.
| 0x4cffa0>0x502c40>0x502cd0; A=32W(m+6); D=32armor(m+6) | `evidence/p3_attack_law.txt:2-13` | V MU1 MU2 MU7 MU8 |
| RULES 21..41->0x92a2f8..0x92a364 psi 3:2/1:1/1:1; rand%A vs rand%D hit rA>rD P=.498 | `:14-24` | V MU3 MU4 |
| maxHP 10*clamp(reactor,1,3); psi hit=reactor; HP<=0 dies; no 0x93329c store; winner +1 <6, >2 50% | `:25-34` | V MU5 MU6 MU9 |
| OPEN: modifiers, stacks/retreat/artillery; no oracle | `docs/attack-resolution-law.md:174` | OPEN |

## B57 - ROTATED VERBATIM to `docs/named-archive-b62-b57-rows.md` (sha1 `0eb63c9901ef0272acff5c5f8f4f88436860a5c5`, 2161 B): (s347-p0, P16, 8/8, 12 mutants NO-OP MU10) — AI diplomacy in the B44 50-turn loop: B51 pair model A/B/cell over B36-B40. One line per archived claim:
- G0 pins A/B/cell/lease/actions/schedule + save 2150/human 3/actors [1,2,4,5,6,7] + unhooked B44 digest 4c5edb1a92011258 [V MU1]
- G1 50-turn run 2150->2200, 270 diplo actions (45/actor), human 0, 50 ticks; hook fired 350 times in B3 order [4,5,6,7,0,1,2]; trace == schedule+partner formula [V MU2 MU3 MU5 MU6 MU11 MU12]
- G2 every-snapshot + final law checks 0 violations; pinned max pact 12 / war 24 pairs, final war 12 / pact 0 [V MU2 MU3 MU7 MU11]
- G3 no self-pair writes: diagonals A/B/C 0 at 320 snapshots (trace+ticks), self_targets 0, 36 expels distinct [V MU2]
- G4 B37 lease tick: 6 arms cell 50 -> 0 over 50 ticks, 0x40 held then cleared, 6 expiries t49; 3200 pair checks (50x64), nonlease max 0 [V MU4 MU5]
- G5 B44 parity: observable blob + 50 snapshots identical with/without hook (4c5edb1a92011258), world_mutations 0 on 400 calls [V MU1]
- G6 determinism + anchors twice, digest e309f628c0c0e92a [V MU2-MU8 MU11 MU12]
- G7 rivals pinned exact: self-target diag 2148532504 / self_targets 300, tick-skip 0 ticks/expiries, silent 0 actions [V MU3 MU6 MU7 MU9]
- POLICY DECLARED actors [1,2,4,5,6,7] from save, human 3 excluded, schedule literal; live AI attitude/caller UNMODELED [OPEN]
- ACCEPT digest 53c80686f54baf50; 12/12 NO-OP MU10 (`scripts/b57_mutate.py`) [V MU1-MU12]
- path tokens: `sim/aidiplo.py` `sim/ai.py` `evidence/b57_aidiplo.txt:41` `evidence/b57_mutate.txt:13` `evidence/b57_aidiplo.txt:8` `evidence/b57_aidiplo.txt:22` `evidence/b57_aidiplo.txt:25` `evidence/b57_aidiplo.txt:28` `evidence/b57_aidiplo.txt:31` `evidence/b57_aidiplo.txt:34` `evidence/b57_aidiplo.txt:37` `evidence/b57_aidiplo.txt:40` `evidence/b57_aidiplo.txt:4`

## B55 - ROTATED VERBATIM to `docs/named-archive-b109-b55-b59-rows.md` (sha1 `6c9d55a51e20984d53de87c9d0ee567edb7a76cb`, 1655 B): (s347-b46, P14, Tier B 7/7, 12 mutants NO-OP MU13) — UI pane-flow: headless event dispatch over `script_parsed.json` panes/geometry (`sim/uiflow.py`). One line per archived claim:
- G0 corpus 1,357 panes; 19 reachable routed; every target exists [V MU1]
- G1 hit-test on all 19 panes: row/lb/button centers, header/outside NO-OP, ROW_H=20, disjoint [V MU2 MU3]
- G2 exe/alpha parity: 6 literals ascending + `FUN_005b2970();` call; model edges; alpha WORLDSIZE/DIFF/FACTIONS [V MU4 MU5 MU8]
- G3 coverage + rivals refused + 114-widget coord sweep lands declared targets; listbox select used [V MU1 MU6 MU7]
- G4 coordinate walk TOPMENU>MAPMENU>6 worldgen>DIFFICULTY>USERULES>FACTION>PLANETFALL>NEWBASE>INGAME_HUD [V MU5 MU8]
- G5 branches/cancels/QUICK START bypass/NO-OP [V MU3 MU5 MU6 MU7 MU8 MU9 MU10]
- G6 on-disk PNG bytes hashed == pinned sha256, deterministic vs 2 renders [V MU11 MU12]
- OPEN: widget coords, chrome OK/Cancel, worldgen order after WORLDSIZE, cancel targets, GENDER/NAME not on exe chain [OPEN]
- path tokens: `sim/uiflow.py` `evidence/b55_uiflow.txt:51` `evidence/b55_uiflow.txt:49` `scripts/b55_mutate.py` `evidence/b55_mutate.txt:14` `evidence/b55_uiflow.txt:8` `evidence/b55_uiflow.txt:10` `evidence/b55_uiflow.txt:13-16` `evidence/b55_uiflow.txt:36` `evidence/b55_uiflow.txt:41-42` `evidence/b55_uiflow.txt:43-48`

## B54 - ROTATED VERBATIM to `docs/named-archive-b110-m389-rows.md` (sha1 `592e9772cd71d13bb2bd544dc7fc079648124c1e`, 1556 B): (s347-b42, P13, 6/6, 9 mutants NO-OP MU8) — unit orders (`sim/orders.py`): alpha `#ORDERS` 9 rows -> model order bytes; terraform `#TERRAIN+4`; turn.

- G0 `#ORDERS` 9 rows mapped 9/9 to model bytes (row index != byte for 4..8); mapping digest 2dd5732812916f28; issuer FUNs = ORDERS.md docs [V MU1 MU2]
- G1 331 recorded verified transitions (sentry 291, hold 3, move-to-base 37) 0 mismatches [V MU1 MU2]
- G2 terraform mode+4 20/20 + issue 20/20; recorded 0x9/0xa/0x14/0xe; save census 269 bytes/269 units; 0x58 DECLARED [V MU3 MU9]
- G3 m37-m41 ladder parity, gated counts (m38 10, m37 5, road 2, magtube 4), final 0x108006/0x10800e [V MU3 MU4]
- G4 loop: stay orders stay; move 2 steps/6 MP clears; parity never arrives; wrap+seam; flag reset; road terr 2 rounds [V MU1-MU6]
- G5 raw anchor 75c70f4ec74e58a7 == pinned x2; rows digest 575f5ec4fd547725 [V MU3 MU4 MU7]
- ACCEPT digest 275acfd0f4fd3856; 9/9 NO-OP MU8 (`scripts/b54_mutate.py`) [V MU1-MU9]
- OPEN: sentry patrol, convoy/road-to/tube-to, explore policy, 0x58 bit, +28 sub-mode, flags reset, AI/UI choice [OPEN]
- path tokens: `evidence/b54_orders.txt:21` `evidence/b54_mutate.txt:10` `evidence/b54_orders.txt:4` `evidence/b54_orders.txt:6` `evidence/b54_orders.txt:8` `evidence/b54_orders.txt:13` `evidence/b54_orders.txt:15` `evidence/b54_orders.txt:18` `evidence/b54_orders.txt:22`

## B56 - ROTATED VERBATIM to `docs/named-archive-s349-b66-rows.md` (sha1 `a5f13a74aab6932c394fe719742a3e33fe5845be`, 1796 B): (s347-b44, P15, 8/8, 9 mutants NO-OP MU9) — faction SE settings in the turn loop: save block-A SE state (choices +0x228, ratings +0x24c, D +. One line per archived claim:
- G0 pins alpha sha1 `955d147a67031da6`, B38 sha256, save sha256, grid `e0bb2deb53ecb96c` [V MU1]
- G1 B38 field-for-field: settings (1,2,1,3) -> `[0,-4,1,0,4,4,2,0,2,-1,0]` == `evidence/b38_socio.txt:50` [V MU2]
- G2 M100/M102 rebuild law `ratings == Socio.apply(choices)+D` 136/136 rows, 17 saves, digest `68fd5fcc19aa09ee` (59 choices-nonzero [V MU3]
- G3 `#SOCECONOMY` 9 rows parsed: Wealth +1/base -> net +3; -3 -2/base; -1 HQ; +2 square; clamps [V MU4 MU8]
- G4 growth term: GROWTH=+2 moves factor 10->8, threshold 20->16, step accrue->grow [V MU5]
- G5 support/morale: SUPPORT=+1 charge 2->1; MORALE=+4 level 1->4; clamps 4->3, 9->4 [V MU6]
- G6 turn loop (`sim.se.apply_round` via `headless.simulate(se=True, se_impl=...)`): economy 2 rows, growth 32 boxes, support 10 bas [V MU3 MU7 MU8]
- G7 rivals fail: D-dropped 17/136, sign-only, alphabetical, rating-ignored, term dropped [V MU8]
- OPEN: D-accrual writer (read only), era/clamp legs, per-square count 0, support home=tile ASSUMED, storage floor 0, round order [OPEN]
- path tokens: `sim/se.py` `evidence/b56_se.txt:51` `evidence/b56_mutate.txt:10` `evidence/b56_se.txt:7` `evidence/b56_se.txt:12` `evidence/b56_se.txt:18` `evidence/b56_se.txt:25` `evidence/b56_se.txt:29` `evidence/b56_se.txt:33` `evidence/b56_se.txt:43` `evidence/b56_se.txt:47`

## B51 - ROTATED VERBATIM to `docs/named-archive-b53-s347-rows.md` (sha1 `7620c9315640263f9464227aa77e6f25f5c5ce3b`, 1320 B): (s346-b44, P11, 7/7, 12 mutants NO-OP MU12) — diplomacy action layer (`sim/diplo.py`): one stateful . One line per archived claim:
- G0 offsets/mask pins + pair independence [V MU1]
- G1 B36 16-event transcript replay on A, pre-state+order+symmetric [V MU2 MU3]
- G2 B39 API + peace-host vectors parsed from the recorded line [V MU4 MU5 MU6]
- G3 B37 lease trace t29/30/40, expiry [79], digest a068538690fbe406 [V MU7 MU10]
- G4 B40 11 expel scenarios S1-S10 (S9 0x42/0x100010) [V MU8 MU9]
- G5 integrated ladder+lease+host+expel+expiry [V MU2 MU3 MU5 MU7 MU8 MU9 MU10]
- G6 anchors twice a166da49b8da057e + recorded vectors [V MU11]
- OPEN: caller policy, B nouns, tick cadence, expel caller, save/UI/AI [OPEN]
- ACCEPT digest 5ead80dcdc5f76f7; 12/12 NO-OP MU12 (`scripts/b51_mutate.py`) [V MU1-MU11]
- path tokens: `sim/diplo.py` `evidence/b51_diplo.txt:19` `evidence/b51_mutate.txt:13` `evidence/b51_diplo.txt:3` `evidence/b51_diplo.txt:5` `evidence/b51_diplo.txt:9` `evidence/b51_diplo.txt:11` `evidence/b51_diplo.txt:13` `evidence/b51_diplo.txt:16` `evidence/b51_diplo.txt:18`

## B50 - ROTATED VERBATIM to `docs/named-archive-s347-p3-rows.md` (sha1 `132b5703c14daef434ff23badb4cd23df0302706`, 1168 B): (s346-b43, 7/7, 8 mutants) — support + morale (`sim/support.py`). `python3 -u -m sim.support` -> **`PASS B50: 7/7`** `digest a030db9cfbe73b9. One line per archived claim:
- #SOCSUPPORT 8 rows -4..3; #RULES row 10 only [V MU2 G1]
- #SOCMORALE 9 rows -4..4 mods; #MORALE 7 levels [V MU3 G2]
- #UNITS 14 rows id=index; q50=2 = Scout Patrol (measured :388/:312) [V MU4 G3]
- charge sweep, rating3 base-size, home split, morale [V MU5 MU3 G4]
- idle rounds: model charge 17 minerals, recorded energy flat 19 [V MU6 G5]
- m46e recorded energy 19,19; model 4 minerals/round (garrison=nmine ASSUMED) [V MU6 MU7 G6]
- sha pins + two-decode digest `2804e61b635aa40d` [V MU1 G0]
- OPEN: disband, SE rating, promotions, defense, ledger; mineral charge model-only, home=nmine ASSUMED [OPEN]
- path tokens: `evidence/b50_support.txt:10` `evidence/b50_mutate.txt:9` `evidence/b50_support.txt:2` `evidence/b50_support.txt:3` `evidence/b50_support.txt:4` `evidence/b50_support.txt:5` `evidence/b50_support.txt:6` `evidence/b50_support.txt:7` `evidence/b50_support.txt:1`

## B45 - ROTATED VERBATIM to `docs/named-archive-s347-rows.md` (sha1 `78571e12fe288bedd422bab1e9a7961d6a7606be`, 2030 B): (s346, slice P5, BUILD 9/9, 13 mutants: 12 killers + NO-OP MU11; every gate G0-G8 has a named killer, some shared) — `sim.play`: golden-trac. One line per archived claim:
- G0 pins 6 inputs sha256[:16]; golden 30 rows seed 137844099 start 18 bases; m289 log 7 FOUND cnt [18,19,20,20,21,22,23] + 2 DESTROY; census POST 23 [V MU1]
- G1 golden series: nb_after 18->23, bases_ours all 1, units_ours 6->3->5, continuity [V MU2]
- G2 --new = B41 image (year 2150, nb 23, 7 factions) + B44 loop 50 turns 2150->2200, human 0 actions, B41 digest 77d48caeb9fe3213, header seed == requested == golden [V MU3/MU4/MU10/MU12]
- G3 --new SLICE SCORE=0: turn 1 n_bases 23 vs golden 18 (B41 ledger up front) [V MU4/MU5/MU6]
- G4 --sav SLICE SCORE=3: turns 1-3 equal all 4 fields; turn 4 n_bases 20 vs 18 (B44 founds turn 3) [V MU6]
- G5 comparator: golden self 30; nb@10->10, year@5->5, bo@20->20, uo@17->17; dropped field -> 30; dropped turn 1 -> field turn [V MU6/MU13]
- G6 event log well formed + accounting exact; recorded stream matched prefix 0 of 7 ops ((6,20,48,18) vs sim (6,24,56,18)) [V MU7]
- G7 rivals idle 6 / no-nb 17 / yr+bo 30 (inflated) vs loop 3; seed+1 obs identical, header only; G8 digest 00a3170639ff7812 x2 [V MU6/MU8/MU9/MU12]
- path tokens: `evidence/b45_play.txt:44` `evidence/b45_mutate.txt:14` `evidence/b45_play.txt:6`

## B48 - ROTATED VERBATIM to `docs/named-archive-s347-rows.md` (sha1 `815227da416807d5214322e321634c83b5d0dfd9`, 1688 B): (s346, slice P8, BUILD 10/10, 11 mutants: 10 killers + NO-OP MU11; every gate G0-G9 has a named killer, some shared) — save/load round-trip. One line per archived claim:
- G0 pins: 3 inputs sha256[:16]-pinned [V MU1]
- G1 direct 8 turns 2150->2158, B6 validate 4/4 by NAME, 7 factions x 8 rounds [V MU3]
- G2 split 3 turns == direct history[0:3]; ends 2153, energy == direct r2 [V MU4]
- G3 image 242,539 B, diff [84] literal (0x66->0x69 at +84, +85=0x08), modeled spans, tail identical [V MU2/MU4]
- G4 reload via sim.save: year 2153 cur 3 tfbit 0 (literals), 18 bases/67 units, full record bytes equal [V MU2/MU4/MU9]
- G5 continuation history == direct[3:] byte-identical (sha 2875e15651d0ada3), final == direct, 4/4 by name [V MU2/MU3/MU4/MU5]
- G6 discriminating: no energy carry differs on 30 economy rows, energy fields ONLY [V MU2/MU3/MU4/MU6]
- G7 discriminating: no-reload 5 turns ends 2155 != 2158 [V MU2/MU4/MU7/MU9]
- G8 second edge r5: image2 == build from original, continuation == direct[5:] [V MU4/MU8]
- G9 determinism: digest x2, image sha x2 AND image bytes, canonical continuation state equal [V MU10]
- path tokens: `sim/roundtrip.py` `evidence/b48_roundtrip.txt:25` `evidence/b48_shell_twice.txt:2` `evidence/b48_mutate.txt:12` `evidence/b48_roundtrip.txt:14`

## B49 - ROTATED VERBATIM to `docs/named-archive-b53-s347-rows.md` (sha1 `e429e57656a1eb2285cee988b031e182d995e32c`, 1024 B): (s346-b42, BUILD 7/7, 10 mutants: 9 killers + NO-OP MU8, every gate G0-G6 killed) — population growt. One line per archived claim:
- G0 alpha RULES 2/10/7/14, SOCGROWTH 10, DIFF 6 [V MU1]
- G1 live store 40 pop7 factor10 (T=80); shape; clamps; difficulty 1->9 0->8 [V MU2/MU10]
- G2 box += cc: live 40->37->34->31 cc-3; pairs 92/104 [V MU3]
- G3 chain 116 pairs: 6 growths box>=9*(pop+1), box_new==cc_new [V MU4]
- G4 +7 tick (recorded prev!=owner): Court 16..12, Morgan 39..35, Virgin Soil 3..0 [V MU5]
- G5 capture 0x32 (disasm 4f3a89); tick CF parsed; prev==owner 20->18 [V MU5/MU6]
- G6 caps 7/14+24/25; PE pop 7 refused; cap store 37 [V MU3/MU7/MU9]
- path tokens: `sim/growth.py` `evidence/b49_growth.txt:11` `evidence/b49_mutate.txt:11` `evidence/b49_growth.txt:1`

## B47 - ROTATED VERBATIM to `docs/named-archive-b53-b47-rows.md` (sha1 `001c19cee81b05c4b563d4bcb3a149eaa683f4e5`, 1265 B): (s346, P7, Tier A 9/9, 20 mutants + NO-OP MU10 MU11) — `sim/terrain.py`: `python3 -u -m sim.terrain`. One line per archived claim:
- template 0x6938e0 20x32: road 0x4/magtube 0x8/forest 0x200000/borehole 0x1000000/monolith 0x2000; SET&CLR self-overlap rows [2,3,4 [V MU2 MU2b MU2c MU2d G1]
- threshold 2*work all 20; solar 8/12/16; road 4; magtube 8 [V MU4 G3]
- 17 CHECK pairs pinned (digest e01537ba6924ba27, per-file counts, landmark lines); landmarks 24/4/8 [V MU5 MU5b MU5c MU5d G4]
- recorded-chain replay: raise 10 ev 4..24, m37c2, road 2/C ->0x108006, magtube 2,4,6,C ->0x10800e; class5=1 inferred [V MU6 MU6b MU6c G5]
- RESOURCEINFO ocean/base/forest/monolith/borehole; no-cap borehole (0,6,2) +4 psi [V MU7 G6]
- bonus special k -> resource k only (full matrix), farm +1, improved sea 2,1,3, adv-eco +1, recycling bits 3/0x1a (1,1,1); remaps;  [V MU3 MU3b MU3c MU8 MU8b G2/G7]
- path tokens: `sim/terrain.py` `evidence/b47_terrain.txt:39` `evidence/b47_mutate.txt:25` `evidence/b47_table.txt:22` `evidence/b47_terrain.txt:12-14`

## B41 - ROTATED VERBATIM to `docs/named-archive-b53-b47-rows.md` (sha1 `33757c815000911e545fc2843c7007dbe186a8b0`, 1575 B): (s346, slice P1, BUILD 10/10, 12 mutants: 11 killers + NO-OP MU10; every gate G0-G9 has a killer) — . One line per archived claim:
- G0 pins: 6 inputs sha256[:16]-pinned (sav/log/census/trace/map/rules) [V MU9]
- G1 seed == golden start: save (18,2150,3) == census PRE, trace start 2150/18 [V MU7]
- G2 pod 52-B round-trip: x/y/owner read back from the record 7/7; events' FOUND == golden [V MU6]
- G3 B14 scan: self-argmax esi==0 own site value>0 7/7; ungated loses fac1(27,29) [V MU1]
- G4 B13 dispatch: gated founds own tile 7/7 == golden; distant never; ungated at FAR_TARGET (not own tile) [V MU2/MU6/MU12]
- G5 op stream 9/9 pre-counts == recorded cnt, all landed, peak 24 end 23 == POST 23 [V MU3]
- G6 write -> re-parse: +5x304 B = 244,059 B, tail identical, 23/23 records [V MU3/MU5]
- G7 m289 post-founding parity: count 23, 5 survivors present, 2 destroyed absent, 7 factions [V MU3/MU4/MU5]
- G8 B6 plays the re-parsed image 5 turns 2150->2155, validate 4/4, 7x5 rounds [V MU8]
- G9 determinism: digest 77d48caeb9fe3213 x2, image sha 1be1d97caa11e29d x2 [V MU11]
- path tokens: `sim/newgame.py` `evidence/b41_newgame.txt:49` `evidence/b41_mutate.txt:13` `evidence/b41_newgame.txt:38`

## B46 - ROTATED VERBATIM to `docs/named-archive-s347-rows.md` (sha1 `f20fe58dbed57c6ed248680df8d9aaaa275fdeb6`, 1448 B): (s346, BUILD Tier B 8/8, no V rows) — UI skeleton: `sim/ui.py` routes the Script.txt pane corpus -> main menu -> new-game setup screen with. One line per archived claim:
- corpus 1,357 panes, ids upper, kinds in {caption,directive,itemlist,button,listbox} [B G0]
- TOPMENU itemlist == 7 recorded items; 10 setup-chain captions exact [B G1-G2]
- PCX openinga/monzoom2 1024x768 P+palette via Pillow [B G3]
- turn.flc 4,473 B 233x23 **20 frames** @128, sizes 1081+5x196+[132,120]+4x196+[120,132]+5x196+16 tile EOF; frame0 sha16 ddf0b9bc6b8b7dc1 (corrects skill 18x196 arithmetic) [B G4]
- Ni.cvr v10.1 scene ACNISL.MAX 5/5 objs 12 frames pile01 22,550 voxels 149 colors [B G5]
- routes SCENARIO/LOADGAME/MULTIMENU/WORLDSIZE exist; SCENARIO->MAPMENU rival fails (MU1) [B G6]
- path tokens: `evidence/b46_ui.txt:32` `evidence/b46_ui.txt:31` `scripts/b46_mutate.py` `evidence/b46_mutate.txt:2` `evidence/b46_mutate.txt:3` `evidence/b46_ui.txt:9` `evidence/b46_ui.txt:10` `evidence/b46_ui.txt:11` `evidence/b46_ui.txt:21` `evidence/b46_ui.txt:22` `evidence/b46_ui.txt:23` `evidence/b46_ui.txt:24` `evidence/b46_ui.txt:25` `evidence/b46_ui.txt:26` `evidence/b46_ui.txt:30`

## B43 - ROTATED VERBATIM to `docs/named-archive-s346-rows.md` (sha1 `661c41e206f7c27dab2bf34605972dd62cf88523`, 945 B): (s346-b43, BLOCKED — no fight oracle) — probe only, NOT the P3 accept: `PASS B43-PROBE: 3/3 gates` `38b534c38cbadbc0` (. One line per archived claim:
- 6 live traces: key `l` order 0->1 `sentry` verified (units 2/6/10/13/5/18); `#ORDERS[1]` Sentry/Board Transport key L [V MU1 MU5 G0]
- alpha: `#ORDERS` 9, `#MORALE` 7, `#WEAPONS` 21, RULES combat rows 21 == indices 21..41 [V MU5 MU2 MU6 MU7 MU8 G1]
- no fight oracle: `smac_play.py` 0 `attack` + no ORDER_* attack label, 0/392 jsonl fight keys, pick-archive:1288 quote, shard_012 names [V MU3 MU9 MU10 MU11 G2]
- OPEN (P3 blocked_on): attack-resolution law — needs attack order + recorded fight; 0x4cffa0/0x4cdc70 target semantics INFERRED [OPEN]
- path tokens: `evidence/b43_blocked.txt:16` `evidence/b43_mutate.txt:12` `evidence/b43_blocked.txt:3-9` `evidence/b43_blocked.txt:10-11` `evidence/b43_blocked.txt:12-13` `evidence/b43_blocked.txt:17`

## B44 - ROTATED VERBATIM to `docs/named-archive-b53-b44-rows.md` (sha1 `40f9f27351339dbc61d60c88accf870ca58fdbc6`, 1334 B): (s346, BUILD 9/9, 10 mutants: 9 killers + NO-OP MU10; every gate G0-G8 has a killer) — AI turn loop:. One line per archived claim:
- ACCEPT `python3 -u -m sim.ai` PASS B44 9/9 digest 4c5edb1a92011258 (`evidence/b44_ai.txt:44`); harness 10/10 (`evidence/b44_mutate [ACCEPT]
- round walk: m30 trace 67/67 via sim.turn; 50 presses 2150->2200, all 8 slots each round [V MU8 G1]
- human idle: slot 3 zero actions, 6 AI factions act (per-faction table) [V MU4 G2]
- expansion: 6 founds esi==0 from Colony Pods, ledger count-strict; m289 golden 7/7 self-argmax pre-op counts [18,19,20,20,21,22,23] [V MU1/MU6 G3]
- build: m56 r0 arrival (29,42,2,3,0) only; no-income rival 0; 52 completions gate+pay+pop+52-B record; price 9 parsed / 8 alpha [V MU2/MU7 G4]
- research: M99 accrual into +0x3c8 vs +0x3d0; 6 discoveries iff thr>=0 and acc>=thr, acc zeroed [V MU3 G5]
- economy: energy_next = max(0, before+gross-upkeep) on 400 rows; energy0 from block A +0x220 [V MU5 G6]
- path tokens: `sim/ai.py` `evidence/b44_mutate.txt:11`

## B42 - ROTATED VERBATIM to `docs/named-archive-b57-b42-rows.md` (sha1 `287bc43674c0159bcab785e5e6c91bf18d57c3c5`, 2037 B): (s346-b42, BUILD 7/7, 11 mutants: 10 killers + NO-OP MU8; every gate G0-G6 has a killer) — research: live=alpha-1 table. One line per archived claim:
- G0 pins: alpha sha `bac04f33eb692085`, traces `01dd50ac3d05d9d1`/`8474e93889a532ac`, 89 alpha / 88 live rows, bounds [V MU1/MU9 G0]
- G1 live index = alpha-1 (6/6 names 10 Alloys..45 IndAuto), 12 Disable rows, Alloys p=(Subat 11, IndAuto 45) [V MU2 G1]
- G2 6 recorded picks eligible under recorded known-facts; p1/p2 bit-drop, fac0, slot 0x58 and out-of-range red; [V MU3 G2]
- G3 depth leaf=2, AGrav d=14; rescale(255,14)=4662 and floor shape (255,2)=32640 (255,1)=65280 (7,3)=597; mini depths [V MU4/MU11 G]
- G4 strict-max ties keep first index 0; fac 0 -> -1; 0x200 human+labs continuation -> 1; human faction refused without [V MU5/MU10 G]
- G5 360 (rate,income,cum0) combos formula==round-ledger oracle; 6@2->12, 5@2->12, need0->10, income0->None [V MU6 G5]
- G6 6 picks 7-way idx/fac/round agreement == recorded PICKS; 4 CONS->pick same-round pairs; pick rounds {74,77,79}, ENT [V MU7 G6]
- UNMODELED: FUN_005a90a0 scoring (recorded index consumed as observation), human FUN_00625af1 (refused), which rate int [OPEN]
- path tokens: `sim/research.py` `evidence/b42_research.txt:10` `evidence/b42_mutate.txt:12` `evidence/b42_research.txt:1`

## B40 - ROTATED VERBATIM to `docs/named-archive-b69-b40-rows.md` (sha1 `0f4e25f040b74c549c332609455f4dac5a988117`, 1640 B): (s344, BUILD 9/9, 12 mutants: 11 killers + NO-OP MU10; every gate G0-G8 has a killer) — expel host FUN_0053f9f0: `B[f][p. One line per archived claim:
- G0 pins: dump sha `7d3294cdf10bc708`, exe sha1 `a889fd11be2fc4cc421fd669dde3eeda93584f90`, 242-insn body, 33 anchors [V MU1 G0]
- all 13 calls direct; relation family reached exactly twice (0x53fcb3->551d70 0x2, 0x53fcc4->551cf0 0x100000), each with [V MU2 G1]
- count cell init 0; 3 stores == init + store after each `inc eax` (cell reload within 4, `call 0x5ab320` within 20); [V MU3 G2]
- filters: unit +0/2/4/0xa/0xe/0x11/0x27, type 0xb, land>=0x60, owner +7, ring 8x4, mask 0xfcffbdff x2, stride 0x34, [V MU4 G3]
- exec: ring home + base teleport (nearest-base 0x4e3700 DECLARED oracle, Manhattan; far base listed first loses); ring [V MU5/MU6/MU]
- M375 parity 0053fcc4/0053fc90; 6 rivals fail; digests twice (dump-row count hashed) [V MU7/MU8/MU]
- path tokens: `sim/expelhost.py` `evidence/b40_expelhost.txt:46` `evidence/b40_mutate.txt:13` `docs/named-archive-b40-b31-rows.md` `evidence/b40_expelhost.txt:7`

## B10 - ROTATED VERBATIM to `docs/named-archive-b60-b10-rows.md` (sha1 `2a66cbbe6e8765a71628b2e650640b4a51464000`, 2858 B): (s226, BUILD, base-founder/destroyer leg - R2's new-game leg) 18/18 — FULL rows moved VERBATIM to `docs/named-archive-b10-rows.md` (s304-cha. One line per archived claim:
- Ledger = M282 founder FUN_004e47d0(faction,x,y) + destroyer FUN_004e4e10 + golden-curve pairing (B3 engine pressed through the trace's 40 turns, 8 p
- FOUNDER: count<0x200 guard; 304-B record appended at start+count*0x130 (x u16+0, y u16+2, faction +4/+5); count+1. DESTROYER: count-1 with LAST-reco
- CURVE: n_bases 18->26 on all 40 snapshots; t23 -1 = real destruction. WRITE: only the bases-count prefix dword changes, tail byte-identical, re-pars
- RIVALS: no-leg keeps 18 (32 divergences); all-events-on-turn-0 diverges at t0. BOUNDED BY B21: delta-derived schedules are LOSSY about ops (7-op cur
- Command: `python3 -m sim.selftest --b10 programs/saves/m54b_clean.SAV` -> `PASS B10: 18/18 gates` (evidence/b10_basefound.txt); CLI exit 0; B8/B9 gr
- `0x5c9fc5` `ui_layout_three_parts(rect, obj)` (M)
- `0x5dd09c` `draw_rect_stateful(x, y, w, h, a, b)` (M)
- `0x598340` `file_open_and_dispatch(file)` — magic sniffing (H)
- `0x597a70` `load_map_or_scenario(file, mode, is_map)` (H)
- `0x596540` `read_decode_block(dest, nbytes, count=1, file)` (H)
- `0x596850` `load_save_state(file, mode)` (M)
- `0x64b9e0` compiler helper (security cookie / `_ftol2` class) (H)
- `0x4d3770` `unit_order_hold(unit_index, u16 mode)` — writes the order byte (H)
- `0x5ab240` `unit_remove_from_map(unit_index)` — unlink + sentinel (H)
- `0x584350` `unit_broadcast(idx)` — event `0x2101` (M)
- `0x5ab320` `unit_set_position(unit_index, x, y)` — **the move-exec primitive** (H)
- `0x5a58e0` `unit_move_stack(unit_index, x, y)` — move every unit stacked on this one's tile (H)
- `0x5a5a80` `unit_restack(unit_index)` — clear the tile to scratch (-3,-3), then move the stack back (H)
- `0x5a5cd0` `unit_park(unit_index, mode)` — push a unit off the map to scratch (M)
- `0x502c40` `unit_step(unit_index, dir, parity, …)` — one tile in one of 8 directions (H)
- `0x502cd0` `unit_move_to(unit_index, ?, dest_x, dest_y, …)` — the move executor (H)
- `0x4bf1e0` `unit_commit_move(unit_index, from_x, from_y, to_x, to_y)` — mover + effects + message (M)
- `0x585720` `unit_action_resolve(unit, param, mode)` — per-unit action executor (AI + end of turn) (M)
- `0x5abb40` `unit_array_compact()` — slides records down with `rep movsd` (H)
- path tokens: `docs/named-archive-founding-table.md`

## M389 - ROTATED VERBATIM to `docs/named-archive-b110-m389-rows.md` (sha1 `3b6b7e1fcd738cde00e3d7b966ecc806ec4709d2`, 1022 B): (s343-c2, 60/60) — 5 OPEN mask args = verbs. `scripts/m389_family_mask.py` -> **`PASS M389: 60/60`**.

- 4 reg masks resolve in-fn @0x4daea3 `ebx=4`, 0x4daf07 `2`, 0x4dafcf `edi=0x1000`, 0x4db035 `0x2000` [V MU1-3 MU15 MA1 MA5]
- 7 FUN_0x6051fa-keyed arms; ladder {1,2,4,8,0x10,0x1000,0x2000}; SET on eax!=0; fall-through jmp past CLEAR [V MU5 MU6 MU9 MU16 MU17 MA2 MA6]
- 5 lows: 0x551a20 ORs ebx<-[ebp+0x10]; 0x5518f0 NOTs+ANDs; big arms: 1 0x551cf0 call, flag picks OR/AND [V MU8 MU10 MU11 MU18 MU19 MA3]
- 0x4dad30 mask = edi=[ebp+8] (2nd push); 4 callers push {0x20,0x2000000,0x400,0x40000}; 0x400 pushed once (0x4db0aa) [V MU4 MU12 MU20]
- entry FUN_004db480 live; FUN_004dab90 0 call sites + 1 .rdata slot VA 0x677ff8 [V MU13 MA7]
- OPEN: guard noun + 3 out-of-arm applies [OPEN]
- path tokens: `evidence/m389_family_mask.txt:113` `evidence/m389_mutate.txt:31`

## M388 - ROTATED VERBATIM to `docs/named-archive-b110-m389-rows.md` (sha1 `90dd43494599a500740f9c5539eff631ff6348d4`, 1020 B): (s342-chain6, 39/39) — slot 0's agenda pair has NO writer; the SE commit writes the live grid only. **`PASS M388: 39/39`**.

- randomizer: seed 0x9280b8, stride 0x59c, `mov ebx,0x1`/`cmp ebx,0x8` -> 7 records 0x927b2c..0x929cd4; slot0 0x927590, pair 0x927b14/0x927b1c; block [V MU1-5 MU14]
- 4 censuses / 64,494 stores: 3 ctor, 2 at rec+0, 33 folded operands / 0 stores, 39 seeds none on the pair [V MU11-13 MU19]
- commit 0x4b2570: `[eax+ecx*4+0x94d658]` <- `[esi+edx*4+0xcf8]`, eax=f*0x20bc; 1 grid dword, 1 at +0x20, 0 in the block; handlers 0x4b5530/0x4b55d0 [V MU8-10 MU16 MU17]
- choice = rand%3+1 (1..3); 9 +0x58c loads: 5 0-tested, 3 name-pushed, 1 vs +0x590 => slot0 (0,0) = no agenda [V MU6 MU7]
- OPEN: slot 0's owner; 0x2ce0 is pushed to the save/load helpers (4x) [OPEN]
- path tokens: `evidence/m388_agenda_slot0.txt:164` `evidence/m388_mutate.txt:22`

## M393 - ROTATED VERBATIM to `docs/named-archive-b110-m389-rows.md` (sha1 `244b67009063782f24019f0a46416c56c7c7224a`, 1015 B): (31/31) — pair 2 (+0x588/+0x590) has NO producer; 2 of 3 reads dead under `pair2==(0,0)`. `PASS 31/31`.

- stride from two scorer sites (`0x522dd3..de`,`0x522e62..6d`) = 0x59c; anchors 927b14/18/1c/20; slot0 0x927590; 0x2ce0=8*stride [V MU15-16]
- 0 stores on cat2/choice2, 4 censuses (disp32 incl. RMW / per-function folded / string / seeds), 64,779 stores; ctrl = 6 first-pair stores [V MU1-3 MU12 MU19]
- block inside `.data` but past its file-backed end 0x6a9000 => loader-zero [V MU4]
- only byte writer = save/load mover FUN_00596540 (fread->[ebp+8]), args (file,1,0x2ce0,0x927590); 20 sites [V MU2 MU10-11]
- 8 refs, all mov/cmp, 0 stores; picker skip needs choice 0 but `and ecx,3` zero-skips; scorer needs a NONZERO cell == 0; mirror `A.pair1==(0,0)` FIRES [V MU5-9 MU13-14 MU17-18]
- path tokens: `evidence/m393_pair2.txt:106` `evidence/m393_mutate.txt:22`

## Not yet named (candidates, ranked by `COVERAGE.md`)
- `0x5f6de9` — 305 callers, 550 B, 118 insns, no string literals
- `0x483470` — 292 callers, 556 B, 141 insns, no string literals
- `0x584010` — 249 callers, 108 B. **Known from M8**: the solo netcode "send" path that never fired in solo turns.
- `0x5a6330` — 224 callers, 1,596 B, 442 insns (big; likely a container/allocator helper)

## Method - ROTATED VERBATIM to `docs/named-archive-b98-method-rows.md` (sha1 `80d4ab77c6df5a72f927666aa7f8cefd7f1f881b`, 2884 B): that worked (steps kept; the s32-s60 row pile rotated VERBATIM to `docs/named-archive-method-b10-era.md`).
- path tokens: `scripts/m329_named_rotate.py` `scripts/m329_named_rotate2.py` `scripts/coverage.py` `scripts/fn.py` `docs/named-archive-m32-m84e.md`

## (ARCHIVE) M89-M221: moved VERBATIM to `docs/named-archive-m89-m221.md` (s251 hygiene split - 619 lines, 55 headings; grep there for per-id semantics of M89-M221 incl. UNMERGED M101/M103/M109; git history is the trail)
## (ARCHIVE) M227-M245 + B1-B2: moved VERBATIM to `docs/named-archive-m227-m245.md` (s254 hygiene split - 133 lines, 10 headings; grep there for per-id semantics; git history is the trail)
## M246 — VERBATIM at `docs/named-archive-m362-rows.md` (sha1 `5fc00420de391631`, 757 B)
## M247 - ROTATED VERBATIM to `docs/named-archive-b47b-m247-rows.md` (sha1 `0e4644cf6848346164acce31a3e2ccd97ae5af4d`, 739 B): (s197) — the region map's row stride is `Rw>>1`, not `(Rw+1)/2` — rows in the same archived region; this stub governs.. One line per archived claim:

## M248/M249 - ROTATED VERBATIM to `docs/named-archive-b60-m248-m249-rows.md` (sha1 `32e21eed70ce96c37b1ff338d4263b1b45f25aa8`, 1256 B): (s198, PASS 5/5) — the region map's bytes are a per-region copy of terrain record +3, the map's REGION LABEL — rows in the same archived reg. One line per archived claim:
- region byte = record +3 of the FIRST land tile of a centre-first 9-diamond sample at (x*5+dx, y*5+dy), 0 if no land; x wraps mod DAT_0092a378, y bou
- stored == recomputed byte for byte: 19 files, 1809 cells, 0 mismatches, 38 wrapped samples | G2, `evidence/m248_region_values.txt` | V
- exactly 1 reader fn (`FUN_00556690`), 1 writer fn (`FUN_0058ce00`); 17 other refs = alloc/free/file-io/null-guard/clear | G3 | V
- record +3's ONLY writer is `FUN_00582d00`; 4 call sites, all map generation | G4 (18 record-array stores, 1 covers byte 3) | V
- +3 plane identical across 17 saves, turns 50,51,52,53,60 | G4 | V
- +3 < 0x40 on every land tile, >= 0x41 on every water tile, 0x40 unused (19 files); index into DAT_0094eda8 (stride 0x20bc), split at 0x40 | G5 | V (
- instrument `scripts/m248_region_values_census.py` -> `evidence/m248_region_values.txt` | rc=0 | H

## B3 (s199, BUILD 6/6) - ROTATED VERBATIM to `docs/named-archive-b3-b4-rows.md` (sha1 `8c9ab788c9fc5aba551e0e274b44f53bc9fd9ddd`): `sim/turn.py` replays M30's turn trace. One line per claim, same gates and `path:line`:
- parity rule = ORDERED SUBSEQUENCE (the trace is a 0.2 s change-set sample): matched 67/67, 220 emitted, 154 collapsed, 11/cycle - G1/G2 V (`evidence/b3_turn_replay.txt:2`)
- the engine walks the 8 faction slots ASCENDING; our slot 3 is the only slot where tf==0 is ever seen (21 rows, all cur==3; own==3 in 67/67) - G1/G2 V (`evidence/b3_turn_replay.txt:1-2`)
- the YEAR fires on the 7->0 edge while `cur` is still 7 (witness row 22 = t 88.631, cur 7, tf 2, year 2221); the other 7 edges score 22,22,10,0,0,0,6 /66 - G3 V (`evidence/b3_turn_replay.txt:3`)
- `tf` clears ONE STEP AFTER `cur_player`=3 (merged: 5/66); the 4 (3,2) rows are 5,14,23,40 - G4 V (`evidence/b3_turn_replay.txt:4`)
- 48 of 322,560 order x year-edge models reproduce the trace = 6 cyclic orders x 8 rotations; only {4,5,6}'s internal order is free - G5 V (`evidence/b3_turn_replay.txt:5`)
- 20 presses = 20 year bumps = 20 tf clears, 2213->2233, final (3,0,2233) == last row - G6 V (`evidence/b3_turn_replay.txt:6`)
- OPEN: the press transition (3,0)->(3,2) is unobservable (no_press variant still 66/66); `nb` (0x985AF4, 51->58) unmodelled - OPEN (cursor)
- instrument: `python3 -m sim.selftest --replay evidence/m30_turn_trace.jsonl` -> `PASS B3: 6/6 gates`, rc=0, 22.3 s, one invocation - V
## M250-M254 — VERBATIM at `docs/named-archive-m362-rows.md` (sha1 `a9fc5ea5dbca1673`, 591 B)
## M255-M258 (s201-s202, PASS 8/8) - ROTATED VERBATIM to `docs/named-archive-m255-m258.md`
Hygiene rotation at s307 (M329 headroom): 36 lines, 6,734 B, sha1 `9111d3b24758`, asserted byte-exact by `scripts/m329_named_rotate.py`; the archive holds the full rows, git history is the trail. One line per claim, gates and cites unchanged:

| claim | evidence | conf |
|---|---|---|
| `FUN_005b2970` has exactly 4 call sites, one per caller: `0x4e1151`, `0x4e122b`, `0x57d2a0`, `0x57f1ec` | G6, `evidence/m253_region_categories.txt:6` | V |
| the 4 callers' gates: `57c550`'s skipped by `je`/`jne 0x57d2a5` on `ds:0x9264d8` (written only `0x57e495`=1, `0x57e900`=0) + `bl & 2`; `57ecf0`'s ungated and preceded by 6 stores to the world-dim globals `ds:0x92ad??`; `4e10c0` ORs `0x80` into `ds:0x985ae8`, `4e11b0` ANDs `0x7f` | G6, `:6` | V |
| modes from literals: `57ecf0` = {FACTIONS, WORLDSIZE, SCENARIO, INTRO} + 2x alpha-section opener `FUN_005ea431`; `57c550` = {RULES, USERULES, RELOADFAC, DIFFICULTY, CUSTOMNAMES, FACTION}, 0 openers; caller sets `512b40`/`516b80` (pair), `57e890`/`57f740` (`57c550`), `522850`/`57f740` (`57ecf0`) | G7, `:7` | V |
| **exactly ONE caller satisfies ungated + world-dim stores + alpha reads + scenario literals: `FUN_0057ecf0` = NEW GAME**; `57c550` = scenario/MAP-FILE load; `4e10c0`/`4e11b0` = menu/editor REGENERATE pair (accept vs retry-vote) | G8, `:8` | V (discriminators), INFERRED (naming) |
| M256: the worth test deciding 7 vs 8 is `cmp edx,ecx`@`0x5584b4` (`jle`->0) + leg2 `cmp eax,ecx`@`0x5584d8`, legs ANDed, `or eax,ecx`@`0x5584eb` with the 4-bit reason word, `sete dl`@`0x55850e` | G1-G2, `evidence/m256_worth_operands.txt:5-6` | V |
| M256: LHS = `2 * ((DWORD[block+0x94d810] - DWORD[block+0x94d818] + [ebp-0x60]) * [ebp-0x3c])` (loads `0x55848f`/`0x558495`/`0x55849b`, `imul` `0x5584a2`, `shl 1` `0x5584a8`); `[ebp-0x3c]` = BYTE[block+region+0x94e5a8] | G3/G5, `:7,9` | V |
| M256: `[ebp-0x60]`'s live def at the test is `0x558424` = 3 + (ds:0x985afc > 75) + `FUN_00531090(ds:0x985b30,0)` + (BYTE[block+region+0x94eca8] < 4 ? 1 : 0) + the fold count; reason word = bit3 of WORD[0x94e7a8+row] \| mult>=0x14 \| WORD[0x94eaa8+row]-WORD[0x94eba8+row]<4 \| (mult!=0 and 0x94eca8 byte<2) | G3/G4, `:7-8` | V (chain), OPEN (why the fold sum is overwritten) |
| M257: RHS = WORD[0x94eaa8 + 2*region] (`0x5584aa`) + WORD[0x94eaa8 + esi] (`0x558452`), summed `0x5584b2` after `xor ecx,ecx` `0x5584a0`; region loop `[ebp-0x10]` 1..127 (`inc/cmp 0x80/jl` `0x558b1b`-`0x558b25`); 0x94eaa8 refs image-wide = 4 | G4-G5, `:8-9` | V |
| M257: `esi = [ebp-0x18]` = the row slot - **superseded by M273-M276**: the fold is `2*region + 8380*arg` (not 188), the live region count is 91 < the 94-slot row, and the scaled reads of regions 94..127 land INSIDE the sibling verdict array at `0x94eba8` (gap 256) | `evidence/m273w3.gdblog`, `scripts/m273_rowstride_watch.py --replay` 7/7, M274 G2/G6 | CLOSED (was OPEN) |
| M258: `0x94e4a8, 0x94e5a8, 0x94e628, 0x94e6a8, 0x94e7a8, 0x94e8a8, 0x94e9a8, 0x94eaa8, 0x94eba8, 0x94eca8, 0x94ed28, 0x94eda8` (end `0x94ee28`) = 12 per-region arrays, every gap 0x80 (byte) or 0x100 (word), ZERO dword accesses, 128 entries each | G8, `:11` | V |
| M258: **RETRACTION of the s201 row** "0x94e7a8 flag bytes" - it is a per-region WORD array (whole-word ops `0x5577e9`/`0x5577f8`/`0x5580d6`/`0x5580ed`, 28 refs to the +1 high byte), gap 0x100 | G8, `:11` | V |
| M258: the 8-slot fold (`0x558075`-`0x5583ac`) walks WORD[0x950764 + 2*region] and BYTE[0x950664 + region] stepped by the faction stride `0x20bc`, doubling the pair per set bit of BYTE[block+0x94d44c]; accumulators `[ebp-0x60]`/`[ebp-0x6c]`, count `[ebp-0x68]` | G6, `:10` | V |
| M258: the fold's second row is 0x200 below (`mov bx,[eax-0x200]` `0x558082` = `0x950564 + 2*region`); `0x950564` is its own table base (`lea esi,[esi*2+0x950564]` `0x4f7a0a`); both tables lie past the 3,067,904-B file image (ends VA `0x6ed000`) | G7, `:11` | V (pcs), OPEN (extents) |

## B4 (s203, BUILD 9/9) - ROTATED VERBATIM to `docs/named-archive-b3-b4-rows.md` (sha1 `7c9671f6a1f82f54fe8a8c962c05c01d9ba73dcf`): `sim/base.py` + `sim/economy.py`, the round economy. One line per claim, same gates and `path:line`:
- base record: owner byte +4, pop +6, growth +7, name +19 (NUL, 32 B), storage +0x40, queue id +0x50, facility bitmap +0x8c, totals +0xc4/+0xd4/+0xe4/+0xf4, GROSS bucket +0xfc, others +0x100/+0x104/+0x108 - G4 13/13 V (`evidence/b4_economy.txt:20`)
- the name field is 32 B not 20 (names to 22 chars; `scripts/m46_econ.py:106` truncates); 0/311 records lack a NUL in 32 B - G5 V (`evidence/b4_economy.txt:21`)
- faction round: gross = sum base+0xfc; upkeep = sum per-facility alpha `#FACILITIES` col 3 at (id-1), 0 if disabled; net = gross - upkeep; energy' = max(0, energy+net-ledger) - G6 reproduces the HUD (2,2,0) both rounds, 19->19 V (`evidence/b4_economy.txt:22`)
- the aggregator also writes per-base upkeep 0x744f2c (75) and 39-wide item counts 0x745738; reproduced exactly - G7 V (`evidence/b4_economy.txt:23`)
- item upkeep for ids 1/3/6/7/8 = 0,0,1,1,1; sum 3 raw, 2 with item 8 disabled = recorded 0x744f28 - G8 V (`evidence/b4_economy.txt:24`)
- the model is the only one of four matching the recorded triple (no disabled list 2,3,-1; gross from +0x100 0,2,-2; alpha without the +1) - G9 V (`evidence/b4_economy.txt:25`)
- idle PRE-FOUNDING faction nets 0: 0 bases, energy 15 flat on 12/12 rounds; HUD reads 0/turn on all 3 legible rounds - G1-G3 V (`evidence/b4_economy.txt:17-19`)
- ANSWERED by B29: M46's live table is alpha-INDEX numbering (rec i = alpha row i-1), order IS alpha's for ids 1..38 - B29 G3 38/38 V (`evidence/b29_item_table.txt:78`); still OPEN: bitmap width past +0x8f; gifts and spending-ledger terms - OPEN
- instrument: `python3 -m sim.selftest --replay evidence/m44d_idle.json` -> `PASS B4: 9/9 gates`, rc=0, 1.3 s (invocation 1 failed 8/9 on the name width - that was the finding) - V
## M259-M261 - ROTATED VERBATIM to `docs/named-archive-s349-b66-rows.md` (sha1 `bdbece2c57b7ad52e7e6c93c482a117b07cd69ac`, 2541 B): (s204, PASS 14/14) — the per-faction mask band, the static map views, the 0x679f98 class — FULL rows VERBATIM at `docs/named-archive-m333-ro. One line per archived claim:
- path tokens: `scripts/m333_named_rotate.py` `evidence/m259_m261_census.txt` `evidence/m259_m261_census.txt:16-17` `evidence/m259_m261_census.txt:21` `evidence/m259_m261_census.txt:20-21` `evidence/m262_m264_census.txt:24`

## M262-M266 - ROTATED VERBATIM to `docs/named-archive-b69-m262-m266-rows.md` (sha1 `8355daee8c22522c2980df1f809e4dcb528d4988`, 3789 B): (s205-s206, PASS 11/11 + 12/12) — EVERY address and gate body VERBATIM at `docs/named-archive-m332-rows.md` (s311-chain1. One line per archived claim:
- path tokens: `scripts/m332_named_rotate.py` `evidence/m262_m264_census.txt:24` `evidence/m265_m266_census.txt:13`

## B5 - ROTATED VERBATIM to `docs/named-archive-b60-b5-b6-rows.md` (sha1 `47afad30358f49e2f318dbc21476f98dbe96fd3d`, 1497 B): (s207, BUILD track, PASS 9/9) — `sim/units.py`: the arrow-key step and its movement-point economy, executable. One line per archived claim:
- path tokens: `evidence/m27_solowrap.log` `evidence/m27_solowrap2.log` `evidence/b5_replay_m27.txt` `evidence/m248_region_values.txt:3` `sim/map.py`

## M267-M271 -- ROTATED VERBATIM by `scripts/m384_named_rotate.py` to `docs/named-archive-m384-m267-rows.md` (sha1 `2ddf6942c6cc`); the block was the settled M267-M271 vtable/ctor round, full rows already at `docs/named-archive-m332-rows.md`.

## M272 (STUB - block VERBATIM: `docs/named-archive-m357-rows.md`, sha1 `aa685936e83c6e4f`)
| fact / evidence / status | archive:6 | archived |
| LOAD window (ROUND sentinel -39 -> 50 read back, counts == m104 image) | archive:7 | archived |
| the .SAV opener `FUN_00597ee0` fires INSIDE the load (event prints round=-39, the live sentinel | archive:8 | archived |
| entry bps at 0x597ee0 / 0x596850 never fire although the chain runs | archive:9 | archived |
| boot window control | archive:10 | archived |
| new-game generation and save-load are DISJOINT paths | archive:11 | archived |
## B6 - ROTATED VERBATIM to `docs/named-archive-b60-b5-b6-rows.md` (sha1 `2342035e44a122b233aa9c2eb94800fd14bc6c2f`, 1121 B): (s212, PASS 6/6) - `sim/headless.py`: the headless run; R1 DONE. One line per archived claim:
- fact [status]
- `python3 -m sim.headless --sav programs/saves/m54b_clean.SAV --map programs/maps/planet.MP --turns 10 --dump sim_state.json` exits [V (runnable)]
- year 2150 -> 2160 = exactly +1/press per the B3 engine (year_after = order[-1] = 7); ends (cur,tf) = (3,0) = the human phase [V (parity vs B3']
- the dump is DETERMINISTIC: two runs -> identical bytes, sha256 2efbc782e2075a26... , 8,455 B [V]
- economy runs for the 7 base-owning factions every round with the B4 floor (energy >= 0); initial faction energy = 0 is ASSUMED (no [ASSUMED (declare]
- units re-charge 6 MP per round (0x51f730 REFRESH, M37) and never move - R1 has no AI; declared in `assumed` [ASSUMED (declare]
- path tokens: `evidence/b6_headless.txt:1-5` `evidence/b6_headless.txt:6-12`

## M273 (STUB - block VERBATIM: `docs/named-archive-m357-rows.md`, sha1 `22154fba5a8d33fe`)
| fact / evidence / status | archive:7 | archived |
| live region count DAT_0092ada4 = 91, stable pre AND post the window, == save-derived ((64+4)/5+1)/2×13 = 91 | archive:8 | archived |
| 188 = 2×94 slots is a FIXED capacity | archive:9 | archived |
| scaled-indexing identity | archive:10 | archived |
| the UNSCALED row register is a per-faction TABLE CURSOR (LIVE) | archive:11 | archived |
| the full region loop was NOT exercised in the window | archive:12 | archived |
| acceptance is OFFLINE over the recorded window | archive:13 | archived |
## M274 - ROTATED VERBATIM to `docs/named-archive-b77-m274-rows.md` (sha1 `d3e898d77ea34f44fc50b20c0f537752b7ab84b1`, 2199 B): (s214, PASS 6/6) - the region loop is NEVER clamped to the 94-slot row; the spill lands in the sibling verdict array. One line per archived claim:
- fact [status]
- the region loop has exactly ONE bound: `cmp ecx,0x80` at 0x558b1c (constant 128); ZERO capacity clamps (94/93/91) in [V (bytes)]
- **M277 RETRACTS (s218)** the SCALED reads of regions 94..127 land inside the SIBLING verdict array at 0x94eba8 - the [SUPERSEDED b]
- the row slot [ebp-0x18] read by the UNSCALED site has **15 stores** in the body (the fold 0x558038 among them) - [V (bytes), O]
- a region whose verdict byte is nonzero gets `mov BYTE [ebx+rcx+0x94eda8],0x8` (0x557fdf) then `jmp 0x558b18` (0x557fe7) [V (bytes)]
- the verdict array 0x94eda8 has exactly 5 store sites: 0x557fdf=0x8 (skip), 0x558516=dl (7-or-8), 0x558549=0x0, [V (bytes)]
- the fold, RE-DERIVED from bytes: `add eax,edi; lea eax,[edi+eax*2]; shl 4; sub eax,edi; lea esi,[ecx+eax*2]; shl esi,1` [SUPERSEDED b]
- method law (s214): an objdump `--start-address` that lands INSIDE an instruction silently misaligns the whole window [V (instrumen]
- path tokens: `scripts/m274_rowcap_census.py` `evidence/m274_census.txt`

## M275 - ROTATED VERBATIM to `docs/named-archive-b84-rows.md` (sha1 `d85d238f68ba51c1c86767bd947d879fb28e4c7f`, 1868 B): (s215, PASS 8/8) - the row slot's only reaching def at the read site IS the fold - and the live cursor CONTRADICTS the fold's arithmetic. One line per archived claim:
- fact [status]
- CFG of FUN_00556690 (4,235 insns) is sound: ZERO indirect jumps - reaching-defs is decidable statically [V (bytes)]
- the slot [ebp-0x18]: 15 direct defs, 19 loads; at the read-site feeder load 0x55844b the **reaching-def set = {0x558038}** (the fo [V (bytes)]
- the fold's multiplier: `mov eax,edi; shl 6; add eax,edi` = 65{m}edi; `lea eax,[edi+eax*2]` = 131{m}edi; `shl 4; sub eax,edi` = **2 [SUPERSEDED by M2]
- ~~THE FINDING~~ -> **M276 CORRECTION (s217): no contradiction.** The corrected form `slot = 2{m}region + 8380{m}arg` fits M273's r [V (bytes + live ]
- alias census: 14 dword stores through a block base [reg+0x94dXXX] exist in the body; ZERO at the slot's absolute faces (0x94d6e8 / [V (bytes)]
- resolution pick (queued): hw-watchpoint the FRAME SLOT while the auto-manager runs [**CLOSED UNRUNNE]
- path tokens: `scripts/m275_rowslot_defuse.py` `evidence/m275_defuse.txt` `scripts/m276_fold_stride.py` `evidence/m273w3.gdblog`

## B7 - ROTATED VERBATIM to `docs/named-archive-b75-b7-rows.md` (sha1 `4a2beb386a0331e5f54f445d2cbf86c5bd8ed225`, 2206 B): (s216, PASS 6/6) - `sim/movesim.py`: the move slice - save-loaded units walk the recorded M27 gesture. One line per archived claim:
- fact [status]
- `python3 -m sim.movesim --sav programs/saves/m54b_clean.SAV --map programs/maps/planet.MP --turns 5 --dump [V (runnable)]
- 67 units built from the .SAV's own record array; 5 rounds x 3 east-presses each: **670 accepted / 335 refused** - every [V (parity vs]
- every accepted press moved by the trace's ring delta (+2,0), x wrapped by the **map file's** width (80) — MODULUS [V (delta/bud]
- year 2150 -> 2155 == +1/press (B3), ends (cur,tf)=(3,0); economy identical to B6's per-faction round [V]
- deterministic: two runs -> byte-identical 67,790-B dump, sha256 3b62847494b252ad... [V]
- declared ASSUMED in the dump `smac-sim-move/1`: positions come from the save (load-restore not modeled - M106 kernel [ASSUMED (dec]
- path tokens: `evidence/b7_moveslice.txt:1-6` `evidence/b7_moveslice.txt:3-4` `evidence/b7_moveslice.txt:3` `evidence/b25_selftest.txt:38` `evidence/b7_moveslice.txt:1-2,5` `evidence/b7_moveslice.txt:5`

## M277 — VERBATIM at `docs/named-archive-m362-rows.md` (sha1 `6aa8eebae1f0d955`, 513 B)
## M278 - ROTATED VERBATIM to `docs/named-archive-b51-m278-m280-rows.md` (sha1 `d6952e20ceae47d7bc413292546056df465d9594`, 1961 B): (s219, PASS 7/7) - block 0 is the player-index-0 real row AND the unowned fallback; no neutral/player slot. One line per archived claim:
- fact [status]
- writer1 block index (inc 0x51df61, FUN_0051dcb0): ebx = BYTE[0x95da14+304*i], i returned by FUN_004e37f0 (base-table [V (bytes)]
- no qualifying base -> ebx=-1 and the clamp `xor ebx,ebx` (0x51df24) lands it in BLOCK 0 immediately before the fold; [V (bytes)]
- writer2 block index (add -10 0x564ab1, FUN_0055f650 AI hub): esi=[ebp-0xc] with ONE store (0x55f71d) = [V (bytes)]
- domain: the zero-init sweep 0x94eca8->0x95f288 steps 0x20bc exactly 8 times and the per-block min/max loop walks esi [V (bytes), V]
- path tokens: `scripts/m278_block0_semantics.py` `evidence/m278_block0.txt`

## M279 - ROTATED VERBATIM to `docs/named-archive-b51-m278-m280-rows.md` (sha1 `bb3e4b1df4dbf6c822469e3fe05e5a590fa09786`, 2207 B): (s221, PASS 7/7) - the row-family layout: e8a8 is the same fold row as eaa8, byte arrays index block*8380+region, e9a8 i. One line per archived claim:
- fact [status]
- e8a8's ONLY writer 0x51df3d (FUN_0051dcb0) is reached through the SAME fold chain as the eaa8 store: eax = 8380*b + 2*s [V (bytes)]
- the three writer1 stores are a NESTED counter family: e8a8 UNCONDITIONAL (every walked tile), eaa8 behind [V (bytes)]
- e8a8's ONLY reader 0x45c088 (FUN_0045a920): `imul eax,eax,0x20bc` then WORD read at [eax+ecx*2+0x94e8a8] = [V (bytes)]
- the FUN_00556690 ENTRY fold (0x556699-0x5566bc) evaluates to edx = 8380*arg stored at [ebp-0xc]; the BYTE arrays [V (bytes)]
- image-wide census: 13 bases 0x94e4a8..0x94ee28, gaps all in {0x100 (WORD cell), 0x80 (BYTE cell)}; 7 pure-WORD [V (bytes)]
- e9a8: 2 sites, ZERO writers, both readers; readers DO ride the block fold - 0x568038 chain WITH seeds (edi=[ebp-0xc] [V (bytes)]
- path tokens: `scripts/m279_row_family_layout.py` `evidence/m279_row_family.txt`

## M281 - ROTATED VERBATIM to `docs/named-archive-b62-b57-rows.md` (sha1 `487185e86fc5c7d085ca72f80839bf635260371d`, 1354 B): (s224, PASS 7/7) - NO region id >=128 exists: the generator bands cap ids at 0x7f, so the 0x80 loops cover the whole id. One line per archived claim:
- path tokens: `scripts/m281_region_id_cap.py` `evidence/m281_region_id_cap.txt`

## M280 - ROTATED VERBATIM to `docs/named-archive-b51-m278-m280-rows.md` (sha1 `d224b3fed322d130a7b0ab5e37d6b8186c76876a`, 1968 B): (s222, PASS 7/7) - the e9a8 readers ride the block fold; M279 G6's "(30,64,0)" was a mid-chain window artifact. One line per archived claim:
- fact [status]
- e9a8 read-only stands: exactly 2 sites (0x568038, 0x5a9fd5), both READS, zero writer stores image-wide [V (bytes)]
- reader 0x568038 (FUN_0055f650, AI hub) full chain WITH seeds: [ebp-0xc] = OWNER byte (sole writer 0x55f71d, [V (bytes)]
- reader 0x5a9fd5 (FUN_005a90a0) same: edi = [ebp+0xc] (arg), edx = region loop counter (mov edx,1 @0x5a9f85; inc [V (bytes)]
- artifact proof: M279's window [0x56802b,0x568035) with FREE atoms gives edx=(30,64,0); substituting the excluded seed [V (bytes)]
- provenance: OWNER-keyed read (reader1 block index = acting unit's owner row; the M278 writers target the same owner [V (bytes)]
- path tokens: `scripts/m280_e9a8_fold.py`

## M276 - ROTATED VERBATIM to `docs/named-archive-s346-rows.md` (sha1 `b72068e81bd8f6e09f412de249da4e972306b8b0`, 2323 B): (s217, PASS 8/8) - the fold's coefficient IS the faction stride: row slot = 2·region + 8380·arg. One line per archived claim:
- fact [status]
- the fold chain 0x557ffd-0x558038 in FUN_00556690 evaluated SYMBOLICALLY (registers carry linear forms over the two atoms; the 20-i [V (bytes)]
- the atoms: edi's last writer before the chain = 0x557fbb `mov edi,[ebp+0x8]` (the FUNCTION ARGUMENT); ecx's = 0x557fac `mov ecx,[e [V (bytes)]
- 8380 = 2095 dwords x 4 = the per-faction block stride `docs/field-atlas-faction.md` already records, so the auto-manager indexes t [V]
- LIVE FIT 7/7 over M273's recorded log, no box time: every slot value == 2*s10 + 8380·cp with cp == `cur_player`; successive deltas [V (live log, off]
- DISCRIMINATOR: the rival published coefficients fit **0/7** each (130 = M275 G6, 188 = M274 G6) - the fit above is not a shape eve [V]
- ROOT CAUSE + instrument fix: `m275_rowslot_defuse.py` G6 asserted `2*(64+1)==130`, a hand-written expression at the chain's midpoi [V (instrument)]
- NEW LEAD from the same window: the SCALED site 0x5584aa indexes 0x94eaa8 by `edi*2` with **no** faction term while the UNSCALED 0x [OPEN (observed)]
- METHOD LAW -> skill `references/instrument-laws.md`: EVALUATE a multiplier chain, never slice it [V (method)]
- path tokens: `scripts/m276_fold_stride.py` `evidence/m276_fold.txt` `evidence/m273w3.gdblog` `scripts/m275_rowslot_defuse.py`

## B8 - ROTATED VERBATIM to `docs/named-archive-b71-b8-b9-rows.md` (sha1 `0b161f54a0dd90bcb59916030fc3b16e01a4fc04`, 1377 B): (s220, PASS 10/10) - `sim/savewriter.py`: the save-WRITE leg - a .SAV recomposed from the state model. One line per archived claim:
- path tokens: `scripts/decode_save.py` `evidence/b8_savewrite.txt`

## B9 - ROTATED VERBATIM to `docs/named-archive-b71-b8-b9-rows.md` (sha1 `e4bfe53906c307336e873c6c8171e5ee3ff3a1e6`, 1148 B): (s223, BUILD, golden-trace pairing - R3's first piece) 7/7. One line per archived claim:
- path tokens: `evidence/trace_m54b40b_20261024_212833.jsonl` `sim/parity.py` `evidence/b9_golden_parity.txt`

## M282 - ROTATED VERBATIM to `docs/named-archive-b62-b57-rows.md` (sha1 `c366f6084af0be744bc8a716a2503afda4db6455`, 1599 B): (s225, 7/7 static) - AI bases are founded by the SAME function as the player's; FUN_004e47d0 is the only live base-array. One line per archived claim:
- path tokens: `scripts/m282_base_founder.py` `evidence/m282_base_founder.txt`

## M283 (s227, PASS 17/17) - decode_save --sections walks 64x64 saves; the coarse-region-map length is dims-derived, not a hardcoded 80x80 128 — FULL rows VERBATIM at `docs/named-archive-m380-m283-rows.md` (sha1 `884865b302388a067d768cdb8959d5d7ca439907`, 1106 B); this stub governs.
## M284 - ROTATED VERBATIM to `docs/named-archive-b93-m284-rows.md` (sha1 `88f9b451cba84c061428b247543286b4337ecb9b`, 1244 B): . One line per archived claim:
- path tokens: `scripts/m284_dialog_dispatch.py` `evidence/m284_dialog_dispatch.txt`

## M285 - ROTATED VERBATIM to `docs/named-archive-b45-m285-rows.md` (sha1 `139a3e4207847bd2c458b9b6fea05cf7c137402f`, 1740 B): M285 = the MEASURED-NEGATIVE production-chooser identity w/ falsifier (s229, static 5/5). One line per archived claim:
- tokens: `evidence/m285_chooser_dispatch.txt` `scripts/m285_chooser_dispatch.py`

## B11 - ROTATED VERBATIM to `docs/named-archive-b62-b57-rows.md` (sha1 `fa9434eb13cc232a8630a3d27614c01e1a92562f`, 1788 B): (s230, BUILD, production-queue mechanics leg - R2's "build" slice) 13/13. One line per archived claim:
- path tokens: `sim/queue.py:` `evidence/b11_queue_mechanics.txt`

## M286 — VERBATIM at `docs/named-archive-m376-rows.md` (sha1 `25eb67cd987ee7825bf1f90568f4b056ebae42c9`, 1465 B); this stub governs: the REALLYQUIT message dialog is family 0x67164c but does NOT dispatch +0x4c on clicks (static 5/5); the LIVE half is INSTRUMENT-INVALID per M293

## M287 — VERBATIM at `docs/named-archive-m376-rows2.md` (sha1 `723e6eebf7c77ff80793a5cb69a29e7bfa2014e0`, 1853 B); this stub governs: the in-game MENU pane is NOT the dialog family (four click paths, zero +0x4c dispatch, static 5/5); the LIVE half is INSTRUMENT-INVALID per M293

## M288 - ROTATED VERBATIM to `docs/named-archive-b58-m288-rows.md` (sha1 `b76bc2a6d56a6a0f27b2f32c2b477292a8220152`, 1646 B): (s233, static 5/5, merged PR pending submit) - +0x4c CLOSED (s240: stands on STATIC evidence alone - the four live click-path legs M284-M287. One line per archived claim:
- FUN_005f6aa3 (the family +0x4c slot target = dialog row-click dispatcher
- CREATE-time: 466 family-vptr install sites in 72 owner functions; instal
- Return-key: WM_KEYDOWN(0x100) -> FUN_005d1576 -> vtable +0x12c (all 5
- Key-chain slots dispatch +0x12c/+0x60; the row callback lives INLINE in 

## B12 - ROTATED VERBATIM to `docs/named-archive-b85-b12-rows.md` (sha1 `8808165d587454270a965fc36af13115cc21a227`, 915 B): COMPLETION CREATE LEG (s234, BUILD, 12/12, MERGED #240): `sim/production.py` - the. One line per archived claim:

## M290 - ROTATED VERBATIM to `docs/named-archive-s347-b52-rows.md` (sha1 `b6b1f45c906ba259e138aeea5a4e24f8660dac5f`, 1802 B): (s236, ANALYSE 9/9, MERGED #242) - the hub's founding DECISION: own-tile-gated dispatch, founder args = pod record coords. One line per archived claim:
- path tokens: `scripts/m290_hub_decision.py:160` `evidence/m290_hub_decision.txt:33` `scripts/m290_hub_decision.py` `evidence/m290_hub_decision.txt`

## M289 - ROTATED VERBATIM to `docs/named-archive-b87-m289-rows.md` (sha1 `14aeed7c100a13638c7b4e23ce719d364cccc940`, 1727 B): (s235, LIVE 7/7, PASS 6/6, MERGED #241) - the recorded AI founds through the AI HUB: FUN_0055f650 -> FUN_004cca50 -> founder FUN_004e47d0; the 0x4408. One line per archived claim:
- path tokens: `evidence/trace_m289_20261110_071759.jsonl` `scripts/m289_founder_vector.py` `scripts/m289_accept.py`

## B13 - ROTATED VERBATIM to `docs/named-archive-b80-b13-rows.md` (sha1 `ac374ae4ed75142423cb1765682d893d55691983`, 1463 B): (s237, BUILD 12/12) - the pod-driven founding-dispatch leg: sim/hubfound.py turns the M290 law executable. One line per archived claim:
- path tokens: `sim/hubfound.py:94` `scripts/m290_hub_decision.py` `evidence/m289_gdb_raw.log` `evidence/b13_hubfound.txt`

## M291 - ROTATED VERBATIM to `docs/named-archive-s349-b68-rows.md` (sha1 `c167e5827d019cdc6ded5e115c87ea39b8ba44ef`, 975 B): - the hub founding SCAN law (s238, 10/10, no box). One line per archived claim:

## M292 - ROTATED VERBATIM to `docs/named-archive-s349-b66-rows.md` (sha1 `8f14a3a1f8f984fc5dee30a72c409bf1527a6f63`, 1320 B): (s239, 5/5, BOX) - the POD MOVEMENT law. One line per archived claim:
- path tokens: `scripts/m292_pod_movement.py.`

## M293 (STUB - block VERBATIM: `docs/named-archive-m355-rows.md`, sha1 `e548f949cfd953c8`)
| D1 hub dispatch (the M290/B13 correction above | archive:1 | archived |
| D1b read-only /proc probe (pid 4087359, TracerPid 0) | archive:2 | archived |
| D2 sim/hubfound.py:94 legs (distant/msg/found) | archive:3 | archived |
| D3 guards >=0x1000000 -> >=0x400000 in m284_dialog_dispatch.py:246, | archive:4 | archived |
| D4 sim/selftest.py:177 (run_save) | archive:5 | archived |
| Cites per AGENTS.md:50 (path:line) added to every claim touched here. | archive:6 | archived |
## B14 - ROTATED VERBATIM to `docs/named-archive-p29-rows.md` (sha1 `1acc4487aae45cd83457749369f5c58e74b6845f`, 1529 B): (s241, BUILD 10/10) - the hub scan + walk dispatch EXECUTABLE. One line per archived claim:
- path tokens: `sim/podscan.py` `evidence/b14_ring_table.txt,` `scripts/b14_ring_dump.py` `evidence/b14_podscan.txt:23`

## CHAIN-BUILDS - ROTATED VERBATIM to `docs/named-archive-b108-chainbuilds-rows.md` (sha1 `502d6ada239daf91af78c5f62a729f448ee63772`, 2379 B): (s242 overflow from NEXT_PROMPT.md - grep only; NEXT_PROMPT cites this section). One line per archived claim:
- path tokens: `evidence/b8_savewrite.txt` `evidence/b9_golden_parity.txt` `evidence/b10_basefound.txt` `evidence/b11_queue_mechanics.txt` `evidence/b12_production.txt` `evidence/b13_hubfound.txt` `evidence/b14_podscan.txt:23` `sim/podscan.py` `evidence/b14_ring_table.txt` `evidence/b26_selftest.txt:53` `scripts/b26_mutate.py` `evidence/b26_mutate.txt:24` `evidence/b26_mutate_selftest.txt:14` `evidence/b26_mutate.txt:25-30`

## CHAIN-PICKS - ROTATED VERBATIM to `docs/named-archive-b102-chainpicks-rows.md` (sha1 `aff037e6f247419f3488a2509c7b18633fbca998`, 1466 B): (s242 overflow from NEXT_PROMPT.md - grep only; NEXT_PROMPT cites this section). One line per archived claim:

## B15 - ROTATED VERBATIM to `docs/named-archive-s346-rows.md` (sha1 `18107c2aac2a561279ec23481d166102362dc77b`, 2927 B): (s243, BUILD 7/7) - gate tables NAMED: site_score 0x94e5a8 / site_gate 0x94eca8; ds:0x920434 = published_window_id. One line per archived claim:
- `0x94e5a8` = **site_score**: `BYTE[fac*8380 + region + 0x94e5a8]` (0x94d448 block family: base+0x1160; the M92 divisor-block view  [V]
- `0x94eca8` = **site_gate**: `BYTE[... + 0x94eca8]` (blk+0x1860); 7 refs / 4 funcs; **ZERO direct stores** - the only writer is FUN [V (writer), OPEN]
- the pod-scan PRICE GATE, executable and byte-verified (branches): skip if value <= best; ACCEPT bypass `value >= 2*(8 - nearest_di [V]
- gate operand def-use (FUN_0055f650 prologue): region = record-view byte 3 of the POD tile `0x55f79f/0x55f7a5`; blk = owner*8380 fo [V]
- `ds:0x920434` = **published_window_id** (supersedes the old netgame_flag row): 634 refs, exactly 15 stores, pcs == the M125 set (G [V (census), INFE]
- recorded winners: 27 events (7 m289 + 9 m292 foundings + 11 walks) all modelled: 24 accept via the recorded bypass, 3 row-dependen [V (law), OPEN (l]
- ACCEPTANCE `python3 -m sim.selftest --b15 programs/saves/m54b_clean.SAV` -> **PASS B15: 7/7** [V]
- path tokens: `evidence/b15_name_disp_0x94e5a8.txt:1,3` `evidence/b15_name_disp_0x94eca8.txt:1` `evidence/b15_gate_window.txt` `sim/gatetables.py` `evidence/b15_name_ds_0x920434.txt:1` `evidence/b15_gate_tables.txt` `evidence/b15_gate_tables.txt:1`

## M294 - ROTATED VERBATIM to `docs/named-archive-b56-m294-rows.md` (sha1 `173172d5b08b74657d810c0f793c99e9d5690c2f`, 2636 B): (s244, PR #257) - pod-scan loop LIVE-VERIFIED: B15 gate law predicts every recorded dispatch from printed rows. One line per archived claim:
- the 25-slot scan loop 0x5638a9-0x563cbd is ONE function with the hub vector (FUN_0055f650 size 0xD513); 7 eligibility pre-checks p [V]
- live parity: recorded y2188+24-turn window (m54b_clean; yama-pre 0): 2129 hub-vector visits, 2321 gate-decision slots, 260 accepts [V]
- the GDEEP/GACC `x=`/`y=` fields are the Y-leg ([ebp-0x8]) and the X-leg ([ebp-0x4]) - B16 reader law, read those rows transposed (
- tail $esi = slot/x garbage on pre-check-skip paths -> GROW.val counts ONLY where the same slot has a GDEEP/GACC row (instrument la [V]
- FUN_0051dcb0 (sole site_gate writer): EXACTLY 11 e8-callers 0x41dc7e/0x4e145e/**0x4e4dc8 (founder vector FUN_004e47d0)**/0x4e5540/ [V (sets); CLOSED]
- path tokens: `evidence/m294_gate_rows.txt` `evidence/m294_gate_rows_raw.txt` `evidence/m294_gate_rows_run1_note.txt` `scripts/m294_callers.py` `evidence/m294_sitegate_callers.txt`

## B16 - ROTATED VERBATIM to `docs/named-archive-s346-rows.md` (sha1 `3bddbabe428dbd6a60ab67ed5435ae0b9ea4070d`, 2819 B): (s245, BUILD 7/7) - pod-scan loop HEAD PRE-CHECK CHAIN named, pinned, executable (sim/precheck.py). One line per archived claim:
- the 7 loop-head tests resolve entirely to the 44-B tile-record view (tileview = ds:0x92ae14 + 44*(ds:0x692184*Y + X>>1), 0x55f768- [V]
- [ebp-0x58] ORIGIN = ([ebp-0x40]==1) at 0x563814 where [ebp-0x40] = BYTE[0x92ae81+144*BYTE[0x98adac+52*type]] (the unit TYPE's requ [V]
- LOG READER LAW: the m294 GDEEP/GACC `x=` field is *(int*)($ebp-0x8) = the Y leg and `y=` is *(int*)($ebp-0x4) = the X leg (the rec [V]
- live parity over 25650 (pod,slot) tests: 0 recorded decision slots fail bounds, elev or occ; fail&skip per check bounds 110 / clas [V]
- DECLARED UNMODELED: the 0x4e3c00(owner,X,Y) no-go - **8482** tests pass all 6 static checks yet printed NO decision row (the missi [CLOSED s246 by M]
- path tokens: `evidence/b16_precheck_window.txt` `evidence/b16_precheck_chain.txt`

## M295 - ROTATED VERBATIM to `docs/named-archive-b61-rows.md` (sha1 `4ae1338790f0206a61a69d237e76f2b0a93a5148`, 1984 B): (s246) - FUN_004e3c00 = the pod-scan territory NO-GO (human-mask-gated); MEASURED INERT here. One line per archived claim:
- rule [V]
- FUN_004e3c00(owner,X,Y) (B16 leg 7, called 0x563963): iv = FUN_004e3b50(owner,X,Y,&out,0); NO-GO (out >= 0) iff tile7 = [V]
- 0x4e3b50 = owner_of_tile_visible (tile7 < 1 -> -1; visibility = BYTE[0x985ae8] bit 0x80, else flagword bits 3+27 [V]
- MEASURED `python3 scripts/m295_nogo_fit.py` -> evidence/m295_nogo_fit.txt:4-8: the full rule R4 rejects 0 in the GRADED [V]
- callers 0x5597ea, 0x563963, 0x5643e9, 0x5647a1 (last three inside FUN_0055f650) - lead [lead]
- path tokens: `evidence/m295_nogo_window.txt` `scripts/m295_nogo_window.py,` `evidence/m295_nogo_window.txt:45,:46` `evidence/m295_nogo_window.txt:19:45,:46:120:122` `evidence/m295_nogo_fit.txt` `scratch/m250_text.txt`

## M296 - ROTATED VERBATIM to `docs/named-archive-b58-m296-rows.md` (sha1 `537f505100812d972331dd4c525c06e9a1671a6a`, 1897 B): (s247, PASS 9/9, no box; Greptile r1: 4 P2s fixed - saved REPORT lines, S0 coverage pins, byte9 labels, softened tie-claim) - the value-vs-b. One line per archived claim:
- 0x563836-0x56389f (FUN_0055f650) [V (bytes); 1 liv]
- score 0x1000 leg [V]
- FIT (M295-inversion) [V (leg FITTED); ]
- path tokens: `scripts/m296_init_window.py` `evidence/m296_init_window.txt:1` `evidence/m296_argmax_fit.txt:11` `scripts/m296_argmax_fit.py` `evidence/m296_argmax_fit.txt:2-10` `evidence/m296_argmax_fit.txt`

## B17 - ROTATED VERBATIM to `docs/named-archive-b54-b17-rows.md` (sha1 `f2affa291ef08f7f6c6ab80a4fa06ac311063265`, 1248 B): (s248, BUILD 10/10) - the pod-scan DECISION CORE composed executable (sim/scanleg.py). One line per archived claim:
- the whole leg chain is ONE replay: model best_init (M296 law; save record read only on case-8 legs) [V]
- NEW parity: GROW WIN column = last accepted slot (strict argmax, ties keep the earlier) replays 2565 [V]
- accept funnel from the REPLAYED best: 260/260 GACC slots; bypass 61 / value 4 / bases 192 / mult0 2 [V]
- best_init law-vs-machine 990/1026 (the zero-leg `cmp esi,8` needs NO unit record; 362 scans name pos [V chain; OPEN va]
- path tokens: `evidence/b17_scanleg_chain.txt:1-11` `b17_scanleg_chain.txt`

## M297 - ROTATED VERBATIM to `docs/named-archive-b79-rows.md` (sha1 `2d6c4deee6c0bd3ed2c13d5ea06e7700b5edef01`, 2019 B): (s249) - LIVE-MAP flag-matched census: residue CLOSED, no-go INERT live, u=45 DEST-MOVED; strict row law 2102/2321 = the finding. One line per archived claim:
- one read-only /proc pass over the 8482-cell pool (NO gdb, M293 D1b; TracerPid 0->0; yama 0 recorded unchanged; yr 2212 cnt 30 pinn [V]
- no-go R4 (M295 rule, live t7/flagwords 0x94d448/mask 0x8/vis 0x0, nonzero words 36/64) rejects 0/8482 pool AND 0/2321 recorded - I [V]
- u=45 value-leg CLOSED (dest-moved): live unit-45 order+17=0x00 dest(+20/+28)=(9,47) owner 6 vs save 0x18/(19,6); live (19,6) byte2 [V]
- S3 finding (documented FAIL, floor unweakened): strict live law 2102/2321 exact, lazy 0, misses 219 = bit4-flips 134 (117 flip-att [V]
- path tokens: `scripts/s249_livecensus.py` `evidence/s249_live_census.txt,` `evidence/s249_live_map.bin,` `evidence/s249_live_census.txt`

## M298 (STUB - block VERBATIM: `docs/named-archive-m356-rows.md`, sha1 `a7e25e645e556118`)
| 0x582cc0 does NOT mutate edi | archive:1 | archived |
| [ebp-0xc] has NO caller writer (M294 question REFUTED) | archive:2 | archived |
| M294 phrasing FIXED | archive:3 | archived |

## B18 (s252, BUILD 10/10) - ROTATED VERBATIM to `docs/named-archive-b18-rows.md` (sha1 `da5bb857bde045636cf3b79e191b9ce487246f36`): the site-gate value source is a 4-bit lazy nibble cache and both stores are MAX. One line per claim, each with its full `path:line`.
- LAZY NIBBLE CACHE: `edi = BYTE[rec+2]>>4`; the pinned `jne 0x51dfac` skips the 525-insn call AND the write-back; the target byte is the pod-scan getter's byte (4096/4096; 64 pins) - V (`evidence/s251_statics_fn51dcb0.txt:4`, `evidence/b18_sitegate.txt:1`)
- OVERWRITE, not accumulator: no cmp/test/branch in the 19-insn callee; the live nibble moves both ways (182 below / 31 above); 2288 cache hits, 1 lazy write-back, 32 adopted mutations - V (`evidence/b18_sitegate.txt:3,6`)
- NIBBLE SPLIT visible in the recording: 103 of 177 moved records kept the low nibble; a whole-byte store is refuted by `and dl,0xf` + `or dl,cl` - V (`evidence/b18_sitegate.txt:5`)
- STORE INDEX `[ebp-0xc] = BYTE[rec+3]` ({1:2253, 9:68}, 1026/1026 single-site); block index = owner byte `+7`, the -1 sentinel clamps and block 0 skips the cell store; M294's 4x stride retracted (28 = (8-1)<<2) - V (`evidence/b18_sitegate.txt:7`)
- BOTH STORES ARE MAX BY POLARITY (`cmp edi,eax`/`jle`; a MIN store needs `jge`), graded with the old loads; last-write / min / owner-blind rivals diverge - V (`evidence/b18_sitegate.txt:8`)
- ACCEPTANCE `python3 -m sim.selftest --b18 programs/saves/m54b_clean.SAV` -> PASS B18: 10/10 - V (`evidence/b18_sitegate.txt:11`)
- LEAD: contents of 0x989ce8 / 0x94eca8 never dumped; the slot's `[+4]` visitor counter; ebx provenance - lead
## M299 — VERBATIM at `docs/named-archive-m365-rows.md` (sha1 `5bde05a3c36fda99`, 2193 B)
## M300 — VERBATIM at `docs/named-archive-m365-rows.md` (sha1 `c74e41cb6d064a9e`, 2440 B)
## M301 (s256, STATIC, zero box) - the lead "ebx's walked table 0x51de2c-0x51df1d" REFUTED: it is a base_array walk, not a table - ROTATED VERBATIM at `docs/named-archive-m391-m301-rows.md` (sha1 `da6716023e5457bf449e9e8e01a7c7d4349140c8`, 2546 B); this stub governs.
## B19 (s257, BUILD 10/10) - ROTATED VERBATIM to `docs/named-archive-b19-rows.md` (sha1 `f12ca5e5df2a5a7d9a4c25f2bbd52b9b5d8be8e8`): the slot [+4] visit counter is executable (`sim/visitcounter.py`). One line per claim, each with its full `path:line`.
- GATED INC: `[0x989ce8+28*site+4]++` IFF `FUN_005832b0(x,y) != 0`@0x51dffd; inc block 0x51e00d-0x51e01b entered ONLY by fall-through (`je 0x51e11d`); field DECODES to MAX +4 on the pinned 28-B esi; two agreeing impls + the recorded 36/36 theorem - V (`evidence/b19_visitcounter.txt:10`, `evidence/b19_visitcounter.txt:13`, `evidence/m299_visitgate.txt:5`, `evidence/m299_visitgate.txt:53`)
- REPLAY 2321 rows: sites {1:2253, 9:68} == B18 anchor; census {'branchA':1099,'rung1':1222}; 1222 CERTAIN-refuse / 0 accept / 1099 possible; baseline = 20 eax=2, 1079 undecided; eax=1 STRUCTURAL-ONLY (0 rows) - V law, LIVE side OPEN (`evidence/b19_visitcounter.txt:5-9`, `evidence/b19_visitcounter.txt:17-18`)
- M300/M301 re-graded in-sim: 21/2/1 and 17/1/6, one IN-WRITER 0x51dffd line-for-line, 0 backward edges - V (`evidence/b19_visitcounter.txt:15-16`, `evidence/m300_callers.txt`, `evidence/m301_ebxtable.txt`)
- DECLARED UNMODELED: live ds:0x92a380 / 0x69220c / 0x692210 / 0x985ac4-bit2000; counter-table CONTENTS; 0x51e02c 0x94ed28; which REACHES callers run - lead (`evidence/m299_visitgate.txt:175-178`, `evidence/b19_visitcounter.txt:14`, `evidence/b19_visitcounter.txt:18`)
- ACCEPTANCE `python3 -m sim.selftest --b19 programs/saves/m54b_clean.SAV` -> **PASS B19: 10/10**, two runs byte-identical - V (`evidence/b19_visitcounter.txt:20`)
## M302 - ROTATED VERBATIM to `docs/named-archive-b82-rows.md` (sha1 `4128e21ae941a29a2bf4957850fdef6162a48766`, 1517 B): (s258, BOX-READ read-only /proc) - B19's unmodeled live values pinned; the 1099 undecided rows collapse to a point. One line per archived claim:
- live VALUES y2150 (m54b_clean): ds:0x92a380 rand+1=9661 (&0xf=13), ds:0x69220c=61, ds:0x692210=11, ds:0x985ac4=0x1a0e [V (read-only p]
- the 0x989ce8 slot region 128/128 readable (28 B): site 1 MAX 15 CNT 40, site 9 MAX 3 CNT 2; nonzero MAX [V (dump); tabl]
- the pinned replay grades B19 ABSOLUTELY: 2321 rows -> 38 CERTAIN-accept / 2283 CERTAIN-refuse / 0 undecided; the 1099 [V (shipped sim]
- ACCEPTANCE `python3 scripts/m302_livepins.py` -> **PASS M302: 10/10** (A1-A10; box left running, no writes) [V]
- path tokens: `evidence/m302_livepins.txt:4-7,:150` `evidence/m302_livepins.txt` `evidence/m302_livepins.txt:151-154` `evidence/m302_livepins.txt:170`

## M303 — rotated by M372: VERBATIM at `docs/named-archive-m372-rows.md` (sha1 e4c1833079918bcc, 3851 B); this stub governs.

## M304 - ROTATED VERBATIM to `docs/named-archive-b63-m304-rows.md` (sha1 `6ff65d2913007e0bc26a54117fa3a7ed5d7be940`, 2140 B): (s260, STATIC, zero box) - the seven FUN_0055f650 predicate sites: case-ladder chooser, per-arm loops, 0x56c6de = the hu. One line per archived claim:
- chooser = the [ebp-0x44] case LADDER (31 `cmp [ebp-0x44],imm` in-window; sole prologue producer 0x55f74a = type-record [V]
- per-site guards table (closest pred jcc <- flag-setter <- decider <- in-block producer): site 1 is the ONLY one [V (bytes); a]
- 0x56c6de = block head with 8 preds: 7 unconditional `jmp 0x56c6de` (one per arm region, skipping 3669..16060 insns) + [V (edges/byt]
- CORRECTION of the M300 lead: the "predicate frame slots [ebp-0x7c]/[ebp-0x1c]" are NOT hub slots (hub = 0/7 [V]
- ACCEPTANCE `python3 scripts/m304_chooser.py` -> **PASS M304: 12/12** (A1-A12; 2 runs byte-identical; zero box, zero [V]
- path tokens: `evidence/m304_chooser.txt:152-161` `evidence/m304_chooser.txt`

## B20 - ROTATED VERBATIM to `docs/named-archive-s346-rows.md` (sha1 `130623d6aa222e8ab13182fe081f9c7a85e4dd7a`, 2039 B): (s261, BUILD 10/10) - the BYTE-twin visit counter made EXECUTABLE (sim/bytecounter.py). One line per archived claim:
- the byte law executed: index site+8380*block+0x94ed28 {MAX@+0,CNT@+128} width 1 B, 128/field, 8 blocks (fold 65/131/2095*4 AND ini [V]
- PARITY vs the DWORD twin: the SAME accepted fall-through feeds both - 38 pinned accepts -> 38 dword CNT (site 1) == sum_blocks byt [V (law+replay); ]
- MEASURED: exactly 1 accepted row on block 0; no byte wrap (max MAX 7, max CNT 20); live-view accepts 7 vs save 38, byte CNT diverg [V]
- ACCEPTANCE `python3 -m sim.selftest --b20 programs/saves/m54b_clean.SAV` -> **PASS B20: 10/10** (G10 two runs byte-identical; zero [V]
- DECLARED UNMODELED: live byte-table contents; block upper bound (<8 implied); per-call zero-rebuild cadence (FUN_0051dcb0 callers  [lead]
- path tokens: `evidence/b20_bytecounter.txt:16-19` `evidence/m303_downstream.txt` `evidence/b20_bytecounter.txt:32-35` `evidence/b20_bytecounter.txt:23-29` `evidence/b20_bytecounter.txt:39`

## M305 - VERBATIM at `docs/named-archive-m379-m311-m305-rows.md` (sha1 `9bc9c82dfc0139e7`, 3108 B); noun: FUN_0051dcb0 = the zero-rebuild OWNER: 11 single-site callers, one loop-enclosed, a...
## M306 - ROTATED VERBATIM to `docs/named-archive-b63-m306-rows.md` (sha1 `ab8a92c54f943073e4a0956aaddcece3b76b44d6`, 2140 B): (s264, STATIC, zero box) - 0x4f35e0 = a real 2673-B function absorbed by tail-jump folding; the export's "hole" is an in. One line per archived claim:
- BOUNDS: [0x4f35e0, 0x4f4051) — fresh prologue after 6 aligner nops; CFG 846 insns contiguous; 3 rets / 3 pop-triple [V]
- IDENTITY: per-object routine on ds:0x8f0d60; 23 callees/36 sites (_rand x3, FUN_00507410 x6). The FUN_0051dcb0 call [V (static); ]
- ENTRY: zero direct calls, zero stored-dword pointers (scan live via 164 control hits); single entry = backward jmp [V]
- WHY MISSED: Ghidra folded the region into FUN_004f4060's body (triad at body-line 388, `< 0x54`, DAT_00985af0 x5, rand [V (absorptio]
- ACCEPTANCE `python3 scripts/m306_owner.py` -> **23/23 OK**, exit 0; rerun diff 0 [V]
- UNKNOWN: live execution of the entry (zero box); body per-branch semantics; Ghidra's exact fold rule. ~~0x54-cap [lead -> V (M]
- path tokens: `evidence/m306_owner.txt:2-8` `evidence/m306_owner.txt:41-49` `evidence/m306_owner.txt:50-54` `evidence/m306_owner.txt:55-63` `evidence/m306_owner.txt:93` `evidence/m306_owner.txt:88-92` `evidence/m307_folded_body.txt:19-44`

## M307 - ROTATED VERBATIM to `docs/named-archive-b85-m307-rows.md` (sha1 `4ce421200aafabe94854f09a9102c75092b75ce5`, 2051 B): (s266, STATIC, zero box) - the 0x4f35e0 body's 21x loop = two 21-pair even-parity neighborhood tables; triad args = (record-index, bit-index); _rand. One line per archived claim:
- LOOP: cap is immediate 0x54 (1 site), index [ebp-0xc] zeroed per entry @0x4f3bf1, sole back-edge -> exactly 21 passes; reads T_x=[idx+0x67850c], [V]
- TABLES (file-backed .rdata 0x27850c/0x278990): 21 (dx,dy) = even-parity Cheb3-box minus 4 (+-3,+-3) corners; D4-closed; order [V]
- TRIAD @0x4f3e00: FUN_005a2ae0(rec_idx=[ebp-0x14], bit_idx=[ebp-0x4]); callee uses only [ebp+0x8]/[ebp+0xc], scales arg1 *304 into 0x95da10 slots, [V (static); game meaning INFERRED]
- FUN_00507410 = div-8 decomposition, out1 = n/8 ROUNDED TOWARD ZERO ((n+(n>>31&7))>>3; n=-1 -> 0), out2 = 1<<(n&7); dump-wide triad shape at exactly [V]
- _rand x3 @0x4f36df/0x4f3750/0x4f379f = GATE mod [8380*idx+0x94d690]+7 + GATE mod 3 + VALUE rand%39 (esi, range (1,0x22]) [V]
- ACCEPTANCE `python3 scripts/m307_folded_body.py` -> **20/20 OK**, exit 0; rerun diff 0 [V]
- UNKNOWN: branch-A/B seed semantics ([ebp-0x1c]/[ebp-0x18] write sites 0x4f3771/0x4f3863 vs 0x4f3a48/54); what the 52-B row-walk records are; live [lead]
- path tokens: `evidence/m307_folded_body.txt:4-17` `evidence/m307_folded_body.txt:19-31` `evidence/m307_folded_body.txt:32-44` `evidence/m307_folded_body.txt:46-47,78` `evidence/m307_folded_body.txt:50-55` `evidence/m307_folded_body.txt:87` `evidence/m307_folded_body.txt:64-77`

## B21 - ROTATED VERBATIM to `docs/named-archive-s346-rows.md` (sha1 `2c6a524ec985825efa6cc34c26cb6b65899343f0`, 2367 B): (s267, BUILD 12/12) - the m289 run as ONE composed state object: written, reloaded, RESUMED (sim/composedrun.py). One line per archived claim:
- COMPOSED RUN EXECUTES: 30 B3 presses + the 9-op founder/destroyer ledger applied BETWEEN presses; year_before == save_year+turn 30 [V]
- THE CURVE IS STRICTLY COARSER THAN THE OP LOG: sum\ [V]
- LEDGER: op chain a closed walk 9/9 (each FOUND/DESTROY row's cnt == the model count before it), curve 30/30, endpoint 23, peak 24, [V]
- WRITE + RELOAD + RESUME: image grows exactly 1520 B = 5x304, header diff 2 bytes (bases dword @72, year word @84) both inside mode [V]
- ACCEPTANCE `python3 -m sim.selftest --b21 programs/saves/m54b_clean.SAV` -> **PASS B21: 12/12**, exit 0, rerun stdout-vs-evidence  [V]
- UNMODELED (declared): WHICH turn each op really fired (11 placements; the log has no turn stamp - earliest-feasible is a tie-break [lead]
- path tokens: `evidence/b21_composedrun.txt:54-55` `evidence/b21_composedrun.txt:52-53,74` `evidence/b21_composedrun.txt:17,59,75` `evidence/b21_composedrun.txt:63-69,78` `evidence/b21_composedrun.txt:93`

## M308 (s268, STATIC, zero box; s269 review) — FULL rows VERBATIM at `docs/named-archive-m339-rows.md:8` (§rotation-1 marker at `:7`, s320-chain2 headroom rotation, sha1 `07cec1770614`; re-asserted by `scripts/m339_named_rotate.py --verify`); this stub governs. `0x4ddcf1`'s UNATTRIBUTED edge is CLOSED by `## M339`: nonzero `jge` = callee 0x5f1394's result cell `[obj+0xa40]`.

## M309 (s271, STATIC, zero box; mutation-tested) - FUN_0056d350 is the GOAL-list insert-or-max of the same 8380-B block record; its -1 6th argument is the entry's +0C OWNER dword, and -1 = unbound
  — VERBATIM at `docs/named-archive-m364-rows.md` (sha1 `52950c428be9`, 2812 B); this stub governs.


## M310 (s272, STATIC, zero box; mutation-tested 14/14) — `FUN_00470b90` = the view object's DEBUG-GATED GOAL duplicate-invalidator + one-char-token logger; it owns the GOAL kind<->token map. FULL-LENGTH TABLE VERBATIM at `docs/named-archive-b30-rows.md:5` (sha1 `ca3caf3785c9d6e9`); this stub governs, one line per claim

| claim | evidence | conf |
|---|---|---|
| entry gate is the FIELD bit `and ecx,0x2000` on `[eax+0x1dd70]` (stowed this-pointer), landing on the single epilogue (`1` ret in 1020 B @0x470f89, `ret 0x8`) -> inert without the bit = diagnostics, not rules | `evidence/m310_goal_invalidator.txt` S2/S1 | V |
| loop nest blocks 1..7, filter `(ds:0x985ae8 & 0x80) \|\| block == ds:0x91b5b4`, scan bound `0x4b` = the 75-entry GOAL list (15 `imul r,r,0x20bc` 1:1 with 15 `shl r,0x4`; entry offsets touched {+0,+2,+4,+8} only) | `:S3,S4` | V |
| hit predicate `p1 == entry+4` && `p2 == entry+8` && `movsx kind >= 0` && `movsx prio != 0`; prio > 0 goes straight to the log tail with NO store | `:S4` | V |
| invalidation law: negative prio scans j != i for the same (p1,p2) AND `kind[j] == kind[i]` (folds re-seeded, encoding is the arbiter); the `0xffff` store is the only WORD store to +0 and writes entry i (0x470d5c); +2 has no store | `:S6` | V |
| post-store re-read (`movsx`+`test`/`jge 0x470d86`) skips negative kinds before the log tail | `:S6` | V |
| log tail call order: `FUN_00403a40` -> `FUN_00407520` -> `FUN_00423c20(block)`+`FUN_00405220` -> `BYTE ds:0x997121 = 0` -> token appends x8 -> `FUN_004237f0(abs prio)` -> 2 vtable calls -> `FUN_004081b0(ds:0x997120, buf)`; 9 targets == index.csv | `:S9,S11` | V (buffer's consumer OPEN) |
| kind->token map read from the PE BYTES (objdump misassembles both): dword table @0x470f8c = 8 handlers, 42-byte index @0x470fac behind `cmp [ebp-30],0x29 / ja`; tokens 0->'a',2->'d',3->'s',6->'n',8->'c',9->'f',41->'^'; kinds 1,4,5,7,10..40 + default share 0x470eb7 (pushes nothing) - the C's case list AGREES with the bytes | - (the source row carried NO cite) | INFERRED |
| args are a (p1,p2) COORDINATE pair: 5 call sites, each forwarding 2 closed stack slots; **CORRECTED by M312: all 4 forwarder sites push arg4=0 into the 0x471050 tail guard, so the site-1 path never executes -- see ## M312** | `:S5` | V (coordinate system INFERRED) |
| gates load-bearing: `scripts/m310_mutate.py` = 14/14, every mutant reddening its named check, the harness requiring the unmutated instrument to exit 0 and rejecting tracebacks | `evidence/m310_mutate.txt:17,18` | V |
| OPEN: GOAL semantics and the token alphabet; WHY a negative priority is the invalidation trigger; what `this+0x1ddb4/1ddb8` hold; what consumes `ds:0x997120`; save-carry of the GOAL list | - | lead |

## B30 (ROTATED) - see `docs/named-archive-b32-rows.md` — spine §B30; ACCEPT `python3 -u -m sim.selftest --b30` `PASS B30: 6/6` `234ab3d83a88dbea`, harness 10/10 `76a481b5d8a7d8b0` (`evidence/b30_facility_completion.txt:35-36`).

- CONTAINER-DRIVEN run (G1): 18 records, own player 3, 2 eligible, target 0 'University Base' item 2 — `evidence/b30_facility_completion.txt:2,22` — V MU6.
- SETTER == reader inverse over the 32-id window (32/32 round-trip, id 39 refused); swapped rival 4/32 — `:23` — V MU1/MU2.
- the write is ONE byte: diff `[140]`, delta 4, inside `+0x8c..+0x8f` — `:24` — V MU1.
- writer round-trip: identity build byte-identical, 1 offset, reload `[1,2,8]`, 17/17 others — `:25-26` — V MU3/MU5.
- the bill moves by the DERIVED table (delta 1, 0 mismatches); 'table value' rival differs at `[8]`; G6 runs it twice — `:27` — V MU4/ME3/ME4.
- the stamper was ASSUMED here - QUALIFIED by `## M342` (inline `or` @0x4f0ec0) and by `## B31`/`## B32`: the recorded run has no facility-positive case, and the UNIT twin stamps 4/4 where the facility twin stamps 0/2 — `evidence/m342_completion_setter.txt:190`, `evidence/b32_unitoracle.txt:25` — V (M342/B32).
- OPEN: other real-completion effects (pop order beyond B11, storage/mineral reset, messages); ids 39..71 — - — lead.

## B31 (s324 BUILD, zero box) - ROTATED VERBATIM to `docs/named-archive-b40-b31-rows.md` (sha1 `332942a7ea33acb393051761b97d742bc2849eee`): the game's own 10-boundary run is the COMPLETION ORACLE (`sim/facoracle.py`; spine §B31). One line per claim, same cites:

- the oracle is the RECORDED run read from bytes: 10 before + 10 after samples, 407 base-records, every bitmap decoded from its own `+0x8c..+0x8f`; counts and digest pinned, deltas compared only with the ADJACENT sample (0 skipped) - `evidence/b31_facoracle.txt:4`, `evidence/b31_facoracle.txt:60` - V MU1/MU9 (G7 red)
- the recorded bitmaps are NOT monotonic — 6 gains, 2 losses at 6 changed samples; the decoded delta equals the RAW XOR popcount at every changed sample (independent paths), and every changed byte lies in `+0x8c..+0x8f` - `evidence/b31_facoracle.txt:15-16` - V MU7 (losses dropped) / MU11 (a gain dropped → G2 red)
- "the queue head id is the bit that appeared" FAILS: 0/6 matches, 5 heads unit-encoded (negative or >31), the one in-window head (Virgin Soil, 2) did not stamp - `evidence/b31_facoracle.txt:26` - V MU2 (head offset → G3 red)
- Korolev r0 IS the anchor (r==0, st 8, head 2, pending 1, price 9, add 1 pinned): spend `8+1-9=0` == the recorded after, head id 2 inside the facility window, and the recorded bitmap does NOT move — the stamp is NOT a function of the paid pop; the type gate is OPEN - `evidence/b31_facoracle.txt:34-36`, `evidence/b31_facoracle.txt:38` - V MU3/MU5/MU12 (price or stamp drift → G4a/G4e/G4f red)
- pop-first (reading the head AFTER the pop) stamps the NEXT item: on the declared 2-deep fixture it writes 6, the measured order writes 2 — M344's spend→stamp→pop order is load-bearing - `evidence/b31_facoracle.txt:40` - V MU6 (G4d/G6c red)
- the writer carries an ARBITRARY bitmap including a LOSS of 8 (the OR-only setter cannot express it): 2-byte diff, reload `[1,4]`, identity build byte-identical, the other 17 records untouched - `evidence/b31_facoracle.txt:46` - V MU8 (write shifted → G5 red)
- QUALIFIES `## B30`: B30's setter was ASSUMED; this run measures no positive completion case and one recorded NEGATIVE at a facility-range head, so "a paid queue item becomes a facility" is UNVERIFIED against the game's own run - `evidence/b31_facoracle.txt:35-36` - V MU5
- CLOSED by `## M349` + `## B32`: the unit-id decode is head<0 = negated TYPE and a unit completion stamps its mapper bit (4/4); STILL OPEN: a FACILITY completion stamps nothing on this run (0/2) and which loss is a raze vs an identity change - `evidence/b32_unitoracle.txt:25` - V (B32 MU3)
- ACCEPT `python3 -u -m sim.facoracle` -> `PASS B31: 16/16 gates` (`evidence/b31_facoracle.txt:63`); harness `python3 -u scripts/b31_mutate.py` -> `PASS HARNESS B31: 12/12` (`evidence/b31_mutate.txt:14`) - V

## B22 (s273, BUILD 12/12, zero box) - ROTATED VERBATIM to `docs/named-archive-b22-rows.md` (sha1 `524f63de766e026d187e1dabdaf80a6e687ccf2d`): BOTH save record arrays grow in ONE writer call and the CREATE leg reads its ARGUMENTS out of the reloaded image. One line per claim.
- ONE WRITE GROWS BOTH ARRAYS: +1572 B = 5x304 + 52 over the untouched save; bands `[units 3484][new unit 52][bases 5472][grown 1520][tail 10800]` each byte-equal to its source; the uniform-lift draft was FALSE - V (`evidence/b22_composedgrowth.txt:8`)
- THE SHAPE LOCATOR CANNOT SEE A FOUNDED BASE: 18 of 23 named bases confirm; an empty name span fails `_base_ok`; growth is locatable by COUNT, `units_off` is DERIVED from `bases_off` - V (`:6,9`)
- COUNT AND SHAPE AGREE on all three containers; RETRACTED: the first draft's 52-B disagreement was a 68-vs-67 unit count (Greptile P1 #286) - V (`:9`)
- INBOUND HALF via ONE producer `record_from_image`: B12's CREATE leg takes tile+faction from the RELOADED base[22]; FALSIFIER - corrupted image bytes (1447,1448, fac 5A) are carried - V (`:7,13`)
- THE FALSIFIER IS LOAD-BEARING every run: rebinding the leg to the MODEL collapses G9 onto G3; G3 is DECLARED blind in this fixture - V (`:15`)
- HEADER DIFF IS EXACTLY 3 BYTES (0x44 n_units, 0x48 n_bases, 0x54 year), not the decorated 4 - V (`:11`)
- RE-PARSE CLOSES: 67->68 units, 23 bases, originals byte-identical, new record at the array END, tail +1572 B - V (`:12`)
- RIVALS FAIL: unit-only growth re-derives 18 bases; idle order-2 record is not the produced one; a perturbed stride mis-places the tail (244245 != 244111) - V (`:14`)
- ACCEPTANCE `python3 -m sim.selftest --b22` -> PASS B22: 12/12, image sha256 f7d90eb77ca7abac, two runs identical - V (`:15-20`)
- UNMODELED (declared): WHICH base ran the completion (fixture); the created record's unmodeled bytes; the founding's economy/research - lead
## B23 - ROTATED VERBATIM to `docs/named-archive-s346-rows.md` (sha1 `4b24abb918f9b0f1a4bd1973f6294f4ab91212b3`, 2716 B): (s280, BUILD 11/11, zero box) - the production queue's PER-TURN progress round-trips through the writer at every recorded boundary, and a co. One line per archived claim:
- Claim [V]
- Seed (the trace's r0-before Korolev record as a GROWN 19th base) + all 18 originals round-trip the writer; queue spans equal [V]
- Every boundary's visit inputs are READ FROM THE IMAGE (st/pen/slots == recorded round_before spans, 10 boundaries) and every resul [V]
- Verdicts pay r0 only (p,b x9); storage+mirror parity vs recorded afters 10/10+10/10; slot parity 100/100 dwords with the stale [2, [V]
- M58 pop visibility: container shows popped pending at the NEXT before-sample; 9/9 after-parities elsewhere [V]
- r0 arrival = LAST unit record, byte-equal to B22's image-fed producer (n_units 67->68); image grew exactly 304+52 B; the writer RE [V]
- CREATION SOURCE is the container: tile+owner poisoned in the SEED BYTES at r0 land in the created record (1447,1448,0x5a); a froze [V]
- 5 rivals fail the same fit (noadd, price10, nopop, zerotail, nomirror) - each reddens its own law's gate [V]
- FALSIFIER: st:=20 poisoned in IMAGE BYTES at r1 only -> container fold pays at r1 AND r2 (poison persisted through the written ima [V]
- Two runs -> identical FULL table (labels+verdicts+DETAILS, Greptile P2 on #297) + image sha256 e685d297e3d246eb; acceptance `pytho [V]
- savewriter gained identity/raw/queue override keys (backward-compat; B8-B12/B21-B22 calls unaffected - their relays green) [V]
- path tokens: `sim/composedturn.py` `evidence/b23_composedturn.txt:1` `evidence/b23_composedturn.txt:2` `sim/savewriter.py` `evidence/b23_composedturn.txt`

## B24 - ROTATED VERBATIM to `docs/named-archive-s346-rows.md` (sha1 `4d33ace18043e629fe2231b018236bd15ed7dfd8`, 3366 B): (s287, BUILD 9/9, zero box; mutation-tested 9/9 + 1 declared NO-OP) - the composed LIVE run: the QUEUE/visit leg operates on a record the FO. One line per archived claim:
- THE QUEUE LEG CAN VISIT A BASE THE FOUNDER LEG WROTE IN THE SAME RUN: m289's 7 FOUND + 2 DESTROY applied to the base array IN THE IMAGE; the visited record is founded at t22, its 8 visits run t22-t29, 3 completions, image `n_units` 67->70 [V (composition) / OPEN (that the GAME founds the (27,29) record - the seed span is a declared fixture)]
- ADDRESSING LAW: the fold reaches that record by LEDGER POSITION 22 (`[22]*8`), never by tile - tile-addressing is IMPOSSIBLE once the container's tile bytes for that slot are rewritten, and `mode=locate` cannot be settled on the uncorrupted leg [V]
- FALSIFIER bites: tile/owner corrupted IN THE IMAGE from visit 6 -> the THIRD arrival carries (1447,1448)/owner 0x5a while the image's first two unit records stay clean; the model-fed fold is blind [V]
- 2nd falsifier shape: storage poisoned at ONE read moves the verdict table `b,b,p,b,p,b,p,b` -> `b,b,p,b,p,p,b,b` and completions [24,26,28] -> [24,26,27] [V]
- PRE-COUNT FIDELITY: ops apply by their logged pre-count 9/9; image `n_bases` == ledger at 0/30 mismatched turns [V]
- DESTROYS/COMPACTION run in the image: ops at idx [3,8] remove slots 20 (t19) and 23 (t29), NEVER the visited 22; array -304 B each; a skipped-destroy ledger would leave 304/608 B [V]
- RETRACTED (authored draft, spine corrected at 981570f): the turn-29 compaction does NOT move the slot the fold addresses - the slot is stable at 22 for all 8 visits; compaction removes the array's LAST slot [V]
- `frontinsert` and `locate` RETIRED as rivals - each measured PASS on this driver, so neither can fail (trap 24); G8 asserts the retirement (`clean arrivals` pinned) [V]
- ACCEPTANCE `python3 -u -m sim.selftest --b24` -> `PASS B24: 9/9 gates`; `python3 -u -m sim.composedlive` -> clean image sha256 fddf0062740c9cfc; harness `python3 -u scripts/b24_mutate.py` -> MU1 {G3,G7}, MU2 {G3,G7}, MU3 {G7}, MU4 {G4,G5,G6,G7}, MU5 {G7}, MU6b {G8}, MU7 {G5,G6,G7,G8}, MU10 {G9} all = declared, MU8 = declared message-matched crash [V]
- MU2's FIRST anchor reddened NOTHING (the driver's per-turn write re-composes from the container's bytes); replaced by the write-side anchor `ent["raw"] = bytearray(target_raw)` [V]
- OPEN: the queue content ON the founded base (the log records fac/x/y/cnt only - the seed span is a declared fixture); real income/price during t22-t29 (`D0_DECL`/`PRICE_DECL` are fixtures) [lead]
- path tokens: `sim/composedlive.py` `scripts/b31_named_rotate.py` `evidence/b24_selftest.txt` `evidence/m289_gdb_raw.log:327,471,568,590,929,1001,1194,1251,1651` `evidence/b24_mutate.txt`

## M311 - VERBATIM at `docs/named-archive-m379-m311-m305-rows.md` (sha1 `8ac1d711b2aaa84f`, 3180 B); noun: `ds:0x68cbb0` is the CURRENT-RECORD INDEX of the 304-B entity array; `ds:0x8f0d60` is its...
## M312 (s276, STATIC, zero box; mutation-tested 23/23) - ROTATED VERBATIM to `docs/named-archive-m354-rows.md` (sha1 `5e8df0971a3d`) - the selection check (FUN_00470b90, M310) has TWO firing trunks; the forwarder's invalidator tail is UNREACHABLE from every caller; the pair is the cursor-tile neighbourhood

| claim (one line each; full rows in the archive) | evidence | conf |
|---|---|---|
| THE RETRACTION | `evidence/m312_goal_callers.txt:11,12,16` + `evidence/m312_mutate.txt:7,8,13` | V |
| TRUNK A (cursor) | `evidence/m312_goal_callers.txt:13,14,17,18,19,22,23` + `evidence/m312_mutate.txt:9,10,11,12,13,14,15,16,17` | V |
| VIEW-INSTANCE FAN-OUT | `evidence/m312_goal_callers.txt:24` + `evidence/m312_mutate.txt:18,19` | V |
| THE CENSUS LIMIT (Greptile P2 on #292) | `evidence/m312_goal_callers.txt:25` + `evidence/m312_mutate.txt:20,21` | V |
| TRUNK B | `evidence/m312_goal_callers.txt:26,27` + `evidence/m312_mutate.txt:22,23,24,25` | V |
| OPEN (pick) | - | lead |
## M313 (s278, STATIC, zero box; mutation-tested 23/23) - ROTATED VERBATIM to `docs/named-archive-m313-rows.md` (sha1 `b674876b9a74`) - pick (i') CLOSED: the events are TWO command pumps + one mouse handler, all wired to ONE interaction band; pumpA's door is a data pointer at 0x6724a8 inside a multi-table .text-pointer run

| claim (one line each; full rows in the archive) | evidence | conf |
|---|---|---|
| BAND LAW: both trunks converge on [0x50bb20,0x5175b4) - 20/28 + 9 owners, 8 off-band hub owners pinned, 53 sites by address list | `evidence/m313_event_map.txt:1-6` + `evidence/m313_mutate.txt:2,3,5` | V |
| THE PUMPS: FUN_00512b40 -> 8 in-band + 4 off-band; FUN_00516b80 -> 5 + 5 and (M314) also FUN_004d3f70 @0x517858; 7 + 6 hub sites by address | `evidence/m313_event_map.txt:7,8,9,10,12` + `evidence/m313_mutate.txt:6-9,11` | V |
| PUMPA = command dispatcher (byte map 0x5165ec + 8-slot jump 0x5165cc; VK map 0x516638 + 4-slot 0x516628); PUMPB = order-key `lea ebx-0x51 / cmp 0xc` + 13-slot table 0x5181d0 | `evidence/m313_event_map.txt:15-19` + `evidence/m313_mutate.txt:16-21` | V encoding / INFERRED meaning |
| PUMPA'S DOOR: FUN_0041bda0 has zero refs; a stored u32 at 0x6724a8 lies in a 490-pointer multi-class run at 0x672290 (f2e2c9dfae9ba011) - the word 'slot' retired | `evidence/m313_event_map.txt:13,14` + `evidence/m313_mutate.txt:12-15` | V entries |
| MOUSE PATH: map_click_handler FUN_00476580 calls 4 in-band members + 004739a0 - a map click reaches the goal check with no pump | `evidence/m313_event_map.txt:11` + `evidence/m313_mutate.txt:10` | V |
| PUMPB ENTRY: FUN_005186b0 has 0 call/jmp refs and exactly ONE stored u32 (imm32 of `push 0x5186b0` at 0x51892d in FUN_00518820, from init FUN_00580260) | `evidence/m313_event_map.txt:20,21` + `evidence/m313_mutate.txt:22-24` | V census / INFERRED install |
| CLOSED by M314: the 'dialog-family' census and FUN_004d3f70's band calls (exactly 1 band member, FUN_0050cab0 x2); GOAL game-meaning still open (M310) | `evidence/m314_tour_family.txt` | V |
this stub governs: one line per claim. Acceptance `python3 -u scripts/m313_event_map.py` -> **21/21**, digest 5e14170de426d127, x2 identical; `scripts/m313_mutate.py` -> **23/23**.
## M314 - ROTATED VERBATIM to `docs/named-archive-b110-b26-m343-m314-b78-rows.md` (sha1 `47f2d5645cf9c6cb66595bd7c2a288aa8a6547f0`, 1324 B): (s282, STATIC, 27/27) — FUN_004c5d60 = the token-keyed tour/dialog dispatcher (pick (i'') CLOSED). One line per archived claim:
- DISPATCHER… [V]
- WRAPPERS 0x4c2e90/f00/f70/fe0 (112 B each)… [V (census) / INFERRED (clamp role)]
- RESULT HANDLERS 0x4c5c40/ca0/cf0… [V (bytes) / INFERRED (pane roles)]
- REGISTRATION… [V]
- TOUR DRIVERS 0x4c3050/0x4c32f0/0x4c3540/0x4c3760… [INFERRED (semantics)]
- PUMP CORRECTION… [V]
- path tokens: `docs/named-archive-m350-rows.md:7` `evidence/m314_tour_family.txt:1,2` `evidence/m314_mutate.txt:2,3,4` `evidence/m314_tour_family.txt:3,4` `evidence/m314_mutate.txt:5,6` `evidence/m314_tour_family.txt:5,6,7,8,9` `evidence/m314_mutate.txt:7,8,9,10,11,12,13` `evidence/m314_tour_family.txt:10,11` `evidence/m314_mutate.txt:14,15,16,17,25,26` `evidence/m314_tour_family.txt` `evidence/m314_tour_family.txt:12,13,14,15,16,17` `evidence/m314_mutate.txt:18,19,20,21,22,23,24,27,28` `scripts/m314_tour_family.py` `scripts/m314_mutate.py`

## M321 - ROTATED VERBATIM to `docs/named-archive-b61-rows.md` (sha1 `5abfe6de2d42e7416515f0bef44742fd6ad097ba`, 2019 B): (s297, hardened at review #324) - pick (vi) CLOSED: the 2 unnamed memo owners are base STATUS-ICON emitters; the arrival. One line per archived claim:
- FUN_004ee410 = base FOOD/POPULATION status emitter (7 `0x48f100` calls, sites pinned vs labels) vs FUN_004f41f0 = [V; MU13,MU19]
- 4 memo sites per M319, fed by `mov R,ds:0x68cbb0`, whole refresh PAIR in pinned order 10-11 B after the store (claim [V; MU1,MU2,MU7,M]
- ONE arrival predicate at 3 sites: per-write base identity `ds:0x8f0d60`, `je` pinned (targets + call on fall-through), [V; MU3,MU9,MU10,]
- field = base_array +56 (fold = 304*idx+0x95da10; 52-chain rival dies on the printed histogram 646 vs 565); bit 6's only [V; MU5,MU6,MU11,]
- OPEN: game nouns; 47 whole-dword field stores untraced to sources [lead]
- path tokens: `evidence/m329_scratchtree.txt:96-97` `evidence/m329_scratchtree.txt:87-101` `evidence/m321_mutate.txt:24`

## M328 - ROTATED VERBATIM to `docs/named-archive-s346-rows.md` (sha1 `86487c12e022349fdeae24a90f288ee056c54f9b`, 2296 B): (s304-chain2, STATIC 14/14, review #336 hardened) - 91c64c=turn-start ENERGY snapshot; 920434='multi' session flag; HURRY story closed. One line per archived claim:
- A: 4 hits 2W/2R dw abs, 0 exact/lane/lea seeds; 52065d (520540) := ENERGY[8380*arg]; debt-pay(520605) < snapshot < interest(520743 [V MU1-4,MU10,MU2]
- A reader=INFRASTRUCTURE warn: E<100 pinned (cmp 0x64/jge); formula DERIVED 11E-10A (forward eval); no sub in post-snapshot window  [V MU5-8,MU30,MU3]
- B: 634 hits 15W/133T/486R 237 owners 0 seeds; {0x14,1x1} all mov; sole 1=57ed04 FIRST STORE of 57ecf0 (prologue pinned); 512b40 pa [V MU9,MU11-13,MU]
- B entry=menu case4@580070/auto-start 5229b7; no DIRECT B writer in SP 57c550/load fns (helper reachability OPEN); every lifecycle  [V MU14-16,MU34,M]
- B uncarried: blob [91f750,+ce0) ends B-4; 17 reg-dest freads resolved (runtime/stack/imm-above-B, none cover); opener 'multi' && B [V MU17-20,MU23,M]
- ACCEPT 14/14 digest 030a6fc12e4a7cd7 x2 (`evidence/m328_hurry_globals.txt:85-86`,`_rerun.txt:85-86`); harness 38 mutants (37 score [V]
- OPEN: B noun INFERRED 'multi' (menu label script-driven; MULTIMENU 692018 no push); SP-path noun INFERRED (DIFFICULTY/USERULES str [lead]
- path tokens: `evidence/m328_hurry_globals.txt:2,35,39` `evidence/m328_hurry_globals.txt:36-38,44-45` `evidence/m328_hurry_globals.txt:7,34,40-41` `evidence/m328_hurry_globals.txt:42,46-47,69` `evidence/m328_hurry_globals.txt:43,48-67,68,70` `evidence/m328_mutate.txt:41-43` `evidence/m328_mutate_selftest.txt:7`

## M332 (s311-chain1, ROTATED VERBATIM to `docs/named-archive-m370-rows.md` sha1 `5c293b16399ed5bce80ea2b34142334bba1c8948`; the block's OPEN lead is ANSWERED by `## M370`) - `ds:0x985aec` is the RUNTIME MIRROR of the INI `Difficulty` pref; one line per claim.
- 68 refs = 4 store / 40 load / 24 cmp, cmp arms exactly {1,2,3,4}; scope: a store through a runtime-computed pointer is invisible to both scans - V (`:101` + G9.1 `:80-81`)
- store set exact {0x4ddcf1,0x57c5af,0x57c7b5,0x57f006}, every one a moffs `a3` - V (`:102`)
- 0x4ddcf1 has no fall-in; `jge` at 0x4ddb5a takes 0x5f1394's eax -> M308's UNATTRIBUTED CLOSED - V (`:103` + G9.2 `:82-83`)
- clean-copy map = 5 directions over 6 pairs, each pinned to site AND window; master -> runtime - V (`:104` + G9.4 `:87-93`)
- the pref table: 11 key-exclusive 6-arg reads in FUN_0058e7f0, an INJECTIVE name->field map, `Difficulty`@0x58e8a1 -> 0x92bde8@0x58e8c6 - V (`:105-107` + `:51-53`, `:68`, G9.5 `:94-97`)
- siblings named by the same map: 0x92bdf4 = `Map Type`, 0x92bdf8 = `Top Menu`, 0x92bdec = `Faction` - V (`:106-107`)
- RIVAL KILLED: 0x92bde8 is BOTH the end of the 4x0xd4 array at 0x92ba98 AND a scalar pref cell - V (`:108` + G9.6 `:98-100`)
- ACCEPT `PASS M332: 9/9` digest `d2691dc5abb39240` (`evidence/m332_difficulty_census.txt:110-111`); harness 20 scored + 1 NO-OP `a9a944201849d026` (`evidence/m332_mutate.txt:25`) - V
- OPEN, now ANSWERED by `## M370`: the other writers of the 0x92bde8..0x92bf14 block (11 cells, 43 stores, 32 non-loader); 0x5f1394's semantics stay chain-2's - lead

## M387 - ROTATED VERBATIM to `docs/named-archive-b110-m389-rows.md` (sha1 `55168c452a76b2a43b7e2b60f660e8705bb0ff2c`, 1022 B): (s342-c5, 11/11) — M380's last 2: arg7 gates the snapshot, not the store -> arg7==0 writes UNWRITTEN. **`PASS M387: 11/11`**.

- 27 stores to +0x94d448; 2 slot-sourced: 52b9c7<- -0x50, 52b9d0<- -0x4c [V MU10]
- one frame FUN_0052a720, CFG closed, 5 tables; 1W+1R per slot from the pair dword [V MU1 MU2 MU6 MU7 MU11 MU25]
- dominance fails; the witness needs msg>0x30 AND msg==0x16 [V MU12]
- [ebp+0x8] 7R/0W; pinned, only m=0x16 reaches the store; skipping paths = arg7==0 (0x52b1ee) or count==0 (0x52b88c, dead: 1 iteration) [V MU3 MU4 MU5 MU8 MU13 MU20 MU21 MU22 MU24]
- verdict: arg7!=0 PRESERVE / arg7==0 UNINIT (no arg7 ref at the store); 0 bit-0x20 -> M366 INF [V MU9 MU14 MU23]
- OPEN: a caller passing arg7==0 with msg 0x16? [OPEN]
- path tokens: `evidence/m387_last_two.txt:111` `evidence/m387_twice.txt:10` `evidence/m387_mutate.txt:24`

## M383 - ROTATED VERBATIM to `docs/named-archive-b110-m389-rows.md` (sha1 `d0af3073e8b734a6956e4a93371abbfdca465569`, 1064 B): (s341-c3, 9/9) — 0x94e48c = a per-UNIT military sum; 12 of M380's 14 rewrites resolve. **`PASS M383: 9/9`** 1d419b65323aec6c.

- addend = (OFF+ARM)*(FACTOR+6)>>3 added to the loaded FIELD @0x5579ea; 1 ADDer of 3 stores [V MU2-MU4 MU15 A2-A5]
- leaves read type rec 0x98ad88: +0x25 -> 0x92b950, +0x26 -> 0x92fd18, index 13*4 = 52*type [V MU5 MU6 MU17 A6]
- each callee indexes a BYTE 16*id table; the bases differ [V MU9 MU16 A6]
- sibling +0x1060 takes OFF alone, rate copied `mov eax,ecx` -> two inputs [V MU7 MU14 A7]
- per UNIT: [ebp-8] = 52*u, type word at unit+0xa [V MU8 A8]
- 23 PRESERVE / 2 DROP / 2 unknown of 27 over a CLOSED CFG; the 2 = stack copies whose writer does NOT dominate [V MU10-MU13 A9 A11 A12]
- M380's 14: 12 resolve PRESERVE, 0 new droppers [V MU11 A10]
- path tokens: `evidence/m383_composition.txt:154` `evidence/m383_mutate.txt:33` `evidence/m383_twice.txt:5`

## M381 - ROTATED VERBATIM to `docs/named-archive-b96-m381-rows.md` (sha1 `2be0cd0fd1355e78d1d835aab86313f7df7e8a79`, 2148 B): (s341-c3, 9/9) — bit 13 (`0x2000`) = a PEACE stamp with TWO setters; the strength leg is a strict `>` against the peer's own scalar. **. One line per archived claim:
- TWO setters, both in FUN_00502cd0, both `push 0x2000` -> `call FUN_00551a20`: 0x50393d and 0x506cf1 (call sites 0x503944 / 0x506cf8; 33 `push 0x2000` [`:3-12`] [V MU1 MU6 MU14]
- setter A guard: skip factions [ebp-8]/[ebp-4]; table byte +7 == esi; row([ebp-8],esi) & **0x1 PACT**; row([ebp-4],esi) **0x10 clear, 0x8 set** [`:24-63`] [V MU11]
- **the threshold = the peer's live value**: `cmp eax,DWORD PTR [edi]`@0x503936 / `jle 0x50396a`@0x503938 — strict `>`, NO immediate and NO mul/div in [`:101-110`] [V MU2 MU3 MU12]
- the left operand is faction ecx's OWN field: chain folds to **2095*ecx with no `add esi`**; of the host's 5 `add eax,esi`, only 0x5038f4/0x50390f [`:88-98`] [V MU4 MU8]
- setter B's only guard is `test BYTE [row(edi,esi)],0x10`@0x506cde / `jne`@0x506ce6 (1 jcc in the window) with no 0x94e48c operand: a [`:10-11`] [V MU13 MU15]
- both rows written: all 6 dword AND masks in FUN_00551a20 preserve bit 13; the unconditional tail ORs `edx,ebx` at 0x551be6/0x551c09 [`:116-119`] [V MU16 MU17]
- follow-on: if stat `+0x94f504+4*[ebp-4]` of esi has `0x800000`, `FUN_00531b0([ebp-4],esi,+3)` = attitude delta (`add ecx,esi`@0x5314dd into [`:67-72,:123-126`] [V MU5 MU18]
- readers (3-instruction load window, 6-instruction cross-check disclosed): **5 byte-form** `test ah,0x20` (0x54820d 0x5555a0 0x55563b 0x55572d [`:131-134`] [V MU7 MU10 MU19]
- path tokens: `evidence/m381_bit13_noun.txt:149` `evidence/m381_mutate.txt:22`

## M380 - ROTATED VERBATIM to `docs/named-archive-b101-m380-rows.md` (sha1 `a5aa9c60f6c927128dedc93d10d92809512f8874`, 1023 B): (s340-c3, 7/7) — 0x94e48c = MIGHTY/MEEK strength scalar; hub mode-3 refusal; 2/27 rel rewrites DO drop a stamp. **`PASS M380: 7/7`** `5dfd43. One line per archived claim:
- path tokens: `evidence/m380_diplo_power.txt:135` `evidence/m380_mutate.txt:23`

## M377 - ROTATED VERBATIM to `docs/named-archive-b105-m377-m340-rows.md` (sha1 `435c63dad138b94b2686a5cc6419387e057dc7e9`, 1339 B): (s339-c3, 8/8) — 0x8000/0x10000 are DEAL STAMPS: 0x8000 rides WAR (0x8010), 0x10000 the first-contact TRUCE (0x10004). **`PASS M377: 8/8`**. One line per archived claim:
- carriers: 0x8000 <- 0x8010 only @0x507d1a (host FUN_00507ce0, 80 B); 0x10000 <- 0x10004 @0x54d2e5/0x552680 (0x530640) + @0x5526b3 (FUN_005525d0 x2,
- 0x8000 UNCONDITIONAL: `test BYTE [pair],0x7` @0x507cff -> FUN_005076d0(a,b,-1) @0x507d0d -> 0x8010 @0x507d1a; 0 edges AND no entry->ret path skips
- 0x10000 needs player-bit(a), 0x920434!=0, player-bit(b), rel&0x8==0 (`and edx,0x8`@0x55261a def-use); such a bypass path exists — V MU6 MU13
- readers 0x8000 3 (`0x8020` @0x5380f2/0x541c5c + byte+1 @0x53bbed), M375's "1" RETRACTED; 0x10000 1 direct + 2 lift — V MU8 MU9 MU18 (`:56-61`)
- 0x53bbed (host FUN_0053bb90, only caller FUN_00545c50@0x545d4a) compares the 0x94e48c pair scalars on the bit-set path @0x53bc1c, skip zeroes the
- NOUNS INF: 0x8000 'war declared'; 0x10000 'truce never negotiated'.
- path tokens: `evidence/m377_companion_bits.txt:98` `evidence/m377_mutate.txt:20`

## M375 - ROTATED VERBATIM to `docs/named-archive-b100-m375-m359-m356-rows.md` (sha1 `83b8b2cbd005f77106a93049e318ddbe1e75fc4a`, 1850 B): (s338-c3, STATIC 8/8) — the five bits B36 left unnamed are DEAL-PROTOCOL terms; 0x40 owns a 50-tick cell. One line per archived claim:
- +0 dword: 658 refs = 378 test/253 load/**27 stores**; byte literals only +0/+1; 45 DWORD tests carry bits 16-31 [V MU1 A2]
- readers: 0x800000 -> 0x53f863 only; 0x8000 -> **byte +1** `[..+0x94d449],0x80` @0x53bbed (a `94d448` grep misses it); 0x40 -> 0x50 [V MU2 MU3 A2]
- set vocab (94 calls, 76 push-run + 18 via-jcc): 0x800000 only as the bare mask (3x); 0x8000 only 0x8010; 0x10000 only 0x10004; 0x1 [V MU4 MU9]
- **0x40 = the only armed bit**: 4/4 stores that leave it set write `0x94d4c8=0x32` (50); upkeep 0x5552b6 decrements and clears 0x40 [V MU5 MU6 A3]
- **0x800000 = 'TREATY ON'**: a request with no 0x17 bit survives, any status write clears bit 23 @0x551b98/0x551bbf, tail OR cannot [V MU7 A1]
- anchors: 9 mask+string pairs — 0x800000 TREATY ON, 0x1000000 TREATY OFF, 0x40 SET TREATY [V MU8]
- 0x100000 set once at the tail of FUN_0053f9f0, the unit sweep (stride 0x34) that expels b's units [V MU9]
- 13 diplomacy ids contain NONE of the five (M367 anchors re-checked by delta) [V MU13]
- NOUNS (the words themselves, not the bytes): 0x800000 'TREATY ON'; 0x40 'SET TREATY'+50-tick window; 0x100000 eviction grievance;  [INF]
- path tokens: `scripts/m375_relation_bits.py` `evidence/m375_relation_bits.txt:88` `evidence/m375_twice.txt:4` `evidence/m375_mutate.txt:16`

## M372 (s337-c3 SEMAPHORE 8/8). ACCEPT `scripts/m372_semaphore_cell.py` -> **`PASS M372: 8/8`** `b699a30c05573575` (`evidence/m372_semaphore_cell.txt:89`); harness **20/20, cov 8/8** (`evidence/m372_mutate.txt:34`).
| 8 refs text==byte; 5 STORE/3 READ; 4 stores `x&0x1800000`, 0 shifts | `:19,:55` | V MU7 A1 A2 |
| BINARY string: 0x58f030 flag=1 loops 31..0 min 8; emulation == INI `Semaphore=00000000` | `:28` | V MU1 MU2 A3 |
| parse: 5 base-2 / 6 base-16 (0x628720/0x62876b); counts GATED; round-trip | `:46` | V MU3 MU13 A4 |
| NOT packed: restore clears ~0x1800000 then ORs the cell; bits stay 23/24 | `:55` | V MU4 MU5 MU6 MU11 A5 |
| "Semaphore": 2 image-wide strings, referenced once (push); 0 data pointers | `:62` | V MU2 MU12 |
| bit23 0x59ef11+0x5a1446, bit24 0x5a1150; owners 59ec90/5a0fa0 GATED | `:71` | V MU4 MU8 MU9 |
| 0x92bdf0: 0 refs; 0 address dwords unaligned or aligned | `:78` | V MU10 A6 |
| OPEN: the bits' NOUNS; 4dc77c/57cb1e=zero | - | INF |

## M370 - ROTATED VERBATIM to `docs/named-archive-p58-ans-m374-m336-rows.md` (sha1 `2c4be7505d696682f101c5c5e1d61bfd48252706`, 973 B): (s336-c3, x6, STATIC 19/19). ACCEPT `python3 -u scripts/m370_pref_writers.py` -> **`PASS M370: 19/19`** `2fa7ea3c1bf7439. One line per archived claim:
- 85 refs = 43 STORE/39 READ/3 BOUND; (site,cell) text==bytes [V MU1 MU2 MU8]
- 11 cells named BOTH sides (diff VAs): Difficulty Faction Map [V MU3 MU4 MU5]
- 32 non-loader stores, 13 fns: 12 copy 0x985a** bitmaps, 5 fl [V MU9 MU14 MU15 MU18]
- RIVALS: 11 cells, 32 extra writers, 0x92bde8=2; 0x92bdfc CMP [V MU7 MU10 MU16]
- INF: 0x92bf0c serialises as `Semaphore` but is always `x&0x1 [INF]
- path tokens: `evidence/m370_pref_writers.txt:197` `evidence/m370_mutate.txt:30`

## M331 - ROTATED VERBATIM to `docs/named-archive-b54-b17-rows.md` (sha1 `3fa12337ccf4252396e8717de6dafb57f79cc244`, 1458 B): (s310-chain2, STATIC 14/14, review #345 hardened) - block+2fc/+308 = upkeep INCOME siblings. One line per archived claim:
- census 23→10(3W/7R)/7→4(2W/2R) STRIDE; feeders 4eacd9/4f5cb0; excl facprof+2fc×3, 997b20 heap, loade [V MU1,2,5,6,10,1]
- +2fc: phase-1 clamp(base_rec+0xd4,0,99999); owner spill-chain measured; interest +4ec %/100 bit14, f [V MU3,4,9,11,26,]
- +308: per owned base Σ 8f0d40[k−1], k≠owner, +c0-gated; caller loop-index law; E+=base_rec+fc [V MU6,7,8,27,38,]
- +310:=+2fc; +30c:=+308−300+2fc: liveness+no-mid-branch V, save 8/8 corroborates; caps MIN(E/2,100net [V MU12-16,24,25,]
- readers 522b70/531df0/45a920/40e720-heap; carry; turnfn 0blk; reset 59ec90; scanners ALL-mnemonic+im [V MU17-20,28,32,]
- ACCEPT 14/14 digest 442270fd57be2b62 x2 (`evidence/m331_ledger_census.txt:90-91`, [V]
- OPEN: income nouns; 4e9880; 8f0d40 law; +c0/+304; cap action; 920754 [lead]
- path tokens: `evidence/m331_ledger_census.txt:36-37,54,87` `evidence/m331_ledger_census.txt:59,65` `evidence/m331_ledger_census.txt:62` `evidence/m331_ledger_census.txt:68,70,72` `evidence/m331_ledger_census.txt:74,76` `evidence/m331_ledger_census_rerun.txt:90-91` `evidence/m331_mutate.txt:48-50` `evidence/m331_mutate_selftest.txt:6`

## M330 — VERBATIM at `docs/named-archive-m388-rows.md` (sha1 `8d7e818c0ec09da5`, 1134 B); this stub governs.
## M326 — VERBATIM at `docs/named-archive-m362-rows.md` (sha1 `b35a213c4a689285`, 550 B)
## M325 - ROTATED VERBATIM to `docs/named-archive-b85-m325-rows.md` (sha1 `1c76bf73396a6c996eed85e9829a706219a3b38c`, 1395 B): (s299-chain2) - block+220=faction ENERGY; turnfn writes none; MIN feed (M324 MAX retracted). One line per archived claim:
- 234 disp hits (54W/180R; 0 ABS/+220/sub) +30seeds->20regW/7regR; 74sites/34owners; 45P/29U [V MU2-4/14-17/20/22/29/30; M326 subreg-fix: 29 labels BLKCONST->STRIDE, pins/totals unchanged (`evidence/m326_block224_census.txt:32`, `evidence/m326_m325_seedcheck.txt:4`)]
- 51f320: 16 st/0 str/0 blk; ROUND@51f53c YEAR@51f54f [V MU1/20/21]
- ENERGY: EDITORENERGY@68c938: field<-g999fa4@4e0336; caps 9999999/999999999/99999, -1000@5085c0, reset0@59eef3 [V MU5-8/23/26/27]
- MIN derived (jle-skip@44262b); g999fa4=cheat-chain value (parse INFERRED); EDITORYEAR 4e0350 round=max(1,·-2100); **g999fa4 is element 0 of a [V MU9-13/18/22/25/28; M353 MU2/MU10]
- save blkA@32c [10,28,112,69,229,60,102,37] <2100; R1-3 DEAD [V MU18/19/20/25]
- ACCEPT 8/8 digest a623181d7fb68263 x2 (`:297`); 30/30 (1 NO-OP) digest 97c193e12593c95e (`evidence/m325_mutate.txt:34`); ST 4/4 [V]
- OPEN: ~~+224~~ ANSWERED M326; ~~+300~~ ANSWERED M330; MIN consumers; 920774; 519b00; 673b60; T9 [lead]
- path tokens: `evidence/m325_block220_census.txt:289-291` `evidence/m353_numeric_band.txt:76`

## M324 - ROTATED VERBATIM to `docs/named-archive-b110-b26-m343-m314-b78-rows.md` (sha1 `445901c4ebe708bb20b9c664fa02905fadbe9613`, 1381 B): (s296-chain2, STATIC 8/8) - ROUND RAW-carry; re-derive DEAD. One line per archived claim:
- hdr RW 59688a/596883->985ab8 sz31c; ROUND=blob+44 YEAR+48; sole imm carrier (heap decl) [V MU1/MU2/MU3/MU24]
- blk+220 8/8: 596a91->94d430 sz105e0=8*20bc; fac1436 596ed6->927590 sz2ce0 [V MU4/MU4b/MU5]
- pfx12; @50=50 @54=2150 @44=67 @48=18 @310=9; sha=M302 [V MU8/MU9]
- g999fa4 W={442642,626fd7}; fold [this+a24]*20bc+[94d650] ~~MAX~~ **MIN** (jle skips store; direction RETRACTED by M325 G6); uncarried; 0call/0AT; [V MU6/MU14/MU16/MU21; M325 MU9-13; M353 MU2/MU10]
- direct closure 440, 0 writers; 4e0350 callers {514ecf,517e3a} out; mode0; entry-first; M272 inv9 [V MU7/MU20/MU22]
- R1/R2 DEAD; esi0@5a0fd3 [V MU7/MU8/MU17/MU19]
- ACCEPT 8/8 digest 700b4133f62bd714 x2 (`:100`,`_rerun.txt:100`); 28/28+1 5c3fa2bceb490009 (`m324_mutate.txt:29-30`) [V]
- OPEN: ~~block+220 noun~~ ANSWERED M325 (ENERGY); ~~g999fa4 noun~~ cheat number M325 (64c360 thunk body open); feed arrival (.rdata 0x673b60 entry, [lead]
- path tokens: `evidence/m324_save_carry.txt:82-83,63` `evidence/m353_numeric_band.txt:76,84`

## M323 (s295-chain2, STATIC, 13/13, 31/31+1) - ds:0x985afc=ROUND counter; year=round+2100
  — VERBATIM at `docs/named-archive-m364-rows.md` (sha1 `6f3921b1931b`, 1256 B); this stub governs.


## M320 - ROTATED VERBATIM to `docs/named-archive-b110-m389-rows.md` (sha1 `662f279e27a85a7a5b6f784ca40cef5898d4da61`, 1020 B): (s294-chain2, STATIC, 12/12, 26/26+1) - siblings: 128-region ladder, 512 arrays, reset/rebuild.

- LADDER 9x128 +1078..+1878: reset 59efeb-59f01d, init 51dcb8-51dd03 [V MU3/MU4/MU12/MU14/MU16]
- 512: byte 854/a54, word c54; cmp 0x200, 8380*blk+2*i, gated 985afc==0 [V MU5/MU20/MU24]
- COUNTERS +1478/+1678/+1778 @51df3d+; +1578 faction-count, blks 1..7 [V MU6/MU17/MU19/MU24]
- RESET FUN_0059ec90: 114 W/RW, 92 offs; callers x3; magic 0xdfbe41 +1d0 [V MU7/MU15/MU18]
- TAIL +2038..20bc: 31 dw, 0x84%16=4; rival DEAD [V MU10]
- FLAGWORD +0; CROSS GOAL 65/SITE 17; BLIND 61/3293 [V MU2/MU8/MU9/MU22]
- ACCEPT 12/12 digest 12e247bdbc0f77ef (`evidence/m320_sibling_census.txt:418`); mutate 26/26 digest 0d18a3d23b3e94b4 (`evidence/m320_mutate.txt:27`) [V]
- OPEN: game nouns; 985afc; dfbe41; tail; save-carry [lead]
- path tokens: `evidence/m320_sibling_census.txt:409-410`

## M319 (s293, STATIC, zero box; 7/7 + 14/14 scored + 1 NO-OP + selftest 4/4) - pick (v) CLOSED: the 8 unguarded memo sites are NOT guarded by their callers - ROTATED VERBATIM to `docs/named-archive-m378-rows.md` (sha1 `520c00d79bb0306c52ea9b7c8af4ad803d267e7c`); one line per claim with the same conf/mutants and full `path:line`, plus `archive:<line>` for the verbatim row.
- 6 memo read/test insns in 5 fns; readers(5) subset writers(15) - V (MU3,MU4,MU10,MU11) - `evidence/m319_guard_hoist.txt:67-68` G2/G5 - archive:21
- 8 unguarded sites -> 4 owners / 8 callers; only 1 caller reads, and it owns a guarded site - V (MU2,MU3,MU5,MU10-MU13) - :69 G3 - archive:22
- not dead, no memo-gated arrival: 9 arrivals, 0/9 under a memo test - V (MU2,MU3,MU5,MU6,MU10-MU12,MU14) - :70-71 G4/G6 - archive:23
- classifier not blind: memo-direct / memo-copy kinds pinned per address - V (MU1-MU3,MU5,MU7,MU9,MU11,MU13,MU15) - :72 G7 - archive:24
- pair law ordered: `call 0x4e8d60` precedes `call 0x4e78e0` - V (MU1,MU2,MU7) - :15 G1 - archive:25
- thunk-following measured inert here (harness NO-OP) - V (harness measurement) - MU8 `evidence/m319_mutate.txt:9` - archive:26
- ACCEPT 7/7 digest `fb4e802dac1995a2`, 3 runs byte-identical - V - as cited - archive:27
- review #317: the squash title's `459f47e3178f439d` is the PRE-review harness - lead - - - archive:28
- OPEN: what gates the 8 (M321 closed the 0x38/0x40 leg) - lead - - - archive:29

## M318 — VERBATIM at `docs/named-archive-m371-rows.md` (sha1 `3f2a4dfaf04a31685049d1e5864f516f48435e09`, 2070 B); this stub governs: the selection-REFRESH PAIR = FUN_004e8d60 (selected-base unit-support census) then FUN_004e78e0 (pane refresh)

## M317 - ROTATED VERBATIM to `docs/named-archive-b61-rows.md` (sha1 `acffc6ff5558b5845773046b2b9e07274247c9a0`, 2082 B): (s288, STATIC, zero box; 22/22+1 NO-OP post-review) - pick (iii') ANSWERED: FUN_00556690(faction) = per-faction AI STRAT. One line per archived claim:
- CONTEXT: 1 arg=faction; callers 0x52094f (upkeep FUN_005208f0: 005551e0->ENGINE->005a1ad0, 985ae8 bits 1/8 gate, [V]
- ISSUE: 7 AddGoal, owner=-1 x7, block=faction (6/7 direct [ebp+8]); d2@556820(p2)+556aed(p4), s3@556831(p2), a0@55698e(p [V]
- CANCEL: remover c8@559809 (p1,p2 from band+4/+8); knockout@559e8e arg=faction; 56d890@5597a5 (1 local arg) [V]
- SHAPE: 605 jcc (18 global-fed), 44 back-edges, 1 ret, 0 indirect; walks base 130 x5 / block 20bc x2 / goal 10 x1 / [V]
- OUTPUTS: 358 stores = 239 stack + 2 direct (8f0d34 distance) + 104 global-disp (40 arrays: eda8 M250 FULL-insn pin, [V]
- ACCEPT: `m317_engine_decides.py` twice-equal digest 5263767ee3bf4bba (`:223`); `m317_mutate.py` 22/22+1 NO-OP digest [V]
- REVIEW #309 (5 P2 accepted): per-push arg trace + clobber-stop (old trace mis-decoded n6's p2/prio); M250 full-insn [V]
- OPEN: kind game-words a/d/s/n/c (consumer side); 30/31 mission bytes; 692184 (map-width candidate, INFERRED from the [lead]
- path tokens: `evidence/m317_engine_decides.txt:198-201` `evidence/m317_mutate.txt:26` `evidence/m317_mutate.txt:17-25`

## M316 (s286) — FULL rows VERBATIM at `docs/named-archive-m393-m316-rows.md` (sha1 `35d77e68a4d7e961e64a8f51f66c2fdc2a02c496`, 3408 B) — `FUN_0056d350` = the A/I pair; this stub governs.


## M315 - ROTATED VERBATIM to `docs/named-archive-b89-m315-rows.md` (sha1 `2bbdc79af43cc73dedc882de63b783012bafdf37`, 2281 B): (s284, STATIC, zero box; mutation-tested 29/29 post-review) - pick (ii) CLOSED: `ds:0x68cbb4` is the REFRESH MEMO of the record-selection chain. One line per archived claim:
- path tokens: `docs/named-archive-m333-rows.md:56` `scripts/m333_named_rotate2.py` `evidence/m319_guard_hoist.txt:69-71` `scripts/m315_bb4_census.py` `scripts/m315_bb4_mutate.py`

## B25 - ROTATED VERBATIM to `docs/named-archive-b92-rows.md` (sha1 `1df561da73c3b4c7556293d53bae5735cf347d32`, 3092 B): (ROTATED by s329) - MERGED s295 as #319 -> 1556ce9: the MOVE leg made PERSISTENT (sim/composedmove.py). FULL TABLE VERBATIM at `docs/named-a. One line per archived claim:
- **THE LAW IS BYTE-LEVEL CARRY**: 4/4 rounds the container READ differs from the writer's last WRITE only by the falsifier's own by [V MU2/MU10/MU14/]
- an image-only poison of record 0 at round 1 shifts its trajectory 39 mod 64 into the FINAL container ([19,42] vs clean [44,42]), 0 [V MU1/MU7]
- the save's grid is 64x64 (`decode_save --sections`, 90,112 = 64*64*22) vs `planet.MP` 80x80: 37 records land out of the container, [V MU8/MU12/MU13]
- **THE TILE TEST IS NOT THE DECODER**: raw `tile >= width` and `sim/save._unit_ok` differ in 8/44 probes - exactly the records the  [V MU12/MU16 (arc]
- footprint == move law: 67 unit bytes == 67 tiles written/round at record offset +0 (x only), + 1 modeled header byte/round (year 2 [V MU3/MU4/MU5]
- rivals/controls: nowrite 0 unit bytes, lift 0 + year frozen 2150, budget3 1 accept/round; mpwidth and wrapskip COINCIDENT here (ma [V MU4/MU5/MU6]
- ACCEPT `python3 -u -m sim.selftest --b25` -> **PASS B25: 9/9**, anchor **901a286332960a10**, 2 runs byte-identical and identical t [V MU1-MU16]
- UNMODELED: MP/spent never crosses the container; y never moves (dy=0) so the y-bound law is unexercised; no blocking/ZOC/terrain r [lead]
- path tokens: `evidence/b25_selftest.txt:40-43`

## B26 - ROTATED VERBATIM to `docs/named-archive-b110-b26-m343-m314-b78-rows.md` (sha1 `db8b6629a6ed3638aebfbc37f5c8a89b4e23e257`, 1003 B): (s299 BUILD + PR #328 review remediation; settled, ROTATED by s324-chain2) — the composed run crosses a SAVE/LOAD boundary: the container is LOADED. One line per archived claim:
- the boundary is a fresh decode checked against an independent second parse: 69/69 unit tiles and 20/20 base records field-wise [V (archived row 1)]
- UNMODELED / OPEN (B26's own): the non-carry is measured on ONE mid-gesture configuration; in-progress turn state beyond the budget not modeled; [lead]
- path tokens: `docs/named-archive-b26-governing.md` `docs/named-archive-b26-rows.md`

## M327 - ROTATED VERBATIM to `docs/named-archive-b48-m327-rows.md` (sha1 `1cc27949f5e62ace0322cfd52d27b2dfe3dacc55`, 3425 B): a unit record's `+10` is its SIGNED TYPE INDEX into the save's own 512x52-B type array (s304/s305 STATIC). One line per archived claim:
- `.text`: 659 chains `movsx [<base>+0x933282]` → ×0x34 → `+0x98ad88` (774 `+10` word refs, 116 funcs); pinned `0x4bdec4-0x4bded4` a [V; MU1-3, MU17]
- 67 recs = 42 band-0 + 25 with `+10` ∈ {128,130,131,256,320,321,322,323}; **25/25 owner(+14) == `+10`//64**; 0/67 out-of-grid; repl [V; MU6-8, MU11, MU16, MU18]
- **32/512 slots named = 14 band-0 + 18 faction designs**, per band == M80's live census minus 324/325 (its own creations); 67/67 re [V / INFERRED (names); MU9, MU12, MU15, M]
- the coord exemption is **ours, not the game's**: `0x5ab320` (90 insns, 9 jumps) has **0 branches on the entry path to the `+0`/`+2 [V; MU4, MU5, MU19]
- the only save where it bites is **our own poke** `m113map` = `m54b_clean` + 20 markers `0xc0de0001..14`, stride 128 from 222000; 1 [V; MU10, MU13, MU14]
- rivals measured: R1 0-based page covers 0..34 too, so bounds do NOT discriminate — it dies on the decoded const -5; R2 a coherent  [V MU2,MU3,MU4,MU11]
- **RETRACTED IN PLACE**: `sim/save.py:53` + `_unit_ok`'s docstring (comments only — `--b26` 10/10 `ae43e0ab9c8cfc3d`, `--b25` 9/9 ` [V; MU4/MU19 (guarded-store rival), MU6/M]
- OPEN: what `+0x2d` means; what the game validates on LOAD; `m112poke.SAV` is a byte-copy of `m54b_clean.SAV` (4 saves = 3 states) [lead]
- tokens: `evidence/m327_mutate.txt:29` `evidence/m327_typeband_census.txt:769` `scripts/m327_mutate.py` `scripts/m327_typeband_census.py` `sim/save.py:53`

## M329 - ROTATED VERBATIM to `docs/named-archive-p29-rows.md` (sha1 `b8ba260e42db4957be2ee907f914e75284ea6f1b`, 2070 B): (s307, pick (viii), STATIC, zero box; ACCEPT `python3 -u scripts/m329_scratchtree.py` -> 13/13, digest `757e40a7ed04abda. One line per archived claim:
- # [conf]
- `FUN_0041a8f0` (1,403 B) is a thiscall member of the widget singleton `0x6a9480` (`mov [V]
- exactly 4 direct `e8` call sites / 4 owners (`0x41e3bd`, `0x49b306`, `0x4a9e0e`, +1) [V]
- naming basis: the only `push imm32>=0x400000` in frame = `0x6899ec`='GOVOPTIONS' [V]
- 3 chains in the frame fold to stride 304 = the own-faction base array `304*idx+0x95da10` [V]
- `ds:0x99aa38` = the pack staging dword: 20 stores, 19 legs, 19 distinct record masks [V]
- write-back: of the 19 legs, 11 resolve to a direct `or mask @addr` on the record [V]
- `0x94d600`-field census: exactly 8 refs, 3 writers (2 textual forms of one site) [V]
- `[rec+0x38]` bit `0x40` = the ARRIVAL test @`0x41ade4`, after the publish, arg==0 phase [V]
- 6 rivals refuted on the printed numbers (free function / cursor-driven / unit array / [V]
- mutant sets MEASURED (`M329_MUT_MEASURE=1`): 25 scored + 1 NO-OP, every gate covered [V]
- OPEN: what the 19 record bits MEAN (4 published, 15 stay); who fills the scratch [OPEN]
- REVIEW meta: this rotation family (`m329_named_rotate*.py`) already moved two settled [meta]
- REVIEW box time: ZERO - everything is `scratch/m574/text.txt` + `ghidra_out/index.csv` [meta]
- path tokens: `scripts/m329_mutate.py` `docs/named-archive-m329-rows.md:5` `evidence/m329_` `docs/named-archive-m329-rows.md`

## B27 (s309 BUILD, zero box) - ROTATED VERBATIM to `docs/named-archive-b27-rows.md` (sha1 `c327508bcd76be48c18eb6cb3a59c48819082acb`): the ENERGY round EXECUTABLE and CARRIED (`sim/energy.py` = the law, `sim/composedenergy.py` = the run; spine §B27). One line per claim; `:N` = a line of `evidence/b27_selftest.txt`.
- THE CONTAINER CARRIES THE LEDGER: ENERGY `[10,28,112,69,229,60,102,37]`, `+300 [0,1,1,0,1,0,1,1]`, `+224` all 0, both offset tables == the M325/M326/M330 censuses' printed rows - V; MU8 MU9 (`:14-18`, gate `:70`)
- THE LEDGER LAW holds 8/8 + 8/8 predicted through `sim.energy.ledger`; three rivals 1/3/1 of 8 - V; MU1 MU2 (`:20-21`, gate `:71`)
- REFUND = `trunc(k*spend/3)` residue kept: sweep 40,002 cases 0 violations, k-table `[0,0,0,0,1,2,2,2,2,2]` from the switch tuples, both rivals measured AND the branch shape gated - V; MU5 MU16, MU3 MU4 redden G5 (`:23-25`, gates `:73` `:74`)
- THE ORDERING IS A NUMBER: snapshot == post-settle clamped pool 3/3 discriminating; both legs MEASURED INERT 0/8, not a stub (still 0/8 at k=1/k=2) - V; MU6 MU7 (`:26-32` `:36`, gate `:75`)
- B4 REUSE not fork: 3 replay gates green in-process; post-found row reproduces through THIS pipeline; RETRACTED s309 F6: the flat 12-round idle 12/12 is a legs-zero consistency print, it gates nothing - V; MU3 MU4 (`:33` `:35-38`, gate `:72`)
- THE WRITER MODELS BLOCK A FOR THE FIRST TIME: identity True, 40 spans, 9 bytes differ, 0 outside modeled spans, carry violations all 0 per round - V; MU10 MU11 (`:55-59`, gate `:76`)
- FALSIFIER +77 on faction 4 reaches the container for faction 4 alone; the ledger-keeping smuggler is blind, counted poisoned 1 vs 0 - V; MU12 MU13 (`:60-61`, gate `:77`)
- ACCEPT `python3 -u -m sim.selftest --b27` -> **PASS B27: 10/10** (2 runs identical), harness **17/17** `181d99d9ac000044`, NO-OP `[]`, `--selftest` 4/4 - V; MU1-MU17 (`:56` `:79`, `b27_mutate.txt:18-22`)
- UNMODELED: `+2fc/+308/+3f8` entry-zeroed, mid-round writer OPEN (M330); income-vs-feeder order unpinned; 48 rows computed, 13 printed - lead (spine §B27, `:54`)
## M333 (s314, STATIC, zero box) - ROTATED VERBATIM to `docs/named-archive-b33-rows.md` (sha1 `be87f76187588fde4268db6355ba93f44eacc0cd`): the 34 feeder slots `0x984d48+48*item` - the slot NOUN = a facility the base HAS; bit5 of faction block+0 is a CARRIED HALF-UNIT exclusive to FUN_004f47f0. This stub governs, one line per claim.
- ACCEPT `scripts/m333_feeder_slot_census.py` 8/8 `70376694feec5815`; harness 18/18 `dee04978a5b5dd09`; selftest 6/6 (`evidence/m333_feeder_slot_census.txt:58-59`, `evidence/m333_mutate.txt:20-21`).
- G1+G7 (MU1/MU2/MU5/MU6/MU14/ME1): the loop counter `esi` IS the item id; the top test skips 35..38, the back-edge charges 1..34; the x48 fold is SHAPE-pinned.
- G3 (MU8/MU12/ME1): a slot is charged only when its bitmap bit is set - and the bit is the mapper's mask for THIS item, so the slot noun is a facility the base HAS.
- G4 (MU3/MU4/MU10/MU13/ME2): bit5 of `block[owner]+0` is a CARRIED HALF-UNIT, added to the cost; `sar 1` is the charge and the parity is written back.
- G5+RIVAL-R2 (MU3/MU4/ME2/ME3): FUN_004f47f0 is the ONLY function reading AND writing bit5 of a block+0 value.
- G6 (MU7/MU11): `ds:0x985ba0` has no writer in .text (noun INFERRED); QUALIFIED by B28 - the dword IS carried (save header 244, `-1`) so the halving is measured INERT.
- G2 (MU9/ME1): FUN_004f4760(item, faction) is the SAME law standalone.
- OPEN LEAD: the removal path (`0x4f49b6`, bit-clear `0x4f49e1`, 3 stores `block+0x220`) - pick (x7).
## M334 - ROTATED VERBATIM to `docs/named-archive-b97-m334-rows.md` (sha1 `1ab7062910e1c4999b38c3532e53f9697ffab0bf`, 1757 B): (s316-chain2, STATIC, zero box) - FUN_004f47f0's upkeep-FAILURE branch = a DIFFICULTY-GATED AUTO-SELL of one facility; ENERGY is ASSIGNED the price. One line per archived claim:
- path tokens: `docs/named-archive-m32-m84e.md:268` `docs/named-archive-b29-rows.md:5` `evidence/m334_powershort_census.txt:4-10` `scripts/m334_powershort_census.py` `evidence/m334_mutate.txt:47-49`

## B28 - ROTATED VERBATIM to `docs/named-archive-b83-rows.md` (sha1 `151d01022765ab8868bf9e7ce322718b11a883c6`, 2354 B): (s316 BUILD, zero box) — the UPKEEP FEEDER made EXECUTABLE on the save's OWN base records; the CARRIED HALF-UNIT becomes a modeled block-A field. One line per archived claim:
- `ds:0x985ba0` is CARRIED in the save's state header (file offset 244) and reads -1 in m54b_clean; the 4f48dc sign skip fires and the halving runs 0 [V MU6]
- the container's own `+300` octet is the executable feeder's full-price total 8/8; the no-list rival's exact 7/8 and its single miss `[own_player=3]` [V MU5/MU9/MU10/ME3]
- bounds are the PARSED immediates 1 / 0x22 / 0x27: VISITS 1..38, CHARGES 1..34, upkeep dword at row+0x10 [V MU4/ME2]
- charged only when the bit is set in the base's own `+0x8c` bitmap (18/18); ids 32..38 inert here (0/18 in `+0x90..+0x93`, 14/18 control windows [V MU5/MU9/ME6; bitmap WIDTH past `+0x8f` OPEN]
- charge = `trunc((cost+carry)/2)` (cdq/sub/sar, not a shift), parity written back into bit5; full-price leaves the carry [V MU1/MU2/MU3/MU8]
- FIXTURE-ONLY persistence: no carry written by the save's own run; honest run touches `[]` and rewrites bit5 unchanged [V MU3/MU7/MU8/MU11/MU12/ME4/ME5 (fixture-only)]
- the NOUN of `ds:0x985ba0`; `ebx` == the charged base's owner [INFERRED]
- path tokens: `sim/feeder.py` `sim/composedfeeder.py` `evidence/b28_feeder_exec.txt:9` `scripts/b28_mutate.py` `evidence/b28_mutate.txt:20-23` `docs/named-archive-b28-feeder-rows.md` `evidence/b28_feeder_exec.txt:5`

## M335 - ROTATED VERBATIM to `docs/named-archive-b114-rows.md` (sha1 `4176fd191dc2d6c02b6f90eaa301637f547d9a03`, 321 B): (s317-chain2, pick (x6), STATIC 7/7) — the difficulty LADDER: `ds:0x985aec` indexes alpha.txt's six `#DIFF` names; claims:
- path tokens: `docs/named-archive-m387-m335-rows.md`

## M337 - ROTATED VERBATIM to `docs/named-archive-b110-b26-m343-m314-b78-rows.md` (sha1 `74d113d094c19acae1584d99ac8f0f80a65c5d7a`, 1254 B): (s318-chain1, x8, STATIC 8/8) — item table row order = alpha `#FACILITIES` FILE order (rec i = alpha row i-1). One line per archived claim:
- fact [status]
- `0x984d48` = `0x984d38`+`0x10`: fold `esi*3<<4` + `[eax+0x984d48]` reads rec idx's upkeep [V]
- loader 0x57a7ef..0x57a899 opens FACILITIES (0x691ccc, 0x5ea431) [V]
- the same loop writes recs 1..71 (`esi=0x984d74`=rec1+0xc, +0x30, end `0x985ac4`=rec72+0xc), rec 0 untouched; 1 line-read + 1 record step per iter => [V]
- rec i == alpha row i-1: 6-vs-11 branch at rec 39 == alpha's first 11-token row (idx 38, alpha.txt:629) [V]
- one token per comma (`0x5ea985`); stores `+00,+0c,+10,+14,+18,+04,+18,+1c,+2c,+24,+28,+20` — supersedes M53i's +0x20/+0x28 (swapped) [V]
- "39" = consumers' bound (`cmp esi,0x27` @0x4f4a35), array ends rec 72; projects are this loop's (`jl` 0x57a866 skips 5 trailing stores) [V]
- OPEN: a non-UI writer putting 6+ into `0x8f0c11`/`0x985aec` (the inclusive clamp would index `0x94d2c4`, outside the table); FUN_0060c555's API; [lead]

## M336 - ROTATED VERBATIM to `docs/named-archive-p58-ans-m374-m336-rows.md` (sha1 `dd260032c670c353d7a469522f72253c7c25ff9a`, 1081 B): (s318-chain2, STATIC 7/7) — `0x8f0090` = the DIFFICULTY byte of RECORD 1 (stride 0x176, frame `0x8eff18`); one UNCLAMPED. One line per archived claim:
- ADDRESS census (3 forms; residue): loads at +2 = {0x486788} [V MU1,MU4,MU9,MU14]
- TARGET=FRAME+0x176+2; end `0x8f0ac8`; rec-1 ptr `0x8f008e` @ [V MU2,MU5]
- chain: k=[ebp-0x8] (0x4865dc/5f5/77c) -> +1 -> imul 0x176 -> [V MU3,MU13]
- walk stride `add eax,0x176` (0x4e24ab), 8 iters, iter 1 = TA [V MU8,MU11]
- base/end READ 0x57ac74/0x57ac88 = 6 rows; only clamp 0x486f3 [V MU6,MU7,MU10,MU12]
- OPEN: FUN_0058e7f0 >=6? — ANSWERED by `## M340`: ADMITTED ve [lead]
- path tokens: `evidence/m336_cell090_consumer.txt:1`

## B29 - ROTATED VERBATIM to `docs/named-archive-b86-b29-rows.md` (sha1 `ce6649199802bff6e22a1a40ceaf8af47e3d0d8c`, 1319 B): (s319 BUILD, zero box) — ITEM TABLE DERIVED from alpha through M337's LOADER LAW (`sim/itemtable.py`): `ALPHA_SHIFT=1` becomes a measured consequence. One line per archived claim:
- window == census: 72 recs, branch 39, widths 42/2/27 (`:77`) — V MU2.
- derived == sim table 38/38 name+upkeep; shift-0 differs 22 by value / 38 by
- five pinned 5/5, raw 3 / disabled 2 == 0x744f28; at-index rival 0/5 by name
- four DIFFERS: at the alpha index 4/4 M46 values, at index+1 0/4 (`:80`) — V ME2.
- recs 39..71 built, 0 reachable (bounds 1..34); bound 39 == branch (`:81`) — V
- OPEN: why M46 numbered by alpha line; rec 39..71 trailing columns; the 11-token
- path tokens: `evidence/b29_item_table.txt:85-86` `evidence/b29_mutate.txt:10`

## M338 - ROTATED VERBATIM to `docs/named-archive-b104-m338-m339-rows.md` (sha1 `83524bae64c52074097d6a281c2db34e27d733b8`, 1826 B): (s319-chain2, STATIC 8/8, review #357 hardened; ROTATED by s321-chain2) — the LAST two `#DIFF` readers: `0x57c606` is the literal loop count. One line per archived claim:
- table census: `.text` refs to 0x94d2ac = 2 base loads + 7 scaled readers {0x44a1c8,0x484cc9,0x485426,0x48678f,0x486f40,0x57c606,0x599405}, 0 stores [V MU2,MU11,MU12,ALG1]
- `0x57c606`: `xor esi,esi` precedes; only esi write is `inc` 0x57c6ca; `cmp esi,6`/`jl` = 0..5, same 6 as the loader end 0x94d2c4 [V MU1]
- `0x44a1c8`: 6-insn window, `dl=BYTE[eax+0x20]`, 0 insns between byte load and `[edx*4+0x94d2ac]`, 0 eax clobbers [V MU3,MU15]
- `[ebp-0x1c]` = a 0x983a10 record: 3 stores, the 0x4497b7 source is `lea eax,[edx*4+0x983a10]` with `(8-1)*(1+4)*4 = 0x8c` [V MU4,MU5,MU13]
- buffer = `hallfame.jhh`: fopen 0x64c980 window, read size 0x1324, zero-init 35x0x8c to 0x984d34 [V MU6,MU7]
- field +0x20: 7-function module, exactly 2 stores (0x44b15b from faction block +8, 0x44b612 struct copy) [V MU8,MU9]
- 0x94d438 = the faction's EFFECTIVE DIFFICULTY (creation 0x59eec3 branch, save-load 0x57ef57) [V MU10,MU14]
- rivals dead: index is not 0x985aec; 0x983a10 is not the faction array (0x8c vs 0x20bc); 0x57c606's index is not stored [V MU7]
- ACCEPT `PASS M338: 8/8` `1ae1563d47d0039e` x2, harness 16/16 `56455db0eadbedd7` [V]
- OPEN: the +0x20 index is UNCLAMPED; a pref >=6 is ADMITTED (M340); 0x44a1c8's window is the HoF screen (INFERRED). **CLOSED by `## M341`:** the window [lead]

## M340 - ROTATED VERBATIM to `docs/named-archive-b105-m377-m340-rows.md` (sha1 `04fc676e308c71ce9dda6c1bf7ee655db28a9dba`, 1912 B): (s320-chain1, pick (x6) residual = M338's #1 lead, STATIC 7/7, review #358 hardened) — FUN_0058e7f0 ADMITS a `Difficulty` pref >= 6: no bound. One line per archived claim:
- 18 `call edi` sites, each with a 6-push window holding one `push 0x100` (argc-6); exactly ONE key `0x692718` = PE `"Difficulty"` (`0x58e8a1`), [V MU1,MU10,MU11]
- `0x58e8a9..0x58e8c6` is 10 straight-line insns (0 jcc/jmp/ret), two stores (`ds:0x996be8` cursor, `ds:0x92bde8`) [V MU2,MU7]
- the stored eax IS `0x6287e2`'s return: both wrappers branch-free, no eax write after their call [V MU2,MU3,MU9]
- the parse chain compares CHARACTER CLASSES only; constants ∩ {2,3,4,5,6} EMPTY [V MU4,ALG1]
- POSITIVE CONTROL, same function: `Language`'s consumer has `cmp [ebp-0x4],0x4; ja` — no such bound on the Difficulty path [V MU5]
- ladder endpoints MEASURED (`0x94d2ac..0x94d2c4`), 6 rows from `cmp esi,0x6`; k=5 -> `0x94d2c0`, k=6 -> `0x94d2c4` [V MU8]
- the three pref-fed readers (`0x48678f`/`0x44a1c8`/`0x599405`) index TABLE at scale 4 from a memory-loaded index, def-use gap 0/0/2 insns with no [V MU6]
- OPEN: what `0x94d2c4` holds at runtime (box read); whether `0x57c7b0`'s paired write supplies a bounded value [lead]
- path tokens: `docs/named-archive-m340-rows.md` `evidence/m340_pref_admission.txt:` `scripts/m340_pref_admission.py`

## M342 (s322-chain1, ANALYSE) - ROTATED VERBATIM to `docs/named-archive-m342-rows.md` (sha1 `fbfee250470112cfd37526d6d65b4c60fdc229b6`): the `base+0x8c` bit is SET by `or` through the mapper's mask at 11 addresses, the API `FUN_004e44f0` first; the queue-pop is a NON-writer. One line per claim, full rows in the archive.
- RECORD BASE `0x95da10` derived from 0x440dbc (`imul 0x130`); `0x95da9c` = rec+0x8c, matches the charge read 0x4f4837 - V MU1 (`evidence/m342_completion_setter.txt:4-8`)
- 2 writer idioms: 11 const-form stores in `FUN_0041cf20`/`FUN_004e47d0`, 9 `lea` sites 9/9 resolved - V MU2/MU8 (`evidence/m342_completion_setter.txt:9-72`, `evidence/m342_completion_setter.txt:86`, `evidence/m342_completion_setter.txt:204`)
- SET 11 `or` (4e4528 4e4b5a 4e4b87 4e4bec 4e4c16 4e4c3d 4e4c83 4e4d81 4f0ec0 4f3ebc 4f3f4c); CLEAR 3 `and` (4e4546 4f38bb 4f49e1) - V MU2/MU8 (`evidence/m342_completion_setter.txt:210-216`)
- API `FUN_004e44f0` = first SET 0x4e4528 (304-fold, out1 slot/out2 mask); AND twin 0x4e4546 - V MU3 (`evidence/m342_completion_setter.txt:99-113`, `evidence/m342_completion_setter.txt:205`)
- 27 call sites / 8 fns: 16 set=1, 8 set=0, 3 variable (M344 16-insn window) - V MU4 (`evidence/m342_completion_setter.txt:129-158`, `evidence/m342_completion_setter.txt:206`, `evidence/m344_completion_caller.txt:36-38`)
- queue-pop `FUN_004ef5d0`: 0 refs to `0x95da9c`, 0 API calls - V MU5 (`evidence/m342_completion_setter.txt:160-177`, `evidence/m342_completion_setter.txt:207`)
- inline grant `FUN_004e47d0`: 7 ORs + 3 copies, 7/7 masks from a stack slot - V MU6 (`evidence/m342_completion_setter.txt:180-191`, `evidence/m342_completion_setter.txt:208`)
- digest PINNED by G7; ACCEPT `scripts/m342_completion_setter.py` 7/7 `2b88df5da5aeafe1` x2, harness 9/9, NO-OP [] - V MU7 (`evidence/m342_completion_setter.txt:200`, `evidence/m342_completion_setter.txt:209`, `evidence/m342_mutate.txt:2`, `evidence/m342_mutate.txt:12`)
- OPEN: the production-completion call site; 3 pointer writers 0x4f38b0/0x4f3eb1/0x4f3f3e; projects 39..71 unmeasured - lead

## M339 - ROTATED VERBATIM to `docs/named-archive-b104-m338-m339-rows.md` (sha1 `01913bf386a40cd1cce8f971b51a98aa48f9ad6c`, 1480 B): (s320-chain2, STATIC 7/7, review #359 hardened) — 0x5f1394 = the modal SCREEN RUNNER; its return is the screen OBJECT's `+0xa40` result cell. One line per archived claim:
- FUN_005f1394 = 11,207 B / 2,235 insns, `ret 0x8`, SEH 0x66f786, `sub esp,0x38c`; vtable lane {15c,160,164,16c,170} [V MU1,MU2,MU9]
- 7 exits all through the ONE SEH-restore label; `[obj+0xa40]` read ONCE, written 0x; +0xa44 never read [V MU3,MU7,ALG_A1]
- 94 direct thiscall sites: 76 `lea ecx,[ebp-…]`, 14 pointer slots, 3 register, 1 global 0x9210a8; none receiverless [V MU4,MU10]
- FUN_004ddaa0: seed 0x985aec -> obj+0xa44, `call 0x5f1394`, `test eax`/`jge`, store-back + 8-iteration faction loop (0x20bc) [V MU5,MU6,MU8,MU11,MU12]
- rivals dead: runner is not the chooser (0 refs in 2,235 insns); return is not a dialog ID (only -1/0 immediates) [V MU7]
- ACCEPT `scripts/m339_modal_runner.py` -> `PASS M339: 7/7` `d76a5e83770b77bb` x2; harness 13/13; `--selftest` 3/3 [V]
- OPEN at s320: writer of `[screen+0xa40]` — CLOSED by M343 (3 dialog-family methods) [lead]
- path tokens: `evidence/m339_modal_runner.txt:` `evidence/m339_mutate.txt:17`

## M341 - ROTATED VERBATIM to `docs/named-archive-b54-b17-rows.md` (sha1 `f396ef463c91810b0e3a65bd9e30215198171c5a`, 1305 B): (s321-chain2, STATIC 10/10; ACCEPT `python3 -u scripts/m341_hof_window.py` -> `PASS M341: 11/11`, `digest=1cfdea39295dadce`, 2 runs identica. One line per archived claim:
- # [conf]
- 1 [V MU1,MU2,MU8,MU]
- 2 [V MU3,MU11,MU13,]
- 3 [V MU10,MU16,MU17]
- 4 [V MU4,MU5,MU6,MU]
- 5 [V MU8]
- 6 [V MU12,MU18]
- 7 [lead]
- path tokens: `scripts/m341_mutate.py`

## M343 - ROTATED VERBATIM to `docs/named-archive-b110-b26-m343-m314-b78-rows.md` (sha1 `abd0c837d4051dc3154cf1bb967d521f1f06191c`, 1654 B): (s323-chain2, STATIC 9/9, review #365 hardened) — the M339 OPEN `[obj+0xa40]` writer: THREE dialog-family methods publish the SELECTED item there. One line per archived claim:
- census: 97 refs name 0xa40 = 25 indexed (12 fns) + 72 field, all dword (47 stores / 25 reads); 0 `lea ..+0xa40`, 0 `,0xa40` immediate [V MU1]
- writers: FUN_005f5759 x4, FUN_005f58fa x3, FUN_005f5a11 x2 (ds:0x9977f0); runner FUN_005f1394 = 1 read, 0 stores; ctor FUN_00405ef0 0 refs [V MU4,MU5,MU2]
- receiver fingerprint = {[+0x21d0] container, [+0x2350] state}: exactly 4 fns; the '>=3 of {21d0,2350,30a8,3100}' rival admits 2 more [V MU3,MU9]
- identity chain 0x5f13b2 -> 0x5f3f45 `[ebp-0x394]+0xa40`; 5a11 reloads ds:0x9977f0 and both stores reach it (10 links, adjacency asserted) [V MU7,MU10]
- value law: each writer publishes {0, `[this+0x2228]->[+8]->+0xec`, `FUN_005fdcf7(+0x21d0)`}; the -1 @0x5f581c needs arg==-2 and `[+0x30a8]&0x40` [V MU6,MU8,MU11]
- ACCEPT `scripts/m343_a40_writer.py` -> `PASS M343: 9/9` `bcdace84a0352b4a` x2; harness 12/12 `[]` [V MU0]
- OPEN: dispatcher of the +0x64 slot (19 `call [reg+0x64]`, 0 direct); the container past +0xec; consumers of `[this+0x3100]` [lead]
- path tokens: `docs/named-archive-m343-a40-rows.md` `evidence/m343_a40_writer.txt:5-22` `evidence/m343_mutate.txt:25`

## M344 - ROTATED VERBATIM to `docs/named-archive-b99-m344-m348-m371-rows.md` (sha1 `70e1cfef2332e7fd0d3a4d974fcccdc560d0ba20`, 1821 B): (s323-chain1, ANALYSE, static; ACCEPT `scripts/m344_completion_caller.py` -> **`PASS M344: 8/8 gates`**, digest `034bf0e1a1606d2c`, 2 runs identical. One line per archived claim:
- all 27 item args resolve (imm 18 / callret 3 / clamped 2 / loopctr 2 / param 2); split 16 set=1 / 8 set=0 / 3 variable; 0x40dd3c is the only [V MU1,MU2,MU3]
- 0/27 items' resolved class is QUEUE; 0/8 caller fns calls the pop [V MU4]
- the 4 register-item set=1 sites: 0x41c6f8, 0x41d8fc, 0x508c85/0x508cee [V MU5]
- stamp = `or BYTE PTR [eax],cl` @0x4f0ec0 in FUN_004ef6d0; 0x86 precedes the pop @0x4f0f46 [V MU6,MU8]
- the block spends `[edx+0x40]` by edi then reads `[edi*48+0x984d38]`, edi unwritten between [V MU7]
- the build-finished posts go to the text bank whose consumer M348 found (Script.txt `#PRODUCEXQ/G`); FUN_00636b1e is the Create Session dialog [V MU12 (M348)]
- the 8 caller ROLES; `edx` at 0x4f0ca1 = the base record; +0x40 = accumulated minerals; edi = the completed item [INFERRED]
- ACCEPT `scripts/m344_completion_caller.py` 8/8 `034bf0e1a1606d2c` x2; harness 10/10 `[]` [V MU0]
- path tokens: `evidence/m344_completion_caller.txt:148` `scripts/m344_mutate.py` `evidence/m344_mutate.txt:14` `docs/named-archive-m344-rows.md` `evidence/m348_slot_template.txt:63-69`

## M345 - ROTATED VERBATIM to `docs/named-archive-b54-b17-rows.md` (sha1 `4ffbb85663d207d005e707b4019e4101ae3ed1df`, 1304 B): (s324-chain2, 12/12) — the dialog family `+0x64` commit slot has no .text dispatcher. One line per archived claim:
- slot `0x5f58fa` = 5 data dwords, all a family vt+0x64; 0 `.text` operands [V MU1,MU3,MU2]
- ctor 0x405ef0: 0x67164c at +0, CPane 0x671644 at +0x444 -> its `+0x6c` IS the primary `+0x64` [V MU1,MU4]
- trio `+0x60`/`+0x64`/`+0x68` = 5f59bf ret8 / 5f58fa ret4 / 5f59e8 [V MU5]
- universe = 19 `[r+0x64]` + 18 `[r+0x6c]` calls, 0 jmp, 0 in the dialog module [V MU6,MU10]
- arity {0:3,1:5,5:8,6:3}: 5 fit ret 4 = 3 MEMBER + 2 self, none a dialog [V MU8,MU9]
- module's 4 `[r+0x64]` are movs; 5f49ad/b9 swaps `[this+0x2240]+0x64` [V MU7,MU10]
- ACCEPT `m345_slot64_dispatch` -> `PASS M345: 12/12` `833faf38e189ad40` x2; harness 13/13 `[]` [V MU0]
- OPEN: MEMBER-receiver classes (+0xf624/+0xd9ec/+0x3870/+0x270c) untyped [lead]
- path tokens: `evidence/m345_slot64_dispatch.txt:3-10` `evidence/m345_mutate.txt:17`

## M346 - ROTATED VERBATIM to `docs/named-archive-b83-m346-rows.md` (sha1 `0a7ec04375d300d82d223b664560816f5456b336`, 2061 B): (s325, ANALYSE, static; M348 qualified the 'alert' framing: the bank is the general text-variable bank; ACCEPT `scripts/m346_alert_raiser.py`. One line per archived claim:
- 0x4f0f46 = `call 0x4ef5d0` (the queue pop) and between it and 0x4f0f9b the block posts exactly 2: 0x6265a2 kind 1 @0x4f0f78, 0x626634 kind 2 [V MU1,2,3,4,5]
- table: payload 0x999ff4+4k, owner 0x999fcc+4k, text 0x99a01c+0x100k, `cmp k,0x9` + `jle` body = TEN slots [V MU6,7,8,9]
- expander FUN_00625b20: 4 reads 0x999fa4 + 4 `shl REG,8; add REG,0x99a01c` (same register); tokens 0x69911c `$`/`$NUMBER`/`$NUM`/`$HEX`/`$LINK<` [V MU10,11,12,13,14]
- RETRACTED by M348 (G12, MU12): FUN_00636b1e is the multiplayer CREATE SESSION dialog - it draws `Session Name:`/`Maximum Players:`/ [V MU12]
- RETRACTION: 0x985b10 = player mask (M96,M308), not the channel: 0 refs in the 5 alert fns and the post window, 0 stores in FUN_004ef6d0 [V MU18,19]
- no pop/consume: the only first-byte writers of the 10 text slots are the 2 publishers + the three field-init clears inside the Create Session dialog [V MU20]
- OPEN (narrowed): the `inc/add` counter 0x999f90 family is NOT measured; the template consuming slots 1/2 was ANSWERED by M348 - a Script.txt record, [INFERRED]
- path tokens: `evidence/m346_alert_raiser.txt:110` `evidence/m346_mutate.txt:25` `evidence/m348_slot_template.txt:76-79`

## M348 - ROTATED VERBATIM to `docs/named-archive-b99-m344-m348-m371-rows.md` (sha1 `813a7e526a471b04f25f902bd9a21a75cdad9c75`, 2145 B): (s326, ANALYSE, static; ACCEPT `scripts/m348_slot_template.py` -> **`PASS M348: 12/12`** `a3d46c017673526a` x2. One line per archived claim:
- the 10-slot bank (payload 0x999ff4, owner 0x999fcc, text 0x99a01c stride 0x100, numeric 0x999fa4, k<=9) is GENERAL: 63 sites in 30 fns, 7 sites build [V MU1,MU11]
- setter A FUN_006265a2(index, LABEL-ID) resolves via table 0x997b28 (`call 0x61482f`) then strcats; setter B FUN_00626634 copies a LITERAL; both clear [V MU2,MU3]
- completion block: slot 1 = `[0x984d38+edi*48]` (item label id) @0x4f0f78; slot 2 = `0x927894+ebx*1436` (base name) @0x4f0f96 [V MU4,MU5,MU6]
- key = `PRODUCEX`(0x68cfc4)+`Q`/`G` into 0x997120 (fallback `PRODUCE` 0x68cfe8) -> FUN_0048f100 @0x4f122a, which sets slot 0 = `[0x8f0d60]+0x13` [V MU7,MU8]
- consumer = Script.txt: `#PRODUCEXQ/XG` read slot 1 (`$ITEM1`, XQ also `$NUM1`), no slot-2; `#PRODUCE2/3` read `$<M1:$FACTIONADJ2>`; .rdata has 0 `$<` [V MU9,MU10]
- RETRACTION: FUN_00636b1e = multiplayer Create Session dialog (labels 0x6998b0/c0/d4, strlen(slot1)<=0x10, jmp 0x63724e); M346's 'drainer' withdrawn [V MU12]
- FUN_0058e7f0 = the block's only profile-backed INITIALISER [V MU1,2,14,15]
- EXTENT [V MU3-5]
- 57 co-refs / 32 scalar co-stores in 14 scalar fns (10 store + 4 read-only) [V MU8,11,12,13]
- LAW [V MU6,7,9,15]
- publisher 0x58f3d0 [V MU10]
- ANSWERED (M352): `ds:0x6926ec` = literal "Prefs Format"; 8 `call edi` = WritePrivateProfileStringA [V M352 MU10,MU2]
- path tokens: `evidence/m348_slot_template.txt:87` `evidence/m348_mutate.txt:14` `docs/named-archive-m352-rows.md` `evidence/m350_pref_cowriters.txt:1-162` `evidence/m352_persist_writeback.txt:124-131`

## M347 - ROTATED VERBATIM to `docs/named-archive-b110-m389-rows.md` (sha1 `f4e344331bab8e81ef20b57c12b2564c74ca262f`, 1425 B): (s324-chain2, STATIC 12/12) — M341's OPEN `+0x59f4` WRITER: the `+0x5970` child selector; the page bound IS 7.

- 0x59f4 = sub 0x5970+0x84; ctor 0x44ba40 -> 0x6290b0; vtable 0x674c5c+0x30 = 0x4495e0 loads it @44970f [V MU1,MU2]
- ctor 0x6290b0 never writes +0x84 (0 stores); init 0x629169 writes -2 [V MU3]
- 4 stores only: -2 @629187, -1 @6292ca/@62936e, id @629363; 0 lea-alias [V MU4,MU5]
- call SET = 4 (init/register/select x2), receivers lea[reg+0x5970] x3 + abs 0x74df70 (=0x748600+0x5970) [V MU6,MU16]
- ids {1..7}: 7 children (mov/add/cmp pinned), counter inc'd and reloaded AFTER the store @4493e1/4493f8; Init 0x5f9e85 -> +0xa78; selector compares [V MU7-MU10,MU17]
- writers: 7-block scan -> block+1 (pushed 0x44ae6b); player = ds:0x91b5b4 pushed 0x44b725 = SITE B cell [screen+0xa4c] (1..7, M312) [V MU11,MU12,MU18]
- no guard; -1 store = the NOT-FOUND branch (je @629331 -> 0x62936b); -1/-2 index BEFORE 0x983a10 (0x983498../0x9831dc..) [V MU13,MU19]
- rivals DEAD: ctor-zero, census (1 plain + 12 [r+r*4+] outside 0x44xxxx), 0-based ids, cap-32, receiver-blind 2/35 [V MU3,MU14,MU10,MU7,MU15]
- ACCEPT `scripts/m347_page_writer.py` `PASS M347: 12/12` `3fadfd6e6d26e64c` x2; harness 20/20, coverage 12/12 [V MU0]
- path tokens: `evidence/m347_page_writer.txt:2-4`

## M349 - ROTATED VERBATIM to `docs/named-archive-b54-b17-rows.md` (sha1 `49de3d277e30c72ceaca46986b253b3185d76b8f`, 1450 B): (s326-chain2, 13/13) — M68/M69 `NEG_TYPE`: a negative queue head is the NEGATED UNIT TYPE. One line per archived claim:
- `FUN_004ef6d0` slot 0: `cmp 0xffffffda` (-38) -> 0x4ef9b3, `jge 0x4efa2c` facility, `neg ecx` @0x4ef [V MU13]
- G4 pins all 30 TABLE-2 rows (bands 39/34/38, 2nd index type-39, sentinel -38, split 0x40) [V MU2,MU3,MU7,MU]
- facility leg `cmp ebx,0x40` / `jl` -> id<64 stamps; id>=64 sets bit 2 @0x98adb8, stamps only if clea [V MU16,MU6]
- unit cost `imul [0x984d44+48*type]` (= 0x984d38+0xc, stride 0x30; 72-record identity = M337) [V MU4 / INF]
- mapper DERIVED from its 17 insns (masks 7/7, `sar 3`, `shl cl`): byte id/8 truncating, mask 1<<(id&7 [V MU19,MU20,MU11]
- both sites: base 0x95da9c, 304 stride; unit leg ANDs @0x4ef97a, facility leg ORs @0x4f0ec0 [V MU14,MU15,MU5]
- recorded B31 heads ARE 321,-2,-8,2,-3,-6 (4 unit + 1 facility + 1 >=64); `>31` NOT unit-encoded [V MU9,MU21]
- rivals DEAD: -(design-192) -> -4 vs trace -6 (`evidence/m68_key_run_attempt1.txt:12`, [V MU8,MU18,MU22]
- ACCEPT `scripts/m349_unit_id.py` `PASS M349: 13/13` `fa2d81797551dae5` x2; harness 22/22, 13/13 [V MU0]
- path tokens: `evidence/m349_unit_id.txt:4-23` `evidence/m69_cursor2.jsonl:8` `evidence/m349_mutate.txt:30`

## B32 - ROTATED VERBATIM to `docs/named-archive-b94-m367-b32-m382-rows.md` (sha1 `30522a79e5626b5a799899a79e9e45d695bd36eb`, 1421 B): (s327 BUILD; ACCEPT `python3 -u -m sim.unitoracle` -> **`PASS B32: 10/10`** `e6875c63c8c2f911` x2 (`evidence/b32_unitoracle.txt:53-54`); harness. One line per archived claim:
- heads `[321,-2,-8,2,-3,-6]` = 4 UNIT / 1 FAC / 1 BIG; local decode == M349's 30-row `UNIVERSE` row-for-row [V MU11]
- before-sample head PER LEG: 4/4 unit heads gain exactly the mapper bit (`-2`->2, `-8`->8, `-3`->3, `-6`->6); 0/2 facility; B31's bulk rule 0/6 [V MU3,MU7]
- the AFTER-sample head scores 0/6 -> the stamp reads the head BEFORE the pop (M344's order) [V MU5]
- before OR mask == the recorded after window at 4/4 unit boundaries; only the mapper byte moves [V MU6,MU13]
- facility side: 321 -> byte 40 (off the 8-byte map, 1 refusal); facility 2 at Virgin Soil predicts `04 00 00 08 00` vs recorded `10 00 00 00 00` [V MU10]
- 2 losses, both on the 2 non-unit rows; each unit row's gain set is exactly its bit [V MU9]
- path tokens: `evidence/b32_mutate.txt:16` `docs/named-archive-b32-rows.md:5` `evidence/b32_named_rotate.txt:9`

## M351 - ROTATED VERBATIM to `docs/named-archive-b110-m389-rows.md` (sha1 `03a4e7e7d66d3bc4fcb2fe9ff634d28a35e78e8f`, 1011 B): (s328-chain2, 15/15) — the CHOOSER producer: a unit row's item IS the negated TYPE ORDINAL.

- modal 0x496ad0: `and eax,0x20` @0x49772a, `neg eax` @0x49777c; item = row+4 (0x401940), flags = row+8 (0x495480) [V MU1,MU2,MU10,MU11]
- rows: A idx<0x80 item=cand[idx]@0x9267e4 \ [V MU5,MU8,MU9,MU17,MU18]
- i is the TYPE ORDINAL: 0x984d38+0x30*i name / 0x984d44 cost (= M349's) [V MU4,MU5]
- chooser uses -i: afford 0x495c2f, queue-slot cmp 0x495e5c @0x495566; A cmps +item @0x495aef [V MU15,MU19]
- 0x418b57 stores it to ds:0x8f0d60+0x50 on pos==0; 0 negs in 381 insns [V MU12,MU13]
- RETRACTED: M68's "195 -> -3" is a STALE cell read (m68 verdict line parses "re-sorted"); cell = row counter @0x495b00 [V MU14]
- ACCEPT 15/15 `504c7342fb16273b` x2; harness 20/20 [V MU0]
- path tokens: `evidence/m351_type_producer.txt:95,100-101`

## M352 — VERBATIM at `docs/named-archive-m368-rows.md` (sha1 `f6cc962a472e93bd`, 1262 B)
## M353 — VERBATIM at `docs/named-archive-m368-rows.md` (sha1 `80b9d14fbf760ad5`, 1914 B)
## M354 - ROTATED VERBATIM to `docs/named-archive-b49-m354-rows.md` (sha1 `dcbce44780d4873fa163d0d91eda60320507d97d`, 2774 B): (s329-chain2, STATIC 11/11) — SECTION A's identity: the positive chooser rows ARE the 0x98ad88 unit-type/design rows (M351's OPEN closed; th. One line per archived claim:
- A rows are the 0x98ad88 rows, stride 0x34: three imul sites take the item from [ebp-0x2c] (filled from `[..*4+0x9267e4]` @0x4956d6) and [V MU1,MU2,MU3,MU]
- A's flags fn 0x496050 over its PARSED extent 0x496050..0x4960c7 reads EXACTLY +0x2a and +0x30 (2 refs) and gates on item<0x40 / flags&4 [V MU4-MU7,MU20]
- sign follows the SECTION: A `or al,0x20` @0x495a8d, B `or al,0x10` @0x495dff, modal `and eax,0x20`/`neg` @0x49772a/7c [V MU8-MU10]
- builder 0x596000: `cmp 0x40`, `shl 6`, mask 0x8000003f (&0x3f==0x3f), store to 0x9267e4 — k<0x40 -> k, else owner*0x40\ [V MU11,MU12,MU21]
- validator 0x5a73f0 reads {+0x24,+0x2a,+0x2c,+0x30,+0x32}; flags bit0 @0x5a7402, class @0x5a748b, owner mask 1<<owner (`shl ebx,cl`) [V MU13,MU14]
- field atlas (12 offsets consumed): +0 name, +0x20 abil, +0x24 domain, +0x25..+0x28 components, +0x29 weight, +0x2a class, +0x2c mask, +0x30 [V (set+4 semanti]
- **RETRACTION (narrows M349/M351):** the decoder legs are identified by their TABLES: `test ecx,ecx`/`jge 0x4efa2c`/`neg ecx` pinned, head<0 [V MU15,MU16,MU23]
- ACCEPT `python3 -u scripts/m354_design_row.py` -> **`PASS M354: 11/11`** `dd5e689e8d9af320`, x2 identical (`evidence/m354_x2.txt:91`); [V MU0]
- OPEN: the game noun of +0x25..+0x28; whether the +0x30 bit2 stamp is the prototype build (INFERRED); NAMED M312 rotated VERBATIM to [lead]
- path tokens: `evidence/m354_design_row.txt:1-91` `scripts/m354_mutate.py` `evidence/m354_mutate.txt:30` `docs/named-archive-m354-rows.md` `scripts/m354_named_rotate.py`

## M355 — VERBATIM at `docs/named-archive-m368-rows.md` (sha1 `55fb00f1153bf459`, 1004 B)
## M364 (s334-chain2, STATIC 24/24) — the faction-relations bits have NOUNS: 0x1 = PACT, 0x8 = AT WAR (V, string-keyed); the other 11 are standing flags (INF). ev `evidence/m364_bitnouns.txt:131` - FULL rows VERBATIM at `docs/named-archive-m385-m364-rows.md` (sha1 `09e3ab976eac1c1e47bfca55e930439b54501bb2`, 1967 B); this stub governs.
## M365 - VERBATIM at `docs/named-archive-m377-m365-rows.md` (sha1 `88284d0d000d5d5b`, 1005 B): 0x94d5dc = per-(fac,tgt) dword at record +0x1ac, 23 sites 8W/15R, zeroed by the writer / ++ on contact / read as a DEADLINE; noun INF. ev `evidence/m365_pair_slot.txt:142`
## M367 - ROTATED VERBATIM to `docs/named-archive-b94-m367-b32-m382-rows.md` (sha1 `8b2aef062e247bdae45e9d3fe3d1124868d5da3a`, 1797 B): (s335-c3, 27/27) — the 13 relations labels ARE labels.txt lines: element = off/4, line = 10+element. ACCEPT. One line per archived claim:
- `0x997b20` = heap LINE-POINTER array; one body (0x614681) runs count(0x997b24) -> `shl 2` -> alloc -> store, and 0x997b24 takes the 0x5ea484 return [V MU1,2,3,25,26]
- element i = labels.txt line 10+i (count 1089 == the 1089 following lines; elem 0 = `Mission Year`; 3 lines past it unread) [V MU4,5,6]
- builder FUN_004db480: 13 add_item rows = 13 of 18 clamp sites, ids = the sync's 13 in order; 0x61482f VALIDATES (arg read by mov/cmp only, 1 compare) [V MU7,9,10,12,13,14]
- anchor: 0x4120c4 tests bit 0x1; the je FALLTHROUGH loads 0xa14 `Pact`, its target 0xa10 `Treaty` [V MU15,16,17]
- TEXT (13/13 pinned triples): 0x1 Pact, 0x2 Treaty, 0x4 Truce, 0x8 Commlink, 0x10 Vendetta, 0x20 I-want-revenge, 0x400 I-shall-betray, 0x1000 [V MU11,17,19,23,27,28,29]
- RIVALS refuted: inline strings, no-shift map, ordinals, high=low alias, one page [V MU20,21,22,23,24]
- QUALIFIED M364: bit 0x8's label = `Commlink`; AT WAR came off the vendetta case keys (contact-gate reading INF) [OPEN]
- ANCHORED by M368: 0x2 = Treaty and 0x4 = Truce also have BEHAVIOURAL keys (0x4 posts `ENEMYTRUCE`, 0x2 posts `ENEMYTREATY`) — see `## M368` [V]
- path tokens: `scripts/m367_label_index.py` `evidence/m367_label_index.txt:104` `evidence/m367_mutate.txt:36`

## M362 - VERBATIM at `docs/named-archive-m377-m362-rows.md` (sha1 `014390d79870e3d7`, 1173 B): the 0x4db1xx sibling IS the FACTION RELATIONS page; its +0x15a0 group = 13 checkboxes whose ids ARE the bits. ev `evidence/m362_sibling.txt:100`
## M361 — VERBATIM at `docs/named-archive-m369-rows.md` (sha1 `5b172d91184d78ec`, 1466 B)
## M363 — VERBATIM at `docs/named-archive-m369-rows.md` (sha1 `65d68e56dea864c5`, 1616 B)
## M357 - ROTATED VERBATIM to `docs/named-archive-b110-m389-rows.md` (sha1 `0087c94b1c255f13771c2c3e988027ff6c5c91d1`, 1429 B): (s330-c3, 18/18 static) - the bit -> option LABEL table of the two `Laptop` bitmaps.

- six builders push the VA of their OWN section-name string and read it (0x5ea431); every row = next line (0x5ea448) -> strcpy (0x64b9e0) into the page [V MU1(G2a),MU2(G1b),MU3(G2a),MU4(G0a),MU17(G1a),MU18b(G3a)]
- slots are the table's consecutive dwords 0x68b678..0x68b7cc and end before the next name; 5 of 6 pages match Script.txt, A/V builds 8 of 11 [V MU3(G2a),MU14(G3b),MU16(G3b)]
- rebuild 0x492940: 70 ids -> one (field,bit) each, all 66 UI ids present [V MU18(G4a),MU19(G4b),MU21(G6a)]
- APPLY dataflow: 0x92befc <- {a20,a30,a38,a40,a4c,a54}; 0x92bf00 <- {a24,a34,a3c,a44,a50,a58}; 0x92bf04 <- a28\ [V MU10(G5c),MU11(G5a),MU12(G5b),MU20(G5d)]
- row->bit INJECTIVE per cell: 66 rows, 66 distinct (cell,bit), 0 shared [V MU7,MU9,MU13(G6b)]
- Laptop delta = exactly A{7,27,28}+B{19} = "Secret Project movies."/"Interludes."/"Sound effects."/"Monuments." (all A/V) and adds nothing [V MU22(G7a)]
- 0x92befc bit 5 = "Tutorial messages." = M355's Difficulty<2 gate bit; defaults re-appear as the loader's add/and immediates [V MU5,MU15(G7c),MU23(G7d)]
- OPEN: ids 0x37/0x38/0x39/0x50 have no row; bits no row writes (A 4,6,13,26; B 1,14,25-31) [lead]

## B33 - ROTATED VERBATIM to `docs/named-archive-b82-rows.md` (sha1 `cc406a7740042708a899b712761665d6e407c03c`, 1476 B): (s330 BUILD, zero box) — the OR at `0x4f0ec0` is UNIT-ONLY: a facility head (`>= 0`) enters at `0x4efa2c`, spends throug. One line per archived claim:
- census: FUN_004ef6d0 3,164 insns, 12,298 B contiguous, 0x4ef6d0..0x4f26da == Ghidra size [V MU9]
- CFG closed: 3,482 edges, 0 external targets, 0 indirect jumps [V MU10]
- stamp 0x4f0e90 reached from entry + unit (3,045), NOT from facility (886), sets nested [V MU3]
- door: preds(0x4f0e90)={0x4f0d94}, preds(0x4f0ca1)={0x4f0b80 `jg`} [V MU2]
- `[ebp-0x30]` written at `0x4ef8a4` only; none facility-reachable; the census carries the local read [V MU1]
- recorded 4/4 unit stamps, 0/2 facility (model 6/6); Virgin Soil head 2 bit absent [V MU4,MU5,MU6]
- rivals: shared-OR 4/6 windows, off-map refusal 1/6, after-pop head 0/6 [V MU7,MU8]
- OPEN: facility stamp elsewhere (`0x4e4528`/`0x4f3ebc`/`0x4f3f4c`); the 0x98adb8 row [lead]
- path tokens: `sim/facilityleg.py` `evidence/b33_facilityleg.txt:65` `scripts/b33_mutate.py` `evidence/b33_mutate.txt:13` `evidence/b33_facilityleg.txt:53`

## M356 - ROTATED VERBATIM to `docs/named-archive-b100-m375-m359-m356-rows.md` (sha1 `b97401d9097fef5873373fa0c966c5d00289c13d`, 1758 B): (s330-chain2, STATIC 17/17) — +0x30 bit 2: 11 setters, 0 AND-clears, ONE XOR-toggler (0x4396f6) -> a STATE BIT, not a latch; +0x24 -> chassi. One line per archived claim:
- flags census by SHAPE (last write to the stored register + flags-word load provenance): 46 writes, 11 bit-2 setters, 0 AND-clears, [V MU1,2,6,14,15,]
- two 0->1 guards: 0x4d2ff9 load->test->jne-skips-store->OR->store->`call 0x584520`; 0x4efe60 stores `al\ [V MU3-5,21,27]
- finalizer 0x595e80: flags 1/0x105/0x115 (`:41-43`); +0x2b mode from `cmp al,bl` (weapon vs armor) [V MU7,8,12,18-20]
- feeds: +0x24->0x92ae80 (188 chains), +0x25->0x92b950 21 recs (181), +0x26->0x92fd18 10 recs (47), exclusive; reference census 238/ [V MU9-11,22,23,2]
- rival refuted: +0x27/+0x28 reach no 0x10-stride table; +0x28 writer 0x595d1c only [V MU13]
- **RETRACTIONS:** (M354) +0x24 is the CHASSIS ORDINAL, not "domain", and (this draft) "one-way latch" is FALSE — 0x4396e6 `xor dx,0 [V MU11,22,25]
- ACCEPT `python3 -u scripts/m356_prototype_stamp.py` -> 17/17 `c1a2beb794cec9f8`; harness 27/27, NO-OP MU29, all 17 gates covered [V MU0]
- OPEN: nouns of +0x27/+0x28; bit2's UI reading (prototype) INFERRED; alpha.txt 21/10/9 corroboration printed only [lead]
- path tokens: `evidence/m356_stamp.txt:1-103` `evidence/m356_mutate.txt:32`

## M359 - ROTATED VERBATIM to `docs/named-archive-b100-m375-m359-m356-rows.md` (sha1 `c3baf16df36fe58f7faa26586bf942614e64b8c2`, 1809 B): (s332-chain2, STATIC 14/14) — +0x28 = CARRY CAPACITY (V), +0x27 = REACTOR LEVEL (INFERRED); M356's "+0x28 single writer" RETRACTED (anchored. One line per archived claim:
- builder 0x595b10 arg->field map: +0x24<-arg0xc, +0x25<-arg0x10, +0x26<-arg0x14, +0x27<-arg0x1c, +0x20<-arg0x18; +0x29<-ret(0x59582 [V MU2,13,19]
- #UNITS loader 0x579f40 pushes 6 args to 0x595b10 and its 5th design field is the CONSTANT 1; Plan/Cost/Carry/Icon land at +0x2a/+0 [V MU3,4,14]
- +0x28 = CARRY CAPACITY: auto-value gated `cmp byte [wep+0x02],0x7` (weapon index<<4; alpha Mode 7 = Transport; same base +0x00==99 [V MU6,7,15,17]
- +0x28 has TWO writers (anchored-register census: absolute-displacement form + literal base advanced by 0x34): 0x595d1c + 0x57a041  [V MU5,12]
- +0x27 = reactor level INFERRED: constant 1 for basic units; 127 loads, compare band {1:53,3:54} over 52 clamp sites; UI health `cl [I (MU8,9,18 pin ]
- +0x2a = PLAN (M354 called it "class"): loader Plan token -> +0x2a; Planet-Buster branch hard-sets +0x2a=5 (alpha Plan 5); 49 sites [V MU10,11]
- RIVALS: "+0x27 is the Plan column" FAILS (plan is +0x2a, +0x27 gets a literal); "+0x28 one writer" FAILS [V MU3,5]
- OPEN: #REACTORS has 4 rows but the health readers clamp 1..3; +0x27's noun rests on elimination + the constant 1 [lead]
- path tokens: `evidence/m359_x1.txt:1-114`

## M358 - ROTATED VERBATIM to `docs/named-archive-b110-m389-rows.md` (sha1 `a6d8655258bd8f97e5eb8fcda908fef066bc0136`, 1453 B): (s332, STATIC 10/10) — the 52-byte `0x98ad88` row atlas + row-63 prototype; `0x9267e4` = 128 dwords, NOT 64-byte rows. `:N` =.

- row 0x98ad88 stride 0x34 (756 imul-0x34 sites); row63 base 0x98ba54 [V MU1]
- 17 offsets, 1,907 mem refs/227 fns: name[0x20] +0x00 (NUL +0x1f), dword +0x20, bytes +0x24..2e, word +0x30 (+0x31 hi), word +0x32; 0x2f/0x33 unused [V MU2-4]
- prototype FUN_00435610: src +0x141fc/200/204/20c -> +0x24/25/26/27, +0x14208d -> +0x20, 0xff -> +0x2e (pairs parsed store-by-store) [V MU12,MU15]
- 0x9267e4 = 128 dwords (both builders' parsed loop bound 0x80), entry=(slot<0x40?0:owner<<6)+(slot&0x3f); 7 mem refs ALL `[reg*4+base]` -> NOT 64-byte [V MU7-9,MU14]
- flags bit8: 1 clear (`and [..31],0xfe`) + 3 sets (`or [..31],0x1`), immediates decoded; noun OPEN [V MU11,MU16/INF]
- RETRACT "64-byte row"/"0x98adb8+0x34*i": +0x08..+0x14 = 16 cmp-only sentinels of 0x1c scans (backward jl, 24 iters), NOT fields [V MU5,6]
- CROSS-REF `## M359` (same row): +0x27 = reactor level (INF), +0x28 = carry capacity (V), +0x2a = plan (M354's "class"); the labels printed at `:2-18` [ref]
- A: 0x80 slots -> cand[idx] -> [ebp-0x2c] -> call 0x5a73f0 -> imul 0x34; ACCEPT 10/10 `1af1dcb6fcd4a4b6` x2 [V MU10]
- path tokens: `evidence/m358_row_layout.txt:1-77`

## B34 (s333, BUILD, zero box) — a FACILITY completion stamps `+0x8c` NOWHERE: the completion leg holds no writer, and the recorded bytes falsify the stamp at all 3 discriminating completions
| claim | evidence | conf |
|---|---|---|
| the census is 21 stores - M342's 20 PLUS the screen's byte COPY at `4f0d60` its short lea-window missed: 194 refs = 11 direct + 183 address loads (9 lea / 174 mov-imm), 10 of which feed a store; API 2 (`4e4528`/`4e4546`), GRANT 11, SET 1 (`4f0ec0`), COPY 7 (2 in `FUN_0041cf20`, 3 in the unnamed `4f38bb`/`4f3ebc`/`4f3f4c` region, 1 in `FUN_004f47f0`); COPY is the only LOSS-capable family | `evidence/b34_facstamp.txt:14,15,88,91` | V MU6,MU10,MU11 |
| the pop `FUN_004ef5d0` (88 insns) has 0 bitmap refs and 0 API calls; the base screen `FUN_004ef6d0` (the pop's ONLY caller, MEASURED: 3 sites) has 0 API calls and its 2 bitmap stores (`4f0d60` mov, `4f0ec0` or) both sit in the unit-only blocks | `:89` | V MU4 |
| the API's 8 host functions and the pop's MEASURED host set `{FUN_004ef6d0}` are DISJOINT, so no function both pops and stamps | `:90` | V MU5 |
| the recorded run holds 6 facility-head paid completions (Korolev r0, Virgin Soil s1/s9, New Jerusalem s1/s9, Training Camp s15); every bitmap is UNCHANGED 6/6; 3 already had the bit set (vacuous), 3 discriminate | `:54-59,92` | V MU1,MU2,MU7 |
| at all 3 discriminating completions the stamp model differs from the recording by exactly 1 byte (`[8]`->`[2,8]`, `[27]`->`[2,27]`): the stamp rival is falsified ON BYTES | `:70-76,94` | V MU7 |
| the 5 gains are NOT completions: every before-head is unit-encoded (321/-2/-8/-3/-6); Virgin Soil s11 (gain 4 + loss 27, no pay) is the COPY signature 1/1 | `:61-67,93` | V MU8,MU9 |
| ACCEPT `python3 -u -m sim.facstamp` -> 10/10 `5296fdad6d26caa3` (x2 identical); harness 13/13 `c9b43904f9bcd028`; `sim.selftest --b34` relays | `:99`, `evidence/b34_mutate.txt:16` | V MU3 |
| QUALIFIES `## B31`: its "one NEGATIVE at a facility-range head" is real but is 3 boundaries, and it did not flag the 3 vacuous rows | `:54-59` | V MU1,MU2,MU7 |
| OPEN: which grant/copy call site fired in the run (no call stack in the trace); `FUN_0059ce10`'s 11 literal items (1 caller `FUN_005a0fa0`) | - | lead |
## B35 (s335, BUILD, zero box) — WHO calls the grant family: 3 direct sites into the founder `FUN_004e47d0`, ONE into the new-game setup `FUN_0059ce10`, and the recorded births carry the FOUNDER's bit-1 signature (the 11 literal-item path scores 1/3). ACCEPT `python3 -u -m sim.grantcall` -> **`PASS B35: 11/11 gates`** `fa541d0a2445cacf` x2 (`evidence/b35_grantcall.txt:113`); harness **18/18** NO-OP `[]` (`evidence/b35_mutate.txt:20`). `:N` = line of that evidence.
| claim | evidence | conf |
|---|---|---|
| callers of the two writers: `0x4e47d0` <- 3 sites (`0x4ccbdd` FUN_004cca50, `0x59d894` FUN_0059ce10, `0x5a01f8` FUN_0059ec90); `0x59ce10` <- 1 site (`0x5a1579` FUN_005a0fa0); call-site count == DISTINCT host count == the index's `n_callers` 3/1, 0 unattributed, over 781,429 insns | `:3-11` | V MU3,MU15 |
| `FUN_0059ce10` = ELEVEN `call 0x4e44f0` grants, items in address order `[6,3,7,27,8,4,6,3,6,3,27]` (distinct `{3,4,6,7,8,27}`); 10/11 push set `0x1` + a register base, ONE arg-order anomaly at `0x59d0a2` (item still the last push), 0 sites truncated by the printed 8-insn window | `:13-28` | V MU4,MU7,MU9 |
| `FUN_004e47d0` = TEN `call 0x507410` mapper grants: 8 literal `[1,3,6,7,3,6,7,26]` (5 distinct) + 2 computed operands, both measured `eax` (`0x4e4d13`, `0x4e4d73`), 0 truncated | `:30-41` | V MU7 |
| ONE mapper: FUN_00507410 (17 insns) = byte `item>>3` + mask `1<<(item&7)`, so item i IS bit i; the API computes the stride (`lea [eax+eax*8]`, `lea [eax+ecx*2]`, `shl 4` = base*`0x130`); `lea`@`0x4e4521` feeds `or`@`0x4e4528` and `lea`@`0x4e453f` feeds `and`@`0x4e4546` | `:43-69` | V MU13,MU16 |
| the founder's bitmap INIT is zero-then-OR through a LEA'd register (`lea eax,[esi+0x95da9c]`, `xor ecx,ecx`, `mov [eax],ecx`, `mov BYTE [eax+0x4],cl` = FIVE bytes) before all 7 `or BYTE PTR [..0x95da9c..]` stores - invisible to a `95da9c`-operand store census | `:71-77` | V MU5,MU8 |
| 3 bases first appear mid-run (idx 19 `[1]` sample 5/r2, 20 `[]` 5/r2, 21 `[1,3]` 19/r9); founder signature `{1,3,6,7,26}` covers 3/3 (2 discriminating), new-game `{3,4,6,7,8,27}` 1/3 - bit 1 is in NO new-game item | `:79-89` | V MU1,MU2,MU6,MU11,MU18 |
| mid-round is NOT a birth, separated by EXISTENCE not by bits: 6 changes = 4 OR (+2/+8/+3/+6, prior bits preserved) + 2 REPLACE (`[1]->[4]`, `[27]->[4]` = B34's COPY family); bit identity leaves 1 row (Morgan Processing `[]->[3]`) founder-compatible, but all 6 bases carry a previous record and births/changes are DISJOINT (0 overlap) | `:91-101` | V MU14,MU17 |
| ACCEPT digest + second pass: a dump re-parse AND a fresh trace decode reproduce all four table digests, and the run digest is pinned | `:103-105` | V MU12,MU6 |
| QUALIFIES `## B34`'s OPEN row: `FUN_0059ce10`'s 11 literal items are DECODED (grant items, set-flag 1 on ten, one arg-order anomaly) and the founder - not that path - is what the recorded births show | `:13-28,79-89` | V MU1,MU2 |
| OPEN: which of the founder's 3 sites fired per birth; why base 20 was born EMPTY (falsifies "item 1 unconditional"); which of the 27 `0x4e44f0` callers added bits 3/6 | - | lead |

## M366 (s335-chain2, STATIC 29/29) — 0x10 = AT WAR / vendetta in force (V); 0x20 = the human-branch war record (INF). ev `evidence/m366_bitnouns.txt:597` - ROTATED VERBATIM to `docs/named-archive-m378-rows.md` (sha1 `c479fb8d704558eb6f5f2401c402a5c15700e60c`); one line per claim with the same conf/mutants and full `path:line`, plus `archive:<line>` for the verbatim row.
- asks: 0x10 37 bare/52 total in 16 fns, 0x20 18/30 in 5 fns; B-twins only 0x8/0x2000 - V MU1,2,3,4 - `evidence/m366_bitnouns.txt13-23` - archive:6
- ask decoder sound: 214/232 sites 3-push cdecl, 2 inline-result sites named - V MU5 - `evidence/m366_bitnouns.txt28` - archive:7
- set-writer FUN_00551a20 `test bl,0x10 -> and 0xfaeef378`; clear-writer FUN_005518f0 `or 0x8040` - V MU6,7,8,9,10,ALG2 - `evidence/m366_bitnouns.txt36-46` - archive:8
- 0x10 IS what the declare-vendetta path writes (FUN_00507ce0, VENDETTAWARNING/INCITED) - V MU11,12,13,14,ALG1 - `evidence/m366_bitnouns.txt545-556` - archive:9
- 0x20 is SET by the same routine through FUN_00551cf0's arg4 ([ebp+0x14] selects the clear) - V MU15,16 - `evidence/m366_bitnouns.txt559-561` - archive:10
- reader 0x51ef55 IS `test ...,0x40020`: SET keeps ECONOMICLOSE2 over ECONOMICLOSE - V MU17,18,19,20,21 - `evidence/m366_bitnouns.txt566-574` - archive:11
- direct tests 62 / 37 / 3 reproduce M364 G6; 0x8010 is never a direct test - V MU22,23,24 - `evidence/m366_bitnouns.txt579-585` - archive:12
- rivals refuted: 0x10 not a peace bit, != 0x20, != 0x8, 0x20 != 0x40000 - V MU25-29 - `evidence/m366_bitnouns.txt588-596` - archive:13
- ACCEPT `python3 -u scripts/m366_bitnouns.py` 29/29 `c36db3d154a5ea1b` x2, harness 32/32 - V MU0 - `evidence/m366_bitnouns.txt:597`, `evidence/m366_mutate.txt:33` - archive:14
- INF: the noun WORD for 0x20; 0x80000000's role - INF - - - archive:15

## M368 (s336-chain1, STATIC 34/34, review #399 hardened) — relations bits 0x2 = TREATY, 0x4 = TRUCE (V); the peace ladder is truce < treaty < pact and FUN_005076d0's classifier is an ordered EQUALITY test, not a rank. ACCEPT `python3 -u scripts/m368_peace_ladder.py` -> **`PASS M368: 34/34`** `6f4b692777cc3549` x2 (`evidence/m368_peace_ladder.txt:94`); harness 32/32 NO-OP `[]`, 34/34 gates covered (`evidence/m368_mutate.txt:36`). `:N` = line of that evidence.
| BEHAVIOUR is the discriminating axis: FUN_005537d0 pushes a bare mask to FUN_00551a20 and the immediately preceding POSTER call (0x483470) carries the key — 0x553c41/0x4 -> 0x691144 `ENEMYTRUCE`, 0x553f10/0x2 -> 0x691150 `ENEMYTREATY`, 0x554165/0x1 -> no poster | `:37-45` | V MU7,8,9,30 |
| LABELS: labels.txt element 643/644/645 -> lines 653/654/655 = Truce/Treaty/Pact (consecutive, after `Clock`; control 866 = `Diplomacy for`); bit value runs AGAINST friendship | `:65-72` | V MU15-18,28 |
| pact IMPLIES treaty: `test bl,0x1 -> or ebx,0x2` (0x551abc, FUN_00551a20) is the only such upgrade in 781,429 insns; the reverse occurs 0x | `:47-50` | V MU10,11 |
| war<->peace exclusion both ways, from the DECODED instructions: peace `and 0xffee7faf` (bytes 81e2af7feeff @0x551a88) clears exactly {0x10,0x40,0x8000,0x10000,0x100000} and spares all three peace bits; war `and 0xfaeef378` (@0x551b17, under `test bl,0x10` @0x551abf) clears {1,2,4,...} | `:52-60` | V MU12,13,14 |
| CLASSIFIER: 0x507975..0x50798f tests 0x1,0x2,0x4, je chains test->test->exit, jne 0x5079a1 = match, jmp 0x50799a = the `mov [ebp-0x8],1` mismatch store; 0 numeric opcodes -> EQUALITY (M366's `rank` WORD retracted, its precedence stands) | `:74-84` | V MU20,21,22,31,32 |
| census: 169 writer call sites; the bare peace masks reaching one are exactly {1,2,4} — 8 sites over exactly 4 hosts (0x4dadd0/0x523b20/0x53f9f0/0x5537d0) | `:24-29` | V MU1-6,29 |
| RIVALS refuted: swapped nouns, independent flags, label-text-only, numeric rank, war-unrelated | `:86-92` | V MU23-27 |
| PE section table parsed (not `vma-0x400000`): .data va 0x289000 raw 0x289000; every key string resolves through it | `:2` | V MU7 |
| OPEN: what FUN_0053f9f0 @0x53fcb3 (mask 0x2, no poster) and FUN_00523b20 @0x523f4c (mask 0x1) transact | - | lead |
## M369 - ROTATED VERBATIM to `docs/named-archive-b81-m369-rows.md` (sha1 `a853ad9c77b885c331084a6f74f2225c4afb548b`, 1894 B): (s336-chain2, STATIC 23/23) — relations bit **0x8 = COMMLINK** (contact); M364's AT WAR **RETRACTED**. ACCEPT. One line per archived claim:
- builder row 1 = id 0x8 -> element 875 -> labels.txt:886 `Commlink`; 13/13 id->text (0x10 `Vendetta`, 0x1 `Pact`) [V MU15,17,19-21,29]
- vendetta block (0x442cd3..0x442e42) READS mask 8 both ways — fac operands 0xa24/0xa28 — and jumps FORWARD (0x442d40/0x442d5c->0x442d7d); 0 parsed [V MU1-6,36,37]
- `FUN_00551a20`: `or ebx,0x80000108` is in the `test bl,0x10` branch (0x551abf->0x551b11), NOT 0x7 (M364 ev `:184` mislabel); the 0x7 peace branch [V MU7-12,33,34]
- 10 explicit bit-8 writes, 8 fns, masks {8 x3,0x18,0x80000008,0x80000018,0x88000008 x4}; the 3 plain-8 writes (council 0x42999d, commit 0x4dae13, pod [V MU22-28,30,32,35,38,39]
- `FUN_005076d0` pushes 0x10 on both exits (0x507abc/0x507c6d), 0 push 0x8: the war record carries 8 only via the setter's implication [V MU13,14]
- RIVALS refuted: AT WAR (pod/council set it with war bits clear), high-dword label (0x80000008/0x80002000 = other texts), bookkeeping flag (row 1 is a [V MU13,16,18,20,37]
- INF: is 0x8 also the AI's "can address them" predicate inside the 0x18/0x88000008 war writes? [INF]
- path tokens: `scripts/m369_commlink.py` `evidence/m369_commlink.txt:141` `evidence/m369_mutate.txt:47`

## B36 - ROTATED VERBATIM to `docs/named-archive-b88-rows.md` (sha1 `6f713211597e7b0fa116d843fa57143eb4f4b3ae`, 1866 B): (s337-chain1, BUILD 10/10, zero box; 14 mutants, review #402 hardened) — the relations STATE MACHINE: FUN_00551a20 extra. One line per archived claim:
- WRITER: SIX blocks — predicates 0x7/1/0x10/0x17/0x1f on the CURRENT ebx then an UNCONDITIONAL tail @0x551bc7; [V MU1,2,10,11,]
- TRANSITIONS: pact=0x3; truce-after-war=0x8000010c (0x8/0x100 survive); war on a pre-state carrying 0x7 [V MU4,11]
- PARITY: setter == dump program on 40,960 (state,mask) pairs, 0 dis; a FLAT address-ordered executor (no block [V MU2,3,5,6,12]
- 40,976 transitions: pact=>treaty keyed on the WRITE, all 2,563 war-only writes (0x10, no ladder bit) leave [V MU3,5,6]
- TRANSCRIPT 16/16 (`ac8c2caad0d71d55`); classifier chain @0x507975..0x5079a7 (16 insns) == sim.classify on [V MU3,7,13]
- ACTION LAYER (4,0x691144)=(ENEMYTRUCE), (2,0x691150)=(ENEMYTREATY), (1,none) — the BYTES read through the PE [V MU8,9]
- UNMODELED: the nouns of 0x800000 / 0x40 / 0x8000 / 0x10000 / 0x100000; which site fires each transition in a [lead]
- path tokens: `evidence/b36_relations.txt:82` `evidence/b36_mutate.txt:16` `evidence/b36_relations.txt:14,28` `evidence/b36_relations.txt:40` `evidence/b36_relations.txt:29-31` `evidence/b36_relations.txt:59-60` `evidence/b36_relations.txt:58,61-68` `evidence/b36_relations.txt:69-78`

## B37 - ROTATED VERBATIM to `docs/named-archive-s351-b76-rows.md` (sha1 `5a3ca8921f24935da004e97b54b64c8c446ad8a0`, 1447 B): (s339-chain1, BUILD 8/8, zero box; 14 mutants, review #408 hardened) - the TREATY LIFECYCLE: `0x40` arms a 50-tick cell; the countdown is it. One line per archived claim:
- countdown = 10 insns 0x5552b6..0x5552d4 (`and al,0xbf`@0x5552d1) with ONE exit 0x5552d9, so a zero cell stores NOTHING; 4 arms of  [V MU1-4 MU13]
- parity 2048 pairs, 0 disagreements, expiry at tick 50; replay: re-arm t30, status t40, expires ONCE at t79 [V MU5-7 MU12]
- PEACE 0xffee7faf clears 0x40 -> NULL expiry (50/50); WAR 0xfaeef378 KEEPS it (0x78) -> real clear (0/49); 0 of 11 cell refs inside [V MU8]
- 0x800000 TREATY ON: an exhaustive 256-mask sweep - 240/240 masks with a 0x17 bit clear it, the 16 without keep it; expiry cannot ( [V MU9]
- six rivals differ (min 1 config); ACCEPTANCE `python3 -u -m sim.treaty` PASS 8/8 `5dd4119bd1882d1d`, twice identical [V MU10-11]
- UNMODELED: nouns of 0x800/0x20000/0x400; FUN_00552970's role; one upkeep pass == one turn [lead]
- path tokens: `evidence/b37_treaty.txt:14,:33` `evidence/b37_treaty.txt:39,:49` `evidence/b37_treaty.txt:55` `evidence/b37_treaty.txt:61` `evidence/b37_treaty.txt:76` `evidence/b37_twice.txt:2-3`

## B38 - ROTATED VERBATIM to `docs/named-archive-b86-b38-rows.md` (sha1 `a070e9fe6559e8b8facdef5c8aafedf87a4dd0f2`, 1613 B): (s342, BUILD 9/9, zero box; 12 mutants) — the `#SOCIO` SE-effect matrix is EXECUTABLE: `sim/socio.py` builds the 4x4x11 grid off. One line per archived claim:
- grid = 4 categories x 4 choices x 11 columns, entry = signed `+`/`-` prefix [V MU2 MU10]
- parity: Police State `[0,-2,2,0,0,2,0,0,0,0,0]`, Free Market [V MU3 MU4 MU10]
- application: 4 settings -> one 11-vector, exclusive per category, linear over [V MU5 MU7]
- consumer: bit-24 triple (category, choice, signature) — 12 add / 4 reject, [V MU4]
- NEGATIVE: `0x92babc` is NOT an input to `0x94e48c` — 0 matrix operands in the [V MU6 MU11]
- rivals FAIL: sign-only (-1 vs -5), mirrored columns, all-cells accumulate, row [V MU8 MU3]
- OPEN: which live event selects a category (UI path); row 3 reachability (M376) [OPEN]
- path tokens: `evidence/b38_socio.txt:78` `evidence/b38_mutate.txt:14` `evidence/m376_socio_grid.txt:42-43`

## M371 - ROTATED VERBATIM to `docs/named-archive-b99-m344-m348-m371-rows.md` (sha1 `e23b859afde344e80b43f2ac4d0d78e448903995`, 1679 B): (s337-chain2, STATIC 18/18) — the war-initiation hosts' 0x8 IS COMMLINK: contact (0x8) and vendetta (0x10) are TWO bits; the setter makes contact an. One line per archived claim:
- HOSTS/SETTER: 6/10 host setter calls carry bit 8 — FUN_00554350 0x80000008@0x554389 + 0x88000008@0x554426, FUN_00554d10 0x18@0x554e88, FUN_005551e0 [V MU1-2,5-8]
- WAR ALONE: 16 callers name 0x10/0x8010/0x50 with NO bit 8 (both FUN_005076d0 exits) — contact is supplied by the setter, never requested [V MU9-12]
- PEACE keeps bit 8 (only 0xffee7faf clears 0x10, of three masks x2 sites); CONTACT ALONE: 4 exact-0x8 writes (new game 0x5a7c0a, council 0x42999d, [V MU3-4,13-15]
- READ AS PREDICATE: `(rel&0x40018)==8`@0x555491, `(rel&0x18)==8`@0x555502; FUN_00554d10 `test al,0x10`@0x554e6b before 0x18 [V MU16-18]
- NOUNS id 8 = labels.txt:886 "Commlink", 0x10 = :657 "Vendetta"; RIVAL '8=war companion' DEAD on 3 predictions; pending masks measured (3x0x88000008, [V MU19-20,26-27]
- ACCEPT `PASS M371: 18/18 digest 4e82206112fe63ad` (`evidence/m371_war_contact.txt:128`), twice byte-identical (`evidence/m371_twice.txt:4`); harness [V]
- path tokens: `evidence/m371_war_contact.txt:8` `evidence/m371_mutate.txt:35`

## M374 - ROTATED VERBATIM to `docs/named-archive-p58-ans-m374-m336-rows.md` (sha1 `ffbf3f01f2095534a8828e5f25e517a956a34e83`, 1135 B): (s338-c2, STATIC 23/23). ACCEPT `scripts/m374_semaphore_bits.py` -> **`PASS M374: 23/23`** `705bd8cd7ed3f705` (`evidence. One line per archived claim:
- 0x92bf0c bits 23/24 <- 0x985ae8 <- `test eax,0x10000/0x20000 [V MU1 MU2 MU3 MU11 MU12]
- RULES word = 18 bits: 0x985ac4 bits 0..15 (one ecx load @0x4 [V MU4 MU5 MU13 MU14]
- #RULES 18 items = 18 bits (#AIEDITOR 11/11, contiguous 0..10 [V MU6 MU15 ALGO1]
- bit23: 0x59ef11 five rand fields + 0x5a1446 pairing arm; bit [V MU7-MU10 MU16 MU17]
- script keys are PE strings RULES/AIEDITOR/AIEDITOR2/SCENRULE [V MU18]
- OPEN: the 12 slots' identity (SE-choice/agenda grid, INF); b [INF]
- path tokens: `evidence/m374_semaphore_bits.txt:76` `evidence/m374_mutate.txt:23`

## M376 - ROTATED VERBATIM to `docs/named-archive-b45-m376-rows.md` (sha1 `f71dc6a4edc760dc956f886bbd3152e32ade6b23`, 2051 B): 0x92babc = the alpha #SOCIO SE-effect matrix, one word table (s339-c2 STATIC 29/29). One line per archived claim:
- GEOMETRY (emu of 0x5a11ca..f3): `0x92babc + 0xd4*a + 0x2c*b`; cell = 11 dwords (@0x52b822/0x5a1203/0x57ab94); rows `0x350/0xd4`=4, [V MU1-MU9 MU30 MU31]
- SOURCE FUN_0057a070 = alpha `#SOCIO`: 11 keywords into 0x9270c0 (capacity `(0x927538-0x9270c0)/0x68` from the compare/stride insns [V MU10-MU12 MU32 MU26]
- COMPUTED: 4 EMPTY cells = choice 0 (Frontier/Simple/Survival/None); the other 12 each have a first POSITIVE column (Police State - [V MU11 MU12 ALGO1]
- CONSUMER bit24: registry idx `3a+b` (12 dwords), a=`rand%3`, b=`rand%3+1` from **rand 0x64c6f0** (both cdq/idiv legs), first `>0`; [V MU13-MU20 MU27 MU28]
- READER 0x4a66d9: cat -> `[0x92ba98+d*0xd4]` NAME, choice -> `[0x92baac+d*0xd4+e*4]` NAME (row+0x14); both via formatter 0x4237c0 = [V MU22-MU24 MU29 MU33]
- RIVALS FAIL: 11 columns != 7 #FACTIONS `:81`; cell stride 0x2c = 11 dwords, not 12 `:82`; row 3 (Future Society) never sampled `:8 [V MU7 MU13 MU25]
- OPEN: rows 0..2 only (INF: agendas are Politics/Economics/Values); 8th write 0x92a7fc is 0x58c past block end 0x92a270; +0x594 con [OPEN]
- tokens: `evidence/m376_mutate.txt:36` `evidence/m376_socio_grid.txt:115` `scripts/m376_socio_grid.py`

## M373 - ROTATED VERBATIM to `docs/named-archive-b45-m373-rows.md` (sha1 `834ab179e0272a9c0623e0017d3ed94398f7d935`, 2043 B): the pending-vendetta consumer FUN_005551e0, bit 31 not gated once bit 13 is set (s338-chain1 STATIC 19/19). One line per archived claim:
- CONSUMER: 6 bit-31 touch points — READ 0x55573c, CLEAR 0x555750 + store 0x555758 (own), CLEAR 0x55578a + store 0x555792 (mirror),  [V MU1,5,13,14]
- GUARD: conditional — `je 0x555809`@0x555741 (not pending) and `jne 0x555809`@0x55574a (bit13 set) both reach `and ah,0xdf`@0x55580 [V MU2,3,15,16]
- BIT 27: ZERO immediates inside the pass; 5 word-form `test` reads in 4 fns (0x5230f0/0x532a2c/0x54687b/0x5526ce+0x55278f); STICKY  [V MU8]
- STORES: 41 register stores (+0 `and/or/xor [word],imm`, +0 `mov [word],imm32` shapes) — 33 cannot clear bit 31, the ONLY 2 literal [V MU6,7,11,12]
- SECOND CLEARER: FUN_005518f0 (`not edx`) / FUN_00551cf0 (4th arg 0) clear a CALLER mask — 66 sites, 46 with a contiguous >=3-push  [V MU9]
- UNRESOLVED: ~~the noun of bit 13 (0x2000)~~ **ANSWERED by `## M381`** (0x2000 = PEACE, two setters); 0xdd9bc3c0@0x4da404 (flag = c [OPEN MU10]
- tokens: `evidence/m373_mutate.txt:20` `evidence/m373_pending_vendetta.txt:165` `scripts/m373_pending_vendetta.py`

## M378 - ROTATED VERBATIM to `docs/named-archive-b110-m389-rows.md` (sha1 `2f132a604b3877a55806f764ecc01d0e37c0e36c`, 1001 B): (s340-c1) — 0x800 = TREATY IN FORCE, 0x20000 = an OUTSTANDING request; FUN_00552970 is NOT a 0x800 setter. ACCEPT `scripts/m378_bit_nouns.py` **.

- sign arm (`and 0xfffdfbff`+`or 0x840`) sets {0x800,0x40}, clears {0x20000,0x400}, arms 0x94d4c8=0x32 [V MU1,2,12,14]
- arm B `or eax,0x20000`@0x555405 on the SAME load; only entry `jge` on [pair+0x94d820]>=0 [V MU4,5,16]
- PACT `test al,0x1`@0x555371 -> `and 0x20c00` clears all three [V MU6,7,15]
- 0x20000: 0 readers; 0x800 only in the 0xc00 cluster + 0x810; 0x400 + `test ah,0x4`@0x5552ff [V MU8,11,13]
- FUN_00552970: 0x552ce6 sets 0x40, 0x552cca clears 0x20; both `and 0xfffff3ff` hit SIBLING +0x94d468 [V MU9,10]
- nouns: 0x800 V, 0x20000/0x400 INFERRED [INF]
- path tokens: `evidence/m378_bit_nouns.txt:115` `evidence/m378_mutate.txt:19`

## M379 - ROTATED VERBATIM to `docs/named-archive-b110-m389-rows.md` (sha1 `400d4f4ec4220304b467b344d7976216e49c824b`, 1049 B): (s340-c2, 31/31) — +0x594 has 2 readers (AI SE scorers); 0x92a7fc is a POINTER — M376 OPEN RETRACTED.

- READERS: 2 loads `[k*0x59c+0x927b24]` — 0x5a1eac (>0 adds `[0x94e488+k*0x82f*4]`, <0 rejects) / 0x54696c (`[0x94d67c+..]`, neg -> msg 0x546983) [V MU7 MU8 MU11 MU12]
- NO static +0x594 store (RMW-inclusive classifier); 0x4ffff2 `[reg+0x594]` = malloc'd dword array (ds:0x997b20) [V MU15 MU22]
- LOOP: CFG interpreter over 0x5a1160..0x5a121c => 7 bodies, 6 back-edges, stores 0x9280b0..0x92a268 [V MU1-MU6 MU19 MU21]
- RETRACTION: 0x92a7fc = terminal POINTER (seed+7*0x59c), never an immediate or store [V MU18 MU2 MU3]
- EXTENT: 8 rec = 0x2ce0 B (save x2; walks end 0x92a270 = scalar global; no rec-8 operand) => no 9th slot [V MU13 MU14 MU16 MU20]
- OPEN: copied-record readers / split displacements not excluded [OPEN]
- path tokens: `scripts/m379_field594.py` `evidence/m379_field594.txt:85`

## M382 - ROTATED VERBATIM to `docs/named-archive-b94-m367-b32-m382-rows.md` (sha1 `571330ca9451f376f91ee5e0c447fb73bea30344`, 1963 B): (s341-c2, 35/35) — the 0xc00 cluster = **15** readers (every mask meets 0xc00); 0x5468c7 is NOT one; 0x5552ff is the only 0x400-only reader. ACCEPT. One line per archived claim:
- POPULATION 15 = 5 inline pair-tests (0x4ec9c3 0x523a7c 0x563165 0x56a8a2 0x5859ae) + 8 register + 2 that ask 0x800 alone (0x558cbd/0x56c153, 0x810) [V MU1 MU4 MU6 MU10 MU17]
- paired inline masks: 0xc30 / 0x40c30 / 0xc30 / 0xc10 / 0xc11 — all five ⊇ {0x400,0x800}; extras {0x30,0x40030,0x10,0x11} per-caller [V MU2 MU3 MU5]
- RETRACTION: 0x5468c7 asks bits **2 [V MU8]
- register readers: 144 loads scanned (bounded 8-insn, stops on a write to the base) -> 8 (0x503727 0x546cde 0x5552ff 0x5567bb 0x558b9d 0x559d04 [V MU7 MU9 MU11 MU13]
- 0x5552ff = lone 0x400-only -> gates M378's proposal roll; 0x560b77 = lone 0xc00-only [V MU7 MU9 MU22]
- the ask: `(pair & mask) != 0` = an accord standing -> veto hostile action (0x4ec9c3 -> 0x4ed94e; 0x5859ae -> 0x587078) or cooperative selector [V MU16 MU23 MU11 / INF for the action nouns]
- hosts: the 15 span 8 functions (5 for the named 6); AI hub FUN_0055f650 holds 5 of 15; 2095-fold proved at all 5 inline sites (seed mov + register [V MU12 MU14 MU15 MU19]
- 9 dynamic-mask sites CLOSED by M385: no site can ask 0x800 or the 0xc00 pair; 0x400 IS asked at 0x4dacf7/0x4dad22 (so 0x5552ff is not alone) [V M385]
- OPEN: register-through-copy / stack-copy readers and uses beyond the 8-insn window (M385 walked only the 9 sites) [OPEN]
- path tokens: `scripts/m382_treaty_readers.py` `evidence/m382_treaty_readers.txt:131` `evidence/m382_mutate.txt:29`

## M385 - ROTATED VERBATIM to `docs/named-archive-b110-m389-rows.md` (sha1 `b354cd340682437df9aff1813467927e2d672b9e`, 1054 B): (s342-c3) - nine dyn-mask 0xc00 sites: 7 PROVEN + 2 DEAD-INF; no 0x800, no 0xc00 pair; 0x400 ALONE at two (M382 sole-0x400 RETRACTED).

- 4 CONST, 4 STACKARG (`[ebp+8]`, literal push), 1 ORIMM; defs dominate [V MU1-4 MU21-22 MA1 MA6]
- 4 literal sites in FUN_004dadd0 (entry law; index.csv 9/9) [V MU2 MA4 MA5]
- FUN_004dabb0: 0 call insns, 0 dword refs -> DEAD-INF [V MU5 / INF]
- FUN_004dacc0: 4 callers push {0x20,0x2000000,0x400,0x40000} -> 0x400 ALONE at 0x4dacf7/0x4dad22 [V MU6-10 MU24]
- RETRACTION: 0x5552ff not the sole 0x400 reader (3 total, pop 15->17) [V MU24-25]
- 0x574a66 masks {0x20,0x30} [V MU11 MU12 MA2]
- 0x800 / 0xc00 pair at no PROVEN site [V MU18 MA3]
- OPEN: FUN_004dabb0 entry; 0x551cf0 arg noun -> ANSWERED by M390 (`## M390`) [CLOSED]
- path tokens: `scripts/m385_mask_walk.py` `evidence/m385_mask_walk.txt:140`

## M390 - ROTATED VERBATIM to `docs/named-archive-b110-m389-rows.md` (sha1 `95a21ef4f4f8d9f8e065d6a16773ee4bfe7e1da5`, 1020 B): (s343-c3) - 0x4dabb0 DEAD-INF, every PE32 dispatch form; 0x551cf0 arg4 = SET/CLEAR. `scripts/m390_entry_noun.py` -> **`PASS M390: 47/47`**.

- 0 `call`/`jmp`/VA-imm; predecessor `ret 4`; of 4288 indirect sites, 0 family address [V MU1 MU2 MU3 MU5 MU16]
- 0 stored VA in 3,067,904 B; CTRL 0x4dab90 once at .rdata 0x677ff8 (187 run) [V MU3 MU4 MU12]
- CENSUS LAW: ImageBase 0x400000, DllCharacteristics 0x0, reloc dir (0,0) [V MU6]
- not a fold: 6/48 match 0x4dac30; fields 0x94d448 / 0x94d468 [V MU7 MU15]
- 0x551cf0: flag!=0 = OR + 0x40 -> 0x94d4c8=0x32; ==0 = NOT+AND; 1 row a*0x82f+b [V MU8 MU10]
- callers 36 = 26 one / 6 zero / 4 reg; 28/36 `add esp,0x10`; M385 gate 0x4dad05=1, 0x4dad30=0 [V MU9 MU11 MU13]
- OPEN: arithmetic address (split imms) [OPEN]
- path tokens: `evidence/m390_entry_noun.txt:188` `evidence/m390_mutate.txt:36`

## M386 - ROTATED VERBATIM to `docs/named-archive-b110-m389-rows.md` (sha1 `61ca9462e59ff5fa13f7f0a6d376bbac2e505cc1`, 1200 B): (s342-c4, 55/55) — +0x94d820 = X of a per-faction PAIR (+0x94d824 = Y) at +0x3d8 — not a deadline/counter; M378's guard reads the PARTNER row. ACCEPT.

- PAIR: 6 paired writers (5 -1 both, 1 copies a UNIT x,y) + lone X=-1 0x55fce0 [V MU1 MU2 MU10 MU11 MU15]
- MAP COORDS: (Y*0x692184+X>>1)*44+3 tile 0x92ae14; FUN_004e34f0 bounds x/y vs 0x92a378/7c [V MU3 MU9]
- 0x20000 arm's only entry `jge 0x5553ac` tests [ebx+0x94d820], ebx=0x20bc*esi = PARTNER row [V MU4 MU8]
- NOT deadline/counter: 0 RMW, 0 0x985afc compares, 0 absolute forms [V MU5 MU6 MU12 MU14]
- 0x20000: 0 readers on the RELATIONS dword (control: 373 tests); clear `and 0xfffdfbff`; gate = partner marker [V MU7 MU13]
- marker noun INF = "unit-of-interest" tile; PARTNER gate why = OPEN [INF/lead]
- OPEN: 9 dynamic-mask inline sites (`test [mem],reg`) unread; register-through-copy / stack-copy readers and uses beyond the 8-insn window unwalked [OPEN]
- path tokens: `scripts/m386_marker_pair.py` `evidence/m386_marker_pair.txt:143` `evidence/m386_mutate.txt:19`

## M384 - ROTATED VERBATIM to `docs/named-archive-b110-b26-m343-m314-b78-rows.md` (sha1 `9462c49d5057908a630afe4e6403f55195d3d437`, 1416 B): (s342-c2, 33/33) -- WHO SETS 0x400: 2 hardcoded ORs + the pair-mask API; never at the field displacement. `scripts/m384_bit400_writer.py` -> **. One line per archived claim:
- 42 pair writes = 27 direct whole-dword movs at `[..+0x94d448]` + 15 through `lea [idx*4+0x94d448]`; ZERO and/or/xor at the displacement [V MU8 MU10 MU19]
- hardcoded setters: 0x5534ae `or ch,0x4` (FUN_00553350), 0x555a6b `or ah,0x4` -> 0x555a6e (FUN_005551e0), both onto a reloaded pair [V MU1 MU2 MU3 MU9]
- 0x555a6e gate: `test ah,0xc` jne out, `test al,0x20` -> 0x800 arm, else 0x400 [V MU12 MU13]
- API: FUN_00551a20(0x551be8 0x551c0d) + FUN_00551cf0(0x551d22) OR arg2; arg3=1 set / 0 clear [V MU7]
- 106 callers, 95 masks resolve: 5 set 0x400 (0x41b2d2 0x4cd6f6 0x5470d6 0x59aef0; 0x594cf7 0x420), 2 clear (0x4db11b 0xc20, 0x519bb5 0xc00) [V MU4 MU5 MU6 MU15]
- FUN_00551a20: one arm ANDs `0xfaeef378` (~0x05110c87 carries bit 10 -> wipes 0x400), then ORs [V MU20]
- OPEN: 7 runtime mask args (0x4dadxx, `[ebx+0x18]`), 4 passthrough; FUN_004dacc0 is a caller-mask SET/CLEAR gate whose 0x400 caller is M385 `:55` (8th [OPEN]
- path tokens: `evidence/m384_bit400_writer.txt:280` `evidence/m384_mutate.txt:26`

## B39 (s343-chain1, BUILD 12/12, zero box; 12 mutants) — the relations API family: four entry points, TWO words. **`PASS B39: 12/12`** `1c0a06e178521ef3` (`evidence/b39_relapi.txt:48`), re-run identical; `RUN PASS 12 mutants, NO-OP MU9` (`evidence/b39_mutate.txt:13`).

| claim | cite | conf |
|---|---|---|
| four relation APIs separated by FIELD: `0x551a20`->A `0x94d448` (8 stores), `0x551cf0`->A+lease `0x94d4c8` (3), `0x551c40`->**B `0x94d468`** (4), `0x551d70`->B (2) | `:29` | V MU1 MU2 |
| all four carry the `f*2095` row scale; `0x94d468-0x94d448 = 0x20` = 8 dwords of the SAME per-faction block (M297) | `:30` | V MU1 MU6 |
| `0x551c40`'s two OR stores take DIFFERENT partner registers (`eax`, `ecx`) — word B is written BOTH directions in one call, and no store of it touches A | `:29` | V MU2 |
| the `test bl,0x20` arm of `0x551c40` ANDs `0xffffffbf`: it CLEARS `0x40` and does not set `0x20` (seeded 0x2050 -> 0x2010) | `:32` `:34` | V MU3 |
| `0x551cf0` ORs the mask into A; the lease store's own immediate, read from the dump, is `0x32` (B37 parity) | `:32` `:35` | V MU2 MU3 |
| peace block order: `0x551a20(esi,edx,0x50)`, `0x551a20(esi,edi,0x1)`, `0x551c40(esi,edi,0x2000)` (`0x523f3c`/`4c`/`58`) | `:38` | V MU10 |
| host guard chain pinned from the bytes: `test al,0x1 / je 0x523f38`, `test eax,0x2000000 / jne 0x523f7a`, `cmp esi,edi / je 0x523f60` | `:39` `:40` | V MU12 |
| `0x2000000` skips the block only when A-row bit0 is SET; bit0 CLEAR runs the writes and never consults it; a self-pair skips only the `0x1` and `0x2000` writes | `:42` `:43` | V MU11 MU5 |
| `0x551d70`'s 4th argument is a mode: set ORs the mask into B, clear ANDs its complement | `:31` `:35` | V MU7 |
| M381's `0x2000` PEACE also lands on word B (via `0x551c40`) — PEACE is carried in BOTH words | `:34` | V MU1 |
| four rivals die on the printed numbers: one-matrix, B-as-mirror, unconditional `0x1`, `0x94d468` as padding | `:44` | V MU5 MU1 MU2 |
| OPEN: the noun of the `0x1` write on A (M364's PACT candidate), every noun on B, and which readers read B | `:38` | OPEN |
| CORRECTION (M391): NOT "one arm" — the pair dword takes **3 masks x 2 rows** = 6 ANDs (0x551a88/af 0xffee7faf, 0x551b17/42 0xfaeef378, 0x551b98/bf 0xff7fffff), each gated on a different mask-arg bit (0x7 / 0x10 / 0x17); only the 0x10 arm clears 0xc00 | M391 `:12-40` | V MU1 MU8 MU11 MU12 |

## M391 - ROTATED VERBATIM to `docs/named-archive-s351-b76-m391-rows.md` (sha1 `e1275f249ee8305093dc197c04c640d3a88642d9`, 1975 B): (s343-c4, STATIC 53/53) — `and 0xfaeef378` is not a blanket and not the 0xc00 clear: 3 gated masks x 2 rows, and the explicit clears use the. One line per archived claim:
- FUN_00551a20 holds 6 pair-dword ANDs = 3 masks x 2 rows (owner/partner); the +0x94d468 sibling's 2 ANDs are in FUN_00551c40, not h [V MU1 MU12]
- arms gated on the MASK ARG: 0x7 -> 0xffee7faf (clears 4,6,15,16,20), 0x10 -> 0xfaeef378 (clears 0,1,2,7,10,11,16,20,24,26), 0x17 - [V MU8 MU11]
- 0xc00 clear population on the pair = **5 instructions / 2 functions**: 0x551b17 0x551b42 (0xfaeef378) + 0x55538c (0xfffdf3ff, both [V MU2 MU9 MU10]
- explicit 0xc00 clears are **not** the blanket: both are `FUN_00551cf0(...,set=0)` calls — 0x4db11b mask 0xc20, 0x519bb5 mask 0xc00 [V MU5]
- 0 of 65 resolved masks to FUN_00551a20 carry 0xc00, so all 24 WAR-arm callers drop 0xc00; the 5 setters pass 0xc00 through FUN_005 [V MU5]
- survival (masks read off the stream, G5.0): all-arms net `0xfa6e7328`; a TRUCE write preserves 0xc00 (`0xff6e7faf`); vectors (0x80 [V MU3 MU6 MU7]
- OPEN: 3 opaque set=0 masks to FUN_00551cf0 -- 0x4dad30 is FUN_004dacc0's clear leg and CAN carry 0x400 (M389: masks {0x20,0x200000 [OPEN]
- path tokens: `scripts/m391_blanket_clear.py` `evidence/m391_blanket_clear.txt:139` `evidence/m391_twice.txt:139` `evidence/m391_mutate.txt:20`

## M392 - ROTATED VERBATIM to `docs/named-archive-b110-m389-rows.md` (sha1 `b6c82124c9b080a72b432e1276fa398b7fb15825`, 1010 B): (s343-c5 10/10) — UNINIT leg LIVE: 1/65 pass the zero guard. **`PASS M392: 10/10`** `3b27a4bd7c31181b` (`evidence/m392_caller_census.txt:146`; 22/22.

- 65 direct calls (22 fns + unindexed 0x5844b6); msg = movsx WORD [ebp+8], guard [ebp+0x1c] 15R/0W [V MU0 MU0b MU1 MU9 MU14 MU15]
- 64 push guard=1, ONE (0x52d873) pushes 0; 65/65 straight-line decode [V MU2 MU3 MU1b MU16 MU5]
- 49 literal ids; 0x16 once (0x58459d; live wrapper 0x584580, caller 0x5355eb), pushes 1; 1 expression id [V MU4 MU4b MU12]
- joint 0 close/1 open: ebx single def 0x52bd33 <- [ebp+8], CFG back-reach; entries only on record word 0x1101/0x4101, 18-instr block, 0 +0x10 tests [V MU6 MU7 MU8 MU10 MU13 MU17 MU18]
- verdict 64 PRESERVE + 0 closed + 1 LIVE-UNINIT + 0 arithmetic-dead [V MU5]
- OPEN: the record's +0x10 writer (does a 0x1101/0x4101 record carry 0x16?) [OPEN]


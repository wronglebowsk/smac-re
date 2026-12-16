## B75 (s350-b44, P34, 7/7, 8mut NO-OP MU8) — checkpoint/resume (`sim/checkpoint.py`). `sim.checkpoint` -> **`PASS B75: 7/7 gates  digest 953df090e2ab3b41`** (`evidence/b75_checkpoint.txt:22`); `b75_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU8`.
| claim | ev | conf |
|---|---|---|
| G0 pins/schema N=20; G1 live @20 y2170 nb22 uo3 ev140 slot3 == prefix | `evidence/b75_checkpoint.txt:3`, `:6` | V MU1 MU2 |
| G2 resume digest/blob == uninterrupted: new 953df090e2ab3b41 sav cacf0e33cf43875d | `evidence/b75_checkpoint.txt:9` | V MU3 |
| G3 Tier A resumed SCORE 30 div None nb/uo 30/30 comp [23,28,32,37,41,46] loss [17,18,19] | `evidence/b75_checkpoint.txt:12` | V MU4 |
| G4 alt N=1/45 sav digest; G5 noop==digest, tampers differ, bad schema/mode/sha rejected | `evidence/b75_checkpoint.txt:15`, `:18` | V MU5 MU6 |
| G6 cp sha 9815f0206c5f0a52 x2; resume x2 same | `evidence/b75_checkpoint.txt:21` | V MU7 |
| OPEN: sim JSON only; no .SAV/orders/combat/diplo/UI | `evidence/b75_checkpoint.txt:1` | OPEN |

## B74 (s350-b46, P33, Tier B 6/6, 6 mutants NO-OP MU7) — UI click dispatch (`sim/uiinput.py` over B68 `sim.uiflow` models from `script_parsed.json`). `python3 -u -m sim.uiinput` -> **`PASS B74: 6/6 gates`** `digest c3443ba32d057216` (`evidence/b74_uiinput.txt:13`); 6 mutants NO-OP MU7 (`evidence/b74_mutate.txt:8`).
| claim | evidence | conf |
|---|---|---|
| G0 pins 1357 panes, 20 screens, 115 regions, per-screen counts (TOPMENU 7, FACTION 12, INGAME_HUD 4), table sha 6095c89db236b367, rects inside pane + per-screen disjoint | `evidence/b74_uiinput.txt:7` | V MU1 MU3 MU5 |
| G1 26/26 path clicks resolve to one region (plan_region 26/26), log match 26, action relation 26/26, ctl_match 26/26 == direct UI.click control, TOPMENU->FACTION->INGAME_HUD, final INGAME_HUD faction 2 UNIV toggle 3 turn 2 year 2102 | `evidence/b74_uiinput.txt:8` | V MU3 |
| G2 26 region-name + 26 action-code pins (TOPMENU/item:0 START GAME; FACTION/listbox:2 UNIV; INGAME_HUD/button:TURN COMPLETE); 26-step dispatch transcript | `evidence/b74_uiinput.txt:9`, `evidence/b74_uiinput_path.txt:3` | V MU2 MU3 |
| G3 off-pane rejected: outside screen/pane OFF_PANE, pane padding/adjacent-chip gap GAP, state+log unchanged, raw click NOOP | `evidence/b74_uiinput.txt:10` | V MU4 MU5 |
| G4 115 region centres+inner corners resolve own region; step-8 lattice sweep over full 800x600 screen 0 overlaps; region areas <= pane area | `evidence/b74_uiinput.txt:11` | V MU5 |
| G5 determinism content digest 45267ddb7c5eca09 x2; ACCEPT digest c3443ba32d057216 | `evidence/b74_uiinput.txt:12-13` | V MU6 |
| OPEN UNMODELED: pure coordinate->region mapping; widget rows only; un-routed panes action NONE; off-pane no feedback; UI not wired into sim.play | `evidence/b74_uiinput.txt:7` | OPEN |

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

## B72 (s350-b42, P31, 6/6, 15mut NO-OP MU15) — orders batch 2 (`sim/orders2.py`). `e3c5f704d867e175` (`evidence/b72_orders2.txt:51`); 15/15 NO-OP MU15 (`evidence/b72_mutate.txt:16`).
| claim | ev | conf |
|---|---|---|
| G0 alpha + PLANS[8] + tech cols + B47/16 sha16 + cost 9/16 + m53m x10/x9 + m54g (29,42) 18->19 1->2 69->69 | `evidence/b72_orders2.txt:6` | V MU1 MU2 |
| G1 20-row effect table mode+4/thr/rounds/mask b360b3fa608de168 + 9 tile thr | `evidence/b72_orders2.txt:13` | V MU3 MU4 MU5 |
| G2 cost 9/16/25, raise-only pay, non-pay 0, tech gates, remaps 0xa/5/0xe, class gate | `evidence/b72_orders2.txt:19` | V MU3 MU4 MU6 MU7 MU8 MU9 |
| G3 founding (29,42) 304B head 1d002a000303 18->19 1->2 69->69; save heads 4f917df60d346ba3; 6 refusals | `evidence/b72_orders2.txt:27` | V MU10 MU11 |
| G4 crawler +0xbc 6->7 +0xc0 3->4; 4 negatives | `evidence/b72_orders2.txt:33` | V MU12 MU13 |
| G5 12 actions alpha+diff; e8a6c613b23b7d8d | `evidence/b72_orders2.txt:48` | V MU3 MU4 MU6 MU7 MU8 MU11 MU13 MU14 |

## B66 (s349-b42, P25, 8/8, 9mut NO-OP MU10) — human-slot units_ours parity BOTH modes (`sim/humanparity.py` `HumanSlot.apply_round` as `sim.ai` `slot_hook` + `sim.play` `human_model_fn`). `sim.humanparity` -> **`PASS B66: 8/8 gates`** `f6d3159e570d500d` (`evidence/b66_humanparity.txt:36`), x2; 9 mutants NO-OP MU10 (`evidence/b66_mutate.txt:11`).
| claim | evidence | conf |
|---|---|---|
| G0-G2 start 2150/18/human3 base (28,42) pop3 head2 box5 cc0 c0 3 f0 3 d0 0, 6 units 5 homed; growth inert | `evidence/b66_humanparity.txt:7`, `:10`, `:13` | V MU1 MU2 MU3 |
| G3 --sav SCORE 30 == SCORE_SAV div None; uo/nb series 30/30 (`:16-17`) and ok at `:18`; G4 --new uo/nb 30/30 (`:21-22`) score 30 == SCORE_NEW div None ok `:23` | `evidence/b66_humanparity.txt:18`, `:23`, `:17`, `:22` | V MU4 MU5 MU6 MU7 |
| G5 50t: 6 complete r23,28,32,37,41,46 + 3 loss r17-19; == B60 standalone; final 9 | `evidence/b66_humanparity.txt:29` | V MU4 MU5 MU6 |
| G6 rivals no-slot 17 / price+1 23 / produced-homed 28 / pod-scan 3 / idle 6; G7 digest | `evidence/b66_humanparity.txt:32`, `:35` | V MU8 MU9 |
| sim.play pins SCORE_SAV 17->30; --sav 30 div None; --new 30 div None (B65 nb closed) | `evidence/b45_play.txt:18`, `:31` | V MU4 MU5 MU6 MU7 |
| B59 still 17 (FOUND_SCORE); regress b45m 15/15, b66m 9/9, b59m 8/8, b53m 10/10, b58m 9/9, b65m 9/9, b67m 11/11, 5 accepts PASS | `evidence/b66_regress.txt:3`, `:4`, `:6`, `:8`, `:10`, `:12`, `:14`, `:16`, `:18`, `:20`, `:22`, `:24`, `:26` | V MU4 MU8 |
| OPEN: loss target; produced +0x2e exempt; SE 0; price 9 parsed | `:29` | OPEN |

## B65 (s349-b44, P24, 7/7, 9mut NO-OP MU9) — `--new` n_bases timeline: B58 start + B59 recorded expansion (`sim/play.py`, `sim/newfound.py`). `python3 -u -m sim.newfound` -> **`PASS B65: 7/7 gates`** `digest 05d26b780c6ecb14` (`evidence/b65_newfound.txt:27`), x2 (`evidence/b65_shell_twice.txt:1-2`); `scripts/b65_mutate.py` -> `RUN PASS 9 mutants, NO-OP MU9` (`evidence/b65_mutate.txt:11`).
| claim | ev | conf |
|---|---|---|
| G0 6 input shas; golden 30 rows 2150->2180 18->23; log 7 FOUND cnt [18..23] + 2 DESTROY cnt [21,24]; POST 23 | `evidence/b65_newfound.txt:5` | V MU1 |
| G1 --new expansion wiring: start 2150/18/pl3/1/6, image 74d0f44ab9b9290b, POST 1be1d97caa11e29d, expansion True; 7 found == recorded at rounds [6,9,18,19,19,22,23] esi 0; 2 destroy cnt [21,24] sites (6,12,48),(6,1,43) rounds [19,29]; final 23, 5 survivors | `evidence/b65_newfound.txt:10` | V MU8 MU2 |
| G2 trace_m289:2-31 n_bases == GOLDEN_NB30 == play.GOLDEN_NB 30/30; --new 30/30 (18 t1-6, t4 18, 23@30); rounds 30-49 23 | `evidence/b65_newfound.txt:14` | V MU3 MU2 |
| G3 SLICE SCORE --new 17 == SCORE_NEW == lead; div turn 18 units_ours 6 vs 5; year/bo/nb 30/30 | `evidence/b65_newfound.txt:17` | V MU4 MU2 MU3 |
| G4 rivals: pod-scan 3 div turn 4 nb 20/18 first found r3; idle 6; dropped 17/30/30; 4 distinct scores | `evidence/b65_newfound.txt:20` | V MU5 MU2 |
| G5 determinism x2 digest 05d26b780c6ecb14 (trace 4549ce44f7dbe3a7); G6 --new == --sav 30-turn obs + streams + start bytes==seed | `evidence/b65_newfound.txt:23`, `:26` | V MU6 MU7 |
| ACCEPT: play --new SLICE SCORE 17 == SCORE_NEW 3->17, n_bases 30/30, B45 9/9 4549ce44f7dbe3a7 | `evidence/b65_play.txt:43`, `:45` | V MU2 |
| OPEN: units_ours t18 = P25/B66 (`evidence/b65_newfound.txt:17`); expansion law/destroy-last = B59 UNMODELED; board pins = P23/B64 | `evidence/b65_newfound.txt:17` | OPEN |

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
## B69 (s349-b43, P28, 5/5, 9mut NO-OP MU9) — combat law vs a recorded live fight (`sim/combatrecord.py`). `python3 -u -m sim.combatrecord` -> **`PASS B69: 5/5 gates`** `digest 5867277359c94474` (`evidence/b69_combatrecord.txt:17`); 9/9 (`evidence/b69_mutate.txt:10`); rotations `evidence/b69_named_rotate.txt:2`, `evidence/b69_named_rotate2.txt:2`.
| claim | ev | conf |
|---|---|---|
| G0 capture 55/689/264/18 shape, stride 52, sha16 0d837676bce64596 + provenance header, FUN_00502cd0 anchors, alpha 21/10/7 | `evidence/b69_combatrecord.txt:6` | V MU1 MU2 |
| G1 hit rule rA>rD -> defender damaged else attacker, struck byte +1, 2 live ties -> defender, 689/689 | `evidence/b69_combatrecord.txt:8` | V MU3 |
| G2 per-hit dmg == hit_damage (25 psi fights, 173 hits), maxHP == 10*clamp(reactor,1,3) + plan 0x0c -> 1 (15 designs), death at maxHP, persists 18 | `evidence/b69_combatrecord.txt:10` | V MU4 MU5 |
| G3 combat.resolve replays recorded designs/morale/rolls (exact roll consumption) -> winner/rounds/damage 47/47 | `evidence/b69_combatrecord.txt:12` | V MU6 |
| G4 unmodified base visible live: A==attack_strength 8/47, D==defense_strength 17/47; rest caller modifiers | `evidence/b69_combatrecord.txt:14` | V MU7 MU8 |
| OPEN: caller modifiers (SE (SE+8)/16), all reactor 1, 7 blank-design + 1 retreat excluded | `evidence/b69_combatrecord.txt:18` | OPEN |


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

## B62 (s348-b46, P21, Tier B 7/7, 10 mutants NO-OP MU11) — UI full new-game walkthrough (`sim/uiwalk.py` over `sim/uiflow.py`). `python3 -u -m sim.uiwalk` -> **`PASS B62: 7/7 gates`** `digest a9f7770701159c28` (`evidence/b62_uiwalk.txt:15`); 10/10 NO-OP MU11 (`evidence/b62_mutate.txt:12`).
| claim | evidence | conf |
|---|---|---|
| G0 pins 1357 panes/15 screens/17 steps/alpha counts (5,6,7); pane split 14+terminal; G1 17/17 coordinate hits, 15-screen path, faction 2 UNIV, toggle 3 | `evidence/b62_uiwalk.txt:8-9` | V MU5 MU6 MU9 |
| G2 transcript 20 lines disk==mem sha pinned, replay 17/17, tampered coord/target fail at step1 | `evidence/b62_uiwalk.txt:10` | V MU1 MU7 |
| G3 15 fresh-rendered PNG screens 1280x768 15/15 unique, combined sha pinned; G5 HUD sha + state ['FACTION 2 UNIV','RULES TOGGLED 1 [3]'] | `evidence/b62_uiwalk.txt:11,13` | V MU2 MU3 MU8 MU9 |
| G4 controls: truncated stops NEWBASE rejected; rival SCENARIO->ST_TERM rejected; outside NOOP; row+20 got 3 cur WORLDLAND detected | `evidence/b62_uiwalk.txt:12` | V MU4 |
| G6 determinism content digest 43a8953c4d341b91 x2; ACCEPT 7/7 digest a9f7770701159c28 x2 | `evidence/b62_uiwalk.txt:14-15` | V MU10 |
| OPEN UNMODELED: declared monospace render no PCX/animation/sound; HUD terminal mock; non-canonical branches in B55 G5; no persistence | `evidence/b62_uiwalk.txt:8` | OPEN |
## B58 (s348-b41, P17, 7/7, 9mut NO-OP MU9) — start parity: `--new` at m289 turn-0 (`sim/startparity.py`). ACCEPT `sim.startparity` -> **`PASS B58: 7/7 gates`** `digest c3d0bb8416f0f16f` (`evidence/b58_startparity.txt:26`), 9/9 (`evidence/b58_mutate.txt:11`); play 3 (`evidence/b45_play.txt:44`), pipe (`evidence/b53_pipeline.txt:77`).
| claim | evidence | conf |
|---|---|---|
| G0-G2 pins; hdr 2150/18/3/1/6, t1 2151/18/1/6 == seed/PRE 18 | `evidence/b58_startparity.txt:5`, `:8`, `:11` | V MU1 MU2 MU3 |
| G3 POST 23 == PRE 18 + 7F - 2D, 5 surv, 77d48caeb9fe3213; G4 start==seed bytes 74d0f44ab9b9290b, +5x304B | `evidence/b58_startparity.txt:14`, `:17` | V MU4 MU5 |
| G5 t1 18/1/6, score 3 (t4 nb 20!=18), POST rival 0; G6 digest x2 | `evidence/b58_startparity.txt:20`, `:23` | V MU6 MU7 MU8 |
| RATCHET SCORE_NEW 0->3, BASELINE 0->3; shift reddens | `evidence/b45_play.txt:17`, `evidence/b53_pipeline.txt:73` | V MU7 |
| OPEN: POST end-state; founder replay B59; seed header-only | `evidence/b58_startparity.txt:25` | OPEN |

## B59 (s348-b44, P18, 7/7, 8 mut NO-OP MU8) — AI founding/expansion parity: B44 loop applies the recorded m289 FOUND/DESTROY stream on the derived schedule (`sim/foundparity.py`, `sim/ai.py` hook). `sim.foundparity` -> **`PASS B59: 7/7 gates`** `digest 4b67bf7f27584b61` (`evidence/b59_foundparity.txt:28` x2 `:23`); 8/8 `evidence/b59_mutate.txt:9`; `sim.play --sav` SCORE 17 (`evidence/b59_play.txt:28`).
| claim | evidence | conf |
|---|---|---|
| G0 pins; 30 rows 2150/18->2180/23; log 7 FOUND cnt 18..23 + 2 DESTROY 21,24; POST 23 | `:4` | V MU1 |
| G1 K=11; earliest rounds 6,9,18,19(3),22,23,29; pref[k(t)]==GOLDEN_NB 30/30 | `:7` | V MU2 |
| G2 7 founds == recorded order; 2 destroys tail (6,12,48),(6,1,43); esi 0; POST 23 | `:12` | V MU3 MU4 |
| G3 nb == GOLDEN_NB 30/30; first found round 6 not 3; turn 4 nb 18 (was 20) | `:16` | V MU4 |
| G4 SCORE 17 == leading 17 == SCORE_SAV; div t18 units_ours (B60) | `:20` | V MU4 MU5 |
| G5 det x2; G6 rivals pod-scan 3, no-destroy 19/30 end 25, idle 6 | `:23`, `:26` | V MU6 MU7 |
| ACCEPT 7/7, 8/8 NO-OP MU8; sim.play --sav 17 (`:28`), PASS B45 9/9 (`:45`) | `evidence/b59_mutate.txt:9`, `evidence/b59_play.txt:28`, `:45` | V MU1-MU8 |

## B53 (s347, P12, 8/8 10mut NO-OP MU9) — pipeline terrain+growth+support/research+AI (`sim/pipeline.py`); re-measured at B58 over the 18-base turn-0 state (`PASS B53: 8/8` `digest 1bc8ac41eb2bdf7c`, `evidence/b53_pipeline.txt:77`).
| claim | evidence | conf |
|---|---|---|
| G0-G3 pins/start/50-turn e/p/t/b/u; start 18 bases; yields==sim.terrain 5 recycling; 66 grows 10/9 pop 49->120 | `evidence/b53_pipeline.txt:5`, `:58`, `:61`, `:64` | V MU1 MU2 MU3 MU4 MU10 |
| G4-G7 6 discovers/6 factions; 350 rows 794 chg 2446/61 deb; score 3==base rival 4; digest 1bc8ac41eb2bdf7c x2 | `evidence/b53_pipeline.txt:67`, `:70`, `:73`, `:76` | V MU5 MU6 MU7 MU8 |
| OPEN: base-tile only, special=0, home +0x2e assumed, SE 0, no RNG | `evidence/b53_pipeline.txt:77` | OPEN |
| ACCEPT 8/8, 10/10 NO-OP MU9 | `evidence/b53_mutate.txt:11` | V MU1-MU8 MU10 |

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

## B55 (s347-b46, P14, Tier B 7/7, 12 mutants NO-OP MU13) — UI pane-flow: headless event dispatch over `script_parsed.json` panes/geometry (`sim/uiflow.py`). `python3 -u -m sim.uiflow` -> **`PASS B55: 7/7 gates`** `digest 9693c58b6cc92f6a` (`evidence/b55_uiflow.txt:51`), on-disk PNG 1280x768 sha256 `ca0fe8ba0d7f34ed0e27149b8694dcb2be09209dc378cf7aac3fe32d11dbe531` (`evidence/b55_uiflow.txt:49`); `python3 -u scripts/b55_mutate.py` 12/12 NO-OP MU13 (`evidence/b55_mutate.txt:14`).
| claim | evidence | conf |
|---|---|---|
| G0 corpus 1,357 panes; 19 reachable routed; every target exists | `evidence/b55_uiflow.txt:8` | V MU1 |
| G1 hit-test on all 19 panes: row/lb/button centers, header/outside NO-OP, ROW_H=20, disjoint | `evidence/b55_uiflow.txt:10`, `:11-12` | V MU2 MU3 |
| G2 exe/alpha parity: 6 literals ascending + `FUN_005b2970();` call; model edges; alpha WORLDSIZE/DIFF/FACTIONS | `evidence/b55_uiflow.txt:13-16` | V MU4 MU5 MU8 |
| G3 coverage + rivals refused + 114-widget coord sweep lands declared targets; listbox select used | `evidence/b55_uiflow.txt:36`, `:39` | V MU1 MU6 MU7 |
| G4 coordinate walk TOPMENU>MAPMENU>6 worldgen>DIFFICULTY>USERULES>FACTION>PLANETFALL>NEWBASE>INGAME_HUD | `evidence/b55_uiflow.txt:41-42` | V MU5 MU8 |
| G5 branches/cancels/QUICK START bypass/NO-OP | `evidence/b55_uiflow.txt:43-48` | V MU3 MU5 MU6 MU7 MU8 MU9 MU10 |
| G6 on-disk PNG bytes hashed == pinned sha256, deterministic vs 2 renders | `evidence/b55_uiflow.txt:49` | V MU11 MU12 |
| OPEN: widget coords, chrome OK/Cancel, worldgen order after WORLDSIZE, cancel targets, GENDER/NAME not on exe chain | `evidence/b55_uiflow.txt:51` | OPEN |

## B54 (s347-b42, P13, 6/6, 9 mutants NO-OP MU8) — unit orders (`sim/orders.py`): alpha `#ORDERS` 9 rows -> model order bytes; terraform `#TERRAIN+4`; turn loop applies bytes. `python3 -u -m sim.orders` -> **`PASS B54: 6/6 gates`** `digest 275acfd0f4fd3856` (`evidence/b54_orders.txt:21`); 9/9 (`evidence/b54_mutate.txt:10`).
| claim | evidence | conf |
|---|---|---|
| G0 `#ORDERS` 9 rows mapped 9/9 to model bytes (row index != byte for 4..8); mapping digest 2dd5732812916f28; issuer FUNs = ORDERS.md docs | `evidence/b54_orders.txt:4` | V MU1 MU2 |
| G1 331 recorded verified transitions (sentry 291, hold 3, move-to-base 37) 0 mismatches | `evidence/b54_orders.txt:6` | V MU1 MU2 |
| G2 terraform mode+4 20/20 + issue 20/20; recorded 0x9/0xa/0x14/0xe; save census 269 bytes/269 units; 0x58 DECLARED | `evidence/b54_orders.txt:8` | V MU3 MU9 |
| G3 m37-m41 ladder parity, gated counts (m38 10, m37 5, road 2, magtube 4), final 0x108006/0x10800e | `evidence/b54_orders.txt:13` | V MU3 MU4 |
| G4 loop: stay orders stay; move 2 steps/6 MP clears; parity never arrives; wrap+seam; flag reset; road terr 2 rounds | `evidence/b54_orders.txt:15` | V MU1-MU6 |
| G5 raw anchor 75c70f4ec74e58a7 == pinned x2; rows digest 575f5ec4fd547725 | `evidence/b54_orders.txt:18` | V MU3 MU4 MU7 |
| ACCEPT digest 275acfd0f4fd3856; 9/9 NO-OP MU8 (`scripts/b54_mutate.py`) | `evidence/b54_mutate.txt:10` | V MU1-MU9 |
| OPEN: sentry patrol, convoy/road-to/tube-to, explore policy, 0x58 bit, +28 sub-mode, flags reset, AI/UI choice | `evidence/b54_orders.txt:22` | OPEN |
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

## M389 (s343-c2, 60/60) — 5 OPEN mask args = verbs. `scripts/m389_family_mask.py` -> **`PASS M389: 60/60`** `05a36a50540466f3` (`evidence/m389_family_mask.txt:113`); 27/27 (`evidence/m389_mutate.txt:31`).
| claim | ev | conf |
|---|---|---|
| 4 reg masks resolve in-fn @0x4daea3 `ebx=4`, 0x4daf07 `2`, 0x4dafcf `edi=0x1000`, 0x4db035 `0x2000` | `:19-23` `:32-34` | V MU1-3 MU15 MA1 MA5 |
| 7 FUN_0x6051fa-keyed arms; ladder {1,2,4,8,0x10,0x1000,0x2000}; SET on eax!=0; fall-through jmp past CLEAR | `:49-62` | V MU5 MU6 MU9 MU16 MU17 MA2 MA6 |
| 5 lows: 0x551a20 ORs ebx<-[ebp+0x10]; 0x5518f0 NOTs+ANDs; big arms: 1 0x551cf0 call, flag picks OR/AND | `:70-74` | V MU8 MU10 MU11 MU18 MU19 MA3 |
| 0x4dad30 mask = edi=[ebp+8] (2nd push); 4 callers push {0x20,0x2000000,0x400,0x40000}; 0x400 pushed once (0x4db0aa) | `:26-34` `:79-83` | V MU4 MU12 MU20 |
| entry FUN_004db480 live; FUN_004dab90 0 call sites + 1 .rdata slot VA 0x677ff8 | `:87-96` | V MU13 MA7 |
| OPEN: guard noun + 3 out-of-arm applies | `:64` | OPEN |

## M388 (s342-chain6, 39/39) — slot 0's agenda pair has NO writer; the SE commit writes the live grid only. **`PASS M388: 39/39`** `e03bfb351d33c64e` (`evidence/m388_agenda_slot0.txt:164`), x2 same; 19/19 (`evidence/m388_mutate.txt:22`).
| claim | ev | conf/mutant |
|---|---|---|
| randomizer: seed 0x9280b8, stride 0x59c, `mov ebx,0x1`/`cmp ebx,0x8` -> 7 records 0x927b2c..0x929cd4; slot0 0x927590, pair 0x927b14/0x927b1c; block 8*0x59c | `:12-21` | V MU1-5 MU14 |
| 4 censuses / 64,494 stores: 3 ctor, 2 at rec+0, 33 folded operands / 0 stores, 39 seeds none on the pair | `:23-34,68,109` | V MU11-13 MU19 |
| commit 0x4b2570: `[eax+ecx*4+0x94d658]` <- `[esi+edx*4+0xcf8]`, eax=f*0x20bc; 1 grid dword, 1 at +0x20, 0 in the block; handlers 0x4b5530/0x4b55d0 | `:139` | V MU8-10 MU16 MU17 |
| choice = rand%3+1 (1..3); 9 +0x58c loads: 5 0-tested, 3 name-pushed, 1 vs +0x590 => slot0 (0,0) = no agenda | `:148-149` | V MU6 MU7 |
| OPEN: slot 0's owner; 0x2ce0 is pushed to the save/load helpers (4x) | `:110` | OPEN |
## M393 (31/31) — pair 2 (+0x588/+0x590) has NO producer; 2 of 3 reads dead under `pair2==(0,0)`. `PASS 31/31` `72f86628daea0dd9` (`evidence/m393_pair2.txt:106`); 19/19 (`evidence/m393_mutate.txt:22`).
| claim | ev | conf/mutant |
|---|---|---|
| stride from two scorer sites (`0x522dd3..de`,`0x522e62..6d`) = 0x59c; anchors 927b14/18/1c/20; slot0 0x927590; 0x2ce0=8*stride | `:19-26` | V MU15-16 |
| 0 stores on cat2/choice2, 4 censuses (disp32 incl. RMW / per-function folded / string / seeds), 64,779 stores; ctrl = 6 first-pair stores | `:27-50,68` | V MU1-3 MU12 MU19 |
| block inside `.data` but past its file-backed end 0x6a9000 => loader-zero | `:13-14` | V MU4 |
| only byte writer = save/load mover FUN_00596540 (fread->[ebp+8]), args (file,1,0x2ce0,0x927590); 20 sites | `:72-77` | V MU2 MU10-11 |
| 8 refs, all mov/cmp, 0 stores; picker skip needs choice 0 but `and ecx,3` zero-skips; scorer needs a NONZERO cell == 0; mirror `A.pair1==(0,0)` FIRES via slot 0 | `:78-104` | V MU5-9 MU13-14 MU17-18 |

## Not yet named (candidates, ranked by `COVERAGE.md`)
- `0x5f6de9` — 305 callers, 550 B, 118 insns, no string literals
- `0x483470` — 292 callers, 556 B, 141 insns, no string literals
- `0x584010` — 249 callers, 108 B. **Known from M8**: the solo netcode "send" path that never fired in solo turns.
- `0x5a6330` — 224 callers, 1,596 B, 442 insns (big; likely a container/allocator helper)

## Method that worked (steps kept; the s32-s60 row pile rotated VERBATIM to `docs/named-archive-method-b10-era.md`)
Hygiene rotation #2 at s307 (M329 headroom, paired with `scripts/m329_named_rotate.py`'s M255-M258 move): 56 lines, 12,564 B, sha1 `16cd10eb5fc0`, byte-exactness asserted by `scripts/m329_named_rotate2.py`; git history is the trail.

1. `scripts/coverage.py` ranks by in-degree *after* removing compiler helpers.
2. `scripts/fn.py <addr> --max 40` - read the shape: parameter types, which globals it touches, what it calls, whether string literals appear (`grep -oE '"[^"]{4,40}"'` on the body; none => pure logic => look at field offsets instead).
3. Follow one callee to see what the primitive is (here `0x5dd09c` => graphics state wrapper => the caller is a drawing routine, not a data routine).
4. Write the row with the offsets that justify it, so a later session can falsify it fast.

The rotated tail is the B10 `## Not yet named` candidates plus the M24-M28 gdb/watchpoint rows, one line per row, gates/cites unchanged in the archive:
`0x582260 map_load_arrays` (2,724 -> `0x92a378`, 140,800 = W*H*22, 128) | `0x596850 save_load` (796 -> `DAT_00985ab8`, section table) | `0x597a70 load_save_blocks` (**corrected** from the `.MP` map loader) | `0x95da10 base_array` (37 x 304 B, count `0x985af4`, name +19, x +0, y +2) | `0x933278 unit_array` (119 x 52 B; +10 owner? no - **+10 is the TYPE INDEX per `## M327`**, owner +14) | `0x8f79e0 ui_singleton_base` (= what Ghidra prints as `in_ECX`; `+0x23bd4` = `0x91b5b4`) | `0x91b5bc selected_unit_index` | `0x91b5b8 orders_mode_flag` | `0x91b5c4 order_menu_pending` | `0x91b5f0`/`0x91b670 cursor_x_list`/`cursor_y_list` | `0x4d3f70 activate_at_tile` | `0x476580 map_widget_click`/`map_click_handler` | `0x4cffa0 issue_move`/`issue_attack_or_engage` | `0x4cdc70 exec_action_with_target`/`bombard_resolve` | `0x528930 submit_unit_action` | `0x512450 hotkey_dispatch_unit`/`order_menu_command` | `0x511960 hotkey_dispatch_cursor` | `0x512b40 key_handler` (+ the arrow-key block M27) | `0x920434 netgame_flag` | `0x92ae14`/`0x692184 tile_record_array` / map row-count | `0x934aa4`/`0x934ba8` unit records 119/124 | `0x5acc00 unit_can_act` (M327-corrected) | `0x5acab0 unit_idle_and_own` | `0x5acdb0 consume_all_movement` | `0x5ac650 unit_movement_total` | `0x529090 solo_order_dispatch` | `0x4d6fb0 issue_order` | `0x4cce50` named-order engine | `0x50cab0 refresh_selection_state` | `0x5010d0 tile_cursor_display` | `0x50ba00`/`0x50ba90 set_map_pane_mode` | the unit-record field map (`+17` order byte, `+18/+19` waypoint legs, `+20/+28` order tiles, `+40` MP used, `+41` last dir, `+42` watchdog) | movement cost 3 MP/tile, 6 MP/turn | `0x4e1f90`/`0x5255e0` arrow-move pre-gates. Load-bearing successors: `## M327` (+10), `## B25` (the container owns the coordinate space), `docs/named-archive-m32-m84e.md` (M32-M84e).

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
## M259-M261 (s204, PASS 14/14) — the per-faction mask band, the static map views, the 0x679f98 class — FULL rows VERBATIM at `docs/named-archive-m333-rows.md:6` (§rotation-1, s313-chain1 headroom rotation, sha1 `f78e7ef04359` — the region is bounded by an explicit terminator line, its line number AND full digest re-asserted by `scripts/m333_named_rotate.py --verify`); this stub governs. Pre-mutation-law registry (no MU ids — the harness era starts at `## M308`); the G-ids are the archive rows' own gates, and the byte-reads they printed are `evidence/m259_m261_census.txt` (`:30` SUMMARY 14/14, one invocation, 3.3 s).
- M259 the band: terrain record bytes +16..+43 (dwords 4..10) = the FACTIONS 1..7 per-faction copies of the record's `+8` master mask, `[terrain_base + 0xc + (row*0xb + fac)*4]` (faction 0 uses `+8`; both whole-array refreshes guard `test ebx,ebx / je`); writers CLOSED at 10 indexed + 1 walk store, every site named (G1-G6); 44 indexed reads in 25 functions (G7). **RETRACTS M240's "a record is two 22-byte map columns" for bytes 16..43** — the `.MP` "7 equal dwords == +8" (planetx 8192/8192) IS this band.
- M260 the views: the live 0x224b8 spacing occurs 0 times in the 3,067,904-B image — `immediates naming 0x224b8: 0; 4-byte LE pattern ... offset -1` (G8, `evidence/m259_m261_census.txt:16-17`); view 0 is static .bss at 0x8f79e0 (sole immediate store 0x5803e1, printed by G10 at `evidence/m259_m261_census.txt:21`; ctor FUN_00518820's only call site 0x580406, G9); the ctor's stores reach `this+0x23bec` = 146,412 B > the 140,472 stride, so the stride is not an object size (G10 `evidence/m259_m261_census.txt:20-21`); the save codec walks the 8 entries as POINTERS, clearing `*(p+0x1dd74)` for entries 1..7 only (G11). **CORRECTED IN PLACE by M262 — RETRACTED: "the ~140 KB views are not allocated"**: entries 1..7 ARE allocated at startup, 0x22480 B each, by the pointer-arithmetic `mov [esi],eax` at 0x5803bb (0 only on the alloc-failure path) — M262's own rows: `docs/named-archive-m332-rows.md` (G2), `evidence/m262_m264_census.txt:24` (11/11); 0x224b8 = 0x22480 + 0x38, a 56-B heap header (INFERRED).
- M261 the class: vtable 0x679f98 = 88 slots, 2 installs, 15 slots differ from ALL of 0x6717cc/0x671d94/0x67164c (G12); all 15 named with size + callee count (G13); ctor chains FUN_0062d630 <- FUN_0045a8b0(1)/FUN_005b3000(2)/FUN_00641f3c(3) and FUN_0062d764 <- 6 callers, incl. FUN_00636b1e = "Start a new session or..." (session chooser) and FUN_00493a10 = "Gamma Correction" (G14).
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
## M274 (s214, PASS 6/6) - the region loop is NEVER clamped to the 94-slot row; the spill lands in the sibling verdict array

| fact | evidence | status |
|---|---|---|
| the region loop has exactly ONE bound: `cmp ecx,0x80` at 0x558b1c (constant 128); ZERO capacity clamps (94/93/91) in the 4,235-insn body of FUN_00556690 | `scripts/m274_rowcap_census.py` G1, `evidence/m274_census.txt` | V (bytes) |
| **M277 RETRACTS (s218)** the SCALED reads of regions 94..127 land inside the SIBLING verdict array at 0x94eba8 - the max byte touched is +255 and the sibling starts at +256, so they read 68 B of rows 94..127 INSIDE the row's own cell. The loop-bound half (ONE bound 0x80, zero capacity clamps) and the verdict-array store census STAND. See `## M277` G3/G4 | G2 | SUPERSEDED by M277 |
| the row slot [ebp-0x18] read by the UNSCALED site has **15 stores** in the body (the fold 0x558038 among them) - single-writer attribution is UNSOUND; M273's whole-8380 cursor comes from one of the other writers (def-use pick) | G3 | V (bytes), OPEN (which writer) |
| a region whose verdict byte is nonzero gets `mov BYTE [ebx+rcx+0x94eda8],0x8` (0x557fdf) then `jmp 0x558b18` (0x557fe7) - it NEVER reaches either read site: this, not a shallow loop, explains M273's sparse events | G4 | V (bytes) |
| the verdict array 0x94eda8 has exactly 5 store sites: 0x557fdf=0x8 (skip), 0x558516=dl (7-or-8), 0x558549=0x0, 0x55855e=0x2, 0x55856b=0x7 | G5 | V (bytes) |
| the fold, RE-DERIVED from bytes: `add eax,edi; lea eax,[edi+eax*2]; shl 4; sub eax,edi; lea esi,[ecx+eax*2]; shl esi,1` = **esi = 2{m}region + 188{m}(E+edi)**. **M276 CORRECTION (s217): the 188 multiplier is WRONG** - evaluated SYMBOLICALLY end-to-end the same chain is `esi = 2{m}region + 8380{m}arg`; the 188 reading sliced it at `add eax,edi`. The 8380 mod 188 = 108 arithmetic is true but MOOT: 8380 IS the coefficient | G6 | SUPERSEDED by M276 |
| method law (s214): an objdump `--start-address` that lands INSIDE an instruction silently misaligns the whole window (invents `.byte` lines, breaks reachability) - read windows from the aligned scratch/m574/text.txt cache or from the function ENTRY | this file's first run | V (instrument) |

## M275 (s215, PASS 8/8) - the row slot's only reaching def at the read site IS the fold - and the live cursor CONTRADICTS the fold's arithmetic

| fact | evidence | status |
|---|---|---|
| CFG of FUN_00556690 (4,235 insns) is sound: ZERO indirect jumps - reaching-defs is decidable statically | `scripts/m275_rowslot_defuse.py` G1, `evidence/m275_defuse.txt` | V (bytes) |
| the slot [ebp-0x18]: 15 direct defs, 19 loads; at the read-site feeder load 0x55844b the **reaching-def set = {0x558038}** (the fold) - M274's "15 writers, unattributable" is narrowed to ONE on the CFG | G2-G4 | V (bytes) |
| the fold's multiplier: `mov eax,edi; shl 6; add eax,edi` = 65{m}edi; `lea eax,[edi+eax*2]` = 131{m}edi; `shl 4; sub eax,edi` = **2095{m}edi**; `lea esi,[ecx+eax*2]; shl esi,1` = **esi = 2{m}ecx + 8380{m}edi**. **M276 CORRECTION (s217)**: this gate's `130{m}edi` was a hand-written expression at the chain's MIDPOINT (65{m}2) that never evaluated the tail; edi = the FUNCTION ARGUMENT stands | G6-G7 | SUPERSEDED by M276 G3 |
| ~~THE FINDING~~ -> **M276 CORRECTION (s217): no contradiction.** The corrected form `slot = 2{m}region + 8380{m}arg` fits M273's recorded live rows **7/7** with the multiplier == `cur_player` (cp 1..7), and neither 130 nor 188 divides a single one of them. The s215 verdict was this instrument's arithmetic, not the game's | `scripts/m276_fold_stride.py` G3/G6/G7 + `evidence/m273w3.gdblog` | V (bytes + live log), CORRECTS M275 |
| alias census: 14 dword stores through a block base [reg+0x94dXXX] exist in the body; ZERO at the slot's absolute faces (0x94d6e8 / 0x92dcd0) - the missing writer is not a displacement form this class sees | G8 | V (bytes) |
| resolution pick (queued): hw-watchpoint the FRAME SLOT while the auto-manager runs | - | **CLOSED UNRUNNED by M276** (a decode slip, not a missing writer - no box time needed) |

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

## B8 (s220, PASS 10/10) - `sim/savewriter.py`: the save-WRITE leg - a .SAV recomposed from the state model
- Identity round-trip: an unmutated `build_image(m54b_clean.SAV)` == the original 242,539 B
  byte-for-byte; `scripts/decode_save.py --sections --anchors` prints the identical table for both.
- MODELED bytes (composed from the model, never lifted): version word, n_units/n_bases,
  year@84 (0x985B00), cur_player@800 (0x985DCC), turn_flags@60 bit 1 (0x985AE8; remaining bits
  pass-through), own player@808 (DAT_0091b5b4), map dims @79,372, each unit record's x/y.
  PASS-THROUGH (declared): block A/B, small table, 16,000 section, middles 3,584+26,624+4,096,
  grid, coarse region map, tail incl. the trailer, un-modeled record bytes.
- Mutation fit: 5 engine presses -> written year 2150->2155 re-parses; diff confined to modeled
  spans (1 B); move x->x+2 lands exactly in record 0's x-bytes (222,783). Rivals fail the SAME
  fit: the pure re-emitter (lift_all) passes identity but carries the OLD year; UNIT_LEN+4 fails
  identity (242,807 B). Gate-shape lesson: cross-file map-dims equality is a false premise
  (m54b_clean is a 64x64 save; planet.MP is 80x80) - the identity gate arbitrates dims.
- Command: `python3 -m sim.selftest --b8 programs/saves/m54b_clean.SAV programs/maps/planet.MP
  --turns 5` -> `PASS B8: 10/10 gates` (`evidence/b8_savewrite.txt`).

## B9 (s223, BUILD, golden-trace pairing - R3's first piece) 7/7
- The golden trace evidence/trace_m54b40b_20261024_212833.jsonl is the ORIGINAL terran.exe on the SAME
  save the sim loads (m54b_clean.SAV, 2150, our 3): 40 presses, one row per turn, state_before/after of
  (year, cur_player, turn_flags, n_bases). sim/parity.py presses the B3 engine that many turns and pairs
  every recorded snapshot as an ordered subsequence of the emission (m30 law: recorded rows may not be
  skipped, model rows may be extra). 41/41 snapshots covered, 0 missing; before(0)==save start,
  before(t)==after(t-1); year_before==2150+turn all 40.
- RIVALS: swapped order and year_after=0 each miss the (2190,7,2) witness (recorded turn 39: year fired
  while cur is still 7) - one snapshot pins both the walk order and the year edge.
- FRONTIER: n_bases model const 18 vs recorded 18->26 (delta +8) - the sim has no AI base-founder; the
  delta is the finding (census pick), not a gate input.
- Command: `python3 -m sim.selftest --b9 programs/saves/m54b_clean.SAV` -> `PASS B9: 7/7 gates`
  (`evidence/b9_golden_parity.txt`); `python3 -m sim.parity` CLI exit 0.

## M282 - ROTATED VERBATIM to `docs/named-archive-b62-b57-rows.md` (sha1 `c366f6084af0be744bc8a716a2503afda4db6455`, 1599 B): (s225, 7/7 static) - AI bases are founded by the SAME function as the player's; FUN_004e47d0 is the only live base-array. One line per archived claim:
- path tokens: `scripts/m282_base_founder.py` `evidence/m282_base_founder.txt`

## M283 (s227, PASS 17/17) - decode_save --sections walks 64x64 saves; the coarse-region-map length is dims-derived, not a hardcoded 80x80 128 — FULL rows VERBATIM at `docs/named-archive-m380-m283-rows.md` (sha1 `884865b302388a067d768cdb8959d5d7ca439907`, 1106 B); this stub governs.
## M284
- **LIVE HALF INSTRUMENT-INVALID (s240/M293):** the SITE guard
  `if $reg >= 0x1000000` excluded every image-range vtable (the five family
  vtables 0x67164c/0x6717cc/0x6728c0/0x675cc4/0x6776c8 are all < 0x1000000),
  so a real family dispatch printed NOTHING: the live 0-fired rows here are
  instrument-silence, RETRACTED as evidence (static claims stand; guard now
  >= 0x400000; a re-armed census is an open lead).

M284 (s228, ANALYSE, MEASURED-NEGATIVE static 4/4): WHO dispatches the dialog family's +0x4c
(FUN_005f6aa3, 5 vtables 0x67164c/0x6717cc/0x6728c0/0x675cc4/0x6776c8, 466 installs, 0 direct
calls - M214).  The 12 image-wide `call [reg+0x4c]` sites are the EXHAUSTIVE dispatch-form set:
whole-image load-then-call census = 0 pairs, direct = 0 (scripts/m284_dialog_dispatch.py
--static, evidence/m284_dialog_dispatch.txt).  LIVE: 3 real clicks on the m54b_clean base
display (wndproc 0x5d0c33 WM_LBUTTONDOWN control fired 3x) dispatched +0x4c of NONE of the 12
sites, FUN_005f6aa3 never entered, modal pump 0x5f1394 never ran - the base display is a CPane
screen, not a Script.txt dialog class; the family dispatcher must sit on the Script.txt
chooser/menu path (untestable in this save: empty queue opens no chooser).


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

## B12
COMPLETION CREATE LEG (s234, BUILD, 12/12, MERGED #240): `sim/production.py` - the
M56/M59/M61 completion law executable: GATE storage+income >= price (income add
inside the visit) -> PAY storage -= price -> CREATE a NEW 52-B unit record
APPENDED at units_off + n_units*52 (x@0 u16, y@2 u16, flag@4 u32=0, type@10 u16
= queue head, owner@14 u8 = base faction, order@17 u8 = 0, nlegs@18 u8 = 0; rest
declared unmodeled) -> POP one (B11 law, stale tail). Parity vs the ORIGINAL
game's own m56 trace (trace_m56_build_20261026_145157.jsonl): +1 (29,42,2,3,0)
at r0 only, record at idx n_units-1, storage 8+1-9=0 + queue [2,2,2,2,0] pend 0
== recorded r1; rivals (wrong tile, order 2, no income term) all fail.
savewriter.append_units= grows the array: only prefix byte [68] + the record
change; grown image re-parses n_units 68, written_sha256 259bd5ab.  Command:
`python3 -m sim.selftest --b12 <sav> <trace>`.

## M290 - ROTATED VERBATIM to `docs/named-archive-s347-b52-rows.md` (sha1 `b6b1f45c906ba259e138aeea5a4e24f8660dac5f`, 1802 B): (s236, ANALYSE 9/9, MERGED #242) - the hub's founding DECISION: own-tile-gated dispatch, founder args = pod record coords. One line per archived claim:
- path tokens: `scripts/m290_hub_decision.py:160` `evidence/m290_hub_decision.txt:33` `scripts/m290_hub_decision.py` `evidence/m290_hub_decision.txt`

## M289 (s235, LIVE 7/7, PASS 6/6, MERGED #241) - the recorded AI founds through the AI HUB: FUN_0055f650 -> FUN_004cca50 -> founder FUN_004e47d0; the 0x4408 action-dispatch leg and the 5a0aa0 faction-create chain complete ZERO foundings in the same window
- One silent bp per vector at the call site UNIQUE to it: hotkey 0x4d1d9c
  (FUN_004d1280), v4408 0x52e0cc (FUN_0052bce0 case 0x4408), hub 0x563d86
  (FUN_0055f650), chain 0x5a0b39 (FUN_005a0aa0 -> FUN_0059ec90), place
  0x5a123e/0x5a1277 (FUN_005a0fa0); founder entry 0x4e47d0 (ret addr on stack
  = 0x4ccbe2 via CC50 / 0x5a01fd via EC90 / 0x59d899 via 59ce10).
- RESULT (30-turn m54b_clean window, --no-orders, year 2150->2180): 7 founder
  hits, EVERY one vec=hub; fac 6x4/5/7/1 at (20,48)(63,51)(12,48)(27,19)(23,33)
  (27,29)(1,43); count 18->23 with 2 destroys, every FOUND/DESTROY printed
  count == the expected walk (late=0); 1627 control sweep rows.
- The chain (5a0aa0) was ENTERED 3x but its EC90 path completed no founding
  (bailed inside) - reachable-but-inert in this window; v4408 and the player
  hotkey: 0 entries.  M282's G5 static thesis (AI rides the 0x4408 dispatch
  leg) is REFUTED live; the founder's live caller is the hub's DIRECT call.
- SIM IMPACT: basefound.py (B10) assumed faction/coords; the m289 trace
  (evidence/trace_m289_20261110_071759.jsonl) now gives 7 REAL (fac,x,y)
  foundings to fit a hub-decision rule against.
- ACCEPTANCE: python3 scripts/m289_founder_vector.py 30 (rc 0, MEASURED) and
  the independent re-walk python3 scripts/m289_accept.py -> PASS M289: 6/6.
- BOX: m289_founder_vector.py restores yama to the PRE-toggle value (the box's
  working default is ptrace_scope=0; 1 blocks n100's own /proc/pid/mem reads).

## B13 (s237, BUILD 12/12) - the pod-driven founding-dispatch leg: sim/hubfound.py turns the M290 law executable
- `dispatch(pod_rec, target, auto_build_flag=False)` (s240-corrected legs,
  sim/hubfound.py:94): distant target -> ("distant",) - the 0x563dfa leg,
  NEVER founds AND NEVER msgs (the old "distant -> msg 0x2408" claim is
  RETRACTED per M293); own tile + flag True -> ("msg", 0x2408); own tile +
  flag False -> ("found", owner, x, y) read FROM THE POD RECORD (the live
  vector's owner+14/y+10/x+8 loads are M290's byte facts, gated in
  scripts/m290_hub_decision.py). Pods compose via B12's create_record, read
  back at the save-view fields x@0 y@2 owner@14.
- Parity = the M289 record: 7 FOUND (all ret 0x4ccbe2) + 2 DESTROY rows in
  evidence/m289_gdb_raw.log; ALL 9 pre-op ledger cnts agree with the replay;
  end 23 peak 24 == the trace_m289_20261110_071759.jsonl curve; legality in
  the 44-B record view (all 7 land cat 3, none a base tile). RIVALS: ungated
  distant dispatch invents 7 tuples, 0 in the record; B10 placeholder
  reproduces 0/7. Written image: bases_override grows the ledger +5, prefix
  diff is ONLY dword 72, tail byte-identical, re-parses n_bases 23. Destroy
  slot ASSUMED last (rows carry cnt only). The pod WALK (score law
  0x563c00-0x563d40) stays DECLARED - the next ANALYSE frontier.
- Acceptance: `python3 -m sim.selftest --b13 programs/saves/m54b_clean.SAV`
  -> PASS B13: 12/12 (`evidence/b13_hubfound.txt`).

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
## B14 (s241, BUILD 10/10) - the hub scan + walk dispatch EXECUTABLE: sim/podscan.py
Ring tables as literals RING_DX/RING_DY (25 entries; provenance
evidence/b14_ring_table.txt, the file-image dump of .rdata 0x67850c dx /
0x678990 dy via scripts/b14_ring_dump.py; sim/ never loads the exe). Order
facts: 0=(0,0); 1-8 the m2 diamond (1,-1)(2,0)(1,1)(0,2)(-1,1)(-2,0)(-1,-1)
(0,-2); 9-24 the m4 diamond ascending, 21=(4,0) 22=(-4,0) 23=(0,4) 24=(0,-4).
scan_esi = M291 strict site-value argmax (score = rec byte2 high nibble;
eligibility cat-flag equality + byte3 owner-equality + rec+9 bit 0x20 clear +
unoccupied; ties keep the closer); a site is self-argmax iff scan_esi == 0.
dispatch_leg: esi 0 -> founder, or msg 0x2408 under msg_gate(global!=0 AND
owner==human) (s240); 1..8 continue (no order); 9..24 walk (order 0x62 at
walk_target = pod tile + ring entry, map-wrapped). The live ISS tile= field
records the target X ONLY. ACCEPTANCE: python3 -m sim.selftest --b14
programs/saves/m54b_clean.SAV -> PASS B14: 11/11 (evidence/b14_podscan.txt:23).
s241 review round (both P1s CONFIRMED by bytes, fixed): the scan keeps
best VAL [ebp-0x24]/best INDEX [ebp-0x84] with strict updates (full
argmax, no first-better shortcut); candidates are X-WRAPPED (0x469010,
call 0x5638b9) but Y BOUNDS-CHECKED (0x469060, call 0x5638d2) - Y never
wraps; the ISS tile arg is the wrapped X only. DECLARED UNMODELED: 0x94e5a8/0x94eca8 tables, the
0x4e3c00 no-go, the rec+8 bit-0x1000 zero-leg / FUN_005aff90 lazy value,
the ISS target-Y field.

## CHAIN-BUILDS (s242 overflow from NEXT_PROMPT.md - grep only; NEXT_PROMPT cites this section)

Build-rung ledger VERBATIM as it stood in s241's footing: B4 DONE (s203) 9/9, **B5 DONE (s207)** 9/9, **B6 DONE
(s212)** = R1 DONE (6/6), **B7 DONE (s216)** = R2's move leg (6/6) - commands per-id in `NAMED.md` §B4-§B7.
**B8 DONE (s220)** save-WRITE leg: `python3 -m sim.selftest --b8 <sav> <map> --turns 5` 10/10
(`evidence/b8_savewrite.txt`, `NAMED.md` §B8). **B9 DONE (s223)** golden-trace pairing:
`python3 -m sim.selftest --b9 <sav>` 7/7 (`evidence/b9_golden_parity.txt`, `NAMED.md` §B9). **B10 DONE (s226)**
18/18: `python3 -m sim.selftest --b10 <sav>` (`evidence/b10_basefound.txt`, `NAMED.md` §B10). **B11 DONE
(s230)** 13/13: `python3 -m sim.selftest --b11 <sav>` (`evidence/b11_queue_mechanics.txt`) - the M68-M72 queue
law, replayed against the game's own states. **B12 DONE (s234)** 12/12:
`python3 -m sim.selftest --b12 <sav> <trace>` (`evidence/b12_production.txt`, `NAMED.md` §B12) - completion
CREATE: gate->pay->52-B record (29,42,2,3,order0) at array end->pop vs the game's OWN m56 trace, 3 rivals miss,
grown image re-parses. **B13 DONE (s237)** 12/12: `python3 -m sim.selftest --b13 <sav>`
(`evidence/b13_hubfound.txt`, `NAMED.md` §B13) - (s240-corrections in header + NAMED). **B14 DONE (s241)**
11/11 post-Greptile: `python3 -m sim.selftest --b14 <sav>` (`evidence/b14_podscan.txt:23`) - M291 scan (full
argmax; X wraps, Y bounds-checks) + M292 esi-dispatch/walk EXECUTABLE (sim/podscan.py), ring recorded
(evidence/b14_ring_table.txt). **B1-B14 DONE.**

**B26 DONE (s299; PR #328 TRIAGE s300)** `python3 -u -m sim.selftest --b26` ->
`PASS B26: 10/10 gates`, anchor `ae43e0ab9c8cfc3d` (`evidence/b26_selftest.txt:53`, gate line
`:63`); harness `python3 -u scripts/b26_mutate.py` -> **19/19 scored + 1 declared NO-OP**
(`evidence/b26_mutate.txt:24`), `--selftest` **8/8 REJECTED**
(`evidence/b26_mutate_selftest.txt:14`), **ENTRY-POINT IDENTITY 2/2** (`evidence/b26_mutate.txt:25-30`)
- the save/load boundary rung, the container is LOADED not just written; full claims and the
THREE RETRACTIONS the review forced (smuggler-blind F1, refusal totals F3, owner offset F7) in
`NAMED.md` §B26. (MEASURED: this ledger
has carried no new row since B14 - grep `DONE (` above stops there; B15-B25's per-rung
commands live only in the per-id `## B<n>` blocks.)

## CHAIN-PICKS (s242 overflow from NEXT_PROMPT.md - grep only; NEXT_PROMPT cites this section)

Pick history VERBATIM as it stood in s241's footing: ANSWERED s227-M289, s234-B12, s236-M290, s237-B13
(own-tile-gated dispatch + SECOND gate [ebp-0xa4] - NAMED M290/M293). ANSWERED s238=M291 (10/10; ring + value
laws in NAMED.md). ANSWERED s239=M292 (5/5, 26-turn BOX; law NAMED.md): law + s240 correction in NAMED
M292/M293 (msg 0x2408 leg = own-tile + [ebp-0xa4], NOT distant; live 0x920434=0 -> msg inert). ANSWERED
s241=B14 (scan+dispatch+walk executable). NEW pick (s239, taken s242 as THE PICK): UNMODELED 0x94e5a8/0x94eca8
per-site gate tables + FUN_004e3c00 no-go (STATIC census + fit vs recorded sites; the fits passed WITHOUT
modeling them). Also open: who gates hub visits (both callers entry tests); the 0x56c6de continue-leg target;
name ds:0x920434 (msg-leg gate, =0 solo, s240 probe). STATIC PICKS (no box time): (c) ANSWERED s224=M281 (no
region id >=128; 338 = coarse-map CELL count; NAMED). s240=M293 CORRECTION (msg retraction; live censuses
INVALID, guards fixed >=0x400000 - re-arm before ANY reuse; B2 7/7). NAMED M290/M293. DIALOG +0x4c CLOSED
(M284-M288; live half INVALID s240, static stands): slot not on any click/key/create path; menu pane NOT family
(0x67919c); full shape in NAMED M288. M282 G5 CLOSED (s235 hub, s236 fit). 188-row cursor caller OPEN.
s242 = CONTEXT-HYGIENE (no pick; budget/retention work only, PR to be numbered here).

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

## M297 (s249) - LIVE-MAP flag-matched census: residue CLOSED, no-go INERT live, u=45 DEST-MOVED; strict row law 2102/2321 = the finding
| claim | evidence | conf |
|---|---|---|
| one read-only /proc pass over the 8482-cell pool (NO gdb, M293 D1b; TracerPid 0->0; yama 0 recorded unchanged; yr 2212 cnt 30 pinned before AND after; base=dword[0x92ae14]=0x40a5cd0, 44Bx2048 recs, mult 32=W/2, bounds 64/64, identity 2100/2321): tie 7518 / lt 287 / live-static-fail 677 / no-go 0 / UNEXPLAINED 0; the 2434 = tie 2146 + lt 35 + fail 253 - residue CLOSED; END-WINDOW (addendum A5): closed up to post-grading drift only - a live tie now != a tie at the skip | scripts/s249_livecensus.py S4 + evidence/s249_live_census.txt, evidence/s249_live_map.bin, addendum A3/A5 | V |
| no-go R4 (M295 rule, live t7/flagwords 0x94d448/mask 0x8/vis 0x0, nonzero words 36/64) rejects 0/8482 pool AND 0/2321 recorded - INERT on live flags, 0 of the residue; rivals refuted live: R1 1538, R2 42, R3 42 recorded collisions; ge-argmax 7518 ties printed no row; all on the LAST-TURN flags (A5); P6 PARTIAL-MISS: R2/R3 42 fell under the predicted >=50 floors (save-side 124/119; live mask 0x8 shrinks mask-gated collisions) | evidence/s249_live_census.txt S6/S7, addendum A1-P6 | V |
| u=45 value-leg CLOSED (dest-moved): live unit-45 order+17=0x00 dest(+20/+28)=(9,47) owner 6 vs save 0x18/(19,6); live (19,6) byte2=0x5 byte9=0x10; machine init 5 stays a DECLARED input | evidence/s249_live_census.txt S5, addendum A1-P5 | V |
| S3 finding (documented FAIL, floor unweakened): strict live law 2102/2321 exact, lazy 0, misses 219 = bit4-flips 134 (117 flip-attested) + nibble 85 (84 change-attested), 201 machine-attested / 18 not; end-window snapshots grade only the last turn; bit4 flips are val-INVISIBLE (M296 S3b under-attests); s250 instrument fix: attestation = a grading event LATER on the same tile (drift_taxonomy), A0 shipped-verify 25/25, A6 amends the S8 starttime token | evidence/s249_live_census.txt S3, addendum A2/A0/A6 | V |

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
## M302 (s258, BOX-READ read-only /proc) - B19's unmodeled live values pinned; the 1099 undecided rows collapse to a point
| claim | evidence | conf |
|---|---|---|
| live VALUES y2150 (m54b_clean): ds:0x92a380 rand+1=9661 (&0xf=13), ds:0x69220c=61, ds:0x692210=11, ds:0x985ac4=0x1a0e -> bit 0x2000 CLEAR, flag2000=False (B19's declared baseline bit-state CONFIRMED) | `scripts/m302_livepins.py`, `evidence/m302_livepins.txt:4-7,:150` | V (read-only pread, TracerPid 0 both sides, year/round unchanged) |
| the 0x989ce8 slot region 128/128 readable (28 B): site 1 MAX 15 CNT 40, site 9 MAX 3 CNT 2; nonzero MAX [1,3,4,5,6,7,9,10,13,14,15,16,65,66,69,70], CNT [1,6,9,13,16,63,65,70]; CNT>MAX at [1,63,65] - NO landed cross-field law (printed not asserted); table nonzero at idle load -> carried or rebuilt (OPEN); monotone two-pass (only writers MAX store + ++) | `evidence/m302_livepins.txt` (128-slot dump; :A4, :A5) | V (dump); table provenance OPEN |
| the pinned replay grades B19 ABSOLUTELY: 2321 rows -> 38 CERTAIN-accept / 2283 CERTAIN-refuse / 0 undecided; the 1099 branchA undecided -> 38 accept (37 eax=2 branchA hits, residue 13; 1 eax=1 branchB - FIRST non-structural eax=1 row) / 1061 refuse; the 1222 rung1 unchanged; B19's 20 baseline (rand=1) accepts all flip | `evidence/m302_livepins.txt:151-154` (:A6,:A7,:A8) | V (shipped sim + pinned values) |
| ACCEPTANCE `python3 scripts/m302_livepins.py` -> **PASS M302: 10/10** (A1-A10; box left running, no writes) | `evidence/m302_livepins.txt:170` | V |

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

## M307 (s266, STATIC, zero box) - the 0x4f35e0 body's 21x loop = two 21-pair even-parity neighborhood tables; triad args = (record-index, bit-index); _rand x3 = 2 gates + 1 draw
| claim | evidence | conf |
|---|---|---|
| LOOP: cap is immediate 0x54 (1 site), index [ebp-0xc] zeroed per entry @0x4f3bf1, sole back-edge -> exactly 21 passes; reads T_x=[idx+0x67850c], T_y=[idx+0x678990]; tile conv 44 B over ds:0x92ae14; row-walk 0x34 over 0x933282 (count ds:0x985af0) | `evidence/m307_folded_body.txt:4-17` (parsed inc/cap/jl + idx/tables/chain), A1-A7 | V |
| TABLES (file-backed .rdata 0x27850c/0x278990): 21 (dx,dy) = even-parity Cheb3-box minus 4 (+-3,+-3) corners; D4-closed; order center->8-ring->(2,2)-corners->8 far (1,3)/(3,1); NOT Moore 3x3/5x5 | `evidence/m307_folded_body.txt:19-31` (full 21-pair dump), A8-A11 | V |
| TRIAD @0x4f3e00: FUN_005a2ae0(rec_idx=[ebp-0x14], bit_idx=[ebp-0x4]); callee uses only [ebp+0x8]/[ebp+0xc], scales arg1 *304 into 0x95da10 slots, bounds-checks the RECORD's WORD coords; [ebp-0x14] producers never a coordinate; [ebp-0x4]=BYTE[ds:0x8f0d60+4] single store @0x4f3604 | `evidence/m307_folded_body.txt:32-44` (incl. push sites :33-34), A12-A15 | V (static); game meaning INFERRED |
| FUN_00507410 = div-8 decomposition, out1 = n/8 ROUNDED TOWARD ZERO ((n+(n>>31&7))>>3; n=-1 -> 0), out2 = 1<<(n&7); dump-wide triad shape at exactly 3/11 FUN_0051dcb0 sites (0x4f3e08/0x508b48/0x543bc6) | `evidence/m307_folded_body.txt:46-47,78`, A16/A20 | V |
| _rand x3 @0x4f36df/0x4f3750/0x4f379f = GATE mod [8380*idx+0x94d690]+7 + GATE mod 3 + VALUE rand%39 (esi, range (1,0x22]) | `evidence/m307_folded_body.txt:50-55`, A17-A19 | V |
| ACCEPTANCE `python3 scripts/m307_folded_body.py` -> **20/20 OK**, exit 0; rerun diff 0 | `evidence/m307_folded_body.txt:87` (post-Greptile 20/20) | V |
| UNKNOWN: branch-A/B seed semantics ([ebp-0x1c]/[ebp-0x18] write sites 0x4f3771/0x4f3863 vs 0x4f3a48/54); what the 52-B row-walk records are; live execution | `evidence/m307_folded_body.txt:64-77` (asserts list all sites) | lead |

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
## M314 (s282, STATIC, 27/27) — FUN_004c5d60 = the token-keyed tour/dialog dispatcher (pick (i'') CLOSED).

FULL BLOCK VERBATIM at `docs/named-archive-m350-rows.md:7` (sha1 `decdd34b21f8dadbb475a7648efdca8bcf00f4d6`); these stubs govern nothing the archive does not carry — one line per claim, labels cut mechanically, evidence and confidence copied:

| claim (first clause) | evidence | conf |
|---|---|---|
| DISPATCHER… | `evidence/m314_tour_family.txt:1,2` + `evidence/m314_mutate.txt:2,3,4` | V |
| WRAPPERS 0x4c2e90/f00/f70/fe0 (112 B each)… | `evidence/m314_tour_family.txt:3,4` + `evidence/m314_mutate.txt:5,6` | V (census) / INFERRED (clamp role) |
| RESULT HANDLERS 0x4c5c40/ca0/cf0… | `evidence/m314_tour_family.txt:5,6,7,8,9` + `evidence/m314_mutate.txt:7,8,9,10,11,12,13` | V (bytes) / INFERRED (pane roles) |
| REGISTRATION… | `evidence/m314_tour_family.txt:10,11` + `evidence/m314_mutate.txt:14,15,16,17,25,26` | V |
| TOUR DRIVERS 0x4c3050/0x4c32f0/0x4c3540/0x4c3760… | `evidence/m314_tour_family.txt` (A2 family window) | INFERRED (semantics) |
| PUMP CORRECTION… | `evidence/m314_tour_family.txt:12,13,14,15,16,17` + `evidence/m314_mutate.txt:18,19,20,21,22,23,24,27,28` | V |

ACCEPT `scripts/m314_tour_family.py` 18/18 `cf54a7ca907344c6` x2; `scripts/m314_mutate.py` 27/27 (merged #299).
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

## M387 (s342-c5, 11/11) — M380's last 2: arg7 gates the snapshot, not the store -> arg7==0 writes UNWRITTEN. **`PASS M387: 11/11`** `c0e46fd18f2fc313` (`evidence/m387_last_two.txt:111`, twice `evidence/m387_twice.txt:10`; harness 20/20 `evidence/m387_mutate.txt:24`). `:N` = evidence line.
| claim | ev | conf |
|---|---|---|
| 27 stores to +0x94d448; 2 slot-sourced: 52b9c7<- -0x50, 52b9d0<- -0x4c | `:2-6` | V MU10 |
| one frame FUN_0052a720, CFG closed, 5 tables; 1W+1R per slot from the pair dword | `:10-25` | V MU1 MU2 MU6 MU7 MU11 MU25 |
| dominance fails; the witness needs msg>0x30 AND msg==0x16 | `:28-32` | V MU12 |
| [ebp+0x8] 7R/0W; pinned, only m=0x16 reaches the store; skipping paths = arg7==0 (0x52b1ee) or count==0 (0x52b88c, dead: 1 iteration) | `:36-49`,`:66-75` | V MU3 MU4 MU5 MU8 MU13 MU20 MU21 MU22 MU24 |
| verdict: arg7!=0 PRESERVE / arg7==0 UNINIT (no arg7 ref at the store); 0 bit-0x20 -> M366 INF | `:78-91` | V MU9 MU14 MU23 |
| OPEN: a caller passing arg7==0 with msg 0x16? | - | OPEN |

## M383 (s341-c3, 9/9) — 0x94e48c = a per-UNIT military sum; 12 of M380's 14 rewrites resolve. **`PASS M383: 9/9`** 1d419b65323aec6c (`evidence/m383_composition.txt:154`); harness 29/29 (`evidence/m383_mutate.txt:33`); re-run identical (`evidence/m383_twice.txt:5`). `:N` = acceptance-file line; NOUNS INF (s341).
| addend = (OFF+ARM)*(FACTOR+6)>>3 added to the loaded FIELD @0x5579ea; 1 ADDer of 3 stores | `:53`, `:51` | V MU2-MU4 MU15 A2-A5 |
| leaves read type rec 0x98ad88: +0x25 -> 0x92b950, +0x26 -> 0x92fd18, index 13*4 = 52*type | `:59-63` | V MU5 MU6 MU17 A6 |
| each callee indexes a BYTE 16*id table; the bases differ | `:68` | V MU9 MU16 A6 |
| sibling +0x1060 takes OFF alone, rate copied `mov eax,ecx` -> two inputs | `:86-89` | V MU7 MU14 A7 |
| per UNIT: [ebp-8] = 52*u, type word at unit+0xa | `:95` | V MU8 A8 |
| 23 PRESERVE / 2 DROP / 2 unknown of 27 over a CLOSED CFG; the 2 = stack copies whose writer does NOT dominate | `:127-130` | V MU10-MU13 A9 A11 A12 |
| M380's 14: 12 resolve PRESERVE, 0 new droppers | `:134-136` | V MU11 A10 |


## M381 (s341-c3, 9/9) — bit 13 (`0x2000`) = a PEACE stamp with TWO setters; the strength leg is a strict `>` against the peer's own scalar. **`PASS M381: 9/9`** `2fa1a4100ec6f4f6` (`evidence/m381_bit13_noun.txt:149`), re-run identical; harness 20/20 (`evidence/m381_mutate.txt:22`). `:N` = evidence line.
| claim | ev | conf/mutant |
|---|---|---|
| TWO setters, both in FUN_00502cd0, both `push 0x2000` -> `call FUN_00551a20`: 0x50393d and 0x506cf1 (call sites 0x503944 / 0x506cf8; 33 `push 0x2000` sites image-wide, 17 hosts, 6 feeding the setter) | `:3-12` | V MU1 MU6 MU14 |
| setter A guard: skip factions [ebp-8]/[ebp-4]; table byte +7 == esi; row([ebp-8],esi) & **0x1 PACT**; row([ebp-4],esi) **0x10 clear, 0x8 set** (peace+commlink); then the strength test | `:24-63` | V MU11 |
| **the threshold = the peer's live value**: `cmp eax,DWORD PTR [edi]`@0x503936 / `jle 0x50396a`@0x503938 — strict `>`, NO immediate and NO mul/div in the window; edi = field(esi), +0x20bc, 7 iterations | `:101-110` | V MU2 MU3 MU12 |
| the left operand is faction ecx's OWN field: chain folds to **2095*ecx with no `add esi`**; of the host's 5 `add eax,esi`, only 0x5038f4/0x50390f chain into a relations-row load | `:88-98` | V MU4 MU8 |
| setter B's only guard is `test BYTE [row(edi,esi)],0x10`@0x506cde / `jne`@0x506ce6 (1 jcc in the window) with no 0x94e48c operand: a strength-gap-only ("MEEK") noun is REFUTED; 0x2000 is a standing PEACE marker (noun INFERRED) | `:10-11` | V MU13 MU15 |
| both rows written: all 6 dword AND masks in FUN_00551a20 preserve bit 13; the unconditional tail ORs `edx,ebx` at 0x551be6/0x551c09 | `:116-119` | V MU16 MU17 |
| follow-on: if stat `+0x94f504+4*[ebp-4]` of esi has `0x800000`, `FUN_00531b0([ebp-4],esi,+3)` = attitude delta (`add ecx,esi`@0x5314dd into `[a,b]+0x94d488`, clamp `0x14`) | `:67-72,:123-126` | V MU5 MU18 |
| readers (3-instruction load window, 6-instruction cross-check disclosed): **5 byte-form** `test ah,0x20` (0x54820d 0x5555a0 0x55563b 0x55572d 0x555747) + **1 dword-form** 0x4db30b -> FUN_006050d4; 0x55574a -> 0x555809 skips the bit-31 clear at 0x555750 | `:131-134` | V MU7 MU10 MU19 |
## M380 (s340-c3, 7/7) — 0x94e48c = MIGHTY/MEEK strength scalar; hub mode-3 refusal; 2/27 rel rewrites DO drop a stamp. **`PASS M380: 7/7`** `5dfd436fe4093015` (`evidence/m380_diplo_power.txt:135`), re-run same; harness 19/19 (`evidence/m380_mutate.txt:23`).
- block+0x105c: 70 operands (67R/3W); stride 2095 dwords measured 19/19 — V MU1 MU2 MU18 (`:9`)
- 3 writers; create/reset zero +0x1054..+0x1068/+0x1070, zeroing proved; accumulator @0x5579ea shape 7/7 — V MU3 MU15 MU16 (`:14-26`)
- **noun**: `cmp field[a],field[b]`@0x54dcf0 `jle`->'MEEK' 0x690f20, else 'MIGHTY' 0x690f18 — V MU4 MU5 MU19 (`:38`)
- hub on 0x920700: 2->0x53a9c0 (REJPACTMEEK), 3->0x53bb90 (REJTREATYMEEK) — V MU6-8 (`:53`)
- mode-3 @0x545d4a: validator -> `test eax` -> `test edi` -> call 0x540390; edi = sete(77c==3); 77c!=3 refusal = NO action — V MU9 MU10 MU17 (`:80`)
- **erasure**: 0x551b1d clears 0x10000, 0x555430 clears 0x8000, both RMW one dword; 11 PRESERVE/14 unknown; M377's "0 provable" RETRACTED — V MU11-14 (`:88-116`)
## M377 (s339-c3, 8/8) — 0x8000/0x10000 are DEAL STAMPS: 0x8000 rides WAR (0x8010), 0x10000 the first-contact TRUCE (0x10004). **`PASS M377: 8/8`** `c9e99e3b7e9f0a31` (`evidence/m377_companion_bits.txt:98`), re-run identical; harness 18/18 (`evidence/m377_mutate.txt:20`).
- carriers: 0x8000 <- 0x8010 only @0x507d1a (host FUN_00507ce0, 80 B); 0x10000 <- 0x10004 @0x54d2e5/0x552680 (0x530640) + @0x5526b3 (FUN_005525d0 x2, FUN_00546800 x1) — V MU1-5 (`:4-34`)
- 0x8000 UNCONDITIONAL: `test BYTE [pair],0x7` @0x507cff -> FUN_005076d0(a,b,-1) @0x507d0d -> 0x8010 @0x507d1a; 0 edges AND no entry->ret path skips the stamp — V MU6 MU7 MU16 (`:38-48`)
- 0x10000 needs player-bit(a), 0x920434!=0, player-bit(b), rel&0x8==0 (`and edx,0x8`@0x55261a def-use); such a bypass path exists — V MU6 MU13 (`:50-55`)
- readers 0x8000 3 (`0x8020` @0x5380f2/0x541c5c + byte+1 @0x53bbed), M375's "1" RETRACTED; 0x10000 1 direct + 2 lift — V MU8 MU9 MU18 (`:56-61`)
- 0x53bbed (host FUN_0053bb90, only caller FUN_00545c50@0x545d4a) compares the 0x94e48c pair scalars on the bit-set path @0x53bc1c, skip zeroes the flag; the 0x10000 reader skips 'Sending TREATY OFF' x2 + NOPATIENCE(FRIEND); 27 stores all register-sourced, 0 provable clearer — V MU10 MU15 MU17 MU12 (`:62-90`)
- NOUNS INF: 0x8000 'war declared'; 0x10000 'truce never negotiated'.
## M375 (s338-c3, STATIC 8/8) — the five bits B36 left unnamed are DEAL-PROTOCOL terms; 0x40 owns a 50-tick cell. ACCEPT `scripts/m375_relation_bits.py` -> **`PASS M375: 8/8`** `34bcef7ab64b9272` (`evidence/m375_relation_bits.txt:88`), re-run identical (`evidence/m375_twice.txt:4`); harness **13/13** (`evidence/m375_mutate.txt:16`). `:N` = a line of the acceptance file.
| +0 dword: 658 refs = 378 test/253 load/**27 stores**; byte literals only +0/+1; 45 DWORD tests carry bits 16-31 | `:4-6` | V MU1 A2 |
| readers: 0x800000 -> 0x53f863 only; 0x8000 -> **byte +1** `[..+0x94d449],0x80` @0x53bbed (a `94d448` grep misses it); 0x40 -> 0x508ebd/0x508ef9/0x547fd0 | `:10-19` | V MU2 MU3 A2 |
| set vocab (94 calls, 76 push-run + 18 via-jcc): 0x800000 only as the bare mask (3x); 0x8000 only 0x8010; 0x10000 only 0x10004; 0x100000 once | `:23-30` | V MU4 MU9 |
| **0x40 = the only armed bit**: 4/4 stores that leave it set write `0x94d4c8=0x32` (50); upkeep 0x5552b6 decrements and clears 0x40 at 0; peace never touches the cell | `:34-43` | V MU5 MU6 A3 |
| **0x800000 = 'TREATY ON'**: a request with no 0x17 bit survives, any status write clears bit 23 @0x551b98/0x551bbf, tail OR cannot restore; `0x80000018` is bit **31**+war, NOT bit 23 | `:46-53` | V MU7 A1 |
| anchors: 9 mask+string pairs — 0x800000 TREATY ON, 0x1000000 TREATY OFF, 0x40 SET TREATY | `:56-64` | V MU8 |
| 0x100000 set once at the tail of FUN_0053f9f0, the unit sweep (stride 0x34) that expels b's units | `:66-67` | V MU9 |
| 13 diplomacy ids contain NONE of the five (M367 anchors re-checked by delta) | `:70-74` | V MU13 |
| NOUNS (the words themselves, not the bytes): 0x800000 'TREATY ON'; 0x40 'SET TREATY'+50-tick window; 0x100000 eviction grievance; 0x8000/0x10000 war/truce companions - every one INF/OPEN, the mechanism rows above carry the V | `:78-83` | INF |

## M372 (s337-c3 SEMAPHORE 8/8). ACCEPT `scripts/m372_semaphore_cell.py` -> **`PASS M372: 8/8`** `b699a30c05573575` (`evidence/m372_semaphore_cell.txt:89`); harness **20/20, cov 8/8** (`evidence/m372_mutate.txt:34`).
| 8 refs text==byte; 5 STORE/3 READ; 4 stores `x&0x1800000`, 0 shifts | `:19,:55` | V MU7 A1 A2 |
| BINARY string: 0x58f030 flag=1 loops 31..0 min 8; emulation == INI `Semaphore=00000000` | `:28` | V MU1 MU2 A3 |
| parse: 5 base-2 / 6 base-16 (0x628720/0x62876b); counts GATED; round-trip | `:46` | V MU3 MU13 A4 |
| NOT packed: restore clears ~0x1800000 then ORs the cell; bits stay 23/24 | `:55` | V MU4 MU5 MU6 MU11 A5 |
| "Semaphore": 2 image-wide strings, referenced once (push); 0 data pointers | `:62` | V MU2 MU12 |
| bit23 0x59ef11+0x5a1446, bit24 0x5a1150; owners 59ec90/5a0fa0 GATED | `:71` | V MU4 MU8 MU9 |
| 0x92bdf0: 0 refs; 0 address dwords unaligned or aligned | `:78` | V MU10 A6 |
| OPEN: the bits' NOUNS; 4dc77c/57cb1e=zero | - | INF |

## M370 (s336-c3, x6, STATIC 19/19). ACCEPT `python3 -u scripts/m370_pref_writers.py` -> **`PASS M370: 19/19`** `2fa7ea3c1bf74394` (`evidence/m370_pref_writers.txt:197`); harness 25/25 (`evidence/m370_mutate.txt:30`).
| 85 refs = 43 STORE/39 READ/3 BOUND; (site,cell) text==bytes (rel32 filtered); loader 11 stores/cell, BY CALL SHAPE, backward the only injection | `:7,16,87-103` | V MU1 MU2 MU8 |
| 11 cells named BOTH sides (diff VAs): Difficulty Faction Map-Type Top-Menu Preferences More-Preferences Announce Rules Semaphore Time-Controls Customize | `:105-130` | V MU3 MU4 MU5 |
| 32 non-loader stores, 13 fns: 12 copy 0x985a** bitmaps, 5 flip one mirror bit, 4 `&0x1800000`, 5 call-return, 2 CARRIED | `:131-150` | V MU9 MU14 MU15 MU18 |
| RIVALS: 11 cells, 32 extra writers, 0x92bde8=2; 0x92bdfc CMP-ONLY; sweep 0x92bf18..0x92bf30 | `:152-164` | V MU7 MU10 MU16 |
| INF: 0x92bf0c serialises as `Semaphore` but is always `x&0x1800000`; 0x5f1394 chain-2 | - | INF |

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
## M325 (s299-chain2) - block+220=faction ENERGY; turnfn writes none; MIN feed (M324 MAX retracted)

| claim | evidence | conf |
|---|---|---|
| 234 disp hits (54W/180R; 0 ABS/+220/sub) +30seeds->20regW/7regR; 74sites/34owners; 45P/29U | G1-G3 `evidence/m325_block220_census.txt:289-291` | V MU2-4/14-17/20/22/29/30; M326 subreg-fix: 29 labels BLKCONST->STRIDE, pins/totals unchanged (`evidence/m326_block224_census.txt:32`, `evidence/m326_m325_seedcheck.txt:4`) |
| 51f320: 16 st/0 str/0 blk; ROUND@51f53c YEAR@51f54f | G4 `:292` | V MU1/20/21 |
| ENERGY: EDITORENERGY@68c938: field<-g999fa4@4e0336; caps 9999999/999999999/99999, -1000@5085c0, reset0@59eef3 | G3/G5 `:291,293` | V MU5-8/23/26/27 |
| MIN derived (jle-skip@44262b); g999fa4=cheat-chain value (parse INFERRED); EDITORYEAR 4e0350 round=max(1,·-2100); **g999fa4 is element 0 of a 10-dword band whose only INDEXED writer is 0x626597 (M353: `evidence/m353_numeric_band.txt:76`)** | G6 `:294`; M353 G2 `evidence/m353_numeric_band.txt:76` | V MU9-13/18/22/25/28; M353 MU2/MU10 |
| save blkA@32c [10,28,112,69,229,60,102,37] <2100; R1-3 DEAD | G7/G8 `:295-296` | V MU18/19/20/25 |
| ACCEPT 8/8 digest a623181d7fb68263 x2 (`:297`); 30/30 (1 NO-OP) digest 97c193e12593c95e (`evidence/m325_mutate.txt:34`); ST 4/4 | cite | V |
| OPEN: ~~+224~~ ANSWERED M326; ~~+300~~ ANSWERED M330; MIN consumers; 920774; 519b00; 673b60; T9 | - | lead |

## M324 (s296-chain2, STATIC 8/8) - ROUND RAW-carry; re-derive DEAD

| claim | evidence | conf |
|---|---|---|
| hdr RW 59688a/596883->985ab8 sz31c; ROUND=blob+44 YEAR+48; sole imm carrier (heap decl) | G1/G2 `evidence/m324_save_carry.txt:82-83,63` | V MU1/MU2/MU3/MU24 |
| blk+220 8/8: 596a91->94d430 sz105e0=8*20bc; fac1436 596ed6->927590 sz2ce0 | G1/G3 `:82,84` | V MU4/MU4b/MU5 |
| pfx12; @50=50 @54=2150 @44=67 @48=18 @310=9; sha=M302 | G5 `:86` | V MU8/MU9 |
| g999fa4 W={442642,626fd7}; fold [this+a24]*20bc+[94d650] ~~MAX~~ **MIN** (jle skips store; direction RETRACTED by M325 G6); uncarried; 0call/0AT; =cheat-parsed number (M325); **W set SUPERSEDED by M353** (+ scaled 0x626597, `evidence/m353_numeric_band.txt:76,84`) | G4 `:85,70-78`; M325 `:294`; M353 G2/R1 `evidence/m353_numeric_band.txt:76,84` | V MU6/MU14/MU16/MU21; M325 MU9-13; M353 MU2/MU10 |
| direct closure 440, 0 writers; 4e0350 callers {514ecf,517e3a} out; mode0; entry-first; M272 inv9 | G6/G7 `:87-88,79` | V MU7/MU20/MU22 |
| R1/R2 DEAD; esi0@5a0fd3 | G8 `:89` | V MU7/MU8/MU17/MU19 |
| ACCEPT 8/8 digest 700b4133f62bd714 x2 (`:100`,`_rerun.txt:100`); 28/28+1 5c3fa2bceb490009 (`m324_mutate.txt:29-30`) | cite | V |
| OPEN: ~~block+220 noun~~ ANSWERED M325 (ENERGY); ~~g999fa4 noun~~ cheat number M325 (64c360 thunk body open); feed arrival (.rdata 0x673b60 entry, M325); byte-swap/heap | - | lead |

## M323 (s295-chain2, STATIC, 13/13, 31/31+1) - ds:0x985afc=ROUND counter; year=round+2100
  — VERBATIM at `docs/named-archive-m364-rows.md` (sha1 `6f3921b1931b`, 1256 B); this stub governs.


## M320 (s294-chain2, STATIC, 12/12, 26/26+1) - siblings: 128-region ladder, 512 arrays, reset/rebuild

| claim | evidence | conf |
|---|---|---|
| LADDER 9x128 +1078..+1878: reset 59efeb-59f01d, init 51dcb8-51dd03  | G4/G5 `evidence/m320_sibling_census.txt:409-410` | V MU3/MU4/MU12/MU14/MU16 |
| 512: byte 854/a54, word c54; cmp 0x200, 8380*blk+2*i, gated 985afc==0 | G6 `:411` | V MU5/MU20/MU24 |
| COUNTERS +1478/+1678/+1778 @51df3d+; +1578 faction-count, blks 1..7 | G7 `:412` | V MU6/MU17/MU19/MU24 |
| RESET FUN_0059ec90: 114 W/RW, 92 offs; callers x3; magic 0xdfbe41 +1d0 | G8 `:413` | V MU7/MU15/MU18 |
| TAIL +2038..20bc: 31 dw, 0x84%16=4; rival DEAD | R1 `:416` | V MU10 |
| FLAGWORD +0; CROSS GOAL 65/SITE 17; BLIND 61/3293 | G10/G3/G9 `:415,408,414` | V MU2/MU8/MU9/MU22 |
| ACCEPT 12/12 digest 12e247bdbc0f77ef (`evidence/m320_sibling_census.txt:418`); mutate 26/26 digest 0d18a3d23b3e94b4 (`evidence/m320_mutate.txt:27`) | as cited | V |
| OPEN: game nouns; 985afc; dfbe41; tail; save-carry | - | lead |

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


## M315 (s284, STATIC, zero box; mutation-tested 29/29 post-review) - pick (ii) CLOSED: `ds:0x68cbb4` is the REFRESH MEMO of the record-selection chain - "the index the refresh pair has already run for" - not a second cursor, and M311's 19 unexplained writers all close. FULL-LENGTH ROWS VERBATIM at `docs/named-archive-m333-rows.md:56` (§rotation-2 marker at `:54`, s314 headroom rotation, sha1 `c70cc525ecbd` — the region is bounded by its own terminator line, its line number AND full digest re-asserted by `scripts/m333_named_rotate2.py --verify`); this stub governs.
- THE FIELD + PARTITION LAW: the 22 stores split 12 fed by the index or a caller slot (each followed by the refresh pair `call 0x4e8d60` + `call 0x4e78e0`) vs 10 `-1` sentinel clears with ZERO calls to either callee in the next 60 instructions (A2+A3, exact 12-element distance list); NO independent value ever enters — 8x `mov r,ds:0x68cbb0` + 4x caller slot, totals sum to exactly 22 (A2b+A9; proven CODE mutants PC1/PC2 rewrite those instructions).
- DEDUP GUARD PARTIAL, NOT UNIVERSAL: only 4 of the 12 memo sites carry a local guard (`0x4eb6c7`, `0x4efeaa`, `0x4f2201`, `0x4f5c4a`); the other 8 refresh unconditionally. ~~the 8 are guarded by their callers (pick (v))~~ **REFUTED by M319** — no hoisted guard exists; the single memo-reading caller is itself a memo-site owner (NAMED ## M319, `evidence/m319_guard_hoist.txt:69-71`). Still UNVERIFIED: that the 4 stack-slot stores carry an index; coherence across record deletion (A9 tail).
- M311's "19 writers unexplained" closes as 10 sentinel clears + 9 memo updates — its window was FORWARD `0..+32 B` (`m311_recidx.py:449`), not symmetric (A5); the image initialises BOTH `ds:0x68cbb0` and `ds:0x68cbb4` to `0xffffffff` (A7); `0x4e8d60`/`0x4e78e0` ANSWERED by M318 (NAMED ## M318).
- ACCEPTANCE `scripts/m315_bb4_census.py` -> 10/10, digest `3976ca97eedc1e19`, 2 runs byte-identical; `scripts/m315_bb4_mutate.py` -> 29/29 reddening EXACTLY their declared gate SETS (22 literal + 7 CODE mutants via `M315_PATCH`); coverage gap MEASURED: exactly 1 of 22 stores (`0x4f3f7f`) sits outside every `index.csv` function range — the only site where the def-walk falls back to a 36-instruction cap (A10; mutant MU19_unclaimed reddens exactly A10).

## B25 (ROTATED by s329) - MERGED s295 as #319 -> 1556ce9: the MOVE leg made PERSISTENT (sim/composedmove.py). FULL TABLE VERBATIM at `docs/named-archive-m353-rows.md` (sha1 `dd4991b77b2528c9d3bf011d226165c14277c19d`); this stub governs, one line per claim
| claim | evidence | conf / mutant |
|---|---|---|
| **THE LAW IS BYTE-LEVEL CARRY**: 4/4 rounds the container READ differs from the writer's last WRITE only by the falsifier's own bytes; 268/268 (round,unit) start tiles == a FRESH DECODE of the head bytes consumed; (+2,0) mod 64 and 2-accept/1-refuse hold from the RELOADED tile | `evidence/b25_selftest.txt:40-43` (table H), `:63` (G4) | V MU2/MU10/MU14/MU3/MU15 |
| an image-only poison of record 0 at round 1 shifts its trajectory 39 mod 64 into the FINAL container ([19,42] vs clean [44,42]), 0 of 67 others move; the model-fed movers are blind to the falsifier, not to writing (268 unit bytes each, image == their own clean run) | `:21-23` (table D), `:65` (G6) | V MU1/MU7 |
| the save's grid is 64x64 (`decode_save --sections`, 90,112 = 64*64*22) vs `planet.MP` 80x80: 37 records land out of the container, 27 return, `found_units` 67 -> 4, all six numbers PINNED in G5; B7 wrapped by the map file: 10 of 67 final tiles outside (4 of 67 at --turns 5) | `:52-53` (table I, mpwidth/wrapskip), `:38` (table F, B7), `:64` (G5) | V MU8/MU12/MU13 |
| **THE TILE TEST IS NOT THE DECODER**: raw `tile >= width` and `sim/save._unit_ok` differ in 8/44 probes - exactly the records the decoder exempts (25 of the 67 carry +10 in [128,130,131,256,320,321,322,323], so it coord-checks 42); with that rule both agree 44/44, and `found_units` is reproduced from `_unit_ok` 44/44 | `:56` (TOTAL), `:45-55` (table I), `:64` | V MU12/MU16 (archive: RETRACTED by M327) |
| footprint == move law: 67 unit bytes == 67 tiles written/round at record offset +0 (x only), + 1 modeled header byte/round (year 2151->2154); final image 68 B from the save, 0 B outside a modeled span | `:4-7` (table A), `:61` (G2), `:68` (G7) | V MU3/MU4/MU5 |
| rivals/controls: nowrite 0 unit bytes, lift 0 + year frozen 2150, budget3 1 accept/round; mpwidth and wrapskip COINCIDENT here (max_x 79 < 80, declared not separated); G8 requires the FULL table-E signature to differ from ALL 5 rival rows (the 3 `:clean` twins coincide by design) | `:26-36` (table E), `:67` (G8) | V MU4/MU5/MU6 |
| ACCEPT `python3 -u -m sim.selftest --b25` -> **PASS B25: 9/9**, anchor **901a286332960a10**, 2 runs byte-identical and identical to `python3 -u -m sim.composedmove`; **G9 PINS the anchor to a literal** (MU9 reddens G9 and nothing else); harness **13/13 + 3 declared NO-OP**; `--selftest` 5/5 | `:59`, `:69`, `b25_movepersist.txt:69` (its 69 lines are byte-identical to `b25_selftest.txt:1-69`), `b25_mutate.txt:20`, `b25_mutate_selftest.txt:11` | V MU1-MU16 |
| UNMODELED: MP/spent never crosses the container; y never moves (dy=0) so the y-bound law is unexercised; no blocking/ZOC/terrain refusal; which unit the game moves is not claimed; presses on all 67 records though 25 are not coord-checked | spine §B25 | lead |

## B26 (s299 BUILD + PR #328 review remediation; settled, ROTATED by s324-chain2) — the composed run crosses a SAVE/LOAD boundary: the container is LOADED, not just written, and the non-carry is counted, not declared away. ACCEPT `PASS 10/10` + harness 19/19 scored + 1 declared NO-OP + selftest 8/8 + entry identity 2/2, anchor `ae43e0ab9c8cfc3d`. FULL-LENGTH BLOCK VERBATIM at `docs/named-archive-b26-governing.md` (sha1 `543c1243f00c`); long-form reasoning at `docs/named-archive-b26-rows.md`; this stub governs

| claim | conf |
|---|---|
| the boundary is a fresh decode checked against an independent second parse: 69/69 unit tiles and 20/20 base records field-wise | V (archived row 1) |
| UNMODELED / OPEN (B26's own): the non-carry is measured on ONE mid-gesture configuration; in-progress turn state beyond the budget not modeled; whole-record growth INFERRED; `found_units` 69 -> 0 while `n_units_img` stays 70/71 (printed, NOT gated); smuggler owner 1 vs 2 UNKNOWN; zero box time | lead |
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

## M329 (s307, pick (viii), STATIC, zero box; ACCEPT `python3 -u scripts/m329_scratchtree.py` -> 13/13, digest `757e40a7ed04abda`, 2 runs byte-identical; harness `scripts/m329_mutate.py` 26/26, base reddened `[]`) - `FUN_0041a8f0` = `ui_governor_options_pane(widget, page)`. FULL-LENGTH TABLE VERBATIM at `docs/named-archive-m329-rows.md:5` (sha1 `ccee72a56f16b4b4`); this stub governs, one line per claim

| # | claim (one line) | conf |
|---|---|---|
| 1 | `FUN_0041a8f0` (1,403 B) is a thiscall member of the widget singleton `0x6a9480` (`mov edi,ecx`) | V |
| 2 | exactly 4 direct `e8` call sites / 4 owners (`0x41e3bd`, `0x49b306`, `0x4a9e0e`, +1) | V |
| 3 | naming basis: the only `push imm32>=0x400000` in frame = `0x6899ec`='GOVOPTIONS' @`0x41aba5` -> save writer `0x6267a5` | V |
| 4 | 3 chains in the frame fold to stride 304 = the own-faction base array `304*idx+0x95da10` | V |
| 5 | `ds:0x99aa38` = the pack staging dword: 20 stores, 19 legs, 19 distinct record masks | V |
| 6 | write-back: of the 19 legs, 11 resolve to a direct `or mask @addr` on the record | V |
| 7 | `0x94d600`-field census: exactly 8 refs, 3 writers (2 textual forms of one site) | V |
| 8 | `[rec+0x38]` bit `0x40` = the ARRIVAL test @`0x41ade4`, after the publish, arg==0 phase only | V |
| 9 | 6 rivals refuted on the printed numbers (free function / cursor-driven / unit array / dword overwrite / ...) | V |
| 10 | mutant sets MEASURED (`M329_MUT_MEASURE=1`): 25 scored + 1 NO-OP, every gate covered | V |
| 11 | OPEN: what the 19 record bits MEAN (4 published, 15 stay); who fills the scratch `+0x00..+0x18` in other frames | OPEN |
| 12 | REVIEW meta: this rotation family (`m329_named_rotate*.py`) already moved two settled blocks out of NAMED.md | meta |
| 13 | REVIEW box time: ZERO - everything is `scratch/m574/text.txt` + `ghidra_out/index.csv` | meta |

Every `V` row above is the archived row's verdict verbatim: its mutant (MU1-MU25) and its `evidence/m329_*.txt:line` cites stay in `docs/named-archive-m329-rows.md` (same row order), so no V row here is unattested.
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
## M334 (s316-chain2, STATIC, zero box) - FUN_004f47f0's upkeep-FAILURE branch = a DIFFICULTY-GATED AUTO-SELL of one facility; ENERGY is ASSIGNED the price, not refunded (closes pick (x7); CORRECTS `docs/named-archive-m32-m84e.md:268`). FULL-LENGTH ROWS VERBATIM at `docs/named-archive-b29-rows.md:5` (sha1 `579f90da7d8c`); this stub governs, one line per claim

- 3-way dispatch after `ENERGY -= cost`: A `cmp [block+0x8],1` -> clamp, B `cmp [base+0x50],neg(item)` -> clamp, C sell; the zero source is `xor eax,eax` @0x4f4960 (`evidence/m334_powershort_census.txt:4-10`) - V MU1-6,MU35,ME2.
- `block+0x8` = EFFECTIVE DIFFICULTY: create 0x59eed6 = `ds:0x985aec` / imm 3, save-load 0x57ef57 through `[ecx*4+0x94d438]` with ecx = 2095*eax => difficulty<2 never sells (`:11-18`) - V MU7-9,MU26,MU33,MU38,ME1,ME5.
- the sell clears the SAME bitmap bit the charge tests (derived 304*base + byte + 0x95da9c) (`:19-24`) - V MU10-13,MU22-24,MU27,MU28,MU39,ME3 + RIVAL2.
- `ENERGY := FUN_004e40a0(owner,1,-1) * row[item]+12` with 0 reads of block+0x220 => the archived "refund (+=)" is REFUTED (`:25-29`) - V MU14-17,MU29,MU30,MU36,MU37 + RIVAL1.
- announced `FUN_0048f100('POWERSHORT',0x10000,0xe,'genwarning_sm.pcx',0)` + `FUN_006265a2(1,row[item]+0,-1,-1)` (`:30-34`) - V MU18-20,MU25,MU31,ME6.
- no loop exit after a sale => several facilities can go in one round; 0 folded refs to block+0x220 (control: 10 image-wide) (`:35-39`) - V MU21,MU22,MU34,ME3,ME4.
- INFERRED/OPEN: `base_rec+0x50` = queue head; `row+12` runtime value (.bss) => numeric ENERGY outcome; FUN_004e40a0 = ECONOMIC FACTOR - lead (`:39`).
- ACCEPT `scripts/m334_powershort_census.py` 7/7 `5b5ece39af02baba`; harness 45/45 `a5a5091e533f7883`, selftest 6/6 (`evidence/m334_mutate.txt:47-49`).

## B28 (s316 BUILD, zero box) — the UPKEEP FEEDER made EXECUTABLE on the save's OWN base records; the CARRIED HALF-UNIT becomes a modeled block-A field (`sim/feeder.py` law, `sim/composedfeeder.py` run, spine §B28). ACCEPT `python3 -u -m sim.selftest --b28` -> **`PASS B28: 8/8 gates`** digest(rows) `705a4520c08c4062` / print `99c52201f073499d` / container `38bba29ab857654b`, 2 runs byte-identical (`evidence/b28_feeder_exec.txt:9`); harness `python3 -u scripts/b28_mutate.py` -> **`HARNESS PASS 18/18`** digest `3974d739da3af55f`, 8/8 gates covered, NO-OP `[]` (`evidence/b28_mutate.txt:20-23`). Post-#351-review: G4 asserts the pinned offset+value (244 / -1), G3 asserts the inert window against a control scan, G7 asserts the exact 7/8 and its miss, G6 measures the honest run's zero touch set.

ROTATED VERBATIM to `docs/named-archive-b28-feeder-rows.md` (sha1 `bd196a95e56c8016`); this stub governs: one line per claim; acceptance `python3 -u -m sim.selftest --b28` -> **`PASS B28: 8/8 gates`** digest `705a4520c08c4062`, harness `scripts/b28_mutate.py` -> **18/18** `3974d739da3af55f`.

| claim (one line each; full rows in the archive) | evidence | conf |
|---|---|---|
| `ds:0x985ba0` is CARRIED in the save's state header (file offset 244) and reads -1 in m54b_clean; the 4f48dc sign skip fires and the halving runs 0 times here | `evidence/b28_feeder_exec.txt:5` | V MU6 |
| the container's own `+300` octet is the executable feeder's full-price total 8/8; the no-list rival's exact 7/8 and its single miss `[own_player=3]` are asserted | `:8` | V MU5/MU9/MU10/ME3 |
| bounds are the PARSED immediates 1 / 0x22 / 0x27: VISITS 1..38, CHARGES 1..34, upkeep dword at row+0x10 | `:3` | V MU4/ME2 |
| charged only when the bit is set in the base's own `+0x8c` bitmap (18/18); ids 32..38 inert here (0/18 in `+0x90..+0x93`, 14/18 control windows nonzero) | `:4` | V MU5/MU9/ME6; bitmap WIDTH past `+0x8f` OPEN |
| charge = `trunc((cost+carry)/2)` (cdq/sub/sar, not a shift), parity written back into bit5; full-price leaves the carry | `:6` | V MU1/MU2/MU3/MU8 |
| FIXTURE-ONLY persistence: no carry written by the save's own run; honest run touches `[]` and rewrites bit5 unchanged | `:7` | V MU3/MU7/MU8/MU11/MU12/ME4/ME5 (fixture-only) |
| the NOUN of `ds:0x985ba0`; `ebx` == the charged base's owner | M333 G6 (no .text writer) | INFERRED |
## M335 (s317-chain2, pick (x6), STATIC 7/7) — the difficulty LADDER: `ds:0x985aec` indexes alpha.txt's six `#DIFF` names at `0x94d2ac` in file order; 4 = Thinker, 5 = Transcend - FULL rows VERBATIM at `docs/named-archive-m387-m335-rows.md` (sha1 `3414cbfc831e5ffd1e9df8ed54757cb2061a8ee2`, 2355 B); this stub governs.
## M337 (s318-chain1, x8, STATIC 8/8) — item table row order = alpha `#FACILITIES` FILE order (rec i = alpha row i-1)

| fact | evidence | status |
|---|---|---|
| `0x984d48` = `0x984d38`+`0x10`: fold `esi*3<<4` + `[eax+0x984d48]` reads rec idx's upkeep | G6 `:86` MU5,6 | V |
| loader 0x57a7ef..0x57a899 opens FACILITIES (0x691ccc, 0x5ea431) | G1 `:81` MU4 | V |
| the same loop writes recs 1..71 (`esi=0x984d74`=rec1+0xc, +0x30, end `0x985ac4`=rec72+0xc), rec 0 untouched; 1 line-read + 1 record step per iter => k-th line -> rec k | G2/G4 `:82,:84` MU1,3 | V |
| rec i == alpha row i-1: 6-vs-11 branch at rec 39 == alpha's first 11-token row (idx 38, alpha.txt:629) | G4 `:84` MU2 | V |
| one token per comma (`0x5ea985`); stores `+00,+0c,+10,+14,+18,+04,+18,+1c,+2c,+24,+28,+20` — supersedes M53i's +0x20/+0x28 (swapped) | G5 `:85` MU7,8 | V |
| "39" = consumers' bound (`cmp esi,0x27` @0x4f4a35), array ends rec 72; projects are this loop's (`jl` 0x57a866 skips 5 trailing stores) | G2/G7 `:82,:87` MU11,12 | V |
| OPEN: a non-UI writer putting 6+ into `0x8f0c11`/`0x985aec` (the inclusive clamp would index `0x94d2c4`, outside the table); FUN_0060c555's API; index provenance of 0x44a1c8 / 0x57c606 (0x48678f ANSWERED by ## M336) | - | lead |

## M336 (s318-chain2, STATIC 7/7) — `0x8f0090` = the DIFFICULTY byte of RECORD 1 (stride 0x176, frame `0x8eff18`); one UNCLAMPED `#DIFF` reader 0x486788; index 6 -> `0x94d2c4` — `evidence/m336_cell090_consumer.txt:1`

| claim | line | kind |
|---|---|---|
| ADDRESS census (3 forms; residue): loads at +2 = {0x486788} only, 6 stores, residue EMPTY, no address materialisation | `:1-14` | V MU1,MU4,MU9,MU14 |
| TARGET=FRAME+0x176+2; end `0x8f0ac8`; rec-1 ptr `0x8f008e` @0x525c42 | `:16-23` | V MU2,MU5 |
| chain: k=[ebp-0x8] (0x4865dc/5f5/77c) -> +1 -> imul 0x176 -> `[ecx+0x8eff1a]` -> `[edx*4+0x94d2ac]`, 0 gap | `:25-39` | V MU3,MU13 |
| walk stride `add eax,0x176` (0x4e24ab), 8 iters, iter 1 = TARGET; field+2 store sources = each register's own load (0x8f0c11 x3, lit 0) | `:41-56` | V MU8,MU11 |
| base/end READ 0x57ac74/0x57ac88 = 6 rows; only clamp 0x486f30 `FUN_00423af0(diff,0,6)` INCLUSIVE => 6 -> `0x94d2c4` | `:58-90` | V MU6,MU7,MU10,MU12 |
| OPEN: FUN_0058e7f0 >=6? — ANSWERED by `## M340`: ADMITTED verbatim (7/7); record indices assumed 0..7 | - | lead |

## B29 (s319 BUILD, zero box) — ITEM TABLE DERIVED from alpha through M337's LOADER LAW (`sim/itemtable.py`): `ALPHA_SHIFT=1` becomes a measured consequence (rec i = alpha row i-1); B4's four `table-later` DIFFERS rows are M46's alpha-INDEX numbering. ACCEPT `python3 -u -m sim.selftest --b29` -> `PASS B29: 9/9` rows `e4b1c98e68ff8685` print `377094bc16aa8f27` table `fa829fcd87cf43d5` (`evidence/b29_item_table.txt:85-86`), 2 runs + direct entry identical; harness `HARNESS PASS 9/9` `ae1f8e0292a59ed3`, NO-OP `[]` (`evidence/b29_mutate.txt:10`), ST 4/4.
- window == census: 72 recs, branch 39, widths 42/2/27 (`:77`) — V MU2.
- derived == sim table 38/38 name+upkeep; shift-0 differs 22 by value / 38 by name (`:78`) — V MU1/MU3.
- five pinned 5/5, raw 3 / disabled 2 == 0x744f28; at-index rival 0/5 by name (its value-only 3/5 is printed as NON-discriminating) (`:79`) — V ME4.
- four DIFFERS: at the alpha index 4/4 M46 values, at index+1 0/4 (`:80`) — V ME2.
- recs 39..71 built, 0 reachable (bounds 1..34); bound 39 == branch (`:81`) — V MU2/ME3; B28 re-run fed the derived table reproduces `705a4520c08c4062` / `99c52201f073499d` / `38bba29ab857654b`, honest touch `[]` (`:82`) — V MU1/MU3 (G7).
- OPEN: why M46 numbered by alpha line; rec 39..71 trailing columns; the 11-token re-sync INFERRED.

## M338 (s319-chain2, STATIC 8/8, review #357 hardened; ROTATED by s321-chain2) — the LAST two `#DIFF` readers: `0x57c606` is the literal loop counter 0..5; `0x44a1c8` indexes with a hall-of-fame record byte (+0x20) that is the faction's EFFECTIVE DIFFICULTY. FULL-LENGTH TABLE VERBATIM at `docs/named-archive-m341-rows.md:5` (sha1 `b82cddad74c8`); this stub governs, one line per claim

| claim | line | kind |
|---|---|---|
| table census: `.text` refs to 0x94d2ac = 2 base loads + 7 scaled readers {0x44a1c8,0x484cc9,0x485426,0x48678f,0x486f40,0x57c606,0x599405}, 0 stores | `:1` | V MU2,MU11,MU12,ALG1 |
| `0x57c606`: `xor esi,esi` precedes; only esi write is `inc` 0x57c6ca; `cmp esi,6`/`jl` = 0..5, same 6 as the loader end 0x94d2c4 | `:2` | V MU1 |
| `0x44a1c8`: 6-insn window, `dl=BYTE[eax+0x20]`, 0 insns between byte load and `[edx*4+0x94d2ac]`, 0 eax clobbers | `:3` | V MU3,MU15 |
| `[ebp-0x1c]` = a 0x983a10 record: 3 stores, the 0x4497b7 source is `lea eax,[edx*4+0x983a10]` with `(8-1)*(1+4)*4 = 0x8c` | `:4` | V MU4,MU5,MU13 |
| buffer = `hallfame.jhh`: fopen 0x64c980 window, read size 0x1324, zero-init 35x0x8c to 0x984d34 | `:5` | V MU6,MU7 |
| field +0x20: 7-function module, exactly 2 stores (0x44b15b from faction block +8, 0x44b612 struct copy) | `:6` | V MU8,MU9 |
| 0x94d438 = the faction's EFFECTIVE DIFFICULTY (creation 0x59eec3 branch, save-load 0x57ef57) | `:7` | V MU10,MU14 |
| rivals dead: index is not 0x985aec; 0x983a10 is not the faction array (0x8c vs 0x20bc); 0x57c606's index is not stored | `:8` | V MU7 |
| ACCEPT `PASS M338: 8/8` `1ae1563d47d0039e` x2, harness 16/16 `56455db0eadbedd7` | `:9` | V |
| OPEN: the +0x20 index is UNCLAMPED; a pref >=6 is ADMITTED (M340); 0x44a1c8's window is the HoF screen (INFERRED). **CLOSED by `## M341`:** the window's page arithmetic | - | lead |
## M340 (s320-chain1, pick (x6) residual = M338's #1 lead, STATIC 7/7, review #358 hardened) — FUN_0058e7f0 ADMITS a `Difficulty` pref >= 6: no bound anywhere in the read -> parse -> store chain, so index 6 reaches `0x94d2c4`, one dword past the six-row ladder. FULL TABLE VERBATIM at `docs/named-archive-m340-rows.md` (`dceab1fc162b3b519d1abce76800c81bb5bb4bd4`); every `:<line>` below is `evidence/m340_pref_admission.txt:<line>`; this stub governs, one line per claim  ACCEPT `scripts/m340_pref_admission.py` -> `PASS M340: 7/7`, rows `1cc44d0146a8b419`; harness `12/12`, NO-OP `[]`, `a2a1726721114b4d`.

| claim (one line) | evidence | conf |
|---|---|---|
| 18 `call edi` sites, each with a 6-push window holding one `push 0x100` (argc-6); exactly ONE key `0x692718` = PE `"Difficulty"` (`0x58e8a1`), lpDefault push IS the itoa(0) buffer `0x997120`; its store `ds:0x92bde8` @`0x58e8c6` is the only store to that cell | `:3-8` | V MU1,MU10,MU11 |
| `0x58e8a9..0x58e8c6` is 10 straight-line insns (0 jcc/jmp/ret), two stores (`ds:0x996be8` cursor, `ds:0x92bde8`) | `:6-18` | V MU2,MU7 |
| the stored eax IS `0x6287e2`'s return: both wrappers branch-free, no eax write after their call | `:19-21` | V MU2,MU3,MU9 |
| the parse chain compares CHARACTER CLASSES only; constants ∩ {2,3,4,5,6} EMPTY | `:22-42` | V MU4,ALG1 |
| POSITIVE CONTROL, same function: `Language`'s consumer has `cmp [ebp-0x4],0x4; ja` — no such bound on the Difficulty path | `:44-58` | V MU5 |
| ladder endpoints MEASURED (`0x94d2ac..0x94d2c4`), 6 rows from `cmp esi,0x6`; k=5 -> `0x94d2c0`, k=6 -> `0x94d2c4` | `:61-65` | V MU8 |
| the three pref-fed readers (`0x48678f`/`0x44a1c8`/`0x599405`) index TABLE at scale 4 from a memory-loaded index, def-use gap 0/0/2 insns with no branch | `:67-76` | V MU6 |
| OPEN: what `0x94d2c4` holds at runtime (box read); whether `0x57c7b0`'s paired write supplies a bounded value | - | lead |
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

## M339 (s320-chain2, STATIC 7/7, review #359 hardened) — 0x5f1394 = the modal SCREEN RUNNER; its return is the screen OBJECT's `+0xa40` result cell, and the difficulty dialog writes that return into `ds:0x985aec` + all 8 faction blocks. FULL TABLE VERBATIM at `docs/named-archive-m339-rows.md` (`9a93e8acca0a99ac0779babaa63a94ae5afca934`); this stub governs, one line per claim; every `:<line>` below is `evidence/m339_modal_runner.txt:<line>`

| claim (one line) | evidence | conf |
|---|---|---|
| FUN_005f1394 = 11,207 B / 2,235 insns, `ret 0x8`, SEH 0x66f786, `sub esp,0x38c`; vtable lane {15c,160,164,16c,170} | `:1`, `:42-43` | V MU1,MU2,MU9 |
| 7 exits all through the ONE SEH-restore label; `[obj+0xa40]` read ONCE, written 0x; +0xa44 never read | `:43-44` | V MU3,MU7,ALG_A1 |
| 94 direct thiscall sites: 76 `lea ecx,[ebp-…]`, 14 pointer slots, 3 register, 1 global 0x9210a8; none receiverless | `:45` | V MU4,MU10 |
| FUN_004ddaa0: seed 0x985aec -> obj+0xa44, `call 0x5f1394`, `test eax`/`jge`, store-back + 8-iteration faction loop (0x20bc) | `:46` | V MU5,MU6,MU8,MU11,MU12 |
| rivals dead: runner is not the chooser (0 refs in 2,235 insns); return is not a dialog ID (only -1/0 immediates) | `:47` | V MU7 |
| ACCEPT `scripts/m339_modal_runner.py` -> `PASS M339: 7/7` `d76a5e83770b77bb` x2; harness 13/13; `--selftest` 3/3 | `evidence/m339_mutate.txt:17` | V |
| OPEN at s320: writer of `[screen+0xa40]` — CLOSED by M343 (3 dialog-family methods) | - | lead |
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

## M343 (s323-chain2, STATIC 9/9, review #365 hardened) — the M339 OPEN `[obj+0xa40]` writer: THREE dialog-family methods publish the SELECTED item there; the runner only reads it

ROTATED VERBATIM to `docs/named-archive-m343-a40-rows.md` (sha1 `a7f9573ef60c5314`); this stub governs: one line per claim; acceptance `scripts/m343_a40_writer.py` -> **`PASS M343: 9/9`** `bcdace84a0352b4a` x2; harness 12/12 `[]`.

| claim (one line each; full rows in the archive) | evidence | conf |
|---|---|---|
| census: 97 refs name 0xa40 = 25 indexed (12 fns) + 72 field, all dword (47 stores / 25 reads); 0 `lea ..+0xa40`, 0 `,0xa40` immediate | `evidence/m343_a40_writer.txt:5-22` | V MU1 |
| writers: FUN_005f5759 x4, FUN_005f58fa x3, FUN_005f5a11 x2 (ds:0x9977f0); runner FUN_005f1394 = 1 read, 0 stores; ctor FUN_00405ef0 0 refs | `:66-77`,`:24-26` | V MU4,MU5,MU2 |
| receiver fingerprint = {[+0x21d0] container, [+0x2350] state}: exactly 4 fns; the '>=3 of {21d0,2350,30a8,3100}' rival admits 2 more | `:28-64` | V MU3,MU9 |
| identity chain 0x5f13b2 -> 0x5f3f45 `[ebp-0x394]+0xa40`; 5a11 reloads ds:0x9977f0 and both stores reach it (10 links, adjacency asserted) | `:79-88` | V MU7,MU10 |
| value law: each writer publishes {0, `[this+0x2228]->[+8]->+0xec`, `FUN_005fdcf7(+0x21d0)`}; the -1 @0x5f581c needs arg==-2 and `[+0x30a8]&0x40` | `:89-99` | V MU6,MU8,MU11 |
| ACCEPT `scripts/m343_a40_writer.py` -> `PASS M343: 9/9` `bcdace84a0352b4a` x2; harness 12/12 `[]` | `:118`, `evidence/m343_mutate.txt:25` | V MU0 |
| OPEN: dispatcher of the +0x64 slot (19 `call [reg+0x64]`, 0 direct); the container past +0xec; consumers of `[this+0x3100]` | - | lead |
## M344 (s323-chain1, ANALYSE, static; ACCEPT `scripts/m344_completion_caller.py` -> **`PASS M344: 8/8 gates`**, digest `034bf0e1a1606d2c`, 2 runs identical (`evidence/m344_completion_caller.txt:148`); harness `scripts/m344_mutate.py` -> **10/10**, NO-OP `[]` (`evidence/m344_mutate.txt:14`)) — NO API caller completes production: the stamp is the base screen's inline `or` @`0x4f0ec0`.

ROTATED VERBATIM to `docs/named-archive-m344-rows.md` (sha1 `e7b59fa35e2635c8`); this stub governs: one line per claim; acceptance `scripts/m344_completion_caller.py` -> **`PASS M344: 8/8 gates`** `034bf0e1a1606d2c` x2; harness 10/10 `[]`.

| claim (one line each; full rows in the archive) | evidence | conf |
|---|---|---|
| all 27 item args resolve (imm 18 / callret 3 / clamped 2 / loopctr 2 / param 2); split 16 set=1 / 8 set=0 / 3 variable; 0x40dd3c is the only divergent row | `:4-38` | V MU1,MU2,MU3 |
| 0/27 items' resolved class is QUEUE; 0/8 caller fns calls the pop | `:34`,`:40-49`,`:141` | V MU4 |
| the 4 register-item set=1 sites: 0x41c6f8, 0x41d8fc, 0x508c85/0x508cee | `:127-131` | V MU5 |
| stamp = `or BYTE PTR [eax],cl` @0x4f0ec0 in FUN_004ef6d0; 0x86 precedes the pop @0x4f0f46 | `:51-70`,`:143` | V MU6,MU8 |
| the block spends `[edx+0x40]` by edi then reads `[edi*48+0x984d38]`, edi unwritten between | `:112-124` | V MU7 |
| the build-finished posts go to the text bank whose consumer M348 found (Script.txt `#PRODUCEXQ/G`); FUN_00636b1e is the Create Session dialog | `evidence/m348_slot_template.txt:63-69` | V MU12 (M348) |
| the 8 caller ROLES; `edx` at 0x4f0ca1 = the base record; +0x40 = accumulated minerals; edi = the completed item | `:40-50` | INFERRED |
| ACCEPT `scripts/m344_completion_caller.py` 8/8 `034bf0e1a1606d2c` x2; harness 10/10 `[]` | `:148`, `evidence/m344_mutate.txt:14` | V MU0 |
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

## M346 (s325, ANALYSE, static; M348 qualified the 'alert' framing: the bank is the general text-variable bank; ACCEPT `scripts/m346_alert_raiser.py` -> **`PASS M346: 18/18`** `ab4f0ca8123245bb` x2 (`evidence/m346_alert_raiser.txt:110`); harness 22/22 `[]` (`evidence/m346_mutate.txt:25`)) — the build-finished ALERT = 2 posts into a 10-slot `$`-token table; `0x985b10` is NOT its channel.

| claim | evidence | conf |
|---|---|---|
| 0x4f0f46 = `call 0x4ef5d0` (the queue pop) and between it and 0x4f0f9b the block posts exactly 2: 0x6265a2 kind 1 @0x4f0f78, 0x626634 kind 2 @0x4f0f96 (14 in FUN_004ef6d0); payloads `[edi*48+0x984d38]` / `0x927894+1436*idx` | `:5-17`,`:27-37` | V MU1,2,3,4,5 |
| table: payload 0x999ff4+4k, owner 0x999fcc+4k, text 0x99a01c+0x100k, `cmp k,0x9` + `jle` body = TEN slots | `:41-46` | V MU6,7,8,9 |
| expander FUN_00625b20: 4 reads 0x999fa4 + 4 `shl REG,8; add REG,0x99a01c` (same register); tokens 0x69911c `$`/`$NUMBER`/`$NUM`/`$HEX`/`$LINK<` | `:59-62` | V MU10,11,12,13,14 |
| RETRACTED by M348 (G12, MU12): FUN_00636b1e is the multiplayer CREATE SESSION dialog - it draws `Session Name:`/`Maximum Players:`/`Session Password (Optional):` (0x6998b0/c0/d4) and re-loops while strlen(slot1) > 0x10 (session-name bound), so the slot 0/1/2 first-byte clears @0x63730e,15,1c are that dialog's field init, NOT a drain | `evidence/m348_slot_template.txt:76-79` | V MU12 |
| RETRACTION: 0x985b10 = player mask (M96,M308), not the channel: 0 refs in the 5 alert fns and the post window, 0 stores in FUN_004ef6d0 | `:81-83` | V MU18,19 |
| no pop/consume: the only first-byte writers of the 10 text slots are the 2 publishers + the three field-init clears inside the Create Session dialog (0x63730e/15/1c) - M348 re-read | `:86-88` | V MU20 |
| OPEN (narrowed): the `inc/add` counter 0x999f90 family is NOT measured; the template consuming slots 1/2 was ANSWERED by M348 - a Script.txt record, not .rdata (`## M348`); the bank is a general 10-slot text-variable bank (63 refs / 30 fns), not an alert-private queue | - | INFERRED |


## M348 (s326, ANALYSE, static; ACCEPT `scripts/m348_slot_template.py` -> **`PASS M348: 12/12`** `a3d46c017673526a` x2 (`evidence/m348_slot_template.txt:87`); harness 13/13 `[]` (`evidence/m348_mutate.txt:14`)) - slots 1/2 are consumed by a Script.txt record (`#PRODUCEXQ/G`), NOT an .rdata string; M346's `drainer` RETRACTED.

| claim | evidence | conf |
|---|---|---|
| the 10-slot bank (payload 0x999ff4, owner 0x999fcc, text 0x99a01c stride 0x100, numeric 0x999fa4, k<=9) is GENERAL: 63 sites in 30 fns, 7 sites build `k<<8+0x99a01c` (4 expander, 2 setters, 1 modal @0x5f12ee) | `:4-7`,`:59-63` | V MU1,MU11 |
| setter A FUN_006265a2(index, LABEL-ID) resolves via table 0x997b28 (`call 0x61482f`) then strcats; setter B FUN_00626634 copies a LITERAL; both clear the slot byte, return 3 above k=9 | `:10-19` | V MU2,MU3 |
| completion block: slot 1 = `[0x984d38+edi*48]` (item label id) @0x4f0f78; slot 2 = `0x927894+ebx*1436` (base name) @0x4f0f96 | `:21-27` | V MU4,MU5,MU6 |
| key = `PRODUCEX`(0x68cfc4)+`Q`/`G` into 0x997120 (fallback `PRODUCE` 0x68cfe8) -> FUN_0048f100 @0x4f122a, which sets slot 0 = `[0x8f0d60]+0x13` @0x48f20f | `:29-44` | V MU7,MU8 |
| consumer = Script.txt: `#PRODUCEXQ/XG` read slot 1 (`$ITEM1`, XQ also `$NUM1`), no slot-2; `#PRODUCE2/3` read `$<M1:$FACTIONADJ2>`; .rdata has 0 `$<` (only `$LINK<`) | `:46-55` | V MU9,MU10 |
| RETRACTION: FUN_00636b1e = multiplayer Create Session dialog (labels 0x6998b0/c0/d4, strlen(slot1)<=0x10, jmp 0x63724e); M346's 'drainer' withdrawn | `:63-69` | V MU12 |


# M350 (STUB — rows VERBATIM: `docs/named-archive-m352-rows.md`; `:N` = a line of `evidence/m350_pref_cowriters.txt:1-162`)
| FUN_0058e7f0 = the block's only profile-backed INITIALISER | `:3-16,162` | V MU1,2,14,15 |
| EXTENT | `:54-69,157` | V MU3-5 |
| 57 co-refs / 32 scalar co-stores in 14 scalar fns (10 store + 4 read-only) | `:70-95` | V MU8,11,12,13 |
| LAW | `:96-133,160` | V MU6,7,9,15 |
| publisher 0x58f3d0 | `:144-155` | V MU10 |
| ANSWERED (M352): `ds:0x6926ec` = literal "Prefs Format"; 8 `call edi` = WritePrivateProfileStringA | `evidence/m352_persist_writeback.txt:124-131` | V M352 MU10,MU2 |
## M347 (s324-chain2, STATIC 12/12) — M341's OPEN `+0x59f4` WRITER: the `+0x5970` child selector; the page bound IS 7

| claim | evidence | conf |
|---|---|---|
| 0x59f4 = sub 0x5970+0x84; ctor 0x44ba40 -> 0x6290b0; vtable 0x674c5c+0x30 = 0x4495e0 loads it @44970f | `evidence/m347_page_writer.txt:2-4` | V MU1,MU2 |
| ctor 0x6290b0 never writes +0x84 (0 stores); init 0x629169 writes -2 | `:5` | V MU3 |
| 4 stores only: -2 @629187, -1 @6292ca/@62936e, id @629363; 0 lea-alias | `:6-11` | V MU4,MU5 |
| call SET = 4 (init/register/select x2), receivers lea[reg+0x5970] x3 + abs 0x74df70 (=0x748600+0x5970) | `:12-18` | V MU6,MU16 |
| ids {1..7}: 7 children (mov/add/cmp pinned), counter inc'd and reloaded AFTER the store @4493e1/4493f8; Init 0x5f9e85 -> +0xa78; selector compares +0xa78 | `:19-24` | V MU7-MU10,MU17 |
| writers: 7-block scan -> block+1 (pushed 0x44ae6b); player = ds:0x91b5b4 pushed 0x44b725 = SITE B cell [screen+0xa4c] (1..7, M312) | `:25-28` | V MU11,MU12,MU18 |
| no guard; -1 store = the NOT-FOUND branch (je @629331 -> 0x62936b); -1/-2 index BEFORE 0x983a10 (0x983498../0x9831dc..) | `:29-33` | V MU13,MU19 |
| rivals DEAD: ctor-zero, census (1 plain + 12 [r+r*4+] outside 0x44xxxx), 0-based ids, cap-32, receiver-blind 2/35 | `:34-41` | V MU3,MU14,MU10,MU7,MU15 |
| ACCEPT `scripts/m347_page_writer.py` `PASS M347: 12/12` `3fadfd6e6d26e64c` x2; harness 20/20, coverage 12/12 | `:55-57` | V MU0 |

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

## B32 (s327 BUILD; ACCEPT `python3 -u -m sim.unitoracle` -> **`PASS B32: 10/10`** `e6875c63c8c2f911` x2 (`evidence/b32_unitoracle.txt:53-54`); harness **13/13** `155781675e5086a1` (`evidence/b32_mutate.txt:16`)) — the UNIT leg on the recorded trace: 4/4 unit heads stamp the mapper bit, 0/2 facility-range do, the post-pop head 0/6. NAMED cap: B30 rotated VERBATIM to `docs/named-archive-b32-rows.md:5`, sha1 `7a11114cc0b2ee78ef113acdb95260b5228cffa0`, `--verify` 7/7 (`evidence/b32_named_rotate.txt:9`). `:N` = a line of the ACCEPT evidence.

| claim | evidence | conf |
|---|---|---|
| heads `[321,-2,-8,2,-3,-6]` = 4 UNIT / 1 FAC / 1 BIG; local decode == M349's 30-row `UNIVERSE` row-for-row | `:43` | V MU11 |
| before-sample head PER LEG: 4/4 unit heads gain exactly the mapper bit (`-2`->2, `-8`->8, `-3`->3, `-6`->6); 0/2 facility; B31's bulk rule 0/6 | `:25`, `:51` | V MU3,MU7 |
| the AFTER-sample head scores 0/6 -> the stamp reads the head BEFORE the pop (M344's order) | `:28`, `:45` | V MU5 |
| before OR mask == the recorded after window at 4/4 unit boundaries; only the mapper byte moves | `:35-39`, `:47` | V MU6,MU13 |
| facility side: 321 -> byte 40 (off the 8-byte map, 1 refusal); facility 2 at Virgin Soil predicts `04 00 00 08 00` vs recorded `10 00 00 00 00` | `:34`, `:37`, `:48` | V MU10 |
| 2 losses, both on the 2 non-unit rows; each unit row's gain set is exactly its bit | `:49` | V MU9 |
## M351 (s328-chain2, 15/15) — the CHOOSER producer: a unit row's item IS the negated TYPE ORDINAL
| modal 0x496ad0: `and eax,0x20` @0x49772a, `neg eax` @0x49777c; item = row+4 (0x401940), flags = row+8 (0x495480) | `evidence/m351_type_producer.txt:95,100-101` | V MU1,MU2,MU10,MU11 |
| rows: A idx<0x80 item=cand[idx]@0x9267e4 \|0x20 -> +item; B i=1..0x47 item=i flags=0x4960f0(i)\|0x10 -> -i; 0x4960f0 in {0,1,2,3} so 0x20 never set | `:97-99,109` | V MU5,MU8,MU9,MU17,MU18 |
| i is the TYPE ORDINAL: 0x984d38+0x30*i name / 0x984d44 cost (= M349's) | `:97,104` | V MU4,MU5 |
| chooser uses -i: afford 0x495c2f, queue-slot cmp 0x495e5c @0x495566; A cmps +item @0x495aef | `:108` | V MU15,MU19 |
| 0x418b57 stores it to ds:0x8f0d60+0x50 on pos==0; 0 negs in 381 insns | `:102` | V MU12,MU13 |
| RETRACTED: M68's "195 -> -3" is a STALE cell read (m68 verdict line parses "re-sorted"); cell = row counter @0x495b00 | `:107` | V MU14 |
| ACCEPT 15/15 `504c7342fb16273b` x2; harness 20/20 | `:112-113` | V MU0 |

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
## M367 (s335-c3, 27/27) — the 13 relations labels ARE labels.txt lines: element = off/4, line = 10+element. ACCEPT `python3 -u scripts/m367_label_index.py` -> **`PASS M367: 27/27`** `a48d5dd630542166` (`evidence/m367_label_index.txt:104`, digest `:105`); harness 30/30 (`evidence/m367_mutate.txt:36`). `:N` = line of that evidence.
| `0x997b20` = heap LINE-POINTER array; one body (0x614681) runs count(0x997b24) -> `shl 2` -> alloc -> store, and 0x997b24 takes the 0x5ea484 return (atoi of the line read) | `:3-14` | V MU1,2,3,25,26 |
| element i = labels.txt line 10+i (count 1089 == the 1089 following lines; elem 0 = `Mission Year`; 3 lines past it unread) | `:16-23` | V MU4,5,6 |
| builder FUN_004db480: 13 add_item rows = 13 of 18 clamp sites, ids = the sync's 13 in order; 0x61482f VALIDATES (arg read by mov/cmp only, 1 compare) | `:24-60` | V MU7,9,10,12,13,14 |
| anchor: 0x4120c4 tests bit 0x1; the je FALLTHROUGH loads 0xa14 `Pact`, its target 0xa10 `Treaty` | `:62-71` | V MU15,16,17 |
| TEXT (13/13 pinned triples): 0x1 Pact, 0x2 Treaty, 0x4 Truce, 0x8 Commlink, 0x10 Vendetta, 0x20 I-want-revenge, 0x400 I-shall-betray, 0x1000 I-have-infiltrator, 0x2000 I-want-to-talk, 0x40000 I-am-atrocity-victim, 0x2000000 I-have-surrendered; high dw 0x80000008 Fight-to-the-death, 0x80002000 Fix-current-status-as-permanent; title `Diplomacy for` | `:73-87` | V MU11,17,19,23,27,28,29 |
| RIVALS refuted: inline strings, no-shift map, ordinals, high=low alias, one page | `:90-101` | V MU20,21,22,23,24 |
| QUALIFIED M364: bit 0x8's label = `Commlink`; AT WAR came off the vendetta case keys (contact-gate reading INF) | `:75` | OPEN |
| ANCHORED by M368: 0x2 = Treaty and 0x4 = Truce also have BEHAVIOURAL keys (0x4 posts `ENEMYTRUCE`, 0x2 posts `ENEMYTREATY`) — see `## M368` | - | V |
## M362 - VERBATIM at `docs/named-archive-m377-m362-rows.md` (sha1 `014390d79870e3d7`, 1173 B): the 0x4db1xx sibling IS the FACTION RELATIONS page; its +0x15a0 group = 13 checkboxes whose ids ARE the bits. ev `evidence/m362_sibling.txt:100`
## M361 — VERBATIM at `docs/named-archive-m369-rows.md` (sha1 `5b172d91184d78ec`, 1466 B)
## M363 — VERBATIM at `docs/named-archive-m369-rows.md` (sha1 `65d68e56dea864c5`, 1616 B)
## M357 (s330-c3, 18/18 static) - the bit -> option LABEL table of the two `Laptop` bitmaps
| six builders push the VA of their OWN section-name string and read it (0x5ea431); every row = next line (0x5ea448) -> strcpy (0x64b9e0) into the page slot -> add_item(text,id) (0x604fd2); 8/12/14/8/17/7 = 66 | `:13-85` | V MU1(G2a),MU2(G1b),MU3(G2a),MU4(G0a),MU17(G1a),MU18b(G3a) |
| slots are the table's consecutive dwords 0x68b678..0x68b7cc and end before the next name; 5 of 6 pages match Script.txt, A/V builds 8 of 11 | `:95-108` | V MU3(G2a),MU14(G3b),MU16(G3b) |
| rebuild 0x492940: 70 ids -> one (field,bit) each, all 66 UI ids present | `:183-184` | V MU18(G4a),MU19(G4b),MU21(G6a) |
| APPLY dataflow: 0x92befc <- {a20,a30,a38,a40,a4c,a54}; 0x92bf00 <- {a24,a34,a3c,a44,a50,a58}; 0x92bf04 <- a28\|a48 (WARNINGS, own key) | `:192-195` | V MU10(G5c),MU11(G5a),MU12(G5b),MU20(G5d) |
| row->bit INJECTIVE per cell: 66 rows, 66 distinct (cell,bit), 0 shared | `:266` | V MU7,MU9,MU13(G6b) |
| Laptop delta = exactly A{7,27,28}+B{19} = "Secret Project movies."/"Interludes."/"Sound effects."/"Monuments." (all A/V) and adds nothing | `:353` | V MU22(G7a) |
| 0x92befc bit 5 = "Tutorial messages." = M355's Difficulty<2 gate bit; defaults re-appear as the loader's add/and immediates | `:354-355` | V MU5,MU15(G7c),MU23(G7d) |
| OPEN: ids 0x37/0x38/0x39/0x50 have no row; bits no row writes (A 4,6,13,26; B 1,14,25-31) | - | lead |
## B33 (s330 BUILD, zero box) — the OR at `0x4f0ec0` is UNIT-ONLY: a facility head (`>= 0`) enters at `0x4efa2c`, spends through `[ecx+0x40]` and never reaches the stamp, whose block's only door is `0x4f0b80 jg` on `[ebp-0x30]` — written at ONE site, the unit branch's `neg`/`mov` @`0x4ef8a4` (`sim/facilityleg.py`; spine §B33). ACCEPT `python3 -u -m sim.facilityleg` -> **`PASS B33: 12/12 gates`** digest `b89b9e6bd940e8d3` (`evidence/b33_facilityleg.txt:65`), rerun byte-identical; harness `scripts/b33_mutate.py` 11/11 (`evidence/b33_mutate.txt:13`).

| claim | cite | conf |
|---|---|---|
| census: FUN_004ef6d0 3,164 insns, 12,298 B contiguous, 0x4ef6d0..0x4f26da == Ghidra size | `evidence/b33_facilityleg.txt:53` | V MU9 |
| CFG closed: 3,482 edges, 0 external targets, 0 indirect jumps | `evidence/b33_facilityleg.txt:53` | V MU10 |
| stamp 0x4f0e90 reached from entry + unit (3,045), NOT from facility (886), sets nested | `:54` | V MU3 |
| door: preds(0x4f0e90)={0x4f0d94}, preds(0x4f0ca1)={0x4f0b80 `jg`} | `:10-11` | V MU2 |
| `[ebp-0x30]` written at `0x4ef8a4` only; none facility-reachable; the census carries the local read | `:16,52` | V MU1 |
| recorded 4/4 unit stamps, 0/2 facility (model 6/6); Virgin Soil head 2 bit absent | `:40,43` | V MU4,MU5,MU6 |
| rivals: shared-OR 4/6 windows, off-map refusal 1/6, after-pop head 0/6 | `:47-49` | V MU7,MU8 |
| OPEN: facility stamp elsewhere (`0x4e4528`/`0x4f3ebc`/`0x4f3f4c`); the 0x98adb8 row | - | lead |

## M356 (s330-chain2, STATIC 17/17) — +0x30 bit 2: 11 setters, 0 AND-clears, ONE XOR-toggler (0x4396f6) -> a STATE BIT, not a latch; +0x24 -> chassis 0x92ae80 (0x90), +0x25 -> offense 0x92b950 (21x0x10), +0x26 -> armor 0x92fd18 (10x0x10); +0x27/+0x28 index none. `:N` = line of `evidence/m356_stamp.txt:1-103`
| claim | ev | conf/mutant |
|---|---|---|
| flags census by SHAPE (last write to the stored register + flags-word load provenance): 46 writes, 11 bit-2 setters, 0 AND-clears, 1 XOR-toggler, 0 unresolved register masks, 16 ANDs all immediate | `:3-50` | V MU1,2,6,14,15,16,25,26 |
| two 0->1 guards: 0x4d2ff9 load->test->jne-skips-store->OR->store->`call 0x584520`; 0x4efe60 stores `al\|4` then tests the OLD bit, `call 0x572800` only on 0->1; band guard `cmp idx,0x40` | `:56-62` | V MU3-5,21,27 |
| finalizer 0x595e80: flags 1/0x105/0x115 (`:41-43`); +0x2b mode from `cmp al,bl` (weapon vs armor) | `:90` | V MU7,8,12,18-20 |
| feeds: +0x24->0x92ae80 (188 chains), +0x25->0x92b950 21 recs (181), +0x26->0x92fd18 10 recs (47), exclusive; reference census 238/227/11, 94/88/6 (0 non-load refs name a table) | `:66-78,87-88` | V MU9-11,22,23,28 |
| rival refuted: +0x27/+0x28 reach no 0x10-stride table; +0x28 writer 0x595d1c only | `:93,96` | V MU13 |
| **RETRACTIONS:** (M354) +0x24 is the CHASSIS ORDINAL, not "domain", and (this draft) "one-way latch" is FALSE — 0x4396e6 `xor dx,0x4` toggles bit 2 | `:50,66` | V MU11,22,25 |
| ACCEPT `python3 -u scripts/m356_prototype_stamp.py` -> 17/17 `c1a2beb794cec9f8`; harness 27/27, NO-OP MU29, all 17 gates covered | `:103`, `evidence/m356_mutate.txt:32` | V MU0 |
| OPEN: nouns of +0x27/+0x28; bit2's UI reading (prototype) INFERRED; alpha.txt 21/10/9 corroboration printed only | `:99` | lead |

## M359 (s332-chain2, STATIC 14/14) — +0x28 = CARRY CAPACITY (V), +0x27 = REACTOR LEVEL (INFERRED); M356's "+0x28 single writer" RETRACTED (anchored census: 2 writers). `:N` = line of `evidence/m359_x1.txt:1-114`

| claim | ev | conf/mutant |
|---|---|---|
| builder 0x595b10 arg->field map: +0x24<-arg0xc, +0x25<-arg0x10, +0x26<-arg0x14, +0x27<-arg0x1c, +0x20<-arg0x18; +0x29<-ret(0x595820) | `:26-35` | V MU2,13,19 |
| #UNITS loader 0x579f40 pushes 6 args to 0x595b10 and its 5th design field is the CONSTANT 1; Plan/Cost/Carry/Icon land at +0x2a/+0x29/+0x28/+0x2e, guarded `test`+`jl` (plan<0) / `test`+`je` (cost,carr==0) with the jump after the store | `:38-55` | V MU3,4,14 |
| +0x28 = CARRY CAPACITY: auto-value gated `cmp byte [wep+0x02],0x7` (weapon index<<4; alpha Mode 7 = Transport; same base +0x00==99 Planet Buster); 0x570860 = chassis+0x03 x reactor, /2 on 0x800000, (3v+1)/2 on 0x80000 | `:61-90` | V MU6,7,15,17 |
| +0x28 has TWO writers (anchored-register census: absolute-displacement form + literal base advanced by 0x34): 0x595d1c + 0x57a041 — M356 G14 row RETRACTED | `:57-59,105` | V MU5,12 |
| +0x27 = reactor level INFERRED: constant 1 for basic units; 127 loads, compare band {1:53,3:54} over 52 clamp sites; UI health `clamp(v,1,3)*10/3` with the input written only by the clamp | `:92-96` | I (MU8,9,18 pin band+chain) |
| +0x2a = PLAN (M354 called it "class"): loader Plan token -> +0x2a; Planet-Buster branch hard-sets +0x2a=5 (alpha Plan 5); 49 sites (4 base regs) compare it with 12 | `:98-101` | V MU10,11 |
| RIVALS: "+0x27 is the Plan column" FAILS (plan is +0x2a, +0x27 gets a literal); "+0x28 one writer" FAILS | `:103-106` | V MU3,5 |
| OPEN: #REACTORS has 4 rows but the health readers clamp 1..3; +0x27's noun rests on elimination + the constant 1 | `:95` | lead |
## M358 (s332, STATIC 10/10) — the 52-byte `0x98ad88` row atlas + row-63 prototype; `0x9267e4` = 128 dwords, NOT 64-byte rows. `:N` = `evidence/m358_row_layout.txt:1-77`
| claim | ev | conf/mutant |
|---|---|---|
| row 0x98ad88 stride 0x34 (756 imul-0x34 sites); row63 base 0x98ba54 | `:20-23` | V MU1 |
| 17 offsets, 1,907 mem refs/227 fns: name[0x20] +0x00 (NUL +0x1f), dword +0x20, bytes +0x24..2e, word +0x30 (+0x31 hi), word +0x32; 0x2f/0x33 unused | `:2-18` | V MU2-4 |
| prototype FUN_00435610: src +0x141fc/200/204/20c -> +0x24/25/26/27, +0x14208d -> +0x20, 0xff -> +0x2e (pairs parsed store-by-store) | `:24-35` | V MU12,MU15 |
| 0x9267e4 = 128 dwords (both builders' parsed loop bound 0x80), entry=(slot<0x40?0:owner<<6)+(slot&0x3f); 7 mem refs ALL `[reg*4+base]` -> NOT 64-byte rows | `:67-77,85` | V MU7-9,MU14 |
| flags bit8: 1 clear (`and [..31],0xfe`) + 3 sets (`or [..31],0x1`), immediates decoded; noun OPEN | `:16,82-83` | V MU11,MU16/INF |
| RETRACT "64-byte row"/"0x98adb8+0x34*i": +0x08..+0x14 = 16 cmp-only sentinels of 0x1c scans (backward jl, 24 iters), NOT fields | `:36-56,86-87` | V MU5,6 |
| CROSS-REF `## M359` (same row): +0x27 = reactor level (INF), +0x28 = carry capacity (V), +0x2a = plan (M354's "class"); the labels printed at `:2-18` are pre-M359 placeholders | `## M359` | ref |
| A: 0x80 slots -> cand[idx] -> [ebp-0x2c] -> call 0x5a73f0 -> imul 0x34; ACCEPT 10/10 `1af1dcb6fcd4a4b6` x2 | `:57-66,98` | V MU10 |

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
## M369 (s336-chain2, STATIC 23/23) — relations bit **0x8 = COMMLINK** (contact); M364's AT WAR **RETRACTED**. ACCEPT `python3 -u scripts/m369_commlink.py` -> **`PASS M369: 23/23`** `475fdceda961ef2d` x2 (`evidence/m369_commlink.txt:141`); harness 39/39 (`evidence/m369_mutate.txt:47`).
| builder row 1 = id 0x8 -> element 875 -> labels.txt:886 `Commlink`; 13/13 id->text (0x10 `Vendetta`, 0x1 `Pact`) | `:3-38` | V MU15,17,19-21,29 |
| vendetta block (0x442cd3..0x442e42) READS mask 8 both ways — fac operands 0xa24/0xa28 — and jumps FORWARD (0x442d40/0x442d5c->0x442d7d); 0 parsed stores into either relations dword; case 7 runs the same guard for a non-war option | `:40-62` | V MU1-6,36,37 |
| `FUN_00551a20`: `or ebx,0x80000108` is in the `test bl,0x10` branch (0x551abf->0x551b11), NOT 0x7 (M364 ev `:184` mislabel); the 0x7 peace branch clears exactly 0x10|0x40|0x8000|0x10000|0x100000; all 5 branch tests known, every and-mask keeps bit 8, mask 8 = symmetric OR (reload 0x551bea) | `:58-79` | V MU7-12,33,34 |
| 10 explicit bit-8 writes, 8 fns, masks {8 x3,0x18,0x80000008,0x80000018,0x88000008 x4}; the 3 plain-8 writes (council 0x42999d, commit 0x4dae13, pod 0x56f5ad) carry the EXACT pinned mask; the pod's guard sits 0x48 B before its only setter call and its jne jumps PAST it; the council call rides both loops | `:80-115` | V MU22-28,30,32,35,38,39 |
| `FUN_005076d0` pushes 0x10 on both exits (0x507abc/0x507c6d), 0 push 0x8: the war record carries 8 only via the setter's implication | `:117-121` | V MU13,14 |
| RIVALS refuted: AT WAR (pod/council set it with war bits clear), high-dword label (0x80000008/0x80002000 = other texts), bookkeeping flag (row 1 is a page noun), case-8 membership (same guard on a non-war option) | `:123-140` | V MU13,16,18,20,37 |
| INF: is 0x8 also the AI's "can address them" predicate inside the 0x18/0x88000008 war writes? | - | INF |

## B36 (s337-chain1, BUILD 10/10, zero box; 14 mutants, review #402 hardened) — the relations STATE MACHINE: FUN_00551a20 extracted and RUN. ACCEPT `python3 -u -m sim.relations` -> `PASS B36: 10/10` `b20f5818dee2d861` x2 (`evidence/b36_relations.txt:82`); harness 14/14 NO-OP `[]` (`evidence/b36_mutate.txt:16`).
| WRITER: SIX blocks — predicates 0x7/1/0x10/0x17/0x1f on the CURRENT ebx then an UNCONDITIONAL tail @0x551bc7; the flat op list equals the pinned 10-entry address table; 8 stores == the 8 stored ops (one per direction), 161 insns | `evidence/b36_relations.txt:14,28` | V MU1,2,10,11,12 |
| TRANSITIONS: pact=0x3; truce-after-war=0x8000010c (0x8/0x100 survive); war on a pre-state carrying 0x7|commlink=0x80000118; combined 0x11=0x8000011b (the tail OR re-adds the mask) — each equals BOTH the dump program and its literal | `evidence/b36_relations.txt:40` | V MU4,11 |
| PARITY: setter == dump program on 40,960 (state,mask) pairs, 0 dis; a FLAT address-ordered executor (no block grouping) agrees on 8,192 more | `evidence/b36_relations.txt:29-31` | V MU2,3,5,6,12 |
| 40,976 transitions: pact=>treaty keyed on the WRITE, all 2,563 war-only writes (0x10, no ladder bit) leave the ladder empty, symmetry + idempotence | `evidence/b36_relations.txt:59-60` | V MU3,5,6 |
| TRANSCRIPT 16/16 (`ac8c2caad0d71d55`); classifier chain @0x507975..0x5079a7 (16 insns) == sim.classify on 65,536 pairs; pact+treaty does NOT satisfy a want of treaty | `evidence/b36_relations.txt:58,61-68` | V MU3,7,13 |
| ACTION LAYER (4,0x691144)=(ENEMYTRUCE), (2,0x691150)=(ENEMYTREATY), (1,none) — the BYTES read through the PE table at image base 0x400000; 5 rivals differ, min 2,424 | `evidence/b36_relations.txt:69-78` | V MU8,9 |
| UNMODELED: the nouns of 0x800000 / 0x40 / 0x8000 / 0x10000 / 0x100000; which site fires each transition in a live game | - | lead |

## B37 (s339-chain1, BUILD 8/8, zero box; 14 mutants, review #408 hardened) - the TREATY LIFECYCLE: `0x40` arms a 50-tick cell; the countdown is its only expirer
| claim | evidence | conf |
|---|---|---|
| countdown = 10 insns 0x5552b6..0x5552d4 (`and al,0xbf`@0x5552d1) with ONE exit 0x5552d9, so a zero cell stores NOTHING; 4 arms of 0x32 (0x551d22 caller-mask whose `je 0x551d64` skips the arm; 0x552ce6 `or al,0x40`; 0x5553f3/0x5556eb `and 0xfffdfbff`+`or 0x840`); byte source pinned by size+sha256 | `evidence/b37_treaty.txt:14,:33` | V MU1-4 MU13 |
| parity 2048 pairs, 0 disagreements, expiry at tick 50; replay: re-arm t30, status t40, expires ONCE at t79 | `evidence/b37_treaty.txt:39,:49` | V MU5-7 MU12 |
| PEACE 0xffee7faf clears 0x40 -> NULL expiry (50/50); WAR 0xfaeef378 KEEPS it (0x78) -> real clear (0/49); 0 of 11 cell refs inside FUN_00551a20; corrects M375's list presentation only | `evidence/b37_treaty.txt:55` | V MU8 |
| 0x800000 TREATY ON: an exhaustive 256-mask sweep - 240/240 masks with a 0x17 bit clear it, the 16 without keep it; expiry cannot (`0xbf & 0x800000 = 0`) | `evidence/b37_treaty.txt:61` | V MU9 |
| six rivals differ (min 1 config); ACCEPTANCE `python3 -u -m sim.treaty` PASS 8/8 `5dd4119bd1882d1d`, twice identical | `evidence/b37_treaty.txt:76`, `evidence/b37_twice.txt:2-3` | V MU10-11 |
| UNMODELED: nouns of 0x800/0x20000/0x400; FUN_00552970's role; one upkeep pass == one turn | docstring | lead |

## B38 (s342, BUILD 9/9, zero box; 12 mutants) — the `#SOCIO` SE-effect matrix is EXECUTABLE: `sim/socio.py` builds the 4x4x11 grid off `data/alpha.json`, applies a faction's four settings, and runs the bit-24 agenda consumer. **`PASS B38: 9/9`** `e0bb2deb53ecb96c` (`evidence/b38_socio.txt:78`), re-run identical; harness 12/12 (`evidence/b38_mutate.txt:14`). `:N` = acceptance line.
| claim | ev | conf/mutant |
|---|---|---|
| grid = 4 categories x 4 choices x 11 columns, entry = signed `+`/`-` prefix length; dump geometry 0x350/0xd4=4, 0xb0/0x2c=4, 0x2c/4=11, row = 0x24 header + 0xb0 | `:17-18` `:39` | V MU2 MU10 |
| parity: Police State `[0,-2,2,0,0,2,0,0,0,0,0]`, Free Market `[2,0,0,0,0,-5,0,-3,0,0,0]` == M376's emulated-parser vectors (`evidence/m376_socio_grid.txt:42-43`); 4 empty cells at choice 0, 12 first-positive, PS -> 2 | `:42-44` | V MU3 MU4 MU10 |
| application: 4 settings -> one 11-vector, exclusive per category, linear over all 256 settings vs a dict reference; PS/Planned/Power/Thought Control = `[0,-4,1,0,4,4,2,0,2,-1,0]` | `:50` | V MU5 MU7 |
| consumer: bit-24 triple (category, choice, signature) — 12 add / 4 reject, empty cells -> -1; both readers load `+0x927b24`, `test eax`, `jl` | `:57-61` | V MU4 |
| NEGATIVE: `0x92babc` is NOT an input to `0x94e48c` — 0 matrix operands in the 36-insn M383 chain (store 0x5579ea) | `:65` | V MU6 MU11 |
| rivals FAIL: sign-only (-1 vs -5), mirrored columns, all-cells accumulate, row 3 dropped, last-positive | `:69-73` | V MU8 MU3 |
| OPEN: which live event selects a category (UI path); row 3 reachability (M376) | — | OPEN |

## M371 (s337-chain2, STATIC 18/18) — the war-initiation hosts' 0x8 IS COMMLINK: contact (0x8) and vendetta (0x10) are TWO bits; the setter makes contact an invariant of war. `:N` = a line (8..128) of `evidence/m371_war_contact.txt:8`.
| claim | evidence | conf |
|---|---|---|
| HOSTS/SETTER: 6/10 host setter calls carry bit 8 — FUN_00554350 0x80000008@0x554389 + 0x88000008@0x554426, FUN_00554d10 0x18@0x554e88, FUN_005551e0 0x88000008@0x55566e/0x555bb9, FUN_00507460 0x80000018@0x507653; `test bl,0x10`@0x551abf -> measured `or ebx,0x80000108`@0x551b11 stores war+contact both ways 0x551be6/0x551c09 | `:8-40` G1a,G2a,G2b | V MU1-2,5-8 |
| WAR ALONE: 16 callers name 0x10/0x8010/0x50 with NO bit 8 (both FUN_005076d0 exits) — contact is supplied by the setter, never requested | `:64-68` G3b | V MU9-12 |
| PEACE keeps bit 8 (only 0xffee7faf clears 0x10, of three masks x2 sites); CONTACT ALONE: 4 exact-0x8 writes (new game 0x5a7c0a, council 0x42999d, commit 0x4dae13, pod 0x56f5ad) | `:35-40,:69-76` G2c,G4a | V MU3-4,13-15 |
| READ AS PREDICATE: `(rel&0x40018)==8`@0x555491, `(rel&0x18)==8`@0x555502; FUN_00554d10 `test al,0x10`@0x554e6b before 0x18 | `:74-80` G4b,G4c | V MU16-18 |
| NOUNS id 8 = labels.txt:886 "Commlink", 0x10 = :657 "Vendetta"; RIVAL '8=war companion' DEAD on 3 predictions; pending masks measured (3x0x88000008, 1x0x80000008, no 0x10) | `:88-123` G5a,R1-R2 | V MU19-20,26-27 |
| ACCEPT `PASS M371: 18/18 digest 4e82206112fe63ad` (`evidence/m371_war_contact.txt:128`), twice byte-identical (`evidence/m371_twice.txt:4`); harness 27/27 (`evidence/m371_mutate.txt:35`); OPEN: 0x88000008 bits 27/31 (INF), 24 carried sites, 0x100 | as cited | V |

## M374 (s338-c2, STATIC 23/23). ACCEPT `scripts/m374_semaphore_bits.py` -> **`PASS M374: 23/23`** `705bd8cd7ed3f705` (`evidence/m374_semaphore_bits.txt:76`); harness **20/20, cov G1-G5** (`evidence/m374_mutate.txt:23`).
| 0x92bf0c bits 23/24 <- 0x985ae8 <- `test eax,0x10000/0x20000`@0x4dc88b/9e -> `or ecx,0x800000/0x1000000`@0x4dc892/a5; mask 0x1800000; eax=ds:0x99aa38 | `:9-13,44` | V MU1 MU2 MU3 MU11 MU12 |
| RULES word = 18 bits: 0x985ac4 bits 0..15 (one ecx load @0x4dc5f6) + stage 16/17; clear 0xfe7fffff@0x4dc604; INI Semaphore=00000000 | `:15-21,47` | V MU4 MU5 MU13 MU14 |
| #RULES 18 items = 18 bits (#AIEDITOR 11/11, contiguous 0..10); tail items = "Randomize faction leader personalities"/"...social agendas" | `:22-27` | V MU6 MU15 ALGO1 |
| bit23: 0x59ef11 five rand fields + 0x5a1446 pairing arm; bit24: 0x5a1150 12-slot assignment (stride 0x59c, 8 factions) | `:29-41` | V MU7-MU10 MU16 MU17 |
| script keys are PE strings RULES/AIEDITOR/AIEDITOR2/SCENRULES; FUN_004dc5f0 pushes RULES @0x4dc6fb | `:43-49` | V MU18 |
| OPEN: the 12 slots' identity (SE-choice/agenda grid, INF); bit position 23/24 cause | - | INF |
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

## M378 (s340-c1) — 0x800 = TREATY IN FORCE, 0x20000 = an OUTSTANDING request; FUN_00552970 is NOT a 0x800 setter. ACCEPT `scripts/m378_bit_nouns.py` **`PASS 45/45`** `b841021cb7b0f4b8` (`evidence/m378_bit_nouns.txt:115`; x2 in SESSION_NOTES), 17 mutants (`evidence/m378_mutate.txt:19`). `:N` = evidence line.
| claim | ev | conf/mutant |
|---|---|---|
| sign arm (`and 0xfffdfbff`+`or 0x840`) sets {0x800,0x40}, clears {0x20000,0x400}, arms 0x94d4c8=0x32 | `:15-25` | V MU1,2,12,14 |
| arm B `or eax,0x20000`@0x555405 on the SAME load; only entry `jge` on [pair+0x94d820]>=0 | `:27-50` | V MU4,5,16 |
| PACT `test al,0x1`@0x555371 -> `and 0x20c00` clears all three | `:37-44` | V MU6,7,15 |
| 0x20000: 0 readers; 0x800 only in the 0xc00 cluster + 0x810; 0x400 + `test ah,0x4`@0x5552ff | `:52-97` | V MU8,11,13 |
| FUN_00552970: 0x552ce6 sets 0x40, 0x552cca clears 0x20; both `and 0xfffff3ff` hit SIBLING +0x94d468 | `:67-82` | V MU9,10 |
| nouns: 0x800 V, 0x20000/0x400 INFERRED | `:15-50` | INF |
## M379 (s340-c2, 31/31) — +0x594 has 2 readers (AI SE scorers); 0x92a7fc is a POINTER — M376 OPEN RETRACTED.
ACCEPT `scripts/m379_field594.py` -> **`PASS M379: 31/31`** `256603d5fb70d2ad` (`evidence/m379_field594.txt:85`, x2 cmp-identical).
| READERS: 2 loads `[k*0x59c+0x927b24]` — 0x5a1eac (>0 adds `[0x94e488+k*0x82f*4]`, <0 rejects) / 0x54696c (`[0x94d67c+..]`, neg -> msg 0x546983) | `:63-70` | V MU7 MU8 MU11 MU12 |
| NO static +0x594 store (RMW-inclusive classifier); 0x4ffff2 `[reg+0x594]` = malloc'd dword array (ds:0x997b20) | `:60-62` | V MU15 MU22 |
| LOOP: CFG interpreter over 0x5a1160..0x5a121c => 7 bodies, 6 back-edges, stores 0x9280b0..0x92a268 | `:72-74` | V MU1-MU6 MU19 MU21 |
| RETRACTION: 0x92a7fc = terminal POINTER (seed+7*0x59c), never an immediate or store | `:75-76` | V MU18 MU2 MU3 |
| EXTENT: 8 rec = 0x2ce0 B (save x2; walks end 0x92a270 = scalar global; no rec-8 operand) => no 9th slot | `:80-83` | V MU13 MU14 MU16 MU20 |
| OPEN: copied-record readers / split displacements not excluded | `:22-23` | OPEN |
## M382 (s341-c2, 35/35) — the 0xc00 cluster = **15** readers (every mask meets 0xc00); 0x5468c7 is NOT one; 0x5552ff is the only 0x400-only reader. ACCEPT `scripts/m382_treaty_readers.py` -> **`PASS M382: 35/35`** `90cb89f84ce7feeb` (`evidence/m382_treaty_readers.txt:131`), 24 mutants (`evidence/m382_mutate.txt:29`). `:N` = evidence line.
| claim | ev | conf/mutant |
|---|---|---|
| POPULATION 15 = 5 inline pair-tests (0x4ec9c3 0x523a7c 0x563165 0x56a8a2 0x5859ae) + 8 register + 2 that ask 0x800 alone (0x558cbd/0x56c153, 0x810) | `:9` `:22` | V MU1 MU4 MU6 MU10 MU17 |
| paired inline masks: 0xc30 / 0x40c30 / 0xc30 / 0xc10 / 0xc11 — all five ⊇ {0x400,0x800}; extras {0x30,0x40030,0x10,0x11} per-caller | `:51` | V MU2 MU3 MU5 |
| RETRACTION: 0x5468c7 asks bits **2|16** (`test al,0x4`, `test eax,0x10000` -> at-war flag); the cluster reader in FUN_00546800 is 0x546cde (`ah,0x8`) | `:35` | V MU8 |
| register readers: 144 loads scanned (bounded 8-insn, stops on a write to the base) -> 8 (0x503727 0x546cde 0x5552ff 0x5567bb 0x558b9d 0x559d04 0x560b77 0x56b652) | `:22` | V MU7 MU9 MU11 MU13 |
| 0x5552ff = lone 0x400-only -> gates M378's proposal roll; 0x560b77 = lone 0xc00-only | `:22` `:46` | V MU7 MU9 MU22 |
| the ask: `(pair & mask) != 0` = an accord standing -> veto hostile action (0x4ec9c3 -> 0x4ed94e; 0x5859ae -> 0x587078) or cooperative selector (0x563165, 0x56a8a2, 0x523a7c) | `:75` | V MU16 MU23 MU11 / INF for the action nouns |
| hosts: the 15 span 8 functions (5 for the named 6); AI hub FUN_0055f650 holds 5 of 15; 2095-fold proved at all 5 inline sites (seed mov + register used as the index) | `:107` `:100` | V MU12 MU14 MU15 MU19 |
| 9 dynamic-mask sites CLOSED by M385: no site can ask 0x800 or the 0xc00 pair; 0x400 IS asked at 0x4dacf7/0x4dad22 (so 0x5552ff is not alone) | `:9` | V M385 |
| OPEN: register-through-copy / stack-copy readers and uses beyond the 8-insn window (M385 walked only the 9 sites) | `:9` | OPEN |
## M385 (s342-c3) - nine dyn-mask 0xc00 sites: 7 PROVEN + 2 DEAD-INF; no 0x800, no 0xc00 pair; 0x400 ALONE at two (M382 sole-0x400 RETRACTED). `scripts/m385_mask_walk.py` -> **`PASS M385: 44/44`** `0103209f070e60f7` (`evidence/m385_mask_walk.txt:140`).
| claim | ev | conf/mutant |
|---|---|---|
| 4 CONST, 4 STACKARG (`[ebp+8]`, literal push), 1 ORIMM; defs dominate | `:17-26` `:35` `:37-52` | V MU1-4 MU21-22 MA1 MA6 |
| 4 literal sites in FUN_004dadd0 (entry law; index.csv 9/9) | `:22-25` `:112-120` | V MU2 MA4 MA5 |
| FUN_004dabb0: 0 call insns, 0 dword refs -> DEAD-INF | `:41-43` | V MU5 / INF |
| FUN_004dacc0: 4 callers push {0x20,0x2000000,0x400,0x40000} -> 0x400 ALONE at 0x4dacf7/0x4dad22 | `:45-48` `:99` | V MU6-10 MU24 |
| RETRACTION: 0x5552ff not the sole 0x400 reader (3 total, pop 15->17) | `:124-131` | V MU24-25 |
| 0x574a66 masks {0x20,0x30} | `:59-82` | V MU11 MU12 MA2 |
| 0x800 / 0xc00 pair at no PROVEN site | `:96-98` | V MU18 MA3 |
| OPEN: FUN_004dabb0 entry; 0x551cf0 arg noun -> ANSWERED by M390 (`## M390`) | - | CLOSED |
## M390 (s343-c3) - 0x4dabb0 DEAD-INF, every PE32 dispatch form; 0x551cf0 arg4 = SET/CLEAR. `scripts/m390_entry_noun.py` -> **`PASS M390: 47/47`** `bafd75107d142bc4` (`evidence/m390_entry_noun.txt:188`), 16/16 mutants (`evidence/m390_mutate.txt:36`). `:N` = that file.
| claim | ev | conf/mutant |
|---|---|---|
| 0 `call`/`jmp`/VA-imm; predecessor `ret 4`; of 4288 indirect sites, 0 family address | `:65-113` | V MU1 MU2 MU3 MU5 MU16 |
| 0 stored VA in 3,067,904 B; CTRL 0x4dab90 once at .rdata 0x677ff8 (187 run) | `:89-99` | V MU3 MU4 MU12 |
| CENSUS LAW: ImageBase 0x400000, DllCharacteristics 0x0, reloc dir (0,0) | `:5-10` | V MU6 |
| not a fold: 6/48 match 0x4dac30; fields 0x94d448 / 0x94d468 | `:132-134` | V MU7 MU15 |
| 0x551cf0: flag!=0 = OR + 0x40 -> 0x94d4c8=0x32; ==0 = NOT+AND; 1 row a*0x82f+b | `:141-155` | V MU8 MU10 |
| callers 36 = 26 one / 6 zero / 4 reg; 28/36 `add esp,0x10`; M385 gate 0x4dad05=1, 0x4dad30=0 | `:158-180` | V MU9 MU11 MU13 |
| OPEN: arithmetic address (split imms) | - | OPEN |
## M386 (s342-c4, 55/55) — +0x94d820 = X of a per-faction PAIR (+0x94d824 = Y) at +0x3d8 — not a deadline/counter; M378's guard reads the PARTNER row. ACCEPT `scripts/m386_marker_pair.py` `401580f3c8ad292e` (`evidence/m386_marker_pair.txt:143`), 15 mutants (`evidence/m386_mutate.txt:19`). `:N` = same file.
| claim | ev | conf |
|---|---|---|
| PAIR: 6 paired writers (5 -1 both, 1 copies a UNIT x,y) + lone X=-1 0x55fce0 | `:35-51` | V MU1 MU2 MU10 MU11 MU15 |
| MAP COORDS: (Y*0x692184+X>>1)*44+3 tile 0x92ae14; FUN_004e34f0 bounds x/y vs 0x92a378/7c | `:69-75` | V MU3 MU9 |
| 0x20000 arm's only entry `jge 0x5553ac` tests [ebx+0x94d820], ebx=0x20bc*esi = PARTNER row | `:98` | V MU4 MU8 |
| NOT deadline/counter: 0 RMW, 0 0x985afc compares, 0 absolute forms | `:108-120` | V MU5 MU6 MU12 MU14 |
| 0x20000: 0 readers on the RELATIONS dword (control: 373 tests); clear `and 0xfffdfbff`; gate = partner marker | `:125-127` | V MU7 MU13 |
| marker noun INF = "unit-of-interest" tile; PARTNER gate why = OPEN | `:51` | INF/lead |
| OPEN: 9 dynamic-mask inline sites (`test [mem],reg`) unread; register-through-copy / stack-copy readers and uses beyond the 8-insn window unwalked | `:9` | OPEN |

## M384 (s342-c2, 33/33) -- WHO SETS 0x400: 2 hardcoded ORs + the pair-mask API; never at the field displacement. `scripts/m384_bit400_writer.py` -> **`PASS M384: 39/39`** `2c2e226fe292f0f6` (`evidence/m384_bit400_writer.txt:280`), 23 mutants (`evidence/m384_mutate.txt:26`). `:N` = evidence line.

| claim | ev | conf/mutant |
|---|---|---|
| 42 pair writes = 27 direct whole-dword movs at `[..+0x94d448]` + 15 through `lea [idx*4+0x94d448]`; ZERO and/or/xor at the displacement | `:10` `:16` | V MU8 MU10 MU19 |
| hardcoded setters: 0x5534ae `or ch,0x4` (FUN_00553350), 0x555a6b `or ah,0x4` -> 0x555a6e (FUN_005551e0), both onto a reloaded pair | `:80` `:224` | V MU1 MU2 MU3 MU9 |
| 0x555a6e gate: `test ah,0xc` jne out, `test al,0x20` -> 0x800 arm, else 0x400 | `:235` | V MU12 MU13 |
| API: FUN_00551a20(0x551be8 0x551c0d) + FUN_00551cf0(0x551d22) OR arg2; arg3=1 set / 0 clear | `:81` `:88` | V MU7 |
| 106 callers, 95 masks resolve: 5 set 0x400 (0x41b2d2 0x4cd6f6 0x5470d6 0x59aef0; 0x594cf7 0x420), 2 clear (0x4db11b 0xc20, 0x519bb5 0xc00) | `:199` `:210` | V MU4 MU5 MU6 MU15 |
| FUN_00551a20: one arm ANDs `0xfaeef378` (~0x05110c87 carries bit 10 -> wipes 0x400), then ORs `mask\|0x80000108` | `:87` | V MU20 |
| OPEN: 7 runtime mask args (0x4dadxx, `[ebx+0x18]`), 4 passthrough; FUN_004dacc0 is a caller-mask SET/CLEAR gate whose 0x400 caller is M385 `:55` (8th setter, behind the arg) | `:215` | OPEN |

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

## M391 (s343-c4, STATIC 53/53) — `and 0xfaeef378` is not a blanket and not the 0xc00 clear: 3 gated masks x 2 rows, and the explicit clears use the other API half. `scripts/m391_blanket_clear.py` -> **`PASS M391: 53/53`** `76148839fd85b66e` (`evidence/m391_blanket_clear.txt:139`, `cmp`-identical `evidence/m391_twice.txt:139`), 14 mutants MU1-MU14 (`evidence/m391_mutate.txt:20`). `:N` = acceptance line.

| claim | ev | conf/mutant |
|---|---|---|
| FUN_00551a20 holds 6 pair-dword ANDs = 3 masks x 2 rows (owner/partner); the +0x94d468 sibling's 2 ANDs are in FUN_00551c40, not here | `:12-28` | V MU1 MU12 |
| arms gated on the MASK ARG: 0x7 -> 0xffee7faf (clears 4,6,15,16,20), 0x10 -> 0xfaeef378 (clears 0,1,2,7,10,11,16,20,24,26), 0x17 -> 0xff7fffff (bit23) | `:29-40` | V MU8 MU11 |
| 0xc00 clear population on the pair = **5 instructions / 2 functions**: 0x551b17 0x551b42 (0xfaeef378) + 0x55538c (0xfffdf3ff, both bits) + 0x5553e7 0x5556e1 (0xfffdfbff, bit10 only) in FUN_005551e0; bit11 = 3 | `:41-58` | V MU2 MU9 MU10 |
| explicit 0xc00 clears are **not** the blanket: both are `FUN_00551cf0(...,set=0)` calls — 0x4db11b mask 0xc20, 0x519bb5 mask 0xc00 — a `not`+`and reg,reg` (zero immediates) | `:59-73` | V MU5 |
| 0 of 65 resolved masks to FUN_00551a20 carry 0xc00, so all 24 WAR-arm callers drop 0xc00; the 5 setters pass 0xc00 through FUN_00551cf0 | `:59-73` | V MU5 |
| survival (masks read off the stream, G5.0): all-arms net `0xfa6e7328`; a TRUCE write preserves 0xc00 (`0xff6e7faf`); vectors (0x80000f18,0x10)->0x80000318, (,0x4)->0x80000f0c, (,0x11)->0x80000319; final `or edx,ebx` restores every mask bit and 0x80000108 survives its own AND | `:74-119` | V MU3 MU6 MU7 |
| OPEN: 3 opaque set=0 masks to FUN_00551cf0 -- 0x4dad30 is FUN_004dacc0's clear leg and CAN carry 0x400 (M389: masks {0x20,0x2000000,0x400,0x40000}), so bit10 has a 6th, dynamic clear; 0x4db02d/0x4db08d unresolved; 0x800 reachable nowhere; nouns stay INF | `:64` | OPEN |
## M392 (s343-c5 10/10) — UNINIT leg LIVE: 1/65 pass the zero guard. **`PASS M392: 10/10`** `3b27a4bd7c31181b` (`evidence/m392_caller_census.txt:146`; 22/22 `m392_mutate.txt:26`). `:N` = its lines.

| claim | ev | conf |
|---|---|---|
| 65 direct calls (22 fns + unindexed 0x5844b6); msg = movsx WORD [ebp+8], guard [ebp+0x1c] 15R/0W | `:2-21` | V MU0 MU0b MU1 MU9 MU14 MU15 |
| 64 push guard=1, ONE (0x52d873) pushes 0; 65/65 straight-line decode | `:86-99` | V MU2 MU3 MU1b MU16 MU5 |
| 49 literal ids; 0x16 once (0x58459d; live wrapper 0x584580, caller 0x5355eb), pushes 1; 1 expression id | `:101-108` | V MU4 MU4b MU12 |
| joint 0 close/1 open: ebx single def 0x52bd33 <- [ebp+8], CFG back-reach; entries only on record word 0x1101/0x4101, 18-instr block, 0 +0x10 tests | `:114-126` | V MU6 MU7 MU8 MU10 MU13 MU17 MU18 |
| verdict 64 PRESERVE + 0 closed + 1 LIVE-UNINIT + 0 arithmetic-dead | `:136` | V MU5 |
| OPEN: the record's +0x10 writer (does a 0x1101/0x4101 record carry 0x16?) | `:142` | OPEN |



Older sessions: `docs/sessions/sessions-349-350.md` (7 sessions: Session 349-b43 — B69: combat law against a recorded live fight, Session 349-b42 — B66: human-slot units_ours parity in BOTH modes, Session 350 — round 5 prep: beyond the 30-turn golden, Session 350-b46 — B74: UI click dispatch over B68 pane geometry, Session 350-b41 — B73: scripted end-to-end play CLI, Session 350-b42 — B72: orders batch 2, Session 350-p0 — B71: second golden runs). The split is by FILE POSITION, not by number — a moved id can be numerically newer than the first kept one, so grep the archive for an id before deciding it is still hot. The hot file starts at Session 350-b43 — B70: P29 BLOCKED.

## Session 350-b43 — B70: P29 BLOCKED (50-turn recording does not reproduce the m289 prefix)

- **PICK**: P29/B70 READY on origin/main 5aa9c49; branch `milestone/b70`; spine §B70 authored first. Box n100 (only lane b43).
- **RECORD**: `SMAC_SAVE=Z:\home\n100\reverse\smac\programs\saves\m54b_clean.SAV python3 scripts/m54a_load.py --relaunch` -> HUD live; `python3 scripts/smac_play.py --turns 50 --timeout 300 --no-escape 4000 --tag b70 --no-orders --no-verify --verbose` -> 50 rows 2150->2200, trace committed `evidence/trace_b70_50t.jsonl` (31,354 B, sha16 `7e9a0c60b2b30c43`, seed 1610377107, start 2150/18/pl3/1/6). Box cleaned: driver exited, gdb none.
- **FINDING**: the fresh 50-turn run does NOT carry the m289 30-turn prefix: 10/30 full rows equal; first mismatch 6th turn (year 2156, trace turn 5): b70 `n_bases` 19 vs m289 18; `units_ours` first mismatch 10th turn (year 2160): b70 7 vs m289 6; year/bases_ours 30/30 (`evidence/b70_blocked.txt:5-6`). A second fresh launch from the same save with the same command (8 turns, `evidence/trace_b70_retry_8t.jsonl`, sha16 `c9fb2a5304c06642`) matches m289 rows through the 6th turn, first mismatches m289 at the 7th turn (year 2157, trace turn 6): retry n_bases 18 vs m289 19; vs the b70 run it first mismatches at the 6th turn (year 2156, trace turn 5): retry 18 vs b70 19 -> the original is run-to-run non-deterministic; no fresh run can guarantee the m289 prefix (`:7-8`).
- **IMPACT**: `sim.play.play` vs the fresh 50-turn trace scores **5** in both modes (div turn 6 = 6th turn, year 2156, n_bases sim 18 vs golden 19) while still 30/30 vs m289 (`:9-10`); adopting it as the 50-turn golden would drop the maxed scoreboard 30->5.
- **ACCEPT**: `python3 -u scripts/b70_probe.py` -> `PASS B70-PROBE: 4/4 gates  digest d495ef0d17ab2fa8` (`evidence/b70_blocked.txt:11`), twice (`evidence/b70_probe_twice.txt:1-2`); `python3 -u scripts/b70_mutate.py` -> `RUN PASS 7 mutants, NO-OP MU7` (`evidence/b70_mutate.txt:9`). Slice accept `sim.golden50` NOT written (prefix gate cannot pass).
- **BLOCKED**: P29 set `BLOCKED`, blocked_on: original non-deterministic — should the 50-turn golden be a fresh independent run (re-scoring the 30/30 scoreboard, measured 5), or must the horizon be extended from an m289 turn-30 state?
- **PITFALL**: `ssh host 'cat file' > local` captured only the file when the remote command had extra prints; re-copy cleanly.
- **REVIEW #472** 6 findings: fixed spine conformance (BLOCKED outcome, seeds 1610377107/310993344/137844099, no sim.golden50); sav pin gated + MU8; tautological digest2 removed; 0-based trace-turn vs 1-based k and both operands named everywhere; NAMED rows point at literal lines; retry introduces a third trajectory.
- **NEXT**: answer P29 blocked_on (ANALYSE fire).

## Session 351 — round 6 prep: the non-determinism pivot (queue P35-P39; P29 analysis head)

- s350 outcome: 5 DONE + P29 BLOCKED. B71 sim.goldens (b69d138026a14a02, evidence/b71_goldens.txt:37): m294adv 37t score 5 (div turn 6
  n_bases 19 vs 18), m292 26t score 0 (turn 1: sim 20 vs 21), m294 24t score 0 (turn 1: sim 23 vs 26; start
  deltas nb -3 uo +1). B72 orders2 (e3c5f704d867e175, b72_orders2.txt:51), B73 playcli (73128ed88c67f8ad, b73_playcli.txt:22), B74 uiinput
  (#467, b74_uiinput.txt:13), B75 checkpoint (953df090e2ab3b41, b75_checkpoint.txt:22). B70 BLOCKED probe (#472): a fresh 50-turn recording of the
  original from m54b_clean matches the m289 prefix only 10/30 rows (first mismatch trace turn 5 = 6th turn: 19 vs 18); a
  retry matches m289 through the 6th turn and diverges at the 7th (trace turn 6: retry 18 vs m289 19) -> the original is run-to-run non-deterministic.
- s351 prep: P29 rung -> B81 (B70 was the blocked probe); added P35/B76 combat depth, P36/B77 orders3,
  P37/B78 sim.session, P38/B79 sim.goldenband, P39/B80 savemid; NEXT_PROMPT bullet replaced.
  test_track_mode real-queue expectation now DERIVES from the shipped queue (head slice + state -> mode)
  instead of pinning last_build/next_rung numbers (which broke after every merge).

## Session 351-b44 — B79: distributional parity harness (`sim/goldenband.py`)

- **PICK**: P38/B79 READY on origin/main 3b351d7; branch `milestone/b79`; spine §B79 first; no box/proc/gdb.
- **ACCEPT**: `python3 -u -m sim.goldenband` -> `PASS B79: 7/7 gates  digest 858fc50b0870dd2b` (`evidence/b79_goldenband.txt:96`), x2; `python3 -u scripts/b79_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU9` (`evidence/b79_mutate.txt:10`): MU1 G0; MU2 G1+G5+G6; MU3 G2+G5+G6; MU4 G3+G5+G6; MU5 G4; MU6 G5+G6; MU7 G6; MU8 G5+G6; MU9 NO-OP.
- **MODEL**: `sim/goldenband.py` `band_of` per turn x field [min,max,n] over same-start 2150 runs aligned by trace turn: m289 30t + b70 50t + retry 8t -> n=3 t0-7, 2 t8-29, 1 t30-49; two-b70 band separately; unbanded m294adv/m292/m294 listed separate; determinism = min==max on n>=2; `sim_scoring` exact via `sim.play.score` vs each run and in-band per cell; synthetic probes.
- **NUMBERS**: 6 trace sha16+headers; band 50t/200 cells sum n 352, two-launch n=2 t0-7 (32 cells, sha 8a2076ec277570fb) n=1 t8-49 (168); det year 30/0, bases_ours 30/0; varying n_bases 12/18, units_ours 17/13; sim new 953df090e2ab3b41 / sav cacf0e33cf43875d: exact m289 30/None, b70 5 (t6 nb 18/19), retry 6 (t7 nb 19/18); in-band 30/50t 160/200c, 40 out (nb 20, uo 20; first t31 nb 23 vs [24,24], last t50 uo 9 vs [5,5]); two-launch 8/8t 32/32c vs exact 5/6; probes above-max t6 nb 20 rejected, below-min t10 uo 5 rejected, boundaries ok, one-cell-out 30->29; blob 12,117 B digest 858fc50b0870dd2b pinned, band text sha a9e838858eb79c07, two-launch text sha 9a51fa8f991cea9d, x2.
- **ROTATION**: B53 849->815 B stub (sha1 e294c567…) + M297 2019->969 B stub (sha1 2d6c4dee…) verbatim to `docs/named-archive-b79-rows.md` via `scripts/b79_named_rotate.py` (`--verify` PASS `evidence/b79_named_rotate.txt:3`); NAMED 248,993 B, B79 block 900 B.
- **UNMODELED**: recorded band only, no RNG model; t30-49 n=1 b70 only; different-start listed never banded.
- **NEXT**: P38 DONE; next READY slice on origin/main.

## Session 351-p0 — B76: combat depth over the B52 unmodeled surface

- **PICK**: P35/B76 READY on origin/main; branch `milestone/b76`; spine §B76 authored first.
- **ACCEPT**: `python3 -u -m sim.combat2` -> `PASS B76: 9/9 gates  digest e7b2e22816a2750a` (`evidence/b76_combat2.txt:23`), two passes; `python3 -u scripts/b76_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU9` (`evidence/b76_mutate.txt:11`).
- **MODEL**: `sim/combat.py` new B76 arms (chassis slot default None; `weapon_base_ex`/`armor_base_ex` FUN_005ac310/5ac440 with probe-vs-probe 16/16 + missile-chassis x3/2 when weapon strength<99, psi no-opponent DAT_0092a2dc/2e8 = 3/2; `se_spread`/`effective_morale` FUN_005ac0a0 + #SOCIO MORALE rating 2/3 +1 clamp 1..6; `retreat_allowed` COMBATRETREATED netplay-human-only). `sim/combat2.py`: `Stack`, `pick_defender` FUN_00500b90 scoring, `resolve_stack`, `bombard_n`/`bombard` FUN_00502cd0 param_5==1 branch (RULES 3/2, den clamp 2D 1..9999999 + n 1..999 original guards, floor maxHP//2, air skip unless ability 0x20, attacker no damage).
- **GATES** (`evidence/b76_combat2.txt`): G0 alpha rows + parsed-body anchors + B69 sha16 (`:4`); G1 missile W12 144 vs 96, no-opp 18/12, PB 792, probe 16/16, direction checks 0/8/8/8, psi no-opp 3/2 (`:6`); G2 se_spread map / socio ratings / clamp / psi (`:8`); G3 stack list order/size + reversed-stack tie pick + probe->0x0b + dead removed (`:10`); G4 bombard n 2/7/999, floor 5/0/5, air 0x20 (`:12`); G5 retreat guard (`:14`); G6 B69 parity 47/47 A 8/47 D 17/47, 0 missile/probe fights (`:16`); G7 determinism (`:18`); G8 live re-measure B52 `2269ba678d88a622` 6/6 + B69 `5867277359c94474` 5/5 (`:20`).
- **REVIEW #475 fixes**: bomb/SE/stack/psi anchors moved to parsed `_fn_body` forms incl. den/n clamps; G0 prints PLANS[11]/RULES[2]; G8 recomputes B52/B69 digests live (MU8); G3 real reversed-order pick, no `True` literal; G1 armor-probe direction cases; psi armor no-opponent corrected to 2 (DAT_0092a2e8); second rotation script self-contained; DIGEST label `SECOND PASS DIGEST` (two in-process passes, no cross-run pin; the review's `B76_PREV` constant does not exist in the module).
- **NAMED**: rotated B37 (1447 B, sha1 5a3ca8921f24935da004e97b54b64c8c446ad8a0) via `scripts/b76_named_rotate.py` and M391 (1975 B, sha1 e1275f249ee8305093dc197c04c640d3a88642d9) via `scripts/b76_named_rotate2.py`, both VERBATIM `--verify` PASS (0 lost/invented tokens, `evidence/b76_named_rotate.txt:2`, `evidence/b76_named_rotate2.txt:2`); NAMED 249,932 B.
- **UNMODELED**: modifier trigger rows, dialog/overrun flow, facility/ability morale terms, stack cleanup, PRNG, messages.
- **NEXT**: P35 DONE; next READY slice on origin/main.

## Session 351-b41 — B80: mid-run SAV save/reload roundtrip

- **PICK**: P39/B80 READY on origin/main; branch `milestone/b80`; spine §B80 first.
- **ACCEPT**: `python3 -u -m sim.savemid` -> `PASS B80: 8/8 gates  digest 33e0d9c0c51a0d90` (`evidence/b80_savemid.txt:26`), x2; `python3 -u scripts/b80_mutate.py` -> `RUN PASS 12 mutants, NO-OP MU12` (`evidence/b80_mutate.txt:14`).
- **MODEL**: `sim/savemidcore.py` `compose_mid` = savewriter.build_image over live World (header, 6 block-A dwords, 18 lifted + 4 grown bases, 116 unit records via additive `unit_records=`); `read_mid` = sim.save; `reload_from_mid` = World + Engine from header + `techs = tech - tech0` + HumanSlot via humanparity.save_state; `continue_from_mid` via checkpoint capture_run + ai.simulate resume. `sim/savemid.py` G0-G7.
- **NUMBERS**: boundary N=20: y2170 cur3 tf0 nb22 nu116 uo3 ev140 econ160 slot homed3/unhomed0; mid 54620cfe5c38e7a0; G2/G3 0 mismatch; G4 reload-continue body 33e0d9c0c51a0d90 == uninterrupted both modes; G5 noop same digest, year+1 3ef9bc277805a080, energy+1 8e0b9300727614bc, AI base+100 0399e1b9c1a2783b, human base+100 647bd9737c9684e4; G6 mid sha x2 + body x2; G7 Tier A SCORE 30 both modes div None nb/uo 30/30.
- **NAMED**: rotated settled full `## B71` (->`docs/named-archive-b80-b71-rows.md`, `evidence/b80_named_rotate.txt:2`); merge origin (B76+B79): rotated `## B13` (1463->385 B, `docs/named-archive-b80-b13-rows.md`, `evidence/b80_named_rotate2.txt:2`); B80 block ~900 B; NAMED 249,445 B.
- **REVIEW #476** 10 findings fixed: measured PASS digest; G0/G7 mutant row; G2 direct home + pass-through nonzero pins + 64/52/size; G3 non-vacuous; G5 dynamic human base; rotate bullets; mutate src sha pins; OPEN line; MU1 on G0 row.
- **UNMODELED**: container carries loop-read fields only; expansion stream re-installed; trace history re-attached; techs = tech index delta; unit ids renumbered; cursor 0; human c0/e0/f0/box/cc lifted; no RNG.
- **NEXT**: P39 DONE; next fire picks the next READY slice on origin/main.

## Session 351-b42 — B77: orders batch 3 — road-to/tube-to execution + crawler branch-A magnitude/per-visit fold

- **PICK**: P36/B77 READY (`3b351d7`); branch `milestone/b77`; spine §B77 first.
- **ACCEPT**: `python3 -u -m sim.orders3` -> `PASS B77: 6/6 gates  digest 603e23280967a1e3` (`evidence/b77_orders3.txt:40`); `python3 -u scripts/b77_mutate.py` -> `RUN PASS 20 mutants, NO-OP MU20` (`evidence/b77_mutate.txt:21`).
- **MODEL** `sim/orders3.py`: (1) road-to/tube-to (alpha `#ORDERS` 7/8; 0x1b/0x1c): issuer `FUN_004d8920` gates class 9 / land / tech 18 Magnets for 0x1c; executor `FUN_004ce710`: sea/nobase clears; base tile -> ROADTODONE/TUBETODONE; no road -> B47 Road ladder (`#TERRAIN` row 5, thr 4); road+no tube+Magnets -> Mag Tube step (row 6, mode 5->6, thr 8); else 8-dir ring step. (2) crawler branch A (`FUN_004e8d60`): plan-10, owner==base owner, `+46`==cur, order 3, yield-OK -> scratch[unit+38] += B47 yield (slot 3 -> 0); branch B `+46!=cur` on base tile -> +1. Folding: `4e78e0` rebuilds then `4e92c0`/`4e93f0`/`4eaa10` add c6c/c70/c74; two passes rebuild before each add -> +1 ONCE PER VISIT (m53n base70 11->12: `evidence/m53n_watch.log:952,976`).
- **GATES**: G0 alpha + 24 shard anchors + m53m/n counts + computed sha16 (`:5`); G1 road-to ladder + gates + fungus (`:9`); G2 tube-to incl. silent refusal + roadless chain (`:12`); G3 branch-A 7-tile d1b9719fe45ad4eb + negatives + branch B (`:15`); G4 fold 11,7,4->12,7,4 x2, per-pass 13 rejected, two-crawler 13 (`:18`); G5 17-row batch d4e51cc09cb27291 x2, rival differs (`:37`).
- **ROTATION**: `## M274` 2199 B VERBATIM -> `docs/named-archive-b77-m274-rows.md` (sha1 d3e898d77ea34f44fc50b20c0f537752b7ab84b1, `evidence/b77_named_rotate.txt:2`).
- **UNMODELED/OPEN**: fungus tech ids 0x92a2bc/0x693a28; FUN_0058b1b0 pathfinder = greedy ring step; chooser pane + DAT_0091b5b4 gate; non-live executor branches; crawler helper FUN_005831a0 (special=0); 4e78e0 vector as rebuilt baseline; two-pass gate caller-supplied.
- **NEXT**: P36 DONE; next READY origin/main.

## Session 351-b46 — B78: click-to-order session (sim.session)

- **PICK**: P37/B78 READY on origin/main; branch `milestone/b78`; spine §B78 authored first.
- **ACCEPT**: `python3 -u -m sim.session` -> `PASS B78: 7/7 gates  digest 1638da348cc1b66e` (`evidence/b78_session.txt:15`), x2 identical; `python3 -u scripts/b78_mutate.py` -> `RUN PASS 7 mutants, NO-OP MU8` (`evidence/b78_mutate.txt:9`): MU1 G0, MU2 G1, MU3 G2, MU4 G3, MU5 G4, MU6 G5, MU7 G6.
- **REVIEW #478 fixes**: spine item 2/Formers -> item 3/Scout Patrol (3 places) + parity oracle row 3; G1 now gates `setup_hud == {turn 1, year 2101, energy 11}`; setup `ok` checks the resolved target pane (tautology removed); G6 duplicate-build seeded from the main run's queue state ([2,0..]->[3,2,0..]). Digest 5d93b931832d5657 -> 1638da348cc1b66e.
- **MODEL** `sim/session.py`: fresh `sim.uiflow.UI`, setup = B68 17-step plan through `sim.uiinput.resolve` -> INGAME_HUD (faction 2 UNIV, hud turn 1 year 2101). 3-turn script (17 clicks, transcript `evidence/b78_session_transcript.txt:1-48`): t1 chip `CMD:BUILD:3`, LABS/cancel, TURN COMPLETE/ok/ok; t2 chip `CMD:MOVE:0:34,42`, ENERGY/cancel, ...; t3 COMM/cancel, .... Only `CMD:` action codes dispatch to plan entries (15 nav codes -> none). Order-chip strip = declared fixture, 3 rects, sha 954b15786480d578.
- **APPLY** `sim.playcli.play_state(plan, turns=3, human_hook=SessionOrders)` (playcli gained optional `human_hook=None`; B73 accept re-run PASS 6/6 `73128ed88c67f8ad`): plan sha 18a49a5e899638a0; build = B11 law `row_click(0); insert(3); clear_cursor()` on University Base: pending 0->1, head 2->3, slots [2,0..]->[3,2,0..]; move = B67 `move_to` 0x18 cid0 (28,42)->(32,42) t1 -> (34,42) arrived t2; trace_digest c2dc503ca3a79b82, state digest c74da6a50f22aa14, human events {human_build 1, human_order 1, human_exec 2}.
- **HUD REDRAW**: per_turn triples (1,2151,70)(2,2152,71)(3,2153,72) -> `ui.hud` -> `hud.render_hud_screen(..., "INGAME_HUD_T2")` -> `evidence/b78_session_t1..t3.png` (800x600; sha16 5ff04ef6.., 3d27314e.., a0e1eb76..); energy+1 control differs.
- **NAMED**: rotated B74 verbatim -> `docs/named-archive-b78-b74-rows.md` (sha1 c5ac16b510694b3641d9d3e2b10ec2c654552665, `b78_named_rotate.py --verify` PASS), stub 1430 B; NAMED 249,707; B78 block 868 B.
- **UNMODELED**: order-chip strip is a declared fixture (B68 HUD has no unit/base widgets; map/base-screen clicks unmodeled); build change writes the queue head only (human base not visited by the production loop -> no completion); HUD redraw is the B68 INGAME_HUD_T2 composite; no save image; diplo/combat/expansion remain B57/B61/B59.
- **NEXT**: P37 DONE; next READY slice on origin/main.

## Session 351-b43 — P29-ANS: golden policy under the original's clock-seeded RNG

- **PICK**: P29 BLOCKED on origin/main; branch `milestone/p29-ans`; ANSWER ONLY its blocked_on question.
- **RNG (STATIC)**: trace header `seed` is smac_play.py's own `random.randrange(1<<31)` (`scripts/smac_play.py:2994,3047-3049`), no game seed in `scripts/smac_state.py`. Two game RNGs: CRT `_rand` state*0x343fd+0x269ec3 in TLS ptd (`ghidra_out/shard_023.c:213-220`, default 1 `:4795-4800`), srand FUN_0064c6e0 `:195-202` via "Reseed to %d" FUN_00530510 `shard_013.c:20523-20527`; game LCG ds:0x999fa0 state*0x19660d+0x3c6ef35f (`shard_020.c:15694-15708`, wrappers `shard_021.c:13-18,35-38`). Both seeded from `timeGetTime()` in FUN_005804a0 (`shard_014.c:25938-25941`), called at new-game FUN_00522850 (`shard_013.c:12763`) and load/scene paths (`shard_014.c:25092,25554,25665,26008`); later LCG reseeds `shard_015.c:26568-26569,6817-6824,7490-7493`; DAT_0092a380 LCG-drawn `shard_012.c:11710-11711,11769-11770` -> srand `shard_013.c:12539`.
- **NOT IN SAVE**: `SAVE_FORMAT.md:103-118` section spans cover neither 0x999fa0 nor 0x92a380 (block B ends 0x92a270); CRT state is TLS heap (`shard_023.c:4815-4821`).
- **LIVE** (n100, two fresh `m54a_load.py --relaunch` loads of m54b_clean.SAV): LCG at HUD 3613281997 (load A) / 2381211618 (load B); 6 inverse LCG steps = clock 3882359551 / 3882405436 ms, 35,879 / 40,864 ms before the HUD reads (`evidence/p29_rng.txt`); box clean.
- **ANSWER**: original not replayable from a save; no m289 turn-30 state exists and a reload reseeds from the clock; fresh 50-turn run is an independent sample (10/30 vs m289; `evidence/b70_blocked.txt:5-8`). Policy (`docs/golden-policy.md`): m289 stays primary 30/30; trace_b70_50t (sha16 7e9a0c60b2b30c43) pinned secondary golden, score 5 reported not ratcheted (`:9-10`); seed-controlled replay DECLARED UNMODELED.
- **ACCEPT**: `python3 -u scripts/p29-ans_probe.py` -> `PASS P29-ANS: 6/6 gates  digest 2b8d5d0f72f90a9d` (`evidence/p29-ans.txt:8`); `python3 -u scripts/p29-ans_mutate.py` -> `RUN PASS 7 mutants, NO-OP MU7` (`evidence/p29-ans_mutate.txt:8`).
- **QUEUE**: P29 -> READY, rung B81, sharpened accept `sim.golden50` (G0-G4); `scripts/test_track_mode.py` made to read the `MODE=` line past a leading rung NOTE -> `TEST PASS (7/7)`.
- **NAMED**: rotated B69 + M329 VERBATIM -> `docs/named-archive-p29-rows.md` (`scripts/p29_named_rotate.py --verify` PASS); P29-ANS block 1,230 B; after merging origin/main (B76-B80) rotated B14 too -> NAMED 249,405 B.
- **REVIEW #479** 8 findings fixed: G0/G1/G2 read cited line ranges; G3 parses the SAVE_FORMAT.md:103-127 table incl. 52·n/304·m; G4 parses raw loadA/loadB lines and recomputes the inverse steps; G5 reads SCORE pins/tail 31-50/score; M329 stub picks the claim column (not row #); NAMED cites :lines.
- **NEXT**: build P29/B81 next fire.

## Session 351-b43 — B81: 50-turn golden mode (sim.golden50)

- **PICK**: P29 READY B81 on origin/main (`e2c68b4`); branch `milestone/b81`; spine §B81 first.
- **ACCEPT**: `python3 -u -m sim.golden50` -> `PASS B81: 5/5 gates  digest 37f295086f36d554` (`evidence/b81_golden50.txt:72`), x2 identical; `python3 -u scripts/b81_mutate.py` -> `RUN PASS 5 mutants, NO-OP MU6` (`evidence/b81_mutate.txt:7`): MU1 G0+G4, MU2 G1, MU3 G2+G4, MU4 G3+G4, MU5 G4.
- **MODEL** `sim/golden50core.py` + `sim/golden50.py`: pins `evidence/trace_b70_50t.jsonl` (sha16 7e9a0c60b2b30c43, 50 rows 2151..2200, hdr 2150/18/pl3/1/6, seed = harness 1610377107) as SECONDARY golden; m289 pin 0af0c4bdce180038 unchanged; no new scoring law (`sim.play.score` over the pinned 4-field window); `smac-golden50/1` artifact (ratchet null, tail 20, scores, 50-row table), digest 37f295086f36d554 / 15,914 B pinned.
- **GATES** (`evidence/b81_golden50.txt`): G0 pins + 50 rows + m289 structure + 4-field pin (`:59`); G1 self 50 + 4 one-cell perts + drop/extra row (`:62`); G2 sim 5 both modes div turn 6 n_bases 18 vs 19; m289 prefix 10/30 first mismatch 6; tail 20 rows 31-50 new ground, no target pin (`:65`); G3 fresh default-entry `sim.play` (digests 953df090e2ab3b41 / cacf0e33cf43875d) 30/30, pins 30, 0 SCORE_ writes, ratchet null (`:68`); G4 2 builds digest 37f295086f36d554 == sha256(blob)[:16] == pin, 15914 B == pin, pinned shape (`:71`).
- **NAMED**: rotated M369 VERBATIM (1894->1444 B stub, full V cites) to `docs/named-archive-b81-m369-rows.md` (`scripts/b81_named_rotate.py --verify` PASS, `evidence/b81_named_rotate.txt:2`); B81 block 894 B; NAMED 249,849 B; `review_lint --id B81` PASS.
- **REVIEW #480**: G4 literal digest/byte pins+shape; G3 fresh default-entry sim.play; G2 tail+4-field wording; "never scored" corrected; G0 field pin+m289 structure; rotate stub full V cites+balanced ticks.
- **UNMODELED**: seed replay (timeGetTime); band B79; no target pin for turns 31-50.
- **NEXT**: P29 DONE; queue all DONE (head none) -> add the next slice.

## Session 352 — round 7 prep: seed-controlled replay + the remaining laws (queue P40-P45)

- s351 outcome: 7 merged PRs. P29-ANS (#479): the original's two LCGs are clock-seeded from
  timeGetTime() (docs/golden-policy.md), trace-header seed is harness-only; B81 golden50 (#480)
  PASS 5/5 37f295086f36d554 (50-turn secondary golden trace_b70_50t 7e9a0c60b2b30c43; sim 5/50 both
  modes, div turn 6 n_bases 18 vs 19; primary m289 30/30 untouched). B76 combat2 PASS 9/9
  e7b2e22816a2750a, B77 orders3 PASS 6/6 603e23280967a1e3, B78 session PASS `1638da348cc1b66e` (evidence/b78_session.txt:15), B79 goldenband PASS 7/7
  858fc50b0870dd2b, B80 savemid PASS 8/8 33e0d9c0c51a0d90. P0-P39 all DONE; round-7 queue P40-P45 added READY.
- s352 prep queue (rungs B82-B87): P40/B82 seed-controlled recording harness (pin timeGetTime at
  FUN_005804a0 shard_014.c:25938-25941 + shard_015 sites, two equal traces, sim.seedpin); P41/B83
  sim.rng LCG law + live-probe parity; P42/B84 sim.bandwork in-band vs out-of-band worklist;
  P43/B85 combat3; P44/B86 pathfinder MP/multi-step law; P45/B87 sim.metaflow dialog flow.

## Session 352-p0 — B84: bandwork divergence classification over the B79 band

- **PICK**: P42/B84 READY on origin/main 7949a31; branch `milestone/b84`; spine §B84 first.
- **ACCEPT**: `python3 -u -m sim.bandwork` -> `PASS B84: 7/7 gates  digest 34c1de2152ea57ee` (`evidence/b84_bandwork.txt:47`), x2; `python3 -u scripts/b84_mutate.py` -> `RUN PASS 7 mutants, NO-OP MU8` (`evidence/b84_mutate.txt:8`): MU1 G0; MU2 G1+G5+G6; MU3 G2+G5+G6; MU4 G3+G5+G6; MU5 G4+G5+G6; MU6 G5+G6; MU7 G6.
- **MODEL** `sim/bandwork.py`: recomputes B79 via `sim.goldenband` (blob digest pin 858fc50b0870dd2b), classifies every cell from parsed blob `[lo,hi,n]` + sim obs: agreement `lo==hi==v`; in-band divergence `lo<=v<=hi` (`lo<hi`, RNG-plausible); out-of-band `v<lo|v>hi` (gap, direction, boundary). Det map from blob determinism (1-based); worklist ranks contiguous out runs per field by total_gap desc, cells, first turn, field.
- **NUMBERS**: both modes identical: 200 cells = 129 agreement / 31 in-band divergence (n_bases 18, units_ours 13) / 40 out-of-band (n_bases 20, units_ours 20); leading in-band 30/50t, in_band_clean False; first out t31 nb 23 vs 24 gap 1, last t50 uo 9 vs 5 gap 4. Det map year/bases_ours det 30/0; n_bases 12/18 var turns [6,7,8,10..14,19..27,30]; units_ours 17/13 var [10,11,12,16,17,19..23,28,29,30]; in-band turns == var turns; all out cells n=1 t31-50. Worklist #1 n_bases t31-50 gap 79 max 9; #2 units_ours gap 57 max 4; sha 7a76f59f496edeee. Probes 8/8: above-max t6 nb20, below-min t10 uo5 rejected; clean 0 out -> one out fails verdict.
- **ARTIFACT**: `smac-bandwork/1` 15,338 B digest 34c1de2152ea57ee; class sha 091dd604042cbfa1, work sha 63797243e4ea2e0d.
- **ROTATION**: M275 1868->1252 B VERBATIM -> `docs/named-archive-b84-rows.md`, `b84_named_rotate.py --verify` PASS 0 lost/invented (`evidence/b84_named_rotate.txt:2`); NAMED 249,985 B.
- **UNMODELED**: no RNG model; band-only reading; t30-49 n=1 gaps vs one recording; rank by size/turn not cause.
- **NEXT**: P42 DONE; P43/B85 combat3 next.

## Session 352-b42 — B85: combat batch 3 (base-capture overrun / stack cleanup / probe morale / messages)

- **PICK**: P43/B85 READY on origin/main; branch `milestone/b85`; spine §B85 authored first.
- **ACCEPT**: `python3 -u -m sim.combat3` -> `PASS B85: 9/9 gates  digest 6bf7ba511743b5ee` (`evidence/b85_combat3.txt:22`); `scripts/b85_mutate.py` -> `RUN PASS 9 mutants, NO-OP MU10` (`evidence/b85_mutate.txt:12`).
- **MODEL** `sim/combat3.py`: FUN_005ac0a0: probe 0x0b branch (owner 0 -> FUN_004fe5b0 thresholds 45/90/170/250/329+boni; owner>0 -> clamp faction 0x94d6c8 0..3, +2 current-base owner, +1 per enabled+owned wonder in the 89-entry 0x92fdb0 table via FUN_005a6cd0 prereq + 0x985c1c bit; floor 2 cap 6); non-probe facility terms (tier exit, se_spread, 0x927a68 neg/pos, home base facility bit 2 C-trunc halve, 0x927a98 0x8000 floor, base flag &2 -1). FUN_00501fc0: casualty 0x94e084; plan-12 capture (owner/damage0/flags 0xfcffbdff/move/counters); 0x94f4a4 counter; retreat-move (0x800000 -> base 0x40000, faction 0x1000, notify(6,base,1,0)); native score (m+1)*10. FUN_00502cd0 overrun: flags |=8; terrain<0x60/sparse/protected skip; pop>1 -1, pop 1 destroy owner 0xff+8 tiles; nerve (pop+1)//2 floor 1. Messages human-gated SURVIVE/WIN/LOSS/RETREAT + 6 args.
- **GATES** (`evidence/b85_combat3.txt`): G0 alpha PLANS 13/11/MORALE 7/FACILITIES 71 + shard anchors + B69 sha16 (`:3`); G1 probe (`:5`); G2 facility (`:7`); G3 cleanup (`:9`); G4 retreat (`:11`); G5 overrun (`:13`); G6 messages (`:15`); G7 determinism (`:17`); G8 B52/B69/B76 live (`:19`).
- **NAMED**: rotated M307/M325/B12 VERBATIM -> `docs/named-archive-b85-m307-rows.md` sha1 4ce42120, `-m325-` 1c76bf73, `-b12-` 8808165d (`evidence/b85_named_rotate.txt:2`, `...rotate2.txt:2`, `...rotate3.txt:2`); NAMED 249,471 B.
- **UNMODELED**: message text/dialog, faction/table inputs, FUN_0047fa90 council state, 8-dir retreat chooser, destroy residue = owner 0xff + 8 tiles.
- **NEXT**: P43 DONE; next READY slice on origin/main.

## Session 352-b44 — B83: the original's RNG law (sim.rng)

- **PICK**: P41/B83 READY on origin/main; branch `milestone/b83`; spine §B83 authored first.
- **ACCEPT**: `python3 -u -m sim.rng` -> `PASS B83: 7/7 gates  digest 3d66ad0dffa70970` (`evidence/b83_rng.txt:12`), two passes identical; `python3 -u scripts/b83_mutate.py` -> `RUN PASS 9 mutants, NO-OP MU10` (`evidence/b83_mutate.txt:11`): MU1 G0+G1+G6, MU2 G1+G6, MU3 G2+G3+G6, MU4 G3+G6, MU5 G2+G4+G6, MU6 G5 policy, MU7 G6, MU8 G5 save-span, MU9 G5 static.
- **MODEL**: `sim/rngcore.py` CrtRand (`_rand` state*0x343fd+0x269ec3, `(state>>16)&0x7fff`, default 1, srand), GameLcg (state*0x19660d+0x3c6ef35f, draw `((state&0xffff)*(hi-lo)>>16)+lo` with hi<lo swap, seed XOR-swap returns old, inverses computed against the current multipliers), RngPair (FUN_005804a0 two timeGetTime reads -> CRT then LCG, climate reseed, DAT_0092a380=draw(0,0x7fff)+1 -> CRT srand, decision bracket call sequence only). `sim/rng.py` G0-G6; byte constants parsed from the exact shard anchor ranges; G4 step count parsed from the evidence line; G5 save counts 52*119/304*37 parsed from `evidence/p29_rng.txt:43`.
- **NUMBERS**: CRT default 1 -> 41/18467/6334 (`evidence/b83_rng.txt:6`); LCG seed 1 -> 0x3c88596c/0x5e8885db/0x8116017e (`:7`); seed flow scene [1000,1007] -> crt 1000 / lcg 1007, dat_92a380 12353 (`:8`); live probe loadA 3613281997 -> 3882359551 (35879 ms before 3882395430), loadB 2381211618 -> 3882405436 (40864 ms before 3882446300), both 6 steps, forward returns state (`:9`); artifact 4142 B (`:11`).
- **NAMED**: rotated settled full `## B28` VERBATIM (2354 -> 1543 B stub) -> `docs/named-archive-b83-rows.md` (`evidence/b83_named_rotate.txt:2`, VERIFY PASS, sha1 pinned 151d0102.. in the script) and `## M346` VERBATIM (2061 -> 1485 B stub) -> `docs/named-archive-b83-m346-rows.md` (`evidence/b83_named_rotate2.txt:2`, VERIFY PASS, sha1 pinned 0a7ec043..); B83 block ~820 B; NAMED 249,040 B after merging origin (B84/B85) + both rotations.
- **UNMODELED**: decision-site argument registers (decompiler shows `FUN_00625ad4()` with no arg at `ghidra_out/shard_015.c:6817,6824,7490,7493`), CRT TLS block, other DAT_0092a380 uses, RNG consumption order, seed replay (P40/B82 sim.seedpin). No box, /proc, gdb, game-binary load.
- **NEXT**: P41 DONE; next READY slice on origin/main.

## Session 352-b41 — B86: movement pathfinder FUN_0058b1b0 (MP cost field, multi-step rounds, ZOC/base entry)

- **PICK**: P44/B86 READY on origin/main 7949a31; branch `milestone/b86`; spine §B86 authored first; no box.
- **ACCEPT**: `python3 -u -m sim.pathfind` -> `PASS B86: 7/7 gates  digest a5b065dbbf679437` (`evidence/b86_pathfind.txt:18`), x2; `python3 -u scripts/b86_mutate.py` -> `RUN PASS 9 mutants, NO-OP MU9` (`evidence/b86_mutate.txt:10`).
- **MODEL** `sim/pathfindcore.py` ports FUN_0058b1b0 (shard_015.c:3710-4496) + FUN_00584640/5832b0/58aff0/58c890: 44-B record grid `(W/2)*y+(x>>1)`, stride 0x2c; cost field init dest=1, FIFO label-correcting relaxations with `16*mp+8` (+downhill -1, road +3, flag 0x10 fungus +18), start-bound cutoff, tail key `2*cost+(dir&1)`, reverse `last_dir^4` +60; multi-step 2 steps/round at 3 MP/step 6 MP/round; terrain cost table plain/water 3, road 1, tube/base 0, forest/rough 6, forest+rough 9, fungus (AI 9 / human 1 / terraform 6); sea special 9; ZOC owner 100/500/2500 or 1000, friendly ring 100/500/2500, base entry +1000/+3000 + adjacent-base doubling.
- **GATES** (`evidence/b86_pathfind.txt`): G0 alpha RULES[0]=3 + TERRAIN rows, save sha 74d0f44ab9b9290b, 45 decoded-body anchors in pinned shard ranges 3710-4496/29127-29217 (`:2`); G1 FUN_00584640 13-case table digest `17fbc1631cbbb90a` (`:4`); G2 FIFO == priority-queue ref 0 mism, flat/wrap/road/reverse/parity-no-arrive/flags (`:6`); G3 real m54b grid 4 dests 0 mism, (28,42)->(36,42) route 3 rounds/6 steps (`:8`); G4 weights digest `41075c21b2e10c40` + end-to-end base-entry route (`:10`); G5 determinism x2 (`:12`); G6 B77 orders3 shipped artifact == live digest `603e23280967a1e3` (`:14`).
- **ROTATION**: B38 1613->1022 B stub + B29 1319->867 B stub (bullet claims preserved) VERBATIM to `docs/named-archive-b86-{b38,b29}-rows.md` via `scripts/b86_named_rotate{,2}.py --verify` PASS (`evidence/b86_named_rotate.txt:2,4`); NAMED 249,883 B after adding block.
- **PITFALL**: mutant harness must clear `sim/__pycache__/pathfind*.pyc` + PYTHONDONTWRITEBYTECODE (same-second same-size restore reused stale pyc).
- **UNMODELED**: plan-specific friendly-zone full flag matrix; flags 0x200/400/800/1000/2000 + param_5 type-0 rewrite; relation-bit derivation; AI/UI; RNG.
- **NEXT**: P44 DONE; next READY slice on origin/main.

## Session 352-b46 — B87: meta-dialog flow state machine (sim.metaflow)

- **PICK**: P45/B87 READY on origin/main; branch `milestone/b87`; spine §B87 authored first.
- **ACCEPT**: `python3 -u -m sim.metaflow` -> `PASS B87: 6/6 gates  digest 04caca13fdfbe27c` (`evidence/b87_metaflow.txt:13`), x2 identical; `python3 -u scripts/b87_mutate.py` -> `RUN PASS 14 mutants, NO-OP MU8` (`evidence/b87_mutate.txt:16`).
- **MODEL** `sim/metaflow.py`: `MetaFlow` states HUD_OUR/WAIT_CONFIRM/AI_PHASE/STOP/REJECTED; `ROUTES` maps all 15 `classify()` kinds -> (handler, semantics) + `PANE_ROUTES` vote/council/hive; `step(frame)` -> deterministic action (press 650,410; confirm row (400,196) + OK (400,222); comm OK (400,347); help EXIT (525,344); dest-chooser (497,162); artwork-close (690,577); quit-prompt Escape never OK; title STOP; clean-HUD unknown blind TURN BTN; AI phase no press). Unknown pane (modal_bars / no hud_chrome / unrouted kind) -> reject, state REJECTED.
- **NUMBERS**: G0 15 classify kinds == ROUTES, driver anchors, trace hist 24 kinds; G1 23 route checks; G2 reject bars/no-chrome/bogus + inject turn 3 stops at year 2103; G3 5 turns 2101->2106, 5 presses, 3 AI frames no press, confirm@(400,222)+sel (400,196) in transcript; G4 session kinds 12 == SESSION_KINDS split 15/3; G5 digest x2 04caca13fdfbe27c == pin. **REVIEW #484** 10 findings fixed: AI-phase unknown = AI gate (prose); MU9-MU15; spine list; confirm select in transcript+digest; T5 prose; rotate docstring.
- **NAMED**: rotated settled full `## M289` (1727 B -> 425 B stub, sha1 14aeed7c100a13638c7b4e23ce719d364cccc940) VERBATIM to `docs/named-archive-b87-m289-rows.md` (`scripts/b87_named_rotate.py --verify` PASS, `evidence/b87_named_rotate.txt:2`); B87 block 848 B; NAMED 249,441 B.
- **UNMODELED**: OCR/classify itself, pixel geometry (measured coords only), timing/grace windows, game state (year flip is the scripted fixture), order step, memory phase reads, RNG.
- **NEXT**: P45 DONE; next READY slice on origin/main (P40-P44 B82-B86 lanes in flight).

## Session 352-b43 — B82: seed-controlled recording harness (`sim/seedpin.py`, `sim/seedpincore.py`)

- **PICK**: P40/B82 READY; branch `milestone/b82`; spine §B82 first; box n100 (only b43).
- **BOX**: gdb hook breaks after seed-site timeGetTime (`0x5804b6`/`0x5804c1` FUN_005804a0, `0x5b0a01` FUN_005b09b0; `0x5907f5`/`0x591051` installed, 0 hits), sets `$eax=0x12345678`; reads CRT state at `0x64c6ee` and LCG `0x999fa0` at `0x5804c7`. Two fresh launches, `m54a_load.py` LOAD m54b_clean, `smac_play.py --turns 30 --no-orders --no-verify --tag b82a|b82b`. `evidence/b82_gdb_a.log:38-43` + `b82_gdb_b.log`: forced 305419896, CRT_SRAND 305419896, LCG_INIT/LCG_CLIMATE 305419896. Box clean.
- **TRACES**: `evidence/trace_b82a.jsonl` (sha16 e4bf6767cc3168ec, seed 1018183755) + `trace_b82b.jsonl` (f31ddcfcd3f649be, seed 327814152), 30 rows 2151..2180, start 2150/18/pl3/1/6; NORM_KEYS rows equal 30/30, 0 mismatches; harness fields differ (t 30, dt 29, handled 17, screens 17) declared excluded.
- **ACCEPT**: `python3 -u -m sim.seedpin` -> `PASS B82: 5/5 gates  digest 24aa5a033cd060ac` (`evidence/b82_seedpin.txt:29`); `python3 -u scripts/b82_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU9` (`evidence/b82_mutate.txt:10`): MU1/2/3 G0+G4, MU4 G1, MU5 G2, MU6 G3+G4, MU7 G4, MU8 G2 (score_obs drop probe).
- **MODEL**: `evidence/b82_hook.gdb` (sha16 6ed3e3bffa37d518, 8 bp addresses + mem-read exprs) pinned; `smac-seedpin/1` blob 7,652 B (observed gdb digests + full start header); G3 sim 6/30 both modes div turn 7 n_bases 19 vs 18; m289 30/30; SCORE pins 30; digest x2.
- **NAMED**: rotated M302+B33 VERBATIM -> `docs/named-archive-b82-rows.md` (`scripts/b82_named_rotate.py --verify` PASS, `evidence/b82_named_rotate.txt:3`); NAMED 249,989 B.
- **UNMODELED**: new sample; 11109 srand unforced; t/dt/handled/screens excluded; no RNG law (B83). NEXT: P41/B83.

## Session 352-B41 — B86: SLICE_QUEUE duplicate READY row repair

- **FINDING**: on origin/main `SLICE_QUEUE.md:75` the B85 row lacked its trailing newline and was concatenated with a stale duplicate `P44 | B86 | READY` row (`evidence/b86_qfix.txt:5`), while line 76 already carries `P44 | B86 | DONE` (added by B86's merge 056d08c). Present since B85's merge (`git show 8e8d361:SLICE_QUEUE.md` line 75). `git show 056d08c -- SLICE_QUEUE.md` shows only the clean DONE row added.
- **FIX**: restored the newline and deleted the 452-byte stale READY duplicate; `grep -c 'B86 | READY' SLICE_QUEUE.md` -> 0, `grep -n '| B86 |' SLICE_QUEUE.md` -> line 76 `P44 | B86 | DONE` (one row), line 75 `P43 | B85 | DONE` alone (`evidence/b86_qfix.txt:4,6,7,8`). Only my own slice's state touched.
- **WHY**: a tick that greps B86 and reads the first row sees READY and could re-run a merged slice. B86 landed in #486 / 056d08c: `PASS B86: 7/7 gates  digest a5b065dbbf679437` (`evidence/b86_pathfind.txt:18`).
- **SCOPE**: docs only — no sim/ code, NAMED.md untouched (`git diff --name-only origin/main...HEAD`, `evidence/b86_qfix.txt:12-15`), no box. No mutation harness: queue rows are hand-edited per lane protocol.
- **NEXT**: P44 DONE; next READY slice on origin/main.

## Session 353-B41 — B92: combat batch 4 (FUN_004febe0 modifiers, air-drop, native, secondary rating)

- **SLICE**: P50/B92 — remaining B52/B76 unmodeled arms. New `sim/combat4.py` + `scripts/b92_mutate.py`; BUILD_SPINE B92.
- **MODELLED**: `febe0()` = FUN_004febe0: all 21 RULES rows 21..41 in byte order, x3/2 native clause, probe `local_c << 2` early return, msg selector 0x6d4/0x6d8. `airdrop()` = FUN_004cf4c0: DROPRANGE/DROPSEA/DROPUNIT/NONCOMDROP/AIRDEFENSES, success sets `0x93327c |= 0x20`, MP only when weapon strength 0, foreign-base landing +2*reactor damage capped maxHP-1, MADEAIRDROP/MADEORBITAL by range<=0x92a280. Native owner-0: FUN_004fe5b0 thresholds, psi-weapon `type<0x40` raw morale, FUN_004fe720 facility-bit-2 SE subtraction (`se_fe720`: 4 -> 4, not se_spread 3), rows 27/36/41 owner gates, opp-owner-0 +1. `rating_5ac550/650` + FUN_00502cd0 cap.
- **ACCEPT**: `python3 -u -m sim.combat4` -> `PASS B92: 8/8 gates  digest ca850e1e579de04b` (`evidence/b92_combat4.txt:20`; gates `:3..:17` odd). `python3 -u scripts/b92_mutate.py` -> `RUN PASS 10 mutants, NO-OP MU11` (`evidence/b92_mutate.txt:13`): MU1 G0, MU2/3 G1, MU4/5 G2, MU6 G3, MU7 G4, MU8 G5, MU9 G6, MU10 G7.
- **PINS**: RULES21..41 = alpha list; 0x98ada8 = ABILITIES bitmask (bit = alpha row ordinal); CHASSIS col8/9/11; G0 parses 30 febe0 lines + 12 spans.
- **ZERO-VALUE ROWS**: 22/23/24/26 = 0 in alpha -> predicates via `rules` override 10 (`fired` + 281/280/350); arms gate on rule != 0.
- **FIXED IN-FLIGHT**: base morale must not use `C.effective_morale(param_5=True)` floor-1 (FUN_004fe720's caller arm only); two G0 anchors fixed to byte text (`iVar7`).
- **REGRESS**: G7 B52 2269ba678d88a622 / B69 5867277359c94474 / B76 e7b2e22816a2750a / B85 6bf7ba511743b5ee all-green.
- **NAMED**: B92 block; rotated B25 verbatim -> `docs/named-archive-b92-rows.md` (`evidence/b92_named_rotate.txt:2` PASS); merge vs B91 both-sides.
- **UNMODELED**: dialog layer, fe310 arms, landing tail, predicate tables, air scramble, local_44 1.5x, PRNG. **NEXT**: P50 DONE.

## Session 353 — round 8 prep: RNG-driven replay next (queue P46-P51)

- s352 outcome: 6 DONE + repair #488. B82 seedpin PASS 5/5 24aa5a033cd060ac — forced clock 0x12345678
  (305,419,896) => CRT srand state = LCG 0x999fa0 state = 305419896; two independent forced-seed traces
  equal 30/30 rows; sim exact score 6/30 both modes (div turn 7 n_bases 19 vs 18). B83 sim.rng PASS 7/7
  3d66ad0dffa70970. B84 bandwork PASS 7/7 34c1de2152ea57ee (deterministic year/bases_ours; run-varying
  n_bases/units_ours; sim agree 129 / in-band 31 / out-of-band 40 of 200 cells; first out-of-band turn 31
  n_bases 23 vs 24; evidence/b84_bandwork.txt:12,14). B85 combat3 PASS 9/9 6bf7ba511743b5ee; B86 pathfind PASS 7/7 a5b065dbbf679437;
  B87 metaflow digest 04caca13fdfbe27c. P0-P45 all DONE.
- s353 prep: P46/B88 forced-seed 50-turn recording (b43), P47/B89 sim.rngcensus (b44), P48/B90 sim.aifound
  (b42), P49/B91 sim.board2 (p0), P50/B92 combat4 (b41), P51/B93 basescreen (b46).

## Session 353-p0 — B91: campaign board v2 (sim.board2)

- **PICK**: P49/B91 READY on origin/main; branch `milestone/b91`; spine §B91 authored first.
- **ACCEPT**: `python3 -u -m sim.board2` -> `PASS B91: 6/6 gates  digest 4bf04dc2a609cf41` (`evidence/b91_board2.txt:38`), x2 identical; `python3 -u scripts/b91_mutate.py` -> `RUN PASS 6 mutants, NO-OP MU7` (`evidence/b91_mutate.txt:8`): MU1 G0; MU2 G1+G5; MU3 G2; MU4 G3+G5; MU5 G4; MU6 G5.
- **MODEL** `sim/board2.py`+`sim/board2core.py`: loads 4 pinned traces (m289 30t `0af0c4bdce180038`; b70_50t `7e9a0c60b2b30c43`; b82a `e4bf6767cc3168ec`; b82b `f31ddcfcd3f649be`), runs sim.play new/sav 50 turns once, scores each golden through the B45 comparator `sim.play.score`, recomputes the B84 band summary live via `sim.bandwork`.
- **NUMBERS**: m289 30/30 both div None; b70 5/50 both div t6 n_bases 18 vs 19; b82a+b82b 6/30 both div t7 n_bases 19 vs 18; new==sav obs; sim digests 953df090e2ab3b41/cacf0e33cf43875d. Band B79 858fc50b0870dd2b: 129 agreement/31 in-band/40 out both; t31 nb23 vs [24,24] below gap1; t50 uo9 vs [5,5] above gap4; work #1 n_bases 79, #2 units_ours 57. Rendered block (17 lines) digest 4bf04dc2a609cf41 = sha256(block)[:16], persisted txt block re-hashed & read back by accept; canonical blob 3424 B. G2 probes a synthetic 1,2,3 bases_ours board. Policy m289 ratchet only, 0 SCORE_ writes.
- **UNMODELED**: no RNG (B83 owns), fixed 4 goldens, band-only summary, 4 comparator fields only.
- **NEXT**: P49 DONE; next READY slice on origin/main.

## Session 353-b44 — B89: RNG draw census (sim.rngcensus)

- **PICK**: P47/B89 READY on origin/main 3eb4f48; branch `milestone/b89`; spine §B89 authored first.
- **ACCEPT**: `python3 -u -m sim.rngcensus` -> `PASS B89: 6/6 gates  digest ae0194d0912143e7` (`evidence/b89_rngcensus.txt:283`), x2; `python3 -u scripts/b89_mutate.py` -> `RUN PASS 6 mutants, NO-OP MU7` (`evidence/b89_mutate.txt:8`): MU1 G0; MU2 G1+G3+G5; MU3 G1+G2+G3+G4+G5; MU4 G2+G3+G4+G5; MU5 G1+G2+G3+G4+G5; MU6 G5.
- **CENSUS** `sim/rngcensus.py` + `sim/rngcensus_pins.py`: scans all 42 `ghidra_out/shard_*.c` (10,284 function headers) for calls to FUN_00625ad4 (lcg_seed), FUN_00625af1 (lcg_draw), CRT `_rand` (0x64c6f0, crt_rand) and the state ref DAT_00999fa0 (lcg_state); 272 sites (9/92/170/1) in 91 distinct enclosing functions; each row has file:line, role, enclosing fn+addr from the nearest `// ==== NAME @ 0xADDR size=N` header, stripped call text, and a brace-tracked decision context (top-level 15 / conditional 257; sha16 237cf8e0fe8e8f9b); 3 definition lines excluded (`shard_021.c:15,34`, `shard_023.c:213`).
- **GATES** (`evidence/b89_rngcensus.txt:277-282`): G0 anchors+corpus+defs; G1 generated census == pinned 272-key inventory; G2 every site re-derived from shard bytes; G3 raw token scan 272 sites + 3 defs + 4 comment lines, residual 0, 999fa0 1, injected call flagged unlisted; G4 attribution/context; G5 digest x2, artifact `smac-rngcensus/1` 48,266 B.
- **REVIEW #491** 10 findings fixed: C-aware comment stripping (a `*`-leading line outside a block comment is code), accessor FUN_00625ae7 zero-call check in G3, G2 claim reworded to fresh brace pass, mutate cite `:8`, positive control adds `*pf`/inline/multi-line comment decoys, strict ctx grammar, def/site disjoint assertions, sequential table ids, NAMED full path:line cites.
- **UNMODELED**: dynamic call frequency, argument registers, indirect calls; B83 owns the laws. No box.
- **NEXT**: P47 DONE; next READY slice on origin/main.

## Session 353-b46 — B93: base screen from live state (sim.basescreen)

- **PICK**: P51/B93 READY on origin/main; branch `milestone/b93`; spine §B93 authored first.
- **ACCEPT**: `python3 -u -m sim.basescreen` -> `PASS B93: 6/6 gates  digest 4057d1dc377af633` (`evidence/b93_basescreen.txt:25`), PNG `evidence/b93_basescreen.png` sha16 876aab3935fa5453 (`:18`); x2 identical; `python3 -u scripts/b93_mutate.py` -> `RUN PASS 6 mutants, NO-OP MU6` (`evidence/b93_mutate.txt:8`): MU1 G0, MU2 G1-G5, MU3 G2-G5, MU4 G1/G3-G5, MU5 G4/G5, MU7 G3-G5.
- **MODEL** `sim/basescreencore.py` + `sim/basescreen.py`: live state = one `sim.ai.simulate(m54b_clean.SAV, planet.MP, alpha.json, 1)` round's World; first base = base 0 (human University Base owner 3 pop 3 growth 0 storage 0 queue 2 facilities [1,8] gross 2 xy 28,42 — equals save decode); labels parsed: faction `alpha FACTIONS[owner-1]`=UNIV, facilities ids 1/8 -> Children's Creche/Biology Lab, production `world.type_name(2)`=Scout Patrol. Screen 800x600 over Icons.pcx (sha16 e1e7e213717bb350): measured fixture chrome from `evidence/fixtures/m45a_post.png` (menu EXPLORE/DISCOVER/GOVERNOR/BUILD/CONQUER, tabs RESOURCE/SUPPORT/PSYCH, left NUTRIENTS/MINERALS/ENERGY, right BASE FACILITIES) + parsed Script.txt `PRODQUEUE` pane (xs=500 caption `$BASENAME0 Production Orders`, buttons Help/Workshop/Design Unit) at measured origin (139,402): rect (139,402,639,588), B55/B68 stacking 16+30+40+60+40=186 B.
- **GATES** (`evidence/b93_basescreen.txt`): G0 pins script 3bd5acf76a8bbfe8 / alpha bac04f33eb692085 / fixture f9d1a85e04ee71bc / Icons e1e7e213717bb350 / sav 74d0f44ab9b9290b + OCR labels + BASE_WORDS (`:19`); G1 live base fields vs save decode + rival base 1 (`:20`); G2 pane geometry/caption (`:21`); G3 content + rects in screen + alt digest (`:22`); G4 PNG 800x600 RGB differs from Icons x2 digest pin (`:23`); G5 determinism x2 (`:24`); text digest lines 8-16.
- **UNMODELED**: real base screen is CPane code (FUN_004ef6d0), not Script.txt — composition of measured chrome + PRODQUEUE pane, not pixel copy; NUTRIENTS/INTAKE/CONSUMPTION/Eco-Damage/commerce/hunger, CHANGE TURNS, map/worker grid, governor/edit controls, RENAME not rendered; no button actions; no box, /proc, gdb, game-binary load.
- **REVIEW #492** 9 findings triaged: rival prose storage/queue (not pop); G1 owner==own_player==3 literal pinned; G3 compares independent EXPECT_MENU/EXPECT_TABS (MU7 added); `item_name` q<64 no facility fallback; NAMED G4 row separates PNG sha vs model digest; OPEN row cites BUILD_SPINE.md; MU1 is deliberately G0-only pin mutant (render path pin = PNG_PIN + differs-from-Icons), reset isolation and duplicate PNG SHA line dismissed as non-defects.
- **NAMED**: merge with origin B91 (832 B block) pushed NAMED over 250k; rotated B86 (1109→1086 B stub, `scripts/b93_named_rotate.py --verify` PASS, `evidence/b93_named_rotate.txt:2`) and settled FULL `## M284` (1244→244 B VERBATIM -> `docs/named-archive-b93-m284-rows.md`, `scripts/b93_named_rotate3.py --verify` PASS, `evidence/b93_named_rotate3.txt:2`); NAMED 249,724 B.
- **NEXT**: P51 DONE; next READY slice on origin/main.

## Session 353-b42 — B90: AI base-founding decision law (`sim.aifound`)

- **PICK**: P48/B90 READY on origin/main `3eb4f48`; branch `milestone/b90`; spine §B90 authored first.
- **ACCEPT**: `python3 -u -m sim.aifound` -> `PASS B90: 6/6 gates  digest ac9f2ef69a4b6e72` (`evidence/b90_aifound.txt:30`); `python3 -u scripts/b90_mutate.py` -> `RUN PASS 10 mutants, NO-OP MU11` (`evidence/b90_mutate.txt:12`): MU1 G0; MU2 G1+G5; MU3 G1+G5; MU4 G1+G5; MU5 G2; MU6 G2+G5; MU7 G3+G5; MU8 G3+G5; MU9 G4+G5; MU10 G5.
- **REVIEW** (PR #493, 10 findings): remediated in follow-up commit — structural `scan_rng`, `parse_startup_tuples` parsed from FUN_0059ce10 bytes, `aa_order` leg-order gate, own-tile regex, evolving-occupancy chooser parity + `diff_ok`, predicate `case==8 esi==0` + `complete`/`missing` events, G0 m54b ledger 18-base check, MU2/3/4 mutate `func_body` bytes, NAMED cites path-pinned (`:4-5`, `:27-28`). Digest pin now `ac9f2ef69a4b6e72`/2240 B. Evidence line cites below were refreshed against the new `evidence/b90_aifound.txt` (same gate layout).
- **MODEL** `sim/aifoundcore.py` + `sim/aifound.py`: decoded FUN_0055f650 (`shard_014.c:7075`): plan byte load (`:7200`), colony predicate `local_48==8` (`:8847-8848,8952`), 25-ring tables `DAT_0067850c`/`DAT_00678990` (`:8871-8872`) loop `local_30<0x19` (`:8950`), own-tile founder `FUN_004cca50` (`:8991`); the whole function has **ZERO CRT/LCG refs** (`scan_rng` = []). Startup FUN_0059ce10 (`shard_015.c:14328`): `_rand()%3` tuple with caps local_24 3/4/5 (`:14378-14398`), `_rand()%8` slot skip (`:14611-14617`), site score `((base+val)*0x20)` (`:14716`) over 0x420-loop (`:14755`), founder `FUN_004e47d0` (`:14761`); FUN_005aa030 weighted leg (`:22077-22114`) = CRT `_rand()` for AI (bit clear), LCG `FUN_00625af1` human only.
- **NUMBERS** (`evidence/b90_aifound.txt`): G0 pins traceA `e4bf6767cc3168ec`, traceB `f31ddcfcd3f649be`, sav `74d0f44ab9b9290b`, shards `f2d37c1231a38f1b`/`fcfcc641560d1d64` (`:7`); G1 anchors all true, `b55_rng []` (`:10-12`); G2 m289 scan 7/7 self-argmax, ungated 6/7 loses fac1(27,29), chooser 26-tile parity 0 mism diff-tile (13,1,15,2) (`:15`); G3 forced n_bases rebuilt 30/30 (turns 7..30 exact; founds rounds 12,16,19,25,28, destroy 14, all sites legal, end 22) (`:18-20`); old recorded-m289 fixture diverges turn 7 19 vs 18 both modes (`:20`); G4 sim.play m289 30/30 both modes, literals (30,30), GOLDEN_NB 30/30, digests new `60350ca38ad13e3d` sav `dc80dd91bdec42ad` (`:23-24`); G5 `smac-aifound/1` 2,240 B digest `ac9f2ef69a4b6e72` x2 (`:27-28`).
- **ROTATION**: none (NAMED had room; B90 block added at top).
- **UNMODELED**: forced trace event TIMING comes from its recorded n_bases deltas (B59/B65 schedule pattern); sites chosen by decoded chooser (no forced founder log); startup placement statically decoded not run; hub per-site gate tables remain B15/B17/B18. No box, /proc, gdb, game-binary load.
- **NEXT**: P48 DONE; next READY slice on origin/main.

## Session 353-b43 — B88: forced-seed 50-turn recording (sim.seedpin50)

- **PICK**: P46/B88 READY on origin/main; branch `milestone/b88`; spine §B88 first (B82 hook reused, sha16 `6ed3e3bffa37d518`).
- **ACCEPT**: `python3 -u -m sim.seedpin50` -> `PASS B88: 5/5 gates  digest 86125120165cd9c7` (`evidence/b88_seedpin50.txt:31`), x2 same digest (blob `smac-seedpin50/1` 11,586 B); `python3 -u scripts/b88_mutate.py` -> `RUN PASS 9 mutants, NO-OP MU10` (`evidence/b88_mutate.txt:11`): MU1-3 G0+G4, MU4 G1, MU5 G2, MU6 G3+G4, MU7 G4, MU8 G2, MU9 G0+G1+G4.
- **BOX (n100 Wine+gdb)**: two fresh 50t sessions from `m54b_clean` (clock 0x12345678=305419896) -> `evidence/trace_b88a.jsonl` sha16 `53605b446190f342` (seed 2142850936, pid 133404), `evidence/trace_b88b.jsonl` `812c486a6280db34` (seed 196462586, pid 166893); gdb logs `evidence/b88_gdb_a.log` (`8d7d0732a09e72ae`) / `b88_gdb_b.log` (`95183eccfeb2e578`) show CRT+LCG states 305419896 (CLIMATE x3). 50/50 rows equal on B82 NORM_KEYS (9 keys asserted); raw 13 keys = NORM+4 harness; harness t/dt/handled/screens differ (50/50/12/12, unmodeled); viol 0; yrs 2151..2200.
- **DRIVER FIX** (`scripts/smac_play.py` `handle_pane`): first attempt stalled turns 31-32 (353.5/350.1 s): `unknown` bar rule clicked HUD `DATALINKS` (333,560), `answer_help_page` missed EXIT (525,344) (`evidence/b88_stall.txt:1-14`, `evidence/b88_stall_a33.jsonl` sha16 `1166ea22febd142f`); y>=560 -> y>=570 (replay Close 575/587 kept); both captures used fixed driver `d0d2579a0abc8141`; box clean.
- **SCORE**: `sim.play` vs forced 50t trace = 6/50 both modes, div turn 7 `n_bases` 19 vs 18 (`evidence/b88_seedpin50.txt:26`), reported not ratcheted; m289 stays 30/30 both modes (dig `953df090e2ab3b41`/`cacf0e33cf43875d`), SCORE pins 30, ratchet null.
- **UNMODELED**: forced traces are a new deterministic sample (not m289/b70/B82); only timeGetTime sites forced; harness t/dt/handled/screens excluded; no RNG order modeled; no box in accept.
- **NEXT**: P46 DONE; next READY slice on origin/main.

## Session 354 — round 9 prep: wire the founding law into the loop + RNG draw schedule (P52-P57)

- s353 outcome: 6 DONE. B88 seedpin50 PASS 5/5 86125120165cd9c7 (evidence/b88_seedpin50.txt:19,26: two 50t forced-seed traces equal 50/50;
  sim 6/50 both modes, div turn 7 n_bases 19 vs 18). B89 rngcensus PASS 6/6 ae0194d0912143e7 (evidence/b89_rngcensus.txt:3: 272 sites,
  91 fns: 92 lcg_draw, 170 crt_rand, 9 lcg_seed, 1 lcg_state). B90 aifound PASS 6/6 ac9f2ef69a4b6e72
  (evidence/b90_aifound.txt:13,21,25: predicate+chooser FUN_0055f650 zero RNG refs; forced trace n_bases 30/30 turns 7-30; m289 30/30 intact).
  B91 board2 PASS 6/6 4bf04dc2a609cf41 (evidence/b91_board2.txt:4,9,12,15). B92 combat4 PASS 8/8 ca850e1e579de04b (evidence/b92_combat4.txt:20). B93 basescreen PASS 6/6
  4057d1dc377af633 (evidence/b93_basescreen.txt:25; PNG sha16 876aab3935fa5453 at :18). P0-P51 all DONE.
- s354 prep: P52/B94 sim.playai (b42), P53/B95 drawsched box (b43), P54/B96 rngattr (b44), P55/B97
  sim.regress (p0), P56/B98 combat5 (b41), P57/B99 unitscreen (b46).

## Session 354-b44 — B96: static RNG draw attribution (sim.rngattr)

- **PICK**: P54/B96 READY; branch `milestone/b96`; spine §B96 written; no box.
- **ACCEPT**: `python3 -u -m sim.rngattr` -> `PASS B96: 4/4 gates  digest 9a4ac988e66311e2` (`evidence/b96_rngattr.txt:149`), two runs identical; `python3 -u scripts/b96_mutate.py` -> `RUN PASS 4 mutants, NO-OP MU5` (`evidence/b96_mutate.txt:6`): MU1 G0, MU2 G1+G2+G3, MU3 G2+G3, MU4 G3.
- **MODEL** `sim/rngattr.py` + `sim/rngattr_graph.py` + `sim/rngattr_pins.py`: re-derives B89 census; parses 42 shards into 10284 headers / 10268 names (6 dup groups), comment-stripped calls against defined names -> 25645 edges / 8927 nodes with out-edges (edge digest 44da037321a3e574); roots FUN_00522240 turn loop, FUN_00522850 main, FUN_0055f650 AI hub, FUN_00556690 AI strategy reach 2666 fns; 91 consumers = 84 reachable + 7 unreachable; witness paths checked hop-by-hop; roles crt_rand 170/60 (168/59 reach), lcg_draw 92/32 (84/27), lcg_seed 9/6 (9/6), lcg_state 1/1 unreach. CRT leaders FUN_0056df40 22, FUN_0059ec90 19; LCG FUN_00546800 22, FUN_00519b00 11.
- **GATES** (`evidence/b96_rngattr.txt:145-148`): G0 B89 census pins 272/91 digest ae0194d0912143e7; G1 graph pins+anchors+roots+posctrl; G2 reachability/witness/roles/top; G3 digest x2 + blob 24917 B.
- **B95**: `sim.drawsched` / `evidence/b95_draws.txt` absent -> optional comparison skipped (`evidence/b96_b95_optional.txt:1-2`), never a gate.
- **NAMED**: rotated settled full `## M381` 2148 -> 1643 B stub VERBATIM to `docs/named-archive-b96-m381-rows.md` (`scripts/b96_named_rotate.py --verify` PASS, sha1 2be0cd0fd1355e78d1d835aab86313f7df7e8a79; `evidence/b96_named_rotate.txt:2`); B96 block 846 B; NAMED 249,837 B.
- **UNMODELED**: dynamic call frequency, indirect/vtable dispatch (zero-direct-caller consumer reported unreachable, not guessed), argument registers/order, duplicate-name merging, RNG laws (B83), per-turn schedule (B95). No box, /proc, gdb, game-binary load.
- **NEXT**: P54 DONE; next READY slice on origin/main.
## Session 354-b46 — B99: unit/status screen from live state (sim.unitscreen)

- **PICK**: P57/B99 READY; `milestone/b99`; spine §B99.
- **ACCEPT**: `python3 -u -m sim.unitscreen` -> `PASS B99: 6/6 gates  digest e97a6b4caf4dd977` (`evidence/b99_unitscreen.txt:28`); `python3 -u scripts/b99_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU6` (`evidence/b99_mutate.txt:10`): MU1 G0; MU2 G1-G5; MU3 G2-G5; MU4 G3-G5; MU5 G4+G5; MU7-MU9 G3-G5.
- **MODEL** `sim/unitscreencore.py` + `sim/unitscreen.py`: live World = one `sim.ai.simulate(m54b_clean.SAV, planet.MP, alpha.json, 1)` round (18b/81u); unit 0 = owner 3 Scout Patrol type 2 xy 28,42 = save decode, +17 order 0 No Orders, +46 home 0xffff -> support by tile University Base; sheet 6 units i 0,3,7,11,15,21 all Scout Patrol 28,42 No Orders (i3..21 +46=0); rival Unity Rover SPARTANS Hold -> Fort Survivalist(12). Screen = Icons.pcx 800x600 + B93 chrome (base-0 stats: NUTRIENTS `-`, MINERALS 0, ENERGY 2) + parsed UNITSELECT props (xs 440) stacked B55/B68/B93 (caption substituted) rect (180,197,620,403), 6 listbox rows = owner sheet + OK/Cancel; panel OWNER UNIT STATUS 5 rows (608,61+11i).
- **GATES** (`evidence/b99_unitscreen.txt`): G0 pins script/alpha/fixture/Icons/sav + OCR + BASE_WORDS + ORDERS 9 (`:23`); G1 live unit vs save decode + sheet + rival (`:24`); G2 pane geometry/caption (`:25`); G3 content+independent pins+5 panel rects (`:26`); G4 PNG x2 != Icons, png b722271395684180, digest e97a6b4caf4dd977 (`:27`); G5 x2 (`:28`).
- **ROTATION**: `## M381` already rotated by B96 on origin; post-merge over-cap: rotated `## M344`+`M348`+`M371` (`docs/named-archive-b99-m344-m348-m371-rows.md`, `scripts/b99_named_rotate2.py --verify` PASS); NAMED 250,732 -> 249,632 B.
- **REVIEW #498**: 10 P2 fixed (cites, prose, rects, MU8/MU9, snapshot, :N); dismissed sha16.
- **UNMODELED**: CPane dialog not Script.txt; origin inferred; HP/moves/morale/arms, HUD panel, SUPPORTEDSELECT (pinned), buttons inert; no box//proc/gdb/binary.
- **NEXT**: P57 DONE; next READY slice on origin/main.


## Session 354-b42 — B94: B90 founding law wired into the play loop (sim.playai)

- **PICK**: P52/B94 READY on origin/main; branch `milestone/b94`; spine §B94 authored first.
- **ACCEPT**: `python3 -u -m sim.playai` -> `PASS B94: 6/6 gates  digest 08b19713d110adbf` (`evidence/b94_playai.txt:29`), x2 identical; `python3 -u scripts/b94_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU9` (`evidence/b94_mutate.txt:10`): MU1 G0; MU2 G1+G5; MU3 G2+G5; MU4 G3+G5; MU5 G4+G5; MU6 G5; MU7 G1+G5 (`_rand(` injected in FUN_0055f650 body); MU8 G1+G5 (plan8 predicate 8->9).
- **MODEL** `sim/playaicore.py` + `sim/playai.py`: `LawExpansion` (B59 expansion hook) applies the decoded B90 hub law to the live loop's colony pods each round: `aifoundcore.site_chooser` (25-ring scan_esi) -> `decision(8, esi)`; founded when `found_predicate(8, 0)` (own tile), esi 1..8 continue, >=9 walk (`_step_pod`); 6 founds (faction 6) rounds 3,3,4,5,5,6 sites (24,56)(23,55)(12,48)(26,52)(25,53)(20,48), series [18,18,18,20,21,23,24...] read from `len(w.bases)` — never from a trace n_bases column; both modes start at golden turn-0 (B58 image sha 74d0f44ab9b9290b == sav pin; 2150, 18 bases, player 3).
- **SCORES** (`evidence/b94_playai.txt:21-24`): vs forced30 (`trace_b82a`) 3/30 both modes, vs forced50 (`trace_b88a`) 3/50 both modes, first divergence turn 4 n_bases sim 20 vs golden 18; law vs m289 also 3 same div; new==sav obs; forced 30t/50t A==B series (G0).
- **REGRESS**: `sim.play` m289 30/30 both modes intact (literals (30,30); digests 60350ca38ad13e3d / dc80dd91bdec42ad) (`evidence/b94_playai.txt:18-19`).
- **ROTATION**: merges with origin kept the other lanes' identical stubs — B96's `docs/named-archive-b96-m381-rows.md` (M381, sha1 2be0cd0fd1355e78d1d835aab86313f7df7e8a79) and B99's `docs/named-archive-b99-m344-m348-m371-rows.md` (M344 70e1cfef…, M348 813a7e52…, M371 e23b859a…); B96's and B99's blocks still pushed NAMED over 250,000, so M367 (8b2aef062e247bdae45e9d3fe3d1124868d5da3a), B32 (30522a79e5626b5a799899a79e9e45d695bd36eb), M382 (571330ca9451f376f91ee5e0c447fb73bea30344) rotated VERBATIM to `docs/named-archive-b94-m367-b32-m382-rows.md` (`scripts/b94_named_rotate.py --tag ... --verify` PASS); NAMED 249,702 B.
- **REVIEW #499** (9 findings): added MU7/MU8 for the FUN_0055f650 law-table anchors + RNG guard (finding 1); divergence labeled 1-based + trace turn (2); spine m289 digests fixed to the 30-turn 60350ca38ad13e3d/dc80dd91bdec42ad pair (3); tautological anti-copy probe removed, pinned divergence is the check (4); `--mode` claim dropped (5); G0 now compares trace A==B on all four fields (6); M377 rotation reverted -> M381 table stub keeps every claim (7); P52 already `--new/--sav` no literal pipe, dismissed (8); NEXT_PROMPT rule restored compressed (9).
- **UNMODELED**: plan byte stood in for by design name Colony Pod; startup caps 3/4/5 decoded (G1) but not run; no RNG; human slot B66; no destroys in law mode. No box.
- **NEXT**: P52 DONE; next READY slice on origin/main.
## Session 354-p0 — B97: campaign regression board (sim.regress)

- **PICK**: P55/B97 READY 678a266; branch `milestone/b97`; spine §B97 first; NAMED rotated M381 -> `docs/named-archive-b97-m381-rows.md` (`b97_named_rotate.py --verify` PASS).
- **ACCEPT**: `python3 -u -m sim.regress` -> `PASS B97: 5/5 gates  digest 1bc9caf8dae6b694` (`evidence/b97_regress.txt:63`), x2 identical 70/72 s; `python3 -u scripts/b97_mutate.py` -> `RUN PASS 10 mutants, NO-OP MU9` (`evidence/b97_mutate.txt:12`): MU1 G0+G4; MU2 G1-G4; MU3 G1+G2+G4; MU4 G2+G4; MU5 G2+G4; MU6 G3; MU7 G0+G3+G4; MU8 G4; MU10 G4; MU11 G3.
- **MODEL** `sim/regresscore.py`+`sim/regress.py`+`data/regress_manifest.json`: 48 NEXT_PROMPT rung lines (span B42-B93; sha16 be03a096fc89607f) + 11-entry known_drift; accept subprocess 30 s timeout (pass 68-72 s; cap 1440 s); parses `PASS|FAIL B<n>: g/g gates [red=..] digest <hex16>`: OK exit0 digest==pin rung==entry; CHANGED digest|rung differ; FAIL nonzero/timeout/no PASS/malformed; one line/rung + SUMMARY.
- **GATES** (`evidence/b97_regress.txt`): G0 span, NEXT_PROMPT 46/48 gates, outside=B97 self, drift 11/11 (`:58`); G1 classifier 8/8 (`:59`); G2 corrupt pin CHANGED / exit-nonzero FAIL / control OK (`:60`); G3 live 48 = 37/9/2 == EXPECT_COUNTS pin, derived 0, ledger==drift, new-red caught, x2 (`:61`); G4 model digest x2 `1bc9caf8dae6b694`, live pin `fed0b5deada0e14b` (`:62`).
- **REVIEW #500** 10 findings fixed: G0 scope, live+counts pins, 46/48 gates, G3 cite, ledger eq, G4 selfcheck x2, replay stub, M381 ev cells, cmd/ev.
- **DRIFT** (678a266): B49 FAIL 3/7 c50bfc1b078fd6a3, B56 FAIL 7/8 red=G2 6a26d32e508dd282 (autosaves clobbered 12-16 by box runs; 13 vs 17 saves); CHANGED B45/B53/B58/B64/B65/B67 (digest moved; B64 30/30 after B90 = 8fb8e0cc36e7c2c7) + B60/B62/B63 superseded (B66/B68/B64).
- **UNMODELED**: settled accepts as recorded, no new pins, no other rung's evidence committed (run rewrites B49/B56/B64; restored); no box, /proc, gdb, game-binary load.
- **NEXT**: P55 DONE; next READY slice on origin/main.

## Session 354-b41 — B98: combat batch 5 — FUN_004fe310 base factor 2/3/4 + 0x6784a0-ring drop tail

- **PICK**: P56/B98 READY on origin/main; branch `milestone/b98`; spine §B98 authored first.
- **ACCEPT**: `python3 -u -m sim.combat5` -> `PASS B98: 8/8 gates  digest 2f7904f935ffe721` (`evidence/b98_combat5.txt:20`), x2 identical; `python3 -u scripts/b98_mutate.py` -> `RUN PASS 12 mutants, NO-OP MU13` (`evidence/b98_mutate.txt:15`): MU1 G0; MU2 G1; MU3 G1+G2; MU4 G1; MU5 G2; MU6 G3; MU7 G3; MU8 G4; MU9 G4; MU10 G5; MU11 G6; MU12 G7; MU13 NO-OP.
- **MODEL** `sim/combat5.py`: `bf5_detail`/`base_factor5` = exact FUN_004fe310 (clauses A/B/C, returns 2/3/4; 985b7c owner; native psi tid<0x40; 0x200000 land clause); `airdrop5` = FUN_004cf4c0 tail (legality, local_8/local_14, 8-ring scoring at 0x6784a0/0x6784c4 with injected `_rand`, flag 0x20, target move, no-base damage `+= 2*reactor` clamped `cap-1`, foreign-base capture); `febe0_5` swaps `local_20=base_factor5` and restores `C4.base_factor`.
- **CORRECTION**: B92's foreign-base damage vector (2/9/29) is the NO-BASE branch — the true body adds 2*reactor on a non-base target and captures a foreign base (damage 0); B92 `base_factor` diverged on the 985b7c rows (2/4 vs true 3). `combat4` untouched, digest pinned.
- **GATES** (`evidence/b98_combat5.txt`): G0 spans/anchors/ring/alpha pins (:3); G1 fe310 arms incl. attacker-absent (:5); G2 febe0_5 d/md/row26 (:7); G3 ring scoring (:9); G4 landing tail (:11); G5 predicates/marks (:13); G6 determinism (:15); G7 B52/B69/B76/B85/B92 `ca850e1e579de04b` (:17).
- **NAMED**: rotated `## Method that worked` (2884->388 stub, full prose block) VERBATIM to `docs/named-archive-b98-method-rows.md`; `scripts/b98_named_rotate.py --verify` PASS (`evidence/b98_named_rotate.txt:2`); NAMED 247,842 B with B98 block.
- **UNMODELED**: FUN_005832b0 road-bonus/animation/UI calls, 25-ring air-defence + b2fa0/555030 interiors, 985b7c/985ab8/985b10/985ae8 globals, CRT `_rand` stream (B83), message strings.
- **NEXT**: P56 DONE; next READY slice on origin/main.

## Session 354-b43 — B95: per-turn RNG draw schedule (sim.drawsched)

- **PICK**: P53/B95 READY; branch `milestone/b95`; spine §B95 first.
- **ACCEPT**: `python3 -u -m sim.drawsched` -> `PASS B95: 5/5 gates  digest 4969e47eb6ed5dd7` (`evidence/b95_draws.txt:34`), x2; `python3 -u scripts/b95_mutate.py` -> `RUN PASS 12 mutants, NO-OP MU13` (`evidence/b95_mutate.txt:14`): MU1 G0+G2+G4; MU2/3/9/12 G0; MU4 G1; MU5 G2-4; MU6 G3; MU7 G4; MU8/10 G2-4; MU11 G1+G2+G4.
- **BOX (n100 Wine+gdb)**: `evidence/b95_hook.gdb` bd3e8ac8332019ce (B88 8 bps + bp 0x51f554 + LCG seed log 0x625ad4); m54b_clean, smac_play --turns 12 --no-orders --no-verify --tag b95a|b95b; logs b95_gdb_a/b b16b8b2d44b1348a/f35dcbda1800b887; traces trace_b95a/b dc9fea0436b09f97/81f3801123f2cbd5; t0 305419896 + years 2151..2162 rounds 51..62; 13/13 states + 9 seeds equal, 2 pids.
- **LAW**: LCG re-seeded every round from r55 — `FUN_00625ad4(DAT_0092a380 + round*0xd)` (shard_013.c:8179, call 0x519d35): args 10376,10389.. = 9661+55*13.. (`evidence/p29_rng.txt:50`); 9 seeds law-checked (boot arg=clock ret 5804c7 + 7 chained + 1 trailing); chain reconciles 12/12.
- **TABLE crt/lcg**: 171/9, 449/6, 529/12, 583/11, 579/7, 745/11, 572/5, 663/14, 620/7, 709/5, 656/16, 816/4; totals 7092/107 (`evidence/b95_draws.txt:14-26`).
- **PITFALLS**: gdb stops on Wine SIGUSR1 (handle pass); title attach misses the boot seed -> attach when terran.exe appears; FUN_006259da is generic XOR-swap -> log 0x625ad4 only.
- **ROTATION**: M334 rotation already on origin via B97 (`docs/named-archive-b97-m334-rows.md`); our duplicate dropped; NAMED +B95.
- **REVIEW #502**: 10 findings fixed — MU11/MU12 mutants; seed key + per-boundary + ptd/src; all 9 seeds law-checked; trace sha16/TIMEHOOK printed; window 0..12; post-state + 5b0a01 UNMODELED.
- **UNMODELED**: boundary states only (no call attribution — B96); ptd from startup CRT_SRAND; round reseeds post-state not re-read; boot+load in turn 0; no replay; no box in accept.
- **NEXT**: P53 DONE; next READY slice on origin/main.


## Session 355 — round 10 prep: founding TIMING law + draw-call attribution (P58-P63)

- s354 outcome: 6 DONE. B94 playai PASS 6/6 08b19713d110adbf (evidence/b94_playai.txt:15,21,24: law foundings in loop; honest score vs forced30 3/30 & forced50 3/50, div turn 4 n_bases 20 vs 18; m289 30/30 intact at :18). B95 drawsched PASS 5/5 4969e47eb6ed5dd7 (evidence/b95_draws.txt:12-25: 13 boundary states, 12 intervals, two gdb runs; CRT 570-820 steps/turn, LCG 4-16). B96 rngattr PASS 4/4 9a4ac988e66311e2 (evidence/b96_rngattr.txt:4-9: roots turn_loop/main/ai_hub/ai_strategy; 91 consumers = 84 reachable + 7 unreachable). B97 regress PASS 5/5 1bc9caf8dae6b694 (evidence/b97_regress.txt:58-63: 48 rungs 37 OK/9 CHANGED/2 FAIL; drift 11/11 explained). B98 combat5 PASS 8/8 2f7904f935ffe721 (evidence/b98_combat5.txt:20). B99 unitscreen PASS 6/6 e97a6b4caf4dd977 (evidence/b99_unitscreen.txt:28). P0-P57 all DONE.
- s355 prep: P58/B100 sim.foundtime (b42), P59/B101 drawcalls box (b43), P60/B102 sim.rngreplay (b44), P61/B103 regress drift triage (p0), P62/B104 combat6 (b41), P63/B105 reportscreen (b46).

# Session notes archive — sessions 350-351

Rotated out of `SESSION_NOTES.md` by `scripts/session_rotate.py` to keep the hot
file readable in one context window. Same evidence file paths apply.

Older sessions: `docs/sessions/sessions-349-350.md` — the hot file cites only THIS archive, so
the chain onward lives here; without this line the older archives are orphans (s292).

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

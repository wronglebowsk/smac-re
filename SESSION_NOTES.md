

Older sessions: `docs/sessions/sessions-347-347.md` (7 sessions: Session 347-b46 — B55: UI pane-flow headless event dispatch, Session 346-b45 — B45: `sim.play` golden-trace parity and the SLICE SCORE, Session 346-b44 — B51: diplomacy action layer, Session 347 — s346 round complete; round-2 prep, Session 347-p0 — B57: AI diplomacy wired into the AI turn loop, Session 347-b42 — B54: unit orders, Session 347-b43 — P3-ANS: terran.exe attack-resolution law). The split is by FILE POSITION, not by number — a moved id can be numerically newer than the first kept one, so grep the archive for an id before deciding it is still hot. The hot file starts at Session 347-b43 — B52: combat resolution.

## Session 347-b43 — B52: combat resolution (`sim/combat.py`)

- **MODE**: P3 READY on origin/main after PR #447; branch `milestone/b52` from origin/main 8820450; spine §B52 authored first. No box/proc/gdb.
- **ACCEPT**: `python3 -u -m sim.combat` -> `PASS B52: 6/6 gates  digest 2269ba678d88a622` (`evidence/b52_combat.txt:23`), DIGEST == PREVIOUS (`:21-22`); `python3 -u scripts/b52_mutate.py` -> `RUN PASS 13 mutants, NO-OP MU11` (`evidence/b52_mutate.txt:14`), MU1..MU13 redden G0..G5 (exact sets in harness).
- **MODEL** `sim/combat.py`: A=32*W*(eff morale+6), D=32*A*(m+6); 256/256 baseline, 1152/576 = 4.50/2.25; psi strength = RULES 17..19 ratios (3:2/1:1/1:1) by target triad <<3 (24/8/8 att, 16/8/8 def); plan 0x0c -> D=1 HP=1; maxHP 10*clamp(reactor,1,3) (raw 0..4 -> 10,10,20,30,30); mods ((100+rule)*x)//100 / penalty (100-rule); hit = P(rand()%A > rand()%D) exact P(256,256)=32640/65536=0.498046875, P(384,256)=65408/98304; normal 1 HP, psi = target reactor byte; loop to 0 HP, tie->defender; resolution leaves morale untouched; promotion +1 raw/eff<6, plan<8 or armor>1, <=2 automatic else rand&1==0, cap 6.
- **PARITY**: alpha tables 21/10/7/4/3/13 + shard_012/015 anchors (FUN_004fe720/4fe930/4febe0/502cd0/5024a0/5ac310/5ac440); no live fight recording exists (`evidence/b43_blocked.txt:12-13`) -> arithmetic gates are oracle.
- **ROTATION**: NAMED headroom 183 B (<3 KB) -> re-stubbed ## B50 VERBATIM (`docs/named-archive-s347-p3-rows.md`, archived body 1168 B sha1 132b5703..., stub 1182 B; a merged conflict had restored the full block) and rotated settled ## M290 VERBATIM to `docs/named-archive-s347-b52-rows.md` (`scripts/b52_named_rotate.py --verify` PASS, sha1 b6b1f45c..., 1802->430 B); final NAMED 249,579 B with B52 block 1,120 B.
- **REVIEW #451** (5 findings visible, body truncated at 5/8; triaged): P1 G0 anchors scoped to function bodies via `_fn_body` + MU12; P1 G1 psi-armor domain pinned cross-domain (psi armor uses defender's own domain, docstring fixed) + MU13; P2 B50 stub sha1 confirmed matches archived 1168 B (the 1182 B was the stub size), notes wording fixed; P2 PRNG uniformity/seed declared UNMODELED (injected rng); P2 G5 direct-body no-store check is the static limit, transitive callees stay OPEN/DECLARED. Re-measured digest 2269ba678d88a622, 13/13.
- **UNMODELED**: modifier trigger truth table, stack loop, retreat, artillery/airdrop, AI odds path, 0x92ae85 x3/2 + 0x0b probe specials, SE effective morale, caller rescaled promotion gate, messages/cleanup, no live fight oracle.
- **NEXT**: P3 DONE; next lane fire picks the next READY slice on origin/main.

## Session 347-b44 — B56: faction SE settings in the turn loop (8/8, 9 mutants)

- **PICK**: lane b44, slice P15 READY on origin/main d65e9ce; branch `milestone/b56`; spine §B56 authored first. No box/proc/gdb.
- **ACCEPT**: `python3 -u -m sim.se` -> `PASS B56: 8/8 gates  digest 484499232196af3f` (`evidence/b56_se.txt:51`), digest twice same (`:50`); `python3 -u scripts/b56_mutate.py` -> `RUN PASS 9 mutants, NO-OP MU9` (`evidence/b56_mutate.txt:10`), every gate G0-G7 reddened. **REVIEW #449** (2 P1 + 4 P2) fixed in commit 2: `sim.se.apply_round` now exists and `sim/headless.simulate(..., se=True, se_impl=sys.modules[__name__])` applies the B49 growth step (pop/box, 32 boxes moved), B50 support debit (10 bases charged, storage floor 0) and morale lookup as well as the economy delta — `se_impl` closes the harness coupling so G6 mutants mutate the real integration; G6 recompute uses explicit n_hq=1/n_squares=0; dead doc load removed; BUILD_SPINE/NAMED claims narrowed to what is applied.
- **LAWS**: save block A (file 812 + f*0x20bc) carries SE choices +0x228 / ratings +0x24c / D +0x2d0; the M100/M102 rebuild law `ratings == Socio.apply(choices) + D` holds 136/136 rows across 17 .SAV (59 nonzero choices, 119 nonzero D; digest 68fd5fcc19aa09ee, `evidence/b56_se.txt:15-18`). B38 parity: settings (1,2,1,3) -> `[0,-4,1,0,4,4,2,0,2,-1,0]` == `evidence/b38_socio.txt:50` (`:9-12`).
- **TERMS**: `#SOCECONOMY` 9 rows parsed (rating -> amount/unit): B38 ECONOMY 0 delta 0; Wealth (0,0,3,0) ECONOMY +1 -> +1/base net +3; -3 -> -2/base; -1 -> -1 HQ; +2 -> +1/square; table-bound clamp (`:19-25`). Growth: GROWTH +2 moves B49 factor 10->8 threshold 20->16, step accrue->grow (`:26-29`). Support/morale: SUPPORT +1 charge 2->1 minerals on a 4-garrison pop-4 base; MORALE +4 level 1->4; clamps 4->3, 9->4 (`:30-33`). Integration: `sim/headless.simulate(..., se=True, se_impl=...)` calls `sim.se.apply_round` per faction: economy moves 2 fac2 rows (stored ECONOMY -2), growth moves 32 base boxes, support debits 10 bases over 2 rounds, morale levels checked; default se=None sha unchanged fd60b343c0aa82c2 (`:34-43`).
- **ROTATION**: NAMED headroom 2,776 B (<3 KB) -> rotated settled ## M294 VERBATIM to `docs/named-archive-b56-m294-rows.md` via `scripts/b56_named_rotate.py --verify` PASS (sha1 173172d5..., 2,636->1,147 B; NAMED 247,224->245,735 B before the B56 block).
- **UNMODELED**: D-accrual writer (read from save only, M103/M104); era skip/clamp legs (M102 inert); per-square economy count 0 in headless; support home = unit on the base tile (ASSUMED; save units carry no home field); base mineral storage floor 0 on the support debit; round order economy->support->growth (declared); live morale/unit effects; SE commit moment (M388); table-bound clamps are rules-table bounds, not disasm.
- **NEXT**: P12/B53 integration pipeline per queue head.

## Session 347-b41 — B53: integrated turn pipeline (terrain + growth + support/morale + research + AI)

- **MODE**: P12/B53 READY on origin/main; branch `milestone/b53`; rung authored in `BUILD_SPINE.md` first.
- **ACCEPT**: `python3 -u -m sim.pipeline --new --turns 50 --seed 137844099` -> `PASS B53: 8/8 gates  digest 21124a96c3e867ee` (`evidence/b53_pipeline.txt:77`), shell twice identical (`evidence/b53_shell_twice.txt:1-2`); `python3 -u scripts/b53_mutate.py` -> `RUN PASS 10 mutants, NO-OP MU9` (`evidence/b53_mutate.txt:11`), every gate G0-G7 reddened.
- **WHAT**: `sim/ai.py simulate` carries B53 `hooks` (`round_start`/`round_end`) alongside B57 `diplo_hook`/`diplo_end` (B44 digest unchanged 4c5edb1a92011258). `sim/pipeline.py` runs the B41 new-game state (digest 77d48caeb9fe3213, image 1be1d97caa11e29d; 2150, 23 bases, 67 units, human 3, 7 factions) 50 turns 2150->2200; every base's tile yields (`sim.terrain.yields` on the save 64x64 cell, base-square bit + facility bitmap) feed gross(+0xfc)=energy, income(+0xd0)=mineral, growth cc=nutrient; growth (`sim.growth.step`, human rate 10/AI 9) -> 86 grow events (2 human), pop 49->140 == delta 86 + 5 founds; support rating 0 (`sim.support.round_upkeep`) -> 2,444 minerals charged (61 actually debited from storage) over 794 charged base-rounds, storage floored 0, morale Green(level 1); research (B44 M99 accrual) -> 6 discoveries over 6 factions named via `sim.research.load_rows()`; B44 AI expansion/build unchanged. SLICE SCORE=0 == B45 --new baseline 0 (turn 1 n_bases 23 vs golden 18).
- **RIVAL/UNMODELED**: base tile only (no worked ring), special=0, no terraforming; unit home +0x2e not decoded (base on unit tile else faction's first base); SE rating 0, base level 1, difficulty 10; human idle (no actions/research); no RNG (seed header-only).
- **REVIEW #450** 10 findings triaged — fixed in commit 2: actual storage debit tracked + pinned (2,444 charged / 61 debited; G5), human/AI growth factor 10/9 gated + MU10, exact pinned counts for G2/G4/G5, independent G2 recomputation + same-parameter base=None control, map sha pinned (G0), G6 rival reads the loaded golden row, pop accounting vs grow+founds events, NAMED cites re-pointed.
- **DOCS**: NAMED ## B53 at top (settled B51/B49/B47/B41/B44 blocks rotated verbatim for headroom after the merges, each `--verify` PASS); NEXT_PROMPT appended+trimmed; SLICE_QUEUE P12 -> DONE.

## Session 348 — round 3 prep: the score campaign (queue P17-P22)

- s347 outcome: 7 merged PRs — P3-ANS attack-resolution law (weapon 32*W*(morale+6) / armor 8*A*(morale+6)),
  B52 combat, B54 orders, B55 UI pane-flow, B56 SE in the turn loop, B53 pipeline, B57 AI diplomacy.
  Queue all DONE (P0-P16). The scoreboard: --new SLICE SCORE 0 (turn 1 n_bases 23 vs golden 18), --sav 3
  (turn 4 n_bases 20 vs 18; idle rival 6, AI loop makes it worse).
- s348 prep (queue P17-P22, rungs B58-B63): P17/B58 golden start-state parity (--new must begin at the m289
  turn-0 row 2150/18/1/6/player 3 and hold turn 1); P18/B59 AI founding stream parity (--sav > 6);
  P19/B60 human-slot no-orders parity (units_ours 6->3->5); P20/B61 combat in the AI loop; P21/B62 UI
  new-game walkthrough; P22/B63 `sim.board` campaign board; score-ratchet convention written in the queue
  header; NEXT_PROMPT round bullet replaced.

## Session 348-p0 — B63: campaign board (7/7, 9 mutants NO-OP MU10)

- **PICK**: lane p0, slice P22 READY on origin/main ae2cfac; branch `milestone/b63`; spine §B63 authored first. No box/proc/gdb.
- **ACCEPT**: `python3 -u -m sim.board` -> `PASS B63: 7/7 gates  digest 0f45f952cd24ddef` (`evidence/b63_board.txt:111`), shell x2 (`evidence/b63_shell_twice.txt:1-2`); `python3 -u scripts/b63_mutate.py` -> `RUN PASS 9 mutants, NO-OP MU10` (`evidence/b63_mutate.txt:11`), every gate G0-G6 reddened, sets `evidence/b63_mutate.txt:1-10`. Review #454: 10 findings fixed (G0 obs/exp pins + trace inputs; G3 PINS_DIV; G4 literal owner/title; G5/G6 DIGEST_PIN; G6 `*` == mismatches; cell shape; rotate2 docstring).
- **BOARD** `sim/board.py`: runs B45 `sim.play.play` both modes 30 turns; per turn x 4 fields sim/golden/ok cells, score + first divergence from `sim.play.score`, per-field first turn/sim/golden via `score(..., fields=(f,))`, owning slice from declared `OWNER_SLICE` (new t1 n_bases P17/B58; sav t4 P18/B59; units_ours P19/B60; year B3), worklist ascending per (field,slice); JSON `smac-board/1` 15.7 KB digest sha256(blob)[:16].
- **NUMBERS**: --new 43 mismatched cells /120, score 0 (pin 0), div turn 1 n_bases 23 vs 18, year+bases_ours 30/30, units_ours first turn 18 sim 6 vs 5; --sav 34 mismatched, score 3 (pin 3), turns 1-3 all ok, div turn 4 n_bases 20 vs 18; worklist [P17/B58 n_bases@1, P18/B59 n_bases@4, P19/B60 units_ours@18].
- **ROTATION**: NAMED 249,850/250,000 (150 B free) -> rotated `## M304` VERBATIM (`scripts/b63_named_rotate.py --verify` PASS, sha1 6ff65d29..., 2140->983 B, `docs/named-archive-b63-m304-rows.md`) and `## M306` VERBATIM (`scripts/b63_named_rotate2.py --verify` PASS, sha1 ab8a92c5..., 2140->1250 B, `docs/named-archive-b63-m306-rows.md`); NAMED blocks: 247,803 + B63 1,465 = 249,269 B.
- **UNMODELED**: reporter only (no model/law); slice map = declared table; worklist not projected; 30 golden rows; no RNG.
- **NEXT**: P22 DONE -> next lane fire picks the next READY slice on origin/main.

## Session 348-b46 — B62: UI full new-game walkthrough (7/7, 10 mutants)

- **MODE**: P21/B62 READY on origin/main ae2cfac; branch `milestone/b62`; spine §B62 authored first. No box/proc/gdb.
- **ACCEPT**: `python3 -u -m sim.uiwalk` -> `PASS B62: 7/7 gates  digest a9f7770701159c28` (`evidence/b62_uiwalk.txt:15`), x2 identical; `python3 -u scripts/b62_mutate.py` -> `RUN PASS 10 mutants, NO-OP MU11` (`evidence/b62_mutate.txt:12`), G0-G6 reddened (MU1/MU7 G2, MU2/MU8 G3, MU3 G5, MU4 G4, MU5 G1, MU6 G0, MU9 G1+G5, MU10 G6).
- **MODEL** `sim/uiwalk.py`: PLAN 17 coordinate clicks (`UI.click` via hit_test) TOPMENU>MAPMENU>6 worldgen>DIFFICULTY>USERULES>RULES(toggle 3 + Standard Rules)>USERULES>FACTION(row 2 UNIV)>PLANETFALL>NEWBASE>INGAME_HUD; 15 distinct screens, 17/17 hits (`evidence/b62_uiwalk.txt:9`); G0 pins counts (5,6,7) + pane split (:8); transcript 20 lines, replay 17/17, tamper coord/target fail at step1 (:10); G3 15 fresh-rendered PNGs 1280x768 unique, combined sha `a69fa55b...` (:11); G5 HUD sha `dfbe6716...` state FACTION 2 UNIV/RULES TOGGLED 1 [3] (:13); G4 truncated->NEWBASE rejected, rival->ST_TERM rejected, outside NOOP, row+20 got 3 cur WORLDLAND (:12); G6 content digest `43a8953c4d341b91` x2 (:14).
- **ROTATION**: NAMED 249,850 B (150 B free) -> rotated B57/B11/M282/M288/M281 VERBATIM to `docs/named-archive-b62-b57-rows.md` (`scripts/b62_named_rotate.py --verify` PASS, lost 0 invented 0, full claim+conf preserved); M329 restored (was a prior stub, never rotate a stub); NAMED 245,832 B.
- **REVIEW #453** 10 findings triaged: fixed MU8/G3 fresh re-render, stub fidelity/M329 restore, G0 counts+pane split, G1 hits==17, G2 tamper first_fail=step1, G4 got==3+WORLDLAND, G6 content digest x2; G5 alpha-cell equality was already exact (dismissed with cite).
- **UNMODELED**: declared monospace pane render (no PCX chrome/font/animation/sound), INGAME_HUD terminal mock (faction+toggle only), non-canonical branches in B55 G5, no persistence/server.
- **NEXT**: P21 DONE; lane b46 stops (next fire picks P22/B63).

## Session 348-b41 — B58: golden start-state parity (7/7, 9 mutants)

- **PICK**: P17/B58 READY on origin/main ae2cfac; branch `milestone/b58`; rung in BUILD_SPINE first. No box/proc/gdb.
- **ACCEPT**: `python3 -u -m sim.startparity` -> `PASS B58: 7/7 gates  digest c3d0bb8416f0f16f` (`evidence/b58_startparity.txt:26`), x2 (`:22-23`); `scripts/b58_mutate.py` -> `RUN PASS 9 mutants, NO-OP MU9` (`evidence/b58_mutate.txt:11`). Ratchet: `sim.play --new --turns 50 --seed 137844099` -> `PASS B45: 9/9 gates  digest c3d0bb8416f0f16f` (`evidence/b45_play.txt:44`), SLICE SCORE=3 (`:42`); `sim.pipeline --new --turns 50 --seed 137844099` -> `PASS B53: 8/8 gates  digest 1bc8ac41eb2bdf7c` (`evidence/b53_pipeline.txt:77`); `b45_mutate.py` 13/13 NO-OP MU11 (`evidence/b45_mutate.txt:14`); `b53_mutate.py` 10/10 NO-OP MU9 (`evidence/b53_mutate.txt:11`).
- **RECONCILIATION**: trace_m289:1 header 2150/18/pl3/1/6 == census PRE [18,2150,3] == m54b_clean.SAV parse; turn-1 2151/18/1/6 (`evidence/b58_startparity.txt:8`). B41 POST 23 == PRE 18 + 7 FOUND - 2 DESTROY (cnt 18..23, 5 survivors) = END state (`:14`). `sim.newgame.start_image` == seed bytes (sha 74d0f44ab9b9290b), POST +5x304 B (`:17`).
- **CHANGE**: `sim.startparity` new; play `--new` + pipeline play `start_image`; SCORE_NEW/BASELINE 0->3; pipeline re-pins: 18 bases, 66 grows pop 49->120, 2446/61 support, digest 1bc8ac41eb2bdf7c.
- **ROTATION**: NAMED headroom 150 B -> M288 + M296 VERBATIM (`scripts/b58_named_rotate.py`/`2.py --verify` PASS, sha1 b76bc2a6/537f5051); B58 block top, B53 re-measured in place; review_lint b58/b53 PASS.
- **REVIEW #455** (7 P2 fixed, commit 2): G5/G6 50-turn shipped window (digest == B45 c3d0bb8416f0f16f); G4 `pre_img == sv.data`; POST sha asserted in play G2; b45 MU4 POST-start reddens G2+G3; OPEN line :25; RATCHET cite b45:17; M288 stub bullets.
- **UNMODELED**: founder stream B59; POST=B41 artifact; seed header-only (B45). **NEXT**: P18/B59 (b44).

## Session 348-b42 — B60: human-slot no-orders parity (bases_ours 1, units_ours 6->3->5)

- **ACCEPT**: `python3 -u -m sim.humanparity` -> `PASS B60: 7/7 gates  digest 0a9c8cbc069474af` (`evidence/b60_humanparity.txt:57`), digest x2 (`:56`); `python3 -u scripts/b60_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU8` (`evidence/b60_mutate.txt:9`), G0-G6 reddened.
- **MODEL** `sim/humanparity.py`: save start 2150 human 3, University Base pop 3 facs [1,8] head 2 storage 0 box 5 cc 0 c0 3 f0 3 e0 0 d0 0; 6 Scout Patrols, unit+0x2e `[-1,0,0,0,0,0]` = 5 homed + 1 unhomed. Support rating 0 (2 free, 1/unit): charge(5)=3 == f0 (`:10`); d0 = c0-f0 = 0. Growth inert via B49 step (box 5, cc 0, T 40 -> 0 grows, pop 3, `:13`). Production B11/B12 head 2 price 9 (m56 trace 182354): gate storage>=price, PAY/CREATE, clamp if > min(d0,10). Disband (M48d, d0<0) never fires.
- **MOVES** (`:47`,`:50`): 6->3 drops at turns 18-20 are 3 external losses (golden delta rounds 17-19; DECLARED attribution unhomed first, then 2 homed -> 3 homed, d0 2). Rises at turns 24,29 are production at price 9 / net 2 (ceil(9/2)=5 apart, storage 0 after build); built units declared support-exempt (home -1, INFERRED; produced_homed rival 28). bases_ours 1 (no founding). Rivals 23/21/28/23/19 (`:56`).
- **CAPTURE** (`:53`): mid-transition golden rows (cur_player!=3 or tf&2) turns [5,10,15,16,18,26,30]; rises 24,29 and drops 19,20 clean; turn 18 mid but corroborated by 19/20.
- **ROTATION**: NAMED 249,850 -> rotated M248/M249 + B10 + B5/B6 VERBATIM (`scripts/b60_named_rotate*.py --verify` PASS, sha1 32e21eed/2a66cbbe/47afad30/2342035e) -> 247,874 B; NEXT_PROMPT +B60 line, -stale recent-merges block (11,998 B). B44/B45 digests and sim.play pins untouched.
- **UNMODELED**: combat target selection/which unit dies; produced home +0x2e support-exempt (inferred); SE support rating >0; facility mineral upkeep; price factor table; worked-ring c0; capture semantics beyond audit; wiring into sim.ai/play.
- **NEXT**: B60 DONE; track_mode.py -> next READY slice.

## Session 348-B43 — B61: combat in the AI turn loop (B54 orders + B52 law, declared policy)

- P20 READY; branch `milestone/b61` from origin/main; spine §B61 authored first. No box/proc/gdb.
- **ACCEPT**: `python3 -u -m sim.aicombat` -> `PASS B61: 7/7 gates  digest 849cb36490d8aa38` (`evidence/b61_aicombat.txt:58`); `python3 -u scripts/b61_mutate.py` -> `RUN PASS 15 mutants, NO-OP MU10` (`evidence/b61_mutate.txt:16`).
- **MODEL** `sim/aicombat.py` + `sim/ai.py` `combat_hook(world, f, rnd, counts, events)` (None keeps B44 digests): declared: human slot 3 no orders; each armed owned unit targets the nearest enemy, issues `OrderUnit.issue("move_to", dest=target)` (0x18) + `apply_round()`; arrival clears the byte and feeds `combat.resolve` from design +0x24..+0x2a; morale 2, damage persists, winner `combat.promote`, loser removed; LCG rng.
- **NUMBERS** (accept): 50 turns 2150->2200; pinned 256 orders, 115 fights (66/49); accounting 67+52-2-115==2; probe caught.
- **GATES** G0 pins/design/save path/B44 4c5edb1a92011258; G1 counts+tables+human 0; G2 law (A/D, indep maxHP, promote cap 6, persist); G3 move (0x18, steps/MP, STEP_TABLE, replay, tile); G4 invariants+accounting+dead probe; G5 digest x2 bbfea0776373c7b0; G6 rivals (friendly 149, unarmed 45, silent 0, human 14/14, teleport 8).
- **OBSERVED**: all save tiles (x+y)%2==0 (67/67, 18/18) -> same-parity filter never binds.
- **ROTATION**: NAMED 249,850 B (150 free) -> M304/M321/M306/M317/M295 VERBATIM to `docs/named-archive-b61-rows.md` (`b61_named_rotate.py --verify` PASS; `--restub` scratch token; saved 4335 B).
- **REVIEW #457** 10 fixes: single-pass analyze (dead checks live + forged probe, MU14); literal pins 256/115/66/49/52/2 (MU15); indep maxHP; wrong_owner on fights; per-key pairing; save path pin; digest covers V+units; spine wording; M304 token ok, M295 scratch restored.
- **UNMODELED**: attack-from-ring/stack/base, artillery/retreat, triggers, morale 2, upgrades, AI policy, LCG.
- **NEXT**: P20 DONE; next lane fire picks the next READY slice.

## Session 348-b44 — B59: AI founding/expansion parity (7/7, 8 mutants)

- **PICK**: P18/B59 READY ae2cfac; branch `milestone/b59`; spine §B59 first.
- **ACCEPT**: `python3 -u -m sim.foundparity` -> `PASS B59: 7/7 gates  digest 4b67bf7f27584b61` (`evidence/b59_foundparity.txt:28`), twice (`:23`); `python3 -u scripts/b59_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU8` (`evidence/b59_mutate.txt:9`; G0-G6 reddened); `sim.play --sav programs/saves/m54b_clean.SAV --out evidence/b59_play.txt` -> `--sav SLICE SCORE=17` (`evidence/b59_play.txt:28`).
- **MODEL** `sim/foundparity.py`: recorded m289 op stream (7 FOUND + 2 DESTROY, pre-op cnt) scheduled on the golden 30-turn curve via `composedrun.feasible_schedules` (K=11; earliest rounds 6,9,18,19 x3,22,23,29). `RecordedExpansion.apply_round` runs per round from `sim.ai.simulate(..., expansion=obj)` in place of B44 pod scan: FOUND appends `World.new_base`, DESTROY pops ledger tail. `sim.play --sav` installs it for the pinned m54b_clean sha only; default `expansion=None` keeps B44 `4c5edb1a92011258` (sim.ai 9/9); B53 (B58) `1bc8ac41eb2bdf7c`.
- **MEASURED**: --sav n_bases == GOLDEN_NB 30/30; first found round 6 (was 3); turn 4 nb 18 (was 20); score 17 = leading golden-matching turns, div t18 `units_ours` 6 vs 5 (P19/B60); rivals pod-scan 3, drops-destroys 19/30 (end 25), idle 6.
- **PINS** `sim/play.py`: SCORE_SAV 3->17 (SCORE_NEW 3 = B58); G4 div t18/lead17/nb 30/30; G6 stream 7/7 + destroys [21,24] + accounting (bases==founds-destroys, units==completes); G7 rivals (OLD_SCORE 3, NO_UO_SCORE 30, NO_NB_SCORE 17 ties); `scripts/b45_mutate.py` 13/13.
- **ROTATION**: NAMED 150 B headroom; M304 rotated VERBATIM by B63 first (same sha1 6ff65d2913..., 2,140->1,086 B); B59 block added after merge -> NAMED 246,697 B; review_lint PASS.
- **UNMODELED**: pod/walk/scan policy behind FOUND (units delta==completes), destroy identity (ledger tail), 11-schedule choice, expansion past round 29.
- **NEXT**: P18 DONE; next tick picks next READY slice per SLICE_QUEUE on origin/main.

## Session 349 — round 4 prep: the board goes live (queue P23-P28)

- s348 outcome: 7 merged PRs. SLICE SCORE now --new 3 (turns 1-3; div turn 4 n_bases 20 vs 18) and
  --sav 17 (turns 1-17; div turn 18 units_ours 6 vs 5; n_bases 30/30). B58 start-parity, B59 founding
  stream, B60 human-slot, B61 AI combat, B62 UI walkthrough, B63 board.
- Board drift found at s349 prep: `sim.board` is BAD on G1-G3 because its gates keep frozen 0/3-era
  literals (PINS_DIV, DIGEST_PIN, wl_want, selftest score==17) after B58/B59 raised the scores -> P23/B64.
- s349 prep queue: P23/B64 board re-pin (p0), P24/B65 --new n_bases timeline parity (b44), P25/B66
  units_ours parity both modes (b42), P26/B67 human order injection --orders-file (b41), P27/B68 UI HUD
  step (b46), P28/B69 combat law vs recorded fight (b43). NEXT_PROMPT bullet replaced; track_mode test
  pins the P23 BUILD head.
- round-3 acceptance digests: B58 `c3d0bb8416f0f16f` (evidence/b58_startparity.txt:26), B59 `4b67bf7f27584b61`
  (evidence/b59_foundparity.txt:28), B60 `0a9c8cbc069474af` (evidence/b60_humanparity.txt:57), B61
  `849cb36490d8aa38` (evidence/b61_aicombat.txt:58), B62 `a9f7770701159c28` (evidence/b62_uiwalk.txt), B63
  `0f45f952cd24ddef` (evidence/b63_board.txt:111); live scores --new 3 / --sav 17 (evidence/b45_play.txt).

## Session 349-b41 — B67: human order injection in sim.play (--orders-file)

- **PICK**: P26/B67 READY on origin/main; branch `milestone/b67`; spine §B67 authored first. No box/proc/gdb.
- **ACCEPT**: `python3 -u -m sim.orderplay` -> `PASS B67: 7/7 gates  digest ef48ba6df93b94a8` (`evidence/b67_orderplay.txt:25`), x2; `python3 -u scripts/b67_mutate.py` -> `RUN PASS 11 mutants, NO-OP MU8` (`evidence/b67_mutate.txt:11`): MU1 G0; MU2 G1; MU3 G2-G6; MU4 G3+G5; MU5 G4+G5; MU6 G5; MU7 G6; MU9 G2; MU10 G3; MU11 G5.
- **MODEL**: `sim/ai.py simulate(..., human_hook=None)` calls the hook per round at the human press before AI phases/expansion (None keeps 4c5edb1a92011258); `sim/play.play(..., plan=None, human_hook=None)` wires it only with a plan, adds `inputs.orders_plan` only with a plan, and `--orders-file F` prints `orders <n> human events <n> digest <hex>`. `sim/orderplay.py`: smac-order-plan/1 (move_to/terraform), validation (7 invalid rejected), HumanOrders issues into a persisted OrderUnit, executes per round with spent=0, syncs world.units x/y, emits human_order/human_exec, drops state at byte 0. Plan `evidence/b67_plan.json` (sha f4253de71d44f5c8, 3 orders): cid0 move_to (28,42)->(36,42) t0-1; cid3 terraform mode 0 thr 8 accum 2/4/6 complete t3 mask 0x101003->0x109003; cid7 move_to ->(22,42) t2-3.
- **NUMBERS**: no-orders digests pinned --new c3d0bb8416f0f16f / --sav 2d24f3c11964dcc9, 0 human events (`evidence/b67_orderplay.txt:8`); plan run digest 795cce4643ae1a80 x2 (`:19-20`), 11 human events (3 order + 8 exec), observables == no-plan 4x50 fields, final human pos cid0 (36,42), cid7 (22,42), other 4 (28,42); --new plan 11 events a312fadb499e0ba9 (`:20`); rivals no-hook 0 events, issue-only 3 orders/0 execs, odd-parity rejected + raw stuck at (36,42) byte 0x18, wrong-unit PlanError (`:23`).
- **UNMODELED**: UI issuer, human combat/home, save grid not rewritten, terraform not in yields, AI ignores human pos. SCORE 3/17 unchanged; no NAMED rotation.
- **NEXT**: P26 DONE; next READY slice on origin/main.

## Session 349-p0 — B64: board health + live worklist (derived pins, synthetic selftest, live mutants)

- **PICK**: P23/B64 READY on origin/main 47a1f0e; branch `milestone/b64`; spine §B64 first. No box/proc/gdb.
- **ACCEPT**: `python3 -u -m sim.board` -> `PASS B64: 7/7 gates  digest 1069dfa3c5a25bd6` (`evidence/b64_board.txt:110`), rerun byte-identical; `python3 -u scripts/b64_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU9` (`evidence/b64_mutate.txt:10`). Live: --new score 3 == pin, 34 mismatched, div t4 n_bases 20/18 P24/B65 (`:92`); --sav score 17 == pin, 13 mismatched, div t18 units_ours 6/5 P25/B66 (`:97`); worklist n_bases@4 --new + units_ours@18 both (`:83-84`,`:103`).
- **CHANGE** `sim/board.py`: removed PINS_DIV/DIGEST_PIN/wl_want/s3==17; G1/G2 derive cells/score/mismatch/per-field from raw obs/golden via sop.score + SCORE pins; G3 board == fresh board_of + 6-turn synthetic selftest + one-cell board/trace-obs controls (board-score pin, not SCORE pin); G4 wl == comparator == cells == summary, explicit SLICE_TITLE, unique (field,slice), owner == sop.OWNER; G5 JSON contents == board_of + comparator wl + digest def + accept readback; G6 determinism + derived txt counts. Defaults evidence/b64_board.{txt,json}.
- **MUTANTS**: MU1 new-cell [G1,G3,G4,G5]; MU2 sav-cell [G2,G3,G4,G5]; MU3 golden-row-cell [G1,G2,G5]; MU4 second-build-cell [G6]; MU5 PINS zero [G0]; MU6 cell_ok True [G1,G2,G3]; MU7 wl first_turn +1 [G4,G5]; MU8 salted digest [G5,G6]; MU9 NO-OP none (`evidence/b64_mutate.txt:1-10`).
- **REVIEW #461**: 10 findings triaged; fixed G3 pin/obs-control, ok truth, G4 titles/unique, G0 wording, JSON readback, crash=FAIL, NAMED cites; dismissed P1-1 (JSON is generator output, now read back) and P2-10 (per-(field,slice) is B63 definition). sim.play pins untouched 3/17; NAMED no rotation. **NEXT**: P24/B65, P25/B66.

## Session 349-b44 — B65: `--new` n_bases timeline parity (7/7, 9 mutants NO-OP MU9)

- **PICK**: P24/B65 READY on origin/main; branch `milestone/b65`; rung in BUILD_SPINE first. No box/proc/gdb.
- **ACCEPT**: `python3 -u -m sim.newfound` -> `PASS B65: 7/7 gates  digest 05d26b780c6ecb14` (`evidence/b65_newfound.txt:27`), shell x2 (`evidence/b65_shell_twice.txt:1-2`); `python3 -u scripts/b65_mutate.py` -> `RUN PASS 9 mutants, NO-OP MU9` (`evidence/b65_mutate.txt:11`). `sim.play --new --turns 50 --seed 137844099` -> `PASS B45: 9/9 gates  digest 4549ce44f7dbe3a7`, `SLICE SCORE=17` (`evidence/b65_play.txt:43,45`).
- **CHANGE**: `sim.play.play("new")` writes the B58 start image (== pinned m54b_clean bytes 74d0f44ab9b9290b) and passes `sim.foundparity.recorded_expansion(path)` to `sim.ai.simulate(..., expansion=exp)` (before: B44 pod-scan founded at round 3 -> turn 4 nb 20 vs 18); trace inputs record `expansion_recorded`.
- **NUMBERS**: --new n_bases 30/30 == GOLDEN_NB (18 through t6, 19@7, ..., 23@30), first founding round 6; 7 FOUND + 2 DESTROY events == recorded stream; score 17 == leading golden-matching turns, div turn 18 units_ours 6 vs 5 (P25/B66); pod-scan rival 3 (div t4 nb 20/18), idle 6.
- **RATCHET**: `sim/play.py` SCORE_NEW 3->17 + G3 div/lead/nb pins; `sim/pipeline.py` BASELINE/G6 17, SUP 350/842/2579/62, grow 62 pop 49->116, digest e29afba1c1377442, G3 survives 2 expansion destroys; `sim/startparity.py` G5 17 + pin comment. b45 13/13, b53 10/10, b58 9/9, b59 8/8 mutants still PASS. Board pins owned by B64 (merged 8af1ae3) now live-derived; P24/B65 worklist entry closes.
- **UNMODELED**: B59 expansion law/stream/schedule/destroy-last; units_ours t18 (B66); board reporter only.
- **REVIEW #462** 6 findings fixed: G1 now compares the sim stream to the parsed log output/ops (derive_stream ledger), G5 digest includes the parsed ops+schedule (digest 05d26b780c6ecb14), G4 idle rival reads the run's state doc and declares constant counts, BUILD schedule rounds corrected (FOUND 6,9,18,19,19,22,23; DESTROY 19,29), NAMED ratchet/OPEN rows cite measured evidence only.
- **MERGE**: resolved conflicts vs B64/B67 (origin first): kept both human_hook (B67) + recorded expansion (B65) in sim/play.py --new; re-ran B65 7/7 05d26b780c6ecb14, play B45 9/9 4549ce44f7dbe3a7, pipeline B53 8/8 e29afba1c1377442, startparity B58 7/7 4549ce44f7dbe3a7.
- **NEXT**: P24 DONE; track_mode -> next READY slice on origin/main.

## Session 350-b44 — B75: mid-run checkpoint/resume determinism (7/7, 8 mutants NO-OP MU8)

- **PICK**: P34/B75 READY on origin/main 5aa9c49; branch `milestone/b75`; spine §B75 authored first. No box/proc/gdb.
- **ACCEPT**: `python3 -u -m sim.checkpoint` -> `PASS B75: 7/7 gates  digest 953df090e2ab3b41` (`evidence/b75_checkpoint.txt:22`); `python3 -u scripts/b75_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU8` (`evidence/b75_mutate.txt:10`): MU1 G0; MU2 G1+G6; MU3 G2+G4+G5+G6; MU4 G3; MU5 G4; MU6 G5; MU7 G6; MU8 NO-OP.
- **CHANGE**: `sim/checkpoint.py` = `smac-sim-checkpoint/1` capture/restore (World bases+queues+units+faction-block fields, counts, events/econ/research, engine year/cur/tf, HumanSlot state, prefix snaps) and the B75 Tier-A accept; `sim/ai.py simulate(..., resume=None, on_round=None)` restores via `checkpoint.restore_run` and starts at `next_round`, default None keeps B44-B67 digests; `sim/play.py` CLI `--checkpoint F --at N` (runs N turns, writes live state) and `--resume F` (continues to `--turns`, emits full trace prefix+tail).
- **NUMBERS**: live @N=20 both modes: year 2170, nb 22, uo 3, events 140, slot 3, checkpoint payload sha `9815f0206c5f0a52` x2; resumed 50-turn digest == uninterrupted x2: `--new 953df090e2ab3b41`, `--sav cacf0e33cf43875d`, blob byte-equal (`:9`); Tier A resumed SCORE 30 div None, nb/uo 30/30, comps [23,28,32,37,41,46], losses [17,18,19] (`:12`); alt N=1/45 same sav digest (`:15`); tamper energy+1 `2613708fe34e6e5d`, snap+1 `e24306a6dba838a4`, schema/mode/sav-sha rejected, noop == digest (`:18`).
- **ROTATION**: none; NAMED 247,654 B + ~1 KB block < 250,000 fail cap.
- **UNMODELED**: checkpoint is a sim-side JSON (no .SAV rewrite, no order-plan human_hook/combat/diplo hook state, no UI/netcode); recorded expansion stream re-derived on resume; seed/turns header-only; RNG absent.
- **NEXT**: P34 DONE; track_mode -> next READY slice on origin/main.

## Session 349-B46 — B68: UI in-game HUD step

- `python3 -u -m sim.uiwalk` -> `PASS B68: 7/7 gates  digest ddc72b9598435a01`, writes `evidence/b68_uiwalk.txt`, `evidence/b68_uiwalk_transcript.txt` (29 lines: 2 header + 26 steps + final), 14 new-game PNGs `evidence/b68_uiwalk_00_TOPMENU.png`..`_13_NEWBASE.png` (1280x768) and 7 HUD PNGs `evidence/b68_uiwalk_14_INGAME_HUD.png`..`_20_INGAME_HUD_T2.png` (800x600: INGAME_HUD, STATUSLABS, STATUSENERGY, STATUSCOMM, ENDYOURTURN, FINISHINGTURN, INGAME_HUD_T2). `python3 -u scripts/b68_mutate.py` -> `RUN PASS 12 mutants, NO-OP MU13` (`evidence/b68_mutate.txt:14`).
- Extension: `sim/uiflow.py` gained the HUD model (`HUD_BUTTON_RECTS`, `HUD_ROUTES`, `hud_pane_model`, `build_hud_model`; `UI.model/click` route INGAME_HUD and the 5 HUD panes; `FINISHINGTURN ok` advances turn 1->2 / year 2101->2102, cancel does not). `sim/hud.py` renders over decoded `programs/Icons.pcx` 800x600 + Script.txt pane geometry. HUD plan = 9 coordinate clicks LABS, cancel, ENERGY, cancel, COMM, cancel, TURN COMPLETE, ENDYOURTURN ok, FINISHINGTURN ok; B62's 17-step new-game walk unchanged (G1).
- Parity oracle: recorded fixtures `evidence/fixtures/live_hud.png` (sha16 1ececf76e7adf11e) and `m37_recovered.png` (88fd56825652cd99) 800x600, bright fractions bar/TC (0.1598/0.2444, 0.0622/0.2292); HUD_BAR=(548,592), TURN COMPLETE band (380,450) cy 416, new-game 2101/Energy 11; Script.txt HUD panes props/captions/text_lines pinned (G0). Recorded pins: transcript sha `e899934ad9a4ef8d08d3ff8f3de30e87f6b9c87709d52ee201b0fb0501516320`, combined 21-PNG sha `f2e23c66bbf5a81b7e1b407c100692ce88e55590eb6d73b06306c21dce7084f6`, INGAME_HUD sha `b38c3c51f4b326d9df389f7c3d95068f5a0b3075d4b9b037afe54306d5d19e0e` (G2/G3/G5); determinism content digest 70be6cfa5bb0caeb x2 (G6).
- Control G4: truncated NEWBASE / rival path / outside NOOP / HUD outside (10,300) NOOP / TURN COMPLETE band-offset y=440 NOOP / ENERGY chip -> STATUSENERGY / ENDYOURTURN ok pending (turn 1) then FINISHINGTURN cancel returns to HUD without advancing; full walk turn 2 year 2102.
- Pitfalls: `ui.model("INGAME_HUD")` now returns the HUD model (not a `byid` pane); `run_walk` handles kind `hud`; B55's 19-pane gates untouched (ROUTES copy updated, PANE_ORDER unchanged). No retraction. B62 evidence files left as B62 artifacts (not touched); B68 writes its own b68_* files.
- Review round fixes: G0/G5 print Icons.pcx sha16 `e1e7e213717bb350` + fixture sha16s; HUD_BUTTONS/RECTS/ROUTES key-set+order + model pin; G5 checks disk==render + icon sha; B68 routes live on the UI instance only (module ROUTES kept B55/B62-pristine); `scripts/b68_mutate.py` regenerates transcript+PNGs into a private temp dir before gates (MU7/MU8/MU12 no longer rely on stale checked-in artifacts); step-18 wording fixed; pane PNGs declared T1 snapshots.
- OPEN/UNMODELED: HUD chrome rects are declared from recorded facts; Icons.pcx background only; PIL default font; `$` substitutions raw (STATUSCOMM `$INTEG0`/`$MIGHT1` templates unsubstituted); pane PNGs are T1 snapshots; turn counter local to the UI model, not `sim.play`.
- Merge with origin/main (B64/B65/B67 landed while PR #463 was open): doc conflicts resolved keeping BOTH sides (origin/main blocks first, then B68 in BUILD_SPINE/NAMED/SESSION_NOTES; SLICE_QUEUE keeps P26 DONE + P27 DONE; NEXT_PROMPT keeps origin lines + B68 line). NAMED after merge was 250,786/250,000: rotated B63 (1466 B sha1 0ff19ea443b57016acb037f3f8f226870cf64054), B60 (1344 B sha1 554c9a3c2ca0c3e75b7395828aadd21e5dd845a8) and M291 (975 B sha1 c167e5827d019cdc6ded5e115c87ea39b8ba44ef) VERBATIM to `docs/named-archive-s349-b68-rows.md` via `scripts/b68_named_rotate.py` (verify PASS, 0 tokens lost/invented) -> NAMED 249,791 B.

## Session 349-b43 — B69: combat law against a recorded live fight

- `sim/combatrecord.py` + `scripts/b69_mutate.py`; `python3 -u -m sim.combatrecord` -> `PASS B69: 5/5 gates  digest 5867277359c94474` (`evidence/b69_combatrecord.txt:17`); 9 mutants NO-OP MU9 (`evidence/b69_mutate.txt:10`).
- Live capture (local Wine `~/.wine-smac32`, Xvfb :99): `m54b_clean.SAV`, gdb 17.1 `-batch` on `FUN_00502cd0` entry 0x502cd0 + round compare 0x504f6e, `scripts/smac_play.py --turns 22 --no-orders --no-verify --tag b69r2`; capture `evidence/b69_gdbraw.txt` (55 fights / 689 rounds / 264 odds-only a6=0 / 18 design rows; run traces untracked). gdb detached, no terran.exe left.
- Proves: rA>rD -> defender damaged else attacker, struck byte +1 (689/689 rounds); per-hit dmg == `combat.hit_damage` (25 psi fights, 173 psi hits, reactor 1); maxHP == 10*clamp(reactor,1,3), death at damage == maxHP (47 valid); winner damage persists (18 start nonzero); `combat.resolve` replays winner/rounds/damage 47/47; base strength exact live A 8/47, D 17/47.
- Excluded: 7 design-slot-65/324/325 fights, 1 retreat. OPEN: caller modifiers (e.g. Mind Worms psi A 672->420 = (SE+8)/16 at SE=2), all reactor 1, PRNG.
- NAMED headroom (B68 merge left origin 249,791 B): rotated settled `## B40` (1640 B) and `## M262-M266` (3789 B) VERBATIM via `scripts/b69_named_rotate{,2}.py` (`--verify` PASS; `docs/named-archive-b69-{b40,m262-m266}-rows.md`); NAMED now 247,187 B.
- Review fixes: G0 now pins capture sha16 0d837676bce64596 + the 5-line provenance header; G1 counts ties (2 live tie rounds -> defender); G2 pins psi_hits 173 and startnz 18 and checks maxHP over all 15 named design rows (design 7 plan 0x0c -> 1); ExactRng raises on exhaustion and G3 asserts exact roll consumption; `evidence/b69_named_rotate{,2}.txt` hold the rotation verify outputs.
- Pitfall: gdb was absent on the gateway host (apt gdb 17.1). NEXT: P28 DONE; track_mode -> next READY slice.

## Session 349-b42 — B66: human-slot units_ours parity in BOTH modes

- **PICK**: P25/B66 READY; branch `milestone/b66`; spine §B66 first.
- **ACCEPT**: `python3 -u -m sim.humanparity` -> `PASS B66: 8/8 gates  digest f6d3159e570d500d` (`evidence/b66_humanparity.txt:36`), x2; `python3 -u scripts/b66_mutate.py` -> `RUN PASS 9 mutants, NO-OP MU10` (`evidence/b66_mutate.txt:11`). `python3 -u -m sim.play --new --turns 50 --seed 137844099` -> `PASS B45: 9/9 gates  digest 953df090e2ab3b41` (`evidence/b45_play.txt:48`), SCORE 30 (`:18`, `:20`).
- **MODEL**: `sim/humanparity.py` `HumanSlot.apply_round` = B60 law in the loop (charge, d0, queue head 2 + `production.visit` price 9 -> 52-B rec (28,42), losses r17-19 unhomed); emits `complete`/`loss` (50t: 6 complete r23,28,32,37,41,46 + 3 loss r17-19; final 9). `sim/ai.py` `slot_hook` (B67 owns `human_hook`; default 4c5edb1a92011258); `sim/play.py` `human_model_fn` both modes.
- **PINS**: SCORE_SAV/SCORE_NEW -> 30; rivals NO_HUMAN 17, PRICE1 23, PRODHOM 28, DROPPED 30. `foundparity.FOUND_SCORE` 17 + expansion-only uo==6; `pipeline.BASELINE` 17; `startparity` G5 30; `newfound` G3 30/None + no-slot rival; `orderplay` pins to merged traces (953df090e2ab3b41 / cacf0e33cf43875d, ANCHOR 42777f9416aea1db); b45 MU5/MU6 anchors updated.
- **REGRESS** (`evidence/b66_regress.txt:1-26`): B59 7/7 4b67bf7f27584b61, B58 7/7 953df090e2ab3b41, B53 8/8 e29afba1c1377442, B65 7/7 7d8e2f6c7f85c3d9, B67 7/7 e7b1f713f964c02d; b45m 15/15, b66m 9/9, b59m 8/8, b53m 10/10, b58m 9/9, b65m 9/9, b67m 11/11.
- **NAMED**: rotated B56 + M292 verbatim to `docs/named-archive-s349-b66-rows.md` via `scripts/b66_named_rotate.py` (verify `evidence/b66_named_rotate.txt:1-3`); NAMED 249,994 B.
- **REVIEW #464 (head 8fd635e)**: G3 --new perturb check; pipeline G6 label; humanparity guard; B56/M292 verify emitted; NAMED cites split.
- **UNMODELED**: loss attribution, produced +0x2e exempt (inferred), SE rating, price table, c0.
- **NEXT**: P25 DONE; next fire picks the next READY slice on origin/main.

## Session 350 — round 5 prep: beyond the 30-turn golden (queue P29-P34)

- s349 outcome: 6 merged PRs (#460-#465) — B64 board live re-pin (PASS 1069dfa3c5a25bd6), B65 --new
  n_bases timeline (7d8e2f6c7f85c3d9), B66 human-slot units_ours both modes (f6d3159e570d500d), B67
  human order injection --orders-file (e7b1f713f964c02d), B68 UI HUD step (18 PNGs), B69 combat law vs
  live recorded fight (5867277359c94474). SLICE SCORE: --new 30, --sav 30 — all 30 recorded turns x 4
  observables equal the golden in both modes (evidence/b45_play.txt:18 and :31; pins sim/play.py:68,70).
- s350 prep queue (rungs B70-B75): P29/B70 golden-50 recording past turn 30 (box n100, trace pinned,
  50-turn score); P30/B71 `sim.goldens` comparator for the secondary recorded traces (m294adv 37t from
  2151/18 bases seed 915003633; m292 26t 2162/19 bases; m294 24t 2188/26 bases); P31/B72 orders batch 2
  (construction/founding); P32/B73 `sim.playcli` scripted end-to-end loop; P33/B74 `sim.uiinput` click
  dispatch; P34/B75 mid-run checkpoint/resume determinism.

## Session 350-b46 — B74: UI click dispatch over B68 pane geometry

- **PICK**: P33/B74 READY on origin/main; branch `milestone/b74`; spine §B74 first.
- **ACCEPT**: `python3 -u -m sim.uiinput` -> `PASS B74: 6/6 gates  digest c3443ba32d057216` (`evidence/b74_uiinput.txt:13`), x2; `python3 -u scripts/b74_mutate.py` -> `RUN PASS 6 mutants, NO-OP MU7` (`evidence/b74_mutate.txt:8`). Path transcript 26 steps `evidence/b74_uiinput_path.txt:3-28`.
- **MODEL**: `sim/uiinput.py` builds a region table per current screen from the B68 `sim.uiflow` models (`script_parsed.json` props geometry / `hud_pane_model` / `build_hud_model`): name `<PANE>/<kind>:<ident>` (labels START GAME, UNIV, TURN COMPLETE), rect, route action (`GOTO:`/`TERMINAL:`/`TOGGLE:`/`SELECT:`/`NONE`). `resolve(ui,x,y)` counts containing regions: 1 -> dispatch through `uiflow.UI.click` and assert log kind/ident; 0 -> REJECT OFF_PANE (outside screen/pane rect) or GAP (pane padding). 26-step path reuses `uiwalk.TOTAL_PLAN` at rect centres.
- **GATES**: G0 1357 panes, 20 screens, 115 regions, counts (TOPMENU 7, FACTION 12, INGAME_HUD 4), table sha `6095c89db236b367`, per-screen disjoint+inside (`:7`); G1 26/26 resolved, log_match 26, plan_region 26/26, action_rel 26/26, ctl_match 26/26, state==direct-click control, faction 2 UNIV (`:8`); G2 26 name + 26 action pins (`:9`); G3 5 off-pane rejects + HUD chip gap, state/log unchanged, raw NOOP (`:10`); G4 centres+corners 115, full-800x600 lattice step 8 0 overlaps (`:11`); G5 digest `45267ddb7c5eca09` x2 (`:12`).
- **REVIEW #467 fixes**: G4 sweep now covers the whole 0,0,800,600 screen (window printed) as prose says; G1 asserts region==plan expected widget (`plan_region`) and per-step control click result (`ctl_match`), state line prints faction name UNIV; G0 disjoint wording scoped per screen; removed dead n0 in G3; control replay tolerates MISS steps. Digest `1f30ff65206a1844` -> `c3443ba32d057216`.
- **UNMODELED**: pure coordinate->region mapping; widget rows only (no hot zones/scrollbars); un-routed panes action NONE; off-pane no feedback; UI not wired into `sim.play`. No box.
- **NEXT**: P33 DONE; next fire picks the next READY slice on origin/main.

## Session 350-b41 — B73: scripted end-to-end play CLI

- **PICK**: P32/B73 READY on origin/main; branch `milestone/b73`; spine §B73 first. No box/proc/gdb.
- **ACCEPT**: `python3 -u -m sim.playcli` -> `PASS B73: 6/6 gates  digest 73128ed88c67f8ad` (`evidence/b73_playcli.txt:22`), x2; `python3 -u scripts/b73_mutate.py` -> `RUN PASS 7 mutants, NO-OP MU7` (`evidence/b73_mutate.txt:8`): MU1 G0; MU2 G1; MU3 G2-G4; MU4 G3; MU5 G4; MU6 G5.
- **MODEL**: `sim/playcli.py`: `--plan F --turns N --out state.json [--save-image img.SAV]` calls `sim.play.play("new", plan=plan)` (B67 HumanOrders -> sim.orders.OrderUnit at the human press in the B44 loop) and writes `smac-playcli-state/1` (trace_digest, start, hud, per_turn, human orders/execs/units, final, plan sha); prints `HUD year=.. turn=.. player=.. bases=.. bases_ours=.. units=.. units_ours=.. energy=.. techs=..` + `HUD2 totals ...`; `--save-image` = B8 `build_image` over the start bytes with modeled year/cur/tf + moved surviving human x/y.
- **NUMBERS**: no-plan CLI 50t trace_digest 953df090e2ab3b41 == `sim.play --new` == B66 pin (`evidence/b73_playcli.txt:8`), state digest b7f2232f4c8f02f4 x2; plan fixture `evidence/b73_plan.json` (sha 515732d2f8a128cd, 3 orders) 6t: 3 human_order (cids [0,3,7], bytes [0x18,4,0x18]) + 8 human_exec, cid0 -> (34,42) t1, cid7 -> (22,42) t2, cid3 terraform complete t3 0x101003->0x109003, state digest d1381b300aba68a5 x2; HUD 50t: year 2200 bases 23/1 units 122/9 energy 119 techs 0; plan 6t: 2156, 18/1, 118/6, 75, 0; save image 242,539 B sha 20a00dcdb1f8359b x2, 3 diff bytes in modeled spans; invalid plans (parity, unit, mode) rejected PlanError (`:11`).
- **UNMODELED**: UI issuer; human home/morale/combat; save image passes through grid/bases/grown-lost units/block-A energy (only header + moved human x/y modeled); HUD text not rendered panes; AI ignores human positions; seed header-only.
- **NEXT**: P32 DONE; next READY slice on origin/main.

## Session 350-b42 — B72: orders batch 2 (construction/founding/crawler on map+base records)

- **ACCEPT**: `python3 -u -m sim.orders2` -> `PASS B72: 6/6 gates  digest e3c5f704d867e175` (`evidence/b72_orders2.txt:51`); `python3 -u scripts/b72_mutate.py` -> `RUN PASS 15 mutants, NO-OP MU15` (`evidence/b72_mutate.txt:16`).
- **CONSTRUCTION (G1/G2)**: alpha `#TERRAIN` 20 rows -> byte mode+4, B47 ladder +2/round, thr 2*work_units, SET/CLR, elev +/-1; 20-row effect table pinned (`:13`, digest b360b3fa608de168) + 9 tile thresholds. Cost `(|elev-3|+2)^2` = 9/16/25 (m35v2 9; m38a 16, debit 40->31/31->15); only modes 16/17 pay, non-pay 0/2/3/4/5/6/9 debit 0 (`:19`); tech gates (m40a/m42n TECHFAIL); remaps 0xa/5/0xe + 2 no-remap negatives; class gate NEEDTERRAFORMERS.
- **FOUNDING (G3)**: Colony Pod (alpha row 1 plan 8 class 8) at (29,42): 304-B base record x29 y42 own4=fac=3 head 1d002a000303 -> 18->19, bases_ours 1->2, pod consumed 6->5, energy 69->69 (trace_m54g t0); save-array layout 18/18 heads digest 4f917df60d346ba3; 6 refusals unchanged (`:27`).
- **CRAWLER (G4)**: alpha `#UNITS` row 6 Supply Crawler plan 10 + `#PLANS` row 10 Convoy + `#ORDERS` row 3 byte 3; type5/plan10/order3/owner3 on base (28,42) -> rec +0xbc 6->7, +0xc0 3->4; 4 negatives unchanged (`:33`).
- **BATCH (G5)**: 12 actions (10+2): alpha row resolves + pinned non-empty diff; digest e8a6c613b23b7d8d twice; final world 7/4, tile (45,7) elev6 0x10800e; rival differs (`:48`).
- **REVIEW #470**: 10 P2 triaged — cite :15->:16; G0 PLANS[8]/tech/m53m, G1 tile thr, G2 non-pay/no-remap, G3 save layout; dismissed 1/9 digest + 5 synthetic; G3 tail B10.
- **NAMED**: rotated M259-M261 verbatim to `docs/named-archive-s350-b72-rows.md` (sha1 bdbece2c…, `evidence/b72_named_rotate.txt:1-2`), stub 532 B; NAMED 249,008.
- **UNMODELED/OPEN**: road-to/tube-to 0x1b/0x1c; crawler yield >+1; founder tail (B10); cost base-d; footprint; trace_m54g counters.
- **NEXT**: P31 DONE; next READY slice on origin/main.

## Session 350-p0 — B71: second golden runs (`sim.goldens`)

- **PICK**: P30/B71 READY on origin/main; branch `milestone/b71`; spine §B71 authored first.
- **ACCEPT**: `python3 -u -m sim.goldens` -> `PASS B71: 7/7 gates  digest b69d138026a14a02` (`evidence/b71_goldens.txt:37`), rerun identical; `python3 -u scripts/b71_mutate.py` -> `RUN PASS 11 mutants, NO-OP MU12` (`evidence/b71_mutate.txt:13`).
- **MODEL** `sim/goldens.py`: generic `load_run` + `check_rows`; `model_timeline(mode, 62)` = sav/new timelines 2150->2212 ; `compare(hdr, obs, models)` anchors the header start state at its year (matched modeled start) and scores the window with `sim.play.score`.
- **TABLE** (`evidence/b71_goldens.txt:6,8,10`): m294adv 37t 2151->2188 sav@2151 18/1/6 score 5 div t6 nb 19 vs 18; m292 26t 2162->2188 sav@2162 20/1/6 (hdr 19/1/6) score 0 div t1 20 vs 21; m294 24t 2188->2212 sav@2188 23/1/7 (hdr 26/1/6) score 0 div t1 23 vs 26.
- **GATES**: G0 3 sha16 + headers; G1 structure 0 violations, runs distinct; G2 identity (self, mid-row +1, drop-row); G3 timelines + anchors + 3 probes (start 2213, 2149, window past 40t horizon) print UNMODELED-START, score None, fail table gate; G4 score pins; G5 blob smac-goldens/1 2784 B digest; G6 determinism x2.
- **MUTANTS**: MU1 sha pin->G0; MU2 seed+1->G0; MU3 row10 nb+1->G1; MU4 table_ok True->G3; MU5 silent-0->G3; MU6 div pin->G4; MU7 salted digest->G5,G6; MU8 2nd-build states[2151]->G6; MU9 forced-identity score->G2,G4,G5,G6; MU10 anchor year+1->G3; MU11 score-1->G4,G5; MU12 NO-OP.
- **NO RATCHET**: sim.play/board pins untouched (SCORE 30/30). NAMED headroom 2,346 B -> B71 block added, no rotation.
- **UNMODELED**: no law; no per-run start image built from a header (anchor = modeled timeline year); start deltas printed, not explained; score 0 = measured divergence at turn 1.
- **MERGE**: origin's B74/B73 first + B71; rotated **B8+B9** VERBATIM -> `docs/named-archive-b71-b8-b9-rows.md` (`b71_named_rotate.py --verify` PASS; NAMED 249,135).
- **NEXT**: P30 DONE; next READY slice.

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
  e7b2e22816a2750a, B77 orders3 PASS 6/6 603e23280967a1e3, B78 session DONE, B79 goldenband PASS 7/7
  858fc50b0870dd2b, B80 savemid PASS 8/8 33e0d9c0c51a0d90. P0-P39 all DONE.
- s352 prep queue (rungs B82-B87): P40/B82 seed-controlled recording harness (pin timeGetTime at
  FUN_005804a0 shard_014.c:25938-25941 + shard_015 sites, two equal traces, sim.seedpin); P41/B83
  sim.rng LCG law + live-probe parity; P42/B84 sim.bandwork in-band vs out-of-band worklist;
  P43/B85 combat3; P44/B86 pathfinder MP/multi-step law; P45/B87 sim.metaflow dialog flow.

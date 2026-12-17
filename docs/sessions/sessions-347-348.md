# Session notes archive — sessions 347-348

Rotated out of `SESSION_NOTES.md` by `scripts/session_rotate.py` to keep the hot
file readable in one context window. Same evidence file paths apply.

Older sessions: `docs/sessions/sessions-347-347.md` — the hot file cites only THIS archive, so
the chain onward lives here; without this line the older archives are orphans (s292).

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

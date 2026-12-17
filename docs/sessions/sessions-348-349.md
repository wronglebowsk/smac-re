# Session notes archive — sessions 348-349

Rotated out of `SESSION_NOTES.md` by `scripts/session_rotate.py` to keep the hot
file readable in one context window. Same evidence file paths apply.

Older sessions: `docs/sessions/sessions-347-348.md` — the hot file cites only THIS archive, so
the chain onward lives here; without this line the older archives are orphans (s292).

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

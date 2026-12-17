# Session notes archive — sessions 347-347

Rotated out of `SESSION_NOTES.md` by `scripts/session_rotate.py` to keep the hot
file readable in one context window. Same evidence file paths apply.

Older sessions: `docs/sessions/sessions-346-346.md` — the hot file cites only THIS archive, so
the chain onward lives here; without this line the older archives are orphans (s292).

## Session 347-b46 — B55: UI pane-flow headless event dispatch (Script.txt panes/geometry)

- **MODE**: `git show origin/main:SLICE_QUEUE.md` -> P14/B55 READY; branch `milestone/b55` from origin/main (`d65e9ce`); spine §B55 authored first; worktree wt-b46.
- **ACCEPT**: `python3 -u -m sim.uiflow` -> `PASS B55: 7/7 gates  digest 9693c58b6cc92f6a` (`evidence/b55_uiflow.txt:51`; gates `:1-7`, rerun digest same `:50`); writes `evidence/b55_uiflow.png` (1280x768, 5609 colors, on-disk sha256 `ca0fe8ba...e531`, `:49`). `python3 -u scripts/b55_mutate.py` -> `RUN PASS 12 mutants, NO-OP MU13` (`evidence/b55_mutate.txt:14`), every mutant reddens exactly its declared set.
- **MODEL** (`sim/uiflow.py`): 19 reachable panes routed (`:40`): TOPMENU MAPPING SCENARIOMENU/MULTIMENU/LOADGAME + MAPMENU (START GAME item0, QUICK START bypass) + 6 worldgen panes + DIFFICULTY/USERULES/RULES/FACTION/CUSTOMNAMES/RELOADFAC/PLANETFALL/NEWBASE -> terminal INGAME_HUD. Geometry on 800x600: pane rect from props `xs`/anchor -5; declared stack HDR=30, ROW_H=20 (`:9`), PAD=8, pane button bars, chrome OK/Cancel for dialogs (menus no chrome). `UI.click(x,y)` hit-tests rects (G1 over all 19 panes `:10-12`); header/outside NO-OP; `UI.key` Enter/Escape drives chrome; listbox routes parsed as `select` and used; 34 events dispatched by coordinates in G4/G5, zero misses; G3 sweeps all 114 clickable widget rects by coordinates (`:39`).
- **LAWS (exe static parity, G2 `:13-16`)**: `ghidra_out/shard_014.c`: FUN_0057c550 literals strictly ascending DIFFICULTY:23060 USERULES:23173 RULES:23303 FACTION:23386 RELOADFAC:23477 CUSTOMNAMES:23785, real call `FUN_005b2970();`:23521; FUN_0057f740 TOPMENU:25409 MULTIMENU:25407 SCENARIOMENU:25493; FUN_0057e890 MAPMENU:24608; FUN_0057e420 WORLDSIZE:24402. Model route edges equal those facts (`:15`); alpha parity (`:16`): WORLDSIZE 5 rows Tiny..Huge, DIFFICULTY 6 rows Citizen..Transcend, FACTIONS 7 rows == model items. Route targets: MAPMENU items 0/1->WORLDSIZE, items 2/3->DIFFICULTY (map load skips worldgen, 57e890 cases 2/3 -> 57c550), item4->FILE_DIALOG (`:38`).
- **WALK (G4 `:41`)**: TOPMENU>MAPMENU>WORLDSIZE>WORLDLAND>WORLDTIDES>WORLDORBIT>WORLDCLOUDS>WORLDLIFE>DIFFICULTY>USERULES>FACTION>PLANETFALL>NEWBASE>INGAME_HUD, 14 steps, misses=0, faction row 2 (UNIV) selected (`:42`). Branches G5 (`:43-48`): RULES toggle/Standard Rules/Escape->USERULES, Current Rules->FACTION, CUSTOMNAMES Restore Defaults/Escape->FACTION, Help->HELP, Load->RELOADFAC->Escape->FACTION, QUICK START->PLANETFALL bypass, menu terminals, caption NO-OP.
- **REVIEW #446** 10 findings triaged — fixed in commit 2: G6 hashes the on-disk PNG bytes and compares 2 renders to disk (P1), G1 generalised to all 19 panes (P1), G2 all-six ascending + call-statement regex + route edges replacing the tautology, listbox `select` routes used and validated, ok/cancel targets validated, G3 coordinate sweep over all 114 widgets, NAMED cites widened; spine G-gate prose updated.
- **RETRACTION**: B46's declared setup chain placed GENDER->NAME between DIFFICULTY and FACTION and omitted USERULES/RULES; FUN_0057c550's literals show DIFFICULTY->USERULES->[RULES]->FACTION, and GENDER/NAME have no static reference in the new-game flow funcs -> withdrawn (B46 rows rotated verbatim: `scripts/b55_named_rotate.py --verify` PASS, sha1 f20fe58d..., 1448 B -> 1290 B stub, NAMED 247,224 -> 247,066 B before the B55 block).
- **UNMODELED**: widget coords inside a pane (stacking rule, ROW_H 20 from UI_MAP.md menu spacing), chrome OK/Cancel (FUN_004b0a30 result local_3994), worldgen chain order after WORLDSIZE (Script declaration order), cancel targets (decompile teardown ambiguity), GENDER/NAME not on exe chain, HELP pane absent from script_parsed (terminal token), LOADGAME continuation, multiplayer/scenario sub-flows, dynamic text/$SUBST, #wave, HUD chrome (CPane, terminal INGAME_HUD). No box/proc/gdb.
- **MERGE origin/main** (after #446 commit 2): kept B57 + B55 both sides; post-merge budget overrun -> rotated B45 2030->1458 B and B48 1688->1408 B VERBATIM via `scripts/b55_named_rotate.py` (--verify PASS), NAMED 249,421 B; NEXT_PROMPT trimmed to <=12,000 B; acceptance re-run same digest `9693c58b6cc92f6a`.
- **NEXT**: P14 DONE; track_mode.py picks the next READY slice on origin/main.

## Session 346-b45 — B45: `sim.play` golden-trace parity and the SLICE SCORE

- **MODE**: P4/B44 DONE, P5/B45 READY on origin/main; branch `milestone/b45`; spine §B45 authored first.
- **ACCEPT**: `python3 -u -m sim.play --new --turns 50 --seed 137844099` -> `PASS B45: 9/9 gates  digest 00a3170639ff7812` (`evidence/b45_play.txt:44`), digest twice (`:41`), shell twice identical sha256; `scripts/b45_mutate.py` -> `RUN PASS 13 mutants, NO-OP MU11` (`evidence/b45_mutate.txt:14`), every gate G0-G8 reddened.
- **SLICE SCORE** (now computable): golden = `evidence/trace_m289_20261110_071759.jsonl` (30 turns 2150->2180, seed 137844099); compared fields = state_after year/n_bases/bases_ours/units_ours. `--new` (B41 state: 23 bases at 2150) -> **0**: turn 1 n_bases 23 vs golden 18 (B41 applies the founder ledger up front, the recording spreads it over 30 turns) (`:16`). `--sav m54b_clean.SAV` (B44 loop) -> **3**: turns 1-3 equal on all four fields; turn 4 n_bases 20 vs 18 (the loop founds 2 bases at 0-based turn 3; the recording's first founding is after turn 6) (`:19`).
- **RIVALS** (`:38`): idle-only `sim.headless` 6; fields minus n_bases -> 17 (units_ours, turn 18); year+bases_ours only -> 30; the B44 loop's 3 is below idle's 6 — expansion timing is the divergence owner.
- **EVENT LOG** (`:36`): 149 events, accounting exact (founds==bases delta, completes-founds==units delta, discovers==techs); recorded founding stream matched prefix 0/7 (first recorded (6,20,48,18) vs sim (6,24,56,18)).
- **CHANGES**: `sim/play.py` new; `sim/ai.py` gains `simulate(..., snapshots=None)` + `snapshot()` (B44 output byte-identical, digest 4c5edb1a92011258); `scripts/b45_mutate.py`; `scripts/b45_named_rotate2/3/4.py` rotated NAMED M373 (2,043 B), M376 (2,051 B), M285 (1,740 B) -> `docs/named-archive-b45-m3*-rows.md` (`--verify` PASS each; M354 is archived on main by B49); final NAMED 249,064 B after the B50/B47/B49 merges.
- **UNMODELED**: golden carries no per-turn per-faction energy/techs/queue (trace writes them, not scored); founding-stream turn timing absent from the gdb log (whole-run stream); seed has no modeled effect; no original recording from the B41 post-founding state.
- **REVIEW #442** (2 P1 + 3 P2, all fixed in commit 2): P1 seed — G2 now gates trace header seed == requested == golden seed 137844099 and G7 gates seed+1 leaves every observable identical (MU12); P1 alignment — `score()` compares the snapshot's own `turn` stamp first (a dropped first snapshot returns 0 with field `turn`, never a silent re-alignment) and G5 self-tests it (MU13). P2: G5 now computes the claimed `uo@17 ignoring units_ours -> 30` + `nb@10 ignoring n_bases -> 30`; G7 wording marks year+bo=30 inflated/non-discriminating; G6 counts the prefix over all 7 recorded ops (not zip-short) and names tuples (faction,x,y,count_before); b45_named_rotate2.py guard checks the m373 stub token + docstring numbers fixed. Suite now 13 mutants (`evidence/b45_mutate.txt:14`), digest unchanged 00a3170639ff7812.
- **NEXT**: P7/B47 per queue head (P3 stays BLOCKED).

## Session 346-b44 — B51: diplomacy action layer (stateful pair model wiring B36-B40)

- **MODE**: P4/P5 DONE, P11 READY on origin/main (lane B44 took P11 per lane-b44.md; P3 owned by another lane). Spine §B51 authored first; branch `milestone/b51` from origin/main 5077cd4. No box/proc/gdb.
- **ACCEPT**: `python3 -u -m sim.diplo` -> `PASS B51: 7/7 gates  digest 5ead80dcdc5f76f7` (`evidence/b51_diplo.txt:19`); `python3 -u scripts/b51_mutate.py` -> `RUN PASS 12 mutants, NO-OP MU12` (`evidence/b51_mutate.txt:13`).
- **MODEL** `sim/diplo.py`: `Diplomacy` holds A[f][p]=0x94d448, B[f][p]=0x94d468, cell[f][p]=0x94d4c8 and delegates to `sim.relations.Relations.set` (status/act), `sim.relapi` api_551c40/551cf0/551d70 + peace guard, `sim.treaty.Lifecycle` per pair in `tick()`, `sim.expelhost.expel_host` over the shared matrices. Actions contact 0x8/truce 0x4/treaty 0x2/pact 0x1/vendetta 0x10.
- **PARITY**: G1 replays the recorded 16-event B36 transcript (`evidence/b36_relations.txt:42-57`) on A checking pre-state/order/symmetric; G2 parses B39 vector values at run time from `evidence/b39_relapi.txt:34,42`; G3 replays the B37 trace (`evidence/b37_treaty.txt:42-48`) digest a068538690fbe406 expiry [79]; G4 reproduces all 11 B40 scenarios (`evidence/b40_expelhost.txt:24-34`); G5 integrated ladder->lease arm 50->10 ticks->host->expel->expire + second pair; G6 anchors digest a166da49b8da057e twice. Detail lines are in the evidence file.
- **ROTATION**: NAMED headroom 936 B (<3 KB) -> rotated M278/M279/M280 VERBATIM to `docs/named-archive-b51-m278-m280-rows.md` via `scripts/b51_named_rotate.py --verify` PASS (NAMED 249,064 -> 245,904 B before the B51 block; final 247,175 B).
- **UNMODELED**: live action callers/policy, B bit nouns, upkeep cadence (one tick=one pass), expel helper oracles/caller, save/UI/AI use of B.
- **NEXT**: P11 DONE; next lane fire picks the next READY slice (P3 stays BLOCKED).

## Session 347 — s346 round complete; round-2 prep (queue P12-P16)

- s346 outcome: 11 merged PRs — P0 DECISION (BUILD on sim), B41 newgame, B42 research, B43 order bytes
  + combat inputs (P3 BLOCKED: attack-resolution law), B44 AI loop, B45 sim.play score, B46 UI skeleton,
  B47 terrain, B48 roundtrip, B49 growth, B50 support/morale, B51 diplo layer. Queue: all DONE except
  P3 BLOCKED. `track_mode.py` -> MODE=ANALYSE slice=P3 question="attack-resolution law".
- round-2 prep: SLICE_QUEUE P3 rung -> B52; added P12/B53 (integrated pipeline + observables),
  P13/B54 (orders), P14/B55 (UI pane-flow), P15/B56 (SE in turn loop), P16/B57 (AI diplomacy);
  NEXT_PROMPT round bullet updated.

## Session 347-p0 — B57: AI diplomacy wired into the AI turn loop (Tier B glue over B51/B36-B40, 8/8)

- **BUILD** `python3 -u -m sim.aidiplo` -> `PASS B57: 8/8 gates  digest 53c80686f54baf50`
  (`evidence/b57_aidiplo.txt:41`), digest twice + anchors (`:37`); `python3 -u scripts/b57_mutate.py`
  -> `RUN PASS 12 mutants, NO-OP MU10` (`evidence/b57_mutate.txt:13`) after review #445 hardening.
- **what**: `sim.ai.simulate` gained optional `diplo_hook`/`diplo_end` (None keeps B44). Declared
  policy fixture: 6 base-holding AI factions [1,2,4,5,6,7] (human 3, fac0 no base), stable 50-tick
  leases on pairs (1,2),(4,5),(6,7) armed t0 cell 50, 8-turn schedule contact/truce/treaty/pact/
  vendetta/expel/contact, B40 expel fixture (guest unit on host land, guest base at 20,10), one B37
  tick per turn.
- **numbers**: 50 turns 2150->2200 (`:22`); 270 diplo actions, 45/actor (contact 13 truce 7 treaty 6
  pact 6 vendetta 6 expel 6 lease 1), human 0, 350 hook calls in B3 order [4,5,6,7,0,1,2], trace ==
  schedule+partner formula (`:22`); pinned law 0 violations, max pact 12 / war 24, final war 12
  (`:25`); diagonals A/B/C 0 at 320 snapshots, self_targets 0 (`:28`); 6 leases cell 50->0, 6
  expiries t49, 3200 pair checks, nonlease max 0 (`:31`); B44 digest 4c5edb1a92011258 + 50 snapshots
  identical, world_mutations 0 (`:34`); rivals pinned 2148532504/300, 0/0, 0 (`:40`).
- **ROTATION**: NAMED 247,224 B (2.8 KB free, <3 KB rule) -> rotated `## B42` VERBATIM to
  `docs/named-archive-b57-b42-rows.md` (`scripts/b57_named_rotate.py --verify` PASS sha1
  `287bc43674c0159bcab785e5e6c91bf18d57c3c5`).
- **UNMODELED**: live AI attitude/caller policy, B bit nouns, expel caller, B36 ladder body,
  save/UI persistence; policy fixture is DECLARED.
- **NEXT**: P16 DONE; next lane fire picks the next READY slice (P3 stays BLOCKED).

## Session 347-b42 — B54: unit orders (#ORDERS set in the turn loop)

- **MODE**: P13 READY; branch `milestone/b54`; spine §B54 first.
- **ACCEPT**: `python3 -u -m sim.orders` -> `PASS B54: 6/6 gates  digest 275acfd0f4fd3856` (`evidence/b54_orders.txt:21`), DIGEST == PREVIOUS (`:19-20`); `python3 -u scripts/b54_mutate.py` -> `RUN PASS 9 mutants, NO-OP MU8` (`evidence/b54_mutate.txt:10`), G0-G5 reddened.
- **MODEL** `sim/orders.py`: alpha `#ORDERS` 9 rows mapped 9/9 to model bytes (`evidence/b54_orders.txt:2-4`); terraform mode+4 20/20 (`:8`); `issue()`+`apply_round()`: hold/sentry/convoy stay, Move to walks the 21-pair parity table under B7/B25 economy (3 MP/step, 6 MP/round, wrapped-x distance, clears on arrival), Explore walks to nearest unexplored and a new issue clears its flag, terraform +2 work/round via `sim.terrain.step`.
- **PARITY**: G1 331 recorded verified transitions (sentry 291, hold 3, move-to-base 37) 0 mismatches (`:5-6`); G2 recorded bytes m39a 0x9/m41a 0xa/m38a 0x14/m37b 0xe, save census 269 bytes/269 units, 0x58 DECLARED (`:7-8`); G3 ladders gated counts (m38 10, m37 5, road 2 -> 0x108006, magtube 4, `:9-13`); G4 loop: move round 2, odd-parity never arrives, wrap+seam route, explore flag reset, road terraform 2 rounds (`:14-15`); G5 raw anchor 75c70f4ec74e58a7 == pinned literal x2 (`:16-18`).
- **REVIEW #448** 9 findings fixed: census 269 (+MU9), raw pinned G5 anchor, G3 counts, wrapped-x + seam test, explore flag reset, OPEN cites `:22`, restubbed B17 stub (bare-name tokens), crash harness prints missing; G0 wording narrowed (FUNs = docs).
- **ROTATION**: after B55/B57 merge, rotated settled FULL blocks B17, M331, M349, M341, M345 VERBATIM to `docs/named-archive-b54-b17-rows.md` via `scripts/b54_named_rotate.py` (`--verify` PASS); NAMED 249,239 B.
- **UNMODELED**: sentry patrol, convoy/road-to/tube-to execution, explore target policy, 0x40 bit (0x58), +28 hold sub-mode, flags reset on issue, AI/UI choice; "sleep" not an alpha row.
- **NEXT**: P13 DONE; next P14/B55 UI pane-flow.

## Session 347-b43 — P3-ANS: terran.exe attack-resolution law (6/6, 9 mutants)

- **MODE**: `python3 scripts/track_mode.py` -> MODE=ANALYSE slice=P3 question attack-resolution law; branch `milestone/p3-ans` from origin/main d65e9ce. Static route (no box): Ghidra export + alpha.json.
- **ACCEPT**: `python3 -u scripts/p3_attack_law.py` -> `PASS P3-ANS: 6/6 gates  digest 440291e9f8cff72e` (`evidence/p3_attack_law.txt:36`, 36 lines, x2 identical); `python3 -u scripts/p3_attack_law_mutate.py` -> `RUN PASS 9 mutants, NO-OP NOOP` (`evidence/p3_attack_law_mutate.txt:12`), MU1..MU9 redden G0..G5 (MU7 header size, MU8 defense return, MU9 0x93329c write).
- **LAW** (`docs/attack-resolution-law.md`): entry 0x4cffa0 enemy branch -> FUN_00502c40 -> FUN_00502cd0 Battle Resolution (18,238 B; `:2-7`). A=32*weapon*(morale+6), D=32*armor*(morale+6) 8.8 fixed (`:8-13`); RULES rows 21..41 -> 0x92a2f8..0x92a364 ascending, psi 3:2/1:1/1:1 (`:14-20`). Round: rand()%A vs rand()%D, hit iff rA>rD, P(256,256)=0.498046875 (`:21-24`). Damage 1 HP normal / target reactor psi; maxHP 10*clamp(reactor,1,3) (0x2a==0xc -> 1), HP<=0 dies (`:25-29`). No direct 0x93329c store in 0x502cd0 body; winner promotion +1 at 0x93329c, <6, >2 50% (`:30-34`).
- **ROTATION**: NAMED headroom 2,776 B (<3 KB) -> ## B50 VERBATIM to `docs/named-archive-s347-p3-rows.md` (`scripts/p3_named_rotate.py --verify` PASS, sha1 132b5703c14daef434ff23badb4cd23df0302706, 8/8 rows); P3-ANS block 946 B, final NAMED 248,184 B.
- **UNMODELED**: modifier trigger truth table, stack loop, retreat, artillery/bombard/airdrop, AI odds-only; no recorded fight oracle (`evidence/b43_blocked.txt:12-13`).
- **NEXT**: P3 READY -> next fire builds P3/B52 (sim.combat).

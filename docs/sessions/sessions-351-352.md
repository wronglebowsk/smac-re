# Session notes archive — sessions 351-352

Rotated out of `SESSION_NOTES.md` by `scripts/session_rotate.py` to keep the hot
file readable in one context window. Same evidence file paths apply.

Older sessions: `docs/sessions/sessions-350-351.md` — the chain of older archives continues there.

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

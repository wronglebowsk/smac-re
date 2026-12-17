# Session notes archive — sessions 352-353

Rotated out of `SESSION_NOTES.md` by `scripts/session_rotate.py` to keep the hot
file readable in one context window. Same evidence file paths apply.

Older sessions: `docs/sessions/sessions-351-352.md` — the chain of older archives continues there.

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

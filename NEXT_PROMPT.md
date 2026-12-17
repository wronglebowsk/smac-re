# NEXT_PROMPT.md - footing (OM v2; highest B116 `d92d900d52639612`; last analyse M393 `72f86628daea0dd9`. STATE: B1-B116 + M54A-M393; #180 FAIL.)

Overflow: `docs/OPERATING-MODEL.md`, `SLICE_QUEUE.md`, `BUILD_SPINE.md`,
`docs/pick-archive.md`, NAMED §CHAIN-BUILDS/PICKS, skill `instrument-laws.md`.

## BUDGET — read first (compression CANNOT be relied on)

TOOL CALLS:
**0-6** brief+this+notes tail; **6-30** slice, **commit by 15**; **30-40** STOP
(an ungreen acceptance IS the finding); **40-50** CLOSING ORDER, terse; branch +
skeleton commit BEFORE probing. Survivability: cursor <=600 B; never
`rm`/`git checkout --`; patch/append.
Caps (`evidence.py budget`): NEXT_PROMPT warn 12,000/fail 16,000 - CLOSE under 12,000;
SKILL.md warn 55,000; SESSION_NOTES warn 110 k; NAMED fail 250,000. Split: settled text
-> `reference/NAMED.md`; RULES+pointer stay.

## OPERATING MODEL v2 (s345) — canonical: `docs/OPERATING-MODEL.md`

- **THE PICK = `SLICE_QUEUE.md` — the only pick source.** A slice is a vertical capability that raises
  the **SLICE SCORE**: `python3 -m sim.play --new|--sav [--turns N]` vs the original's golden trace
  (per-turn: year, per-faction energy/base count/unit count/techs/queue, event log).
- **`python3 scripts/track_mode.py`** reads the queue: malformed line -> `MODE=ERROR`; pending
  `## DECISION` -> `MODE=DECISION slice=P0` (before any slice); head slice READY -> `MODE=BUILD
  next_rung=B<n> slice=<id>`; head BLOCKED -> `MODE=ANALYSE question="..."`. **BUILD is the default
  every fire** (no 3:1 ratio). Queue order breadth-first. P1-P4: accept = own oracle; SLICE SCORE from P5.
- BUILD fire: **author the slice's rung in BUILD_SPINE.md FIRST** (definition, runnable accept,
  parity oracle, DECLARED UNMODELED), then implement in `sim/`, PR titled `B<n>`, no box/`/proc`/gdb.
  A slice whose accept needs a Wine recording names the recording command in its spec.
- ANALYSE fire: answers **only** the recorded `blocked_on` question (one sentence), cites the slice id,
  then sets the slice READY. No untargeted census picks; the box only if needed.
- If a build fire finds its slice blocked on an unanswered question: do **not** detour — write the
  slice `BLOCKED | blocked_on: <question>`, commit what you proved, close, stop.
- **P0 DECISION** DONE (`docs/ADOPT-VS-BUILD.md`): BUILD on sim.
- **Proof tiering**: Tier A load-bearing laws (rules arithmetic, parity, any NAMED V row) = gates +
  named mutants + NO-OP control + digests (unchanged). Tier B scaffolding/glue/UI = runnable accept
  with >=1 discriminating assertion, mutants only for V rows. Tier C docs/tooling = gate GREEN +
  self-test if it branches.
- **PARKED** (reopen as BLOCKED slice): bit archaeology M364-M393; netcode; UI polish; M241 #180 FAIL.

## THE INSTRUMENTS (run FIRST)

1. `scripts/track_mode.py` — the verdict (queue head + rung number).
2. sim needs no box. **Box only** (parity): 
   `sudo -n python3 scripts/smac_preflight.py` + `accept_ready.py`; ptrace law s211 (yama PRE).
3. Static-first kit: `field_census.py`, `name_global.py`, `m118_flag_never_set.py`, `fn.py 0xADDR`,
   `evidence.py audit|budget|prune`, `scripts/m308_site_list.py:parse_text` (shared dump engine;
   skill `instrument-laws.md`).

## LIVE FACTS / KIT

- **BOX**: RE-CHECK `accept_ready.py` + `smac_preflight.py`.
- **Where things live:** map = `MAP_FORMAT.md`; rules = `data/alpha.json` + `ALPHA_RULES.md`;
  save = `SAVE_FORMAT.md`+`sim/save*.py`; UI = `UI_MAP.md`,`script_parsed.json`.
- **What `sim/` runs**: `python3 -u -m sim.play --new|--sav --turns N` (`smac-sim-state/2`, SLICE SCORE).
- **ISOLATION**: own worktree only; NEVER `git add -A`.

## TRAPS — rules (FULL: `docs/pick-archive.md` §s242-traps; skill `instrument-laws.md`, `wine-pitfalls.md`, `wine-operations.md`)

1. A `fired=` list is the MODEL's prediction, not events; a no-event is evidence only once the bp is
   CONFIRMED to exist there; a gate may only read a field the harness SETS.
2. Check the instrument before believing a no-event: deref-conditions silently never fire; a return-site
   bp prints the OLD eax.
3. Register semantics live in the ENCODING (an RMW through a COPIED register evades store-shape greps).
4-11. VERBATIM `docs/pick-archive.md` §trim-s256.
12-13. Both gdb-detach laws (`§trim-s268`): a census can leave gdb ATTACHED; the turn driver returns
   rc=0 while AI upkeep plays.
24. **A PASSING ASSERTION IS NOT A GATE** — an assert that can pass on an UNMEASURED state is a defect;
   every Tier-A gate needs a NAMED mutant that reddens it; the harness must have a NO-OP control and
   declare exact gate sets (`m308_mutate.py` 8/8 reference; `docs/pick-archive.md` §trim-s296).
25. `milestone.py start` dies in a linked worktree (runs `git checkout main`) — create the branch
   directly (`git checkout -b milestone/<id> origin/main`); review sidecars are
   TRACKED under `evidence/ai_review/` (never `mv` them out; `git checkout -- evidence/ai_review/`).
26. `ai_review.py` resolves served model at runtime; llama-swap swaps ids. Use pulls API title, read back BEFORE merge.

## CLOSING ORDER (`docs/pick-archive.md` §trim-s269)

1 `SESSION_CURSOR.md` FIRST (<=600 B); 2 `## Session` APPENDED to `SESSION_NOTES.md` (<=2 KB, each
number WITH its command); 3 `<ID>` block in `NAMED.md` (<=1 KB; patch earlier blocks IN PLACE; every
V row names its mutant); 4 `NEXT_PROMPT.md` BY SECTION <=12,000 B 5 `SLICE_QUEUE.md`: set slice DONE (or BLOCKED
with the question) and add the next slice if needed; 6 skill sync only if edited; 7 `git add
<explicit paths>` + commit, `gate.py --base main` GREEN + `review_lint.py --id <ID>` PASS; 8
`milestone.py submit --title ...` -> `ai_review.py <n>` -> read EVERY finding body, fix or dismiss
each in ONE reply comment, re-measure at head, merge ONLY on a verified PASS (then delete nothing;
audit the NAMED registry by heading identity after the merge).

- B46: ui --shot 8/8 2aadba087d2ed01d (b46_ui:32).
- B47: terrain 9/9 35b4451418c28f5f (b47_terrain:39); 20mut NO-OP MU10 (b47_mutate:25).
- B42: 7/7 d53e4aa1f5cb07a0 (b42_research:10); 11/11; 11mut NO-OP MU8 (b42_mutate:12).
- B44: 9/9 4c5edb1a92011258 (b44_ai:44); 10mut NO-OP MU10 (b44_mutate:11).
- B48: 10/10 71c8184032c26df1 (b48_roundtrip:25); 11mut NO-OP MU11 (b48_mutate:12).
- B50: 7/7 a030db9cfbe73b9b (b50_support:10); 8/8; 8mut NO-OP MU8 (b50_mutate:9).
- B49: 7/7 edd7dba239cd5db7 (b49_growth:11); 10mut NO-OP MU8 (b49_mutate:11).
- B45: 9/9 c3d0bb8416f0f16f (b45_play:44); 13/13; 15mut NO-OP MU11 (b45_mutate:16).
- B54: 6/6 275acfd0f4fd3856 (b54_orders:21); 9mut NO-OP MU8 (b54_mutate:10).
- B52: 6/6 2269ba678d88a622 (b52_combat:23, b52_mutate:14); 13mut NO-OP MU11.
- B56: 8/8 484499232196af3f (b56_se:51); 9mut NO-OP MU9 (b56_mutate:10).
- B53: 8/8 1bc8ac41eb2bdf7c (b53_pipeline:77, b53_mutate:11); 10mut NO-OP MU9.
- B63: board 7/7 0f45f952cd24ddef (b63_board:111); 9mut NO-OP MU10 (b63_mutate:11).
- B62: uiwalk 7/7 a9f7770701159c28 (b62_uiwalk:15); 10mut NO-OP MU11 (b62_mutate:12).
- B58: startparity 7/7 c3d0bb8416f0f16f (b58_startparity:26, b58_mutate:11); 9mut NO-OP MU9.
- B60: humanparity 7/7 0a9c8cbc069474af (b60_humanparity:57); 8mut NO-OP MU8 (b60_mutate:9).
- B61: aicombat 7/7 849cb36490d8aa38 (b61_aicombat:58); 15mut NO-OP MU10 (b61_mutate:16).

- B59: foundparity 7/7 4b67bf7f27584b61 (b59_foundparity:28); 8mut NO-OP MU8 (b59_mutate:9).
- B67: orderplay ef48ba6df93b94a8 (b67_orderplay:25); 11mut NO-OP MU8 (b67_mutate:12).
- B64: board 7/7 1069dfa3c5a25bd6 (b64_board:110); 8mut NO-OP MU9 (b64_mutate:10).
- B65: newfound 7/7 05d26b780c6ecb14 (b65_newfound:27); 9mut NO-OP MU9 (b65_mutate:11).
- B68: 7/7 ddc72b9598435a01 (b68_uiwalk:15); 12mut NO-OP MU13 (b68_mutate:14).
- B69: combatrecord 5/5 5867277359c94474 (b69_combatrecord:17); 9mut NO-OP MU9 (b69_mutate:10).
- B66: humanparity 8/8 f6d3159e570d500d; SCORE 30; 9mut MU10 (b66_mutate:11).
- B74: uiinput 6/6 c3443ba32d057216 (b74_uiinput:13); 6mut MU7 (b74_mutate:8).
- B73: playcli 6/6 73128ed88c67f8ad (b73_playcli:22); 7mut MU7 (b73_mutate:8).
- B75: checkpoint 7/7 953df090e2ab3b41 (b75_checkpoint:22); 8mut MU8 (b75_mutate:10).

- B72: orders2 6/6 e3c5f704d867e175 (b72_orders2:51); 15mut MU15 (b72_mutate:16).
- B71: goldens 7/7 b69d138026a14a02 (b71_goldens:37); 11mut MU12 (b71_mutate:13).
- B76: combat2 9/9 e7b2e22816a2750a (b76_combat2:23); 8mut MU9 (b76_mutate:11).
- B79: goldenband 7/7 858fc50b0870dd2b (b79_goldenband:96); 8mut MU9 (b79_mutate:10).
- B80(P39): savemid 8/8 33e0d9c0c51a0d90 (b80_savemid:26); 12mut MU12 (b80_mutate:14).
- B77: orders3 6/6 603e23280967a1e3 (b77_orders3:40) 20mut MU20 (b77_mutate:21).
- P29-ANS: RNG clock-seeded CRT+LCG, not .SAV (p29_rng.txt).
- B81: golden50 5/5 37f295086f36d554 (b81_golden50:72); 5mut MU6 (b81_mutate:7).
- B84: bandwork 7/7 34c1de2152ea57ee (b84_bandwork:47); 7mut MU8 (b84_mutate:9).
- B85: combat3 9/9 6bf7ba511743b5ee (b85_combat3:22); 9mut MU10 (b85_mutate:12).
- B83: rng 7/7 3d66ad0dffa70970 (b83_rng:12); 9mut MU10 (b83_mutate:11).
- B86: pathfind 7/7 a5b065dbbf679437 (b86_pathfind:18); 9mut MU9 (b86_mutate:10).
- B87: metaflow 6/6 04caca13fdfbe27c (b87_metaflow:13); 14mut MU8 (b87_mutate:16).
- B82: seedpin 5/5 24aa5a033cd060ac (b82_seedpin:29); 8mut NO-OP MU9 (b82_mutate:10).
- B91: board2 6/6 4bf04dc2a609cf41 (b91_board2:38); 6mut (b91_mutate:8).
- B89: rngcensus 6/6 ae0194d0912143e7 (b89_rngcensus:283); 6mut MU7; 272 sites.
- B93: basescreen 4057d1dc377af633 (b93_basescreen:25); 6mut MU6 (b93_mutate:8).
- B90: aifound 6/6 ac9f2ef69a4b6e72 (b90_aifound:30); 10mut MU11.
- B92: combat4 8/8 ca850e1e579de04b (b92_combat4:20); 10mut MU11 (b92_mutate:13).
- B88: seedpin50 5/5 86125120165cd9c7 (b88_seedpin50:31); 9mut MU10 (b88_mutate:11).
- B96: rngattr 4/4 9a4ac988e66311e2 (b96_rngattr:149); 4mut MU5.
- B99: unitscreen 6/6 e97a6b4caf4dd977 (b99_unitscreen:28); 8mut NO-OP MU6 (b99_mutate:10).
- B94: playai 6/6 08b19713d110adbf (b94_playai:29); 8mut MU9; m289 30/30.
- B97: regress 5/5 1bc9caf8dae6b694 (b97_regress:63); 10mut NO-OP MU9.
- B98: combat5 8/8 2f7904f935ffe721 (b98_combat5:20); 12mut MU13 (b98_mutate:15).
- B95: drawsched 5/5 4969e47eb6ed5dd7 (b95_draws:34); 12mut MU13.
- B100-B105.
- B105: reportscreen 6/6 7833abaa032e0863 (b105_reportscreen:24); 9mut MU6.
- B103: regress 6/6 195261c7dac6917b (b103_drift:80); 25mut NO-OP MU14.
- B101: drawcalls 6/6 c57ca2bad13f76be (b101_drawcalls:51); 8mut MU10.
- B100: foundtime 7/7 6ceb163b990935f0 BLOCKED; 7mut MU8.
- B102: rngreplay 5/5 9a6a9efdeb249dbd (b102_rngreplay:39); 8mut MU9 (b102_mutate:10).
- B106: lcguse 5/5 6be3af3f2bdf58cb (b106_lcguse:47); 7mut.
- B104: combat6 8/8 8c95574833afef75 (b104_combat6:20); 11mut MU12 (b104_mutate:14).
- B110: mapscreen 5/5 e9809e13361fa58f (b110_mapscreen:23, b110_mutate:10); 8mut NO-OP MU8.
- P64-P68+P58-ANS.
- B109: diplo2 8/8 5243883b33d00232 (b109_diplo2:70, b109_mutate:12); 9mut MU10.
- B107: prodvisit 8/8 c58c2c752b8271fe (b107_prodvisit:33, b107_mutate:11); 9mut NO-OP MU10.
- B108: rngledger 5/5 e7b72ac44cf32bde (b108_rngledger:123); 7mut NO-OP MU8 (b108_mutate:9).
- P58-ANS: prod calendar 6/6 5eca84b5e553b6ee (p58_prod.txt:202; p58_mutate.txt:11).
- r12: P58 P69-P73
- B111: foundtime 7/7 123bf955e3225459 (evidence/b111_foundtime.txt:28); 8mut NO-OP MU8 (evidence/b111_mutate.txt:10).
- B115: screens 6/6 524938965f524c18 (evidence/b115_screens.txt:29); 7mut NO-OP MU8 (evidence/b115_mutate.txt:9).
- B113: calendar 7/7 88f4713ae2b865af (evidence/b113_calendar.txt:27); 8mut NO-OP MU8 (evidence/b113_mutate.txt:10).
- B114: destroy 7/7 fd8ae4a37bb8affe (evidence/b114_destroy.txt:32); 14mut NO-OP MU16 (evidence/b114_mutate.txt:16).
- B116: cal50 6/6 d92d900d52639612 (evidence/b116_cal50.txt:434); 32mut MU27 (evidence/b116_mutate.txt:33).
- B119: govstate 8/8 a23b95e994b1434f (b119_govstate.txt:22; b119_mutate.txt:14); 12mut NO-OP MU14.
- B122: uiwalk2 7/7 34440123d7078470 (evidence/b122_uiwalk2.txt:26); 8mut NE MU9 (b122_mutate.txt:10).
- **r13**: P69-ANS P74-P78
- B120: labels e0d8872a6735d759 (b120_labels.txt:60); 10mut MU10.

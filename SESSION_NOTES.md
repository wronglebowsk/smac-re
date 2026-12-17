

Older sessions: `docs/sessions/sessions-353-354.md` (7 sessions: Session 353-b46 — B93: base screen from live state, Session 353-b42 — B90: AI base-founding decision law, Session 353-b43 — B88: forced-seed 50-turn recording, Session 354 — round 9 prep: wire the founding law into the loop + RNG draw schedule, Session 354-b44 — B96: static RNG draw attribution, Session 354-b46 — B99: unit/status screen from live state, Session 354-b42 — B94: B90 founding law wired into the play loop). The split is by FILE POSITION, not by number — a moved id can be numerically newer than the first kept one, so grep the archive for an id before deciding it is still hot. The hot file starts at Session 354-p0 — B97: campaign regression board.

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

- s354 outcome: 6 DONE. B94 playai PASS 6/6 08b19713d110adbf (evidence/b94_playai.txt:15,21,24: law foundings in loop; honest score vs forced30 3/30 & forced50 3/50, div turn 4 n_bases 20 vs 18; m289 30/30 intact at :18). B95 drawsched PASS 5/5 4969e47eb6ed5dd7 (evidence/b95_draws.txt:12-25: 13 boundary states, 12 intervals, two gdb runs; CRT 570-820 steps/turn, LCG 4-16). B96 rngattr PASS 4/4 9a4ac988e66311e2 (evidence/b96_rngattr.txt:4-9: roots turn_loop/main/ai_hub/ai_strategy; 91 consumers = 84 reachable + 7 unreachable). B97 regress PASS 5/5 1bc9caf8dae6b694 (evidence/b97_regress.txt:58-63: 48 rungs 37 OK/9 CHANGED/2 FAIL; known_drift 11/11 recorded — these are expected-count bookkeeping, pins not yet re-pinned; P61/B103 triages them). B98 combat5 PASS 8/8 2f7904f935ffe721 (evidence/b98_combat5.txt:20). B99 unitscreen PASS 6/6 e97a6b4caf4dd977 (evidence/b99_unitscreen.txt:28). P0-P57 all DONE.
- s355 prep: P58/B100 sim.foundtime (b42), P59/B101 drawcalls box (b43), P60/B102 sim.rngreplay (b44), P61/B103 regress drift triage (p0), P62/B104 combat6 (b41), P63/B105 reportscreen (b46).

## Session 355-b44 — B102: RNG draw replay from pinned B95 boundary states (sim.rngreplay)

- **PICK**: P60/B102 READY on origin/main; branch `milestone/b102`; spine §B102 authored first.
- **ACCEPT**: `python3 -u -m sim.rngreplay` -> `PASS B102: 5/5 gates  digest 9a6a9efdeb249dbd` (`evidence/b102_rngreplay.txt:39`), x2 identical; `python3 -u scripts/b102_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU9` (`evidence/b102_mutate.txt:10`): MU1 G0+G4; MU2 G0; MU3 G1+G3+G4; MU4 G1+G3+G4; MU5 G2; MU6 G0+G4; MU7 G3+G4; MU8 G4.
- **MODEL** `sim/rngreplaycore.py` + `sim/rngreplay.py`: parses B95 (`evidence/b95_draws.txt:12-25` sha16 32e1a29713db9966): 12 rows, 13 boundary states, 7 seed args; interval k start = seed.arg else boundary k, walks `lcg_steps` via `rngcore.lcg_step` to boundary k+1; value v = state & 0xffff; collapse `lo+((v*(hi-lo))>>16)`; 15 literal ranges rescanned (46 sites) + identity: 107x16=1712 checks.
- **TABLE** (`evidence/b102_rngreplay.txt:21-32`): counts 9,6,12,11,7,11,5,14,7,5,16,4 = 107 == B95 lcg_steps 12/12; firsts 10103..19005; table sha16 c7723491282380c1.
- **UNMODELED**: per-call (lo,hi)/call-site attribution (B101/B96), CRT stream, step-only calls, trailing round-62 seed, non-literal ranges; no box//proc/gdb/binary. **B101 MERGE**: B101/B103/B105 landed during close; optional B101 join now prints per-turn call-site rows vs n (all 12 match True, `evidence/b102_rngreplay.txt:4-17`, never a gate/digest); rotated CHAIN-PICKS VERBATIM (`docs/named-archive-b102-chainpicks-rows.md`, `evidence/b102_named_rotate.txt:2`) for headroom.
- **NEXT**: P60 DONE; next READY slice on origin/main.

## Session 355-b46 — B105: city/report list screen from live state (sim.reportscreen)

- **PICK**: P63/B105 READY on origin/main; branch `milestone/b105`; spine §B105 authored first.
- **ACCEPT**: `python3 -u -m sim.reportscreen` -> `PASS B105: 6/6 gates  digest 7833abaa032e0863` (`evidence/b105_reportscreen.txt:24`), x2 identical; `python3 -u scripts/b105_mutate.py` -> `RUN PASS 9 mutants, NO-OP MU6` (`evidence/b105_mutate.txt:11`): MU1 G0; MU2 G1-G5; MU3 G2-G5; MU4 G3-G5; MU5 G4+G5; MU7/MU8/MU9 G3-G5; MU10 G1+G3-G5.
- **MODEL** `sim/reportscreencore.py`+`sim/reportscreen.py`: live one-round World (18 bases/81 units, year 2150, own_player 3 UNIV); owner bases [0] University Base pop 3 queue 2 Scout Patrol 28,42 == save base-0 decode; owner-2 list 4 rows / owner-5 ids (4,12,16) prove the generalized row builder; PNG 800x600 RGB sha16 9d6048fdec54048f, text digest 8 lines.
- **SCREEN**: Icons.pcx background + B93 MENU/TABS/STATS chrome + right panel CITY REPORT (5 rows) + Script.txt PRODQUEUE listbox pane (xs 500, rect 139,402,639,568) with declared header `City Report UNIV - 1 base`; row `UNIVERSITY BASE size 3 production Scout Patrol`.
- **ROTATION**: NAMED 248,809 B -> rotated two settled full blocks VERBATIM to `docs/named-archive-b105-m377-m340-rows.md` via `scripts/b105_named_rotate2.py`: `## M377` (bullet block 1339->1198 stub, sha1 435c63dad138b94b2686a5cc6419387e057dc7e9) and `## M340` (table block 1912->1458 stub, sha1 04fc676e308c71ce9dda6c1bf7ee655db28a9dba); verify counts table AND bullet claims (`evidence/b105_named_rotate2.txt:2` VERIFY PASS); NAMED 249,138 B with the B105 block (`evidence.py budget`).
- **UNMODELED**: no Script.txt city-report pane (PRODQUEUE geometry reused, header declared); real screen is CPane; no icons/scroll/selection, only the owner's scalar list + 5 summary rows.
- **NEXT**: P63 DONE; next READY slice on origin/main.

## Session 355-p0 — B103: regression drift triage (sim.regress)

- **PICK**: P61/B103 READY; branch `milestone/b103`; spine §B103 first; frozen pre-B103 `data/regress_manifest_b97.json` (canonical sha16 `be03a096fc89607f`, 48 rungs, 11 drift) + `evidence/b97_regress.txt` (sha16 `a835aa5053ac93db`, SUMMARY :57 = 48/37/9/2).
- **ACCEPT**: `python3 -u -m sim.regress` -> `PASS B103: 6/6 gates  digest 195261c7dac6917b` (`evidence/b103_drift.txt:80`), x2 identical; `python3 -u scripts/b103_mutate.py` -> `RUN PASS 25 mutants, NO-OP MU14` (`evidence/b103_mutate.txt:27`; red sets `:1-26`; MU13/15 kill G5/G1; DR<rung> x11 kill rows).
- **DISPOSITIONS** (`evidence/b103_drift.txt:9-21`): 11/11, 0 unexplained. stale-pin 6 pins updated: B45/B58->953df090e2ab3b41, B53->e29afba1c1377442, B64->8fb8e0cc36e7c2c7, B65->7d8e2f6c7f85c3d9, B67->e7b1f713f964c02d; superseded 3 (explained-but-unfixed, stay CHANGED): B60->B66 f6d3159e570d500d, B62->B68 ddc72b9598435a01, B63->B64 8fb8e0cc36e7c2c7; env-clobbered 2 pins unchanged: B49/B56 (autosaves 5..1 rewritten 2026-12-16 22:22-22:23 to years 2168..2172, expected 2208..2212 absent, 0/17 sig, SE 9a574116c6fb750d != 68fd5fcc19aa09ee; not recoverable locally -> env-dependent).
- **MODEL** `sim/regresscore.py` + `sim/regress.py`: `derive_dispositions` reads ONLY frozen manifest+table; `corpus_cause` checks slots 5..1 mtimes/years/sig/SE digest; pins applied once, `known_drift` 11->5 (B49/B56/B60/B62/B63); live 43/3/2, live digest 6d6346881f2e6c02; table digest fbaa5038a83e276e.
- **GATES** (`evidence/b103_drift.txt`): G0 frozen pins+table+applied pins (`:73`), G1 classifier 8+selfchecks 3 (`:74`), G2 derivation+independence+unexplained probe (`:75`), G3 live+ledger+revert probe (`:76`), G4 env cause (`:77`), G5 x2 artifact (`:78`).
- **UNMODELED**: expected autosave corpus not restored; 3 superseded stay CHANGED; board runs 48 accepts and rewrites B49/B56/B64 evidence (restored, not committed); env check local; no box/gdb/binary.
- **NEXT**: P61 DONE; next READY slice on origin/main.

## Session 355-b43 — B101: draw-call attribution on the box

- **PICK**: P59/B101 READY; branch `milestone/b101`; spine §B101 first.
- **ACCEPT**: `python3 -u -m sim.drawcalls` -> `PASS B101: 6/6 gates  digest c57ca2bad13f76be` (`evidence/b101_drawcalls.txt:51`), x2; `scripts/b101_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU10` (`evidence/b101_mutate.txt:10`): MU1/MU2 G0; MU3 G1+G5; MU4 G2+G3+G4+G5; MU5/MU9 G3+G5; MU6 G4; MU7 G5.
- **BOX (n100 Wine+gdb)**: `evidence/b101_hook.gdb` 4a3d7aecc1492fac = B95 10 bps + 0x625a0f/0x625a89 guarded `if $ecx == 0x999fa0` (thiscall; unfiltered 5192 local calls); m54b_clean, `smac_play --turns 12 --no-orders --no-verify` b101a|b101b; logs b101_gdb_a/b 0d2321a77799e753/24a2bdd5e8dabb2b; traces trace_b101a/b 5ffb745b1496aaa2/29c819beff47bdb6; pids 523839/528734; 13 bounds, 9 seeds, 129 events A==B.
- **MODEL** `sim/drawcallscore.py`+`sim/drawcalls.py`: `w0==0x625b06` -> site=w4 via 625af1; `0x625b15` -> site=w2 via 625b08; else direct. Intervals 0..11: 107 advances (all via 625af1; 0 625a89 hits, 625b08 0 static callers), per-turn [9,6,12,11,7,11,5,14,7,5,16,4] == B95 lcg (`evidence/b95_draws.txt:14-25`); 18 pre-t0 + 4 post-t12 outside.
- **SITES** 0x588577 FUN_00585720 76; 0x5ebb62 FUN_005ebb36 6; 0x519d54/0x519dbe/0x51a6fc FUN_00519b00 1/1/1; 0x5aa212 FUN_005aa030 7; all call+5 in `evidence/b101_callsites.txt` b26089e9ec5534f9.
- **GATES** (`evidence/b101_drawcalls.txt`): G0 pins (:45); G1 A==B (:46); G2 vs B95 (:47); G3 sites+census+wrapper probe, site sha 110ab5cf hist sha 3ceab871 (:15-37,40,48); G4 chain 12/12 walked 107+7 (:41,49); G5 digest x2 (:50).
- **ROTATION** (merge): settled full blocks B66 -> `docs/named-archive-b101-b66-rows.md` and M380 -> `docs/named-archive-b101-m380-rows.md` VERBATIM (`scripts/b101_named_rotate*.py --verify` PASS); NAMED 250,726 -> 249,875 B.
- **UNMODELED**: only 0x625a0f/0x625a89 entries attributed; pre/post draws; 2-level stack; CRT; step path probe-only; no box in accept.
- **NEXT**: P59 DONE; next READY slice on origin/main.

## Session 355-b42 — B100: founding timing law (sim.foundtime, BLOCKED)

- **PICK**: P58/B100 READY on origin/main; branch `milestone/b100`; spine §B100 first.
- **ACCEPT**: `python3 -u -m sim.foundtime` -> `PASS B100-PROBE: 7/7 gates  digest 6ceb163b990935f0` (`evidence/b100_foundtime.txt:26`), x2 identical; `python3 -u scripts/b100_mutate.py` -> `RUN PASS 7 mutants, NO-OP MU8` (`evidence/b100_mutate.txt:9`): MU1 G0+G6; MU2 G1+G6; MU3 G2+G6; MU4 G3+G6; MU5 G4+G6; MU6 G5+G6; MU7 G6.
- **DECODED** `sim/foundtime.py`: FUN_0055f650 callers = FUN_0050d140 (`shard_013.c:2170`), FUN_0056cdf0 (`shard_014.c:13716`). FUN_005aa030 callers = FUN_0048b9a0 (`shard_009.c:9362`, tech-pick chain FUN_005ab000), FUN_0059ce10 (`shard_015.c:14436`, caps 3/4/5), FUN_0059ec90 (`shard_015.c:16401`). Ordering: FUN_005208f0 FUN_00520540 (visit) < FUN_00556690 (strategy) < FUN_005a1ad0 (`shard_013.c:11659,11666,11668`); FUN_00520c10 `:11787,11795`; FUN_00521070 `:11984,12130`. Visit FUN_004ef6d0: income add (`shard_012.c:20695`), governor FUN_004e5ae0 (`:20707`) calls FUN_004f6030 (`:14831`, 30,475 B, 0 RNG) and FUN_004e5560 (`:14832`, head store `:14650`), pay loop `:20711`, gate `:20722`; visit `_rand` sites `:21785,21873,21882` all after the prelude. Save 18/18 bases pending 0, 12 distinct stale heads (base0 2).
- **BLOCKED**: traces carry only the 9 aggregate fields, so Colony Pod completion rounds need the undecoded per-round governor FUN_004f6030 choice; verdict DERIVED from those premises, predicted None; P58 BLOCKED, PASS B100 not claimed.
- **REVIEW #507** 10 fixed: G4 visit RNG sites + governor call edges (no false zero-ref); G5 derived probe; G0 trace B; G1 42 shards; G4 head distinctness; G6 declared PINS; NAMED full-path; NEXT_PROMPT metrics.
- **ROTATION** (merge): M375+M359+M356 VERBATIM -> `docs/named-archive-b100-m375-m359-m356-rows.md` (`evidence/b100_named_rotate.txt:4`); NAMED 250,731 -> 249,784 B.
- **UNMODELED**: governor, 0x94e5a8/0x94eca8 site gates, unit movement, destroy r14; no box//proc/gdb/binary.

## Session 355-b41 — B104: combat batch 6 — air-drop direction encoding (`local_c ^ 4`) + combat message layer

- **PICK**: P62/B104 READY on origin/main; branch `milestone/b104`; spine §B104 authored first; no box.
- **ACCEPT**: `python3 -u -m sim.combat6` -> `PASS B104: 8/8 gates  digest 8c95574833afef75` (`evidence/b104_combat6.txt:20`), x2 identical; `python3 -u scripts/b104_mutate.py` -> `RUN PASS 11 mutants, NO-OP MU12` (`evidence/b104_mutate.txt:14`): MU1 G0; MU2 G1; MU3 G1; MU4 G2; MU5 G3; MU6 G4; MU7 G2+G4; MU8 G5; MU9 G5; MU10 G6; MU11 G7.
- **MODEL** `sim/combat6core.py` + `sim/combat6.py`: (1) `airdrop_dir(local_c) = (local_c&7)^4`: FUN_004cf4c0:2137 calls FUN_00550350(..., uVar9^4, 0) at the ring arrival tile (tx+DX[local_c], ty+DY[local_c]); FUN_00550350 masks dir &7 (`shard_013.c:36405`) and stores facing `0x9332a1 = dir` when `DAT_00920434!=0` (:36447); `DIR[i^4] = -DIR[i]` so the animation lands on target; facing iff anim (`local_8 && local_14`) && flag. (2) 16 tokens / 17 sites, 2 sinks: advisor `FUN_00483470(token,dur,0,pcx)` via `FUN_004265f0/FUN_004075d0` -> `FUN_00407600(&DAT_00997528)` -> `5f0583` (live `m40a_gdb.log:72-73` id=HASROAD), script pane `FUN_0048ee00(PTR_s_SCRIPT)` -> `48eef0` -> `407600`. COMBAT*=5000, gate `flag_920434&&def==human`, 6 slots; refusals + NONCOMDROP x2 = -5000 + sm pcx, gate `marks&1&&owner==human`; MADEAIRDROP/MADEORBITAL script pane, gate `local_8&&owner!=human`, sel `drop_range<=0x92a280`; MORALE/2 -5000 batwon_sm; SURPRISE -5000; AIRSCRAMBLE 5000; HUSKS 5000 NUM0. captions 15/16 (COMBATRETREATED none).
- **CORRECTION**: B98 `airdrop5` lacks FUN_004cf4c0:1950-1957 (enemy base + non-combat weapon -> NONCOMDROP); `airdrop6` models it (B98 digests pinned).
- **OPEN**: `DAT_00920434` label (B85 human-present; `m77gate1.gdblog:56` solo reads 0; M738 netgame flag) -> literal `flag_920434`.
- **UNMODELED**: $-formatting/tables, 0x8f7944 lists, timer guards, 550350 draw, 555030 ZOC, UI, PRNG. No box.
- **ROTATION** (merge): NAMED 250,219 -> 249,728 B; settled full blocks M338+M339 moved VERBATIM to `docs/named-archive-b104-m338-m339-rows.md` via `scripts/b104_named_rotate.py` (`evidence/b104_named_rotate.txt:1`, verify PASS).
- **NEXT**: P62 DONE; next READY slice on origin/main.

## Session 356 — round 11 prep: answer P58 (production state / founder-call capture) + LCG consumers (P64-P68)

- s355 outcome: 5 DONE + P58 BLOCKED. B101 drawcalls PASS 6/6 c57ca2bad13f76be (evidence/b101_drawcalls.txt:13-40,51: 6 call sites -> 6 callers: FUN_00585720 bulk draws, FUN_005ebb36 turn-0 6 draws, FUN_00519b00 1/turn from turn 5, FUN_005aa030 7 draws at turn 10; 107 draws == B95 lcg_steps). B102 rngreplay PASS 5/5 9a6a9efdeb249dbd. B103 drift PASS 6/6 195261c7dac6917b (11/11 dispositions: 6 stale-pin, 3 stale-pin-superseded, 2 env-clobbered; board 43 OK/3 CHANGED/2 FAIL). B104 combat6 PASS 8/8 8c95574833afef75. B105 reportscreen PASS 6/6 7833abaa032e0863. B100 foundtime BLOCKED: question = per-turn production state / founder-call capture (evidence/b100_foundtime.txt:2).
- s356 prep: P64/B106 sim.lcguse (b44), P65/B107 sim.prodvisit (b42), P66/B108 sim.rngledger (p0), P67/B109 sim.diplo2 (b41), P68/B110 sim.mapscreen (b46); b43 answers P58 (P58-ANS), then P58 -> READY rung B111.

## Session 356-b46 — B110: main map screen from live state (sim.mapscreen)

- **PICK**: P68/B110 READY on origin/main; branch `milestone/b110`; spine §B110 authored first.
- **ACCEPT**: `python3 -u -m sim.mapscreen` -> `PASS B110: 5/5 gates  digest e9809e13361fa58f` (`evidence/b110_mapscreen.txt:23`), x2 identical; `python3 -u scripts/b110_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU8` (`evidence/b110_mutate.txt:10`): MU1 G0; MU2 G1+G4; MU3 G2+G4; MU4 G3; MU5/MU6 G4; MU7 G0+G1+G4; MU9 G2.
- **MODEL** `sim/mapscreencore.py`+`sim/mapscreen.py`: live state = one B44 round over m54b_clean; save grid 64x64 cells (terrain/owner nibbles, mask dword, owner_rows); map pane rect (0,25,800,548) = INGAME_HUD 800x600 inset by `sim.hud` `HUD_TOP_BAR (0,0,799,24)` / `HUD_STATUS_BAR (0,548,799,591)`; G0 pins the 14 MAP*-named pane ids (no view pane); scale 8; grid 144,30,656,542 512x512 (pane-height remainder 3<8, padding 11 px); all 4096 tiles; overlay base>unit>improvement>terrain (IMASK 0x81eca87c), lowest-index owner (owner_bad 0 + synthetic probe), no selection.
- **NUMBERS** (`evidence/b110_mapscreen.txt:11-13`): counts base 18/unit 27/improvement 926/terrain 3125; 18 bases/81 units/45 unit tiles/934 improved; overlap 18/8/2; reversed precedence changes 971 tiles exactly; 33 declared palette entries, 31 used in PNG. PNG sha16 d8817ae009439c37; text sha16 782a44c0890af59c (8 lines).
- **ROTATION**: NAMED 249,776 B -> rotated B26/M343/M314/B78/M324/B59/M337/M384 settled full blocks VERBATIM to `docs/named-archive-b110-b26-m343-m314-b78-rows.md` (`scripts/b110_named_rotate.py --verify` PASS, `evidence/b110_named_rotate.txt:9`; per-claim + conf labels carried); NAMED 249,909 B with B110 block.
- **REVIEW #512** 10 findings fixed: occupancy lowest-index tuples + owner probe (MU9); bar geometry from sim.hud + no-view-pane gate; residual prose; palette wording; hidden-tile model marker; owner_rows gated; used-colour PNG gate; tautology removed; rotation conf/B78 parser + per-claim verify; extra rotations.
- **UNMODELED**: no Script.txt map-view pane (HUD-inset rect, flat colour tiles); no terrain art/minimap/fog/cursor/selection; unknown mask bits ignored; save grid not planet.MP; one sim round, no input.
- **NEXT**: P68 DONE; next READY slice on origin/main.
- **MERGE HEADROOM** (after B106/B107 landed pushing NAMED over 250k): rotated 19 settled full blocks verbatim to `docs/named-archive-b110-m389-rows.md` via `scripts/b110_named_rotate2.py` (verify PASS; no footing-cited rows), compacted B110 block to 870 B -> NAMED 249,393 B.

## Session 356-b41 — B109: diplomacy state machine (sim.diplo2)

- **PICK**: P67/B109 READY on origin/main; branch `milestone/b109`; spine section B109 appended first; no box.
- **ACCEPT**: `python3 -u -m sim.diplo2` -> `PASS B109: 8/8 gates  digest 5243883b33d00232` (`evidence/b109_diplo2.txt:70`), x2 pass digest same (`:68-69`); `python3 -u scripts/b109_mutate.py` -> `RUN PASS 9 mutants, NO-OP MU10` (`evidence/b109_mutate.txt:12`): MU1 G0; MU2/MU3 G1; MU4 G1+G2+G4; MU5 G3+G4+G5; MU6 G4; MU7 G5; MU8 G6; MU9 G7.
- **MODEL** `sim/diplo2core.py` + `sim/diplo2.py`: 6 states NONE/CONTACT/TRUCE/TREATY/PACT/WAR from word A (AT_WAR 0x10 > PACT > TREATY > TRUCE > commlink 0x8); REPS PACT 0x3, WAR 0x80000118 (0x80000108 lacks 0x10, first bug caught by G3 tbl). G1 builds 6x5 table through dump-extracted `FUN_00551a20` program (`scratch/m574/text.txt`, 161 insns `b20f5818dee2d861`) and `Relations.set`: 30/30 agree, digest `dfa17ce451cf8b29` (`:36`); all 16 recorded B36 events re-execute (`:36`). G2 classifier 2560 words/768 classify pairs (`:38`). G3 transcript via `Diplomacy2.apply` 16/16 (`:56`). G4 pact+lease 0x43/cell50, t50 -> 0x3/cell0 state PACT; B39 host vectors; B40 S1 (`:60`). G5 reused B57 run `e309f628c0c0e92a`/base `4c5edb1a92011258`, 270/270 `ai_rows` trace rows, Diplomacy2 replay == B57 A/B/C, hist `NONE=40 TRUCE=12 WAR=12` (`:63`). G6 x2; G7 B36/B51/B57 live `b20f5818dee2d861`/`5ead80dcdc5f76f7`/`e309f628c0c0e92a` (`:67`,`:65`).
- **ROTATION** (merge): B55+B59 VERBATIM -> `docs/named-archive-b109-b55-b59-rows.md` (`scripts/b109_named_rotate.py --verify` PASS, `evidence/b109_named_rotate.txt:3`); NAMED 249,776 -> 249,997 B (B109 block 550 B).
- **UNMODELED**: live AI attitude is B57 fixture; B-bit nouns; expel caller; save/UI; no box//proc/gdb/binary.
- **NEXT**: P67 DONE; next READY slice on origin/main.
- **REVIEW #515**: 10 findings triaged — fixed 1 (G4 mid-ticks 0..49), 2 (B39 v1-v4/host/skip parsed at runtime), 5 (NAMED G6 cite :68-69), 6 (G2 direct state_of↔classify on low bytes), 7 (ai_rows empty-allowed guard), 8 (G1 laws on both directions/executors), 10 (NEXT_PROMPT full paths + newline); dismissed 3 (G3 already full-word mirror==post; added full_sym), 4 (bare `:N` = B104/B105 convention, review_lint PASS), 9 (MU8 = B104 MU10 `_line` salt idiom; G6 payload is rows+digest). Digest 5243883b33d00232 unchanged after fixes; mutate RUN PASS 9 mutants NO-OP MU10.

## Session 356-b42 — B107: production-visit phase, statically decoded parts (sim.prodvisit)

- **PICK**: P65/B107 READY on origin/main; branch `milestone/b107`; spine §B107 authored first.
- **ACCEPT**: `python3 -u -m sim.prodvisit` -> `PASS B107: 8/8 gates  digest c58c2c752b8271fe` (`evidence/b107_prodvisit.txt:33`), x2 identical; `python3 -u scripts/b107_mutate.py` -> `RUN PASS 9 mutants, NO-OP MU10` (`evidence/b107_mutate.txt:11`): MU1 G0+G6; MU2 G1+G5+G6; MU3 G2+G6; MU4 G3+G6; MU5 G4+G6; MU6 G5+G6; MU7 G6+G7; MU8 G6; MU9 G5+G6; MU10 NO-OP.
- **MODEL** `sim/prodvisitcore.py`+`sim/prodvisit.py`: order facts FUN_005208f0 phase order [00520540,00556690,005a1ad0]; FUN_00520540 loop `FUN_004f5a70(iVar1)` (shard_013.c:11570) -> FUN_004ef6d0 (shard_012.c:24182); call chain income add (:20695) / guards (:20693-20694) -> governor gate (:20700-20706) -> FUN_004e5ae0 (:20707) -> FUN_004f6030 (:14831)+FUN_004e5560 (:14832) head store (:14650) -> pay loop (:20711) price :20715*:20720 gate :20722 -> colony branch plan==8 && world_byte==1 && capacity>1 (:20737-20738).
- **CAPS/CALLERS**: FUN_0059ce10 _rand()%3 tuples (0x1e,6,2,3,5)/(0x3c,0xc,3,4,6)/(0x50,0x10,4,5,6) -> caps (3,4,5); startup_cap(draw) [3,4,5,3]; FUN_0055f650 callers exactly (shard_013.c,2170,FUN_0050d140),(shard_014.c,13716,FUN_0056cdf0); plan8 predicate anchored.
- **TRACE**: 5 synthetic cases: income applied/skipped, governor gate from flags/human bit, pay price gate, storage arithmetic, colony branch, outcomes; governor choice None/UNMODELED, head_source synthetic-input.
- **ROTATION**: NAMED 249,776 -> 249,421 B after rotating B55+B59 VERBATIM to `docs/named-archive-b107-b55-b59-rows.md` (`scripts/b107_named_rotate.py --verify` PASS); NAMED 249,944 B with B107.
- **UNMODELED/OUT OF SCOPE**: governor item choice FUN_004f6030 (30,475 B), founder-call capture (P58-ANS/B111), exact FUN_004e40a0/FUN_005ac950 prices, non-colony completion arms, UI/event arms; no box//proc/gdb/binary; no P58 dependency.
- **NEXT**: P65 DONE; next READY slice on origin/main.

## Session 356-B44 — B106: LCG draw-use decode

- **ACCEPT** `python3 -u -m sim.lcguse` -> `PASS B106: 5/5 gates  digest 6be3af3f2bdf58cb` (`evidence/b106_lcguse.txt:47`; blob 3762 B); `python3 -u scripts/b106_mutate.py` -> `RUN PASS 7 mutants, NO-OP MU8` (`evidence/b106_mutate.txt:9`).
- **BYTES** `evidence/b106_sites.txt` sha16 dcce6143a65b5280 (objdump raw bytes via `scripts/b106_capture_sites.py`; local programs/terran.exe, NOT run by accept); shards 013/015/018 sha16 pins in `evidence/b106_lcguse.txt:3-4`.
- **DECODE** 6 sites, 36 exact-line body anchors (`shard_015.c:1989,2026,2029,2035,2036,2051,22082-22086`; `shard_018.c:4879-4882`; `shard_013.c:8181-8186,8192,8204,8419-8420,8451-8452`): 0x588577 raw slot -0x50 <- call FUN_00584640 -> [ebp-0x50], guard DAT_0091c62c==0, consumer cmp esi,edx jl 0x5888a4, 85 draws; 0x5ebb62 (0,0xffff) while([obj+0x400]==0) store [obj+0x400], 6; 0x519d54 raw imm 100 max global 0x985af4 -> max(100,global) idx*0x130, 7; 0x519dbe (0,0x16) switch 22 arms, 1; 0x51a6fc (0,0x14) draw+1 fallback ring idx 0x67850c after 9-ring loop, 1; 0x5aa212 raw inc slot -4 <- call FUN_005a90a0 -> [ebp-4] (+1), human bit 0x985b10, argmax 0..0x58, 7.
- **TABLE** G3 per-interval per-site 12x6 parsed from B101 evidence G3 rows (sha16 3ceab8711f8105d7 == log hist, `evidence/b106_lcguse.txt:27-39`); per-turn totals == B95 == B102 [9,6,12,11,7,11,5,14,7,5,16,4]; site totals [85,6,7,1,1,7] sum 107; table sha16 b077ad705c71e392 (`:40`).
- **ROTATION** NAMED 249,776 -> 248,801 B; settled full blocks B55+M314+M343+B26 moved VERBATIM to `docs/named-archive-b106-b55-rows.md` via `scripts/b106_named_rotate.py` (verify ok, bidirectional tokens, stub/archive idempotency guard); B106 block -> 249,815 B.
- **PITFALL** bytes `83 fe 59` and `8a 0d 10 5b 98 00` each occur twice in FUN_005aa030 (guard vs tail / two legs): pick the right one; `shl` ModRM reg is /4, operand is rm. Review #513 P1 fixes: raw push + def-chain links, exact anchor lines, B101 evidence row parse, 7 mutants NO-OP MU8.

## Session 356-P0 — B108: forced-seed per-turn RNG ledger (`sim.rngledger`)

Slice P66. Rung authored at end of `BUILD_SPINE.md` (B108). `python3 -u -m sim.rngledger` ->
`PASS B108: 5/5 gates  digest e7b72ac44cf32bde` (`evidence/b108_rngledger.txt:123`), run x2 identical.
`python3 -u scripts/b108_mutate.py` -> `RUN PASS 7 mutants, NO-OP MU8` (`evidence/b108_mutate.txt:9`).
Ledger: 107 events over 12 intervals (interval, position, site, caller fn, raw value), joining B95
boundary states (`evidence/b95_draws.txt:13-27`), B101 per-interval per-site histogram (23 rows, sha16
3ceab8711f8105d7, `evidence/b101_drawcalls.txt:13-37`) and B102 reconstructed values
(`evidence/b102_rngreplay.txt:19-32`, digest 9a6a9efdeb249dbd). Gates: G0 pins + three-source parse;
G1 per-interval per-site counts == B101 histogram (23 blocks, total 107); G2 ledger values == B102
reconstruction (0 mismatches); G3 structure + R-ORD1; G4 x2 digest, blob 10116 B, schema
smac-rngledger/1. RECONSTRUCTION RULE R-ORD1 stated in rung/evidence/artifact: B101 pins per-interval
counts only, so within-interval order = ascending-site blocks in B102 draw order — deterministic
reconstruction, NOT claimed literal hook-log order. Rotated CHAIN-BUILDS verbatim to
`docs/named-archive-b108-chainbuilds-rows.md` (sha1 502d6ada239daf91af78c5f62a729f448ee63772, verify
PASS) for NAMED headroom (248,929 B). UNMODELED: hook-log order, per-call (lo,hi) args, CRT stream,
reseed events.

## Session 356-b43 — P58-ANS: forced-seed production calendar + founder-call capture (box n100)

- **PICK/BOX**: P58 blocked_on answered on n100 (Wine+gdb, m54b_clean, forced clock 0x12345678); branch `milestone/p58-ans`. Hook `evidence/p58_hook.gdb` (sha16 d4c33a22c540d2ce; 15 bps, 5 forced-clock sites); two independent 30-turn runs `p58a2`/`p58b2`: `evidence/p58_gdb_a.log` fcbec079caa07052, `evidence/p58_gdb_b.log` be82c7d23cdbb472 (1159 events each, streams equal), traces `evidence/trace_p58a.jsonl` 53d98f53832f6b44 / `trace_p58b.jsonl` b9283909573a23e8 (30 rows 2151..2180, canonical turn series equal). Forced clock verified at `evidence/p58_gdb_a.log:45-50` (CRT/LCG seeded 0x12345678 = 305419896).
- **ACCEPT**: `python3 -u scripts/p58-ans_probe.py` -> **`PASS P58-ANS: 6/6 gates  digest 5eca84b5e553b6ee`** (`evidence/p58_prod.txt:202`), x2 identical; `python3 -u scripts/p58-ans_mutate.py` -> `RUN PASS 25 mutants, NO-OP MU7` (`evidence/p58_mutate.txt:26`): MU1 G0, MU2 G0+G3, MU3 G2, MU4 G3, MU5 G1+G4, MU6 G5, MU7 NO-OP, MU8 G0 clock, MU9 G0+G3 snap, MU10 G0 aipod, MU11/MU12 G4 live turns, MU13-MU19+M25 G3, MU20 MU21 G0 counts, MU22/MU23 G0+G2 calls, MU24 G3 destroy round. G5 blob digest aa1e59b6acb68ae4 1410 B.
- **FOUNDERS** (`evidence/p58_prod.txt:8-13`, raw `evidence/p58_gdb_a.log:454-455,600-601,715-716,958-959,1149-1150`): 5 founders r62/r66/r69/r75/r79 = years 2162/2166/2169/2175/2179, units 62/61/55/75/85, owners 6/1/1/5/1, tiles (20,48)/(48,26)/(43,25)/(27,25)/(46,30), results base 18/18/19/20/21; every one has same-round AIPOD(plan 8)+PODCALL(caller 0x0056cf17) -> FOUNDCALL(caller 0x00563d8b, nameptr 0) -> FOUNDRES, and result == the new row index in the next boundary snapshot (owner/tile match).
- **CALENDAR** (`evidence/p58_prod.txt:5,14-201`): 574 BASESNAP rows over 30 boundaries; counts 18->22 with transitions 2163:+1, 2166:-1, 2167:+1, 2170:+1, 2176:+1, 2180:+1; destroy = base (16,4) owner 5 gone at 2166 (round 65); owner transfers (2156, 15,11,1->2), (2164, 20,10,1->2), (2167, 12,6,5->2), (2174, 4,4,5->2). 216 QUEUE events (4 at y=2150 + 212 run) all join a boundary snapshot by owner+tile; first-event head_before == boundary head 152/153 tile-years, the one break y=2170 (5,11) 130->135 = a production completion in the visit; 59 intra-year head chains 0 bad; 21 Colony Pod (item 0) choices, 14 switches; item 2 Scout Patrol 19 (names from `sim/ai.py:87`).
- **TRACE ATTRIBUTION (G4)**: live founder turns = round-50 = [12,16,19,25,29], live destroy turn = 15 (round 65); trace n_bases deltas are [12,14,16,19,25,28] — rows 14 and 28 have state_after.year == event year (2165 destroy, 2179 founder) so the trace attributes those two one turn early; the other four founder rows show event year+1. Boundary snapshots: 2179=21/2180=22, 2165=19/2166=18 (`evidence/p58_prod.txt:6,200`). The B111 BUILD fire must compute founding rounds from the law against live year/round labels, not trace delta positions.
- **PITFALLS**: a breakpoint at FUN_004e5ae0 entry (VISIT) crashes the game deterministically (SIGSEGV 0x5f6fe5) after base 11 owner 1 picks item 64 — production state must come from FUN_004e5560 entry + boundary snapshots; key head reconciliation by tile (x,y), not base index/owner (destroy shifts indices, captures reset owner/head).
- **QUEUE/REGISTRY**: P58 -> READY rung B111 (`SLICE_QUEUE.md:90`, evidence/p58_prod.txt pin sha16 9e0f1a60694070c7). NAMED rotated M374+M336+M370 VERBATIM to `docs/named-archive-p58-ans-m374-m336-rows.md` (`scripts/p58_named_rotate.py --verify` PASS, `evidence/p58_named_rotate.txt`), origin/main NAMED 249,981 -> 249,219 + P58-ANS 778 B = 249,997 B. Next: BUILD P58 (B111).

- **REVIEW #516** (7 findings fixed/dismissed): G3 now asserts destroy round 65 from boundary round 66 and all 216 QUEUE joins (incl. y2150->2151 snapshot); G2 asserts AIPOD<PODCALL<FOUNDCALL and immediate FOUNDRES; G4 uses computed early/normal rows (14/28 early, 12/16/19/25 normal); G5 builds the blob independently from runs A and B; mutant coverage 7 -> 25 (clock, all event counts, transitions/drops/transfers, heads, item2, switches, destroy round, snapshot counts); rotation verify now checks claim prefixes; top-line digest is a printed stamp, the pinned digest is G5 blob aa1e59b6acb68ae4. New verdict digest 5eca84b5e553b6ee; file sha16 9e0f1a60694070c7.

## Session 357 — round 12 prep: the honest-score round — build B111 from the captured calendar (P58, P69-P73)

- s356 outcome: 5 builds + P58-ANS. B106 lcguse PASS 5/5 6be3af3f2bdf58cb; B107 prodvisit 8/8 c58c2c752b8271fe;
  B108 rngledger 5/5 e7b72ac44cf32bde; B109 diplo2 8/8 5243883b33d00232; B110 mapscreen 5/5 e9809e13361fa58f;
  P58-ANS PASS 6/6 5eca84b5e553b6ee (evidence/p58_prod.txt pin 9e0f1a60694070c7: 574 snapshots, 216 queue
  events, 21 Colony Pod choices, 5 founders at live turns 12,16,19,25,29, destroy at 15; trace deltas
  misattribute turns 14/28). P58 -> READY rung B111.
- s357 prep: P58/B111 sim.foundtime (b42, head READY); P69/B112 sim.govchoice (b44); P70/B113 sim.calendar (p0);
  P71/B114 sim.destroy (b41); P72/B115 sim.screens (b46); P73/B116 cal50 box (b43). NAMED at 249,997/250,000 B:
  rotate a FULL block first.

## Session 357-B41 — B114: destroy + owner-transfer law

- B114 sim.destroy PASS 7/7 digest fd8ae4a37bb8affe (`python3 -u -m sim.destroy`; `evidence/b114_destroy.txt:32`, 4591 B); `python3 -u scripts/b114_mutate.py` -> RUN PASS 14 mutants, NO-OP MU16 (`evidence/b114_mutate.txt:16`).
- Capture_Base FUN_00507ef0 guard (`shard_012.c:34692-34697`): param_3==0 && !recapture && !(flags&0x40000) && FUN_0059a3e0==0 && (pop>1 || (0x985b10&rec+0xa)!=0 || net) && (--pop==0) -> destroy FUN_004e4e10 (:34698); else (:34702-34718, destroy arm skips the :34712 store) owner:=new, g18:=0, prev/g7=0x32.
- RETRACTION: FUN_004e4e10 compaction is shift-left memmove (`FUN_0064bf70(&rec[k],&rec[k+1],(count-k-1)*0x130)`, `shard_012.c:14453-55`), not B10/basefound last-record; confirmed by 2166 snapshot (17->16) and 2168 QUEUE indices.
- Corpus 574 BASESNAP rows / 30 boundaries: 5 appends, 4 transfers, destroy (2166, slot 16, (16,4) owner 5, pop 1). 3/4 transfers matched by capture arm; (2174,(4,4)) residual -1 UNMODELED. Destroy attributed to pop-1 starvation arm (human-seen literal false: m54b_clean tile+4=0x20, human mask 0x08, 6 human units idle). Cede FUN_005437d0 body :30298-30468 has 0 pop-array refs (byte-gated G4). G6 accumulates the 552 non-event pop deltas {0:516,+1:24,-1:12}, bound {-1,0,+1} holds.
- 15 FUN_004e4e10 call sites / 13 functions censused, lines re-read. NAMED: 9 settled full blocks (B70/B98/B93/B85/B80/M335/B92/B104/B96) rotated verbatim to `docs/named-archive-b114-rows.md` (verify PASS `evidence/b114_named_rotate.txt`); r12 peons had already rotated B110/B77/P29-ANS/B52/B106 to their archives; stubs preserve PASS+digest, B85 pipe-in-claim fixed. NAMED 249,999 B.

## Session 357-b46 — B115: screen walk from live state (`sim.screens`)

- Slice P72/B115 DONE. Authored `**B115**` in BUILD_SPINE.md first (definition, accept, oracle,
  gates, mutants, DECLARED UNMODELED).
- Accept: `python3 -u -m sim.screens` -> `PASS B115: 6/6 gates  digest 524938965f524c18`
  (`evidence/b115_screens.txt:29`; strip 2400x600 76047 B sha16 c01ebe0470e0bbc7
  `evidence/b115_strip.png`). Mutants `python3 -u scripts/b115_mutate.py` -> `RUN PASS 7 mutants,
  NO-OP MU8` (`evidence/b115_mutate.txt:9`; MU1 G0 pin, MU2 G1 double live_state, MU3 G2/G4/G5
  order swap, MU4 G3 back salted frame, MU5 G4 strip shifted, MU6 G4 line dropped, MU7 G5 schema).
- Shared state: ONE `BC.live_state()` world (2150, 18 bases/81 units, own_player 3) feeds
  B93/B105/B110 models (digests 4057d1dc377af633 / 7833abaa032e0863 / e9809e13361fa58f == their
  pins; PNGs 876aab3935fa5453 / 9d6048fdec54048f / d8817ae009439c37). `ScreenStack`: enter base->
  report->map (third enter refused), back map->report->base (root refused); revisited frames equal
  first-visit frame digest + PNG sha16 (`:26`). Frame digests fa069aac01a92f57 / 54c9e8986fdc7556 /
  ae6fa2ce5f2f8f78; walk digest dbe547525197dde4; x2 fresh-stack rebuild equal (`:28`).
- NAMED: rotated ONE settled FULL block VERBATIM — B77 (1164 B, sha1
  0b7dfe939d540d3541d0aad2c669f288841df7a1) -> `docs/named-archive-b115-b77-rows.md`; stub + new
  B115 block; B113 had independently rotated B77 (same sha1) -> main archive, my duplicate archive dropped
  on merge; merge-head rotation of B95 VERBATIM -> `docs/named-archive-b115-b95-rows.md` leaves NAMED 249,939 B.
- Review #519 fixes: `ScreenStack` renders models lazily on enter/back (cached on revisit);
  G3 compares full PNG bytes + png_len, G4 ties forward records to strip bytes, G1 compares full
  model blobs, G5 walks a fresh stack, `text_lines` derives order from artifact, `main` re-reads
  the written strip (`evidence/b115_screens.txt:30` DISK ok).
- DECLARED UNMODELED: screen transition animation/timing and input semantics beyond enter/back;
  B93/B105/B110 unmodeled rows carry over. No box, /proc, gdb or binary load.

## Session 357-P0 — B113: calendar model (sim.calendar)

- **PICK**: P70/B113 READY; branch `milestone/b113`; spine §B113 authored first.
- **ACCEPT**: `python3 -u -m sim.calendar` -> `PASS B113: 7/7 gates  digest 88f4713ae2b865af` (`evidence/b113_calendar.txt:27`), x2 same; `python3 -u scripts/b113_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU8` (`evidence/b113_mutate.txt:10`): MU1 G0; MU2 G1+G6; MU3 G2+G6; MU4 G3+G6; MU5 G4+G6; MU6 G5+G6; MU7 G6; MU9 G3-G6; MU8 NO-OP.
- **MODEL**: `sim/calendarcore.py`+`sim/calendar.py` parse p58_prod.txt (sha16 9e0f1a60694070c7): 30 blocks 2151..2180, 574 base-count sum, 153 listed tile-years / 212 run queue events (21 item0, 14 switches, 17 item2; footer 216 = 212 + items 2x2,-3x2), 59 intra-year continuations, 5 founders r62,66,69,75,79 -> res 18,18,19,20,21 (next-snapshot join 5/5), destroy drop (2166,(16,4),5) = r65, event 2165, live 15.
- **MAPPING/SERIES**: live turn k<->year 2150+k; live_turn = parsed event year-2150 = round-50 (founders 12,16,19,25,29; destroy 15; parsed FOUND year / drop boundary); mapping dg 51d086960e067434 (`evidence/b113_calendar.txt:14`); series dg d301c514c4a1ab59 (`:16`) = [18x12,19x3,18,19x3,20x6,21x4,22] == headers.
- **TRACE**: trace_b82a (e4bf6767cc3168ec)/b82b (f31ddcfcd3f649be) 30 rows 2151..2180, equal; 28/30 match; turns 14 (2165 18v19) and 28 (2179 22v21) early (destroy r65/founder r79); deltas 12,14,16,19,25,28 vs live 12,15,16,19,25,29 (`:20-21`).
- **ROTATION**: NAMED 249,997->249,955 B; B110+B100+B77 VERBATIM -> `docs/named-archive-b113-b110-b100-b77-rows.md` (`scripts/b113_named_rotate.py --verify` PASS, `evidence/b113_named_rotate.txt:4`); B113 block 842 B.
- **REVIEW #518**: NAMED cites fixed; mapping anchored parsed years; POLICY_ITEMS read from sim/ai.py; MU7 counter; MU9 destroy anchor; intra-year claim reworded.
- **UNMODELED**: full 574 roster (text: 153 event tile-years only); 4 y2150 events footer-only; governor choice (B112), destroy rules (B114), trace generation.
- **NEXT**: P70 DONE.

## Session 357-b42 — B111: founding timing law (sim.foundtime)

- **ACCEPT**: `python3 -u -m sim.foundtime` -> `PASS B111: 7/7 gates  digest 123bf955e3225459` (`evidence/b111_foundtime.txt:28`, 1805 B pin); `python3 -u scripts/b111_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU8` (`evidence/b111_mutate.txt:10`).
- **LAW** `sim/foundtimecore.py::timing_law` reads ONLY the 574 BASESNAP rows (`evidence/p58_gdb_a.log` fcbec079caa07052): boundary Y = state after live turn Y-2151 (round Y-2101); added tile -> founder (result = snapshot index), dropped -> destroy, owner change -> transfer. Predicted founders live 12,16,19,25,29 (rounds 62,66,69,75,79; owners 6,1,1,5,1; tiles (20,48),(48,26),(43,25),(27,25),(46,30); results 18,18,19,20,21), destroy live 15 (r65 (16,4) o5), 4 transfers; series == 18+adds-drops at 30 turns (`evidence/b111_foundtime.txt:13-16`).
- **QUEUE/CHAIN**: 216 QUEUE events in 155 chains, 61 links bad 0, 21 item0, 14 switches (`evidence/b111_foundtime.txt:11`); AIPOD 149 -> PODCALL 128 -> FOUNDCALL 5 (0x563d8b) -> FOUNDRES 5 == chain; shard_014 FUN_0056cdf0->FUN_0055f650->FUN_004cca50 plan 8 zero RNG (`evidence/b111_foundtime.txt:8`).
- **TRACE TARGET**: trace_b82a/b 30 rows equal; raw deltas [12,14,16,19,25,28]; rows 14/28 state_after.year == event year (2165, 2179) -> live map 14->15 destroy, 28->29 founder; live founders [12,16,19,25,29] + destroy [15], 0 missing/extra, not prefix (`evidence/b111_foundtime.txt:19`).
- **ANTI-COPY (G5)**: no trace/FOUND*/founder tokens in timing_law; synthetic 4-boundary rows yield expected add/drop series [1,2,1,2]; removing (20,48) from snapshot 2163 moves that founder 12->13 (`evidence/b111_foundtime.txt:22`).
- **UNMODELED**: governor choice (P69/B112), destroy rules (P71/B114), FUN_0055f650 site gates + movement/MP; no box//proc/gdb/binary.
- **REGISTRY**: P58 DONE (B111). NAMED rotated B67+B52+P29-ANS+B106 VERBATIM (`evidence/b111_named_rotate.txt:9`, VERIFY PASS): 249,939 -> 248,971 -> +789 = 249,760 B. B100 probe = sim/foundtime_b100.py. Next: P69/B112.

## Session 357-b44 — B112: governor item-choice law probe (FUN_004f6030, BLOCKED)

- **PICK/ACCEPT**: P69/B112 READY; branch `milestone/b112`; spine §B112 first. `python3 -u -m sim.govchoice` -> `PASS B112: 8/8 gates  digest 84cba8762bdc1283` (`evidence/b112_govchoice.txt:25`, `BLOCKED B112` :26); x2 == pin; `python3 -u scripts/b112_mutate.py` -> `RUN PASS 10 mutants, NO-OP MU10` (`evidence/b112_mutate.txt:12`): MU1-9,11 red G0-G7; MU10 NO-OP.
- **DECODE** (`sim/govchoicecore.py`, `shard_012.c`): FUN_004f6030 @0x4f6030 30,475 B (:24338-29064), 7 calls in FUN_004e5ae0, head store :14650; base=-1-param_1 (:24526-24536); items design id>=0 (:27467,:27483) or facility -(1..71) (:28574,:28581,:28613,:28954,:29010); slots [-38,99999,99999] (:25672); prio 0x100, tech bits, dup mask 0x9c/4=39 x2 (:28626,:27406-27449,:24979,:28623,:28842), formula `(((pet*prio*0x400)/(w+0x400))*8)/(dur+8)` (:28807), fallback :29027-29055, out :29016/:29023/:29059.
- **CORPUS**: 216 = 212 calendar (`evidence/p58_prod.txt:15-197`) + 4 y=2150 (`evidence/p58_gdb_a.log:51-54`, `p58_prod.txt:5`); hist :198; ITEM0 :199 == derived 21, item0 events set == calendar; item0=21, switches=14; baseline 121/216 == HEADS :201; rows `evidence/b112_govchoice.txt:28-246`.
- **BLOCKED** (derived): 163 DAT globals; capture has 6 base fields only; 16 required inputs in body absent from capture keys (0x95da9c buildings, 0x94e7a8 tech, 0x8f0d60 state, +13) -> evaluable 0/216 from missing_fields, law None -> law match n/a (d216). Q: capture buildings+tech/energy per visit?
- **ROTATION**: NAMED 249,930; rotated B106+B103, B110+B100+B107, P29-ANS+B98+B93+M308+B70+B52, B58+B80+B82 (`b112_named_rotate*.py`, `docs/named-archive-b112-rows.md`, `--verify` PASS); stubs verbatim.
- **REVIEW #521**: evaluable derived (MU11); parsed P58 pin (MU1); item0 set check; 0/14 dropped; faithful stubs; NEXT_PROMPT restored; rotate1..3 patched.
- **PITFALLS**: prod=212 cal events only; QUEUE min live != snapshot (178/212); ITEM0 sorted.
- **NEXT**: P69 BLOCKED; next READY slice.

## Session 357-b43 — P73/B116: forced-seed 50-turn production/founder capture (box n100)

- **PICK/BOX**: n100 Wine+gdb m54b_clean, hook `evidence/p58_hook.gdb` sha16 d4c33a22c540d2ce (unchanged; 15 bps, 5 forced-clock sites), `run_p58.sh 50a 50` / `50b 50`; logs `evidence/p58_50t_a.log` sha16 4d7ec26c3ff5aeaa / `evidence/p58_50t_b.log` 65a4cf008fbcce87 (2428 events each, streams equal); traces `evidence/trace_p58_50t_a.jsonl` ba1229b18a67a8d1 / `trace_p58_50t_b.jsonl` 9c1cf07d64f25908 (50 rows 2151..2200, canonical equal; seeds 684671041/1696414967, pids 741669/763165).
- **ACCEPT**: `python3 -u -m sim.cal50` -> **`PASS B116: 6/6 gates  digest d92d900d52639612`** (`evidence/b116_cal50.txt:434`), x2 identical (file sha16 c039a7c103626cd5); `python3 -u scripts/b116_mutate.py` -> `RUN PASS 32 mutants, NO-OP MU27` (`evidence/b116_mutate.txt:33`). G5 blob dcab7782a95a9306 2824 B.
- **CAPTURE** (`evidence/b116_cal50.txt:2-7`): 51 BOUNDARY (years 2151..2200), 1089 BASESNAP, 554 QUEUE (4 y2150 + 550 run) all join snapshots, heads 355/356 match break (2170,(5,11),130,135), 194 chains 0 bad, item0 Colony Pod 30 (22 switch), item2 22; counts 18->27; drops [(2166,16,4,5),(2188,63,51,6),(2192,12,48,6)]; 5 owner transfers; 12 founders (r62..r96, years 2162..2196), 326 AIPOD / 273 PODCALL chain ok.
- **MAPPING G4**: P58 30t founders re-found at LIVE turns [12,16,19,25,29] (r62,66,69,75,79; first5 == `evidence/p58_prod.txt:9-13`), r65 destroy LIVE turn 15 (2166,(16,4),owner5); mapping digest 010268e08e132711 (sha16 over canonical mapping rows); 50t trace deltas [12,14,16,19,25,28,30,34,35,36,38,39,40,46] == B88 50t list.
- **QUEUE/REGISTRY**: P73 -> DONE (`SLICE_QUEUE.md`). After merge with origin/main (other lanes rotated B106/B110/B95), rotated B105+B102+B108 VERBATIM to `docs/named-archive-b116-b105-b102-b108-rows.md` (verify PASS); NAMED + B116 block. NEXT_PROMPT trimmed to <=12,000.
- **PITFALLS**: unchanged p58 hook prints 32 base slots; 50t max 27 bases, so no hook edit needed. Box clean after run B (rc=0).

## Session 358 — round 13 prep: answer P69 (richer capture) + honest re-measure with the B111 law (P74-P78)

- s357 outcome: 5 DONE + P69 BLOCKED. B111 foundtime PASS 7/7 123bf955e3225459 (evidence/b111_foundtime.txt:5-25:
  574 snapshots, timing law predicts founders live turns 12,16,19,25,29 + destroy 15; anti-copy predictor reads
  production state only). B113 calendar PASS 7/7 88f4713ae2b865af (evidence/b113_calendar.txt:27). B114 destroy
  PASS 7/7 fd8ae4a37bb8affe (evidence/b114_destroy.txt:32). B115 screens PASS 6/6 524938965f524c18
  (evidence/b115_screens.txt:29). B116 cal50 PASS 6/6 d92d900d52639612 (evidence/b116_cal50.txt:434).
  B112 govchoice BLOCKED (evidence/b112_govchoice.txt:26):
  governor score reads per-base buildings 0x95da9c, faction tables 0x94e7a8/0x927a68/0x94d828, DAT_008f0d60 —
  missing from P58 capture (evidence/b112_govchoice.txt header; P69 blocked_on).
- s358 prep: b43 P69-ANS (extended capture, then P69 -> READY B117); P74/B118 sim.playlaw (b42); P75/B119
  sim.govstate (b44); P76/B120 sim.labels (p0); P77/B121 sim.pacts (b41); P78/B122 sim.uiwalk2 (b46).

## Session 358-b43 — P69-ANS: per-visit governor-input capture (box n100, extends P58)

- **Q** (P69 blocked_on): will a capture snapshot base buildings + faction tech/energy at each visit? **ANSWER PROVIDED**:
  `evidence/p69_hook.gdb` sha16 3f878986a838392c (P58 15 bps + gdb-python emitters, forced clock 0x12345678) snapshots
  at each QUEUE visit (0x4e5560) the visited base record 0x130 B (0x95da10+b*0x130; buildings bitset 0x95da9c, flags
  0x95da40, int 0x95daa4), owner faction record 0x20bc (0x94d434+o*0x20bc; tech 128x16 @+0x1374, energy @+0x3f4),
  owner strategy block 0x59c (0x927a68+o*0x59c, asm 4fcd58), 8-faction cross-read slices, and the DAT_008f0d60 player
  state struct 0x140 B; at each BOUNDARY (0x51f554) player state + all 8 faction records + unit table (0x933278);
  once at y=2151 static item table 0x984d38 + design table 0x98ada8.
- **TRAP CAUGHT**: DAT_008f0d60 is a POINTER VARIABLE whose value IS the visited base record address 0x95da10+b*0x130
  (asm 4f612f/4f6134/4f96a7 vs Ghidra pseudo: field offsets = 2x pseudocode, `evidence/p69_playerstate_asm.txt:5-6`);
  ps[:0x130]==brec for 216/216 events.
- **CAPTURES**: `run_p69.sh a 30` / `b 30` from m54b_clean: `evidence/p69_gdb_a.log` sha16 624e86b3f3594c76,
  `evidence/p69_gdb_b.log` sha16 cb422e7a22ab51d7 (1451 lines each; A==B 1406 events ordered, only ASLR/LWP pid header
  lines differ; 216 QUEUE/P69, 31 BOUNDARY, 574 BASESNAP, 30 P69S, 1 P69T; owners {1:29,2:59,4:21,5:34,6:58,7:15};
  building ids [1,2,3,10,27,28,29,30,31,32,33]; strategy nonzero 15 events; energy 7..30; tech nonzero 247 words).
- **ACCEPT**: `python3 -u scripts/p69-ans_probe.py` -> `PASS P69-ANS: 6/6 gates  digest a44edeab7ed42ccd`
  (`evidence/p69_inputs.txt:261`; canonical `smac-p69inputs/1` blob digest 24afd6b99b005234 len 39514, x2 identical);
  `python3 -u scripts/p69-ans_mutate.py` -> `RUN PASS 29 mutants, NO-OP MU26` (`evidence/p69_mutate.txt:30`).
- **NAMED**: rotated B109+B101+B99+B35 VERBATIM to `docs/named-archive-p69-ans-b109-b101-b99-rows.md` (verify PASS,
  `evidence/p69_named_rotate.txt:5`); NAMED 247,948 B + P69-ANS block 849 B -> 248,797 B pre-merge (248,918 B after the
  s358 merge; B101+B99 stubs resolved to b121's identical-sha1 rotation, B109+B35 keep ours). P69 -> READY B123
  (`SLICE_QUEUE.md:101`); `evidence/p69_inputs.txt` pin cited in its accept.
- **PITFALL**: DAT_008f0d60 is a pointer, not a struct; base record offsets in asm are 2x the pseudocode (+0x38 vs
  +0x1c). Box n100 clean after run B (gdb TERM'd -> detach line appended, terran+wineserver killed).
## Session 358-b42 — B118: honest-score re-measure with the B111 timing law (P74)

- **PICK/ACCEPT**: P74/B118 READY; branch `milestone/b118`; spine §B118 authored first. `python3 -u -m sim.playlaw` -> `PASS B118: 6/6 gates  digest 41ea6380ad620e95` (`evidence/b118_playlaw.txt:29`); `python3 -u scripts/b118_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU9` (`evidence/b118_mutate.txt:11`).
- **SCHEDULE (G1)**: derived solely from P58 captured production state: primary B113 calendar model over `evidence/p58_prod.txt` == independent 574-BASENAP snapshot-diff (`evidence/p58_gdb_a.log`) == pinned literal; founders live 12,16,19,25,29 + destroy live 15 (16,4) o5 + transfers 5,13,16,23; schedule digest 0089f51b505692a3 (`evidence/b118_playlaw.txt:12`). Anti-copy: trace delta founders [12,16,19,25,28], destroy [14] rejected; prod-text + synthetic-snapshot perturb probes react; forbidden tokens [].
- **RUN/SCORE (G2-G4)**: both modes `--new`/`--sav` from golden turn-0; series == 18 + cumulative law events (`evidence/b118_playlaw.txt:14-17`), 30t obs == first 30 of 50t; honest score **9/30 and 9/50 both modes**, first divergence turn 10 (trace turn 9) units_ours 6 vs 7, delta vs B94 (3/30, 3/50) = +6/+6 (`evidence/b118_playlaw.txt:22-24`). m289 30/30 both modes intact (`evidence/b118_playlaw.txt:19-20`); PASS digest x2 == 41ea6380ad620e95, 2351 B (`evidence/b118_playlaw.txt:26-27`).
- **REGISTRY**: P74 -> DONE (`SLICE_QUEUE.md`). Rotated B113 VERBATIM to `docs/named-archive-b118-b113-rows.md` (`scripts/b118_named_rotate.py --verify` PASS; sha1 7f4330bf4a29467e7bc9aa85b8eacb09da333560); NAMED 249,984 -> 249,566 -> 249,993 B with B118 block. NEXT_PROMPT +B118 line, trimmed caps prose (11,832 -> 11,844 B).
- **UNMODELED/PITFALLS**: governor/pod predicate, new-base pop/queue contents, transfer dict-only, no RNG, human B66 slot (turn-10 units_ours 6 vs forced 7 is the honest first divergence). G1 independent impl must not import foundtimecore (own BASESNAP regex). NAMED room after rotation only 434 B -> block 425 B.

## Session 358-b42 — B118 review round (PR #525, 10 findings triaged)

- **REVIEW**: `ai_review.py 525` on qwen3.8-flash-next-abliterated-ud-iq3_xxs truncated at 16384 completion tokens (reasoning 12305) but posted 10 findings; all 10 triaged: 8 fixed, 2 clarified/dismissed with reasons in the PR reply.
- **FIXES**: G4 first divergence recomputed row-by-row independent of `sim.play.score` (`indep_score`) + MU13 tampers `FIRST_DIV`; G2 now compares applied events to independent roster-diff events observed from live `w.bases` via `hooks.round_start`/`on_round` + MU9/MU10 skip destroy/transfers; G1 adds real corpus slices (2162->2163 founder, 2165->2166 destroy, 2155->2156 transfer), 574 unique-row corpus check, transfer index-preservation check, forbidden token `foundtime`, and MU11 misclassifies transfer as destroy+found; G0 pins start base-roster sha `860fb632e50c1386` for both modes; G3 gets actual-score mutant MU12; G1/G2 expectations now derive from the derived schedule (not `EXPECTED_SCHED`); `parse_snaps` rejects duplicate tiles and transfers require same base index; NAMED split to one gate per row with exact mutant mapping.
- **RE-MEASURE**: `python3 -u -m sim.playlaw` -> `PASS B118: 6/6 gates  digest cf5dea41c46b64a5` (`evidence/b118_playlaw.txt:29`, 2427 B pin; `evidence/b118_playlaw.txt:8` G0 roster, `:12` G1 real slices, `:17` G2 roster diff, `:24` G4 indep div); `python3 -u scripts/b118_mutate.py` -> `RUN PASS 13 mutants, NO-OP MU14` (`evidence/b118_mutate.txt:16`). Score unchanged 9/30 9/50 both modes, div t10 uo 6v7, delta +6/+6 vs B94; schedule digest unchanged 0089f51b505692a3.
- **DISMISSED/CLARIFIED**: #5 digest is explicitly the canonical `smac-playlaw/1` result-table digest, not the evidence file (docs + gate text say so); #10 docs overpromise fixed (mutant summary now lists 13 + NO-OP, per-row NAMED mapping, `foundtime` token gate).
- **MERGE WITH B122 (origin/main b837c4f)**: conflicts resolved keeping both sides (B118 + B122 blocks/notes/sections; B122's B113 stub to `docs/named-archive-b122-rows.md` kept, duplicate b118-b113 archive removed). NAMED was 250,413 B after the merge; rotated B115 (704 B, sha1 d88730c0fac15b4ba6fdbced6c35b1afee9ce7d7) + B61 (1022 B, sha1 5d3e471861370702c22e4f8de2682977f27bc191) VERBATIM to `docs/named-archive-b118-b115-b61-rows.md` (`scripts/b118_named_rotate.py --verify` PASS) -> NAMED 249,933 B.
- **MERGE WITH B120+B121 (origin/main 047a17b)**: second merge, conflicts in BUILD_SPINE/NAMED/NEXT_PROMPT/SESSION_CURSOR/SESSION_NOTES resolved keeping both sides; took B120's B115 stub (`docs/named-archive-b120-rows.md`, sha1 d88730c0) and B121's B61 stub (`docs/named-archive-b121-rows.md`, sha1 5d3e4718) as upstream canonical (b118 archive remains as history); merged NAMED 249,851 B (after B121's 15-block rotation) — under 250,000, no extra rotation; NEXT_PROMPT 11,991 B (-13: dropped stale `- B100-B105.` rollup line); SESSION_CURSOR rewritten 326 B.
- **MERGE WITH B119 (origin/main efac0ae)**: third merge, conflicts in BUILD_SPINE/NAMED/NEXT_PROMPT/SESSION_CURSOR/SESSION_NOTES/SLICE_QUEUE resolved (P74 DONE + P75 DONE; B118+B119 blocks/sections kept; B119's rotations kept). NAMED was 250,055 B -> compacted the B118 block (431 -> 369 B, same 6 V rows + MU mapping) -> 249,990 B; NEXT_PROMPT 11,983 B; cursor 331 B.

## Session 358-b44 — B119: governor-input structure map (`sim.govstate`)

- **PICK/ACCEPT**: P75/B119 READY; branch `milestone/b119`; spine §B119 authored first. `python3 -u -m sim.govstate` -> `PASS B119: 8/8 gates  digest a23b95e994b1434f` (`evidence/b119_govstate.txt:22`; layout table :23-31); x2 == pin; `python3 -u scripts/b119_mutate.py` -> `RUN PASS 12 mutants, NO-OP MU14` (`evidence/b119_mutate.txt:14`): MU1 G0+G7, MU2 G1+G7, MU3 G2+G7, MU4 G2, MU12 G2+G7, MU5 G3+G7, MU13 G3+G7, MU6 G4+G7, MU7 G5, MU8 G6+G7, MU9 G6, MU10 G7.
- **LAYOUT** (`sim/govstatecore.py`, shard_012.c d24d8a7353bbfb21): base record 0x95da10 stride 0x130 (short 0x98*2 :24543, byte :24545, int 0x4c*4 :14650) 9 rows: x+0x00 i16, y+0x02 i16, owner+0x04 u8, pop+0x06 i8, flags+0x30 i32 (`&0x100000` :24950), min+0x40 i32, head+0x50 i32, bld+0x8c uint8[8] (21 refs :24690..:27785, resolver FUN_00507410 :34027 fac>>3 / :34028 1<<(fac&7)), cnt+0x94 i32 (0x95daa4, 3 refs). tech/attitude 0x94e7a8 stride 0x105e/faction = 0x82f uint16, 21 refs (13 high-byte *2+1, 8 word); strategy 0x927a68 int32 stride 0x59c, 2 refs; energy 0x94d828 int32 stride 0x20bc via iVar7=(int)pbVar19*0x20bc :24550 (no reassign before :28784), 9 refs, 1 pointer view :26523; player state 0x8f0d60 singleton 25 fields 0x01..0x8c, 156 typed + 11 base-int + 1 word view (:28469) = 168 refs on 160 lines, table digest 5e6156a6aac32550.
- **CAPTURE SPEC** `smac-govstate-capture/1`: `GV y= r= b= o= x= y2= p= h= m= bld=<16hex> cnt=<i32> tech=<8380hex> strat=<i32> energy=<i32> ps=<288hex>`; validator round-trips a synthetic record, rejects each missing required field by name + bad width/type; P58 keys -> missing 6 fields mapping to 6 of B112's 16 missing globals (0x95da9c, 0x95daa4, 0x94e7a8, 0x927a68, 0x94d828, 0x8f0d60).
- **ROTATION**: `docs/named-archive-b119-rows.md` owns B83+B114+B84+B122+B120 (B119+b122 60-char stubs, `scripts/b119_named_rotate.py --verify` PASS); B91+B94+M273+M372 overlap B121's merged archive (`docs/named-archive-b121-rows.md`) so b121 stubs kept, b119 TAGS narrowed to 5; B119 block 489 B -> NAMED 249,624 B at merged head.
- **REVIEW #529** (5 findings fixed): NAMED G7 row cites MU1+MU10 (NO-OP dropped); pop load anchor :24954 (was the :24953 compare); cnt int32 cast asserted at all 3 refs :24960/:24965/:24972; all 21 mask vars' `byte <name> [4];` decls parsed body-local (G2, MU12); tech 13/8 partition split mutant MU13; digest -> a23b95e994b1434f (blob 5483).
- **UNMODELED**: runtime VALUES of the fields (no extended capture yet -> B112 BLOCKED stands); 10 of B112's 16 globals by class only; bitmap extent 8 B (ids 0..63 only).
- **NEXT**: P75 DONE; next READY slice (lane b44 stops).


## Session 358-b41 — B121: pact execution (`sim.pacts`)

- **PICK/ACCEPT**: P77/B121 READY; branch `milestone/b121`; spine §B121 authored first.
  `python3 -u -m sim.pacts` -> `PASS B121: 8/8 gates  digest f6914ed272891e1b`
  (`evidence/b121_pacts.txt:104`, 13025 B), x2 identical; `python3 -u scripts/b121_mutate.py`
  -> `RUN PASS 20 mutants, NO-OP MU20` (`evidence/b121_mutate.txt:23`). Review #527: all 10
  findings fixed (G2 evidence schedule/head literal; G3 full-stream + gate-local tag list + slot
  biconditional; G4 raw-matrix final snapshot; G5 arm cell_post 50 + diff -1; G6 parsed guard;
  G7 evidence-parsed B57 digests; rotate stubs keep claims; MU21 breaks the PASS contract).
- **MODEL**: `sim/pactscore.py` + `sim/pacts.py`: synthetic 3-faction world (0,1,2; human -1)
  50 turns from B109 table + B57 SCHEDULE -> 134 events (45/45/44 per actor; lease 2; contact
  39, truce 21, treaty 18, pact 18, vendetta 18, expel 18); `plan_for` == `ai_rows` 100/100,
  actor 2 KeyError declared; 114 scheduled actions replay through the dump byte program, 2
  leases 0x40/cell 50, 18 expels B|2/A|0x100000; 18 vendettes end 0x80000118 (12 new, 12 ladder,
  2 slot); 12 ends_war; lease cells 49..0 expire t49; 150 snapshots tally N250 C4 TR28 TY24 P24
  W120; stream digest 02654765573e6134, snap eec617e3b827daf6, matrix 3ea13cfcaeb15089. G6
  FUN_004cca50 guard parsed from `ghidra_out/shard_012.c:595-605`: 0x11 / 2 / 0x10, human mask,
  contact flag; 12/12 cases.
- **ROTATION**: NAMED 249,984 -> 249,420 B; rotated 15 settled blocks VERBATIM (B61 B88 B99
  B75 B97 B91 P3-ANS M272 M273 B101 B81 B79 B72 M372 B94) to
  `docs/named-archive-b121-rows.md`; `scripts/b121_named_rotate.py --verify` PASS (claims kept:
  40-char table claim prefixes + bullet lines); B121 block 754 B.
- **UNMODELED**: live AI attitude; slot content seeded 1; no bases/units/pop/energy; B39/B40
  word-B beyond vectors; query branch named not executed.
- **NEXT**: P77 DONE; READY P74/B118, P75/B119, P76/B120, P78/B122.
## Session 358-p0 — B120: trace label-consistency audit (`sim.labels`)

- **PICK**: P76/B120 READY; branch `milestone/b120`; spine §B120 authored first.
- **ACCEPT**: `python3 -u -m sim.labels` -> `PASS B120: 7/7 gates  digest e0d8872a6735d759`
  (`evidence/b120_labels.txt:60`; file sha16 computed in review), x2 identical; `python3 -u
  scripts/b120_mutate.py` -> `RUN PASS 10 mutants, NO-OP MU10` (`evidence/b120_mutate.txt:14`): MU1 G0,
  MU2 G1+G5, MU3 G1, MU4 G2, MU5+MU6 G3, MU7 G4, MU8 G5, MU9 G5 disk readback, MU10 NO-OP.
- **CRITERION** (year-advance-at-start, BUILD_SPINE §B120): row i boundary year `state_after.year` =
  2151+i, live turn = year-2151; delta row flagged when capture boundary series `L[state_after.year]
  != state_after.n_bases`; corrected live turn = first `Y>=label` with `L[Y]==new count`, `Y-2151`.
  `L` from `evidence/p58_gdb_a.log` (30t, series sha16 1dea96bacbd13203) and `evidence/p58_50t_a.log`
  (50t, 7438fa64a98d4f98; first 30 == 30t; 31/51 BOUNDARY = header + 30/50 snapshots).
- **FLAGGED LISTS** (`evidence/b120_labels.txt:15`): 6 capture-oracled traces + 2 self-referential
  invariant traces (m289, b70_50t -> []). b82a/b/p58a/b `[14,28]`, corrected 14->2166/15,
  28->2180/29; p58_50t_a/b `[14,28,36,38,40]`, + 36->2188/37, 38->2192/41, 40->2192/41. Continuity
  anomalies (`:9`): p58_50t_a `[30,32]`, p58_50t_b `[30]`; G4 re-labelled 30t deltas
  `[12,15,16,19,25,29]` == B111 live set (`:18`).
- **ROTATION**: 15 settled blocks rotated VERBATIM to `docs/named-archive-b120-rows.md`
  (`scripts/b120_named_rotate.py --verify` PASS; B115, B111, B61, B75, B88, B79, B99, B73, M287,
  M286, B72, B97, B81, M309, M364; path + anchor coverage); B113/B101 had already been rotated by
  merged B122 to `docs/named-archive-b122-rows.md` so that approved stub was kept; B120 block
  808 B -> NAMED 249,493 B; merge with origin/main (+B122 block 748 B) -> NAMED 249,976 B.
- **REVIEW #528** (10 findings fixed): per-row year gate independent of anomaly pins (G1, MU2
  corrupts a year on anomalous row 30); delta recomputed two ways (state chain vs delta dict);
  G2 asserts 31/51 BOUNDARY events + L window 2151..; digest documented as blob sha16 not evidence
  text; DISK line now reports body bytes/sha16 with a real readback gate (MU9 truncates the
  write); rotation stub keeps claims (table rows without space, bullets), anchors (`:5` etc.) and
  paths, verify checks anchors, `find_block()` returns None when absent; prose 6+2 scope fixed.
- **UNMODELED**: only `n_bases` audited; m289/b70_50t have no capture so label test
  self-referential; no box/proc/gdb/binary.
- **NEXT**: P76 DONE.
## Session 358-b46 — B122: scripted input walk over rendered screens (`sim.uiwalk2`)

- Slice P78/B122 DONE. Authored `**B122**` in BUILD_SPINE.md first (definition, accept, oracle, gates, mutants, DECLARED UNMODELED).
- Accept: `python3 -u -m sim.uiwalk2` -> `PASS B122: 7/7 gates  digest 34440123d7078470` (`evidence/b122_uiwalk2.txt:26`), run x2 same txt sha256 1a1f3bd128786e6e..; strip `evidence/b122_strip.png` 76047 B sha16 c01ebe0470e0bbc7 == B115 strip (`:16`, `:27` DISK ok). Mutants: `python3 -u scripts/b122_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU9` (`evidence/b122_mutate.txt:10`): MU1 G0 pin, MU2 G1 bogus region, MU3 G1/G2/G3/G4/G5/G6 route swap, MU4 G3 salted back, MU5 G4 rejection weakened, MU6 G4 NONE advances, MU7 G5 strip shift, MU8 G6 schema, MU9 NO-OP.
- Model (`sim/uiwalk2core.py`): B74-style region tables from rendered live model geometry — base 20 regions (`menu`5 `tabs`3 `stats`3 `facility`2 `row`2 `button`3 `ok` `cancel`), report 22, map 3 (`hud:top` `pane` `hud:bottom`); pairwise disjoint, centres resolve to self, 8px sweep 0 overlaps; table sha16 32ae8996c183917f / a9a548c0a6ad90c6 / c0a7afb9b3fcfc0a (`:20`). ROUTES: `base.cancel` (Back, `cancel_r` centre 511,569) -> `GOTO:report`; `report.cancel` (511,549) -> `GOTO:map`; all else NONE.
- Walk: step0 base stack `["base"]` d1 frame fa069aac01a92f57; click -> report `["base","report"]` d2 54c9e8986fdc7556; click -> map `["base","report","map"]` d3 ae6fa2ce5f2f8f78; history `[enter,enter]` (`:21`). G3 `back()` returns step frames identical (digest + PNG); G4 OFF_PANE/GAP rejects, NONE no-op, cross-screen gap; G5 strip columns == frame PNGs; G6 fresh stack x2, sha256(blob)[:16] == digest, schema `smac-uiwalk2/1` (`:10-12`, `:25`).
- NAMED: rotated B101 (846 B, sha1 124224bae8111a58b8bc3b8981322c7419f93a30), B113 (842 B, 7f4330bf4a29467e7bc9aa85b8eacb09da333560), B112 (597 B, f7bccd1c771e54220e1286ef8d90d5c1bf9f9de9) VERBATIM -> `docs/named-archive-b122-rows.md` (`scripts/b122_named_rotate.py --verify` PASS); B122 block + stub; NAMED 249,985 B.
- DECLARED UNMODELED: event queue/hover/double-click/keyboard/drag/timing/feedback; B115 stack order taken as-is (Back advances canonical layer); B93/B105/B110 unmodeled rows carry over. No box, /proc, gdb, binary load.

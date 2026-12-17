# Session notes archive — sessions 354-355

Rotated out of `SESSION_NOTES.md` by `scripts/session_rotate.py` to keep the hot
file readable in one context window. Same evidence file paths apply.

Older sessions: `docs/sessions/sessions-353-354.md` — the chain of older archives continues there.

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

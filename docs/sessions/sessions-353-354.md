# Session notes archive — sessions 353-354

Rotated out of `SESSION_NOTES.md` by `scripts/session_rotate.py` to keep the hot
file readable in one context window. Same evidence file paths apply.

Older sessions: `docs/sessions/sessions-352-353.md` — the chain of older archives continues there.

## Session 353-b46 — B93: base screen from live state (sim.basescreen)

- **PICK**: P51/B93 READY on origin/main; branch `milestone/b93`; spine §B93 authored first.
- **ACCEPT**: `python3 -u -m sim.basescreen` -> `PASS B93: 6/6 gates  digest 4057d1dc377af633` (`evidence/b93_basescreen.txt:25`), PNG `evidence/b93_basescreen.png` sha16 876aab3935fa5453 (`:18`); x2 identical; `python3 -u scripts/b93_mutate.py` -> `RUN PASS 6 mutants, NO-OP MU6` (`evidence/b93_mutate.txt:8`): MU1 G0, MU2 G1-G5, MU3 G2-G5, MU4 G1/G3-G5, MU5 G4/G5, MU7 G3-G5.
- **MODEL** `sim/basescreencore.py` + `sim/basescreen.py`: live state = one `sim.ai.simulate(m54b_clean.SAV, planet.MP, alpha.json, 1)` round's World; first base = base 0 (human University Base owner 3 pop 3 growth 0 storage 0 queue 2 facilities [1,8] gross 2 xy 28,42 — equals save decode); labels parsed: faction `alpha FACTIONS[owner-1]`=UNIV, facilities ids 1/8 -> Children's Creche/Biology Lab, production `world.type_name(2)`=Scout Patrol. Screen 800x600 over Icons.pcx (sha16 e1e7e213717bb350): measured fixture chrome from `evidence/fixtures/m45a_post.png` (menu EXPLORE/DISCOVER/GOVERNOR/BUILD/CONQUER, tabs RESOURCE/SUPPORT/PSYCH, left NUTRIENTS/MINERALS/ENERGY, right BASE FACILITIES) + parsed Script.txt `PRODQUEUE` pane (xs=500 caption `$BASENAME0 Production Orders`, buttons Help/Workshop/Design Unit) at measured origin (139,402): rect (139,402,639,588), B55/B68 stacking 16+30+40+60+40=186 B.
- **GATES** (`evidence/b93_basescreen.txt`): G0 pins script 3bd5acf76a8bbfe8 / alpha bac04f33eb692085 / fixture f9d1a85e04ee71bc / Icons e1e7e213717bb350 / sav 74d0f44ab9b9290b + OCR labels + BASE_WORDS (`:19`); G1 live base fields vs save decode + rival base 1 (`:20`); G2 pane geometry/caption (`:21`); G3 content + rects in screen + alt digest (`:22`); G4 PNG 800x600 RGB differs from Icons x2 digest pin (`:23`); G5 determinism x2 (`:24`); text digest lines 8-16.
- **UNMODELED**: real base screen is CPane code (FUN_004ef6d0), not Script.txt — composition of measured chrome + PRODQUEUE pane, not pixel copy; NUTRIENTS/INTAKE/CONSUMPTION/Eco-Damage/commerce/hunger, CHANGE TURNS, map/worker grid, governor/edit controls, RENAME not rendered; no button actions; no box, /proc, gdb, game-binary load.
- **REVIEW #492** 9 findings triaged: rival prose storage/queue (not pop); G1 owner==own_player==3 literal pinned; G3 compares independent EXPECT_MENU/EXPECT_TABS (MU7 added); `item_name` q<64 no facility fallback; NAMED G4 row separates PNG sha vs model digest; OPEN row cites BUILD_SPINE.md; MU1 is deliberately G0-only pin mutant (render path pin = PNG_PIN + differs-from-Icons), reset isolation and duplicate PNG SHA line dismissed as non-defects.
- **NAMED**: merge with origin B91 (832 B block) pushed NAMED over 250k; rotated B86 (1109→1086 B stub, `scripts/b93_named_rotate.py --verify` PASS, `evidence/b93_named_rotate.txt:2`) and settled FULL `## M284` (1244→244 B VERBATIM -> `docs/named-archive-b93-m284-rows.md`, `scripts/b93_named_rotate3.py --verify` PASS, `evidence/b93_named_rotate3.txt:2`); NAMED 249,724 B.
- **NEXT**: P51 DONE; next READY slice on origin/main.

## Session 353-b42 — B90: AI base-founding decision law (`sim.aifound`)

- **PICK**: P48/B90 READY on origin/main `3eb4f48`; branch `milestone/b90`; spine §B90 authored first.
- **ACCEPT**: `python3 -u -m sim.aifound` -> `PASS B90: 6/6 gates  digest ac9f2ef69a4b6e72` (`evidence/b90_aifound.txt:30`); `python3 -u scripts/b90_mutate.py` -> `RUN PASS 10 mutants, NO-OP MU11` (`evidence/b90_mutate.txt:12`): MU1 G0; MU2 G1+G5; MU3 G1+G5; MU4 G1+G5; MU5 G2; MU6 G2+G5; MU7 G3+G5; MU8 G3+G5; MU9 G4+G5; MU10 G5.
- **REVIEW** (PR #493, 10 findings): remediated in follow-up commit — structural `scan_rng`, `parse_startup_tuples` parsed from FUN_0059ce10 bytes, `aa_order` leg-order gate, own-tile regex, evolving-occupancy chooser parity + `diff_ok`, predicate `case==8 esi==0` + `complete`/`missing` events, G0 m54b ledger 18-base check, MU2/3/4 mutate `func_body` bytes, NAMED cites path-pinned (`:4-5`, `:27-28`). Digest pin now `ac9f2ef69a4b6e72`/2240 B. Evidence line cites below were refreshed against the new `evidence/b90_aifound.txt` (same gate layout).
- **MODEL** `sim/aifoundcore.py` + `sim/aifound.py`: decoded FUN_0055f650 (`shard_014.c:7075`): plan byte load (`:7200`), colony predicate `local_48==8` (`:8847-8848,8952`), 25-ring tables `DAT_0067850c`/`DAT_00678990` (`:8871-8872`) loop `local_30<0x19` (`:8950`), own-tile founder `FUN_004cca50` (`:8991`); the whole function has **ZERO CRT/LCG refs** (`scan_rng` = []). Startup FUN_0059ce10 (`shard_015.c:14328`): `_rand()%3` tuple with caps local_24 3/4/5 (`:14378-14398`), `_rand()%8` slot skip (`:14611-14617`), site score `((base+val)*0x20)` (`:14716`) over 0x420-loop (`:14755`), founder `FUN_004e47d0` (`:14761`); FUN_005aa030 weighted leg (`:22077-22114`) = CRT `_rand()` for AI (bit clear), LCG `FUN_00625af1` human only.
- **NUMBERS** (`evidence/b90_aifound.txt`): G0 pins traceA `e4bf6767cc3168ec`, traceB `f31ddcfcd3f649be`, sav `74d0f44ab9b9290b`, shards `f2d37c1231a38f1b`/`fcfcc641560d1d64` (`:7`); G1 anchors all true, `b55_rng []` (`:10-12`); G2 m289 scan 7/7 self-argmax, ungated 6/7 loses fac1(27,29), chooser 26-tile parity 0 mism diff-tile (13,1,15,2) (`:15`); G3 forced n_bases rebuilt 30/30 (turns 7..30 exact; founds rounds 12,16,19,25,28, destroy 14, all sites legal, end 22) (`:18-20`); old recorded-m289 fixture diverges turn 7 19 vs 18 both modes (`:20`); G4 sim.play m289 30/30 both modes, literals (30,30), GOLDEN_NB 30/30, digests new `60350ca38ad13e3d` sav `dc80dd91bdec42ad` (`:23-24`); G5 `smac-aifound/1` 2,240 B digest `ac9f2ef69a4b6e72` x2 (`:27-28`).
- **ROTATION**: none (NAMED had room; B90 block added at top).
- **UNMODELED**: forced trace event TIMING comes from its recorded n_bases deltas (B59/B65 schedule pattern); sites chosen by decoded chooser (no forced founder log); startup placement statically decoded not run; hub per-site gate tables remain B15/B17/B18. No box, /proc, gdb, game-binary load.
- **NEXT**: P48 DONE; next READY slice on origin/main.

## Session 353-b43 — B88: forced-seed 50-turn recording (sim.seedpin50)

- **PICK**: P46/B88 READY on origin/main; branch `milestone/b88`; spine §B88 first (B82 hook reused, sha16 `6ed3e3bffa37d518`).
- **ACCEPT**: `python3 -u -m sim.seedpin50` -> `PASS B88: 5/5 gates  digest 86125120165cd9c7` (`evidence/b88_seedpin50.txt:31`), x2 same digest (blob `smac-seedpin50/1` 11,586 B); `python3 -u scripts/b88_mutate.py` -> `RUN PASS 9 mutants, NO-OP MU10` (`evidence/b88_mutate.txt:11`): MU1-3 G0+G4, MU4 G1, MU5 G2, MU6 G3+G4, MU7 G4, MU8 G2, MU9 G0+G1+G4.
- **BOX (n100 Wine+gdb)**: two fresh 50t sessions from `m54b_clean` (clock 0x12345678=305419896) -> `evidence/trace_b88a.jsonl` sha16 `53605b446190f342` (seed 2142850936, pid 133404), `evidence/trace_b88b.jsonl` `812c486a6280db34` (seed 196462586, pid 166893); gdb logs `evidence/b88_gdb_a.log` (`8d7d0732a09e72ae`) / `b88_gdb_b.log` (`95183eccfeb2e578`) show CRT+LCG states 305419896 (CLIMATE x3). 50/50 rows equal on B82 NORM_KEYS (9 keys asserted); raw 13 keys = NORM+4 harness; harness t/dt/handled/screens differ (50/50/12/12, unmodeled); viol 0; yrs 2151..2200.
- **DRIVER FIX** (`scripts/smac_play.py` `handle_pane`): first attempt stalled turns 31-32 (353.5/350.1 s): `unknown` bar rule clicked HUD `DATALINKS` (333,560), `answer_help_page` missed EXIT (525,344) (`evidence/b88_stall.txt:1-14`, `evidence/b88_stall_a33.jsonl` sha16 `1166ea22febd142f`); y>=560 -> y>=570 (replay Close 575/587 kept); both captures used fixed driver `d0d2579a0abc8141`; box clean.
- **SCORE**: `sim.play` vs forced 50t trace = 6/50 both modes, div turn 7 `n_bases` 19 vs 18 (`evidence/b88_seedpin50.txt:26`), reported not ratcheted; m289 stays 30/30 both modes (dig `953df090e2ab3b41`/`cacf0e33cf43875d`), SCORE pins 30, ratchet null.
- **UNMODELED**: forced traces are a new deterministic sample (not m289/b70/B82); only timeGetTime sites forced; harness t/dt/handled/screens excluded; no RNG order modeled; no box in accept.
- **NEXT**: P46 DONE; next READY slice on origin/main.

## Session 354 — round 9 prep: wire the founding law into the loop + RNG draw schedule (P52-P57)

- s353 outcome: 6 DONE. B88 seedpin50 PASS 5/5 86125120165cd9c7 (evidence/b88_seedpin50.txt:19,26: two 50t forced-seed traces equal 50/50;
  sim 6/50 both modes, div turn 7 n_bases 19 vs 18). B89 rngcensus PASS 6/6 ae0194d0912143e7 (evidence/b89_rngcensus.txt:3: 272 sites,
  91 fns: 92 lcg_draw, 170 crt_rand, 9 lcg_seed, 1 lcg_state). B90 aifound PASS 6/6 ac9f2ef69a4b6e72
  (evidence/b90_aifound.txt:13,21,25: predicate+chooser FUN_0055f650 zero RNG refs; forced trace n_bases 30/30 turns 7-30; m289 30/30 intact).
  B91 board2 PASS 6/6 4bf04dc2a609cf41 (evidence/b91_board2.txt:4,9,12,15). B92 combat4 PASS 8/8 ca850e1e579de04b (evidence/b92_combat4.txt:20). B93 basescreen PASS 6/6
  4057d1dc377af633 (evidence/b93_basescreen.txt:25; PNG sha16 876aab3935fa5453 at :18). P0-P51 all DONE.
- s354 prep: P52/B94 sim.playai (b42), P53/B95 drawsched box (b43), P54/B96 rngattr (b44), P55/B97
  sim.regress (p0), P56/B98 combat5 (b41), P57/B99 unitscreen (b46).

## Session 354-b44 — B96: static RNG draw attribution (sim.rngattr)

- **PICK**: P54/B96 READY; branch `milestone/b96`; spine §B96 written; no box.
- **ACCEPT**: `python3 -u -m sim.rngattr` -> `PASS B96: 4/4 gates  digest 9a4ac988e66311e2` (`evidence/b96_rngattr.txt:149`), two runs identical; `python3 -u scripts/b96_mutate.py` -> `RUN PASS 4 mutants, NO-OP MU5` (`evidence/b96_mutate.txt:6`): MU1 G0, MU2 G1+G2+G3, MU3 G2+G3, MU4 G3.
- **MODEL** `sim/rngattr.py` + `sim/rngattr_graph.py` + `sim/rngattr_pins.py`: re-derives B89 census; parses 42 shards into 10284 headers / 10268 names (6 dup groups), comment-stripped calls against defined names -> 25645 edges / 8927 nodes with out-edges (edge digest 44da037321a3e574); roots FUN_00522240 turn loop, FUN_00522850 main, FUN_0055f650 AI hub, FUN_00556690 AI strategy reach 2666 fns; 91 consumers = 84 reachable + 7 unreachable; witness paths checked hop-by-hop; roles crt_rand 170/60 (168/59 reach), lcg_draw 92/32 (84/27), lcg_seed 9/6 (9/6), lcg_state 1/1 unreach. CRT leaders FUN_0056df40 22, FUN_0059ec90 19; LCG FUN_00546800 22, FUN_00519b00 11.
- **GATES** (`evidence/b96_rngattr.txt:145-148`): G0 B89 census pins 272/91 digest ae0194d0912143e7; G1 graph pins+anchors+roots+posctrl; G2 reachability/witness/roles/top; G3 digest x2 + blob 24917 B.
- **B95**: `sim.drawsched` / `evidence/b95_draws.txt` absent -> optional comparison skipped (`evidence/b96_b95_optional.txt:1-2`), never a gate.
- **NAMED**: rotated settled full `## M381` 2148 -> 1643 B stub VERBATIM to `docs/named-archive-b96-m381-rows.md` (`scripts/b96_named_rotate.py --verify` PASS, sha1 2be0cd0fd1355e78d1d835aab86313f7df7e8a79; `evidence/b96_named_rotate.txt:2`); B96 block 846 B; NAMED 249,837 B.
- **UNMODELED**: dynamic call frequency, indirect/vtable dispatch (zero-direct-caller consumer reported unreachable, not guessed), argument registers/order, duplicate-name merging, RNG laws (B83), per-turn schedule (B95). No box, /proc, gdb, game-binary load.
- **NEXT**: P54 DONE; next READY slice on origin/main.

## Session 354-b46 — B99: unit/status screen from live state (sim.unitscreen)

- **PICK**: P57/B99 READY; `milestone/b99`; spine §B99.
- **ACCEPT**: `python3 -u -m sim.unitscreen` -> `PASS B99: 6/6 gates  digest e97a6b4caf4dd977` (`evidence/b99_unitscreen.txt:28`); `python3 -u scripts/b99_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU6` (`evidence/b99_mutate.txt:10`): MU1 G0; MU2 G1-G5; MU3 G2-G5; MU4 G3-G5; MU5 G4+G5; MU7-MU9 G3-G5.
- **MODEL** `sim/unitscreencore.py` + `sim/unitscreen.py`: live World = one `sim.ai.simulate(m54b_clean.SAV, planet.MP, alpha.json, 1)` round (18b/81u); unit 0 = owner 3 Scout Patrol type 2 xy 28,42 = save decode, +17 order 0 No Orders, +46 home 0xffff -> support by tile University Base; sheet 6 units i 0,3,7,11,15,21 all Scout Patrol 28,42 No Orders (i3..21 +46=0); rival Unity Rover SPARTANS Hold -> Fort Survivalist(12). Screen = Icons.pcx 800x600 + B93 chrome (base-0 stats: NUTRIENTS `-`, MINERALS 0, ENERGY 2) + parsed UNITSELECT props (xs 440) stacked B55/B68/B93 (caption substituted) rect (180,197,620,403), 6 listbox rows = owner sheet + OK/Cancel; panel OWNER UNIT STATUS 5 rows (608,61+11i).
- **GATES** (`evidence/b99_unitscreen.txt`): G0 pins script/alpha/fixture/Icons/sav + OCR + BASE_WORDS + ORDERS 9 (`:23`); G1 live unit vs save decode + sheet + rival (`:24`); G2 pane geometry/caption (`:25`); G3 content+independent pins+5 panel rects (`:26`); G4 PNG x2 != Icons, png b722271395684180, digest e97a6b4caf4dd977 (`:27`); G5 x2 (`:28`).
- **ROTATION**: `## M381` already rotated by B96 on origin; post-merge over-cap: rotated `## M344`+`M348`+`M371` (`docs/named-archive-b99-m344-m348-m371-rows.md`, `scripts/b99_named_rotate2.py --verify` PASS); NAMED 250,732 -> 249,632 B.
- **REVIEW #498**: 10 P2 fixed (cites, prose, rects, MU8/MU9, snapshot, :N); dismissed sha16.
- **UNMODELED**: CPane dialog not Script.txt; origin inferred; HP/moves/morale/arms, HUD panel, SUPPORTEDSELECT (pinned), buttons inert; no box//proc/gdb/binary.
- **NEXT**: P57 DONE; next READY slice on origin/main.

## Session 354-b42 — B94: B90 founding law wired into the play loop (sim.playai)

- **PICK**: P52/B94 READY on origin/main; branch `milestone/b94`; spine §B94 authored first.
- **ACCEPT**: `python3 -u -m sim.playai` -> `PASS B94: 6/6 gates  digest 08b19713d110adbf` (`evidence/b94_playai.txt:29`), x2 identical; `python3 -u scripts/b94_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU9` (`evidence/b94_mutate.txt:10`): MU1 G0; MU2 G1+G5; MU3 G2+G5; MU4 G3+G5; MU5 G4+G5; MU6 G5; MU7 G1+G5 (`_rand(` injected in FUN_0055f650 body); MU8 G1+G5 (plan8 predicate 8->9).
- **MODEL** `sim/playaicore.py` + `sim/playai.py`: `LawExpansion` (B59 expansion hook) applies the decoded B90 hub law to the live loop's colony pods each round: `aifoundcore.site_chooser` (25-ring scan_esi) -> `decision(8, esi)`; founded when `found_predicate(8, 0)` (own tile), esi 1..8 continue, >=9 walk (`_step_pod`); 6 founds (faction 6) rounds 3,3,4,5,5,6 sites (24,56)(23,55)(12,48)(26,52)(25,53)(20,48), series [18,18,18,20,21,23,24...] read from `len(w.bases)` — never from a trace n_bases column; both modes start at golden turn-0 (B58 image sha 74d0f44ab9b9290b == sav pin; 2150, 18 bases, player 3).
- **SCORES** (`evidence/b94_playai.txt:21-24`): vs forced30 (`trace_b82a`) 3/30 both modes, vs forced50 (`trace_b88a`) 3/50 both modes, first divergence turn 4 n_bases sim 20 vs golden 18; law vs m289 also 3 same div; new==sav obs; forced 30t/50t A==B series (G0).
- **REGRESS**: `sim.play` m289 30/30 both modes intact (literals (30,30); digests 60350ca38ad13e3d / dc80dd91bdec42ad) (`evidence/b94_playai.txt:18-19`).
- **ROTATION**: merges with origin kept the other lanes' identical stubs — B96's `docs/named-archive-b96-m381-rows.md` (M381, sha1 2be0cd0fd1355e78d1d835aab86313f7df7e8a79) and B99's `docs/named-archive-b99-m344-m348-m371-rows.md` (M344 70e1cfef…, M348 813a7e52…, M371 e23b859a…); B96's and B99's blocks still pushed NAMED over 250,000, so M367 (8b2aef062e247bdae45e9d3fe3d1124868d5da3a), B32 (30522a79e5626b5a799899a79e9e45d695bd36eb), M382 (571330ca9451f376f91ee5e0c447fb73bea30344) rotated VERBATIM to `docs/named-archive-b94-m367-b32-m382-rows.md` (`scripts/b94_named_rotate.py --tag ... --verify` PASS); NAMED 249,702 B.
- **REVIEW #499** (9 findings): added MU7/MU8 for the FUN_0055f650 law-table anchors + RNG guard (finding 1); divergence labeled 1-based + trace turn (2); spine m289 digests fixed to the 30-turn 60350ca38ad13e3d/dc80dd91bdec42ad pair (3); tautological anti-copy probe removed, pinned divergence is the check (4); `--mode` claim dropped (5); G0 now compares trace A==B on all four fields (6); M377 rotation reverted -> M381 table stub keeps every claim (7); P52 already `--new/--sav` no literal pipe, dismissed (8); NEXT_PROMPT rule restored compressed (9).
- **UNMODELED**: plan byte stood in for by design name Colony Pod; startup caps 3/4/5 decoded (G1) but not run; no RNG; human slot B66; no destroys in law mode. No box.
- **NEXT**: P52 DONE; next READY slice on origin/main.

# NAMED.md blocks B46, B45, B48 - ROTATED VERBATIM (byte-exact) by scripts/b55_named_rotate.py (s347 lane B46 close: B46 own block for the 2.7 KB headroom warning, B45 then B48 for the post-merge budget overrun)

~~~B46
## B46 (s346, BUILD Tier B 8/8, no V rows) — UI skeleton: `sim/ui.py` routes the Script.txt pane corpus -> main menu -> new-game setup screen with decoded PCX/FLIC/CVR, headless render. `python3 -u -m sim.ui --shot` -> **`PASS B46: 8/8 gates`** `2aadba087d2ed01d` (`evidence/b46_ui.txt:32`), writes a 1280x768 PNG, 104,671 colors, deterministic, gate row `evidence/b46_ui.txt:31`); discriminating rival mutant `scripts/b46_mutate.py` 2/2 incl. NO-OP (`evidence/b46_mutate.txt:2`), MU1 fails G6 (`evidence/b46_mutate.txt:3`).
| claim | evidence | conf |
|---|---|---|
| corpus 1,357 panes, ids upper, kinds in {caption,directive,itemlist,button,listbox} | `evidence/b46_ui.txt:9` | B G0 |
| TOPMENU itemlist == 7 recorded items; 10 setup-chain captions exact | `evidence/b46_ui.txt:10`, `evidence/b46_ui.txt:11` | B G1-G2 |
| PCX openinga/monzoom2 1024x768 P+palette via Pillow | `evidence/b46_ui.txt:21`, `evidence/b46_ui.txt:22` | B G3 |
| turn.flc 4,473 B 233x23 **20 frames** @128, sizes 1081+5x196+[132,120]+4x196+[120,132]+5x196+16 tile EOF; frame0 sha16 ddf0b9bc6b8b7dc1 (corrects skill 18x196 arithmetic) | `evidence/b46_ui.txt:23`, `evidence/b46_ui.txt:24` | B G4 |
| Ni.cvr v10.1 scene ACNISL.MAX 5/5 objs 12 frames pile01 22,550 voxels 149 colors | `evidence/b46_ui.txt:25` | B G5 |
| routes SCENARIO/LOADGAME/MULTIMENU/WORLDSIZE exist; SCENARIO->MAPMENU rival fails (MU1) | `evidence/b46_ui.txt:26`, `evidence/b46_ui.txt:30` | B G6 |

~~~B46
~~~B45
## B45 (s346, slice P5, BUILD 9/9, 13 mutants: 12 killers + NO-OP MU11; every gate G0-G8 has a named killer, some shared) — `sim.play`: golden-trace parity + SLICE SCORE (`smac-sim-state/2`); golden = m289 recording (30 turns, seed 137844099, 2150->2180). `python3 -u -m sim.play --new --turns 50 --seed 137844099` -> **`PASS B45: 9/9 gates`** `digest 00a3170639ff7812` (`evidence/b45_play.txt:44`), twice (`:41`); harness 13/13 (`evidence/b45_mutate.txt:14`).
| claim | evidence | conf |
|---|---|---|
| G0 pins 6 inputs sha256[:16]; golden 30 rows seed 137844099 start 18 bases; m289 log 7 FOUND cnt [18,19,20,20,21,22,23] + 2 DESTROY; census POST 23 | `evidence/b45_play.txt:6` | V MU1 |
| G1 golden series: nb_after 18->23, bases_ours all 1, units_ours 6->3->5, continuity | `:10` | V MU2 |
| G2 --new = B41 image (year 2150, nb 23, 7 factions) + B44 loop 50 turns 2150->2200, human 0 actions, B41 digest 77d48caeb9fe3213, header seed == requested == golden | `:14` | V MU3/MU4/MU10/MU12 |
| G3 --new SLICE SCORE=0: turn 1 n_bases 23 vs golden 18 (B41 ledger up front) | `:17` | V MU4/MU5/MU6 |
| G4 --sav SLICE SCORE=3: turns 1-3 equal all 4 fields; turn 4 n_bases 20 vs 18 (B44 founds turn 3) | `:27` | V MU6 |
| G5 comparator: golden self 30; nb@10->10, year@5->5, bo@20->20, uo@17->17; dropped field -> 30; dropped turn 1 -> field turn | `:30` | V MU6/MU13 |
| G6 event log well formed + accounting exact; recorded stream matched prefix 0 of 7 ops ((6,20,48,18) vs sim (6,24,56,18)) | `:36` | V MU7 |
| G7 rivals idle 6 / no-nb 17 / yr+bo 30 (inflated) vs loop 3; seed+1 obs identical, header only; G8 digest 00a3170639ff7812 x2 | `:39`, `:43` | V MU6/MU8/MU9/MU12 |

ROTATED: M373 sha1 `834ab179e0272a9c0623e0017d3ed94398f7d935` -> `docs/named-archive-b45-m373-rows.md` (`b45_named_rotate2.py`), M376 sha1 `f71dc6a4edc760dc956f886bbd3152e32ade6b23`, M285 sha1 `139a3e4207847bd2c458b9b6fea05cf7c137402f` (`b45_named_rotate3/4.py --verify` PASS); M354 is archived on main by B49 (`docs/named-archive-b49-m354-rows.md`).

~~~B45
~~~B48
## B48 (s346, slice P8, BUILD 10/10, 11 mutants: 10 killers + NO-OP MU11; every gate G0-G9 has a named killer, some shared) — save/load round-trip: `sim/roundtrip.py` runs 8-turn `sim.headless` direct, then 3 turns -> `savewriter.build_image(year/cur/tf)` -> `sim.save.parse` -> 5 turns with carried energy == direct tail. `python3 -u -m sim.roundtrip` -> **`PASS B48: 10/10 gates`** `digest 71c8184032c26df1` (`evidence/b48_roundtrip.txt:25`), two builds identical; second shell run `evidence/b48_shell_twice.txt:2`; harness 11/11 (`evidence/b48_mutate.txt:12`).
| claim | evidence | conf |
|---|---|---|
| G0 pins: 3 inputs sha256[:16]-pinned | `evidence/b48_roundtrip.txt:14` | V MU1 |
| G1 direct 8 turns 2150->2158, B6 validate 4/4 by NAME, 7 factions x 8 rounds | `:15` | V MU3 |
| G2 split 3 turns == direct history[0:3]; ends 2153, energy == direct r2 | `:16` | V MU4 |
| G3 image 242,539 B, diff [84] literal (0x66->0x69 at +84, +85=0x08), modeled spans, tail identical | `:17` | V MU2/MU4 |
| G4 reload via sim.save: year 2153 cur 3 tfbit 0 (literals), 18 bases/67 units, full record bytes equal | `:18` | V MU2/MU4/MU9 |
| G5 continuation history == direct[3:] byte-identical (sha 2875e15651d0ada3), final == direct, 4/4 by name | `:19` | V MU2/MU3/MU4/MU5 |
| G6 discriminating: no energy carry differs on 30 economy rows, energy fields ONLY | `:20` | V MU2/MU3/MU4/MU6 |
| G7 discriminating: no-reload 5 turns ends 2155 != 2158 | `:21` | V MU2/MU4/MU7/MU9 |
| G8 second edge r5: image2 == build from original, continuation == direct[5:] | `:22` | V MU4/MU8 |
| G9 determinism: digest x2, image sha x2 AND image bytes, canonical continuation state equal | `:23` | V MU10 |

~~~B48

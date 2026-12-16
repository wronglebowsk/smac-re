# NAMED.md `## B45` - ROTATED VERBATIM (byte-exact) by scripts/b53_named_rotate.py (s347, B53)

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

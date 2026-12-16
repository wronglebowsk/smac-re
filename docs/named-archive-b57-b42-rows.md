# NAMED.md `## B42` - ROTATED VERBATIM (byte-exact) by scripts/b57_named_rotate.py (s347 lane p0, B57 headroom rotation)

~~~B42
## B42 (s346-b42, BUILD 7/7, 11 mutants: 10 killers + NO-OP MU8; every gate G0-G6 has a killer) — research: live=alpha-1 table map, chooser eligibility FUN_005aa030, depth/rescale FUN_005a6d40, ledger, M90 completion->pick parity (`sim/research.py`). `python3 -u -m sim.research` -> **`PASS B42: 7/7`** `d53e4aa1f5cb07a0` (`evidence/b42_research.txt:10`), x2 identical (`:8-9`); harness 11/11 NO-OP MU8 (`evidence/b42_mutate.txt:12`).
| claim | evidence | conf |
|---|---|---|
| G0 pins: alpha sha `bac04f33eb692085`, traces `01dd50ac3d05d9d1`/`8474e93889a532ac`, 89 alpha / 88 live rows, bounds 0x59/0x58, two decodes agree | `evidence/b42_research.txt:1` | V MU1/MU9 G0 |
| G1 live index = alpha-1 (6/6 names 10 Alloys..45 IndAuto), 12 Disable rows, Alloys p=(Subat 11, IndAuto 45) | `:2` | V MU2 G1 |
| G2 6 recorded picks eligible under recorded known-facts; p1/p2 bit-drop, fac0, slot 0x58 and out-of-range red; empty-mask eligibles == [0..5] (the 6 leaves) | `:3` | V MU3 G2 |
| G3 depth leaf=2, AGrav d=14; rescale(255,14)=4662 and floor shape (255,2)=32640 (255,1)=65280 (7,3)=597; mini depths 2/1; unscaled->0 rescaled->1 | `:4` | V MU4/MU11 G3 |
| G4 strict-max ties keep first index 0; fac 0 -> -1; 0x200 human+labs continuation -> 1; human faction refused without callback (UNMODELED FUN_00625af1) | `:5` | V MU5/MU10 G4 |
| G5 360 (rate,income,cum0) combos formula==round-ledger oracle; 6@2->12, 5@2->12, need0->10, income0->None | `:6` | V MU6 G5 |
| G6 6 picks 7-way idx/fac/round agreement == recorded PICKS; 4 CONS->pick same-round pairs; pick rounds {74,77,79}, ENT rounds same, CTRL-only 75/76/78; fac5 slot 0x957ba8; names AGrav/DigSent/Integ/Surface; digest twice | `:7`, `:8-9` | V MU7 G6 |
| UNMODELED: FUN_005a90a0 scoring (recorded index consumed as observation), human FUN_00625af1 (refused), which rate int is RDT cost, bVar14, 0x200 datum 0x98adee, 12 Disable rows, engine slot 0x58 (alpha supplies 88 live rows), ledger check timing vs income, M90 Alloys prereq mismatch (OPEN) | BUILD_SPINE B42 | OPEN |

~~~B42

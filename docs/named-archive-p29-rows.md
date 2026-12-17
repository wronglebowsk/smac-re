# NAMED.md `## B69` - ROTATED VERBATIM (byte-exact) by scripts/p29_named_rotate.py (s351 lane b43, P29-ANS headroom rotation)

~~~B69
## B69 (s349-b43, P28, 5/5, 9mut NO-OP MU9) — combat law vs a recorded live fight (`sim/combatrecord.py`). `python3 -u -m sim.combatrecord` -> **`PASS B69: 5/5 gates`** `digest 5867277359c94474` (`evidence/b69_combatrecord.txt:17`); 9/9 (`evidence/b69_mutate.txt:10`); rotations `evidence/b69_named_rotate.txt:2`, `evidence/b69_named_rotate2.txt:2`.
| claim | ev | conf |
|---|---|---|
| G0 capture 55/689/264/18 shape, stride 52, sha16 0d837676bce64596 + provenance header, FUN_00502cd0 anchors, alpha 21/10/7 | `evidence/b69_combatrecord.txt:6` | V MU1 MU2 |
| G1 hit rule rA>rD -> defender damaged else attacker, struck byte +1, 2 live ties -> defender, 689/689 | `evidence/b69_combatrecord.txt:8` | V MU3 |
| G2 per-hit dmg == hit_damage (25 psi fights, 173 hits), maxHP == 10*clamp(reactor,1,3) + plan 0x0c -> 1 (15 designs), death at maxHP, persists 18 | `evidence/b69_combatrecord.txt:10` | V MU4 MU5 |
| G3 combat.resolve replays recorded designs/morale/rolls (exact roll consumption) -> winner/rounds/damage 47/47 | `evidence/b69_combatrecord.txt:12` | V MU6 |
| G4 unmodified base visible live: A==attack_strength 8/47, D==defense_strength 17/47; rest caller modifiers | `evidence/b69_combatrecord.txt:14` | V MU7 MU8 |
| OPEN: caller modifiers (SE (SE+8)/16), all reactor 1, 7 blank-design + 1 retreat excluded | `evidence/b69_combatrecord.txt:18` | OPEN |


~~~B69
~~~M329
## M329 (s307, pick (viii), STATIC, zero box; ACCEPT `python3 -u scripts/m329_scratchtree.py` -> 13/13, digest `757e40a7ed04abda`, 2 runs byte-identical; harness `scripts/m329_mutate.py` 26/26, base reddened `[]`) - `FUN_0041a8f0` = `ui_governor_options_pane(widget, page)`. FULL-LENGTH TABLE VERBATIM at `docs/named-archive-m329-rows.md:5` (sha1 `ccee72a56f16b4b4`); this stub governs, one line per claim

| # | claim (one line) | conf |
|---|---|---|
| 1 | `FUN_0041a8f0` (1,403 B) is a thiscall member of the widget singleton `0x6a9480` (`mov edi,ecx`) | V |
| 2 | exactly 4 direct `e8` call sites / 4 owners (`0x41e3bd`, `0x49b306`, `0x4a9e0e`, +1) | V |
| 3 | naming basis: the only `push imm32>=0x400000` in frame = `0x6899ec`='GOVOPTIONS' @`0x41aba5` -> save writer `0x6267a5` | V |
| 4 | 3 chains in the frame fold to stride 304 = the own-faction base array `304*idx+0x95da10` | V |
| 5 | `ds:0x99aa38` = the pack staging dword: 20 stores, 19 legs, 19 distinct record masks | V |
| 6 | write-back: of the 19 legs, 11 resolve to a direct `or mask @addr` on the record | V |
| 7 | `0x94d600`-field census: exactly 8 refs, 3 writers (2 textual forms of one site) | V |
| 8 | `[rec+0x38]` bit `0x40` = the ARRIVAL test @`0x41ade4`, after the publish, arg==0 phase only | V |
| 9 | 6 rivals refuted on the printed numbers (free function / cursor-driven / unit array / dword overwrite / ...) | V |
| 10 | mutant sets MEASURED (`M329_MUT_MEASURE=1`): 25 scored + 1 NO-OP, every gate covered | V |
| 11 | OPEN: what the 19 record bits MEAN (4 published, 15 stay); who fills the scratch `+0x00..+0x18` in other frames | OPEN |
| 12 | REVIEW meta: this rotation family (`m329_named_rotate*.py`) already moved two settled blocks out of NAMED.md | meta |
| 13 | REVIEW box time: ZERO - everything is `scratch/m574/text.txt` + `ghidra_out/index.csv` | meta |

Every `V` row above is the archived row's verdict verbatim: its mutant (MU1-MU25) and its `evidence/m329_*.txt:line` cites stay in `docs/named-archive-m329-rows.md` (same row order), so no V row here is unattested.
~~~M329

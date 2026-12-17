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
~~~B14
## B14 (s241, BUILD 10/10) - the hub scan + walk dispatch EXECUTABLE: sim/podscan.py
Ring tables as literals RING_DX/RING_DY (25 entries; provenance
evidence/b14_ring_table.txt, the file-image dump of .rdata 0x67850c dx /
0x678990 dy via scripts/b14_ring_dump.py; sim/ never loads the exe). Order
facts: 0=(0,0); 1-8 the m2 diamond (1,-1)(2,0)(1,1)(0,2)(-1,1)(-2,0)(-1,-1)
(0,-2); 9-24 the m4 diamond ascending, 21=(4,0) 22=(-4,0) 23=(0,4) 24=(0,-4).
scan_esi = M291 strict site-value argmax (score = rec byte2 high nibble;
eligibility cat-flag equality + byte3 owner-equality + rec+9 bit 0x20 clear +
unoccupied; ties keep the closer); a site is self-argmax iff scan_esi == 0.
dispatch_leg: esi 0 -> founder, or msg 0x2408 under msg_gate(global!=0 AND
owner==human) (s240); 1..8 continue (no order); 9..24 walk (order 0x62 at
walk_target = pod tile + ring entry, map-wrapped). The live ISS tile= field
records the target X ONLY. ACCEPTANCE: python3 -m sim.selftest --b14
programs/saves/m54b_clean.SAV -> PASS B14: 11/11 (evidence/b14_podscan.txt:23).
s241 review round (both P1s CONFIRMED by bytes, fixed): the scan keeps
best VAL [ebp-0x24]/best INDEX [ebp-0x84] with strict updates (full
argmax, no first-better shortcut); candidates are X-WRAPPED (0x469010,
call 0x5638b9) but Y BOUNDS-CHECKED (0x469060, call 0x5638d2) - Y never
wraps; the ISS tile arg is the wrapped X only. DECLARED UNMODELED: 0x94e5a8/0x94eca8 tables, the
0x4e3c00 no-go, the rec+8 bit-0x1000 zero-leg / FUN_005aff90 lazy value,
the ISS target-Y field.

~~~B14

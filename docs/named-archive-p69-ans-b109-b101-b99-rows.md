# NAMED.md `## B109`/`## B101`/`## B99`/`## B35` - ROTATED VERBATIM (byte-exact) by scripts/p69_named_rotate.py (s358 lane b43, P69-ANS headroom rotation)

~~~B109
## B109 (s356-b41, P67, 8/8) — sim.diplo2. PASS B109 8/8 digest 5243883b33d00232 (evidence/b109_mutate.txt:12; evidence/b109_diplo2.txt:70).
| claim | ev | conf |
|---|---|---|
| G0 161i b20f5818dee2d861 pins | `:3` | V MU1 |
| G1 30/30 dfa17ce451cf8b29==bytes;16/16 | `:36` | V MU2 MU3 |
| G2 2560w;G3 16ev | `:38`,`:56` | V MU4 MU5 |
| G4 lease50/expelS1; G5 B57 digest e309f628c0c0e92a 270r | `:60`,`:63` | V MU5 MU6 MU7 |
| G6 x2 5243883b33d00232; G7 B36/B51/B57 | `:68-69`,`:65` | V MU8 MU9 |
| OPEN AI=B57; B-bits | `:70` | OPEN |

~~~B109
~~~B101
## B101 (s355-b43, P59, 6/6, 8mut NO-OP MU10) — `sim.drawcalls`: LCG draw-call attribution on box. `python3 -u -m sim.drawcalls` -> **`PASS B101: 6/6 gates  digest c57ca2bad13f76be`** (`evidence/b101_drawcalls.txt:51`; mut `evidence/b101_mutate.txt:10`).
| claim | ev | conf |
|---|---|---|
| G0 hook 4a3d7aecc1492fac 12 bps ecx guard; logs/traces pins; 13 bounds | `:45` | V MU1 MU2 |
| G1 129 events + 9 seeds + bounds equal A==B; probes | `:46` | V MU3 |
| G2 per-turn [9,6,12,11,7,11,5,14,7,5,16,4] == B95 lcg 107 | `:47` | V MU4 |
| G3 6 sites 4 fns call+5 in census `:42`; site sha 110ab5cf hist 3ceab871; wrapper probe | `:15-37,40,48` | V MU4 MU5 MU9 |
| G4 chain 12/12 one step each, walked 107+7 | `:41,49` | V MU6 |
| G5 digest x2, blob 51017 B | `:50` | V MU7 |
| UNMODELED: pre/post draws 18/4, CRT, 2-level stack | `:11` | OPEN |
~~~B101
~~~B99
## B99 (s354-b46, P57, 6/6, 8mut NO-OP MU6) — `sim/unitscreen` -> **`PASS B99: 6/6 gates  digest e97a6b4caf4dd977`** (`evidence/b99_unitscreen.txt:28`, `:N` = that file's line); mut `evidence/b99_mutate.txt:10`.
| claim | ev | conf |
|---|---|---|
| G0 pins script/alpha/fixture/Icons/sav + OCR + BASE_WORDS + ORDERS | `:23` | V MU1 |
| G1 18b/81u; unit0 Scout Patrol owner3 28,42 home0xffff->University Base No Orders; sheet 6 ids 0,3,7,11,15,21; rival Unity Rover | `:24` | V MU2 |
| G2 UNITSELECT xs440 caption subst rect 180,197,620,403 6 rows | `:25` | V MU3 |
| G3 menu/tabs literals, stats, panel+5 rects, sheet rows | `:26` | V MU4 MU7 MU8 MU9 |
| G4 PNG 800x600 RGB x2 != Icons, png b722271395684180; digest e97a6b4caf4dd977; G5 x2 | `evidence/b99_unitscreen.txt:27-28` | V MU5 |
| OPEN CPane dialog not Script.txt; origin inferred; stats/HUD unrendered | BUILD_SPINE.md §B99 | OPEN |

~~~B99
~~~B35
## B35 (s335, BUILD, zero box) — WHO calls the grant family: 3 direct sites into the founder `FUN_004e47d0`, ONE into the new-game setup `FUN_0059ce10`, and the recorded births carry the FOUNDER's bit-1 signature (the 11 literal-item path scores 1/3). ACCEPT `python3 -u -m sim.grantcall` -> **`PASS B35: 11/11 gates`** `fa541d0a2445cacf` x2 (`evidence/b35_grantcall.txt:113`); harness **18/18** NO-OP `[]` (`evidence/b35_mutate.txt:20`). `:N` = line of that evidence.
| claim | evidence | conf |
|---|---|---|
| callers of the two writers: `0x4e47d0` <- 3 sites (`0x4ccbdd` FUN_004cca50, `0x59d894` FUN_0059ce10, `0x5a01f8` FUN_0059ec90); `0x59ce10` <- 1 site (`0x5a1579` FUN_005a0fa0); call-site count == DISTINCT host count == the index's `n_callers` 3/1, 0 unattributed, over 781,429 insns | `:3-11` | V MU3,MU15 |
| `FUN_0059ce10` = ELEVEN `call 0x4e44f0` grants, items in address order `[6,3,7,27,8,4,6,3,6,3,27]` (distinct `{3,4,6,7,8,27}`); 10/11 push set `0x1` + a register base, ONE arg-order anomaly at `0x59d0a2` (item still the last push), 0 sites truncated by the printed 8-insn window | `:13-28` | V MU4,MU7,MU9 |
| `FUN_004e47d0` = TEN `call 0x507410` mapper grants: 8 literal `[1,3,6,7,3,6,7,26]` (5 distinct) + 2 computed operands, both measured `eax` (`0x4e4d13`, `0x4e4d73`), 0 truncated | `:30-41` | V MU7 |
| ONE mapper: FUN_00507410 (17 insns) = byte `item>>3` + mask `1<<(item&7)`, so item i IS bit i; the API computes the stride (`lea [eax+eax*8]`, `lea [eax+ecx*2]`, `shl 4` = base*`0x130`); `lea`@`0x4e4521` feeds `or`@`0x4e4528` and `lea`@`0x4e453f` feeds `and`@`0x4e4546` | `:43-69` | V MU13,MU16 |
| the founder's bitmap INIT is zero-then-OR through a LEA'd register (`lea eax,[esi+0x95da9c]`, `xor ecx,ecx`, `mov [eax],ecx`, `mov BYTE [eax+0x4],cl` = FIVE bytes) before all 7 `or BYTE PTR [..0x95da9c..]` stores - invisible to a `95da9c`-operand store census | `:71-77` | V MU5,MU8 |
| 3 bases first appear mid-run (idx 19 `[1]` sample 5/r2, 20 `[]` 5/r2, 21 `[1,3]` 19/r9); founder signature `{1,3,6,7,26}` covers 3/3 (2 discriminating), new-game `{3,4,6,7,8,27}` 1/3 - bit 1 is in NO new-game item | `:79-89` | V MU1,MU2,MU6,MU11,MU18 |
| mid-round is NOT a birth, separated by EXISTENCE not by bits: 6 changes = 4 OR (+2/+8/+3/+6, prior bits preserved) + 2 REPLACE (`[1]->[4]`, `[27]->[4]` = B34's COPY family); bit identity leaves 1 row (Morgan Processing `[]->[3]`) founder-compatible, but all 6 bases carry a previous record and births/changes are DISJOINT (0 overlap) | `:91-101` | V MU14,MU17 |
| ACCEPT digest + second pass: a dump re-parse AND a fresh trace decode reproduce all four table digests, and the run digest is pinned | `:103-105` | V MU12,MU6 |
| QUALIFIES `## B34`'s OPEN row: `FUN_0059ce10`'s 11 literal items are DECODED (grant items, set-flag 1 on ten, one arg-order anomaly) and the founder - not that path - is what the recorded births show | `:13-28,79-89` | V MU1,MU2 |
| OPEN: which of the founder's 3 sites fired per birth; why base 20 was born EMPTY (falsifies "item 1 unconditional"); which of the 27 `0x4e44f0` callers added bits 3/6 | - | lead |

~~~B35

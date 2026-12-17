# NAMED.md `## M357`/`## M358`/`## M384` - ROTATED VERBATIM (byte-exact) by scripts/p58_named_rotate.py (s356 lane b43, P58-ANS headroom rotation)

~~~M357
## M357 (s330-c3, 18/18 static) - the bit -> option LABEL table of the two `Laptop` bitmaps
| six builders push the VA of their OWN section-name string and read it (0x5ea431); every row = next line (0x5ea448) -> strcpy (0x64b9e0) into the page slot -> add_item(text,id) (0x604fd2); 8/12/14/8/17/7 = 66 | `:13-85` | V MU1(G2a),MU2(G1b),MU3(G2a),MU4(G0a),MU17(G1a),MU18b(G3a) |
| slots are the table's consecutive dwords 0x68b678..0x68b7cc and end before the next name; 5 of 6 pages match Script.txt, A/V builds 8 of 11 | `:95-108` | V MU3(G2a),MU14(G3b),MU16(G3b) |
| rebuild 0x492940: 70 ids -> one (field,bit) each, all 66 UI ids present | `:183-184` | V MU18(G4a),MU19(G4b),MU21(G6a) |
| APPLY dataflow: 0x92befc <- {a20,a30,a38,a40,a4c,a54}; 0x92bf00 <- {a24,a34,a3c,a44,a50,a58}; 0x92bf04 <- a28\|a48 (WARNINGS, own key) | `:192-195` | V MU10(G5c),MU11(G5a),MU12(G5b),MU20(G5d) |
| row->bit INJECTIVE per cell: 66 rows, 66 distinct (cell,bit), 0 shared | `:266` | V MU7,MU9,MU13(G6b) |
| Laptop delta = exactly A{7,27,28}+B{19} = "Secret Project movies."/"Interludes."/"Sound effects."/"Monuments." (all A/V) and adds nothing | `:353` | V MU22(G7a) |
| 0x92befc bit 5 = "Tutorial messages." = M355's Difficulty<2 gate bit; defaults re-appear as the loader's add/and immediates | `:354-355` | V MU5,MU15(G7c),MU23(G7d) |
| OPEN: ids 0x37/0x38/0x39/0x50 have no row; bits no row writes (A 4,6,13,26; B 1,14,25-31) | - | lead |
~~~M357
~~~M358
## M358 (s332, STATIC 10/10) — the 52-byte `0x98ad88` row atlas + row-63 prototype; `0x9267e4` = 128 dwords, NOT 64-byte rows. `:N` = `evidence/m358_row_layout.txt:1-77`
| claim | ev | conf/mutant |
|---|---|---|
| row 0x98ad88 stride 0x34 (756 imul-0x34 sites); row63 base 0x98ba54 | `:20-23` | V MU1 |
| 17 offsets, 1,907 mem refs/227 fns: name[0x20] +0x00 (NUL +0x1f), dword +0x20, bytes +0x24..2e, word +0x30 (+0x31 hi), word +0x32; 0x2f/0x33 unused | `:2-18` | V MU2-4 |
| prototype FUN_00435610: src +0x141fc/200/204/20c -> +0x24/25/26/27, +0x14208d -> +0x20, 0xff -> +0x2e (pairs parsed store-by-store) | `:24-35` | V MU12,MU15 |
| 0x9267e4 = 128 dwords (both builders' parsed loop bound 0x80), entry=(slot<0x40?0:owner<<6)+(slot&0x3f); 7 mem refs ALL `[reg*4+base]` -> NOT 64-byte rows | `:67-77,85` | V MU7-9,MU14 |
| flags bit8: 1 clear (`and [..31],0xfe`) + 3 sets (`or [..31],0x1`), immediates decoded; noun OPEN | `:16,82-83` | V MU11,MU16/INF |
| RETRACT "64-byte row"/"0x98adb8+0x34*i": +0x08..+0x14 = 16 cmp-only sentinels of 0x1c scans (backward jl, 24 iters), NOT fields | `:36-56,86-87` | V MU5,6 |
| CROSS-REF `## M359` (same row): +0x27 = reactor level (INF), +0x28 = carry capacity (V), +0x2a = plan (M354's "class"); the labels printed at `:2-18` are pre-M359 placeholders | `## M359` | ref |
| A: 0x80 slots -> cand[idx] -> [ebp-0x2c] -> call 0x5a73f0 -> imul 0x34; ACCEPT 10/10 `1af1dcb6fcd4a4b6` x2 | `:57-66,98` | V MU10 |

~~~M358
~~~M384
## M384 (s342-c2, 33/33) -- WHO SETS 0x400: 2 hardcoded ORs + the pair-mask API; never at the field displacement. `scripts/m384_bit400_writer.py` -> **`PASS M384: 39/39`** `2c2e226fe292f0f6` (`evidence/m384_bit400_writer.txt:280`), 23 mutants (`evidence/m384_mutate.txt:26`). `:N` = evidence line.

| claim | ev | conf/mutant |
|---|---|---|
| 42 pair writes = 27 direct whole-dword movs at `[..+0x94d448]` + 15 through `lea [idx*4+0x94d448]`; ZERO and/or/xor at the displacement | `:10` `:16` | V MU8 MU10 MU19 |
| hardcoded setters: 0x5534ae `or ch,0x4` (FUN_00553350), 0x555a6b `or ah,0x4` -> 0x555a6e (FUN_005551e0), both onto a reloaded pair | `:80` `:224` | V MU1 MU2 MU3 MU9 |
| 0x555a6e gate: `test ah,0xc` jne out, `test al,0x20` -> 0x800 arm, else 0x400 | `:235` | V MU12 MU13 |
| API: FUN_00551a20(0x551be8 0x551c0d) + FUN_00551cf0(0x551d22) OR arg2; arg3=1 set / 0 clear | `:81` `:88` | V MU7 |
| 106 callers, 95 masks resolve: 5 set 0x400 (0x41b2d2 0x4cd6f6 0x5470d6 0x59aef0; 0x594cf7 0x420), 2 clear (0x4db11b 0xc20, 0x519bb5 0xc00) | `:199` `:210` | V MU4 MU5 MU6 MU15 |
| FUN_00551a20: one arm ANDs `0xfaeef378` (~0x05110c87 carries bit 10 -> wipes 0x400), then ORs `mask\|0x80000108` | `:87` | V MU20 |
| OPEN: 7 runtime mask args (0x4dadxx, `[ebx+0x18]`), 4 passthrough; FUN_004dacc0 is a caller-mask SET/CLEAR gate whose 0x400 caller is M385 `:55` (8th setter, behind the arg) | `:215` | OPEN |

~~~M384

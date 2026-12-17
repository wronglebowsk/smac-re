# NAMED.md `## M389` - ROTATED VERBATIM (byte-exact) by scripts/b110_named_rotate2.py (s356 lane b46, B110 merge headroom rotation)

~~~M389
## M389 (s343-c2, 60/60) — 5 OPEN mask args = verbs. `scripts/m389_family_mask.py` -> **`PASS M389: 60/60`** `05a36a50540466f3` (`evidence/m389_family_mask.txt:113`); 27/27 (`evidence/m389_mutate.txt:31`).
| claim | ev | conf |
|---|---|---|
| 4 reg masks resolve in-fn @0x4daea3 `ebx=4`, 0x4daf07 `2`, 0x4dafcf `edi=0x1000`, 0x4db035 `0x2000` | `:19-23` `:32-34` | V MU1-3 MU15 MA1 MA5 |
| 7 FUN_0x6051fa-keyed arms; ladder {1,2,4,8,0x10,0x1000,0x2000}; SET on eax!=0; fall-through jmp past CLEAR | `:49-62` | V MU5 MU6 MU9 MU16 MU17 MA2 MA6 |
| 5 lows: 0x551a20 ORs ebx<-[ebp+0x10]; 0x5518f0 NOTs+ANDs; big arms: 1 0x551cf0 call, flag picks OR/AND | `:70-74` | V MU8 MU10 MU11 MU18 MU19 MA3 |
| 0x4dad30 mask = edi=[ebp+8] (2nd push); 4 callers push {0x20,0x2000000,0x400,0x40000}; 0x400 pushed once (0x4db0aa) | `:26-34` `:79-83` | V MU4 MU12 MU20 |
| entry FUN_004db480 live; FUN_004dab90 0 call sites + 1 .rdata slot VA 0x677ff8 | `:87-96` | V MU13 MA7 |
| OPEN: guard noun + 3 out-of-arm applies | `:64` | OPEN |

~~~M389
~~~M347
## M347 (s324-chain2, STATIC 12/12) — M341's OPEN `+0x59f4` WRITER: the `+0x5970` child selector; the page bound IS 7

| claim | evidence | conf |
|---|---|---|
| 0x59f4 = sub 0x5970+0x84; ctor 0x44ba40 -> 0x6290b0; vtable 0x674c5c+0x30 = 0x4495e0 loads it @44970f | `evidence/m347_page_writer.txt:2-4` | V MU1,MU2 |
| ctor 0x6290b0 never writes +0x84 (0 stores); init 0x629169 writes -2 | `:5` | V MU3 |
| 4 stores only: -2 @629187, -1 @6292ca/@62936e, id @629363; 0 lea-alias | `:6-11` | V MU4,MU5 |
| call SET = 4 (init/register/select x2), receivers lea[reg+0x5970] x3 + abs 0x74df70 (=0x748600+0x5970) | `:12-18` | V MU6,MU16 |
| ids {1..7}: 7 children (mov/add/cmp pinned), counter inc'd and reloaded AFTER the store @4493e1/4493f8; Init 0x5f9e85 -> +0xa78; selector compares +0xa78 | `:19-24` | V MU7-MU10,MU17 |
| writers: 7-block scan -> block+1 (pushed 0x44ae6b); player = ds:0x91b5b4 pushed 0x44b725 = SITE B cell [screen+0xa4c] (1..7, M312) | `:25-28` | V MU11,MU12,MU18 |
| no guard; -1 store = the NOT-FOUND branch (je @629331 -> 0x62936b); -1/-2 index BEFORE 0x983a10 (0x983498../0x9831dc..) | `:29-33` | V MU13,MU19 |
| rivals DEAD: ctor-zero, census (1 plain + 12 [r+r*4+] outside 0x44xxxx), 0-based ids, cap-32, receiver-blind 2/35 | `:34-41` | V MU3,MU14,MU10,MU7,MU15 |
| ACCEPT `scripts/m347_page_writer.py` `PASS M347: 12/12` `3fadfd6e6d26e64c` x2; harness 20/20, coverage 12/12 | `:55-57` | V MU0 |

~~~M347
~~~M385
## M385 (s342-c3) - nine dyn-mask 0xc00 sites: 7 PROVEN + 2 DEAD-INF; no 0x800, no 0xc00 pair; 0x400 ALONE at two (M382 sole-0x400 RETRACTED). `scripts/m385_mask_walk.py` -> **`PASS M385: 44/44`** `0103209f070e60f7` (`evidence/m385_mask_walk.txt:140`).
| claim | ev | conf/mutant |
|---|---|---|
| 4 CONST, 4 STACKARG (`[ebp+8]`, literal push), 1 ORIMM; defs dominate | `:17-26` `:35` `:37-52` | V MU1-4 MU21-22 MA1 MA6 |
| 4 literal sites in FUN_004dadd0 (entry law; index.csv 9/9) | `:22-25` `:112-120` | V MU2 MA4 MA5 |
| FUN_004dabb0: 0 call insns, 0 dword refs -> DEAD-INF | `:41-43` | V MU5 / INF |
| FUN_004dacc0: 4 callers push {0x20,0x2000000,0x400,0x40000} -> 0x400 ALONE at 0x4dacf7/0x4dad22 | `:45-48` `:99` | V MU6-10 MU24 |
| RETRACTION: 0x5552ff not the sole 0x400 reader (3 total, pop 15->17) | `:124-131` | V MU24-25 |
| 0x574a66 masks {0x20,0x30} | `:59-82` | V MU11 MU12 MA2 |
| 0x800 / 0xc00 pair at no PROVEN site | `:96-98` | V MU18 MA3 |
| OPEN: FUN_004dabb0 entry; 0x551cf0 arg noun -> ANSWERED by M390 (`## M390`) | - | CLOSED |
~~~M385
~~~M378
## M378 (s340-c1) — 0x800 = TREATY IN FORCE, 0x20000 = an OUTSTANDING request; FUN_00552970 is NOT a 0x800 setter. ACCEPT `scripts/m378_bit_nouns.py` **`PASS 45/45`** `b841021cb7b0f4b8` (`evidence/m378_bit_nouns.txt:115`; x2 in SESSION_NOTES), 17 mutants (`evidence/m378_mutate.txt:19`). `:N` = evidence line.
| claim | ev | conf/mutant |
|---|---|---|
| sign arm (`and 0xfffdfbff`+`or 0x840`) sets {0x800,0x40}, clears {0x20000,0x400}, arms 0x94d4c8=0x32 | `:15-25` | V MU1,2,12,14 |
| arm B `or eax,0x20000`@0x555405 on the SAME load; only entry `jge` on [pair+0x94d820]>=0 | `:27-50` | V MU4,5,16 |
| PACT `test al,0x1`@0x555371 -> `and 0x20c00` clears all three | `:37-44` | V MU6,7,15 |
| 0x20000: 0 readers; 0x800 only in the 0xc00 cluster + 0x810; 0x400 + `test ah,0x4`@0x5552ff | `:52-97` | V MU8,11,13 |
| FUN_00552970: 0x552ce6 sets 0x40, 0x552cca clears 0x20; both `and 0xfffff3ff` hit SIBLING +0x94d468 | `:67-82` | V MU9,10 |
| nouns: 0x800 V, 0x20000/0x400 INFERRED | `:15-50` | INF |
~~~M378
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
~~~M390
## M390 (s343-c3) - 0x4dabb0 DEAD-INF, every PE32 dispatch form; 0x551cf0 arg4 = SET/CLEAR. `scripts/m390_entry_noun.py` -> **`PASS M390: 47/47`** `bafd75107d142bc4` (`evidence/m390_entry_noun.txt:188`), 16/16 mutants (`evidence/m390_mutate.txt:36`). `:N` = that file.
| claim | ev | conf/mutant |
|---|---|---|
| 0 `call`/`jmp`/VA-imm; predecessor `ret 4`; of 4288 indirect sites, 0 family address | `:65-113` | V MU1 MU2 MU3 MU5 MU16 |
| 0 stored VA in 3,067,904 B; CTRL 0x4dab90 once at .rdata 0x677ff8 (187 run) | `:89-99` | V MU3 MU4 MU12 |
| CENSUS LAW: ImageBase 0x400000, DllCharacteristics 0x0, reloc dir (0,0) | `:5-10` | V MU6 |
| not a fold: 6/48 match 0x4dac30; fields 0x94d448 / 0x94d468 | `:132-134` | V MU7 MU15 |
| 0x551cf0: flag!=0 = OR + 0x40 -> 0x94d4c8=0x32; ==0 = NOT+AND; 1 row a*0x82f+b | `:141-155` | V MU8 MU10 |
| callers 36 = 26 one / 6 zero / 4 reg; 28/36 `add esp,0x10`; M385 gate 0x4dad05=1, 0x4dad30=0 | `:158-180` | V MU9 MU11 MU13 |
| OPEN: arithmetic address (split imms) | - | OPEN |
~~~M390
~~~M351
## M351 (s328-chain2, 15/15) — the CHOOSER producer: a unit row's item IS the negated TYPE ORDINAL
| modal 0x496ad0: `and eax,0x20` @0x49772a, `neg eax` @0x49777c; item = row+4 (0x401940), flags = row+8 (0x495480) | `evidence/m351_type_producer.txt:95,100-101` | V MU1,MU2,MU10,MU11 |
| rows: A idx<0x80 item=cand[idx]@0x9267e4 \|0x20 -> +item; B i=1..0x47 item=i flags=0x4960f0(i)\|0x10 -> -i; 0x4960f0 in {0,1,2,3} so 0x20 never set | `:97-99,109` | V MU5,MU8,MU9,MU17,MU18 |
| i is the TYPE ORDINAL: 0x984d38+0x30*i name / 0x984d44 cost (= M349's) | `:97,104` | V MU4,MU5 |
| chooser uses -i: afford 0x495c2f, queue-slot cmp 0x495e5c @0x495566; A cmps +item @0x495aef | `:108` | V MU15,MU19 |
| 0x418b57 stores it to ds:0x8f0d60+0x50 on pos==0; 0 negs in 381 insns | `:102` | V MU12,MU13 |
| RETRACTED: M68's "195 -> -3" is a STALE cell read (m68 verdict line parses "re-sorted"); cell = row counter @0x495b00 | `:107` | V MU14 |
| ACCEPT 15/15 `504c7342fb16273b` x2; harness 20/20 | `:112-113` | V MU0 |

~~~M351
~~~M383
## M383 (s341-c3, 9/9) — 0x94e48c = a per-UNIT military sum; 12 of M380's 14 rewrites resolve. **`PASS M383: 9/9`** 1d419b65323aec6c (`evidence/m383_composition.txt:154`); harness 29/29 (`evidence/m383_mutate.txt:33`); re-run identical (`evidence/m383_twice.txt:5`). `:N` = acceptance-file line; NOUNS INF (s341).
| addend = (OFF+ARM)*(FACTOR+6)>>3 added to the loaded FIELD @0x5579ea; 1 ADDer of 3 stores | `:53`, `:51` | V MU2-MU4 MU15 A2-A5 |
| leaves read type rec 0x98ad88: +0x25 -> 0x92b950, +0x26 -> 0x92fd18, index 13*4 = 52*type | `:59-63` | V MU5 MU6 MU17 A6 |
| each callee indexes a BYTE 16*id table; the bases differ | `:68` | V MU9 MU16 A6 |
| sibling +0x1060 takes OFF alone, rate copied `mov eax,ecx` -> two inputs | `:86-89` | V MU7 MU14 A7 |
| per UNIT: [ebp-8] = 52*u, type word at unit+0xa | `:95` | V MU8 A8 |
| 23 PRESERVE / 2 DROP / 2 unknown of 27 over a CLOSED CFG; the 2 = stack copies whose writer does NOT dominate | `:127-130` | V MU10-MU13 A9 A11 A12 |
| M380's 14: 12 resolve PRESERVE, 0 new droppers | `:134-136` | V MU11 A10 |


~~~M383
~~~M387
## M387 (s342-c5, 11/11) — M380's last 2: arg7 gates the snapshot, not the store -> arg7==0 writes UNWRITTEN. **`PASS M387: 11/11`** `c0e46fd18f2fc313` (`evidence/m387_last_two.txt:111`, twice `evidence/m387_twice.txt:10`; harness 20/20 `evidence/m387_mutate.txt:24`). `:N` = evidence line.
| claim | ev | conf |
|---|---|---|
| 27 stores to +0x94d448; 2 slot-sourced: 52b9c7<- -0x50, 52b9d0<- -0x4c | `:2-6` | V MU10 |
| one frame FUN_0052a720, CFG closed, 5 tables; 1W+1R per slot from the pair dword | `:10-25` | V MU1 MU2 MU6 MU7 MU11 MU25 |
| dominance fails; the witness needs msg>0x30 AND msg==0x16 | `:28-32` | V MU12 |
| [ebp+0x8] 7R/0W; pinned, only m=0x16 reaches the store; skipping paths = arg7==0 (0x52b1ee) or count==0 (0x52b88c, dead: 1 iteration) | `:36-49`,`:66-75` | V MU3 MU4 MU5 MU8 MU13 MU20 MU21 MU22 MU24 |
| verdict: arg7!=0 PRESERVE / arg7==0 UNINIT (no arg7 ref at the store); 0 bit-0x20 -> M366 INF | `:78-91` | V MU9 MU14 MU23 |
| OPEN: a caller passing arg7==0 with msg 0x16? | - | OPEN |

~~~M387
~~~M386
## M386 (s342-c4, 55/55) — +0x94d820 = X of a per-faction PAIR (+0x94d824 = Y) at +0x3d8 — not a deadline/counter; M378's guard reads the PARTNER row. ACCEPT `scripts/m386_marker_pair.py` `401580f3c8ad292e` (`evidence/m386_marker_pair.txt:143`), 15 mutants (`evidence/m386_mutate.txt:19`). `:N` = same file.
| claim | ev | conf |
|---|---|---|
| PAIR: 6 paired writers (5 -1 both, 1 copies a UNIT x,y) + lone X=-1 0x55fce0 | `:35-51` | V MU1 MU2 MU10 MU11 MU15 |
| MAP COORDS: (Y*0x692184+X>>1)*44+3 tile 0x92ae14; FUN_004e34f0 bounds x/y vs 0x92a378/7c | `:69-75` | V MU3 MU9 |
| 0x20000 arm's only entry `jge 0x5553ac` tests [ebx+0x94d820], ebx=0x20bc*esi = PARTNER row | `:98` | V MU4 MU8 |
| NOT deadline/counter: 0 RMW, 0 0x985afc compares, 0 absolute forms | `:108-120` | V MU5 MU6 MU12 MU14 |
| 0x20000: 0 readers on the RELATIONS dword (control: 373 tests); clear `and 0xfffdfbff`; gate = partner marker | `:125-127` | V MU7 MU13 |
| marker noun INF = "unit-of-interest" tile; PARTNER gate why = OPEN | `:51` | INF/lead |
| OPEN: 9 dynamic-mask inline sites (`test [mem],reg`) unread; register-through-copy / stack-copy readers and uses beyond the 8-insn window unwalked | `:9` | OPEN |

~~~M386
~~~M392
## M392 (s343-c5 10/10) — UNINIT leg LIVE: 1/65 pass the zero guard. **`PASS M392: 10/10`** `3b27a4bd7c31181b` (`evidence/m392_caller_census.txt:146`; 22/22 `m392_mutate.txt:26`). `:N` = its lines.

| claim | ev | conf |
|---|---|---|
| 65 direct calls (22 fns + unindexed 0x5844b6); msg = movsx WORD [ebp+8], guard [ebp+0x1c] 15R/0W | `:2-21` | V MU0 MU0b MU1 MU9 MU14 MU15 |
| 64 push guard=1, ONE (0x52d873) pushes 0; 65/65 straight-line decode | `:86-99` | V MU2 MU3 MU1b MU16 MU5 |
| 49 literal ids; 0x16 once (0x58459d; live wrapper 0x584580, caller 0x5355eb), pushes 1; 1 expression id | `:101-108` | V MU4 MU4b MU12 |
| joint 0 close/1 open: ebx single def 0x52bd33 <- [ebp+8], CFG back-reach; entries only on record word 0x1101/0x4101, 18-instr block, 0 +0x10 tests | `:114-126` | V MU6 MU7 MU8 MU10 MU13 MU17 MU18 |
| verdict 64 PRESERVE + 0 closed + 1 LIVE-UNINIT + 0 arithmetic-dead | `:136` | V MU5 |
| OPEN: the record's +0x10 writer (does a 0x1101/0x4101 record carry 0x16?) | `:142` | OPEN |
~~~M392
~~~M388
## M388 (s342-chain6, 39/39) — slot 0's agenda pair has NO writer; the SE commit writes the live grid only. **`PASS M388: 39/39`** `e03bfb351d33c64e` (`evidence/m388_agenda_slot0.txt:164`), x2 same; 19/19 (`evidence/m388_mutate.txt:22`).
| claim | ev | conf/mutant |
|---|---|---|
| randomizer: seed 0x9280b8, stride 0x59c, `mov ebx,0x1`/`cmp ebx,0x8` -> 7 records 0x927b2c..0x929cd4; slot0 0x927590, pair 0x927b14/0x927b1c; block 8*0x59c | `:12-21` | V MU1-5 MU14 |
| 4 censuses / 64,494 stores: 3 ctor, 2 at rec+0, 33 folded operands / 0 stores, 39 seeds none on the pair | `:23-34,68,109` | V MU11-13 MU19 |
| commit 0x4b2570: `[eax+ecx*4+0x94d658]` <- `[esi+edx*4+0xcf8]`, eax=f*0x20bc; 1 grid dword, 1 at +0x20, 0 in the block; handlers 0x4b5530/0x4b55d0 | `:139` | V MU8-10 MU16 MU17 |
| choice = rand%3+1 (1..3); 9 +0x58c loads: 5 0-tested, 3 name-pushed, 1 vs +0x590 => slot0 (0,0) = no agenda | `:148-149` | V MU6 MU7 |
| OPEN: slot 0's owner; 0x2ce0 is pushed to the save/load helpers (4x) | `:110` | OPEN |
~~~M388
~~~M320
## M320 (s294-chain2, STATIC, 12/12, 26/26+1) - siblings: 128-region ladder, 512 arrays, reset/rebuild

| claim | evidence | conf |
|---|---|---|
| LADDER 9x128 +1078..+1878: reset 59efeb-59f01d, init 51dcb8-51dd03  | G4/G5 `evidence/m320_sibling_census.txt:409-410` | V MU3/MU4/MU12/MU14/MU16 |
| 512: byte 854/a54, word c54; cmp 0x200, 8380*blk+2*i, gated 985afc==0 | G6 `:411` | V MU5/MU20/MU24 |
| COUNTERS +1478/+1678/+1778 @51df3d+; +1578 faction-count, blks 1..7 | G7 `:412` | V MU6/MU17/MU19/MU24 |
| RESET FUN_0059ec90: 114 W/RW, 92 offs; callers x3; magic 0xdfbe41 +1d0 | G8 `:413` | V MU7/MU15/MU18 |
| TAIL +2038..20bc: 31 dw, 0x84%16=4; rival DEAD | R1 `:416` | V MU10 |
| FLAGWORD +0; CROSS GOAL 65/SITE 17; BLIND 61/3293 | G10/G3/G9 `:415,408,414` | V MU2/MU8/MU9/MU22 |
| ACCEPT 12/12 digest 12e247bdbc0f77ef (`evidence/m320_sibling_census.txt:418`); mutate 26/26 digest 0d18a3d23b3e94b4 (`evidence/m320_mutate.txt:27`) | as cited | V |
| OPEN: game nouns; 985afc; dfbe41; tail; save-carry | - | lead |

~~~M320
~~~M393
## M393 (31/31) — pair 2 (+0x588/+0x590) has NO producer; 2 of 3 reads dead under `pair2==(0,0)`. `PASS 31/31` `72f86628daea0dd9` (`evidence/m393_pair2.txt:106`); 19/19 (`evidence/m393_mutate.txt:22`).
| claim | ev | conf/mutant |
|---|---|---|
| stride from two scorer sites (`0x522dd3..de`,`0x522e62..6d`) = 0x59c; anchors 927b14/18/1c/20; slot0 0x927590; 0x2ce0=8*stride | `:19-26` | V MU15-16 |
| 0 stores on cat2/choice2, 4 censuses (disp32 incl. RMW / per-function folded / string / seeds), 64,779 stores; ctrl = 6 first-pair stores | `:27-50,68` | V MU1-3 MU12 MU19 |
| block inside `.data` but past its file-backed end 0x6a9000 => loader-zero | `:13-14` | V MU4 |
| only byte writer = save/load mover FUN_00596540 (fread->[ebp+8]), args (file,1,0x2ce0,0x927590); 20 sites | `:72-77` | V MU2 MU10-11 |
| 8 refs, all mov/cmp, 0 stores; picker skip needs choice 0 but `and ecx,3` zero-skips; scorer needs a NONZERO cell == 0; mirror `A.pair1==(0,0)` FIRES via slot 0 | `:78-104` | V MU5-9 MU13-14 MU17-18 |

~~~M393
~~~M379
## M379 (s340-c2, 31/31) — +0x594 has 2 readers (AI SE scorers); 0x92a7fc is a POINTER — M376 OPEN RETRACTED.
ACCEPT `scripts/m379_field594.py` -> **`PASS M379: 31/31`** `256603d5fb70d2ad` (`evidence/m379_field594.txt:85`, x2 cmp-identical).
| READERS: 2 loads `[k*0x59c+0x927b24]` — 0x5a1eac (>0 adds `[0x94e488+k*0x82f*4]`, <0 rejects) / 0x54696c (`[0x94d67c+..]`, neg -> msg 0x546983) | `:63-70` | V MU7 MU8 MU11 MU12 |
| NO static +0x594 store (RMW-inclusive classifier); 0x4ffff2 `[reg+0x594]` = malloc'd dword array (ds:0x997b20) | `:60-62` | V MU15 MU22 |
| LOOP: CFG interpreter over 0x5a1160..0x5a121c => 7 bodies, 6 back-edges, stores 0x9280b0..0x92a268 | `:72-74` | V MU1-MU6 MU19 MU21 |
| RETRACTION: 0x92a7fc = terminal POINTER (seed+7*0x59c), never an immediate or store | `:75-76` | V MU18 MU2 MU3 |
| EXTENT: 8 rec = 0x2ce0 B (save x2; walks end 0x92a270 = scalar global; no rec-8 operand) => no 9th slot | `:80-83` | V MU13 MU14 MU16 MU20 |
| OPEN: copied-record readers / split displacements not excluded | `:22-23` | OPEN |
~~~M379
~~~B54
## B54 (s347-b42, P13, 6/6, 9 mutants NO-OP MU8) — unit orders (`sim/orders.py`): alpha `#ORDERS` 9 rows -> model order bytes; terraform `#TERRAIN+4`; turn loop applies bytes. `python3 -u -m sim.orders` -> **`PASS B54: 6/6 gates`** `digest 275acfd0f4fd3856` (`evidence/b54_orders.txt:21`); 9/9 (`evidence/b54_mutate.txt:10`).
| claim | evidence | conf |
|---|---|---|
| G0 `#ORDERS` 9 rows mapped 9/9 to model bytes (row index != byte for 4..8); mapping digest 2dd5732812916f28; issuer FUNs = ORDERS.md docs | `evidence/b54_orders.txt:4` | V MU1 MU2 |
| G1 331 recorded verified transitions (sentry 291, hold 3, move-to-base 37) 0 mismatches | `evidence/b54_orders.txt:6` | V MU1 MU2 |
| G2 terraform mode+4 20/20 + issue 20/20; recorded 0x9/0xa/0x14/0xe; save census 269 bytes/269 units; 0x58 DECLARED | `evidence/b54_orders.txt:8` | V MU3 MU9 |
| G3 m37-m41 ladder parity, gated counts (m38 10, m37 5, road 2, magtube 4), final 0x108006/0x10800e | `evidence/b54_orders.txt:13` | V MU3 MU4 |
| G4 loop: stay orders stay; move 2 steps/6 MP clears; parity never arrives; wrap+seam; flag reset; road terr 2 rounds | `evidence/b54_orders.txt:15` | V MU1-MU6 |
| G5 raw anchor 75c70f4ec74e58a7 == pinned x2; rows digest 575f5ec4fd547725 | `evidence/b54_orders.txt:18` | V MU3 MU4 MU7 |
| ACCEPT digest 275acfd0f4fd3856; 9/9 NO-OP MU8 (`scripts/b54_mutate.py`) | `evidence/b54_mutate.txt:10` | V MU1-MU9 |
| OPEN: sentry patrol, convoy/road-to/tube-to, explore policy, 0x58 bit, +28 sub-mode, flags reset, AI/UI choice | `evidence/b54_orders.txt:22` | OPEN |
~~~B54
~~~B62
## B62 (s348-b46, P21, Tier B 7/7, 10 mutants NO-OP MU11) — UI full new-game walkthrough (`sim/uiwalk.py` over `sim/uiflow.py`). `python3 -u -m sim.uiwalk` -> **`PASS B62: 7/7 gates`** `digest a9f7770701159c28` (`evidence/b62_uiwalk.txt:15`); 10/10 NO-OP MU11 (`evidence/b62_mutate.txt:12`).
| claim | evidence | conf |
|---|---|---|
| G0 pins 1357 panes/15 screens/17 steps/alpha counts (5,6,7); pane split 14+terminal; G1 17/17 coordinate hits, 15-screen path, faction 2 UNIV, toggle 3 | `evidence/b62_uiwalk.txt:8-9` | V MU5 MU6 MU9 |
| G2 transcript 20 lines disk==mem sha pinned, replay 17/17, tampered coord/target fail at step1 | `evidence/b62_uiwalk.txt:10` | V MU1 MU7 |
| G3 15 fresh-rendered PNG screens 1280x768 15/15 unique, combined sha pinned; G5 HUD sha + state ['FACTION 2 UNIV','RULES TOGGLED 1 [3]'] | `evidence/b62_uiwalk.txt:11,13` | V MU2 MU3 MU8 MU9 |
| G4 controls: truncated stops NEWBASE rejected; rival SCENARIO->ST_TERM rejected; outside NOOP; row+20 got 3 cur WORLDLAND detected | `evidence/b62_uiwalk.txt:12` | V MU4 |
| G6 determinism content digest 43a8953c4d341b91 x2; ACCEPT 7/7 digest a9f7770701159c28 x2 | `evidence/b62_uiwalk.txt:14-15` | V MU10 |
| OPEN UNMODELED: declared monospace render no PCX/animation/sound; HUD terminal mock; non-canonical branches in B55 G5; no persistence | `evidence/b62_uiwalk.txt:8` | OPEN |
~~~B62
~~~B76
## B76 (s351, P35, 9/9, 8mut NO-OP MU9) — combat depth (`sim/combat2.py`, arms `sim/combat.py`). `python3 -u -m sim.combat2` -> **`PASS B76: 9/9 gates  digest e7b2e22816a2750a`** (`evidence/b76_combat2.txt:23`); `b76_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU9` (`evidence/b76_mutate.txt:11`).
| claim | ev | conf |
|---|---|---|
| G0 alpha probe mode11/PLANS[11]/RULES[2]=3,2/missile ch8/PB99, B69 sha, body anchors | `evidence/b76_combat2.txt:4` | V MU1 |
| G1 missile W12 144 vs 96, no-opp 18/12, PB 792; probe-probe 16/16; dir checks 0/8, 8, 8; psi no-opp 3/2 | `evidence/b76_combat2.txt:6` | V MU2 |
| G2 se_spread map; socio MORALE 2->+1 4->0; clamp 1..6; psi raw | `evidence/b76_combat2.txt:8` | V MU3 |
| G3 stack list order/size, reversed tie picks other, probe->0x0b, dead removed | `evidence/b76_combat2.txt:10` | V MU4 |
| G4 bombard n 2/7/999; floor cap 5/0/5; air skip/0x20; no att dmg | `evidence/b76_combat2.txt:12` | V MU5 |
| G5 COMBATRETREATED netplay human alive only | `evidence/b76_combat2.txt:14` | V MU6 |
| G6 B69 parity 47/47; A 8/47 D 17/47; 0 probe/missile fights | `evidence/b76_combat2.txt:16` | V MU7 |
| G7 determinism x2; G8 live re-measure B52 2269ba678d88a622, B69 5867277359c94474 | `evidence/b76_combat2.txt:18`, `:20` | V MU8 |
| OPEN: modifier triggers, dialog flow, facility morale, stack cleanup, PRNG, messages | `evidence/b76_combat2.txt:24` | OPEN |
~~~B76

# NAMED.md blocks M375 M359 M356 - ROTATED VERBATIM (byte-exact) by scripts/b100_named_rotate.py (s355 lane b42, B100 merge headroom)

~~~M375
## M375 (s338-c3, STATIC 8/8) — the five bits B36 left unnamed are DEAL-PROTOCOL terms; 0x40 owns a 50-tick cell. ACCEPT `scripts/m375_relation_bits.py` -> **`PASS M375: 8/8`** `34bcef7ab64b9272` (`evidence/m375_relation_bits.txt:88`), re-run identical (`evidence/m375_twice.txt:4`); harness **13/13** (`evidence/m375_mutate.txt:16`). `:N` = a line of the acceptance file.
| +0 dword: 658 refs = 378 test/253 load/**27 stores**; byte literals only +0/+1; 45 DWORD tests carry bits 16-31 | `:4-6` | V MU1 A2 |
| readers: 0x800000 -> 0x53f863 only; 0x8000 -> **byte +1** `[..+0x94d449],0x80` @0x53bbed (a `94d448` grep misses it); 0x40 -> 0x508ebd/0x508ef9/0x547fd0 | `:10-19` | V MU2 MU3 A2 |
| set vocab (94 calls, 76 push-run + 18 via-jcc): 0x800000 only as the bare mask (3x); 0x8000 only 0x8010; 0x10000 only 0x10004; 0x100000 once | `:23-30` | V MU4 MU9 |
| **0x40 = the only armed bit**: 4/4 stores that leave it set write `0x94d4c8=0x32` (50); upkeep 0x5552b6 decrements and clears 0x40 at 0; peace never touches the cell | `:34-43` | V MU5 MU6 A3 |
| **0x800000 = 'TREATY ON'**: a request with no 0x17 bit survives, any status write clears bit 23 @0x551b98/0x551bbf, tail OR cannot restore; `0x80000018` is bit **31**+war, NOT bit 23 | `:46-53` | V MU7 A1 |
| anchors: 9 mask+string pairs — 0x800000 TREATY ON, 0x1000000 TREATY OFF, 0x40 SET TREATY | `:56-64` | V MU8 |
| 0x100000 set once at the tail of FUN_0053f9f0, the unit sweep (stride 0x34) that expels b's units | `:66-67` | V MU9 |
| 13 diplomacy ids contain NONE of the five (M367 anchors re-checked by delta) | `:70-74` | V MU13 |
| NOUNS (the words themselves, not the bytes): 0x800000 'TREATY ON'; 0x40 'SET TREATY'+50-tick window; 0x100000 eviction grievance; 0x8000/0x10000 war/truce companions - every one INF/OPEN, the mechanism rows above carry the V | `:78-83` | INF |

~~~M375
~~~M359
## M359 (s332-chain2, STATIC 14/14) — +0x28 = CARRY CAPACITY (V), +0x27 = REACTOR LEVEL (INFERRED); M356's "+0x28 single writer" RETRACTED (anchored census: 2 writers). `:N` = line of `evidence/m359_x1.txt:1-114`

| claim | ev | conf/mutant |
|---|---|---|
| builder 0x595b10 arg->field map: +0x24<-arg0xc, +0x25<-arg0x10, +0x26<-arg0x14, +0x27<-arg0x1c, +0x20<-arg0x18; +0x29<-ret(0x595820) | `:26-35` | V MU2,13,19 |
| #UNITS loader 0x579f40 pushes 6 args to 0x595b10 and its 5th design field is the CONSTANT 1; Plan/Cost/Carry/Icon land at +0x2a/+0x29/+0x28/+0x2e, guarded `test`+`jl` (plan<0) / `test`+`je` (cost,carr==0) with the jump after the store | `:38-55` | V MU3,4,14 |
| +0x28 = CARRY CAPACITY: auto-value gated `cmp byte [wep+0x02],0x7` (weapon index<<4; alpha Mode 7 = Transport; same base +0x00==99 Planet Buster); 0x570860 = chassis+0x03 x reactor, /2 on 0x800000, (3v+1)/2 on 0x80000 | `:61-90` | V MU6,7,15,17 |
| +0x28 has TWO writers (anchored-register census: absolute-displacement form + literal base advanced by 0x34): 0x595d1c + 0x57a041 — M356 G14 row RETRACTED | `:57-59,105` | V MU5,12 |
| +0x27 = reactor level INFERRED: constant 1 for basic units; 127 loads, compare band {1:53,3:54} over 52 clamp sites; UI health `clamp(v,1,3)*10/3` with the input written only by the clamp | `:92-96` | I (MU8,9,18 pin band+chain) |
| +0x2a = PLAN (M354 called it "class"): loader Plan token -> +0x2a; Planet-Buster branch hard-sets +0x2a=5 (alpha Plan 5); 49 sites (4 base regs) compare it with 12 | `:98-101` | V MU10,11 |
| RIVALS: "+0x27 is the Plan column" FAILS (plan is +0x2a, +0x27 gets a literal); "+0x28 one writer" FAILS | `:103-106` | V MU3,5 |
| OPEN: #REACTORS has 4 rows but the health readers clamp 1..3; +0x27's noun rests on elimination + the constant 1 | `:95` | lead |
~~~M359
~~~M356
## M356 (s330-chain2, STATIC 17/17) — +0x30 bit 2: 11 setters, 0 AND-clears, ONE XOR-toggler (0x4396f6) -> a STATE BIT, not a latch; +0x24 -> chassis 0x92ae80 (0x90), +0x25 -> offense 0x92b950 (21x0x10), +0x26 -> armor 0x92fd18 (10x0x10); +0x27/+0x28 index none. `:N` = line of `evidence/m356_stamp.txt:1-103`
| claim | ev | conf/mutant |
|---|---|---|
| flags census by SHAPE (last write to the stored register + flags-word load provenance): 46 writes, 11 bit-2 setters, 0 AND-clears, 1 XOR-toggler, 0 unresolved register masks, 16 ANDs all immediate | `:3-50` | V MU1,2,6,14,15,16,25,26 |
| two 0->1 guards: 0x4d2ff9 load->test->jne-skips-store->OR->store->`call 0x584520`; 0x4efe60 stores `al\|4` then tests the OLD bit, `call 0x572800` only on 0->1; band guard `cmp idx,0x40` | `:56-62` | V MU3-5,21,27 |
| finalizer 0x595e80: flags 1/0x105/0x115 (`:41-43`); +0x2b mode from `cmp al,bl` (weapon vs armor) | `:90` | V MU7,8,12,18-20 |
| feeds: +0x24->0x92ae80 (188 chains), +0x25->0x92b950 21 recs (181), +0x26->0x92fd18 10 recs (47), exclusive; reference census 238/227/11, 94/88/6 (0 non-load refs name a table) | `:66-78,87-88` | V MU9-11,22,23,28 |
| rival refuted: +0x27/+0x28 reach no 0x10-stride table; +0x28 writer 0x595d1c only | `:93,96` | V MU13 |
| **RETRACTIONS:** (M354) +0x24 is the CHASSIS ORDINAL, not "domain", and (this draft) "one-way latch" is FALSE — 0x4396e6 `xor dx,0x4` toggles bit 2 | `:50,66` | V MU11,22,25 |
| ACCEPT `python3 -u scripts/m356_prototype_stamp.py` -> 17/17 `c1a2beb794cec9f8`; harness 27/27, NO-OP MU29, all 17 gates covered | `:103`, `evidence/m356_mutate.txt:32` | V MU0 |
| OPEN: nouns of +0x27/+0x28; bit2's UI reading (prototype) INFERRED; alpha.txt 21/10/9 corroboration printed only | `:99` | lead |

~~~M356

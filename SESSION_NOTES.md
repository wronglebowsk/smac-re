

Older sessions: `docs/sessions/sessions-336-337.md` (6 sessions: Session 336-chain1, Session 336-chain2 — M369: relations bit 0x8 = COMMLINK, Session 336-chain3, Session 337-chain1, Session 337-chain2, Session 337-chain3 — M372: 0x92bf0c = BIT-STRING slot, not a packed field). The split is by FILE POSITION, not by number — a moved id can be numerically newer than the first kept one, so grep the archive for an id before deciding it is still hot. The hot file starts at Session 338-chain2.

## Session 338-chain2 (2026-11-24) — M374: Semaphore bits 23/24 = the two #RULES "Randomize" toggles

- **ACCEPT** `python3 -u scripts/m374_semaphore_bits.py` -> **`PASS M374: 23/23`** digest
  `705bd8cd7ed3f705` (`evidence/m374_semaphore_bits.txt:76`), re-run byte-identical;
  `scripts/m374_mutate.py` **20/20 killed, cov G1-G5, 1 declared NO-OP** (`evidence/m374_mutate.txt:23`).
- **CHAIN** (`:9-13,44`): `0x92bf0c` bits 23/24 <- `0x985ae8` <- `FUN_004dc5f0`:
  `test eax,0x10000/0x20000`@0x4dc88b/0x4dc89e -> `or ecx,0x800000/0x1000000`@0x4dc892/0x4dc8a5,
  eax = `ds:0x99aa38` (@0x4dc786); the cell store masks `0x1800000`@0x4dc8b7 -> `0x92bf0c`@0x4dc8c3.
- **RECORD** (`:15-21,47`): an 18-bit RULES word = `0x985ac4` bits 0..15 (16 legs, the `shr eax,0xb` leg
  is bit 11) + stage bits 16/17; the other path clears 23/24 with `0xfe7fffff`@0x4dc604; shipped
  INI `Semaphore=00000000` (loader alone sets neither bit).
- **NOUNS** (`:22-27`): `programs/Script.txt` `#RULES` (line 324) itemlist = 18 items; `#AIEDITOR`
  11 items = its 11 record bits (the item<->bit contract); items 17/18 = "Randomize faction leader
  personalities." / "Randomize faction leader social agendas." = bits 16/17.
- **READERS** (`:29-41`): bit23 0x59ef11 seeds FIVE fields 0x94d80c/10/14/18/1c (5 rand calls,
  5 stores) + the pairing arm 0x5a1446 (4 calls 0x551c40); bit24 0x5a1150 runs the 12-slot random
  assignment (zeroes 0xc dwords, stride 0x59c, 8 iterations).
- **KEYS** (`:43-49`): PE strings RULES/AIEDITOR/AIEDITOR2/SCENRULES at 0x68c824/c80c/c818/c82c;
  FUN_004dc5f0 pushes "RULES"@0x4dc6fb.
- **FOOTING REFINED**: the bits do NOT flow from the 0x41a9xx pack over `[0x8f0d60+0x38]`; both only
  SHARE the 0x99aa38 staging scratch (M179) - the writer's source is the RULES record.
- **OPEN**: what the 12 slots enumerate (INF: a 12-entry SE-choice/agenda grid); why the bits sit at
  23/24 rather than 0/1 of the cell (INF: turn-semaphore bits likely occupy 0..22).

## Session 338-chain1 — M373: the pending-vendetta consumer (STATIC 19/19, zero box)

- **ACCEPT**: `python3 -u scripts/m373_pending_vendetta.py` -> `PASS M373: 19/19 gates
  digest 4fd02c603e36c69c` (`evidence/m373_pending_vendetta.txt:165`), rerun byte-identical.
- **THE PICK'S PREMISE IS REFUTED.** `FUN_005551e0` (3,853 B, 1,167 insns) has **ZERO
  immediates of bit 27** (`:54`). Bit 27 is not a decision input there; the gate that
  actually governs the pending-vendetta pass is **bit 13 = 0x2000**.
- **THE CONSUMER** (`:15-19`): six touch points on bit 31 — `test eax,0x80000000`@0x55573c,
  `and eax,0x7fffffff`@0x555750 + store 0x555758 (own), `and ecx,0x7fffffff`@0x55578a +
  store 0x555792 (mirror), and `push 0x80000000`@0x5558da -> setter 0x551a20 @0x5558e1 (the
  ARM). The clear is conditional: `je 0x555809`@0x555741 (not pending) and `jne
  0x555809`@0x55574a (bit13 set) both jump to `and ah,0xdf`@0x555809 — a ONE-SHOT
  protector that scrubs bit13 in the same pass (`:35-43`).
- **BIT 27** is a sticky relations-word bit: 56 exact `0x08000000` immediates image-wide, 5
  of them word-form reads in 4 functions (0x5230f0 FUN_00522b70, 0x532a2c FUN_00531df0,
  0x54687b FUN_00546800, 0x5526ce+0x55278f FUN_005525d0) (`:48-55`).
- **SETTER ARITHMETIC** (`:58-74`): 14 masks, none clears bit 31 AND none clears bit 27;
  0x88000008 is the only mask that SETS bit 27. G4c pins the three sim masks to the dump's
  immediates (0xffee7faf/0xfaeef378/0xff7fffff), so G4a/G4b compute on measured bytes.
- **41 WORD STORES** (`:76-121`): 33 keep bit 31, **2 literal clears** (0x555758/0x555792),
  3 take a caller mask, 3 opaque. `draft claim retracted in-round`: I first read bit 27 as a
  one-write pulse; the executed replay shows it survives 0x80000008, 0x10 and 0x1 (`:139`).
- **THE SECOND CLEARER** (`:124-130`): FUN_005518f0 (`not edx`@0x55196e then AND) clears the
  caller's 3rd arg; FUN_00551cf0 does the same when its 4th arg is 0. 66 call sites, 46 decode a
  contiguous >=3-push run / 35 literal (20 undecoded and disclosed), only TWO carry bit 31: `0x9000ff48`@0x59f176 = a CLEAR inside
  FUN_0059ec90 (faction-elimination sweep), and `0xdd9bc3c0`@0x4da404 whose flag is the
  caller's ebx (`pop ebx`@0x4da3a8) — **OPEN**, not asserted away.
- **HARNESS** `python3 -u scripts/m373_mutate.py`: 16 mutants, each names its gate; MU11/MU12
  target G4c (the dump<->sim literal link), not G4a, because G4a computes on the sim.
- **PITFALLS**: (1) operand fields in the dump EXCLUDE the mnemonic — a regex written as
  `and ah,0xdf` never matches `by[a]`; (2) `push 0x..` has no comma, so a `,imm$` helper
  silently loses every arm; (3) a byte mask on `ah` names bit 13 — `test al,0x20`@0x5556a7 is
  bit 5 and a DIFFERENT guard (R3); (4) a mutation address must be the INSTRUCTION's address,
  not the call site's (`push`@0x59f16f, call@0x59f176).

## Session 338-chain3 — M375: the five unnamed bits are DEAL-PROTOCOL terms; 0x40 owns a 50-tick cell

- **ACCEPT** `python3 -u scripts/m375_relation_bits.py` -> **`PASS M375: 8/8`** `34bcef7ab64b9272`
  (`evidence/m375_relation_bits.txt:88`); re-run byte-identical (`evidence/m375_twice.txt:4`, sha1
  `aef3c85337bb3fe0`); `scripts/m375_mutate.py` **13/13 killed** (`evidence/m375_mutate.txt:16`).
  `:N` = an acceptance-file line. **CENSUS** (`:4-6`): 658 refs = 378 test / 253 load /
  **27 stores**; byte literals only +0/+1.
- **READERS** (`:10-19`): 0x800000 -> 0x53f863 only; 0x40 -> 0x508ebd/0x508ef9/0x547fd0;
  **0x8000 is read ONLY as a byte at +1** (`test BYTE [..+0x94d449],0x80` @0x53bbed; a grep for
  `94d448` misses it); 0x10000 -> 0x547367 + 2; 0x100000 -> 2.
- **SET VOCAB** (`:23-30`): 94 setter calls (76 push-run + 18 via-jcc); 0x800000 arrives ONLY as
  the bare mask 0x800000 (3 sites); 0x8000 only 0x8010; 0x10000 only 0x10004; 0x100000 once.
- **0x40 TIMER LAW** (`:34-43`): the only bit with a counter — 4/4 stores that leave 0x40 set arm
  `0x94d4c8=0x32`; upkeep 0x5552b6 decrements and clears 0x40 at 0 (`and al,0xbf` @0x5552d1); the
  peace mask never touches the cell.
- **0x800000** (`:46-53`): survives only a request with NO 0x17 bit; every status write clears bit
  23 at 0x551b98/0x551bbf and the tail OR cannot restore it. **PITFALL: 0x80000018 is bit 31 +
  war, NOT bit 23** (`& 0x800000 == 0`) — a lookalike.
- **ANCHORS** (`:56-67`): 9 mask+string pairs — 0x800000 'Sending TREATY ON', 0x1000000 'Sending
  TREATY OFF', 0x40 'Sending SET TREATY'. **0x100000** set once at the tail of FUN_0053f9f0 (the
  unit sweep, stride 0x34) that expels b's units from a's tiles.
- **LABELS** (`:70-74`): none of the five is a diplomacy id. **NOUNS**: 0x800000 = 'TREATY ON'
  (V, INF noun); 0x40 = 'SET TREATY' + 50-tick window (V, INF noun); 0x100000 = eviction
  grievance (INF); 0x8000/0x10000 = war/truce companions (OPEN). **OPEN**: 0x53bbed's role;
  0x5526b3 / 0x507d21 hosts; 0x4da404's 4th arg.

## Session 339-chain1 — B37: the treaty lifecycle; peace vs war split (review #408 hardened)

- **ACCEPT** `python3 -u -m sim.treaty` -> **`PASS B37: 8/8`** `5dd4119bd1882d1d` (`evidence/b37_treaty.txt:76`),
  twice byte-identical, same digest (`evidence/b37_twice.txt:2-3`); `scripts/b37_mutate.py`
  **14/14, NO-OP []** (`evidence/b37_mutate.txt:16`).
- **BLOCK** (`:1-14`): 10 insns `0x5552b6..0x5552d4`, `and al,0xbf`@0x5552d1, ONE exit 0x5552d9, so a zero cell stores NOTHING; the 409,000,318-B dump is pinned by sha256 `f67458fa25011f45` (`:13`).
- **ARMS** (`:15-33`): 11 refs = 4 arms + 3 reads + 3 write-backs + 1 lea (partition closed); the caller-mask
  arm's CONTROL FLOW is proved (`test cl,0x40` -> `je 0x551d64` PAST the arm, `:29`), not merely a nearby test.
- **PARITY/REPLAY** (`:35-49`): 2048 pairs 0 disagreements, expiry at tick 50; re-arm t30, status t40, expiry
  ONCE at t79.
- **PEACE vs WAR** (`:51-55`): `0xffee7faf & 0x40 = 0` but **`0xfaeef378 & 0x40 = 0x40`** (0x78 keeps bit 6):
  PEACE clears 0x40 so its lease expires as a **NULL write (50/50)**; WAR keeps it so its expiry is a **real
  clear (0/49)**; 0 of 11 cell refs inside FUN_00551a20. **CORRECTS M375's `evidence/m375_relation_bits.txt:41`
  presentation (a list, not a claim): 0xfaeef378 clears 0x10/0x1, NOT 0x40.**
- **TREATY ON** (`:57-61`): an exhaustive 256-mask sweep - 240/240 masks carrying a 0x17 bit clear 0x800000,
  the 16 that do not keep it; `0xbf & 0x800000 = 0`, so expiry cannot restore it.
- **REVIEW #408** (P1 was REAL) - R3's rival ran 1 tick so `arm_at=30` never fired; now the
  whole 120-turn horizon is replayed and scored per turn. Also fixed: G1 proves the guard DIRECTION, G5 swept
  all 256 masks, the census prints the measured arm count, MU1/MU2 mutate the parsed window, the dump's sha256 is pinned.
- **PITFALLS**: (1) `and al,0xbf` is a BYTE op; (2) a rival scored on END STATE can tie the truth - score the
  per-tick digest (first version 0/49); (3) "event then tick, one per turn" is policy, declared UNMODELED.

## Session 339-chain3 — M377: 0x8000 rides the WAR stamp, 0x10000 the first-contact truce

- **ACCEPT** `python3 -u scripts/m377_companion_bits.py` -> **`PASS M377: 8/8`** `c9e99e3b7e9f0a31`
  (`evidence/m377_companion_bits.txt:98`); re-run byte-identical (`evidence/m377_twice.txt`);
  `scripts/m377_mutate.py` **18/18 killed** (`evidence/m377_mutate.txt:20`). `:N` = a line of
  that evidence.
- **CARRIERS** (`:4-34`): 0x8000 <- the single mask 0x8010 @0x507d1a; 0x10000 <- 0x10004 at
  0x54d2e5 + 0x552680 (into FUN_00530640) and 0x5526b3 (the setter). 24 bare pushes of exactly
  0x8000/0x10000 image-wide, ALL into other callees.
- **HOSTS** (`:38-55`): FUN_00507ce0 is 80 B and only clears status&7 (FUN_005076d0(a,b,-1)
  @0x507d0d) then stamps 0x8010 — 0 essential edges AND `no entry->ret path skips the stamp` (a
  real unconditional test, not the zero-edge proxy). FUN_005525d0 stamps 0x10004 twice,
  FUN_00546800 once; its 4 essential edges are player-bit(a), 0x920434!=0, player-bit(b) and
  rel&0x8==0 (`and edx,0x8`@0x55261a, asserted by def-use); a bypass path DOES exist.
- **READERS** (`:56-61`): 0x8000 has THREE — `test DWORD,0x8020` @0x5380f2/0x541c5c and the byte
  test @0x53bbed. **M375's "0x8000 -> 1 reader" is RETRACTED** (its census took the imm from the
  whole operand, so a register test matched the `0x94d448` displacement). Lift readers require no
  clobbering write between load and test.
- **0x53bbed's ROLE** (`:62-63`): host FUN_0053bb90, only caller FUN_00545c50@0x545d4a. On the
  bit-set path it compares the pair scalar at 0x94e48c for (a,b) vs (b,a) @0x53bc1c; the skip path
  zeroes the flag. 0x547367 skips 'Sending TREATY OFF' x2 + NOPATIENCE(FRIEND) = "no treaty to
  cancel". All 27 direct stores are register-sourced: 0 provable clearer (`:90`).
- **HARDENED** by ai_review #410: +7 checks, MU15-MU18, 6 `sed`-repointed stubs restored.
- **PITFALLS**: (1) an objdump continuation line has NO third column; dropping it invents a
  phantom fall-through (0x507d06) and kills reachability; (2) `last_imm(whole operand)` matches the
  displacement — take the imm from the SOURCE; (3) a setter call's mask is push[-3].

## Session 339-chain2 — M376: the 0x92babc "12 slots" are alpha `#SOCIO`'s SE-effect matrix

- **ACCEPT** `python3 -u scripts/m376_socio_grid.py` -> **`PASS M376: 29/29`** `f22d2b46cc7e9507`
  (`evidence/m376_socio_grid.txt:115`; re-run byte-identical, `evidence/m376_twice.txt` sha1
  `ac23fc9540f77151`); `scripts/m376_mutate.py` **33/33 killed, cov G1-G4**
  (`evidence/m376_mutate.txt:36`). Static only, zero box.
- **REVIEW #409 (10 findings / 5 P1, all fixed in-gate)**: every constant is now read from an
  instruction or a file — header 0x24 = lea-disp - `mov esi,0x92ba98`; keyword capacity =
  `(0x927538-0x9270c0)/0x68`; record base = `mov esi,0x927b2c` - 0x59c (walk end 0x92a270);
  the BSS claim computes .data's file-backed VA end (0x6a9000) and MU26 patches a copy of the PE
  header to redden it; the rand noun is gated on both `call 0x64c6f0`/`cdq` legs; the reader's
  "same buffer" is gated on `push 0x997120` inside formatter 0x4237c0 plus the two call
  addresses; "8 records hit" reworded to the measured "8 records walked, 9 possible pairs". One
  dismissal: the cited `sha1 ac23fc9540f77151` is `sha1sum` of the FILE; the reviewer compared git
  blob ids (a different hash).
- **GEOMETRY** (a tiny insn emulator over 0x5a11ca..f3): cell = `0x92babc + 0xd4*a + 0x2c*b`;
  cell = **11 dwords**; 4 rows / 4 cells; row header 0x24 (name, 4 tech, 4 names).
- **SOURCE** `FUN_0057a070` parses alpha.txt `#SOCIO` (line 746 = the 11 keywords
  ECONOMY..RESEARCH, 748 = 4 categories, 749-764 = 16 choices): keywords -> 0x9270c0
  (0x68 B, count 0x927538, capacity 11), row names -> 0x92ba98+0xd4*o, the +/- tokens ->
  0x92babc. Column i = `strcmp(token,0x9270c0+i*0x68)`, count ADDED.
- **CONSUMER** (M374's bit24): unique (a,b) per faction in a 12-dword registry (`3a+b`), then
  the first weight > 0; stores category/choice at record **+0x584/+0x58c** (+ first-positive
  at +0x594). Derived: `0x9280b8-0x927590 = 0xB28 = 1*0x59c + 0x58c`, cross-checked against
  the reader's own 0x927b14/0x927b1c.
- **READER** 0x4a66d9 prints the pair: `[0x92ba98+d*0xd4]` category name,
  `[0x92baac+d*0xd4+e*4]` choice name (row+0x14), both appended — the agenda is TEXT.
- **NEGATIVES**: 0x92babc is BSS (raw .data ends 0x6a9000) => parser-built, not a .data table;
  rows 0..2 only, so Future Society (row 3) can never be an agenda; the 8th write 0x92a7fc is
  0x58c past the 8-record block end 0x92a270 (OPEN: 9-slot intent vs slack).
- **PITFALL**: per-faction field arrays are written `record[1] + field_off + i*0x59c`, so a
  "+0x584" field appears as the literal 0x927b14; 0x9280b8 looks like a base but is
  record[1]+0x58c. Do not read those literals as record bases.
- Rotated `## M286`/`## M287` VERBATIM -> `docs/named-archive-m376-rows{,2}.md` (sha1
  `25eb67cd987ee782`/`723e6eebf7c77ff8`) for the NAMED cap; both `--verify` PASS.

## Session 340-chain1 — M378: 0x800 = TREATY IN FORCE, 0x20000 = an outstanding treaty request

- **ACCEPT** `python3 -u scripts/m378_bit_nouns.py` -> **`PASS M378: 45/45`**
  `b841021cb7b0f4b8` (`evidence/m378_bit_nouns.txt:115`; re-run identical, sha1
  `da5742aa99cac132` both runs, `evidence/m378_twice.txt:2-3`); `scripts/m378_mutate.py`
  **17/17, NO-OP `[]`** (`evidence/m378_mutate.txt:19`). Zero box.
- **THE ARM B37 COULD NOT NAME** (0x5553e1..0x5553f9, FUN_005551e0): `and edx,0xfffdfbff` then
  `or edx,0x840` = **sets {0x800,0x40}, clears {0x20000,0x400}**, and the next instruction arms the
  50-tick lease `[pair+0x94d4c8]=0x32`. B37 proved 0x40 = "SET TREATY", so **0x800 is the durable
  TREATY-IN-FORCE flag**: this sign arm is its only setter; the PACT path (`test al,0x1`@0x555371,
  `and 0x20c00`) clears it, and M366's war mask `0xfaeef378` clears it.
- **0x20000, the other leg**: `jge 0x555405` on `[pair+0x94d820] >= 0` reaches a 2-insn arm that
  only `or eax,0x20000` on the SAME load (0x55536b); that field takes a **-1 sentinel** (0x55fce0)
  => INFERRED "a treaty request is OUTSTANDING" (both solve arms clear it).
- **0x400 is never asked alone**: all 5 field-inline tests carrying it (`0xc10 0xc11 0xc30 0x40c30`)
  carry 0x800 too; register-form readers `test ah,0x4`@0x5552ff (gates RNG 0x64c6f0) + 0x5468c7.
  **0x20000 has 0 direct readers** (MU13).
- **FUN_00552970 is NOT a 0x800 setter** (B37's lead): its `or al,0x40`@0x552ce4 sets 0x40, and the
  preceding store 0x552cca clears only 0x20. The window's two `and 0xfffff3ff` (0xc00) land on the
  **sibling field +0x94d468** - which has its own 0x400/0x800 bits.
- **CAP**: NAMED 247,824 -> 245,647 B; `## M366`+`## M319` rotated VERBATIM into
  `docs/named-archive-m378-rows.md` (19 rows=19 bullets, `--verify` PASS).
- **PITFALL**: a jcc's operand is one field, so `src()` (splits on comma) returns "" and a
  branch-target scan finds zero predecessors; use `imm2(i.ops)` for one-operand mnemonics.

## Session 340-chain2 — M379: record +0x594 has two AI readers; M376's "8th agenda write" is a pointer, not a store

- **ACCEPT** `python3 -u scripts/m379_field594.py` -> **`PASS M379: 31/31`** `256603d5fb70d2ad`
  (`evidence/m379_field594.txt:85`; x2 cmp-identical); harness
  **22/22** (`evidence/m379_mutate.txt:27`). Static only, zero box.
- **READERS** (positive-displacement sweep): exactly 2 loads of `[k*0x59c+0x927b24]` —
  `0x5a1eac` FUN_005a1ad0 (skip <0, index the local 11-effect vector, >0 adds the weight
  `[0x94e488+k*0x82f*4]`, <0 rejects) and `0x54696c` FUN_00546800 (eax spills to `[ebp+0xc]`,
  `[0x94d67c+..]`, negative -> message block 0x546983).
- **NO static +0x594 store** (mnemonic-complete classifier); the lone
  `[reg+0x594]` (0x4ffff2) is a `malloc(count*4)` heap array (`ds:0x997b20`, store 0x6146c7).
- **RETRACTION (M376 OPEN):** a control-flow interpreter runs the block's own bytes
  (0x5a1160..0x5a121c): **7 bodies, 6 back-edges, 35 stores in 0x9280b0..0x92a268, terminal
  edi 0x92a7fc**, terminated after 1413 steps. `ebx` starts at 1, is inc'd in the body and
  `cmp ebx,8 / jl` tests after it — **0x92a7fc is the terminal POINTER** (seed+7*0x59c),
  never an immediate, never stored. M376 used the bound constant as an iteration count.
- **EXTENT:** 8 records (8*0x59c = 0x2ce0 B): save/load pushes `0x2ce0`+`0x927590` twice;
  8 walks bound at 0x92a270; no static operand addresses a rec-8 field; 0x92a270 is itself a
  scalar global (`mov ds:0x92a270,eax`) -> no 9th slot; slot 0 (human) never seeded.
- **REVIEW #412 (10 findings / 2 P1 / 8 P2, all fixed in-gate):** printed digest + cmp instead
  of a file sha1; complete store classifier; CFG interpreter (+MU19/MU21 algorithm mutants);
  register/branch-target gates; enumerated extent; exe sha1 gated; rotate refuses stubs.
- **LIMIT (OPEN):** stack/heap-copy readers, split displacements (+0x400/+0x194) not excluded.
- Rotated `## M311`/`## M305` VERBATIM -> `docs/named-archive-m379-m311-m305-rows.md`
  (`--verify` PASS).

## Session 340-chain3 — M380: 0x94e48c is the MIGHTY/MEEK strength scalar; 2 of 27 rel rewrites DO drop a stamp

- **ACCEPT** `python3 -u scripts/m380_diplo_power.py` -> **`PASS M380: 7/7`** `5dfd436fe4093015`
  (`evidence/m380_diplo_power.txt:135`; re-run same, `evidence/m380_twice.txt` sha1
  `7455c8e2b5767fc9`); `scripts/m380_mutate.py` **23/23 killed** (`evidence/m380_mutate.txt:23`).
  All 3 M377 OPENs answered.
- **NOUN (OPEN #1)**: per-faction dword at block+0x105c (70 operands, 67R/3W; stride 0x82f dwords,
  base 0x94d430). Its one two-faction compare picks a string: `cmp
  field[a],field[b]`@0x54dcf0, `jle` -> 'MEEK' 0x690f20, else 'MIGHTY' 0x690f18 — a strength
  rating; composition OPEN. WRONGED/ENEMY next door gate on 0x426d60(rel,0x10).
- **BRANCH (OPEN #2)**: FUN_00545c50 is the hub on ds:0x920700; mode 2 -> 0x53a9c0
  (REJPACTMEEK), 3 -> 0x53bb90 (REJTREATYMEEK) = PACT/TREATY validators. Mode-3 arm @0x545d43:
  `call validator / test eax / jne tail / test edi / je tail / call 0x540390`, edi set once at
  0x545ce9 as `sete(ds:0x92077c==3)` — a refusal reaches 0x540390 only when status is 3;
  otherwise NO action, straight to the SEH tail.
- **ERASURE (OPEN #3) + RETRACTION**: M377's "0 provable clearer" was shape algebra over the
  store (opaque source register), not lineage. Def-use behind the 27 finds **2 provable
  droppers**: 0x551b1d `and edx,0xfaeef378` clears **0x10000** on the war mask (load @0x551b0b);
  0x555430 `and ah,0x7f` clears **0x8000** under `(0x985afc&0xf)==2p+1` (load @0x555427). Both
  RMW one pair dword, so the stamps are erasable. Other 25: 11 PRESERVE, 14 unknown.
- **PITFALLS**: (1) `[reg*4+0x94e48c]` is NOT a 4-byte array — all 19 carry the ×2095 scaler
  across several registers; a per-register marker match fails 10/19.
  (2) only `and` clears bit 15 and `or` never does — an `ah` blind spot invents 3 droppers.
  (3) a linear backward walk crosses blocks; stop at a `jmp`.
- Rotated `## M283` VERBATIM -> `docs/named-archive-m380-m283-rows.md` (sha1 `884865b3`).

## Session 341-chain3 — M381: bit 13 (0x2000) is a PEACE stamp with TWO setters; the strength one is strict > vs the peer's own scalar

`python3 -u scripts/m381_bit13_noun.py` -> **`PASS M381: 9/9 gates digest 2fa1a4100ec6f4f6`**
(`evidence/m381_bit13_noun.txt:149`), second run byte-identical; harness `scripts/m381_mutate.py` ->
**`RUN PASS 20 mutants, 0 unexpected`** (`evidence/m381_mutate.txt:22`). Static, zero box.

- **The comparison M380 left open is confirmed and asymmetric in the right way**: at 0x50392f the
  chain folds to 2095*ecx with **no `add esi`** (`:22`), the load is faction ecx's OWN
  `0x94e48c`, and `cmp eax,DWORD PTR [edi]` @0x503936/`jle 0x50396a` @0x503938 is a **strict `>`**
  against faction esi's own value (`:25-30`). The threshold is therefore **the peer's live
  MIGHTY/MEEK scalar** - no constant, no scale, no fraction; equality does NOT stamp.
- **The `+esi` contrast proves the reading**: +esi appears only in the two relations chains
  (0x5038f4 row edx, 0x50390f row ecx); the strength chain has none (`:24`). A pair-index reading
  (R4) dies on that measurement.
- **`[edi]` walks the field, one faction per iteration**: edi0 = 0x950548 = field(1), +0x20bc, stop
  0x95ea6c = field(8) -> **factions 1..7** (`:36-38`).
- **Guard**: two factions are skipped (`cmp esi,[ebp-8]/[ebp-4]`), a per-faction table byte at +7
  must equal esi, row([ebp-8],esi) must carry **PACT (0x1)**, row([ebp-4],esi) must be
  **peace+commlink (0x10 clear, 0x8 set)**, then the strict strength test -> `push 0x2000` ->
  `FUN_00551a20(esi,[ebp-4],0x2000)` (`:7-11`).
- **RETRACTION of the fuel for a "MEEK" noun**: FUN_00502cd0 stamps 0x2000 at a **second** site,
  0x506cf1, whose only guard is `test BYTE [row(edi,esi)],0x10 / jne` - **not at war** - with no
  0x94e48c operand in its 8-instruction window (`:12-13`). A strength-gap-only noun (R6) is refuted
  by that site. The flag is a standing **PEACE** marker; 0x50393d is the strength-conditioned leg.
- Both legs write **both rows**: all 6 dword AND masks in FUN_00551a20 preserve bit 13 and the
  unconditional tail ORs the mask at 0x551be6/0x551c09 (`:44-47`). "Weaker row only" (R5) dies.
- Follow-on: if esi's stat at +0x94f504+4*[ebp-4] has 0x800000, `FUN_00531b0([ebp-4],esi,+3)` - the
  **attitude delta** (adds to [a,b]+0x94d488, clamps to 0x14) (`:50-54`).
- Readers: **5 byte-form** `test ah,0x20` sites (0x54820d 0x5555a0 0x55563b 0x55572d 0x555747) and
  **1 dword-form** 0x4db30b (`and eax,0x2000` -> `FUN_006050d4`); 0x555747 guards the bit-31 clear
  `and eax,0x7fffffff` @0x555750, which **pins M373's protector to an instruction pair** (`:57-60`).
- Pitfall re-confirmed: a `94d448` dword grep cannot see bit 13 - it is read in the **byte +1**
  (`0x94d449`? no: `ah` = bits 8-15 of the loaded dword) form. `push 0x2000` also collides with
  0x200000 in flat greps; the census must read the immediate exactly.
- Host correction: the stamp lives in **FUN_00502cd0** (nearest `push ebp/mov ebp,esp`), not
  FUN_005024a0 - the 0x502a51/0x502a82 blocks have no frame and mislead a "last call site" read.

## Session 341-chain2 — M382: the 0xc00 cluster has 15 readers, not seven; 0x5468c7 asks bits 2|16

- ACCEPT `python3 -u scripts/m382_treaty_readers.py` -> **`PASS M382: 35/35`** `90cb89f84ce7feeb`
  (`evidence/m382_treaty_readers.txt:125`; re-run cmp-identical, `evidence/m382_twice.txt`); harness
  **24/24 killed** (`evidence/m382_mutate.txt:23`). Static only, zero box.
- **CENSUS** (`:9`,`:22`): 36 immediate-mask inline `test [..+0x94d448],imm` + 9 dynamic-mask; **5 pair**
  (0xc30, 0x40c30, 0xc30, 0xc10, 0xc11) and 2 that ask 0x800 alone (0x558cbd/0x56c153, mask 0x810).
  Register readers: 144 loads scanned (bounded 8-insn scan,
  stops on any write to the base reg), **8 meet 0xc00** (0x503727 0x546cde 0x5552ff 0x5567bb
  0x558b9d 0x559d04 0x560b77 0x56b652). Population = **15**; the shortlist named 7, of which 6 are readers.
- **RETRACTION (shortlist premise):** 0x5468c7 does NOT ask 0xc00 — `test al,0x4` (bit 2) then
  `test eax,0x10000` -> `[ebp-0x50]` at-war flag. The cluster reader in FUN_00546800 is 0x546cde
  (`test ah,0x8` = 0x800). The census, not the list, is the population.
- **THE ASK** (`:100`): every inline site asks `(pair_dword & mask) != 0` with mask ⊇ 0xc00 and per-caller
  extras {0x30, 0x40030, 0x10, 0x11}. Nonzero = "an accord standing exists" -> **veto on hostile action**
  (0x4ec9c3 bails 0x4ed94e; 0x5859ae bails 0x587078 only when it is ABSENT) or a
  **cooperative selector** (0x563165 unit target, 0x56a8a2 nearest-unit counter, 0x523a7c accept the choice).
- 0x5552ff is the **sole 0x400-only** reader and it gates M378's proposal roll (0x840 arm / 0x20000 arm /
  pact clear); 0x560b77 is the sole 0xc00-only (both bits) reader. The 15 span **8 host functions** (5 for the
  6 named cluster sites); AI hub FUN_0055f650 hosts 5 of 15 (`:107`).
- **LIMIT (OPEN):** the 9 dynamic-mask inline sites (`test [mem],reg`) are unread — a runtime mask could
  name 0xc00; register-through-copy and stack-copy readers are not walked.

## Session 341-chain3 — M383: 0x94e48c is a per-UNIT (offense+armor) sum; 12 of M380's 14 rewrites resolve

- **ACCEPT** `python3 -u scripts/m383_composition.py` -> **`PASS M383: 9/9`** `1d419b65323aec6c`
  (`evidence/m383_composition.txt:156`), two re-runs identical (`evidence/m383_twice.txt:4`);
  `scripts/m383_mutate.py` **29/29 killed** (`evidence/m383_mutate.txt:33`).
- **COMPOSITION (M380 OPEN #1 closed)**: the one ADDer 0x5579ea stores
  `field + ((A+B)*(C+6))>>3`, the term PARSED not inferred: A = FUN_005706c0, B =
  FUN_00570670, each `(byte[0x98ad88+0x25/0x26 + 52*type], faction)`; type =
  word[52*unit+0x933282] (`[ebp-8]` = 52*u, 13*4 measured); C = FUN_005ac0a0(unit,0,0).
  The scalar is the sum over the faction's units of (offense+armor) x rate — NOT a
  per-turn counter; the sibling +0x1060 takes A alone at the same rate. Bases
  0x92b950/0x92fd18 + the +0x25/+0x26 fields are M356's (nouns INFERRED); each indexes
  16*id, a negative entry falling back to a faction stat (0x94dc58 x 0x92a2e8/0x92a2dc).
- **THE 14 (M380 OPEN #2 closed to 12/14)**: must-dataflow over the function CFG resolves
  **12/14 to PRESERVE, 0 new droppers** (`:136`); totals 23 PRESERVE / 2 DROP / 2 unknown.
  The last 2 copy stack slots -0x50/-0x4c written from the field at 0x52affb/0x52b004,
  but over a CLOSED CFG (5 jump tables resolved from their `cmp/ja` bounds, 0x52ba1c:
  0x2a entries) the writer does NOT dominate the store.
- **PITFALLS**: (1) cdecl — the LAST push is arg0; reversing swaps table id with faction
  silently. (2) a `mov` to memory must route to the slot store BEFORE the register branch.
  (3) `or r,reg` preserves an IN bit but turns a provable 0 into unknown. (4) seed every
  register UNKNOWN at entry, or a join inherits another path's value.

## Session 342-chain6 — M388: slot 0's agenda pair has NO writer; the SE dialog stops at the live grid

- **ACCEPT** `python3 -u scripts/m388_agenda_slot0.py` -> **`PASS M388: 39/39`** `e03bfb351d33c64e`
  (`evidence/m388_agenda_slot0.txt:164`), two runs identical (`evidence/m388_twice.txt:3`);
  `scripts/m388_mutate.py` **23/23 killed** (`evidence/m388_mutate.txt:22`), kill = the gate's own FAIL line. Static only, zero box.
- **GEOMETRY** (`:12`,`:20`): the bit-24 randomizer's own imms — seed 0x9280b8, stride 0x59c,
  `mov ebx,0x1` / `cmp ebx,0x8` — give **7** records, bases 0x927b2c..0x929cd4, end 0x92a270;
  slot 0 = 0x927590 and its pair 0x927b14 (CAT +0x584) / 0x927b1c (CHOICE +0x58c) fall out of that
  arithmetic (`:21`), never authored. Block = 8*0x59c = the 0x2ce0 pushed at 0x596ea4 (`:19`).
- **WRITER = NONE** (`:23-34`), four censuses over 64,494 stores: (a) the five agenda displacements
  sit in exactly 3 stores (0x5bee99/0x5bf5cd/0x5c6173), all C++ ctors (vtable 0x67902c), none in a
  0x59c/0x927 context; (b) only 2 stores carry a disp32 inside the block (0x4dd996/0x57efe4, rec+0);
  (c) the folded form `[i*0x59c+0x927b14..20]` has 33 operands and **0 stores**; (d) 39 pointer
  seeds, none on the pair — the one naming slot 0 (0x579e9c) is skip-guarded (`:109`).
- **SE PATH STOPS AT THE GRID** (`:115-139`): dialog key handlers FUN_4b5530/FUN_4b55d0 (Enter 0xd /
  ESC 0x1b) call commit FUN_004b2570 — store `[eax+ecx*4+0x94d658]`, eax = faction*0x20bc, source
  `[faction_obj+0xcf8+cat*4]`; 19 body stores: **1** grid dword, 1 at the block's +0x20 counter, **0** in the agenda block. The grid is what the scorers
  COMPARE the agenda to (0x522df1/0x531fd8/0x555dd5), never copied from.
- **SENTINEL** (`:148-149`): choice = `rand%3 + 1` (1..3, never 0) and all 9 loads of +0x58c are
  0-tested (5) or name-formatted (4) => slot 0's (0,0) is a designed "no agenda" row, not a
  placeholder for anyone's SE choices. The pick's premise is REFUTED.
- **OPEN**: slot 0's OWNER (human vs unused id 0) — M43: the human is not block 0 in the 0x20bc
  family; the 0x2ce0 block is pushed to the save/load helpers 4x (2 name the block, 2 a stack twin, `:110`).
- **PITFALL**: the compiler folds `rec(i)+field` into `[i*0x59c+0x927b14]`, so a 0x584 displacement
  grep misses every reader; and 0x927b14 is ALSO a 4-stride base in two `lea`s. Derive from the walk.

## Session 342 — B38: the `#SOCIO` SE-effect matrix is executable (9/9, 12 mutants, zero box)
- **The grid.** `data/alpha.json` `#SOCIO` (19 records) -> 4 categories x 4 choices x 11 keyword
  columns; each entry = the signed count of the token's `+`/`-` prefix. Geometry recomputed from
  the dump: 0x350/0xd4 = 4 rows, 0xb0/0x2c = 4 cells, 0x2c/4 = 11 dwords, row = 0x24 header + 0xb0 (`evidence/b38_socio.txt:17-18`); 16 cells / 39 tokens / max |v| 5
  (`:39`). `python3 -u -m sim.socio` -> `PASS B38: 9/9 gates  digest e0bb2deb53ecb96c` (`:78`),
  re-run byte-identical.
- **Parity.** Both vectors M376 measured off its emulated parser are re-read from
  `evidence/m376_socio_grid.txt:42-43` and reproduced field for field — Police State
  `[0,-2,2,0,0,2,0,0,0,0,0]`, Free Market `[2,0,0,0,0,-5,0,-3,0,0,0]` (`evidence/b38_socio.txt:42`);
  4 empty cells at choice 0, 12 first-positive, Police State -> 2 (`:44`).
- **Application.** Police State/Planned/Power/Thought Control -> `[0,-4,1,0,4,4,2,0,2,-1,0]`
  (`:50`); all 256 settings agree with a dict reference; a category's delta = its choice's vector.
- **Consumer.** The bit-24 agenda triple (category, choice, signature): 12 add / 4 reject, the 4
  empty cells store -1 — M379's reader polarity reproduced (`:57-61`).
- **FINDING (negative, measured).** `0x92babc` is NOT an input to `0x94e48c`: 0 matrix operands in
  the 36-insn M383 chain around the store `0x5579ea` (`:65`); no SE->military wiring is modelled.
- **Harness.** `scripts/b38_mutate.py` -> `RUN PASS 12 mutants, NO-OP []`
  (`evidence/b38_mutate.txt:14`); per-gate mutant map in `## B38`.
- **PITFALLS**: (1) `#SOCIO` carries NO numbers — the effect is the PREFIX LENGTH ('-----' is -5),
  so a sign-only reading is silently wrong. (2) `mov edx,[ebx+0x94e48c]`@0x5579da is a LOAD; a
  store classifier keyed on "the address appears" counted two. (3) NAMED was 2.7 KB from FAIL, so
  B3+B4 were rotated verbatim first.
- **NEXT**: chain-1 pick (a) — the two peace writers outside `FUN_005537d0` (0x53fcb3 / 0x523f4c).

## Session 342-chain4 — M386: +0x94d820 is the X of a per-faction coordinate PAIR (+0x94d824 = Y), not a deadline/counter

- **ACCEPT** `python3 -u scripts/m386_marker_pair.py` -> **`PASS M386: 55/55`** `3e6d87261b7fe88e`
  (`evidence/m386_marker_pair.txt:146`; pinned table `401580f3c8ad292e` `:143`), re-run identical
  (`evidence/m386_twice.txt:2`); `scripts/m386_mutate.py` **15/15 killed** (`evidence/m386_mutate.txt:19`).
  Static only, zero box; round-1 review hardened G2-G7.
- **ANSWER**: the X half of a (x,y) PAIR at `0x94d448 + 0x20bc*f + 0x3d8` (Y at +0x3dc). 6 writers move both
  halves: 5 write -1 to BOTH (`or reg,-1`), 1 copies a UNIT x,y (0x558e0c/12 <- `movsx
  [..+0x95da10]`/`[..+0x95da12]`, stride 0x130); 1 lone X=-1 (0x55fce0) disables the marker (`:35-51`).
- **READERS = MAP ARITHMETIC** (`:69-75`): 0x557d29-4d computes `(Y*ds:0x692184 + (X>>1))*11*4+3` and reads
  byte +3 of the 0x2c tile array 0x92ae14; FUN_004e34f0 cmp's x/y vs ds:0x92a378/0x92a37c.
- **R1 DEADLINE refuted** (`:108-112`): 0 RMW on either half, 0 loads meeting ds:0x985afc within 6 insns; the
  real per-turn cell +0x80 (0x94d4c8) is load/dec/store 5 insns away. **R2/R3 refuted** (`:120`): 0 inc/dec/add,
  0 absolute forms, all 54 references base-register-relative.
- **M378 CORRECTION** (`:98`): the guard's base at 0x5553a4 is `ebx = 0x20bc*esi`, the PARTNER row, and a CFG cut
  proves 0x55531d DOMINATES it - jge 0x5553ac tests the partner's marker X, not the pair's. 0x20000
  stays an OUTSTANDING request INFERRED: 0 readers ON THE RELATIONS DWORD (`:125`, scanner control 373 tests),
  cleared by the exact `and 0xfffdfbff` (`:127`); its gate is the partner's marker.
- **INFERRED**: the marker = the faction's "unit-of-interest" tile (best unit by distance 0x8f0d34; HUD
  highlights the unit there; 0x5a5776 clears it). Which unit, and why the arm reads the PARTNER's, stay OPEN.
- **NAMED**: rotated settled `## M342` VERBATIM to `docs/named-archive-m342-rows.md` (verify PASS 9/9).

## Session 342-chain3 — M385: nine dynamic-mask sites resolved; no 0xc00, 0x400 at two (M382's sole-0x400 reader RETRACTED)

- **ACCEPT** `python3 -u scripts/m385_mask_walk.py` -> **`PASS M385: 44/44`** `0103209f070e60f7`
  (`evidence/m385_mask_walk.txt:140`), re-run identical (`evidence/m385_twice.txt`, cmp);
  `scripts/m385_mutate.py` **33/33 killed** (`evidence/m385_mutate.txt:36`). Static only.
- **DEF-USE** (`:17-26`): 4 LITERAL sites - 0x1000 @0x4dafcf (0x4db003/0x4db01f), 0x2000
  @0x4db035 (0x4db063/0x4db07f); the nearest def DOMINATES each site (no branch enters the
  def-site gap, `:35`).
- **STACK-COPY** (`:18-21`,`:37-52`): 4 sites take edi = `[ebp+8]` (`ret 0x4`, one literal
  push each). FUN_004dacc0: 4 callers push {0x20,0x2000000,0x400,0x40000}; FUN_004dabb0:
  0 call insns + 0 dword refs of 0x4dabb0 in 3,067,904 B -> **DEAD-INF** (2 sites excluded
  from the proven set).
- **REGISTER SITE** (`:59-82`): 0x574a66 masks `(0x0|0x10)|0x20` = **{0x20,0x30}**.
- **VERDICT** (`:86-95`): 7 PROVEN + 2 DEAD-INF; 0x800 at no PROVEN site; the 0xc00 pair at no
  PROVEN site; **0x400 asked ALONE at 0x4dacf7/0x4dad22** (push 0x400 @0x4db0aa, one test,
  two je paths). M382's "0x5552ff = sole 0x400 reader" is **RETRACTED**, counted against
  M382's own PASS evidence: 1+2 = 3, population 15 -> 17 (`:124-131`).
- **PITFALLS**: (1) arg = `[ebp+8]` for a `ret 0x4` callee. (2) A flat-dump boundary is
  neither the ebp prologue nor the last `ret` (0x4dad40 ends 0x4dadc2;
  FUN_004dadd0 is frameless). Entry = call-target UNION prologue,
  checked vs index.csv (`:112-120`). (3) `or al,imm` is a partial write: map al->eax.
  (4) M382's 0x94d448 count (653) calibrates the dword census.
- **REVIEW (10 findings)**: dominance-gated def tracer; caller decoder requires `ret 0x4`
  + one literal push; exe size asserted; "0x400 alone" == mask 0x400; population COUNTED
  from M382's evidence; second-derivation digest; rotate `--verify` full sha1.
- **OPEN**: FUN_004dabb0's entry mechanism (INF) and 0x551cf0's boolean-arg noun.

## Session 342-chain2 — M384: 0x400 has 7 setters; 5 of them hide behind a mask ARGUMENT

- **ACCEPT** `python3 -u scripts/m384_bit400_writer.py` -> **`PASS M384: 39/39`** `2c2e226fe292f0f6`
  (`evidence/m384_bit400_writer.txt:280`; re-run `cmp`-identical, `evidence/m384_twice.txt`);
  `scripts/m384_mutate.py` -> **23/23 killed**, baseline green (`evidence/m384_mutate.txt:26`). Static, zero box.
- **CENSUS** (`:10` `:16`): the pair dword has **42 writers** = 27 whole-dword `mov` at the
  displacement + 15 through a `lea r,[idx*4+0x94d448]` pointer (found by a 2-pass CFG
  dataflow, tags intersected at joins). **Zero** `and/or/xor/add` at the displacement --
  which is why every mask grep missed the writers.
- **THE SETTERS (7 sites, 7 functions)**: 2 hardcoded ORs -- `0x5534ae or ch,0x4`
  (FUN_00553350) and `0x555a6b or ah,0x4` -> store `0x555a6e` (FUN_005551e0) -- plus
  **5 mask-API callers**. `0x555a6e` sets 0x400 only when `(pair & 0xc00)==0` and bit 5 is
  clear (bits 1/5 select the 0x800 arm instead); FUN_00553350 sets it when P1 bit4 is
  clear and (531090()!=0 or bit5 of either side).
- **THE API (new)**: `FUN_00551a20(owner, other, mask)` ORs `mask` into the pair after
  `and 0xfaeef378` on its clear arm (complement `0x05110c87` carries bit 10 -> **0x400 is
  wiped there**) and always ORs `mask|0x80000108`; `FUN_00551cf0(owner, other, mask, set?)` sets or clears `~mask` on the same
  dword. Of **106** call sites (70 + 36) **95 masks resolve**: 5 pass 0x400 with set=1
  (0x41b2d2 0x4cd6f6 0x5470d6 0x59aef0 mask 0x400; 0x594cf7 0x420) and 2 clear it
  (0x4db11b 0xc20, 0x519bb5 0xc00). So the bit is written by **argument**, not by an
  inline constant -- the run context's "writer unfound" is now a population, and the
  M378 arms are the clear half of the same API.
- **PITFALLS**: (1) `mov [ebp+0x8]` vs `[ebp+8]` breaks a naive slot key -- normalise the
  offset. (2) Backward walks must follow `preds[i]`, not `i-1`: the next instruction in
  address order after a `jmp` is another path's code and leaked `or ah,0x8` into the
  0x555a6e set-mask (0xc00) until fixed. (3) `0x40020`/`0xc0020` are bits 18/19, NOT bit
  10 -- the grep that "found" them was an arithmetic error the instrument refuted.
- **OPEN / INTERSECTED**: 7 call-site masks are runtime (5 in the 0x4dadxx family, 2 load
  `[ebx+0x18]`), 4 passthrough. One of those is now concrete: `FUN_004dacc0` is a
  caller-mask SET/CLEAR gate (`test [pair],edi` -> `FUN_00551cf0(...,edi,1)` at 0x4dad05
  or `(...,edi,0)` at 0x4dad30) and M385 `:55` pushes **0x400** into it at 0x4db0aa -- so
  an 8th live 0x400 setter exists behind that argument. `0x52b9c7/0x52b9d0` remain M383's
  two stack-copy slots.

## Session 342-chain5 — M387: M380's last two rewrites split on an arg7 guard the store does not carry

- **ACCEPT** `python3 -u scripts/m387_last_two.py` -> **`PASS M387: 11/11`** `c0e46fd18f2fc313`
  (`evidence/m387_last_two.txt:111`), twice identical (`evidence/m387_twice.txt:10`);
  harness **20/20** (`evidence/m387_mutate.txt:24`); static, zero box.
- **BLOCKER, measured**: FUN_0052a720 (4859 B) closes over 5 jump tables, 0
  unresolved edges (`:12`); slots -0x50/-0x4c have ONE writer each (52affb/52b004, from the
  pair dword) and ONE reader (`:21-25`) - a verbatim dword copy.
- **GUARD 1 [ebp+0x8]**: 7 reads / 0 writes (`:43`), indexing BOTH 42-entry tables (`:13`).
  M383's non-dominance witness is predicate-INFEASIBLE (0x52a759 `jg` msg>0x30 AND 0x52b904
  msg==0x16 on one value, `:32`). Pinned: 1 of 53 messages reaches the store
  (`:49`); T1[0x16]=0x52a9e7, T2[0x16]=0x52af1b = the snapshot case.
- **GUARD 2 [ebp+0x1c]**: the snapshot sits behind `test eax,eax / je 0x52b1ee`
  (0x52af1b-0x52af30) and the store block reads [ebp+0x1c] 0 times (`:78-80`). The
  writer-skipping paths are exactly arg7==0 (0x52b1ee) or count==0 (0x52b88c, `:66-69`);
  count = (0x48+0x7ff)>>11 = 1 -> that leg is dead (`:74-75`).
- **VERDICT**: arg7!=0 -> PRESERVE (the stored dword IS the pair dword read); arg7==0 ->
  UNWRITTEN frame dword written into +0x94d448 (`:82-85`) - not a stamp drop. M383's 23/2/2
  becomes 23 PRESERVE + 2 DROP + 2 CONDITIONAL (preserve / uninit by leg), not 25/2.
- **RETRACTION**: M383's "the writer does NOT dominate" is not an instrument limit - the
  writer is genuinely skipped on a feasible path.
- **0x20 (M366)**: carried by the copy, tested 0 times here (`:89-91`) -> the noun stays INF.
- **PITFALLS**: `test X,X` compares with ZERO (folding X as its own second operand inverts
  every `jne`); keep the tracked set closed (eax/ax/[ebp-0x28]) or the loop state space
  explodes (3.3M steps); cdecl arg7 = [ebp+0x1c].
- **NEXT**: caller census for arg7==0 with msg 0x16 (is the UNINIT leg live?).

## Session 343-chain1 (2026-11-24) — B39: the relations API FAMILY — four entry points, TWO words

`python3 -u -m sim.relapi` -> **`PASS B39: 12/12 gates  digest 1c0a06e178521ef3`**
(`evidence/b39_relapi.txt:48`), re-run byte-identical; `python3 -u scripts/b39_mutate.py` ->
**`RUN PASS 12 mutants, NO-OP MU9`** (`evidence/b39_mutate.txt:13`). Static, zero box.

Pick (a) from B38 answered half: the peace host **`0x523f4c`** executes, and it is a three-call block
over TWO words. Field homes (`:29`): `0x551a20` -> A (`0x94d448`, 8 stores), `0x551cf0` -> A + the B37
lease `0x94d4c8`, `0x551c40` -> **B (`0x94d468`)**, `0x551d70` -> B. All four carry the `f*2095` row
scale and `0x94d468-0x94d448 = 0x20` = 8 dwords — B is a second slot of the same per-faction block,
not a mirror: `0x551c40`'s two OR stores take DIFFERENT partner registers (`eax`/`ecx`), i.e. both
directions in one call, while A is untouched.

The block (`:38`): `0x551a20(esi,edx,0x50)`, `0x551a20(esi,edi,0x1)`, `0x551c40(esi,edi,0x2000)`.
Guards read from the bytes (`:39`): `test al,0x1 / je 0x523f38`, `test eax,0x2000000 / jne 0x523f7a`,
`cmp esi,edi / je 0x523f60`. **Corrected in review:** `0x2000000` skips the block only when A-row bit0
is SET; bit0 CLEAR runs the writes and never consults it (`:42`). A self-pair skips only the `0x1` and
`0x2000` writes. The `test bl,0x20` arm of `0x551c40` ANDs `0xffffffbf` — it clears `0x40` and does
not set `0x20` (`:32`). The lease immediate `0x32` is read out of the dump, not hardcoded (`:32`).

New: M381's `0x2000` PEACE also lands on word B via `0x551c40`; PEACE is carried in BOTH words.
OPEN: the noun of the `0x1` write on A (M364's PACT candidate), every noun on B, B's readers.
Review: 11 findings (6 real gate defects — 2 vacuous rivals, hardcoded 0x32, uncensused symmetry,
unpinned extents, host guards not read from bytes) all fixed at head `1c0a06e1`, 12 mutants.
Pitfall: the dump's store operand usually has NO displacement — the field is folded into a register
by the preceding `lea`; a displacement grep alone reports zero stores for `0x551c40`/`0x551d70`.

## Session 343-chain3 — M390: FUN_004dabb0 is DEAD-INF by every dispatch form a PE32 has; 0x551cf0's 4th arg is SET/CLEAR polarity

- **ACCEPT** `python3 -u scripts/m390_entry_noun.py` -> **`PASS M390: 47/47`** `bafd75107d142bc4`
  (`evidence/m390_entry_noun.txt:188`), twice byte-identical (`evidence/m390_twice.txt:3`);
  harness **16/16 killed** (`evidence/m390_mutate.txt:36`); static, zero box.
- **Q1, mechanism named**: `FUN_004dabb0` (122 B, 48 insns) has ZERO of every
  entry mechanism - 0 `call` (`:79`), 0 `jmp`/`jcc` (`:80`), 0 branch into the body from
  outside, 0 VA immediates, 0 stored dwords in 3,067,904 B (`:89`), 0 register-indirect
  sites loading a family address (`:109`).
  Predecessor is `ret 4` at 0x4dabad, prologue is the family signature (identical to the
  CALLED sibling 0x4dac30) -> it is a real entry, not a mid-body landing pad.
- **WHY THE CENSUS IS COMPLETE (new law)**: ImageBase 0x400000, `DllCharacteristics=0x0`
  (no DYNAMIC_BASE), reloc dir `(0,0)` - never relocated, so any pointer holds the literal
  dword. Control: live sibling **0x4dab90 IS stored once**, .rdata VA 0x677ff8, inside a
  187-entry .text-pointer run (`:98`); 14,754 .text addresses stored image-wide.
- **Q2 ANSWERED**: `FUN_00551cf0(a,b,mask,flag)` — `flag!=0` -> `or` the mask in (SET) and,
  if mask has 0x40, stamp 0x94d4c8=0x32; `flag==0` -> `not`+`and` (CLEAR), no timer touch.
  Single row `idx=a*0x82f+b`. Callers: 36 sites = 26 push 1, 6 push 0, 4 pass a runtime
  register (`:158`); M385's gate corroborates (0x4dad05 bit-clear->push 1, 0x4dad30
  bit-set->push 0). Noun = SET/CLEAR polarity, not "arm the timer".
- **Retraction**: M385 grouped 0x4dabb0 with 0x4dacc0/0x4dac30; the field splits them -
  0x4dabb0 writes 0x94d448, 0x4dac30 writes 0x94d468.
- **OPEN**: an address built arithmetically (split immediates) is not excluded; no evidence.
- **PITFALLS**: the linear dump covers data bytes (104 out-of-section absolute operands);
  backward push collection yields `[arg1..arg4]` - arg4 is the LAST element.

## Session 343-chain2 - M389: the 0x4dadxx family's five OPEN masks are verbs (60/60)

- **ACCEPT** `python3 -u scripts/m389_family_mask.py` -> **`PASS M389: 60/60`** `05a36a50540466f3`
  (`evidence/m389_family_mask.txt:113`), `python3 -u scripts/m389_mutate.py` -> **27/27**
  (`evidence/m389_mutate.txt:31`).
- **REVIEW** #425: 10 findings, all fixed at head - site-level operand gates (0x4dad30's 2nd push = edi; guard window = 1 push + 1 `mov ecx`), operand-verified verbs, PE-mapped VA, cites re-pointed (60 checks, 27 mutants).
- **THE FIVE SITES** (M384): the four register masks resolve INSIDE FUN_004dadd0 —
  `mov ebx,0x4`@0x4daea3 -> 0x4daedd, `mov ebx,0x2`@0x4daf07 -> 0x4daf41, `mov edi,0x1000`@0x4dafcf -> 0x4db02d,
  `mov edi,0x2000`@0x4db035 -> 0x4db08d, zero intervening writes (`:19-23`). 0x4dad30's mask is
  edi=[ebp+8] of FUN_004dacc0; its 4 callers push {0x20,0x2000000,0x400,0x40000} (`:26-34`).
- **THE LADDER** `:43-52`: FUN_004dadd0 = 7 arms keyed by `FUN_0x6051fa(this+0x15a0,mask)`, ladder
  {1,2,4,8,0x10,0x1000,0x2000}, two `test [pair]` sites per arm; eax!=0 -> SET, eax==0 -> CLEAR on every arm.
  Five lows SET 0x551a20 (`or`) / CLEAR 0x5518f0 (`not`+`and`); 0x1000/0x2000 = ONE 0x551cf0 call whose
  [ebp+0x14] flag picks OR vs AND (`:70-74`).
- **0x400** `:79-83`: exactly one `push 0x400` in the family (0x4db0aa into the FUN_004dacc0 gate); no arm can
  ask 0x400 or 0x800.
- **ENTRY** `:87-96`: FUN_004dadd0 has two direct callers — 0x4dab96 in FUN_004dab90 (0 call sites; 1 .rdata pointer, VA 0x677ff8 by PE map)
  and 0x4dbc5a in FUN_004db480 (1 call site). Live path = FUN_004db480; FUN_004dab90 = indirect dispatch only.
- **OPEN**: guard noun ([ecx]->[+8]->+0xbc); 3 out-of-arm applies (0x4db101, 0x4db11b, 0x4db165) (`:64`).
- **PITFALLS**: (1) a backward def walk must clobber eax/ecx/edx ONLY — with callee-saved ebx/edi clobbered the
  four masks go opaque (MA1). (2) a 4-arg API's direction lives in a pushed flag, not the call site: two arms
  share ONE 0x551cf0 call for both directions.

## Session 343-chain4 — M391: `and 0xfaeef378` is 3 gated masks x 2 rows, not a blanket; the 0xc00 clears use the other API half

- **ACCEPT** `python3 -u scripts/m391_blanket_clear.py` -> **`PASS M391: 53/53`** `76148839fd85b66e`
  (`evidence/m391_blanket_clear.txt:139`, `cmp`-identical `evidence/m391_twice.txt`); harness
  **14/14** (`evidence/m391_mutate.txt:20`). Static, zero box.
- **M384 CORRECTED, not retracted**: "one arm ANDs 0xfaeef378" is **3 masks x 2 rows = 6 ANDs**
  (`:12-28`): 0x551a88/af `0xffee7faf`, 0x551b17/42 `0xfaeef378`, 0x551b98/bf `0xff7fffff`; each
  arm sits under a DIFFERENT mask-argument guard (`test bl,0x7` / `0x10` / `0x17`, `:29-40`). Only
  the WAR arm touches 0xc00; the treaty/truce arm PRESERVES it.
- **NOT EVERY 0xc00 CLEAR IS THERE** (`:41-50`): bit10 has **5** immediate-mask clearers in **2**
  functions -- 0x551b17 0x551b42 (FUN_00551a20) + 0x55538c `0xfffdf3ff`, 0x5553e7 0x5556e1
  `0xfffdfbff` (FUN_005551e0, M378's arm); bit11 has 3. All register RMWs off a `mov` load.
- **THE EXPLICIT CLEARS ARE THE OTHER HALF** (`:59-73`): both 0xc00-mask clears are
  `FUN_00551cf0(...,set=0)` -- 0x4db11b (0xc20), 0x519bb5 (0xc00) -- a `not`+`and reg,reg` with
  **zero immediates**. 0 of **65** resolved masks to FUN_00551a20 carry 0xc00, so all **24**
  WAR-arm callers drop the pair; the 5 setters use FUN_00551cf0 set=1.
- **SURVIVAL** (`:74-124`, masks read off the stream): all-arms net `0xfa6e7328`, TRUCE net
  `0xff6e7faf`; vectors (0x80000f18,0x10)->0x80000318, (,0x4)->0x80000f0c, (,0x11)->0x80000319.
- **PITFALLS**: the +0x20 sibling `0x94d468` has its own 2 ANDs in FUN_00551c40 (a field-blind scan
  reads them as pair clears); a whole-binary census over-counts (46 vs 6), scope to the body;
  `and r,imm` KEEPS every bit set in imm, so cleared = complement.
- **OPEN**: 0x4dad30 (FUN_004dacc0 clear leg) CAN carry 0x400 per M389 -> a 6th, dynamic bit10 clear;
  0x4db02d/0x4db08d unresolved; 0x800 reachable nowhere; 0x400/0x800 nouns stay INFERRED.

## Session 343-chain5 — M392: the UNINIT leg is LIVE — 1 of 65 callers passes the zero guard, id record-sourced

- **ACCEPT** `python3 -u scripts/m392_uninit_census.py` -> **`PASS M392: 10/10`** `3b27a4bd7c31181b`
  (`evidence/m392_caller_census.txt:146`), twice identical (`evidence/m392_twice.txt:3`); 22/22
  mutants (`evidence/m392_mutate.txt:26`); static, zero box.
- **POPULATION**: 65 direct calls (22 fns + unindexed wrapper 0x5844b6 = the 64/65 gap); no stored
  dword pointer to 0x52a720 -> no static indirect target (`:8`).
- **SLOT LAW**: stdcall `ret 0x1c` x6 = 7 dwords. msg = movsx WORD [ebp+8]; the guard M387 calls
  "arg7" is the SECOND push ([ebp+0x1c], 15 reads, 0 writes); the FIRST push ([ebp+0x20]) is 0x2101
  at all 65 sites; 65/65 decode as seven straight-line pushes (`:17`, `:86-99`).
- **CENSUS**: 64 push guard=1 (PRESERVE); exactly ONE — 0x52d873 in FUN_0052bce0 — pushes 0.
  49 msg literals; 0x16 exactly once, 0x58459d (wrapper FUN_00584580, live: 1 caller 0x5355eb), and
  that site pushes guard=1 (`:96-108`).
- **VERDICT**: no caller closes the leg. The zero-guard site's id is `mov ax,WORD PTR [ebx+0x10]`,
  ebx = [ebp+8] (single def 0x52bd33 over a CFG back-reach); the block is entered only on record word
  0x1101/0x4101 and nothing there tests +0x10 -> **the leg is LIVE**, and 0 legs are arithmetic-dead
  (`:110-136`).
- **REVIEW ROUND (Strata, PR 427)**: hardened 5 claims into gates (dead-leg count, wrapper liveness +
  caller, entry conditions + 18-instr block, movsx WORD, 15R/0W), added 7 mutants: 22/22 killed.
- **STAYED OPEN**: the writer of the record's +0x10 word (does a 0x1101/0x4101 record carry 0x16?);
  witness needs a box run.
- **PITFALLS**: (1) a linear back-scan for a register def leaks SEH epilogues (`pop ebx` @0x52c30e) —
  walk explicit edges. (2) a write to `ax` IS a write to eax. (3) `ret 0x1c` makes M387's "arg7" the
  6th stack dword — key on push position.
- **NEXT**: the record's +0x10 writer, then the 0x1101/0x4101 record class.

## Session 342-chain6b — M393: the second agenda pair (+0x588/+0x590) has NO producer; two of its three reads are dead under the measured invariant

- **ACCEPT** `python3 -u scripts/m393_pair2_writer.py` -> **`PASS M393: 31/31`** `72f86628daea0dd9`
  (`evidence/m393_pair2.txt:106`), x2 identical (`evidence/m393_twice.txt:106`); **19/19**
  (`evidence/m393_mutate.txt:22`); static, zero box.
- **GEOMETRY**: stride 0x59c read at TWO scorer sites (`0x522dd3..de`, `0x522e62..6d`, `:19-26`);
  anchors `0x927b14/18/1c/20`; slot0 `0x927590`; `0x2ce0` = 8*stride.
- **NO PRODUCER, four censuses**: disp32 incl. every RMW op (`:27-29`: 0 at 0x588/0x590, 2 in-block
  at `+0`); per-function offset-folded tracker, reset at 10,227 function starts (`:32-49`), whose 6
  CONTROL hits are the randomizer's own first-pair stores (`0x5a1180/83/85`, `0x5a11d1/d4`,
  `0x5a120a`) and whose pair hits are **0**; string ops `rep stos/movs` **0** (`:50`); the 12
  window candidates (`:51-65`) all in functions with 0 in-block references; pair pointer seeds **0**
  (`:68`). 64,779 stores classified.
- **IMAGE** (`:13-14`): block inside `.data`'s virtual extent, past its file-backed end (0x6a9000)
  -> loader-zero, no static init. **ONLY BYTE WRITER = TRANSPORT** (`:72-77`): `FUN_00596540`
  de-obfuscates `fread` (`0x596578`) into `[ebp+0x8]`; args (file, 1, 0x2ce0, 0x927590); 20
  writer-shape sites enumerated, 0 on the pair -> **producers 0**.
- **READS**: 8 refs, 4 per field, all mov/cmp, 0 stores (`:78-88`). Under `pair2==(0,0)` the picker's
  `candidate==pair2` skip needs a comparable choice 0 (`and ecx,3` zero-skips) and the scorer's match
  needs a NONZERO grid cell equal to `choice2==0` - both impossible (`:97-99`); the mirror branch
  `A.pair1==B.pair2` reduces to `A.pair1==(0,0)`, and slot 0's first pair IS unset, so it FIRES
  (`:100-104`) - the one live read. Reserved field: its unset 0 is a VALID category.
- **PITFALLS**: (1) a `NONSTORE` list that contains `add/or/and/inc/rep` hides RMW and string stores -
  classify by destination, reads only. (2) seed `mov reg,imm` ABSOLUTELY (what makes `[edi-8]`
  visible) but reset per function; exclude `ebp/esp` bases (8 `esp+1388` false positives).
  (3) `disp==0x588` cannot see `0x927b18` - key on the AGGREGATE address.
- **NEXT**: the masked-agenda reader set (which callers reach slot 0), or `+0x594`'s readers.


## Session 344 — B40: the expel host FUN_0053f9f0 — counter-gated `0x551d70(...,0x2)` + `0x551cf0(...,0x100000)`

- **MODE**: `track_mode.py` -> `MODE=BUILD next_rung=B40`. B40 was not in `BUILD_SPINE.md`; authored there FIRST.
- **ACCEPT**: `python3 -u -m sim.expelhost` -> `PASS B40: 9/9 gates` `0e18b5762f3e6980`
  (`evidence/b40_expelhost.txt:46`), x2 identical (`:45`); `scripts/b40_mutate.py` 12/12 = 11 killers +
  NO-OP MU10 (`evidence/b40_mutate.txt:13`), every gate G0-G8 reddened.
- **LAW** (`:12`, `:17`): FUN_0053f9f0 (242 insns) sweeps units (`0x933278`, stride `0x34`) and relocates
  arg2's units off arg1 land (`0x5ab240`+`0x5ab320` H): ring 8x4 (`0x6784a0`/`0x6784c4`, lim `0x20`)
  anchored on the SAVED origin, never breaking, then FALLING THROUGH to the base teleport
  (`0x4e3700` = nearest-base ORACLE by Manhattan; base `0x95da10`, scale 304) - one unit counts 2.
  Only count>0 calls `0x551d70(f=arg2,p=arg1,0x2,1)` (word B) then `0x551cf0(f=arg2,p=arg1,0x100000,1)`
  (word A; lease 0). NAMES transposed (f=[ebp+0xc]); all 13 calls direct, family reached EXACTLY twice.
- **FILTERS** (`:22`): owner +0xe, type byte 0xb, land>=0x60, tile owner +7, veto rec+8&3 -> rec+2&0xf,
  mask `0xfcffbdff` x2, scales 52/52 (type-word seeded)/304/144. **PARITY** `:39` (M375 line 66:
  0053fcc4 / 0053fc90); six rivals fail `:42`; digests twice `:45`.
- **REVIEW #429**: 3 P1 + 7 P2 triaged and fixed in commit 2 (MU11 G8, MU12 fall-through, family call
  census, counter pair law, chain seeds, tight pushes, nearest-base oracle, sha pins, rotate row
  coverage, docs wording); reply on the PR.
- **DOCS**: B31 -> `docs/named-archive-b40-b31-rows.md` sha1 `332942a7ea33acb393051761b97d742bc2849eee`
  (8/8 rows; `b40_named_rotate.py --verify` PASS); NAMED 248,618 B; live skill (newer superset) rsynced.
- **UNMODELED**: helper bodies as world oracles; BSS ring tables/flags; noun of mask `0xfcffbdff` and
  `+0x11`/`+0x27`; live caller. **NEXT**: `track_mode.py` (B41) / masked-agenda reader set (M393).



## Session 345 — OPERATING MODEL v2: the playable slice is the metric

- **WHY** (`evidence/opmodel_s345.txt`): 8 wks / 449 commits; milestones to M393/B40 (237 M<n> + 50
  B<n> subjects); C4/C5/C6/U1/U2/R2 todo (`:9-14`); `sim/play.py` absent, `sim.headless` = turn clock
  + idle energy (`:15-16`); scripts 147,313 lines vs sim 21,719 = 6.78x (`:6-8`). Rules:
  `docs/OPERATING-MODEL.md`.
- **CHANGES**: metric = SLICE SCORE (`sim.play` vs golden trace, computable from P5); pick =
  `SLICE_QUEUE.md` (P1..P6 capability slices + P0 DECISION head); `scripts/track_mode.py` rewritten —
  MODE=DECISION (pending decision) > BUILD (READY head) / ANALYSE (BLOCKED question) / ERROR
  (malformed queue) / empty; full-history rung scan; `scripts/test_track_mode.py` 7/7 (incl. shipped
  queue head); proof tiering A/B/C; `docs/ADOPT-VS-BUILD.md` (P0 spike; pre-scan
  `evidence/p0_prescan_s345.txt`: glsmac 55,366 loc C++, 123 .gls.js game/UI scripts incl.
  attack_unit/production/economy, research 0 by name, prebuilt binary missing 4 libs); parked:
  M364-M393 bit archaeology, netcode, UI polish.
- **TOOLING**: `scripts/ai_review.py` resolves the served model at run time ($AI_REVIEW_MODEL ->
  /v1/models loaded (dict or str status) -> constant; --model); docs/AI-REVIEW.md updated.
- **REVIEW #430**: 2 P1 + 8 P2 triaged+fixed (DECISION head + ERROR on malformed queue, slice-score
  wording P1-P4/P5, resolve_model contract, full-history rung scan, OSError catch, real-queue test
  case, evidence scripts + cites, concrete accepts). **NEXT**: P0 adopt-vs-build spike, then P1/B41.


## Session 346 — overnight round prep: NAMED rotation + slice queue extended to P11

- **rotated** B15/B16/B21/B23/B20/M276/M328 VERBATIM (byte-exact incl. trailing blank lines) ->
  `docs/named-archive-s346-rows.md` (`scripts/s346_named_rotate.py --verify` PASS: 7/7 sha1 printed,
  bidirectional path-token coverage, claims deleted 0); NAMED 248,618 -> 240,939 B (9.1 KB headroom
  for the 6-lane round).
- **queue**: added P7 (B47 terrain yields+terraforming), P8 (B48 save/load round-trip), P9 (B49 pop
  growth), P10 (B50 support+morale), P11 (B51 diplo action layer) so round 2 can run 6 lanes
  (P5/B45, P7-B51). Round 1 lanes: P0 (adopt-vs-build decision), P1/B41, P2/B42, P3/B43, P4/B44, P6/B46.
- **operating model v2 unchanged** (track_mode -> MODE=DECISION slice=P0 on main).

## Session 346-b41 — B41: new game from scratch in sim (pods -> scan/dispatch/ledger -> write -> re-parse -> play)

- **BUILD** `python3 -u -m sim.newgame` -> `PASS B41: 10/10 gates  digest 77d48caeb9fe3213` (`evidence/b41_newgame.txt:49`), two in-process builds identical, written-image sha `1be1d97caa11e29d`; `python3 -u scripts/b41_mutate.py` -> `RUN PASS 12 mutants, NO-OP MU10` (`evidence/b41_mutate.txt:13`).
- **what**: `sim/newgame.py` composes B14 scan -> B13 dispatch -> B10 ledger -> B8 writer (`bases_override`) -> B2 `save.parse` -> B6 `headless.simulate` 5 turns; 6 inputs sha256[:16]-pinned (m54b_clean.SAV, m289 log/census/trace, planet.MP, alpha.json).
- **numbers**: pod round-trip 7/7; scan 7/7 esi==0 site val>0 ([12,11,6,1,1,1,15]); ungated rival loses fac1(27,29); op stream 9/9 pre-counts match, peak 24 end 23 == census POST 23; 5 surviving / 2 LIFO-destroyed foundings; image grew exactly 5 x 304 B to 244,059 B, tail identical; re-parse 23/23 records; play year 2150->2155, 7 factions x 5 rounds.
- **UNMODELED**: procedural planet generation + pod placement (`FUN_0059ce10`); pods are scenario markers, not in the unit array; 30-turn clock to POST year 2180 belongs to B21; base unit/queue interiors pass through.
- **DOCS**: NAMED ## B41 block at top; BUILD_SPINE B41 section; NEXT_PROMPT result line; SLICE_QUEUE P1 -> DONE; live skill rsynced (newer superset: slice-queue-rounds ref + slice-lane-kickoff template).
- **REVIEW #432**: 10 findings triaged — fixed G2 events/golden tie + narrowed cnt claim, G4 ungated target-coordinate check (+MU12), G7 owner-qualified absent check, G8 history rounds/distinct factions, real second digest printed, build() do_print removed; dismissed P2s (NAMED shorthand = repo convention; golden parity constants = oracle values; LIFO identity structural).
- **NEXT**: P8/B48 save/load round-trip.

## Session 346-b46 — B46: UI skeleton headless render (Tier B, 8/8)

- **ACCEPT**: `python3 -u -m sim.ui --shot` -> `PASS B46: 8/8 gates  digest 2aadba087d2ed01d`
  (`evidence/b46_ui.txt:32`), writes `evidence/b46_ui.png` (1280x768 RGB, 104,671 colors,
  sha256 `11154e5e39255bfc5201a5219a64e812...` deterministic, `:31`). Discriminating gate:
  SCENARIO->MAPMENU rival fails (`scripts/b46_mutate.py` 2/2 incl. NO-OP `:2`, MU1 `:3`,
  `evidence/b46_mutate.txt:5`).
- **GATES**: 1,357 panes (`:9`); TOPMENU 7 items (`:10`); 10 setup captions (`:11-20`); PCX
  1024x768 (`:21-22`); CVR Ni.cvr v10.1 5/5 objs 12 frames 22,550 vox 149 colors (`:25`);
  routes all exist (`:26-29`).
- **CORRECTION**: `programs/turn.flc` (4,473 B) has **20** frames @128 with sizes
  1081 + 5x196 + [132,120] + 4x196 + [120,132] + 5x196 + 16 = 4,345 -> EOF (`:23-24`).
  The skill's "1081+18x196+16=4473" was arithmetically false (4,625); fixed in
  `skill/references/ui-assets.md`. Frame 0 sha16 `ddf0b9bc6b8b7dc1`.
- **UNMODELED**: pane->pane edges (chain order inferred), widget geometry beyond `xs`, TTF
  text (PIL default font), FLIC chunk types beyond turn.flc frame 0, CVR voxel blit, `#wave`,
  `$NAME` substitutions. No box/proc/gdb.
- **NEXT**: P7/B47 terrain yields + terraforming.

## Session 346-p0 — P0 DECISION: adopt-vs-build verdict = BUILD on sim

- **spike** (`evidence/p0_adopt_vs_build.txt`): `apt-get install -y libsdl2-image-2.0-0 libglew2.2
  libossp-uuid16 libyaml-cpp0.8` -> `ldd ... | grep -c "not found"` 4 (`evidence/p0_prescan_s345.txt:12`)
  to 0 (`:67-77`, `:95-103`); prebuilt `GLSMAC v0.3-75cb87e` (`:142-144`) runs under
  `LIBGL_ALWAYS_SOFTWARE=1 xvfb-run` (`--help` `:103-140`), no fresh build needed.
- **data load FAILS**: `--smacpath /home/paul/reverse/smac/programs --quickstart` ran 40 s (exit 124,
  only accounts.yml, `:146-150`); Xvfb screenshot OCR "Unable to find SMAC installation. Enter SMAC
  path:" (`:151-154`). Detection (`:166-170`) needs terranx.exe+fonts+wav and ResolveBuiltins needs
  all 80 builtins; programs/ 56/80 (`:155-165`): no terranx.exe, 0 wav, no arialb/i/r.ttf, 11 SMAX pcx.
- **scripts** (`:171-191`): 952 lines game+rules (`:177`); research 0 matches in scripts (`:178-179`)
  and src/ (`:188-189`); no AI identifier (`:190-191`); no save module/.SAV (`:186`); combat
  placeholder (`:183-184`); rules.gls.js 4-line stub, alpha.txt never read (`:180`).
- **verdict**: `docs/ADOPT-VS-BUILD.md` -> BUILD on sim (data coupling blocks a solo game, 3/6
  capabilities missing/placeholder); P0 DONE in SLICE_QUEUE.md. REVIEW #435 fixed: NAMED rows OPEN
  (DECISION, no gate), cites split, src/ research+AI greps added, skill refs shipped.

## Session 346-b43 — B43: BLOCKED on the attack-resolution law (order half proved)

- **PICK**: lane B43, slice P3 (`SLICE_QUEUE.md` P3 READY on origin/main); rung B43 authored in `BUILD_SPINE.md` first. No box/proc/gdb.
- **BLOCKED**: P3's accept needs recorded fight outcomes; none exists: G2 reads `scripts/smac_play.py` 3066 lines, 0 `attack` occurrences, 51 ORDER_*/FOUND_* string labels with no attack/combat/fight label; 0/392 `evidence/*.jsonl` carry a quoted hp/damage/morale/fight key; `docs/pick-archive.md:1288` "Generate a combat/tech/victory pick before taking one: no footing exists" (`evidence/b43_blocked.txt:12-13`). Needed: an attack order in `smac_play.py`, then preflight + `smac_play.py --turns 3 --orders-per-turn 1 --tag b43fight`.
- **PROVED**: `python3 -u scripts/b43_probe.py` -> `PASS B43-PROBE: 3/3 gates  digest 38b534c38cbadbc0` (`evidence/b43_blocked.txt:16`; digest over the rendered gate lines, artifacts read twice, identical). G0: 6 `evidence/trace_m102hit*` runs record key `l` -> order 0->1 `sentry`, `verified true` (units 2/6/10/13/5/18), matching `#ORDERS[1]` Sentry/Board Transport key L (`:3-9`). G1: alpha `#ORDERS` 9, `#MORALE` 7, `#WEAPONS` 21, RULES `Combat ...` rows are exactly 21..41 (`:10-11`). `python3 -u scripts/b43_mutate.py` -> `RUN PASS 11 mutants, NO-OP MU4` (`evidence/b43_mutate.txt:12`), one killer per measured literal.
- **UNMODELED**: attack resolution (hit chance/damage/morale loss); `0x4cffa0`/`0x4cdc70` target-dispatch reading is INFERRED (NAMED names), not gated.
- **REVIEW #434**: 10 findings triaged — digest re-derived from rendered gate output, artifacts read twice; G2 now parses ORDER_* tables (AST) + regex fight keys; per-literal mutants MU5-MU11 added; shard_012 claim narrowed to name presence; `:16` is the PASS line (it contains the digest).
- **NEXT**: P3 BLOCKED on the recorded question; next lane fire picks P10/B50.

## Session 346-b42 — B42: research slice (chooser eligibility, depth/rescale, ledger, M90 parity)

- **MODE**: P2/B42 READY on origin/main; branch `milestone/b42`.
- **ACCEPT**: `python3 -u -m sim.research` -> `PASS B42: 7/7 gates` `d53e4aa1f5cb07a0`
  (`evidence/b42_research.txt:10`), x2 identical (`:8-9`); `scripts/b42_mutate.py` 11/11 = 10 killers +
  NO-OP MU8, every gate G0-G6 reddened (`evidence/b42_mutate.txt:12`).
- **LAWS** (`sim/research.py`): live tech index = alpha TECHNOLOGY index - 1 (6/6 anchors
  `evidence/b42_research.txt:2`); known/eligibility FUN_005a6cd0 + chooser FUN_005aa030
  (`ghidra_out/shard_015.c:20154-20171`, `:22025-22082`): p1 structural+known bit, known(p2), fac>0,
  both prereqs > -2 (`:3`); depth FUN_005a6d40 + 0x200 rescale `(score<<8)//max(depth p1,p2)` (`:4`);
  strict-max first-index ties, fac 0 -> -1, human+labs continuation -> current project, human
  faction refused without a callback (FUN_00625af1 UNMODELED); ledger completion round
  `start + (need-1)//income` == iterative oracle over 360 combos (`:6`).
- **PARITY** (`evidence/b42_research.txt:7`): M90 traces `evidence/m90tech1.gdblog` +
  `m90tech2.gdblog`: 6 picks match 7-way idx/fac/round agreement (TECH/CHR/ST/RB/A030/ENT);
  4 CONS->pick same-round pairs; picks on rounds {74,77,79} only (CTRL-only 75/76/78 have none);
  fac5 slot 0x957ba8 stable across recordings; names {AGrav,DigSent,Integ,Surface}.
- **UNMODELED**: FUN_005a90a0 scoring (recorded index taken as observation); human leg
  FUN_00625af1; which of the 4 rate ints is the RDT cost; bVar14; 0x200 continuation datum
  0x98adee; the 89th engine slot 0x58 (alpha supplies 88 live rows, so it is out of the modeled
  candidate set); M90 Alloys prereq corroboration (+0=30/+4=7) does not match alpha Subat(11)/
  IndAuto(45) under alpha-1 — flagged OPEN, unused by gates.
- **DOCS**: NAMED ## B42 at rest after B41/B46/B43; NEXT_PROMPT appended one result line;
  SLICE_QUEUE P2 -> DONE (P3 stays BLOCKED from origin); BUILD_SPINE B42 section (authored first) +
  slot-0x58 note. **REVIEW #436**: 6 findings triaged and fixed in commit 2 (human leg refused +
  MU10, rescale floor shape + MU11, pick-round message, empty-mask leaf law, ledger timing
  declared). **NEXT**: `track_mode.py` -> P9/B49 on the next lane tick.
## Session 346-b44 — B44: the AI turn loop (50 turns, no player input)

- **MODE**: `git show origin/main:SLICE_QUEUE.md` -> P4/B44 READY; branch `milestone/b44`; spine §B44 authored first.
- **ACCEPT**: `python3 -u -m sim.ai` -> `PASS B44: 9/9 gates  digest 4c5edb1a92011258`
  (`evidence/b44_ai.txt:44`), digest twice (`:42`); `python3 -u scripts/b44_mutate.py` 10/10 = 9 killers +
  NO-OP MU10 (`evidence/b44_mutate.txt:11`), every gate G0-G8 reddened (G3 by MU1/MU6).
- **RUN** (`evidence/b44_ai.txt:14-22`): 50 turns 2150->2200 from m54b_clean; human slot 3 = 0
  actions; counts (found/walk/continue/queue/complete/discover): fac1 0/0/0/9/7/1, fac2
  0/0/0/10/6/1, fac4 0/0/0/17/14/1, fac5 0/0/190/13/10/1, fac6 6/10/6/25/15/1, fac7 0/0/0/1/0/1;
  75 queue inserts, 52 completions, 6 discoveries.
- **LAWS**: expansion = B14 scan_esi + dispatch_leg + walk_target (2-tile fixture) + B13 dispatch +
  B10 ledger + B35 founder sig {1,3,6,7,26}; build = B11 Queue + B12 production.visit with price
  parsed from the m56 trace (head 2 = 9, `evidence/b44_ai.txt:29`) and alpha #UNITS cost for head 0
  (8); research = M99 raw=SUM base+0x104 -> block +0x3c8 vs +0x3d0 (M98), tech +0x1ac; economy = B4
  gross SUM base+0xfc - B29 upkeep.
- **PARITY**: m30 67/67 (`:11`); m289 golden 7/7 self-argmax, pre-op counts [18,19,20,20,21,22,23],
  ledger 18->23 (`:27`); m56 r0 arrival (29,42,2,3,0) only, no-income rival 0, 52 completions with
  the 52-B record fields (`:31`).
- **UNMODELED**: pod movement costs/MP (declared 2-tile step; "continue" keeps the issued order),
  pod identity via the save's 512x52 design table (slot 0 Colony Pod), threshold memo recompute
  aab70 (invalidate -1 only), new base gross/queue = 0, AI choice policy (pop1 -> item 0, else 2).
- **NEXT**: P5/B45 (`sim.play --new --turns 50 --seed S`, SLICE SCORE) or P6/B46.
## Session 346-b48 — B48: save/load round-trip (headless state -> savewriter -> sim.save -> run continues identically)

- **ACCEPT** `python3 -u -m sim.roundtrip` -> `PASS B48: 10/10 gates  digest 71c8184032c26df1` (`evidence/b48_roundtrip.txt:25`), image sha `16bf60882f62970c` x2; `python3 -u scripts/b48_mutate.py` -> `RUN PASS 11 mutants, NO-OP MU11` (`evidence/b48_mutate.txt:12`).
- **WHAT** direct 8-turn `sim.headless.simulate` on m54b_clean.SAV (year 2150->2158, 7 factions x 8 rounds) vs split: 3 turns -> boundary (year 2153, cur 3, tf 0, energy {1:6,2:15,3:3,4:27,5:12,6:9,7:0}, `evidence/b48_roundtrip.txt:7`) -> `savewriter.build_image(sv, year=, cur=, tf=)` -> 242,539 B, only offset 84 differs (year low byte 0x66->0x69), tail after bases identical (`:8`) -> `sim.save.parse` (18 bases / 67 units equal, `:9`) -> 5 turns with `energy0=` -> history == direct[3:] canonical sha `2875e15651d0ada3` both sides, final == direct, year 2158 (`:11,:19`).
- **RIVALS** no energy carry -> 30 (round,faction) economy rows differ (`:20`); 5 turns from the original save ends 2155 != 2158 (`:21`); second write/reload edge at round 5: image2 == build_image from original, continuation == direct[5:] (`:22`).
- **CHANGE** `sim/headless.py simulate(..., energy0=None)` (default all-zero; `python3 -u -m sim.newgame` still `PASS B41: 10/10 gates  digest 77d48caeb9fe3213`).
- **UNMODELED** energy ledger side channel (save faction-energy field unpinned, B6 ASSUMED); cur/tf only at boundary state; only savewriter-modeled fields; no mid-round save.
- **REVIEW #438** 10 findings triaged — fixed: G9 over image bytes + canonical continuation state (MU10 now perturbs returned state), shell-twice evidence file, G3 literal offset 84/0x66->0x69 + G4 literal cur 3/tf 0, full unit+base record byte compare, G6 energy-only delta, G1/G5 validator names, NAMED killer attribution; dismissed: whitespace-anchor harness convention (repo-wide, `--selftest`). Merge with origin/main kept B42-B44 blocks first; NAMED rotated M327 verbatim (`scripts/b48_named_rotate.py`, 3,425->1,696 B, NAMED 249,072 B, `--verify` PASS).
- **NEXT** P7/B47.

## Session 346-b43 — B50: unit support + morale (alpha #SOCSUPPORT/#SOCMORALE/#MORALE, 7/7)

- **PICK**: lane B43, slice P10 (`SLICE_QUEUE.md` P10 READY on origin/main; P3 BLOCKED). Rung B50 authored in `BUILD_SPINE.md` first. No box/proc/gdb.
- **ACCEPT**: `python3 -u -m sim.support` -> `PASS B50: 7/7 gates  digest a030db9cfbe73b9b` (`evidence/b50_support.txt:10`), two runs identical (`:8-9`); `python3 -u scripts/b50_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU8` (`evidence/b50_mutate.txt:9`), 7 killers cover G0-G6.
- **LAWS**: `#SOCSUPPORT` 8 rows -4..3 parsed from text: free/cost 0/2,0/1,1/1,1/1,2/1,3/1,4/1, rating 3 4-or-base-pop (`:2`); `#RULES` has exactly one support row, row 10 specialists -> per-unit law is NOT in `#RULES` (`:2`); `#SOCMORALE` 9 rows -4..4 mods -3..+3 def +2/+3 at 2/3 and `#MORALE` 7 levels (`:3`); `#UNITS` 14 rows, type id = 0-based row, recorded `q50=2` at `evidence/m52b_watch.log:388` = Scout Patrol (measured line numbers, `:4`); charge sweep + rating3 base-size + home split + morale clamp (`:5`).
- **PARITY (model vs recorded)**: m44d 12 idle rounds our faction 0 bases: model charge 0, recorded energy 15 (`:6`); m45f 10 rounds 1 base pop4 recorded nmine 1->6: model charge sum 17 minerals (garrison=recorded nmine, all at the single base ASSUMED), recorded energy flat 19 (`:6`); m46e 2 rounds recorded energy 19,19, model 19 + energy_delta 0 == recorded 19, model support 4 minerals/round (`:7`). Support is a MINERALS charge from the home base, not energy; the mineral attribution is model-only (no recorded mineral delta isolates it).
- **ROTATION**: NAMED headroom was 2,218 B (<3 KB); rotated settled ## B43 verbatim to `docs/named-archive-s346-rows.md` via `scripts/b50_named_rotate.py` (sha1 661c41e2..., 945 B; `--verify` PASS, 0 lost/invented tokens, 4/4 rows preserved incl. full conf cells).
- **UNMODELED**: disband path (m56/m78 qualitative, no pinned cadence); garrison = recorded nmine assumed all homed at the single base; mineral charge model-only; per-faction SE rating not decoded from save; promotions; defense-bonus arithmetic; government/trait modifiers; energy-ledger integration.
- **NEXT**: P10 DONE; next lane fire picks the next READY slice from SLICE_QUEUE.

## Session 346-b42b — B49: population growth (nutrient box, threshold, caps, +7 countdown)

- **MODE**: `git show origin/main:SLICE_QUEUE.md` -> P2/B42 DONE, P9/B49 READY; branch `milestone/b49` from `origin/main` (`b4725f2`); spine §B49 authored first.
- **ACCEPT**: `python3 -u -m sim.growth` -> `PASS B49: 7/7 gates  digest edd7dba239cd5db7` (`evidence/b49_growth.txt:11`), RERUN DIGEST same=True (`:8-9`, in-process twice); `python3 -u scripts/b49_mutate.py` -> `RUN PASS 10 mutants, NO-OP MU8` (`evidence/b49_mutate.txt:11`), every gate G0-G6 reddened (G1 MU2/MU10, G2 MU3, G3 MU4, G4 MU5, G5 MU5/MU6, G6 MU3/MU7/MU9).
- **LAWS** (`sim/growth.py`): alpha RULES 1/5/12/13 = 2/10/7/14 (`evidence/b49_growth.txt:1`); factor = FUN_004e40a0 (human 10, AI 9 modeled, score clamp -2..5, (rate*(10-score)+9)//10), T = factor*(pop+1) and trunc(T/2)==40 at pop 7 factor 10 == recorded W3C_E410D new=40 (`:2`, `evidence/m52a_watch.log:329`); box (+0x3c) += cc (+0xcc) live 40->37->34->31 cc -3 (`:3`, `evidence/m51f_watch.log:238,509,777`); box>=T -> pop+1, box:=0 then += cc_new (`:4`); at cap box := trunc(T/2)+cc; allowed = (pop<7 or 24 in fac) and (pop<14 or 25 in fac) (`:7`). Byte +7 is NOT the box: capture sets 0x32 (50) if prev owner (+5) != new (+4) (0x4f3a89, `evidence/b49_disasm.txt:12`); 0x4f5a70 tail ticks -1 (-2 when prev==owner) and sets prev:=owner at 0 (`:5`,`:6`).
- **PARITY**: autosave chain 5->4->3->2->1 (mtime order, 2208..2212): 116 same-owner pairs, 6 growths predicted with factor 9 (box>=9*(pop+1)) and box_new==cc_new, 0 false/missed; countdown series U.N. Court 16..12, Morgan Processing 39..35, Virgin Soil 3,2,1,0; m54b_clean(2150)->m112auto1(2160) Gaia 11->1, U.N. HQ 48->38; g7>0 => prev!=owner on 19 bases across 7 saves (`:4`,`:5`).
- **UNMODELED**: AI rate table 0x68cbb8[0x985aec] (modeled 9); pop-boom leg (Morgan Industries 4->6 recorded pair); `[0x927a80+owner*0x59c]` and owner(base[0x985b9c])==owner terms (0); starvation 0x59a3e0 gate (Fallow Time box -1 at 2212 is the negative-box witness); CHANGECONQUEST 0x14 set; cc tile-yield recompute (P7); the 2209->2210 autosave box residues (8 bases fell while mineral storage changed - reported, not gated).
- **REVIEW #441** 10 findings triaged — fixed: G5 parses the tick's branch targets from the disasm excerpt (je/jne 4f5f20/34/3b/4c), G1 exercises the difficulty branches (1->9, 0->8, scale 5/12) + MU10, G6 gates the cap branch (recorded pop-7 store -> 37 == 40 + cc -3) + MU9, G2 prints the 40 endpoint, G3 prints the six growth rows and scopes 0 false/missed to 114 modeled pairs, MU2 text 13 not 12.1, spine 96/110 -> 92/104; dismissed: fac17 IS growth_se (m51a_drive.py:323 prints the 0x94d694+0x20bc*owner SE growth rating as the 6th vararg); G4 recorded series are prev!=owner only (stated; double-decrement asserted in G5).
- **DOCS**: NAMED ## B49 at top (M354 rotated VERBATIM to `docs/named-archive-b49-m354-rows.md`, sha1 dcbce44780d4873fa163d0d91eda60320507d97d, `scripts/b49_named_rotate.py --verify` PASS: NAMED 249,115 -> 248,157 B before the block); NEXT_PROMPT appended one line; SLICE_QUEUE P9 -> DONE; BUILD_SPINE B49 section appended. **NEXT**: track_mode.py -> next READY slice per queue.
## Session 346-b47 — B47: terrain yields + terraforming ladder (Tier A, 9/9; review fixes)

- **ACCEPT** `python3 -u -m sim.terrain` -> `PASS B47: 9/9 gates  digest 35b4451418c28f5f` (`evidence/b47_terrain.txt:39`); mutants `python3 -u scripts/b47_mutate.py` -> `RUN PASS 20 mutants, NO-OP MU10 MU11  digest a8e5d540f0e0fb6f` (`evidence/b47_mutate.txt:25`). Table `python3 scripts/b47_table_extract.py` -> 20/20 `digest fc735089e18568cd` (`evidence/b47_table.txt:22`).
- **MODEL** `sim/terrain.py`: alpha `#TERRAIN` work vector (`evidence/b47_terrain.txt:10`) + `#RESOURCEINFO` (`:11`); template terran.exe .data VA 0x6938e0 (`shard_014.c:21588`); threshold 2x work + FUN_004cce50 (`shard_012.c:690-857`): all-20 plain (`:17`), solar 8/12/16 (`:18`), road 4/magtube 8 (`:19`), road forest/fungus 6 (`:20`); yields FUN_004e6960/6d40/7070 (`shard_012.c:15298-15835`) (`:28-33`); increments (`:34-37`): bonus special k adds 2 to resource k only (full delta matrix), farm +1, improved sea (2,1,3), adv-eco +1 mineral, recycling bits 3/0x1a (1,1,1).
- **PARITY** G4 pins 17 CHECK pairs (set digest e01537ba6924ba27, per-file counts over 10 files, 10 cited landmark lines) (`:21-23`); G5 parses TERRAFEXEC->CHECK->NOTYET/COMPLETE chains and replays: raise 5->6 10 events 4..24 (`:24`), raise 4->5 m37c2 (`:25`), road 2/C 0x108002->0x108006 (`:26`), magtube 2,4,6,C -> 0x10800e (`:27`); class5=1 inferred uniquely from recorded thresholds 4/8. G2 reads recorded STORE/ORDER bytes m39a:74 0x9, m41a:74 0xa, m38a:75 0x14, m37b:391 0xe (`:16`).
- **RETRACTION** "CLR disjoint" is FALSE: template rows 2,3,4,12,13,14 clear their own SET bit (clear-then-set); G1 pins self-overlap rows [2,3,4,12,13,14], 20-row oracle digest, and named bits independently (`:12-14`). 20 mutants incl. oracle-digest/overlap/named-bit/recorded-byte/recorded-chain perturbations, NO-OP MU10+MU11.
- **UNMODELED**: fungus faction yields, base/faction modifiers beyond recycling bits, mirror neighbour count, cap-tech identities, DAT_0092a2a0=0/DAT_0092a29c=2, random class5 bump on raise, chain work multipliers, AI +3, issue cost. No box/proc/gdb.
- **NEXT**: P8/B48 save/load round-trip.

## Session 346-b45 — B45: `sim.play` golden-trace parity and the SLICE SCORE

- **MODE**: P4/B44 DONE, P5/B45 READY on origin/main; branch `milestone/b45`; spine §B45 authored first.
- **ACCEPT**: `python3 -u -m sim.play --new --turns 50 --seed 137844099` -> `PASS B45: 9/9 gates  digest 00a3170639ff7812` (`evidence/b45_play.txt:44`), digest twice (`:41`), shell twice identical sha256; `scripts/b45_mutate.py` -> `RUN PASS 13 mutants, NO-OP MU11` (`evidence/b45_mutate.txt:14`), every gate G0-G8 reddened.
- **SLICE SCORE** (now computable): golden = `evidence/trace_m289_20261110_071759.jsonl` (30 turns 2150->2180, seed 137844099); compared fields = state_after year/n_bases/bases_ours/units_ours. `--new` (B41 state: 23 bases at 2150) -> **0**: turn 1 n_bases 23 vs golden 18 (B41 applies the founder ledger up front, the recording spreads it over 30 turns) (`:16`). `--sav m54b_clean.SAV` (B44 loop) -> **3**: turns 1-3 equal on all four fields; turn 4 n_bases 20 vs 18 (the loop founds 2 bases at 0-based turn 3; the recording's first founding is after turn 6) (`:19`).
- **RIVALS** (`:38`): idle-only `sim.headless` 6; fields minus n_bases -> 17 (units_ours, turn 18); year+bases_ours only -> 30; the B44 loop's 3 is below idle's 6 — expansion timing is the divergence owner.
- **EVENT LOG** (`:36`): 149 events, accounting exact (founds==bases delta, completes-founds==units delta, discovers==techs); recorded founding stream matched prefix 0/7 (first recorded (6,20,48,18) vs sim (6,24,56,18)).
- **CHANGES**: `sim/play.py` new; `sim/ai.py` gains `simulate(..., snapshots=None)` + `snapshot()` (B44 output byte-identical, digest 4c5edb1a92011258); `scripts/b45_mutate.py`; `scripts/b45_named_rotate2/3/4.py` rotated NAMED M373 (2,043 B), M376 (2,051 B), M285 (1,740 B) -> `docs/named-archive-b45-m3*-rows.md` (`--verify` PASS each; M354 is archived on main by B49); final NAMED 249,064 B after the B50/B47/B49 merges.
- **UNMODELED**: golden carries no per-turn per-faction energy/techs/queue (trace writes them, not scored); founding-stream turn timing absent from the gdb log (whole-run stream); seed has no modeled effect; no original recording from the B41 post-founding state.
- **REVIEW #442** (2 P1 + 3 P2, all fixed in commit 2): P1 seed — G2 now gates trace header seed == requested == golden seed 137844099 and G7 gates seed+1 leaves every observable identical (MU12); P1 alignment — `score()` compares the snapshot's own `turn` stamp first (a dropped first snapshot returns 0 with field `turn`, never a silent re-alignment) and G5 self-tests it (MU13). P2: G5 now computes the claimed `uo@17 ignoring units_ours -> 30` + `nb@10 ignoring n_bases -> 30`; G7 wording marks year+bo=30 inflated/non-discriminating; G6 counts the prefix over all 7 recorded ops (not zip-short) and names tuples (faction,x,y,count_before); b45_named_rotate2.py guard checks the m373 stub token + docstring numbers fixed. Suite now 13 mutants (`evidence/b45_mutate.txt:14`), digest unchanged 00a3170639ff7812.
- **NEXT**: P7/B47 per queue head (P3 stays BLOCKED).

## Session 346-b44 — B51: diplomacy action layer (stateful pair model wiring B36-B40)

- **MODE**: P4/P5 DONE, P11 READY on origin/main (lane B44 took P11 per lane-b44.md; P3 owned by another lane). Spine §B51 authored first; branch `milestone/b51` from origin/main 5077cd4. No box/proc/gdb.
- **ACCEPT**: `python3 -u -m sim.diplo` -> `PASS B51: 7/7 gates  digest 5ead80dcdc5f76f7` (`evidence/b51_diplo.txt:19`); `python3 -u scripts/b51_mutate.py` -> `RUN PASS 12 mutants, NO-OP MU12` (`evidence/b51_mutate.txt:13`).
- **MODEL** `sim/diplo.py`: `Diplomacy` holds A[f][p]=0x94d448, B[f][p]=0x94d468, cell[f][p]=0x94d4c8 and delegates to `sim.relations.Relations.set` (status/act), `sim.relapi` api_551c40/551cf0/551d70 + peace guard, `sim.treaty.Lifecycle` per pair in `tick()`, `sim.expelhost.expel_host` over the shared matrices. Actions contact 0x8/truce 0x4/treaty 0x2/pact 0x1/vendetta 0x10.
- **PARITY**: G1 replays the recorded 16-event B36 transcript (`evidence/b36_relations.txt:42-57`) on A checking pre-state/order/symmetric; G2 parses B39 vector values at run time from `evidence/b39_relapi.txt:34,42`; G3 replays the B37 trace (`evidence/b37_treaty.txt:42-48`) digest a068538690fbe406 expiry [79]; G4 reproduces all 11 B40 scenarios (`evidence/b40_expelhost.txt:24-34`); G5 integrated ladder->lease arm 50->10 ticks->host->expel->expire + second pair; G6 anchors digest a166da49b8da057e twice. Detail lines are in the evidence file.
- **ROTATION**: NAMED headroom 936 B (<3 KB) -> rotated M278/M279/M280 VERBATIM to `docs/named-archive-b51-m278-m280-rows.md` via `scripts/b51_named_rotate.py --verify` PASS (NAMED 249,064 -> 245,904 B before the B51 block; final 247,175 B).
- **UNMODELED**: live action callers/policy, B bit nouns, upkeep cadence (one tick=one pass), expel helper oracles/caller, save/UI/AI use of B.
- **NEXT**: P11 DONE; next lane fire picks the next READY slice (P3 stays BLOCKED).


## Session 347 — s346 round complete; round-2 prep (queue P12-P16)

- s346 outcome: 11 merged PRs — P0 DECISION (BUILD on sim), B41 newgame, B42 research, B43 order bytes
  + combat inputs (P3 BLOCKED: attack-resolution law), B44 AI loop, B45 sim.play score, B46 UI skeleton,
  B47 terrain, B48 roundtrip, B49 growth, B50 support/morale, B51 diplo layer. Queue: all DONE except
  P3 BLOCKED. `track_mode.py` -> MODE=ANALYSE slice=P3 question="attack-resolution law".
- round-2 prep: SLICE_QUEUE P3 rung -> B52; added P12/B53 (integrated pipeline + observables),
  P13/B54 (orders), P14/B55 (UI pane-flow), P15/B56 (SE in turn loop), P16/B57 (AI diplomacy);
  NEXT_PROMPT round bullet updated.

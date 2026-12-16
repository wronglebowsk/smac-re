# Session notes archive — sessions 336-337

Rotated out of `SESSION_NOTES.md` by `scripts/session_rotate.py` to keep the hot
file readable in one context window. Same evidence file paths apply.

Older sessions: `docs/sessions/sessions-334-335.md` — the hot file cites only THIS archive, so
the chain onward lives here; without this line the older archives are orphans (s292).

## Session 336-chain1 (2026-11-24) — M368: 0x2 = TREATY, 0x4 = TRUCE (V); truce < treaty < pact; the classifier is ordered EQUALITY

- **ACCEPT** `python3 -u scripts/m368_peace_ladder.py` -> **`PASS M368: 34/34`** `6f4b692777cc3549`
  (`evidence/m368_peace_ladder.txt:94`) x2; `scripts/m368_mutate.py` ->
  **`RUN PASS 32 mutants, NO-OP []`**, 34/34 gates covered (`evidence/m368_mutate.txt:36`).
- **THE DISCRIMINATING AXIS (behaviour, not labels)**: FUN_005537d0 pushes a bare mask to the writer
  FUN_00551a20 and the POSTER call 0x483470 immediately before it carries the key — 0x553c41/0x4 posts
  0x691144 `ENEMYTRUCE` (`:37`), 0x553f10/0x2 posts 0x691150 `ENEMYTREATY` (`:40`), 0x554165/0x1 has
  no poster (`:43`). A swapped reading needs the keys swapped.
- **LABELS** (`:65-72`): labels.txt element 643/644/645 = Truce/Treaty/Pact, consecutive after
  `Clock`. Bit value runs AGAINST friendship, so behaviour had to pin it.
- **ALGEBRA** (`:47-60`): `test bl,0x1 -> or ebx,0x2` (0x551abc) is the only pact->treaty upgrade in
  781,429 insns (reverse: 0). Both `and` masks are DECODED from bytes: peace `0xffee7faf` (@0x551a88)
  clears exactly {0x10,0x40,0x8000,0x10000,0x100000}, sparing every peace bit; war `0xfaeef378`
  (@0x551b17, under `test bl,0x10`) clears {1,2,4,...}.
- **CLASSIFIER QUALIFIED** (`:74-84`): 0x507975..0x50798f tests 0x1,0x2,0x4; je chains test->test->exit,
  jne 0x5079a1 = match, jmp 0x50799a = the mismatch store; 0 numeric opcodes -> EQUALITY, not the
  numeric rank M366's phrasing suggested. The WORD is retracted, the precedence is not.
- **CENSUS** (`:24-29`): 169 writer call sites; bare peace masks reaching one are exactly {1,2,4} —
  8 sites over exactly 4 hosts (listed in NAMED).
- **REVIEW #399 (3 P1 + 7 P2, all fixed; NAMED 248,819 -> 244,904 by rotation)**: masks now decoded
  from bytes, G1d pins 8/4, G2 ties the key to the POSTER call, PE section table replaces
  `vma-0x400000`, G5c/G6d/G6e added.
- **OPEN**: what FUN_0053f9f0 @0x53fcb3 (mask 0x2) and FUN_00523b20 @0x523f4c (0x1) transact.

## Session 336-chain2 — M369: relations bit 0x8 = COMMLINK (M364's AT WAR RETRACTED)

Static, zero box. ACCEPT `python3 -u scripts/m369_commlink.py` -> **`PASS M369: 23/23 gates digest 475fdceda961ef2d`** (`evidence/m369_commlink.txt:141`), re-run byte-identical; `scripts/m369_mutate.py` -> **39/39 killed** + 1 NO-OP (`evidence/m369_mutate.txt:47`).

- Builder FUN_004db480: 13 (id, offset) rows; row 1 = id 0x8 -> `DAT_00997b20+0xdac` -> element 875 -> labels.txt line **886 "Commlink"** (line = 11+elem; line 10 is the count 1089 — M367's line numbers are 1 low, its texts right).
- Vendetta block (FUN_00442320, 0x442cd3..0x442e42) READS mask 8 both directions — fac operands 0xa24 / 0xa28 — and every `jne` goes FORWARD to 0x442d7d (build the row); the both-zero fall-through (0x442d78) jumps to 0x442cf5 (next candidate); **0 parsed stores** into 0x94d448/0x94d468. Case 7 (0x442c01/0x442c1f) runs the same guard for a NON-war option.
- FUN_00551a20: `or ebx,0x80000108` (0x551b11) is gated by `test bl,0x10` (0x551abf). **M364 ev `:184` mislabels it `test 0x7`** — the 0x7 peace branch clears exactly 0x10|0x40|0x8000|0x10000|0x100000. All five branch tests enumerated, every `and` mask keeps bit 8, the 0x1f test is after the last store: mask 8 = 2 symmetric ORs (0x551be6/0x551c09, reload 0x551bea).
- 10 explicit bit-8 writes, 8 fns. Plain-8 (3): council FUN_00429950 0x42999d (both loops, pairs 1..7), commit FUN_004dadd0 0x4dae13, goody-pod FUN_0056df40 0x56f5ad (test 0x56f565 + jne past the call = set only when clear: **first contact**). War masks co-set it: 0x18, 0x80000008, 0x80000018, 0x88000008 x4.
- FUN_005076d0 pushes 0x10 on BOTH exits (0x507abc/0x507c6d), 0 push 0x8.

RETRACTION: M364's "0x8 = AT WAR" read a guard as the effect; the war bit is 0x10 (M366 V).
REVIEW #400: 10 findings, all fixed in-gate (clear-mask parse, whole-setter enumeration, exact pinned masks, store classifier, pair/direction, pod dominance, council containment, R4 on case 7, NAMED mutants, NEXT_PROMPT newline).
PITFALLS: shard_001.c has TWO identical `for (local_c = 1; local_c < 8; ...)` headers — match the two-line one; a gate must print FAIL, not crash.

## Session 336-chain3 (2026-11-24) — M370: the pref block's writers — 11 cells, 43 stores, 14 fns

- **ACCEPT** `python3 -u scripts/m370_pref_writers.py` -> **`PASS M370: 19/19`** digest
  `2fa7ea3c1bf74394` (`evidence/m370_pref_writers.txt:197`);
  `scripts/m370_mutate.py` **25/25 killed, NO-OP 0, coverage 19/19**
  (`evidence/m370_mutate.txt:30`).
- **CENSUS** (`:7,:16-20`): 85 refs over 76 dwords = 43 STORE / 39 READ / 3 BOUND. Text ==
  bytes only as (site,cell) PAIRS with a rel32 filter (a call's rel32 false-matches 0x92befc
  at 0x52732e). 5 materialisations, all cmp (2 on 0x92bde8 = M332's array end, 3 on 0x92bdfc
  = never a ds: operand).
- **NAMES, two-sided** (`:105-130`): 11 cells carry an INI key on BOTH the loader
  FUN_0058e7f0 and the writeback FUN_0058f0d0, same TEXT at DIFFERENT VAs: Difficulty,
  Faction, Map Type, Top Menu, Preferences, More Preferences, Announce, Rules, Semaphore,
  Time Controls, Customize.
- **PAIRING BY CALL SHAPE** (`:87-103`): 10x 6-push GetPrivateProfileString (key at call-2)
  + helper 0x58e760; backward the only injective direction (forward 2/11). The naive
  nearest-push law names `Laptop` at 0x92befc — killed (G4c).
- **THE OTHER WRITERS** (`:131-150`): 32 non-loader stores in 13 fns — 12 copy a 0x985a**
  bitmap (b8 x6, bc x3, c0, c4 x2), 5 flip ONE mirror bit, 4 write `x&0x1800000`, 5 are
  call returns, 4 computed, 2 CARRIED. The cell always takes a WHOLE-BITSET mirror; 0x58f0d0 flushes it.
- **NARROWED** M332: 0x92bde8 has TWO stores (0x57c7b0 in FUN_0057c550, also writes
  0x985aec), not one.
- **BOUNDARY** (`:156-160`): 0x92bf18..0x92bf30 is a separate 7-dword `Custom World` group
  (pointer sweep); the span ends at 0x92bf14.
- **OPEN**: 0x92bf0c serialises as `Semaphore` but is always `x&0x1800000` (bits 23/24 of
  0x985ae8) — packed field or reused name, INF; 0x92bdf0 unreferenced; 0x5f1394 chain-2.
- **PITFALL**: ghidra_out/index.csv ends FUN_00510730 at 0x51080b; four handler stores at
  0x510901..0x5109f8 need pad-delimited attribution, not the index (`:30-42`).

## Session 337-chain1 (2026-11-24) — B36: the faction-relations STATE MACHINE (10/10, 14 mutants, zero box)

- **ACCEPT** `python3 -u -m sim.relations` -> **`PASS B36: 10/10 gates  digest b20f5818dee2d861`** (`evidence/b36_relations.txt:82`), rerun byte-identical; `--b36` relays it. **Harness** `python3 -u scripts/b36_mutate.py` -> `RUN PASS 14 mutants, NO-OP []` (`evidence/b36_mutate.txt:16`).
- **FUN_00551a20 EXTRACTED AND RUN**: 161 insns, 8 stores. SIX blocks - five `test bl` predicates (0x7/0x1/0x10/0x17/0x1f) on the CURRENT ebx plus an **unconditional tail OR** at 0x551bc7. Extracting that tail as gated was the first defect: contact (mask 8) became a no-op and 2,369/40,960 parity pairs split.
- **TRANSITIONS** (`:39`): pact -> 0x3; truce after war -> 0x8000010c (commlink 0x8, 0x100 survive); war on 0x7|commlink -> 0x80000118; **combined 0x11 -> 0x8000011b** - the tail OR re-adds the upgraded mask AFTER the war clear. No action site sends a combined mask (M368 census), so it is REPRESENTABLE, not observed: declared, not gated.
- **The ladder ACCUMULATES** (truce then treaty = 0x6), so "the current relation" is the CLASSIFIER's precedence (1 then 2 then 4, ordered EQUALITY) - executable now, 65,536/65,536 byte pairs agree with the dump chain.
- **REVIEW #402** (4 P1 / 6 P2, all fixed in the instrument): G0 pairs stores with stored ops, G1 pins the SIX-block shape against a 10-entry op table, G2 adds a FLAT executor, G3 derives its expectations from the program, G5 counts the war-only class (2,563), G6 pins the 16-insn window + ZF semantics, G7 reads the poster strings from terran.exe via the PE table; 14 mutants. B18 stub carries full `path:line` (`--verify` rejects bare cites).
- **PITFALL**: a pre-state carrying 0x1 without 0x2 is NOT repaired by a write that lacks pact - the first G5 draft asserted the wrong invariant and collected 320 false violations. Scope "pact implies treaty" to the WRITE.
- No new retraction; M364's AT WAR (M369) and M368's ranked ladder stay retracted. NAMED rotated `## B18` (sha1 `da5bb857bde0`, `--verify` PASS).

## Session 337-chain2 (2026-11-24) — M371: the war-initiation hosts' 0x8 is COMMLINK; contact and vendetta are TWO bits

- **ACCEPT** `python3 -u scripts/m371_war_contact.py` -> **`PASS M371: 18/18 gates`** digest
  `4e82206112fe63ad` (`evidence/m371_war_contact.txt:128`); `scripts/m371_twice.py` byte-identical
  (`evidence/m371_twice.txt:4`); `scripts/m371_mutate.py` **27/27 killed** (`evidence/m371_mutate.txt:35`).
- **HOSTS** (`:8-25`): 10 setter calls in the four hosts; the 6 bit-8 rows are exactly
  {0x554389 0x80000008, 0x554426 0x88000008, 0x554e88 0x18, 0x55566e+0x555bb9 0x88000008,
  0x507653 0x80000018}. Roles: FUN_00554d10 MAJORATROCITY, FUN_00507460 AIDSTHEM/AIDSUS,
  FUN_005551e0 -> FUN_00554350 @0x5558cf.
- **SETTER LAW** (`:28-40`): `test bl,0x10`@0x551abf -> measured `or ebx,0x80000108`@0x551b11
  (31,8,0x100): any war request leaves as war+contact, both directions 0x551be6/0x551c09.
  16 callers request war with NO contact bit (14x0x10, 0x8010, 0x50), incl. both FUN_005076d0
  exits (`:64-68`).
- **PEACE** (`:35-40`): of three and-masks x2 sites only the 0x7 mask 0xffee7faf clears 0x10;
  none clears bit 8. Pure-8 writes = 4: new game 0x5a7c0a, council 0x42999d, commit 0x4dae13,
  pod 0x56f5ad (`:69-76`).
- **READS** (`:74-80`): `(rel&0x40018)==8`@0x555491, `(rel&0x18)==8`@0x555502; the atrocity
  host tests `al,0x10`@0x554e6b BEFORE writing 0x18.
- **NOUNS** (`:88-97`): id 8 -> labels.txt:886 "Commlink"; 0x10 -> :657 "Vendetta".
- **DECISION: two bits** — rival "8 = war companion" DEAD on three printed predictions (R1
  `:108-113`); pending masks measured 3x0x88000008 + 1x0x80000008 with no 0x10 (R2 `:115-118`);
  a stored 0x18 is the setter's implication (R3).
- **OPEN**: 0x88000008 bits 27/31 (INF); 24 carried sites (5 register masks, 19 not visible);
  the 0x100. **PITFALL**: pushes split by lea/shl — scan 14 insns back, require a 3-push run
  with one immediate (0x554426; MU21). `## M318` rotated to
  `docs/named-archive-m371-rows.md` (`evidence/m371_named_rotate.txt:1`).

## Session 337-chain3 — M372: 0x92bf0c = BIT-STRING slot, not a packed field

- **ACCEPT** `python3 -u scripts/m372_semaphore_cell.py` -> **`PASS M372: 8/8`** digest
  `b699a30c05573575` (`evidence/m372_semaphore_cell.txt:89`), re-run identical;
  `scripts/m372_mutate.py` **20/20 killed, 8/8 covered** (`evidence/m372_mutate.txt:34`).
- **CENSUS** (`:19`): 8 refs text==byte, 5 STORE/3 READ: loader 0x58ecc9; in-game
  0x4dc77c, 0x4dc8c3, 0x57cb1e, 0x57cc66; reads 0x48882e, 0x57c990 (restore),
  0x58f2fe (writeback).
- **THE KEY IS A BIT STRING** (`:28`): writeback pushes key 0x692848 `Semaphore` + flag=1;
  helper 0x58f030's flag!=0 arm loops bits 31..0, '1' set / '0' when `edi` or `esi<8` (min
  width 8): those constants reproduce the shipped `Semaphore=00000000`; the flag=0 decimal
  arm (0x64f980 radix 10) gives `0` — killed.
- **PARSE IS THE INVERSE** (`:46`): helper per cell from the nearest 0x5ea48x call:
  **5 base-2 (0x5ea493->0x628720), 6 base-16 (0x5ea484->0x62876b)**, counts GATED;
  round-trip exact.
- **NOT PACKED** (`:55`): all four stores mask `0x1800000`; the restore clears
  `~0x1800000` in 0x985ae8 then ORs the WHOLE cell (bits stay 23/24, 0 shifts).
  0x4dc77c/0x57cb1e=provably ZERO; 0x4dc8c3/0x57cc66 carry live 0x99aa38 bits 16/17.
- **NAME** (`:62`): 2 image-wide "Semaphore" strings, each referenced once (a push);
  0 data/table pointers -> no other consumer.
- **OCCUPANTS** (`:71`): bit23 read 0x59ef11+0x5a1446, bit24 0x5a1150; owners
  FUN_0059ec90 / FUN_005a0fa0 (new-game), owners GATED; nouns INF.
- **0x92bdf0** (`:78`): 0 refs, 0 address dwords even byte-unaligned across all sections;
  only sweep starts 0x92bf18.
- **REVIEW #404**: 10 findings fixed in-gate (sha1+size re-checked in G0; G1/G4 rows
  split; G3 counts+MU13; G5 image-wide; G6 owners+4 idioms; G7 scans split; cov=ACTUAL
  reds; cache regenerated).
- **PITFALLS**: objdump prints `DWORD PTR ds:0x..`, so `startswith("ds:")` misses a bitset
  load; a break-test ordered before the hit-test loses the reader.



Older sessions: `docs/sessions/sessions-338-342.md` (15 sessions: Session 338-chain2, Session 338-chain1 — M373: the pending-vendetta consumer, Session 338-chain3 — M375: the five unnamed bits are DEAL-PROTOCOL terms; 0x40 owns a 50-tick cell, Session 339-chain1 — B37: the treaty lifecycle; peace vs war split, Session 339-chain3 — M377: 0x8000 rides the WAR stamp, 0x10000 the first-contact truce, Session 339-chain2 — M376: the 0x92babc "12 slots" are alpha `#SOCIO`'s SE-effect matrix, Session 340-chain1 — M378: 0x800 = TREATY IN FORCE, 0x20000 = an outstanding treaty request, Session 340-chain2 — M379: record +0x594 has two AI readers; M376's "8th agenda write" is a pointer, not a store, Session 340-chain3 — M380: 0x94e48c is the MIGHTY/MEEK strength scalar; 2 of 27 rel rewrites DO drop a stamp, Session 341-chain3 — M381: bit 13, Session 341-chain2 — M382: the 0xc00 cluster has 15 readers, not seven; 0x5468c7 asks bits 2|16, Session 341-chain3 — M383: 0x94e48c is a per-UNIT, Session 342-chain6 — M388: slot 0's agenda pair has NO writer; the SE dialog stops at the live grid, Session 342 — B38: the `#SOCIO` SE-effect matrix is executable, Session 342-chain4 — M386: +0x94d820 is the X of a per-faction coordinate PAIR). The split is by FILE POSITION, not by number — a moved id can be numerically newer than the first kept one, so grep the archive for an id before deciding it is still hot. The hot file starts at Session 342-chain3 — M385: nine dynamic-mask sites resolved; no 0xc00, 0x400 at two.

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

## Session 347-b46 — B55: UI pane-flow headless event dispatch (Script.txt panes/geometry)

- **MODE**: `git show origin/main:SLICE_QUEUE.md` -> P14/B55 READY; branch `milestone/b55` from origin/main (`d65e9ce`); spine §B55 authored first; worktree wt-b46.
- **ACCEPT**: `python3 -u -m sim.uiflow` -> `PASS B55: 7/7 gates  digest 9693c58b6cc92f6a` (`evidence/b55_uiflow.txt:51`; gates `:1-7`, rerun digest same `:50`); writes `evidence/b55_uiflow.png` (1280x768, 5609 colors, on-disk sha256 `ca0fe8ba...e531`, `:49`). `python3 -u scripts/b55_mutate.py` -> `RUN PASS 12 mutants, NO-OP MU13` (`evidence/b55_mutate.txt:14`), every mutant reddens exactly its declared set.
- **MODEL** (`sim/uiflow.py`): 19 reachable panes routed (`:40`): TOPMENU MAPPING SCENARIOMENU/MULTIMENU/LOADGAME + MAPMENU (START GAME item0, QUICK START bypass) + 6 worldgen panes + DIFFICULTY/USERULES/RULES/FACTION/CUSTOMNAMES/RELOADFAC/PLANETFALL/NEWBASE -> terminal INGAME_HUD. Geometry on 800x600: pane rect from props `xs`/anchor -5; declared stack HDR=30, ROW_H=20 (`:9`), PAD=8, pane button bars, chrome OK/Cancel for dialogs (menus no chrome). `UI.click(x,y)` hit-tests rects (G1 over all 19 panes `:10-12`); header/outside NO-OP; `UI.key` Enter/Escape drives chrome; listbox routes parsed as `select` and used; 34 events dispatched by coordinates in G4/G5, zero misses; G3 sweeps all 114 clickable widget rects by coordinates (`:39`).
- **LAWS (exe static parity, G2 `:13-16`)**: `ghidra_out/shard_014.c`: FUN_0057c550 literals strictly ascending DIFFICULTY:23060 USERULES:23173 RULES:23303 FACTION:23386 RELOADFAC:23477 CUSTOMNAMES:23785, real call `FUN_005b2970();`:23521; FUN_0057f740 TOPMENU:25409 MULTIMENU:25407 SCENARIOMENU:25493; FUN_0057e890 MAPMENU:24608; FUN_0057e420 WORLDSIZE:24402. Model route edges equal those facts (`:15`); alpha parity (`:16`): WORLDSIZE 5 rows Tiny..Huge, DIFFICULTY 6 rows Citizen..Transcend, FACTIONS 7 rows == model items. Route targets: MAPMENU items 0/1->WORLDSIZE, items 2/3->DIFFICULTY (map load skips worldgen, 57e890 cases 2/3 -> 57c550), item4->FILE_DIALOG (`:38`).
- **WALK (G4 `:41`)**: TOPMENU>MAPMENU>WORLDSIZE>WORLDLAND>WORLDTIDES>WORLDORBIT>WORLDCLOUDS>WORLDLIFE>DIFFICULTY>USERULES>FACTION>PLANETFALL>NEWBASE>INGAME_HUD, 14 steps, misses=0, faction row 2 (UNIV) selected (`:42`). Branches G5 (`:43-48`): RULES toggle/Standard Rules/Escape->USERULES, Current Rules->FACTION, CUSTOMNAMES Restore Defaults/Escape->FACTION, Help->HELP, Load->RELOADFAC->Escape->FACTION, QUICK START->PLANETFALL bypass, menu terminals, caption NO-OP.
- **REVIEW #446** 10 findings triaged — fixed in commit 2: G6 hashes the on-disk PNG bytes and compares 2 renders to disk (P1), G1 generalised to all 19 panes (P1), G2 all-six ascending + call-statement regex + route edges replacing the tautology, listbox `select` routes used and validated, ok/cancel targets validated, G3 coordinate sweep over all 114 widgets, NAMED cites widened; spine G-gate prose updated.
- **RETRACTION**: B46's declared setup chain placed GENDER->NAME between DIFFICULTY and FACTION and omitted USERULES/RULES; FUN_0057c550's literals show DIFFICULTY->USERULES->[RULES]->FACTION, and GENDER/NAME have no static reference in the new-game flow funcs -> withdrawn (B46 rows rotated verbatim: `scripts/b55_named_rotate.py --verify` PASS, sha1 f20fe58d..., 1448 B -> 1290 B stub, NAMED 247,224 -> 247,066 B before the B55 block).
- **UNMODELED**: widget coords inside a pane (stacking rule, ROW_H 20 from UI_MAP.md menu spacing), chrome OK/Cancel (FUN_004b0a30 result local_3994), worldgen chain order after WORLDSIZE (Script declaration order), cancel targets (decompile teardown ambiguity), GENDER/NAME not on exe chain, HELP pane absent from script_parsed (terminal token), LOADGAME continuation, multiplayer/scenario sub-flows, dynamic text/$SUBST, #wave, HUD chrome (CPane, terminal INGAME_HUD). No box/proc/gdb.
- **MERGE origin/main** (after #446 commit 2): kept B57 + B55 both sides; post-merge budget overrun -> rotated B45 2030->1458 B and B48 1688->1408 B VERBATIM via `scripts/b55_named_rotate.py` (--verify PASS), NAMED 249,421 B; NEXT_PROMPT trimmed to <=12,000 B; acceptance re-run same digest `9693c58b6cc92f6a`.
- **NEXT**: P14 DONE; track_mode.py picks the next READY slice on origin/main.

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

## Session 347-p0 — B57: AI diplomacy wired into the AI turn loop (Tier B glue over B51/B36-B40, 8/8)

- **BUILD** `python3 -u -m sim.aidiplo` -> `PASS B57: 8/8 gates  digest 53c80686f54baf50`
  (`evidence/b57_aidiplo.txt:41`), digest twice + anchors (`:37`); `python3 -u scripts/b57_mutate.py`
  -> `RUN PASS 12 mutants, NO-OP MU10` (`evidence/b57_mutate.txt:13`) after review #445 hardening.
- **what**: `sim.ai.simulate` gained optional `diplo_hook`/`diplo_end` (None keeps B44). Declared
  policy fixture: 6 base-holding AI factions [1,2,4,5,6,7] (human 3, fac0 no base), stable 50-tick
  leases on pairs (1,2),(4,5),(6,7) armed t0 cell 50, 8-turn schedule contact/truce/treaty/pact/
  vendetta/expel/contact, B40 expel fixture (guest unit on host land, guest base at 20,10), one B37
  tick per turn.
- **numbers**: 50 turns 2150->2200 (`:22`); 270 diplo actions, 45/actor (contact 13 truce 7 treaty 6
  pact 6 vendetta 6 expel 6 lease 1), human 0, 350 hook calls in B3 order [4,5,6,7,0,1,2], trace ==
  schedule+partner formula (`:22`); pinned law 0 violations, max pact 12 / war 24, final war 12
  (`:25`); diagonals A/B/C 0 at 320 snapshots, self_targets 0 (`:28`); 6 leases cell 50->0, 6
  expiries t49, 3200 pair checks, nonlease max 0 (`:31`); B44 digest 4c5edb1a92011258 + 50 snapshots
  identical, world_mutations 0 (`:34`); rivals pinned 2148532504/300, 0/0, 0 (`:40`).
- **ROTATION**: NAMED 247,224 B (2.8 KB free, <3 KB rule) -> rotated `## B42` VERBATIM to
  `docs/named-archive-b57-b42-rows.md` (`scripts/b57_named_rotate.py --verify` PASS sha1
  `287bc43674c0159bcab785e5e6c91bf18d57c3c5`).
- **UNMODELED**: live AI attitude/caller policy, B bit nouns, expel caller, B36 ladder body,
  save/UI persistence; policy fixture is DECLARED.
- **NEXT**: P16 DONE; next lane fire picks the next READY slice (P3 stays BLOCKED).

## Session 347-b42 — B54: unit orders (#ORDERS set in the turn loop)

- **MODE**: P13 READY; branch `milestone/b54`; spine §B54 first.
- **ACCEPT**: `python3 -u -m sim.orders` -> `PASS B54: 6/6 gates  digest 275acfd0f4fd3856` (`evidence/b54_orders.txt:21`), DIGEST == PREVIOUS (`:19-20`); `python3 -u scripts/b54_mutate.py` -> `RUN PASS 9 mutants, NO-OP MU8` (`evidence/b54_mutate.txt:10`), G0-G5 reddened.
- **MODEL** `sim/orders.py`: alpha `#ORDERS` 9 rows mapped 9/9 to model bytes (`evidence/b54_orders.txt:2-4`); terraform mode+4 20/20 (`:8`); `issue()`+`apply_round()`: hold/sentry/convoy stay, Move to walks the 21-pair parity table under B7/B25 economy (3 MP/step, 6 MP/round, wrapped-x distance, clears on arrival), Explore walks to nearest unexplored and a new issue clears its flag, terraform +2 work/round via `sim.terrain.step`.
- **PARITY**: G1 331 recorded verified transitions (sentry 291, hold 3, move-to-base 37) 0 mismatches (`:5-6`); G2 recorded bytes m39a 0x9/m41a 0xa/m38a 0x14/m37b 0xe, save census 269 bytes/269 units, 0x58 DECLARED (`:7-8`); G3 ladders gated counts (m38 10, m37 5, road 2 -> 0x108006, magtube 4, `:9-13`); G4 loop: move round 2, odd-parity never arrives, wrap+seam route, explore flag reset, road terraform 2 rounds (`:14-15`); G5 raw anchor 75c70f4ec74e58a7 == pinned literal x2 (`:16-18`).
- **REVIEW #448** 9 findings fixed: census 269 (+MU9), raw pinned G5 anchor, G3 counts, wrapped-x + seam test, explore flag reset, OPEN cites `:22`, restubbed B17 stub (bare-name tokens), crash harness prints missing; G0 wording narrowed (FUNs = docs).
- **ROTATION**: after B55/B57 merge, rotated settled FULL blocks B17, M331, M349, M341, M345 VERBATIM to `docs/named-archive-b54-b17-rows.md` via `scripts/b54_named_rotate.py` (`--verify` PASS); NAMED 249,239 B.
- **UNMODELED**: sentry patrol, convoy/road-to/tube-to execution, explore target policy, 0x40 bit (0x58), +28 hold sub-mode, flags reset on issue, AI/UI choice; "sleep" not an alpha row.
- **NEXT**: P13 DONE; next P14/B55 UI pane-flow.

## Session 347-b43 — P3-ANS: terran.exe attack-resolution law (6/6, 9 mutants)

- **MODE**: `python3 scripts/track_mode.py` -> MODE=ANALYSE slice=P3 question attack-resolution law; branch `milestone/p3-ans` from origin/main d65e9ce. Static route (no box): Ghidra export + alpha.json.
- **ACCEPT**: `python3 -u scripts/p3_attack_law.py` -> `PASS P3-ANS: 6/6 gates  digest 440291e9f8cff72e` (`evidence/p3_attack_law.txt:36`, 36 lines, x2 identical); `python3 -u scripts/p3_attack_law_mutate.py` -> `RUN PASS 9 mutants, NO-OP NOOP` (`evidence/p3_attack_law_mutate.txt:12`), MU1..MU9 redden G0..G5 (MU7 header size, MU8 defense return, MU9 0x93329c write).
- **LAW** (`docs/attack-resolution-law.md`): entry 0x4cffa0 enemy branch -> FUN_00502c40 -> FUN_00502cd0 Battle Resolution (18,238 B; `:2-7`). A=32*weapon*(morale+6), D=32*armor*(morale+6) 8.8 fixed (`:8-13`); RULES rows 21..41 -> 0x92a2f8..0x92a364 ascending, psi 3:2/1:1/1:1 (`:14-20`). Round: rand()%A vs rand()%D, hit iff rA>rD, P(256,256)=0.498046875 (`:21-24`). Damage 1 HP normal / target reactor psi; maxHP 10*clamp(reactor,1,3) (0x2a==0xc -> 1), HP<=0 dies (`:25-29`). No direct 0x93329c store in 0x502cd0 body; winner promotion +1 at 0x93329c, <6, >2 50% (`:30-34`).
- **ROTATION**: NAMED headroom 2,776 B (<3 KB) -> ## B50 VERBATIM to `docs/named-archive-s347-p3-rows.md` (`scripts/p3_named_rotate.py --verify` PASS, sha1 132b5703c14daef434ff23badb4cd23df0302706, 8/8 rows); P3-ANS block 946 B, final NAMED 248,184 B.
- **UNMODELED**: modifier trigger truth table, stack loop, retreat, artillery/bombard/airdrop, AI odds-only; no recorded fight oracle (`evidence/b43_blocked.txt:12-13`).
- **NEXT**: P3 READY -> next fire builds P3/B52 (sim.combat).

## Session 347-b43 — B52: combat resolution (`sim/combat.py`)

- **MODE**: P3 READY on origin/main after PR #447; branch `milestone/b52` from origin/main 8820450; spine §B52 authored first. No box/proc/gdb.
- **ACCEPT**: `python3 -u -m sim.combat` -> `PASS B52: 6/6 gates  digest 2269ba678d88a622` (`evidence/b52_combat.txt:23`), DIGEST == PREVIOUS (`:21-22`); `python3 -u scripts/b52_mutate.py` -> `RUN PASS 13 mutants, NO-OP MU11` (`evidence/b52_mutate.txt:14`), MU1..MU13 redden G0..G5 (exact sets in harness).
- **MODEL** `sim/combat.py`: A=32*W*(eff morale+6), D=32*A*(m+6); 256/256 baseline, 1152/576 = 4.50/2.25; psi strength = RULES 17..19 ratios (3:2/1:1/1:1) by target triad <<3 (24/8/8 att, 16/8/8 def); plan 0x0c -> D=1 HP=1; maxHP 10*clamp(reactor,1,3) (raw 0..4 -> 10,10,20,30,30); mods ((100+rule)*x)//100 / penalty (100-rule); hit = P(rand()%A > rand()%D) exact P(256,256)=32640/65536=0.498046875, P(384,256)=65408/98304; normal 1 HP, psi = target reactor byte; loop to 0 HP, tie->defender; resolution leaves morale untouched; promotion +1 raw/eff<6, plan<8 or armor>1, <=2 automatic else rand&1==0, cap 6.
- **PARITY**: alpha tables 21/10/7/4/3/13 + shard_012/015 anchors (FUN_004fe720/4fe930/4febe0/502cd0/5024a0/5ac310/5ac440); no live fight recording exists (`evidence/b43_blocked.txt:12-13`) -> arithmetic gates are oracle.
- **ROTATION**: NAMED headroom 183 B (<3 KB) -> re-stubbed ## B50 VERBATIM (`docs/named-archive-s347-p3-rows.md`, archived body 1168 B sha1 132b5703..., stub 1182 B; a merged conflict had restored the full block) and rotated settled ## M290 VERBATIM to `docs/named-archive-s347-b52-rows.md` (`scripts/b52_named_rotate.py --verify` PASS, sha1 b6b1f45c..., 1802->430 B); final NAMED 249,579 B with B52 block 1,120 B.
- **REVIEW #451** (5 findings visible, body truncated at 5/8; triaged): P1 G0 anchors scoped to function bodies via `_fn_body` + MU12; P1 G1 psi-armor domain pinned cross-domain (psi armor uses defender's own domain, docstring fixed) + MU13; P2 B50 stub sha1 confirmed matches archived 1168 B (the 1182 B was the stub size), notes wording fixed; P2 PRNG uniformity/seed declared UNMODELED (injected rng); P2 G5 direct-body no-store check is the static limit, transitive callees stay OPEN/DECLARED. Re-measured digest 2269ba678d88a622, 13/13.
- **UNMODELED**: modifier trigger truth table, stack loop, retreat, artillery/airdrop, AI odds path, 0x92ae85 x3/2 + 0x0b probe specials, SE effective morale, caller rescaled promotion gate, messages/cleanup, no live fight oracle.
- **NEXT**: P3 DONE; next lane fire picks the next READY slice on origin/main.
## Session 347-b44 — B56: faction SE settings in the turn loop (8/8, 9 mutants)

- **PICK**: lane b44, slice P15 READY on origin/main d65e9ce; branch `milestone/b56`; spine §B56 authored first. No box/proc/gdb.
- **ACCEPT**: `python3 -u -m sim.se` -> `PASS B56: 8/8 gates  digest 484499232196af3f` (`evidence/b56_se.txt:51`), digest twice same (`:50`); `python3 -u scripts/b56_mutate.py` -> `RUN PASS 9 mutants, NO-OP MU9` (`evidence/b56_mutate.txt:10`), every gate G0-G7 reddened. **REVIEW #449** (2 P1 + 4 P2) fixed in commit 2: `sim.se.apply_round` now exists and `sim/headless.simulate(..., se=True, se_impl=sys.modules[__name__])` applies the B49 growth step (pop/box, 32 boxes moved), B50 support debit (10 bases charged, storage floor 0) and morale lookup as well as the economy delta — `se_impl` closes the harness coupling so G6 mutants mutate the real integration; G6 recompute uses explicit n_hq=1/n_squares=0; dead doc load removed; BUILD_SPINE/NAMED claims narrowed to what is applied.
- **LAWS**: save block A (file 812 + f*0x20bc) carries SE choices +0x228 / ratings +0x24c / D +0x2d0; the M100/M102 rebuild law `ratings == Socio.apply(choices) + D` holds 136/136 rows across 17 .SAV (59 nonzero choices, 119 nonzero D; digest 68fd5fcc19aa09ee, `evidence/b56_se.txt:15-18`). B38 parity: settings (1,2,1,3) -> `[0,-4,1,0,4,4,2,0,2,-1,0]` == `evidence/b38_socio.txt:50` (`:9-12`).
- **TERMS**: `#SOCECONOMY` 9 rows parsed (rating -> amount/unit): B38 ECONOMY 0 delta 0; Wealth (0,0,3,0) ECONOMY +1 -> +1/base net +3; -3 -> -2/base; -1 -> -1 HQ; +2 -> +1/square; table-bound clamp (`:19-25`). Growth: GROWTH +2 moves B49 factor 10->8 threshold 20->16, step accrue->grow (`:26-29`). Support/morale: SUPPORT +1 charge 2->1 minerals on a 4-garrison pop-4 base; MORALE +4 level 1->4; clamps 4->3, 9->4 (`:30-33`). Integration: `sim/headless.simulate(..., se=True, se_impl=...)` calls `sim.se.apply_round` per faction: economy moves 2 fac2 rows (stored ECONOMY -2), growth moves 32 base boxes, support debits 10 bases over 2 rounds, morale levels checked; default se=None sha unchanged fd60b343c0aa82c2 (`:34-43`).
- **ROTATION**: NAMED headroom 2,776 B (<3 KB) -> rotated settled ## M294 VERBATIM to `docs/named-archive-b56-m294-rows.md` via `scripts/b56_named_rotate.py --verify` PASS (sha1 173172d5..., 2,636->1,147 B; NAMED 247,224->245,735 B before the B56 block).
- **UNMODELED**: D-accrual writer (read from save only, M103/M104); era skip/clamp legs (M102 inert); per-square economy count 0 in headless; support home = unit on the base tile (ASSUMED; save units carry no home field); base mineral storage floor 0 on the support debit; round order economy->support->growth (declared); live morale/unit effects; SE commit moment (M388); table-bound clamps are rules-table bounds, not disasm.
- **NEXT**: P12/B53 integration pipeline per queue head.

## Session 347-b41 — B53: integrated turn pipeline (terrain + growth + support/morale + research + AI)

- **MODE**: P12/B53 READY on origin/main; branch `milestone/b53`; rung authored in `BUILD_SPINE.md` first.
- **ACCEPT**: `python3 -u -m sim.pipeline --new --turns 50 --seed 137844099` -> `PASS B53: 8/8 gates  digest 21124a96c3e867ee` (`evidence/b53_pipeline.txt:77`), shell twice identical (`evidence/b53_shell_twice.txt:1-2`); `python3 -u scripts/b53_mutate.py` -> `RUN PASS 10 mutants, NO-OP MU9` (`evidence/b53_mutate.txt:11`), every gate G0-G7 reddened.
- **WHAT**: `sim/ai.py simulate` carries B53 `hooks` (`round_start`/`round_end`) alongside B57 `diplo_hook`/`diplo_end` (B44 digest unchanged 4c5edb1a92011258). `sim/pipeline.py` runs the B41 new-game state (digest 77d48caeb9fe3213, image 1be1d97caa11e29d; 2150, 23 bases, 67 units, human 3, 7 factions) 50 turns 2150->2200; every base's tile yields (`sim.terrain.yields` on the save 64x64 cell, base-square bit + facility bitmap) feed gross(+0xfc)=energy, income(+0xd0)=mineral, growth cc=nutrient; growth (`sim.growth.step`, human rate 10/AI 9) -> 86 grow events (2 human), pop 49->140 == delta 86 + 5 founds; support rating 0 (`sim.support.round_upkeep`) -> 2,444 minerals charged (61 actually debited from storage) over 794 charged base-rounds, storage floored 0, morale Green(level 1); research (B44 M99 accrual) -> 6 discoveries over 6 factions named via `sim.research.load_rows()`; B44 AI expansion/build unchanged. SLICE SCORE=0 == B45 --new baseline 0 (turn 1 n_bases 23 vs golden 18).
- **RIVAL/UNMODELED**: base tile only (no worked ring), special=0, no terraforming; unit home +0x2e not decoded (base on unit tile else faction's first base); SE rating 0, base level 1, difficulty 10; human idle (no actions/research); no RNG (seed header-only).
- **REVIEW #450** 10 findings triaged — fixed in commit 2: actual storage debit tracked + pinned (2,444 charged / 61 debited; G5), human/AI growth factor 10/9 gated + MU10, exact pinned counts for G2/G4/G5, independent G2 recomputation + same-parameter base=None control, map sha pinned (G0), G6 rival reads the loaded golden row, pop accounting vs grow+founds events, NAMED cites re-pointed.
- **DOCS**: NAMED ## B53 at top (settled B51/B49/B47/B41/B44 blocks rotated verbatim for headroom after the merges, each `--verify` PASS); NEXT_PROMPT appended+trimmed; SLICE_QUEUE P12 -> DONE.

## Session 348 — round 3 prep: the score campaign (queue P17-P22)

- s347 outcome: 7 merged PRs — P3-ANS attack-resolution law (weapon 32*W*(morale+6) / armor 8*A*(morale+6)),
  B52 combat, B54 orders, B55 UI pane-flow, B56 SE in the turn loop, B53 pipeline, B57 AI diplomacy.
  Queue all DONE (P0-P16). The scoreboard: --new SLICE SCORE 0 (turn 1 n_bases 23 vs golden 18), --sav 3
  (turn 4 n_bases 20 vs 18; idle rival 6, AI loop makes it worse).
- s348 prep (queue P17-P22, rungs B58-B63): P17/B58 golden start-state parity (--new must begin at the m289
  turn-0 row 2150/18/1/6/player 3 and hold turn 1); P18/B59 AI founding stream parity (--sav > 6);
  P19/B60 human-slot no-orders parity (units_ours 6->3->5); P20/B61 combat in the AI loop; P21/B62 UI
  new-game walkthrough; P22/B63 `sim.board` campaign board; score-ratchet convention written in the queue
  header; NEXT_PROMPT round bullet replaced.

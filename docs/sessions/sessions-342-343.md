# Session notes archive — sessions 342-343

Rotated out of `SESSION_NOTES.md` by `scripts/session_rotate.py` to keep the hot
file readable in one context window. Same evidence file paths apply.

Older sessions: `docs/sessions/sessions-338-342.md` — the hot file cites only THIS archive, so
the chain onward lives here; without this line the older archives are orphans (s292).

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

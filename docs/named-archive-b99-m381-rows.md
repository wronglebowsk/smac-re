# NAMED.md `## M381` - ROTATED VERBATIM (byte-exact) by scripts/b99_named_rotate.py (s354 lane b46, B99 merge headroom rotation)

~~~M381
## M381 (s341-c3, 9/9) — bit 13 (`0x2000`) = a PEACE stamp with TWO setters; the strength leg is a strict `>` against the peer's own scalar. **`PASS M381: 9/9`** `2fa1a4100ec6f4f6` (`evidence/m381_bit13_noun.txt:149`), re-run identical; harness 20/20 (`evidence/m381_mutate.txt:22`). `:N` = evidence line.
| claim | ev | conf/mutant |
|---|---|---|
| TWO setters, both in FUN_00502cd0, both `push 0x2000` -> `call FUN_00551a20`: 0x50393d and 0x506cf1 (call sites 0x503944 / 0x506cf8; 33 `push 0x2000` sites image-wide, 17 hosts, 6 feeding the setter) | `:3-12` | V MU1 MU6 MU14 |
| setter A guard: skip factions [ebp-8]/[ebp-4]; table byte +7 == esi; row([ebp-8],esi) & **0x1 PACT**; row([ebp-4],esi) **0x10 clear, 0x8 set** (peace+commlink); then the strength test | `:24-63` | V MU11 |
| **the threshold = the peer's live value**: `cmp eax,DWORD PTR [edi]`@0x503936 / `jle 0x50396a`@0x503938 — strict `>`, NO immediate and NO mul/div in the window; edi = field(esi), +0x20bc, 7 iterations | `:101-110` | V MU2 MU3 MU12 |
| the left operand is faction ecx's OWN field: chain folds to **2095*ecx with no `add esi`**; of the host's 5 `add eax,esi`, only 0x5038f4/0x50390f chain into a relations-row load | `:88-98` | V MU4 MU8 |
| setter B's only guard is `test BYTE [row(edi,esi)],0x10`@0x506cde / `jne`@0x506ce6 (1 jcc in the window) with no 0x94e48c operand: a strength-gap-only ("MEEK") noun is REFUTED; 0x2000 is a standing PEACE marker (noun INFERRED) | `:10-11` | V MU13 MU15 |
| both rows written: all 6 dword AND masks in FUN_00551a20 preserve bit 13; the unconditional tail ORs `edx,ebx` at 0x551be6/0x551c09 | `:116-119` | V MU16 MU17 |
| follow-on: if stat `+0x94f504+4*[ebp-4]` of esi has `0x800000`, `FUN_00531b0([ebp-4],esi,+3)` = attitude delta (`add ecx,esi`@0x5314dd into `[a,b]+0x94d488`, clamp `0x14`) | `:67-72,:123-126` | V MU5 MU18 |
| readers (3-instruction load window, 6-instruction cross-check disclosed): **5 byte-form** `test ah,0x20` (0x54820d 0x5555a0 0x55563b 0x55572d 0x555747) + **1 dword-form** 0x4db30b -> FUN_006050d4; 0x55574a -> 0x555809 skips the bit-31 clear at 0x555750 | `:131-134` | V MU7 MU10 MU19 |
~~~M381

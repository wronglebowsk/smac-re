# NAMED.md block M391 - ROTATED VERBATIM (byte-exact) by scripts/b76_named_rotate2.py (s351 lane p0, B76)

~~~M391
## M391 (s343-c4, STATIC 53/53) — `and 0xfaeef378` is not a blanket and not the 0xc00 clear: 3 gated masks x 2 rows, and the explicit clears use the other API half. `scripts/m391_blanket_clear.py` -> **`PASS M391: 53/53`** `76148839fd85b66e` (`evidence/m391_blanket_clear.txt:139`, `cmp`-identical `evidence/m391_twice.txt:139`), 14 mutants MU1-MU14 (`evidence/m391_mutate.txt:20`). `:N` = acceptance line.

| claim | ev | conf/mutant |
|---|---|---|
| FUN_00551a20 holds 6 pair-dword ANDs = 3 masks x 2 rows (owner/partner); the +0x94d468 sibling's 2 ANDs are in FUN_00551c40, not here | `:12-28` | V MU1 MU12 |
| arms gated on the MASK ARG: 0x7 -> 0xffee7faf (clears 4,6,15,16,20), 0x10 -> 0xfaeef378 (clears 0,1,2,7,10,11,16,20,24,26), 0x17 -> 0xff7fffff (bit23) | `:29-40` | V MU8 MU11 |
| 0xc00 clear population on the pair = **5 instructions / 2 functions**: 0x551b17 0x551b42 (0xfaeef378) + 0x55538c (0xfffdf3ff, both bits) + 0x5553e7 0x5556e1 (0xfffdfbff, bit10 only) in FUN_005551e0; bit11 = 3 | `:41-58` | V MU2 MU9 MU10 |
| explicit 0xc00 clears are **not** the blanket: both are `FUN_00551cf0(...,set=0)` calls — 0x4db11b mask 0xc20, 0x519bb5 mask 0xc00 — a `not`+`and reg,reg` (zero immediates) | `:59-73` | V MU5 |
| 0 of 65 resolved masks to FUN_00551a20 carry 0xc00, so all 24 WAR-arm callers drop 0xc00; the 5 setters pass 0xc00 through FUN_00551cf0 | `:59-73` | V MU5 |
| survival (masks read off the stream, G5.0): all-arms net `0xfa6e7328`; a TRUCE write preserves 0xc00 (`0xff6e7faf`); vectors (0x80000f18,0x10)->0x80000318, (,0x4)->0x80000f0c, (,0x11)->0x80000319; final `or edx,ebx` restores every mask bit and 0x80000108 survives its own AND | `:74-119` | V MU3 MU6 MU7 |
| OPEN: 3 opaque set=0 masks to FUN_00551cf0 -- 0x4dad30 is FUN_004dacc0's clear leg and CAN carry 0x400 (M389: masks {0x20,0x2000000,0x400,0x40000}), so bit10 has a 6th, dynamic clear; 0x4db02d/0x4db08d unresolved; 0x800 reachable nowhere; nouns stay INF | `:64` | OPEN |
~~~M391

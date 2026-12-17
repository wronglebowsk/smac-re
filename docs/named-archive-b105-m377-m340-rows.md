# NAMED.md `## M377` / `## M340` - ROTATED VERBATIM (byte-exact) by scripts/b105_named_rotate2.py (s355 lane b46, B105 merge headroom rotation)

~~~M377
## M377 (s339-c3, 8/8) — 0x8000/0x10000 are DEAL STAMPS: 0x8000 rides WAR (0x8010), 0x10000 the first-contact TRUCE (0x10004). **`PASS M377: 8/8`** `c9e99e3b7e9f0a31` (`evidence/m377_companion_bits.txt:98`), re-run identical; harness 18/18 (`evidence/m377_mutate.txt:20`).
- carriers: 0x8000 <- 0x8010 only @0x507d1a (host FUN_00507ce0, 80 B); 0x10000 <- 0x10004 @0x54d2e5/0x552680 (0x530640) + @0x5526b3 (FUN_005525d0 x2, FUN_00546800 x1) — V MU1-5 (`:4-34`)
- 0x8000 UNCONDITIONAL: `test BYTE [pair],0x7` @0x507cff -> FUN_005076d0(a,b,-1) @0x507d0d -> 0x8010 @0x507d1a; 0 edges AND no entry->ret path skips the stamp — V MU6 MU7 MU16 (`:38-48`)
- 0x10000 needs player-bit(a), 0x920434!=0, player-bit(b), rel&0x8==0 (`and edx,0x8`@0x55261a def-use); such a bypass path exists — V MU6 MU13 (`:50-55`)
- readers 0x8000 3 (`0x8020` @0x5380f2/0x541c5c + byte+1 @0x53bbed), M375's "1" RETRACTED; 0x10000 1 direct + 2 lift — V MU8 MU9 MU18 (`:56-61`)
- 0x53bbed (host FUN_0053bb90, only caller FUN_00545c50@0x545d4a) compares the 0x94e48c pair scalars on the bit-set path @0x53bc1c, skip zeroes the flag; the 0x10000 reader skips 'Sending TREATY OFF' x2 + NOPATIENCE(FRIEND); 27 stores all register-sourced, 0 provable clearer — V MU10 MU15 MU17 MU12 (`:62-90`)
- NOUNS INF: 0x8000 'war declared'; 0x10000 'truce never negotiated'.
~~~M377
~~~M340
## M340 (s320-chain1, pick (x6) residual = M338's #1 lead, STATIC 7/7, review #358 hardened) — FUN_0058e7f0 ADMITS a `Difficulty` pref >= 6: no bound anywhere in the read -> parse -> store chain, so index 6 reaches `0x94d2c4`, one dword past the six-row ladder. FULL TABLE VERBATIM at `docs/named-archive-m340-rows.md` (`dceab1fc162b3b519d1abce76800c81bb5bb4bd4`); every `:<line>` below is `evidence/m340_pref_admission.txt:<line>`; this stub governs, one line per claim  ACCEPT `scripts/m340_pref_admission.py` -> `PASS M340: 7/7`, rows `1cc44d0146a8b419`; harness `12/12`, NO-OP `[]`, `a2a1726721114b4d`.

| claim (one line) | evidence | conf |
|---|---|---|
| 18 `call edi` sites, each with a 6-push window holding one `push 0x100` (argc-6); exactly ONE key `0x692718` = PE `"Difficulty"` (`0x58e8a1`), lpDefault push IS the itoa(0) buffer `0x997120`; its store `ds:0x92bde8` @`0x58e8c6` is the only store to that cell | `:3-8` | V MU1,MU10,MU11 |
| `0x58e8a9..0x58e8c6` is 10 straight-line insns (0 jcc/jmp/ret), two stores (`ds:0x996be8` cursor, `ds:0x92bde8`) | `:6-18` | V MU2,MU7 |
| the stored eax IS `0x6287e2`'s return: both wrappers branch-free, no eax write after their call | `:19-21` | V MU2,MU3,MU9 |
| the parse chain compares CHARACTER CLASSES only; constants ∩ {2,3,4,5,6} EMPTY | `:22-42` | V MU4,ALG1 |
| POSITIVE CONTROL, same function: `Language`'s consumer has `cmp [ebp-0x4],0x4; ja` — no such bound on the Difficulty path | `:44-58` | V MU5 |
| ladder endpoints MEASURED (`0x94d2ac..0x94d2c4`), 6 rows from `cmp esi,0x6`; k=5 -> `0x94d2c0`, k=6 -> `0x94d2c4` | `:61-65` | V MU8 |
| the three pref-fed readers (`0x48678f`/`0x44a1c8`/`0x599405`) index TABLE at scale 4 from a memory-loaded index, def-use gap 0/0/2 insns with no branch | `:67-76` | V MU6 |
| OPEN: what `0x94d2c4` holds at runtime (box read); whether `0x57c7b0`'s paired write supplies a bounded value | - | lead |
~~~M340

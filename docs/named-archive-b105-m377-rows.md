# NAMED.md `## M377` - ROTATED VERBATIM (byte-exact) by scripts/b105_named_rotate2.py (s355 lane b46, B105 merge headroom rotation)

~~~M377
## M377 (s339-c3, 8/8) — 0x8000/0x10000 are DEAL STAMPS: 0x8000 rides WAR (0x8010), 0x10000 the first-contact TRUCE (0x10004). **`PASS M377: 8/8`** `c9e99e3b7e9f0a31` (`evidence/m377_companion_bits.txt:98`), re-run identical; harness 18/18 (`evidence/m377_mutate.txt:20`).
- carriers: 0x8000 <- 0x8010 only @0x507d1a (host FUN_00507ce0, 80 B); 0x10000 <- 0x10004 @0x54d2e5/0x552680 (0x530640) + @0x5526b3 (FUN_005525d0 x2, FUN_00546800 x1) — V MU1-5 (`:4-34`)
- 0x8000 UNCONDITIONAL: `test BYTE [pair],0x7` @0x507cff -> FUN_005076d0(a,b,-1) @0x507d0d -> 0x8010 @0x507d1a; 0 edges AND no entry->ret path skips the stamp — V MU6 MU7 MU16 (`:38-48`)
- 0x10000 needs player-bit(a), 0x920434!=0, player-bit(b), rel&0x8==0 (`and edx,0x8`@0x55261a def-use); such a bypass path exists — V MU6 MU13 (`:50-55`)
- readers 0x8000 3 (`0x8020` @0x5380f2/0x541c5c + byte+1 @0x53bbed), M375's "1" RETRACTED; 0x10000 1 direct + 2 lift — V MU8 MU9 MU18 (`:56-61`)
- 0x53bbed (host FUN_0053bb90, only caller FUN_00545c50@0x545d4a) compares the 0x94e48c pair scalars on the bit-set path @0x53bc1c, skip zeroes the flag; the 0x10000 reader skips 'Sending TREATY OFF' x2 + NOPATIENCE(FRIEND); 27 stores all register-sourced, 0 provable clearer — V MU10 MU15 MU17 MU12 (`:62-90`)
- NOUNS INF: 0x8000 'war declared'; 0x10000 'truce never negotiated'.
~~~M377

# NAMED.md `## M374`/`## M336` - ROTATED VERBATIM (byte-exact) by scripts/p58_named_rotate.py (s356 lane b43, P58-ANS headroom rotation)

~~~M374
## M374 (s338-c2, STATIC 23/23). ACCEPT `scripts/m374_semaphore_bits.py` -> **`PASS M374: 23/23`** `705bd8cd7ed3f705` (`evidence/m374_semaphore_bits.txt:76`); harness **20/20, cov G1-G5** (`evidence/m374_mutate.txt:23`).
| 0x92bf0c bits 23/24 <- 0x985ae8 <- `test eax,0x10000/0x20000`@0x4dc88b/9e -> `or ecx,0x800000/0x1000000`@0x4dc892/a5; mask 0x1800000; eax=ds:0x99aa38 | `:9-13,44` | V MU1 MU2 MU3 MU11 MU12 |
| RULES word = 18 bits: 0x985ac4 bits 0..15 (one ecx load @0x4dc5f6) + stage 16/17; clear 0xfe7fffff@0x4dc604; INI Semaphore=00000000 | `:15-21,47` | V MU4 MU5 MU13 MU14 |
| #RULES 18 items = 18 bits (#AIEDITOR 11/11, contiguous 0..10); tail items = "Randomize faction leader personalities"/"...social agendas" | `:22-27` | V MU6 MU15 ALGO1 |
| bit23: 0x59ef11 five rand fields + 0x5a1446 pairing arm; bit24: 0x5a1150 12-slot assignment (stride 0x59c, 8 factions) | `:29-41` | V MU7-MU10 MU16 MU17 |
| script keys are PE strings RULES/AIEDITOR/AIEDITOR2/SCENRULES; FUN_004dc5f0 pushes RULES @0x4dc6fb | `:43-49` | V MU18 |
| OPEN: the 12 slots' identity (SE-choice/agenda grid, INF); bit position 23/24 cause | - | INF |
~~~M374
~~~M336
## M336 (s318-chain2, STATIC 7/7) — `0x8f0090` = the DIFFICULTY byte of RECORD 1 (stride 0x176, frame `0x8eff18`); one UNCLAMPED `#DIFF` reader 0x486788; index 6 -> `0x94d2c4` — `evidence/m336_cell090_consumer.txt:1`

| claim | line | kind |
|---|---|---|
| ADDRESS census (3 forms; residue): loads at +2 = {0x486788} only, 6 stores, residue EMPTY, no address materialisation | `:1-14` | V MU1,MU4,MU9,MU14 |
| TARGET=FRAME+0x176+2; end `0x8f0ac8`; rec-1 ptr `0x8f008e` @0x525c42 | `:16-23` | V MU2,MU5 |
| chain: k=[ebp-0x8] (0x4865dc/5f5/77c) -> +1 -> imul 0x176 -> `[ecx+0x8eff1a]` -> `[edx*4+0x94d2ac]`, 0 gap | `:25-39` | V MU3,MU13 |
| walk stride `add eax,0x176` (0x4e24ab), 8 iters, iter 1 = TARGET; field+2 store sources = each register's own load (0x8f0c11 x3, lit 0) | `:41-56` | V MU8,MU11 |
| base/end READ 0x57ac74/0x57ac88 = 6 rows; only clamp 0x486f30 `FUN_00423af0(diff,0,6)` INCLUSIVE => 6 -> `0x94d2c4` | `:58-90` | V MU6,MU7,MU10,MU12 |
| OPEN: FUN_0058e7f0 >=6? — ANSWERED by `## M340`: ADMITTED verbatim (7/7); record indices assumed 0..7 | - | lead |

~~~M336
~~~M370
## M370 (s336-c3, x6, STATIC 19/19). ACCEPT `python3 -u scripts/m370_pref_writers.py` -> **`PASS M370: 19/19`** `2fa7ea3c1bf74394` (`evidence/m370_pref_writers.txt:197`); harness 25/25 (`evidence/m370_mutate.txt:30`).
| 85 refs = 43 STORE/39 READ/3 BOUND; (site,cell) text==bytes (rel32 filtered); loader 11 stores/cell, BY CALL SHAPE, backward the only injection | `:7,16,87-103` | V MU1 MU2 MU8 |
| 11 cells named BOTH sides (diff VAs): Difficulty Faction Map-Type Top-Menu Preferences More-Preferences Announce Rules Semaphore Time-Controls Customize | `:105-130` | V MU3 MU4 MU5 |
| 32 non-loader stores, 13 fns: 12 copy 0x985a** bitmaps, 5 flip one mirror bit, 4 `&0x1800000`, 5 call-return, 2 CARRIED | `:131-150` | V MU9 MU14 MU15 MU18 |
| RIVALS: 11 cells, 32 extra writers, 0x92bde8=2; 0x92bdfc CMP-ONLY; sweep 0x92bf18..0x92bf30 | `:152-164` | V MU7 MU10 MU16 |
| INF: 0x92bf0c serialises as `Semaphore` but is always `x&0x1800000`; 0x5f1394 chain-2 | - | INF |

~~~M370

# NAMED.md `## B40` - ROTATED VERBATIM (byte-exact) by scripts/b69_named_rotate.py (s349 lane b43, B69 headroom rotation)

~~~B40
## B40 (s344, BUILD 9/9, 12 mutants: 11 killers + NO-OP MU10; every gate G0-G8 has a killer) — expel host FUN_0053f9f0: `B[f][p] |= 0x2` and `A[f][p] |= 0x100000` (f=arg2, p=arg1) fire ONLY when the unit sweep relocated >=1 unit (`sim/expelhost.py`). `python3 -u -m sim.expelhost` -> **`PASS B40: 9/9`** `0e18b5762f3e6980` (`evidence/b40_expelhost.txt:46`), x2 identical; harness 12/12 (`evidence/b40_mutate.txt:13`). B31 -> `docs/named-archive-b40-b31-rows.md` sha1 `332942a7ea33acb393051761b97d742bc2849eee` (8/8 rows verified).
| claim | evidence | conf |
|---|---|---|
| G0 pins: dump sha `7d3294cdf10bc708`, exe sha1 `a889fd11be2fc4cc421fd669dde3eeda93584f90`, 242-insn body, 33 anchors | `evidence/b40_expelhost.txt:7` | V MU1 G0 |
| all 13 calls direct; relation family reached exactly twice (0x53fcb3->551d70 0x2, 0x53fcc4->551cf0 0x100000), each with 4 tight pushes -> f=ARG2 p=ARG1 mode 1 | `:12` | V MU2 G1 |
| count cell init 0; 3 stores == init + store after each `inc eax` (cell reload within 4, `call 0x5ab320` within 20); `test eax,eax / je` epilogue | `:17` | V MU3 G2 |
| filters: unit +0/2/4/0xa/0xe/0x11/0x27, type 0xb, land>=0x60, owner +7, ring 8x4, mask 0xfcffbdff x2, stride 0x34, scales 52/52 (type-word seeded)/304/144 | `:22` | V MU4 G3 |
| exec: ring home + base teleport (nearest-base 0x4e3700 DECLARED oracle, Manhattan; far base listed first loses); ring no-break + fall-through counts 1 unit twice (S8=2); seeds OR; lease cell 0 | `:35-36` | V MU5/MU6/MU9/MU12 G4/G5 |
| M375 parity 0053fcc4/0053fc90; 6 rivals fail; digests twice (dump-row count hashed) | `:39`, `:42`, `:45` | V MU7/MU8/MU11 G6/G7/G8 |

~~~B40

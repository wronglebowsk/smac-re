# NAMED.md `## B95` - ROTATED VERBATIM (byte-exact) by s357 lane b46 (B115 merge headroom rotation)

~~~B95
## B95 (s354-b43, P53, 5/5, 12mut NO-OP MU13) — `sim/drawsched*.py` `python3 -u -m sim.drawsched` -> **`PASS B95: 5/5 gates  digest 4969e47eb6ed5dd7`** (`evidence/b95_draws.txt:34`); mut `evidence/b95_mutate.txt:14`.
| claim | ev | conf |
|---|---|---|
| G0 clock 0x12345678; CRT+LCG 305419896; hook bd3e8ac8332019ce 10 bps; logs b16b8b2d44b1348a/f35dcbda1800b887; traces dc9fea0436b09f97/81f3801123f2cbd5 | `evidence/b95_draws.txt:29` | V MU1 MU2 MU3 MU9 MU12 |
| G1 13 boundary states (incl. ptd/src) + 9 LCG_SEED events (lcg_before key, per-boundary) equal 2 runs | `:30` | V MU4 MU11 |
| G2 12/12 intervals invert+re-derive; all 9 seeds law-checked (boot arg=clock ret 0x5804c7; reseed 9661+round*13 r>=55 ret 0x519d3a) | `:31` | V MU1 MU5 MU8 MU10 MU11 |
| G3 crt/lcg t0..11: 171/9 449/6 529/12 583/11 579/7 745/11 572/5 663/14 620/7 709/5 656/16 816/4 | `:14-25` | V MU6 |
| G4 blob 4969e47eb6ed5dd7 8264B | `:33` | V MU7 |
| OPEN boundaries only; boot+load turn 0; reseed post-state not re-read; TIMEHOOK 2 of 5 seed bps hit; no replay | `:10` | OPEN |

~~~B95

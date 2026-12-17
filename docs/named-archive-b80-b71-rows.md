# NAMED.md `## B71` - ROTATED VERBATIM (byte-exact) by scripts/b80_named_rotate.py (s351 lane b41, B80 headroom rotation)

~~~B71
## B71 (s350-p0, P30, 7/7, 11mut) — second golden runs: generic loader/comparator `sim.goldens` (`sim/goldens.py`). `python3 -u -m sim.goldens` -> **`PASS B71: 7/7 gates`** `b69d138026a14a02` (`evidence/b71_goldens.txt:37`); 11 mutants NO-OP MU12 (`evidence/b71_mutate.txt:13`).
| claim | evidence | conf |
|---|---|---|
| G0 sha16 d58f76dec2609890/c4db56cf3ca9bb7f/f2ee36fe5fabb6cf + headers (seed 915003633/533343815/1230858161, start 2151/18, 2162/19, 2188/26) | `evidence/b71_goldens.txt:14` | V MU1 MU2 |
| G1 structure 0 viol, distinct; G2 comparator identity | `evidence/b71_goldens.txt:17`, `:20` | V MU3 MU9 |
| G3 sav/new timelines 2150/18/1/6 -> 2212 agree; anchors sav@2151 18/1/6, @2162 20/1/6 (nb +1), @2188 23/1/7 (nb -3 uo +1): 3 probes UNMODELED-START fail table gate | `evidence/b71_goldens.txt:23-27` | V MU4 MU5 MU10 |
| G4 scores m294adv 5 (t6 19/18), m292 0 (t1 20/21), m294 0 (t1 23/26); G5 blob; G6 determinism x2 | `evidence/b71_goldens.txt:6,8,10`, `:33`, `:36` | V MU6 MU7 MU8 MU9 MU11 |

~~~B71

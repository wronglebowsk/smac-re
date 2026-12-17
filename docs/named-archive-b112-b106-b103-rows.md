# NAMED.md blocks B106, B103 - ROTATED VERBATIM (byte-exact) by scripts/b112_named_rotate.py (s357-b44)

~~~B106
## B106 (s356-b44, P64, 5/5, 7mut NO-OP MU8) — `sim.lcguse`: six live LCG draw sites byte-decoded. `python3 -u -m sim.lcguse` -> **`PASS B106: 5/5 gates  digest 6be3af3f2bdf58cb`** (`evidence/b106_lcguse.txt:47`; mut `evidence/b106_mutate.txt:9`; rot B55/M314/M343/B26).
| claim | ev | conf |
|---|---|---|
| G0 bytes b106_sites sha16 dcce6143a65b5280; 6/6 call+5->625af1; B101/B102 pins | `:42` | V MU1 MU6 |
| G1 args/range raw push + def-chain: 588577 slot -0x50<-call 0x584640; 519d54 max(0x985af4,100); 5aa212 slot -4+1<-call 0x5a90a0; literals | `evidence/b106_lcguse.txt:17-22,:43` | V MU2 MU7 |
| G2 loops/consumers (per-site rows) + 36 exact body anchors: reject-zero 0x400; switch 22; ring fallback 9; argmax 0..0x58 | `:17-22,:44` | V MU3 |
| G3 per-interval per-site 12x6 == B101 evidence hist 3ceab8711f8105d7/B95/B102; table b077ad705c71e392 | `:24-40,:45` | V MU4 MU6 |
| G4 x2 digest 6be3af3f2bdf58cb 3762 B smac-lcguse/1 | `:46` | V MU5 |
| OPEN static-only; computed bound runtime values; non-live sites | `:11-14` | OPEN |

~~~B106
~~~B103
## B103 (s355-p0, P61, 6/6, 25mut NO-OP MU14) — `sim.regress` drift triage: 11/11 dispositions from frozen B97; rot B65 (`evidence/b103_named_rotate.txt:1`). `python3 -u -m sim.regress` -> **`PASS B103: 6/6 gates  digest 195261c7dac6917b`** (`evidence/b103_drift.txt:80`); mut `evidence/b103_mutate.txt:27`.
| claim | ev | conf |
|---|---|---|
| G0 frozen man+table pins; 9 applied | `evidence/b103_drift.txt:7-8,:73` | V MU1-3 MU9 MU10 |
| G1 classifier 8 + selfchecks 3 green | `evidence/b103_drift.txt:74` | V MU15 |
| G2 11 rows stale6/superseded3/env2/unexp0; digest fbaa5038a83e276e | `evidence/b103_drift.txt:9-21,:75` | V MU4-7 DR* |
| G3 live 43/3/2, digest 6d6346881f2e6c02 | `evidence/b103_drift.txt:71,:76` | V MU3 MU8-10 |
| G4 autosaves 2168..2172!=2208..2212, sig0/17, SE 9a574116c6fb750d | `evidence/b103_drift.txt:77` | V MU11 |
| G5 digest 195261c7dac6917b x2 | `evidence/b103_drift.txt:78-79` | V MU12 MU13 |
| OPEN autosave corpus NOT restored; 3 superseded stay CHANGED | `evidence/b103_drift.txt:12,14,16-18` | OPEN |

~~~B103

# NAMED.md `## B83`/`## B114`/`## B84`/`## B122`/`## B120` - ROTATED VERBATIM (byte-exact) by scripts/b119_named_rotate.py (s358 lane b44, B119 headroom rotation)

~~~B83
## B83 (s352-b44, P41, 7/7, 9mut NO-OP MU10) — RNG law `sim/rng*.py`; `sim.rng` -> **`PASS B83: 7/7 gates  digest 3d66ad0dffa70970`** (`evidence/b83_rng.txt:12`); `evidence/b83_mutate.txt:11`; rot B28+M346 `evidence/b83_named_rotate.txt:2`.
| claim | ev | conf |
|---|---|---|
| G0 anchors+constants 0x343fd/0x269ec3, 0x19660d/0x3c6ef35f | `evidence/b83_rng.txt:5` | V MU1 |
| G1+G2 vectors 41/18467/6334, srand, swap/low16, inverse | `:6-7` | V MU2 MU3 MU5 |
| G3 clock flow + decompiled call-sequence bracket | `:8` | V MU4 |
| G4 live 3613281997/2381211618 ->6 inv 3882359551/3882405436, 35879/40864ms | `:9` | V MU5 |
| G5 policy+save spans(52*119,304*37) lack 0x999fa0/0x92a380; G6 digest 4142 B | `:10-11` | V MU6 MU7 MU8 MU9 |
| OPEN decision args, CRT TLS, 92a380 uses, RNG order, seed replay | `:4` | OPEN |

~~~B83
~~~B114
## B114 (s357-b41, P71, 7/7, 14mut NO-OP MU16) — sim.destroy PASS 7/7 fd8ae4a37bb8affe (`evidence/b114_destroy.txt:32`; `evidence/b114_mutate.txt:16`).
- G1 `evidence/b114_destroy.txt:7` guard pop--/0->FUN_004e4e10 else owner,g18:=0,prev,g7=0x32 [V MU2 MU3 MU13]
- G2 `evidence/b114_destroy.txt:10` FUN_004e4e10 shift-left; RETRACTS B10 [V MU4]
- G3 `evidence/b114_destroy.txt:13` census 15/13 re-read [V MU5 MU15]
- G4 `evidence/b114_destroy.txt:18` 574 rows: 4 transfers, destroy (2166,16,4,5), cede no pop [V MU6 MU7 MU14]
- G5 `evidence/b114_destroy.txt:27` destroy=pop-1 starve; (2174,4,4) resid -1 OPEN [V MU8 MU9]
- G6 `evidence/b114_destroy.txt:31` replay 574/30, pop drift {-1,0,+1} [V MU10 MU11]
~~~B114
~~~B84
## B84 (s352-p0, P42, 7/7, 7mut NO-OP MU8) — bandwork `sim/bandwork.py`. `sim.bandwork` -> **`PASS B84: 7/7 gates  digest 34c1de2152ea57ee`** (`evidence/b84_bandwork.txt:47`).
| claim | ev | conf |
|---|---|---|
| G0 B79 blob 858fc50b0870dd2b 50t n3/2/1 200c sum352 pins | `:34` | V MU1 |
| G1 129 agree/31 in-band/40 out (nb18/20 uo13/20); t31 nb23!=24 | `:36` | V MU2 |
| G2 det year/bases_ours 30/0; n_bases 12/18 uo 17/13; band=var | `:38` | V MU3 |
| G3 worklist #1 n_bases gap79; #2 units_ours gap57 | `:40` | V MU4 |
| G4 synth out rejected at cell; boundary in; clean->one fails | `:42` | V MU5 |
| G5 digest 34c1de2152ea57ee 15338 B; G6 x2 sha 091dd604042cbfa1 | `:44`,`:46` | V MU6 MU7 |
| OPEN band-only, no RNG, t30+ n=1 | `:1` | OPEN |

~~~B84
~~~B122
## B122 (s358-b46, P78, 7/7, 8mut NE MU9) — `sim.uiwalk2` input walk on B115 stack base>report>map via B74 clicks on rendered geom; `python3 -u -m sim.uiwalk2` -> **`PASS B122: 7/7 gates  digest 34440123d7078470`** (`evidence/b122_uiwalk2.txt:26`; `evidence/b122_mutate.txt:10`); rot B101+B113+B112.
- G0 pins+B74 26 [V MU1]; G1 regions 20/22/3 sha 32ae8996/a9a548c0/c0a7afb9 [V MU2]
- G2 stacks 1/2/3 clicks (511,569)->base/cancel GOTO:report, (511,549)->report/cancel GOTO:map [V MU3]
- G3 frames fa069aac/54c9e898/ae6fa2ce back==step [V MU3 MU4]; G4 OFF_PANE/GAP reject, NONE no-op, cross gap [V MU5 MU6]
- G5 strip c01ebe0470e0bbc7 76047B ==B115 x2 [V MU7]; G6 sha 34440123d7078470 smac-uiwalk2/1 [V MU8]; OPEN timing, B93/105/110 inherited

~~~B122
~~~B120
## B120 (s358-p0, P76, 7/7, 10mut NO-OP MU10) — `sim.labels` trace label audit (6 capture-oracled + 2 self-ref invariant traces); `python3 -u -m sim.labels` -> `PASS B120: 7/7 gates  digest e0d8872a6735d759` (blob sha16, `evidence/b120_labels.txt:60`; `evidence/b120_mutate.txt:14`); rot 17 blocks.
- G0 `:6` 8 trace + 2 capture sha16 pins, 30/50 rows [V MU1]
- G1 `:9` per-row years/turns; 2 delta sources; anomalies a [30,32], b [30] [V MU2 MU3]
- G2 `:12` capture series 30t 1dea96bacbd13203 / 50t 7438fa64a98d4f98; 31/51 BOUNDARY [V MU4]
- G3 `:15` flagged: b82a/b/p58a/b [14,28]; p58_50t_a/b [14,28,36,38,40]; m289/b70_50t [] [V MU5 MU6]
- G4 `:18` corrected live [12,15,16,19,25,29] == B111 set; synthetic [V MU7]
- G5 `:21` blob x2 e0d8872a6735d759 9538B; `:58` disk readback body sha16 [V MU8 MU9]
~~~B120

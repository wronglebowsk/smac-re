# NAMED.md block B65 - ROTATED VERBATIM (byte-exact) by scripts/b103_named_rotate.py (s355 lane p0, B103 merge headroom)

~~~B65
## B65 (s349-b44, P24, 7/7, 9mut NO-OP MU9) — `--new` n_bases timeline: B58 start + B59 recorded expansion (`sim/play.py`, `sim/newfound.py`). `python3 -u -m sim.newfound` -> **`PASS B65: 7/7 gates`** `digest 05d26b780c6ecb14` (`evidence/b65_newfound.txt:27`), x2 (`evidence/b65_shell_twice.txt:1-2`); `scripts/b65_mutate.py` -> `RUN PASS 9 mutants, NO-OP MU9` (`evidence/b65_mutate.txt:11`).
| claim | ev | conf |
|---|---|---|
| G0 6 input shas; golden 30 rows 2150->2180 18->23; log 7 FOUND cnt [18..23] + 2 DESTROY cnt [21,24]; POST 23 | `evidence/b65_newfound.txt:5` | V MU1 |
| G1 --new expansion wiring: start 2150/18/pl3/1/6, image 74d0f44ab9b9290b, POST 1be1d97caa11e29d, expansion True; 7 found == recorded at rounds [6,9,18,19,19,22,23] esi 0; 2 destroy cnt [21,24] sites (6,12,48),(6,1,43) rounds [19,29]; final 23, 5 survivors | `evidence/b65_newfound.txt:10` | V MU8 MU2 |
| G2 trace_m289:2-31 n_bases == GOLDEN_NB30 == play.GOLDEN_NB 30/30; --new 30/30 (18 t1-6, t4 18, 23@30); rounds 30-49 23 | `evidence/b65_newfound.txt:14` | V MU3 MU2 |
| G3 SLICE SCORE --new 17 == SCORE_NEW == lead; div turn 18 units_ours 6 vs 5; year/bo/nb 30/30 | `evidence/b65_newfound.txt:17` | V MU4 MU2 MU3 |
| G4 rivals: pod-scan 3 div turn 4 nb 20/18 first found r3; idle 6; dropped 17/30/30; 4 distinct scores | `evidence/b65_newfound.txt:20` | V MU5 MU2 |
| G5 determinism x2 digest 05d26b780c6ecb14 (trace 4549ce44f7dbe3a7); G6 --new == --sav 30-turn obs + streams + start bytes==seed | `evidence/b65_newfound.txt:23`, `:26` | V MU6 MU7 |
| ACCEPT: play --new SLICE SCORE 17 == SCORE_NEW 3->17, n_bases 30/30, B45 9/9 4549ce44f7dbe3a7 | `evidence/b65_play.txt:43`, `:45` | V MU2 |
| OPEN: units_ours t18 = P25/B66 (`evidence/b65_newfound.txt:17`); expansion law/destroy-last = B59 UNMODELED; board pins = P23/B64 | `evidence/b65_newfound.txt:17` | OPEN |

~~~B65

# NAMED.md blocks B63, B60, M291 - ROTATED VERBATIM (byte-exact) by scripts/b68_named_rotate.py (s349-b46)

~~~B63
## B63 (s348-p0, P22, Tier B 7/7, 9 mut NO-OP MU10) — campaign board `sim/board.py`: 30-turn x 4-field sim vs golden table BOTH modes via `sim.play.score` (no new scoring law), first divergence + slice, WORKLIST + `evidence/b63_board.json:1` (`smac-board/1`). `python3 -u -m sim.board` -> **`PASS B63: 7/7 gates`** `digest 0f45f952cd24ddef` (`evidence/b63_board.txt:111`), x2 (`evidence/b63_shell_twice.txt:1-2`); `scripts/b63_mutate.py` -> `RUN PASS 9 mutants, NO-OP MU10` (`evidence/b63_mutate.txt:11`).
| claim | evidence | conf |
|---|---|---|
| G0 B45 pins + golden 30 rows seed 137844099 | `evidence/b63_board.txt:88` | V MU9 |
| G1 --new: 43 mismatched, score 0, div t1 n_bases 23/18 P17/B58; units_ours t18 6/5 P19/B60 | `evidence/b63_board.txt:93` | V MU1 MU2 |
| G2 --sav: 34 mismatched, score 3, t1-3 ok, div t4 n_bases 20/18 P18/B59 | `evidence/b63_board.txt:98` | V MU1 |
| G3 board == sim.play.score (2 modes + 8 fields) + perturbs t11/t6/t18 | `evidence/b63_board.txt:101` | V MU1 |
| G4 worklist: n_bases P17/B58@1, n_bases P18/B59@4, units_ours P19/B60@18 | `evidence/b63_board.txt:104` | V MU2 MU3 MU4 MU7 |
| G5 JSON smac-board/1 round-trip, digest=sha256(blob)[:16] | `evidence/b63_board.txt:107` | V MU4 MU5 MU6 |
| G6 determinism x2, txt 60 rows / 2 MODE / 3 worklist | `evidence/b63_board.txt:110` | V MU4 MU5 MU8 |
| OPEN: reporter only; slice map = declared table; NAMED M304+M306 rotated verbatim | `evidence/b63_mutate.txt:11` | OPEN |

~~~B63
~~~B60
## B60 (s348-b42, P19, 7/7 8mut NO-OP MU8) — human-slot no-orders parity (`sim/humanparity.py`). `python3 -u -m sim.humanparity` -> **`PASS B60: 7/7 gates`** `digest 0a9c8cbc069474af` (`evidence/b60_humanparity.txt:57`); 8/8 (`evidence/b60_mutate.txt:9`).
| claim | evidence | conf |
|---|---|---|
| G0-G1 pins golden/save/alpha/m56; start 2150/18/human 3 base pop 3 head 2 box 5 cc 0 c0 3 f0 3 d0 0; 6 units 5 homed (+0x2e) 1 unhomed; price 9; support rating 0 free 2 -> charge(5)=3==f0 | `evidence/b60_humanparity.txt:7`, `:10` | V MU1 MU2 |
| G2 growth inert: B49 step box 5 cc 0 T 40 -> 0 grows, pop 3 | `evidence/b60_humanparity.txt:13` | V MU3 |
| G3-G4 series == golden 6->3->5 field-for-field: losses r17-19 (unhomed first) -> 3 homed d0 2; builds r23,28 5 apart == ceil(9/2); 0 disband/found/grow | `evidence/b60_humanparity.txt:47`, `:50` | V MU4 MU5 |
| G5 capture audit: mid-turn state_after turns [5,10,15,16,18,26,30]; rises 24,29 + drops 19,20 clean; turn-18 drop corroborated | `evidence/b60_humanparity.txt:53` | V MU6 |
| G6 rivals (units/bases comparator) 23/21/28/27/19 all <30, five distinct scores; digest x2 | `evidence/b60_humanparity.txt:56` | V MU7 MU8 |
| OPEN: combat target rule, produced-unit home +0x2e support-exempt (inferred), SE rating 0, no sim.ai/play wiring | `evidence/b60_humanparity.txt:57` | OPEN |

~~~B60
~~~M291
## M291 - the hub founding SCAN law (s238, 10/10, no box)
FUN_0055f650 scan body 0x5638a9-0x563cb3: candidate ring = tables 0x67850c(dx)/
0x678990(dy), 25 dwords (.rdata): idx0 own tile, 1-8 manhattan-2 diamond, 9-24
manhattan-4, ascending. Eligibility: (byte0 top-3-bits < 3) == [ebp-0x58],
rec byte3 == [ebp-0x34], rec+9 bit 0x20 clear (+ 0x4e3c00 no-go, 0x56391d-57
sub-gates). Score FUN_0046e770 = rec byte2 high nibble (sar 4; 0 when rec+8 bit
0x1000; lazy FUN_005aff90 when 0). Selection: STRICT max (cmp esi,eax, jle
0x563cb3); ties keep the closer entry. DAT_008f0d34 = nearest-location distance
(FUN_004e3620: 9999 sentinel, 152-B list stride, max(dx,dy)-((dx+dy)/2-min+1)/2
map-wrapped); value >= 2*(8-that) bypasses gates 0x94e5a8/0x94eca8. The footing
(dist*10000)/(value+1) REFUTED: no 0x2710 in the 54,483-B body. Fit: scripts/
m291_pod_scan.py - 7/7 recorded sites self-argmax, no-owngate 6/7 (loses fac1
(27,29)), B10 placeholder 0/7, null 0.307 (p 2.6e-4).

~~~M291

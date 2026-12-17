# NAMED.md block B66 - ROTATED VERBATIM (byte-exact) by scripts/b101_named_rotate.py (s355 lane b43, B101 merge headroom)

~~~B66
## B66 (s349-b42, P25, 8/8, 9mut NO-OP MU10) — human-slot units_ours parity BOTH modes (`sim/humanparity.py` `HumanSlot.apply_round` as `sim.ai` `slot_hook` + `sim.play` `human_model_fn`). `sim.humanparity` -> **`PASS B66: 8/8 gates`** `f6d3159e570d500d` (`evidence/b66_humanparity.txt:36`), x2; 9 mutants NO-OP MU10 (`evidence/b66_mutate.txt:11`).
| claim | evidence | conf |
|---|---|---|
| G0-G2 start 2150/18/human3 base (28,42) pop3 head2 box5 cc0 c0 3 f0 3 d0 0, 6 units 5 homed; growth inert | `evidence/b66_humanparity.txt:7`, `:10`, `:13` | V MU1 MU2 MU3 |
| G3 --sav SCORE 30 == SCORE_SAV div None; uo/nb series 30/30 (`:16-17`) and ok at `:18`; G4 --new uo/nb 30/30 (`:21-22`) score 30 == SCORE_NEW div None ok `:23` | `evidence/b66_humanparity.txt:18`, `:23`, `:17`, `:22` | V MU4 MU5 MU6 MU7 |
| G5 50t: 6 complete r23,28,32,37,41,46 + 3 loss r17-19; == B60 standalone; final 9 | `evidence/b66_humanparity.txt:29` | V MU4 MU5 MU6 |
| G6 rivals no-slot 17 / price+1 23 / produced-homed 28 / pod-scan 3 / idle 6; G7 digest | `evidence/b66_humanparity.txt:32`, `:35` | V MU8 MU9 |
| sim.play pins SCORE_SAV 17->30; --sav 30 div None; --new 30 div None (B65 nb closed) | `evidence/b45_play.txt:18`, `:31` | V MU4 MU5 MU6 MU7 |
| B59 still 17 (FOUND_SCORE); regress b45m 15/15, b66m 9/9, b59m 8/8, b53m 10/10, b58m 9/9, b65m 9/9, b67m 11/11, 5 accepts PASS | `evidence/b66_regress.txt:3`, `:4`, `:6`, `:8`, `:10`, `:12`, `:14`, `:16`, `:18`, `:20`, `:22`, `:24`, `:26` | V MU4 MU8 |
| OPEN: loss target; produced +0x2e exempt; SE 0; price 9 parsed | `:29` | OPEN |

~~~B66

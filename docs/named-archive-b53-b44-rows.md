# NAMED.md block B44 - ROTATED VERBATIM (byte-exact) by scripts/b53_named_rotate4.py (s347, B53 merge headroom)

~~~B44
## B44 (s346, BUILD 9/9, 10 mutants: 9 killers + NO-OP MU10; every gate G0-G8 has a killer) — AI turn loop: 50 headless turns, no player input (`sim/ai.py`). `python3 -u -m sim.ai` -> **`PASS B44: 9/9`** `4c5edb1a92011258` (`evidence/b44_ai.txt:44`), digest twice (`:42`); harness 10/10 (`evidence/b44_mutate.txt:11`).
| claim | evidence | conf |
|---|---|---|
| ACCEPT `python3 -u -m sim.ai` PASS B44 9/9 digest 4c5edb1a92011258 (`evidence/b44_ai.txt:44`); harness 10/10 (`evidence/b44_mutate.txt:11`) | `evidence/b44_ai.txt:44` | ACCEPT |
| round walk: m30 trace 67/67 via sim.turn; 50 presses 2150->2200, all 8 slots each round | `:11` | V MU8 G1 |
| human idle: slot 3 zero actions, 6 AI factions act (per-faction table) | `:23` | V MU4 G2 |
| expansion: 6 founds esi==0 from Colony Pods, ledger count-strict; m289 golden 7/7 self-argmax pre-op counts [18,19,20,20,21,22,23] ledger 18->23; founder sig {1,3,6,7,26} | `:27` | V MU1/MU6 G3 |
| build: m56 r0 arrival (29,42,2,3,0) only; no-income rival 0; 52 completions gate+pay+pop+52-B record; price 9 parsed / 8 alpha | `:31` | V MU2/MU7 G4 |
| research: M99 accrual into +0x3c8 vs +0x3d0; 6 discoveries iff thr>=0 and acc>=thr, acc zeroed | `:34` | V MU3 G5 |
| economy: energy_next = max(0, before+gross-upkeep) on 400 rows; energy0 from block A +0x220 | `:37` | V MU5 G6 |

~~~B44

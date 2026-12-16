# NAMED.md blocks B51, B49 - ROTATED VERBATIM (byte-exact) by scripts/b53_named_rotate2.py (s347, B53 merge headroom)

~~~B51
## B51 (s346-b44, P11, 7/7, 12 mutants NO-OP MU12) — diplomacy action layer (`sim/diplo.py`): one stateful pair A 0x94d448 / B 0x94d468 / cell 0x94d4c8 wiring B36-B40. `python3 -u -m sim.diplo` -> **`PASS B51: 7/7 gates`** `digest 5ead80dcdc5f76f7` (`evidence/b51_diplo.txt:19`); 12/12 (`evidence/b51_mutate.txt:13`).
| claim | evidence | conf |
|---|---|---|
| G0 offsets/mask pins + pair independence | `evidence/b51_diplo.txt:3` | V MU1 |
| G1 B36 16-event transcript replay on A, pre-state+order+symmetric | `evidence/b51_diplo.txt:5` | V MU2 MU3 |
| G2 B39 API + peace-host vectors parsed from the recorded line | `evidence/b51_diplo.txt:9` | V MU4 MU5 MU6 |
| G3 B37 lease trace t29/30/40, expiry [79], digest a068538690fbe406 | `evidence/b51_diplo.txt:11` | V MU7 MU10 |
| G4 B40 11 expel scenarios S1-S10 (S9 0x42/0x100010) | `evidence/b51_diplo.txt:13` | V MU8 MU9 |
| G5 integrated ladder+lease+host+expel+expiry | `evidence/b51_diplo.txt:16` | V MU2 MU3 MU5 MU7 MU8 MU9 MU10 |
| G6 anchors twice a166da49b8da057e + recorded vectors | `evidence/b51_diplo.txt:18` | V MU11 |
| OPEN: caller policy, B nouns, tick cadence, expel caller, save/UI/AI | `evidence/b51_diplo.txt:19` | OPEN |
| ACCEPT digest 5ead80dcdc5f76f7; 12/12 NO-OP MU12 (`scripts/b51_mutate.py`) | `evidence/b51_mutate.txt:13` | V MU1-MU11 |

~~~B51
~~~B49
## B49 (s346-b42, BUILD 7/7, 10 mutants: 9 killers + NO-OP MU8, every gate G0-G6 killed) — population growth: nutrient box +0x3c, threshold factor*(pop+1), caps 7/14, +7 countdown (`sim/growth.py`). `python3 -u -m sim.growth` -> **`PASS B49: 7/7`** `edd7dba239cd5db7` (`evidence/b49_growth.txt:11`), digest twice (`:8-9`); harness 10/10 (`evidence/b49_mutate.txt:11`).
| claim | evidence | conf |
|---|---|---|
| G0 alpha RULES 2/10/7/14, SOCGROWTH 10, DIFF 6 | `evidence/b49_growth.txt:1` | V MU1 |
| G1 live store 40 pop7 factor10 (T=80); shape; clamps; difficulty 1->9 0->8 | `:2` | V MU2/MU10 |
| G2 box += cc: live 40->37->34->31 cc-3; pairs 92/104 | `:3` | V MU3 |
| G3 chain 116 pairs: 6 growths box>=9*(pop+1), box_new==cc_new | `:4` | V MU4 |
| G4 +7 tick (recorded prev!=owner): Court 16..12, Morgan 39..35, Virgin Soil 3..0 | `:5` | V MU5 |
| G5 capture 0x32 (disasm 4f3a89); tick CF parsed; prev==owner 20->18 | `:6` | V MU5/MU6 |
| G6 caps 7/14+24/25; PE pop 7 refused; cap store 37 | `:7` | V MU3/MU7/MU9 |

~~~B49

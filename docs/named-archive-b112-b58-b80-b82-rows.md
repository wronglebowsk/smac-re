# NAMED.md blocks B58, B80, B82 - ROTATED VERBATIM (byte-exact) by scripts/b112_named_rotate4.py (s357-b44)

~~~B58
## B58 (s348-b41, P17, 7/7, 9mut NO-OP MU9) — start parity: `--new` at m289 turn-0 (`sim/startparity.py`). ACCEPT `sim.startparity` -> **`PASS B58: 7/7 gates`** `digest c3d0bb8416f0f16f` (`evidence/b58_startparity.txt:26`), 9/9 (`evidence/b58_mutate.txt:11`); play 3 (`evidence/b45_play.txt:44`), pipe (`evidence/b53_pipeline.txt:77`).
| claim | evidence | conf |
|---|---|---|
| G0-G2 pins; hdr 2150/18/3/1/6, t1 2151/18/1/6 == seed/PRE 18 | `evidence/b58_startparity.txt:5`, `:8`, `:11` | V MU1 MU2 MU3 |
| G3 POST 23 == PRE 18 + 7F - 2D, 5 surv, 77d48caeb9fe3213; G4 start==seed bytes 74d0f44ab9b9290b, +5x304B | `evidence/b58_startparity.txt:14`, `:17` | V MU4 MU5 |
| G5 t1 18/1/6, score 3 (t4 nb 20!=18), POST rival 0; G6 digest x2 | `evidence/b58_startparity.txt:20`, `:23` | V MU6 MU7 MU8 |
| RATCHET SCORE_NEW 0->3, BASELINE 0->3; shift reddens | `evidence/b45_play.txt:17`, `evidence/b53_pipeline.txt:73` | V MU7 |
| OPEN: POST end-state; founder replay B59; seed header-only | `evidence/b58_startparity.txt:25` | OPEN |

~~~B58
~~~B80
## B80 (s351-b41, P39, 8/8, 12mut NO-OP MU12) — mid-run SAV save/reload (`sim/savemid.py`, `sim/savemidcore.py`; `savewriter.build_image` +`unit_records=`). `python3 -u -m sim.savemid` -> **`PASS B80: 8/8 gates  digest 33e0d9c0c51a0d90`** (`evidence/b80_savemid.txt:26`); 12mut NO-OP MU12 (`evidence/b80_mutate.txt:14`); rot B71 (`evidence/b80_named_rotate.txt:2`).
| claim | ev | conf |
|---|---|---|
| G0 pins; G1 live @20 y2170 nb22 nu116 uo3 | `evidence/b80_savemid.txt:3`, `:7` | V MU1 MU2 |
| G2 re-parse field-for-field | `evidence/b80_savemid.txt:10` | V MU3 MU4 MU5 MU6 |
| G3 reload==live; G4 continue 33e0d9c0c51a0d90 | `evidence/b80_savemid.txt:13-16` | V MU7 MU8 |
| G5 controls; G6 mid 54620cfe5c38e7a0 x2; G7 SCORE 30 | `evidence/b80_savemid.txt:19-25` | V MU9 MU10 MU11 |
| OPEN: loop-read fields only; expansion re-installed; trace re-attached | `evidence/b80_savemid.txt:4` | OPEN |

~~~B80
~~~B82
## B82 (s346-b43, P40, 5/5, 8mut NO-OP MU9) — seed-pin recording (`sim/seedpin*.py`). **`PASS B82: 5/5 gates  digest 24aa5a033cd060ac`** (`evidence/b82_seedpin.txt:29`), 8mut NO-OP MU9 (`evidence/b82_mutate.txt:10`); rot M302+B33 (`evidence/b82_named_rotate.txt:3`).
| claim | ev | conf |
|---|---|---|
| G0 forced 0x12345678 (305419896) sites 5804b6/5804c1/5b0a01; CRT srand+LCG 0x999fa0 305419896; traces e4bf6767cc3168ec/f31ddcfcd3f649be | `evidence/b82_seedpin.txt:15`, `evidence/b82_gdb_a.log:38-43`, `evidence/b82_hook.gdb:16` | V MU1 MU2 MU3 |
| G1 2 launches (seeds 1018183755/327814152) 30/30 rows equal; probe | `evidence/b82_seedpin.txt:19` | V MU4 |
| G2 identity 30; 4 perts; drop/extra | `evidence/b82_seedpin.txt:22` | V MU5 MU8 |
| G3 sim 6/30 both modes t7 nb 19!=18; m289 30/30 pins 30 | `evidence/b82_seedpin.txt:25` | V MU6 |
| G4 digest 24aa5a033cd060ac, 7652 B pin | `evidence/b82_seedpin.txt:27` | V MU7 |
| OPEN new sample; t/dt/handled/screens excluded; 11109 unforced | `evidence/b82_seedpin.txt:9` | OPEN |

~~~B82

# NAMED.md `## B68` - ROTATED VERBATIM (byte-exact) by scripts/b73_named_rotate.py (s350 lane b41, B73 headroom rotation)

~~~B68
## B68 (s349-b46, P27, Tier B 7/7, 12 mutants NO-OP MU13) — UI in-game HUD step (`sim/hud.py` + `sim/uiwalk.py` over `sim/uiflow.py`). `python3 -u -m sim.uiwalk` -> **`PASS B68: 7/7 gates`** `digest ddc72b9598435a01` (`evidence/b68_uiwalk.txt:15`); 12/12 NO-OP MU13 (`evidence/b68_mutate.txt:14`).
| claim | evidence | conf |
|---|---|---|
| G0 pins 1357 panes; Icons.pcx 800x600 sha16 e1e7e213717bb350; fixtures 800x600 sha16 printed; 5 HUD panes Script.txt props/caption/text_lines; HUD_BUTTONS/RECTS/ROUTES agree; HUD_BAR (548,592); TC band (380,450) cy 416; 2101/11; plans 17+9=26 | `evidence/b68_uiwalk.txt:8` | V MU6 MU9 |
| G1 26/26 coordinate hits, B62 15-screen path unchanged, HUD seq ->STATUSLABS->STATUSENERGY->STATUSCOMM->ENDYOURTURN->FINISHINGTURN->INGAME_HUD, faction 2 UNIV, toggle 3, turn 2 year 2102 | `evidence/b68_uiwalk.txt:9` | V MU5 MU9 MU11 |
| G2 transcript 29 lines disk==mem sha pinned, replay 26/26; tampered step1 coord/target fail step1, HUD step18 fail step18 | `evidence/b68_uiwalk.txt:10` | V MU1 MU7 |
| G3 21 fresh PNGs (14 1280x768 + 7 HUD 800x600) 21/21 unique combined sha; G5 INGAME_HUD sha + T1 rows + disk==render + icon sha + bar/top diff 1.000 + tc_cy 416 + fixtures bright bar/TC | `evidence/b68_uiwalk.txt:11,13` | V MU2 MU3 MU8 MU12 |
| G4 controls trunc/rival/outside/HUD NOOP, TC band-offset y440 NOOP, ENERGY chip, FINISHINGTURN ok/cancel no-advance then ok advance | `evidence/b68_uiwalk.txt:12` | V MU4 MU12 |
| G6 determinism content digest 70be6cfa5bb0caeb x2; ACCEPT digest ddc72b9598435a01 | `evidence/b68_uiwalk.txt:14-15` | V MU10 |
| OPEN UNMODELED: HUD chrome rects declared (MENU/COMMLINK/HQ/status chips); Icons.pcx base only; PIL font; $subst raw; local turn counter not sim.play | `evidence/b68_uiwalk.txt:8` | OPEN |
~~~B68

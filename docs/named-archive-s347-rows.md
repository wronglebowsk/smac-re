# NAMED.md block B46 - ROTATED VERBATIM (byte-exact) by scripts/b55_named_rotate.py (s347 lane B46 close)

~~~B46
## B46 (s346, BUILD Tier B 8/8, no V rows) — UI skeleton: `sim/ui.py` routes the Script.txt pane corpus -> main menu -> new-game setup screen with decoded PCX/FLIC/CVR, headless render. `python3 -u -m sim.ui --shot` -> **`PASS B46: 8/8 gates`** `2aadba087d2ed01d` (`evidence/b46_ui.txt:32`), writes a 1280x768 PNG, 104,671 colors, deterministic, gate row `evidence/b46_ui.txt:31`); discriminating rival mutant `scripts/b46_mutate.py` 2/2 incl. NO-OP (`evidence/b46_mutate.txt:2`), MU1 fails G6 (`evidence/b46_mutate.txt:3`).
| claim | evidence | conf |
|---|---|---|
| corpus 1,357 panes, ids upper, kinds in {caption,directive,itemlist,button,listbox} | `evidence/b46_ui.txt:9` | B G0 |
| TOPMENU itemlist == 7 recorded items; 10 setup-chain captions exact | `evidence/b46_ui.txt:10`, `evidence/b46_ui.txt:11` | B G1-G2 |
| PCX openinga/monzoom2 1024x768 P+palette via Pillow | `evidence/b46_ui.txt:21`, `evidence/b46_ui.txt:22` | B G3 |
| turn.flc 4,473 B 233x23 **20 frames** @128, sizes 1081+5x196+[132,120]+4x196+[120,132]+5x196+16 tile EOF; frame0 sha16 ddf0b9bc6b8b7dc1 (corrects skill 18x196 arithmetic) | `evidence/b46_ui.txt:23`, `evidence/b46_ui.txt:24` | B G4 |
| Ni.cvr v10.1 scene ACNISL.MAX 5/5 objs 12 frames pile01 22,550 voxels 149 colors | `evidence/b46_ui.txt:25` | B G5 |
| routes SCENARIO/LOADGAME/MULTIMENU/WORLDSIZE exist; SCENARIO->MAPMENU rival fails (MU1) | `evidence/b46_ui.txt:26`, `evidence/b46_ui.txt:30` | B G6 |

~~~B46

# NAMED.md `## B74` - ROTATED VERBATIM (byte-exact) by scripts/b78_named_rotate.py (s351 lane b46, B78 headroom rotation)

~~~B74
## B74 (s350-b46, P33, Tier B 6/6, 6 mutants NO-OP MU7) — UI click dispatch (`sim/uiinput.py` over B68 `sim.uiflow` models from `script_parsed.json`). `python3 -u -m sim.uiinput` -> **`PASS B74: 6/6 gates`** `digest c3443ba32d057216` (`evidence/b74_uiinput.txt:13`); 6 mutants NO-OP MU7 (`evidence/b74_mutate.txt:8`).
| claim | evidence | conf |
|---|---|---|
| G0 pins 1357 panes, 20 screens, 115 regions, per-screen counts (TOPMENU 7, FACTION 12, INGAME_HUD 4), table sha 6095c89db236b367, rects inside pane + per-screen disjoint | `evidence/b74_uiinput.txt:7` | V MU1 MU3 MU5 |
| G1 26/26 path clicks resolve to one region (plan_region 26/26), log match 26, action relation 26/26, ctl_match 26/26 == direct UI.click control, TOPMENU->FACTION->INGAME_HUD, final INGAME_HUD faction 2 UNIV toggle 3 turn 2 year 2102 | `evidence/b74_uiinput.txt:8` | V MU3 |
| G2 26 region-name + 26 action-code pins (TOPMENU/item:0 START GAME; FACTION/listbox:2 UNIV; INGAME_HUD/button:TURN COMPLETE); 26-step dispatch transcript | `evidence/b74_uiinput.txt:9`, `evidence/b74_uiinput_path.txt:3` | V MU2 MU3 |
| G3 off-pane rejected: outside screen/pane OFF_PANE, pane padding/adjacent-chip gap GAP, state+log unchanged, raw click NOOP | `evidence/b74_uiinput.txt:10` | V MU4 MU5 |
| G4 115 region centres+inner corners resolve own region; step-8 lattice sweep over full 800x600 screen 0 overlaps; region areas <= pane area | `evidence/b74_uiinput.txt:11` | V MU5 |
| G5 determinism content digest 45267ddb7c5eca09 x2; ACCEPT digest c3443ba32d057216 | `evidence/b74_uiinput.txt:12-13` | V MU6 |
| OPEN UNMODELED: pure coordinate->region mapping; widget rows only; un-routed panes action NONE; off-pane no feedback; UI not wired into sim.play | `evidence/b74_uiinput.txt:7` | OPEN |

~~~B74

# NAMED.md blocks B55 + B59 - ROTATED VERBATIM (byte-exact) by scripts/b109_named_rotate.py (s356 lane b41, B109 merge headroom rotation)

~~~B55
## B55 (s347-b46, P14, Tier B 7/7, 12 mutants NO-OP MU13) — UI pane-flow: headless event dispatch over `script_parsed.json` panes/geometry (`sim/uiflow.py`). `python3 -u -m sim.uiflow` -> **`PASS B55: 7/7 gates`** `digest 9693c58b6cc92f6a` (`evidence/b55_uiflow.txt:51`), on-disk PNG 1280x768 sha256 `ca0fe8ba0d7f34ed0e27149b8694dcb2be09209dc378cf7aac3fe32d11dbe531` (`evidence/b55_uiflow.txt:49`); `python3 -u scripts/b55_mutate.py` 12/12 NO-OP MU13 (`evidence/b55_mutate.txt:14`).
| claim | evidence | conf |
|---|---|---|
| G0 corpus 1,357 panes; 19 reachable routed; every target exists | `evidence/b55_uiflow.txt:8` | V MU1 |
| G1 hit-test on all 19 panes: row/lb/button centers, header/outside NO-OP, ROW_H=20, disjoint | `evidence/b55_uiflow.txt:10`, `:11-12` | V MU2 MU3 |
| G2 exe/alpha parity: 6 literals ascending + `FUN_005b2970();` call; model edges; alpha WORLDSIZE/DIFF/FACTIONS | `evidence/b55_uiflow.txt:13-16` | V MU4 MU5 MU8 |
| G3 coverage + rivals refused + 114-widget coord sweep lands declared targets; listbox select used | `evidence/b55_uiflow.txt:36`, `:39` | V MU1 MU6 MU7 |
| G4 coordinate walk TOPMENU>MAPMENU>6 worldgen>DIFFICULTY>USERULES>FACTION>PLANETFALL>NEWBASE>INGAME_HUD | `evidence/b55_uiflow.txt:41-42` | V MU5 MU8 |
| G5 branches/cancels/QUICK START bypass/NO-OP | `evidence/b55_uiflow.txt:43-48` | V MU3 MU5 MU6 MU7 MU8 MU9 MU10 |
| G6 on-disk PNG bytes hashed == pinned sha256, deterministic vs 2 renders | `evidence/b55_uiflow.txt:49` | V MU11 MU12 |
| OPEN: widget coords, chrome OK/Cancel, worldgen order after WORLDSIZE, cancel targets, GENDER/NAME not on exe chain | `evidence/b55_uiflow.txt:51` | OPEN |

~~~B55
~~~B59
## B59 (s348-b44, P18, 7/7, 8 mut NO-OP MU8) — AI founding/expansion parity: B44 loop applies the recorded m289 FOUND/DESTROY stream on the derived schedule (`sim/foundparity.py`, `sim/ai.py` hook). `sim.foundparity` -> **`PASS B59: 7/7 gates`** `digest 4b67bf7f27584b61` (`evidence/b59_foundparity.txt:28` x2 `:23`); 8/8 `evidence/b59_mutate.txt:9`; `sim.play --sav` SCORE 17 (`evidence/b59_play.txt:28`).
| claim | evidence | conf |
|---|---|---|
| G0 pins; 30 rows 2150/18->2180/23; log 7 FOUND cnt 18..23 + 2 DESTROY 21,24; POST 23 | `:4` | V MU1 |
| G1 K=11; earliest rounds 6,9,18,19(3),22,23,29; pref[k(t)]==GOLDEN_NB 30/30 | `:7` | V MU2 |
| G2 7 founds == recorded order; 2 destroys tail (6,12,48),(6,1,43); esi 0; POST 23 | `:12` | V MU3 MU4 |
| G3 nb == GOLDEN_NB 30/30; first found round 6 not 3; turn 4 nb 18 (was 20) | `:16` | V MU4 |
| G4 SCORE 17 == leading 17 == SCORE_SAV; div t18 units_ours (B60) | `:20` | V MU4 MU5 |
| G5 det x2; G6 rivals pod-scan 3, no-destroy 19/30 end 25, idle 6 | `:23`, `:26` | V MU6 MU7 |
| ACCEPT 7/7, 8/8 NO-OP MU8; sim.play --sav 17 (`:28`), PASS B45 9/9 (`:45`) | `evidence/b59_mutate.txt:9`, `evidence/b59_play.txt:28`, `:45` | V MU1-MU8 |

~~~B59

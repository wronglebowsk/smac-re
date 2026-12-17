# Session notes archive — sessions 349-350

Rotated out of `SESSION_NOTES.md` by `scripts/session_rotate.py` to keep the hot
file readable in one context window. Same evidence file paths apply.

Older sessions: `docs/sessions/sessions-348-349.md` — the hot file cites only THIS archive, so
the chain onward lives here; without this line the older archives are orphans (s292).

## Session 349-b43 — B69: combat law against a recorded live fight

- `sim/combatrecord.py` + `scripts/b69_mutate.py`; `python3 -u -m sim.combatrecord` -> `PASS B69: 5/5 gates  digest 5867277359c94474` (`evidence/b69_combatrecord.txt:17`); 9 mutants NO-OP MU9 (`evidence/b69_mutate.txt:10`).
- Live capture (local Wine `~/.wine-smac32`, Xvfb :99): `m54b_clean.SAV`, gdb 17.1 `-batch` on `FUN_00502cd0` entry 0x502cd0 + round compare 0x504f6e, `scripts/smac_play.py --turns 22 --no-orders --no-verify --tag b69r2`; capture `evidence/b69_gdbraw.txt` (55 fights / 689 rounds / 264 odds-only a6=0 / 18 design rows; run traces untracked). gdb detached, no terran.exe left.
- Proves: rA>rD -> defender damaged else attacker, struck byte +1 (689/689 rounds); per-hit dmg == `combat.hit_damage` (25 psi fights, 173 psi hits, reactor 1); maxHP == 10*clamp(reactor,1,3), death at damage == maxHP (47 valid); winner damage persists (18 start nonzero); `combat.resolve` replays winner/rounds/damage 47/47; base strength exact live A 8/47, D 17/47.
- Excluded: 7 design-slot-65/324/325 fights, 1 retreat. OPEN: caller modifiers (e.g. Mind Worms psi A 672->420 = (SE+8)/16 at SE=2), all reactor 1, PRNG.
- NAMED headroom (B68 merge left origin 249,791 B): rotated settled `## B40` (1640 B) and `## M262-M266` (3789 B) VERBATIM via `scripts/b69_named_rotate{,2}.py` (`--verify` PASS; `docs/named-archive-b69-{b40,m262-m266}-rows.md`); NAMED now 247,187 B.
- Review fixes: G0 now pins capture sha16 0d837676bce64596 + the 5-line provenance header; G1 counts ties (2 live tie rounds -> defender); G2 pins psi_hits 173 and startnz 18 and checks maxHP over all 15 named design rows (design 7 plan 0x0c -> 1); ExactRng raises on exhaustion and G3 asserts exact roll consumption; `evidence/b69_named_rotate{,2}.txt` hold the rotation verify outputs.
- Pitfall: gdb was absent on the gateway host (apt gdb 17.1). NEXT: P28 DONE; track_mode -> next READY slice.

## Session 349-b42 — B66: human-slot units_ours parity in BOTH modes

- **PICK**: P25/B66 READY; branch `milestone/b66`; spine §B66 first.
- **ACCEPT**: `python3 -u -m sim.humanparity` -> `PASS B66: 8/8 gates  digest f6d3159e570d500d` (`evidence/b66_humanparity.txt:36`), x2; `python3 -u scripts/b66_mutate.py` -> `RUN PASS 9 mutants, NO-OP MU10` (`evidence/b66_mutate.txt:11`). `python3 -u -m sim.play --new --turns 50 --seed 137844099` -> `PASS B45: 9/9 gates  digest 953df090e2ab3b41` (`evidence/b45_play.txt:48`), SCORE 30 (`:18`, `:20`).
- **MODEL**: `sim/humanparity.py` `HumanSlot.apply_round` = B60 law in the loop (charge, d0, queue head 2 + `production.visit` price 9 -> 52-B rec (28,42), losses r17-19 unhomed); emits `complete`/`loss` (50t: 6 complete r23,28,32,37,41,46 + 3 loss r17-19; final 9). `sim/ai.py` `slot_hook` (B67 owns `human_hook`; default 4c5edb1a92011258); `sim/play.py` `human_model_fn` both modes.
- **PINS**: SCORE_SAV/SCORE_NEW -> 30; rivals NO_HUMAN 17, PRICE1 23, PRODHOM 28, DROPPED 30. `foundparity.FOUND_SCORE` 17 + expansion-only uo==6; `pipeline.BASELINE` 17; `startparity` G5 30; `newfound` G3 30/None + no-slot rival; `orderplay` pins to merged traces (953df090e2ab3b41 / cacf0e33cf43875d, ANCHOR 42777f9416aea1db); b45 MU5/MU6 anchors updated.
- **REGRESS** (`evidence/b66_regress.txt:1-26`): B59 7/7 4b67bf7f27584b61, B58 7/7 953df090e2ab3b41, B53 8/8 e29afba1c1377442, B65 7/7 7d8e2f6c7f85c3d9, B67 7/7 e7b1f713f964c02d; b45m 15/15, b66m 9/9, b59m 8/8, b53m 10/10, b58m 9/9, b65m 9/9, b67m 11/11.
- **NAMED**: rotated B56 + M292 verbatim to `docs/named-archive-s349-b66-rows.md` via `scripts/b66_named_rotate.py` (verify `evidence/b66_named_rotate.txt:1-3`); NAMED 249,994 B.
- **REVIEW #464 (head 8fd635e)**: G3 --new perturb check; pipeline G6 label; humanparity guard; B56/M292 verify emitted; NAMED cites split.
- **UNMODELED**: loss attribution, produced +0x2e exempt (inferred), SE rating, price table, c0.
- **NEXT**: P25 DONE; next fire picks the next READY slice on origin/main.

## Session 350 — round 5 prep: beyond the 30-turn golden (queue P29-P34)

- s349 outcome: 6 merged PRs (#460-#465) — B64 board live re-pin (PASS 1069dfa3c5a25bd6), B65 --new
  n_bases timeline (7d8e2f6c7f85c3d9), B66 human-slot units_ours both modes (f6d3159e570d500d), B67
  human order injection --orders-file (e7b1f713f964c02d), B68 UI HUD step (18 PNGs), B69 combat law vs
  live recorded fight (5867277359c94474). SLICE SCORE: --new 30, --sav 30 — all 30 recorded turns x 4
  observables equal the golden in both modes (evidence/b45_play.txt:18 and :31; pins sim/play.py:68,70).
- s350 prep queue (rungs B70-B75): P29/B70 golden-50 recording past turn 30 (box n100, trace pinned,
  50-turn score); P30/B71 `sim.goldens` comparator for the secondary recorded traces (m294adv 37t from
  2151/18 bases seed 915003633; m292 26t 2162/19 bases; m294 24t 2188/26 bases); P31/B72 orders batch 2
  (construction/founding); P32/B73 `sim.playcli` scripted end-to-end loop; P33/B74 `sim.uiinput` click
  dispatch; P34/B75 mid-run checkpoint/resume determinism.

## Session 350-b46 — B74: UI click dispatch over B68 pane geometry

- **PICK**: P33/B74 READY on origin/main; branch `milestone/b74`; spine §B74 first.
- **ACCEPT**: `python3 -u -m sim.uiinput` -> `PASS B74: 6/6 gates  digest c3443ba32d057216` (`evidence/b74_uiinput.txt:13`), x2; `python3 -u scripts/b74_mutate.py` -> `RUN PASS 6 mutants, NO-OP MU7` (`evidence/b74_mutate.txt:8`). Path transcript 26 steps `evidence/b74_uiinput_path.txt:3-28`.
- **MODEL**: `sim/uiinput.py` builds a region table per current screen from the B68 `sim.uiflow` models (`script_parsed.json` props geometry / `hud_pane_model` / `build_hud_model`): name `<PANE>/<kind>:<ident>` (labels START GAME, UNIV, TURN COMPLETE), rect, route action (`GOTO:`/`TERMINAL:`/`TOGGLE:`/`SELECT:`/`NONE`). `resolve(ui,x,y)` counts containing regions: 1 -> dispatch through `uiflow.UI.click` and assert log kind/ident; 0 -> REJECT OFF_PANE (outside screen/pane rect) or GAP (pane padding). 26-step path reuses `uiwalk.TOTAL_PLAN` at rect centres.
- **GATES**: G0 1357 panes, 20 screens, 115 regions, counts (TOPMENU 7, FACTION 12, INGAME_HUD 4), table sha `6095c89db236b367`, per-screen disjoint+inside (`:7`); G1 26/26 resolved, log_match 26, plan_region 26/26, action_rel 26/26, ctl_match 26/26, state==direct-click control, faction 2 UNIV (`:8`); G2 26 name + 26 action pins (`:9`); G3 5 off-pane rejects + HUD chip gap, state/log unchanged, raw NOOP (`:10`); G4 centres+corners 115, full-800x600 lattice step 8 0 overlaps (`:11`); G5 digest `45267ddb7c5eca09` x2 (`:12`).
- **REVIEW #467 fixes**: G4 sweep now covers the whole 0,0,800,600 screen (window printed) as prose says; G1 asserts region==plan expected widget (`plan_region`) and per-step control click result (`ctl_match`), state line prints faction name UNIV; G0 disjoint wording scoped per screen; removed dead n0 in G3; control replay tolerates MISS steps. Digest `1f30ff65206a1844` -> `c3443ba32d057216`.
- **UNMODELED**: pure coordinate->region mapping; widget rows only (no hot zones/scrollbars); un-routed panes action NONE; off-pane no feedback; UI not wired into `sim.play`. No box.
- **NEXT**: P33 DONE; next fire picks the next READY slice on origin/main.

## Session 350-b41 — B73: scripted end-to-end play CLI

- **PICK**: P32/B73 READY on origin/main; branch `milestone/b73`; spine §B73 first. No box/proc/gdb.
- **ACCEPT**: `python3 -u -m sim.playcli` -> `PASS B73: 6/6 gates  digest 73128ed88c67f8ad` (`evidence/b73_playcli.txt:22`), x2; `python3 -u scripts/b73_mutate.py` -> `RUN PASS 7 mutants, NO-OP MU7` (`evidence/b73_mutate.txt:8`): MU1 G0; MU2 G1; MU3 G2-G4; MU4 G3; MU5 G4; MU6 G5.
- **MODEL**: `sim/playcli.py`: `--plan F --turns N --out state.json [--save-image img.SAV]` calls `sim.play.play("new", plan=plan)` (B67 HumanOrders -> sim.orders.OrderUnit at the human press in the B44 loop) and writes `smac-playcli-state/1` (trace_digest, start, hud, per_turn, human orders/execs/units, final, plan sha); prints `HUD year=.. turn=.. player=.. bases=.. bases_ours=.. units=.. units_ours=.. energy=.. techs=..` + `HUD2 totals ...`; `--save-image` = B8 `build_image` over the start bytes with modeled year/cur/tf + moved surviving human x/y.
- **NUMBERS**: no-plan CLI 50t trace_digest 953df090e2ab3b41 == `sim.play --new` == B66 pin (`evidence/b73_playcli.txt:8`), state digest b7f2232f4c8f02f4 x2; plan fixture `evidence/b73_plan.json` (sha 515732d2f8a128cd, 3 orders) 6t: 3 human_order (cids [0,3,7], bytes [0x18,4,0x18]) + 8 human_exec, cid0 -> (34,42) t1, cid7 -> (22,42) t2, cid3 terraform complete t3 0x101003->0x109003, state digest d1381b300aba68a5 x2; HUD 50t: year 2200 bases 23/1 units 122/9 energy 119 techs 0; plan 6t: 2156, 18/1, 118/6, 75, 0; save image 242,539 B sha 20a00dcdb1f8359b x2, 3 diff bytes in modeled spans; invalid plans (parity, unit, mode) rejected PlanError (`:11`).
- **UNMODELED**: UI issuer; human home/morale/combat; save image passes through grid/bases/grown-lost units/block-A energy (only header + moved human x/y modeled); HUD text not rendered panes; AI ignores human positions; seed header-only.
- **NEXT**: P32 DONE; next READY slice on origin/main.

## Session 350-b42 — B72: orders batch 2 (construction/founding/crawler on map+base records)

- **ACCEPT**: `python3 -u -m sim.orders2` -> `PASS B72: 6/6 gates  digest e3c5f704d867e175` (`evidence/b72_orders2.txt:51`); `python3 -u scripts/b72_mutate.py` -> `RUN PASS 15 mutants, NO-OP MU15` (`evidence/b72_mutate.txt:16`).
- **CONSTRUCTION (G1/G2)**: alpha `#TERRAIN` 20 rows -> byte mode+4, B47 ladder +2/round, thr 2*work_units, SET/CLR, elev +/-1; 20-row effect table pinned (`:13`, digest b360b3fa608de168) + 9 tile thresholds. Cost `(|elev-3|+2)^2` = 9/16/25 (m35v2 9; m38a 16, debit 40->31/31->15); only modes 16/17 pay, non-pay 0/2/3/4/5/6/9 debit 0 (`:19`); tech gates (m40a/m42n TECHFAIL); remaps 0xa/5/0xe + 2 no-remap negatives; class gate NEEDTERRAFORMERS.
- **FOUNDING (G3)**: Colony Pod (alpha row 1 plan 8 class 8) at (29,42): 304-B base record x29 y42 own4=fac=3 head 1d002a000303 -> 18->19, bases_ours 1->2, pod consumed 6->5, energy 69->69 (trace_m54g t0); save-array layout 18/18 heads digest 4f917df60d346ba3; 6 refusals unchanged (`:27`).
- **CRAWLER (G4)**: alpha `#UNITS` row 6 Supply Crawler plan 10 + `#PLANS` row 10 Convoy + `#ORDERS` row 3 byte 3; type5/plan10/order3/owner3 on base (28,42) -> rec +0xbc 6->7, +0xc0 3->4; 4 negatives unchanged (`:33`).
- **BATCH (G5)**: 12 actions (10+2): alpha row resolves + pinned non-empty diff; digest e8a6c613b23b7d8d twice; final world 7/4, tile (45,7) elev6 0x10800e; rival differs (`:48`).
- **REVIEW #470**: 10 P2 triaged — cite :15->:16; G0 PLANS[8]/tech/m53m, G1 tile thr, G2 non-pay/no-remap, G3 save layout; dismissed 1/9 digest + 5 synthetic; G3 tail B10.
- **NAMED**: rotated M259-M261 verbatim to `docs/named-archive-s350-b72-rows.md` (sha1 bdbece2c…, `evidence/b72_named_rotate.txt:1-2`), stub 532 B; NAMED 249,008.
- **UNMODELED/OPEN**: road-to/tube-to 0x1b/0x1c; crawler yield >+1; founder tail (B10); cost base-d; footprint; trace_m54g counters.
- **NEXT**: P31 DONE; next READY slice on origin/main.

## Session 350-p0 — B71: second golden runs (`sim.goldens`)

- **PICK**: P30/B71 READY on origin/main; branch `milestone/b71`; spine §B71 authored first.
- **ACCEPT**: `python3 -u -m sim.goldens` -> `PASS B71: 7/7 gates  digest b69d138026a14a02` (`evidence/b71_goldens.txt:37`), rerun identical; `python3 -u scripts/b71_mutate.py` -> `RUN PASS 11 mutants, NO-OP MU12` (`evidence/b71_mutate.txt:13`).
- **MODEL** `sim/goldens.py`: generic `load_run` + `check_rows`; `model_timeline(mode, 62)` = sav/new timelines 2150->2212 ; `compare(hdr, obs, models)` anchors the header start state at its year (matched modeled start) and scores the window with `sim.play.score`.
- **TABLE** (`evidence/b71_goldens.txt:6,8,10`): m294adv 37t 2151->2188 sav@2151 18/1/6 score 5 div t6 nb 19 vs 18; m292 26t 2162->2188 sav@2162 20/1/6 (hdr 19/1/6) score 0 div t1 20 vs 21; m294 24t 2188->2212 sav@2188 23/1/7 (hdr 26/1/6) score 0 div t1 23 vs 26.
- **GATES**: G0 3 sha16 + headers; G1 structure 0 violations, runs distinct; G2 identity (self, mid-row +1, drop-row); G3 timelines + anchors + 3 probes (start 2213, 2149, window past 40t horizon) print UNMODELED-START, score None, fail table gate; G4 score pins; G5 blob smac-goldens/1 2784 B digest; G6 determinism x2.
- **MUTANTS**: MU1 sha pin->G0; MU2 seed+1->G0; MU3 row10 nb+1->G1; MU4 table_ok True->G3; MU5 silent-0->G3; MU6 div pin->G4; MU7 salted digest->G5,G6; MU8 2nd-build states[2151]->G6; MU9 forced-identity score->G2,G4,G5,G6; MU10 anchor year+1->G3; MU11 score-1->G4,G5; MU12 NO-OP.
- **NO RATCHET**: sim.play/board pins untouched (SCORE 30/30). NAMED headroom 2,346 B -> B71 block added, no rotation.
- **UNMODELED**: no law; no per-run start image built from a header (anchor = modeled timeline year); start deltas printed, not explained; score 0 = measured divergence at turn 1.
- **MERGE**: origin's B74/B73 first + B71; rotated **B8+B9** VERBATIM -> `docs/named-archive-b71-b8-b9-rows.md` (`b71_named_rotate.py --verify` PASS; NAMED 249,135).
- **NEXT**: P30 DONE; next READY slice.

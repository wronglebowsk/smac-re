# SLICE_QUEUE.md — the pick (operating model v2: `docs/OPERATING-MODEL.md`)

**Read by `python3 scripts/track_mode.py`. This file is the only pick source.**

Line format under `## QUEUE` (pipe-separated, one slice per line, exactly 6 fields — never use `|`
inside a field):

    <id> | <rung> | <state> | <title> | accept: <command + expected token + evidence path + oracle> | blocked_on: <one question or ->

- state `READY`   → the fire BUILDS this slice: author its rung in `BUILD_SPINE.md` first, then build.
- state `BLOCKED` → the fire ANALYSES **only** the `blocked_on` question, then sets the slice `READY`.
  A BLOCKED slice's `rung` column is the BUILD rung it will use once it is READY; the ANALYSIS
  fire's artifacts are the answer document + evidence + a `## P3-ANS`-style NAMED block (it writes no rung).
  SCORE RATCHET: a slice that raises a SLICE SCORE updates the pins it moved (`sim/play.py` SCORE_NEW/SCORE_SAV +
  G3/G4 expectations, `sim/pipeline.py` BASELINE/G6) to the measured value in the same PR, keeping the gate
  discriminating; on conflict keep origin/main's newest pins and re-measure.
  A ratchet may only record turns whose observables EQUAL the recorded golden rows (trace_m289:2-31; golden
  literals `sim/play.py:61-64`): a pin above the golden-confirmed turns is a FAIL, and the gate must still
  fail on a one-turn regression.
- state `DONE`    → skipped. The head is the first non-DONE slice, in file order.
- Precedence in `track_mode.py`: a malformed line → `MODE=ERROR`; a pending `## DECISION` line →
  `MODE=DECISION` (before any slice); then the head slice (READY → `MODE=BUILD`, BLOCKED → `MODE=ANALYSE`).
- A build fire that finds an unanswered question writes `BLOCKED | blocked_on: <question>` and stops;
  it does not detour. Reopened archaeology goes in `## PARKED` and only comes back as a BLOCKED slice.
- P1–P4 are **capability slices**: the accept is their own runnable oracle + parity vs a recorded
  artifact named in the rung. The SLICE SCORE (`python3 -m sim.play`) becomes computable at P5 and
  its accept pins it; P5–P6 raise the measured score. Every rung's `BUILD_SPINE.md` spec must name
  its accept command, the exact expected PASS line/evidence path, the parity oracle and DECLARED
  UNMODELED scope (Tier A laws get gates + named mutants; Tier B glue gets a >=1 discriminating assert).

## QUEUE

P1 | B41 | DONE | new game from scratch in sim: map + start pods -> founder law for all 7 factions -> state written and re-parsed, `sim.headless` plays it | accept: `python3 -u -m sim.newgame` prints PASS B41 and writes `evidence/b41_newgame.txt`; the state re-parses through `sim.savewriter` and matches the m289 golden record's post-founding observables | blocked_on: -
P2 | B42 | DONE | research: tech choice -> discovery turn from `data/alpha.json` `#TECHNOLOGY` rates; research ledger per round | accept: `python3 -u -m sim.research` prints PASS B42 and writes `evidence/b42_research.txt`; discovery turn equals the recorded Wine trace named in the rung | blocked_on: -
P3 | B52 | DONE | unit orders + combat: order bytes (B25 move exists), attack resolution, damage/morale per alpha rules | accept: `python3 -u -m sim.combat` prints PASS B52 and writes `evidence/b52_combat.txt`; outcomes equal the recorded fights named in the rung (the B43 probe PR #434 already mapped order bytes + combat inputs) | blocked_on: -
P4 | B44 | DONE | AI turn loop: AI factions expand (hubfound/podscan), build (queue/completion B11-B13/B35), research; 50 turns headless with no player input | accept: `python3 -u -m sim.ai` prints PASS B44 and writes `evidence/b44_ai.txt`; 50-turn run with per-faction action counts printed | blocked_on: -
P5 | B45 | DONE | golden-trace parity: `python3 -m sim.play --new --turns 50 --seed S` vs the original's recorded run, SLICE SCORE printed | accept: `python3 -u -m sim.play --new --turns 50 --seed S` prints PASS B45 + `SLICE SCORE=<n>`, writes `evidence/b45_play.txt`; score pinned | blocked_on: -
P6 | B46 | DONE | UI skeleton: `Script.txt` panes + decoded PCX/FLIC/CVR -> main menu -> new game screen, headless-friendly render | accept: `python3 -u -m sim.ui --shot` prints PASS B46 and writes `evidence/b46_ui.png` | blocked_on: -
P7 | B47 | DONE | terrain yields + terraforming: per-tile nutrient/mineral/energy yields from `data/alpha.json` `#TERRAIN` and the terraforming ladder (M37-M41: 2 work/Former/turn, threshold 2x table, road/magtube mask swaps) | accept: `python3 -u -m sim.terrain` prints PASS B47 and writes `evidence/b47_terrain.txt`; yields match alpha.json and the M37/M41 recorded ladder | blocked_on: -
P8 | B48 | DONE | save/load round-trip in sim: `sim.headless` state written through `sim.savewriter`, reloaded through `sim.save`, run continues identically | accept: `python3 -u -m sim.roundtrip` prints PASS B48 and writes `evidence/b48_roundtrip.txt`; reload-continuation equals the direct run and the tail is byte-identical | blocked_on: -
P9 | B49 | DONE | population growth: the base record growth countdown (+7) + nutrient box and caps from `data/alpha.json` `#DIFF`/`#RULES` | accept: `python3 -u -m sim.growth` prints PASS B49 and writes `evidence/b49_growth.txt`; growth rounds equal the recorded save/alpha numbers | blocked_on: -
P10 | B50 | DONE | unit support + morale: support cost per unit from alpha `#UNITS`/`#RULES`/`#SOCSUPPORT`, morale from `#MORALE`, applied in the per-round upkeep | accept: `python3 -u -m sim.support` prints PASS B50 and writes `evidence/b50_support.txt`; per-faction support equals the recorded idle-round energy where applicable | blocked_on: -
P11 | B51 | DONE | diplomacy action layer: `sim.diplo` wires the decoded relation laws (B36/B37/B39/B40, sim.relations/sim.treaty) into one stateful faction-pair model: peace/pact/war masks via 0x551d70/0x551cf0, lease tick, expel host | accept: `python3 -u -m sim.diplo` prints PASS B51 and writes `evidence/b51_diplo.txt`; transitions reproduce the recorded vectors | blocked_on: -
P12 | B53 | DONE | integrate the s346 slices into ONE turn pipeline: `sim.pipeline --new --turns 50 --seed 137844099` runs terrain yields + growth + support/morale + research + AI together over the B45 new-game seed and prints per-turn observables (energy, pop, techs, bases, units) | accept: `python3 -u -m sim.pipeline --new --turns 50 --seed 137844099` prints PASS B53, writes `evidence/b53_pipeline.txt`; SLICE SCORE not lower than the B45 baseline and observables include research discoveries + growth events; deterministic x2 | blocked_on: -
P13 | B54 | DONE | unit orders: the alpha `#ORDERS` set applied by the turn loop (hold/sentry/sleep/explore/terraform/build-road ...) on top of B25 move + B43 order bytes | accept: `python3 -u -m sim.orders` prints PASS B54, writes `evidence/b54_orders.txt`; every alpha ORDERS row mapped; terraform ladder parity with the m37-m41 records | blocked_on: -
P14 | B55 | DONE | UI pane-flow: headless event dispatch over `script_parsed.json` panes/geometry: main menu -> new game -> faction/map setup -> in-game screen | accept: `python3 -u -m sim.uiflow` prints PASS B55, writes `evidence/b55_uiflow.png` + `evidence/b55_uiflow.txt`; every pane reachable in the flow is routed | blocked_on: -
P15 | B56 | DONE | faction SE settings in the turn loop: the `#SOCIO` 4x4x11 grid (B38 parity) applied to a faction's SE state and consumed by the economy/growth/support terms | accept: `python3 -u -m sim.se` prints PASS B56, writes `evidence/b56_se.txt`; the 11 totals reproduce B38 field-for-field and move the turn-loop terms | blocked_on: -
P16 | B57 | DONE | AI diplomacy: the B51 pair state + B36-B40 laws wired into the AI turn loop (AI factions issue peace/pact/war/expel actions across a 50-turn run) | accept: `python3 -u -m sim.aidiplo` prints PASS B57, writes `evidence/b57_aidiplo.txt`; 50-turn run with per-faction diplo action counts and invariants (no self-pair writes, lease tick) holding | blocked_on: -
P17 | B58 | READY | golden start-state parity: `--new` must begin at the m289 recorded turn-0 state (trace_m289:1 `state`: year 2150, n_bases 18, bases_ours 1, units_ours 6, player 3) and hold the golden turn-1 row (trace_m289:2 `state_after` = 18/1/6; golden literals `sim/play.py:61-64`); reconcile B41's 23-base POST image with the trace's 18-base start from the recorded evidence (trace header, `evidence/m289_gdb_raw.log`, `evidence/m289_founder_vector.txt`) | accept: `python3 -u -m sim.startparity` prints PASS B58, writes `evidence/b58_startparity.txt`; `python3 -u -m sim.pipeline --new --turns 50 --seed 137844099` prints SLICE SCORE >= 1 AND the score equals the leading turns whose observables equal the golden rows (a pin above what trace_m289:2-31 supports is a FAIL); ratchet `sim/play.py` SCORE_NEW/G3 + `sim/pipeline.py` BASELINE/G6 to that measured value keeping a one-turn regression failing | blocked_on: -
P18 | B59 | READY | AI founding/expansion parity: the B44 AI loop founds/destroys in the recorded m289 stream order (7 FOUND 18->23 at `evidence/m289_gdb_raw.log:327,471,568,929,1001,1194,1251` + 2 destroys) against the 30-turn golden n_bases window (= `sim/play.py:61-62` GOLDEN_NB, trace_m289:2-31) and stops losing the early turns (`--sav`: turn 4 n_bases sim 20 != golden 18) | accept: `python3 -u -m sim.foundparity` prints PASS B59, writes `evidence/b59_foundparity.txt`; `python3 -u -m sim.play --sav` SLICE SCORE > 6 (beats the idle rival's 6; the score must equal the leading golden-matching turns only; ratchet the pins in `sim/play.py` G4/SCORE_SAV to that measured value keeping a one-turn regression failing) | blocked_on: -
P19 | B60 | READY | human-slot (player 3) no-orders parity: the idle human's `bases_ours` (all 1 = `sim/play.py:63`) and `units_ours` (golden 30-turn series `sim/play.py:64` = [6]*17 + [5,4,3,3,3,3,4,4,4,4,4,5,5], trace_m289:2-31) trajectory follows the golden under the no-orders policy; explain and model what moves those numbers | accept: `python3 -u -m sim.humanparity` prints PASS B60, writes `evidence/b60_humanparity.txt`; the golden's 30-turn units_ours/bases_ours series reproduced field-for-field | blocked_on: -
P20 | B61 | READY | combat in the AI turn loop: AI factions issue attack orders resolved through `sim.combat` (B52) + `sim.orders` (B54) inside the headless 50-turn run; report per-turn combat counts and invariants | accept: `python3 -u -m sim.aicombat` prints PASS B61, writes `evidence/b61_aicombat.txt`; 50-turn new-game run with combat events > 0, deterministic x2, no crash | blocked_on: -
P21 | B62 | READY | UI full new-game walkthrough: `sim.uiflow` extended to drive the complete scripted path (main menu -> new game -> faction/map setup -> game pane) with a render artifact per screen and a deterministic transcript | accept: `python3 -u -m sim.uiwalk` prints PASS B62, writes `evidence/b62_uiwalk.txt` + PNG screens | blocked_on: -
P22 | B63 | READY | campaign board: `sim.board` prints the turn-by-turn observable diff table (both `--new` and `--sav`): per turn x field sim vs golden, first divergence, owning slice, plus JSON `evidence/b63_board.json` — the generator for the next round's worklist | accept: `python3 -u -m sim.board` prints PASS B63 and writes `evidence/b63_board.txt` (+ .json); fields computed by the B45 comparator (no new scoring law) | blocked_on: -

## DECISION (head before any slice; not a rung — `docs/ADOPT-VS-BUILD.md`)

P0 | DECISION | DONE | adopt-vs-build: can glsmac build/run here, load SMAC data and start a local single-player game? -> picks glsmac (mechanics+UI) vs sim (laws+parity oracle) | accept: `docs/ADOPT-VS-BUILD.md` verdict filled with the commands + outputs that decided it, recorded in `evidence/p0_adopt_vs_build.txt` | blocked_on: -

## PARKED (reopen only as a BLOCKED slice naming the need)

- depth-first bit archaeology (M364-M393 family: diplomacy word bits, agenda pairs, expel-host helpers)
- netcode completion (secondary per ROADMAP)
- UI polish beyond a renderable screen
- M241 (#180) documented FAIL — stays FAIL

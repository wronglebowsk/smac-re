# SLICE_QUEUE.md — the pick (operating model v2: `docs/OPERATING-MODEL.md`)

**Read by `python3 scripts/track_mode.py`. This file is the only pick source.**

Line format under `## QUEUE` (pipe-separated, one slice per line, exactly 6 fields — never use `|`
inside a field):

    <id> | <rung> | <state> | <title> | accept: <command + expected token + evidence path + oracle> | blocked_on: <one question or ->

- state `READY`   → the fire BUILDS this slice: author its rung in `BUILD_SPINE.md` first, then build.
- state `BLOCKED` → the fire ANALYSES **only** the `blocked_on` question, then sets the slice `READY`.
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

P1 | B41 | READY | new game from scratch in sim: map + start pods -> founder law for all 7 factions -> state written and re-parsed, `sim.headless` plays it | accept: `python3 -u -m sim.newgame` prints PASS B41 and writes `evidence/b41_newgame.txt`; the state re-parses through `sim.savewriter` and matches the m289 golden record's post-founding observables | blocked_on: -
P2 | B42 | READY | research: tech choice -> discovery turn from `data/alpha.json` `#TECHNOLOGY` rates; research ledger per round | accept: `python3 -u -m sim.research` prints PASS B42 and writes `evidence/b42_research.txt`; discovery turn equals the recorded Wine trace named in the rung | blocked_on: -
P3 | B43 | BLOCKED | unit orders + combat: order bytes (B25 move exists), attack resolution, damage/morale per alpha rules | accept: `python3 -u -m sim.combat` prints PASS B43 and writes `evidence/b43_combat.txt`; outcomes equal the recorded fights named in the rung | blocked_on: What is terran.exe's attack-resolution law (hit chance, damage, morale loss per fight) — no fight outcome is recorded in evidence/ and scripts/smac_play.py has no attack-order support?
P4 | B44 | READY | AI turn loop: AI factions expand (hubfound/podscan), build (queue/completion B11-B13/B35), research; 50 turns headless with no player input | accept: `python3 -u -m sim.ai` prints PASS B44 and writes `evidence/b44_ai.txt`; 50-turn run with per-faction action counts printed | blocked_on: -
P5 | B45 | READY | golden-trace parity: `python3 -m sim.play --new --turns 50 --seed S` vs the original's recorded run, SLICE SCORE printed | accept: `python3 -u -m sim.play --new --turns 50 --seed S` prints PASS B45 + `SLICE SCORE=<n>`, writes `evidence/b45_play.txt`; score pinned | blocked_on: -
P6 | B46 | READY | UI skeleton: `Script.txt` panes + decoded PCX/FLIC/CVR -> main menu -> new game screen, headless-friendly render | accept: `python3 -u -m sim.ui --shot` prints PASS B46 and writes `evidence/b46_ui.png` | blocked_on: -
P7 | B47 | READY | terrain yields + terraforming: per-tile nutrient/mineral/energy yields from `data/alpha.json` `#TERRAIN` and the terraforming ladder (M37-M41: 2 work/Former/turn, threshold 2x table, road/magtube mask swaps) | accept: `python3 -u -m sim.terrain` prints PASS B47 and writes `evidence/b47_terrain.txt`; yields match alpha.json and the M37/M41 recorded ladder | blocked_on: -
P8 | B48 | READY | save/load round-trip in sim: `sim.headless` state written through `sim.savewriter`, reloaded through `sim.save`, run continues identically | accept: `python3 -u -m sim.roundtrip` prints PASS B48 and writes `evidence/b48_roundtrip.txt`; reload-continuation equals the direct run and the tail is byte-identical | blocked_on: -
P9 | B49 | READY | population growth: the base record growth countdown (+7) + nutrient box and caps from `data/alpha.json` `#DIFF`/`#RULES` | accept: `python3 -u -m sim.growth` prints PASS B49 and writes `evidence/b49_growth.txt`; growth rounds equal the recorded save/alpha numbers | blocked_on: -
P10 | B50 | READY | unit support + morale: support cost per unit from alpha `#UNITS`/`#RULES`/`#SOCSUPPORT`, morale from `#MORALE`, applied in the per-round upkeep | accept: `python3 -u -m sim.support` prints PASS B50 and writes `evidence/b50_support.txt`; per-faction support equals the recorded idle-round energy where applicable | blocked_on: -
P11 | B51 | READY | diplomacy action layer: `sim.diplo` wires the decoded relation laws (B36/B37/B39/B40, sim.relations/sim.treaty) into one stateful faction-pair model: peace/pact/war masks via 0x551d70/0x551cf0, lease tick, expel host | accept: `python3 -u -m sim.diplo` prints PASS B51 and writes `evidence/b51_diplo.txt`; transitions reproduce the recorded vectors | blocked_on: -

## DECISION (head before any slice; not a rung — `docs/ADOPT-VS-BUILD.md`)

P0 | DECISION | READY | adopt-vs-build: can glsmac build/run here, load SMAC data and start a local single-player game? -> picks glsmac (mechanics+UI) vs sim (laws+parity oracle) | accept: `docs/ADOPT-VS-BUILD.md` verdict filled with the commands + outputs that decided it, recorded in `evidence/p0_adopt_vs_build.txt` | blocked_on: -

## PARKED (reopen only as a BLOCKED slice naming the need)

- depth-first bit archaeology (M364-M393 family: diplomacy word bits, agenda pairs, expel-host helpers)
- netcode completion (secondary per ROADMAP)
- UI polish beyond a renderable screen
- M241 (#180) documented FAIL — stays FAIL

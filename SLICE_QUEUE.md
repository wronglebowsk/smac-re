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
P3 | B43 | READY | unit orders + combat: order bytes (B25 move exists), attack resolution, damage/morale per alpha rules | accept: `python3 -u -m sim.combat` prints PASS B43 and writes `evidence/b43_combat.txt`; outcomes equal the recorded fights named in the rung | blocked_on: -
P4 | B44 | READY | AI turn loop: AI factions expand (hubfound/podscan), build (queue/completion B11-B13/B35), research; 50 turns headless with no player input | accept: `python3 -u -m sim.ai` prints PASS B44 and writes `evidence/b44_ai.txt`; 50-turn run with per-faction action counts printed | blocked_on: -
P5 | B45 | READY | golden-trace parity: `python3 -m sim.play --new --turns 50 --seed S` vs the original's recorded run, SLICE SCORE printed | accept: `python3 -u -m sim.play --new --turns 50 --seed S` prints PASS B45 + `SLICE SCORE=<n>`, writes `evidence/b45_play.txt`; score pinned | blocked_on: -
P6 | B46 | READY | UI skeleton: `Script.txt` panes + decoded PCX/FLIC/CVR -> main menu -> new game screen, headless-friendly render | accept: `python3 -u -m sim.ui --shot` prints PASS B46 and writes `evidence/b46_ui.png` | blocked_on: -

## DECISION (head before any slice; not a rung — `docs/ADOPT-VS-BUILD.md`)

P0 | DECISION | READY | adopt-vs-build: can glsmac build/run here, load SMAC data and start a local single-player game? -> picks glsmac (mechanics+UI) vs sim (laws+parity oracle) | accept: `docs/ADOPT-VS-BUILD.md` verdict filled with the commands + outputs that decided it, recorded in `evidence/p0_adopt_vs_build.txt` | blocked_on: -

## PARKED (reopen only as a BLOCKED slice naming the need)

- depth-first bit archaeology (M364-M393 family: diplomacy word bits, agenda pairs, expel-host helpers)
- netcode completion (secondary per ROADMAP)
- UI polish beyond a renderable screen
- M241 (#180) documented FAIL — stays FAIL

# SLICE_QUEUE.md — the pick (operating model v2: `docs/OPERATING-MODEL.md`)

**Read by `python3 scripts/track_mode.py`. This file is the only pick source.**

Line format under `## QUEUE` (pipe-separated, one slice per line, exactly 6 fields):

    <id> | <rung> | <state> | <title> | accept: <command + oracle> | blocked_on: <one question or ->

- state `READY`   → the fire BUILDS this slice: author its rung in `BUILD_SPINE.md` first, then build.
- state `BLOCKED` → the fire ANALYSES **only** the `blocked_on` question, then sets the slice `READY`.
- state `DONE`    → skipped. The head is the first non-DONE slice, in file order.
- A build fire that finds an unanswered question writes `BLOCKED | blocked_on: <question>` and stops;
  it does not detour. Reopened archaeology goes in `## PARKED` and only comes back as a BLOCKED slice.

## QUEUE

P1 | B41 | READY | new game from scratch in sim: map + start pods -> founder law for all 7 factions -> state written and re-parsed, `sim.headless` plays it | accept: `python3 -u -m sim.newgame` PASS; parity vs evidence/m289 golden record + savewriter round-trip | blocked_on: -
P2 | B42 | READY | research: tech choice -> discovery turn from `data/alpha.json` `#TECHNOLOGY` rates; research ledger per round | accept: `python3 -u -m sim.research` PASS; parity vs a recorded Wine trace of one tech discovery | blocked_on: -
P3 | B43 | READY | unit orders + combat: order bytes (B25 move exists), attack resolution, damage/morale per alpha rules | accept: `python3 -u -m sim.combat` PASS on recorded fights | blocked_on: -
P4 | B44 | READY | AI turn loop: AI factions expand (hubfound/podscan), build (queue/completion B11-B13/B35), research; 50 turns headless with no player input | accept: `python3 -u -m sim.ai` PASS on a 50-turn run | blocked_on: -
P5 | B45 | READY | golden-trace parity: `python3 -m sim.play --new --turns 50 --seed S` vs the original's recorded run, SLICE SCORE printed | accept: `python3 -u -m sim.play` PASS, score pinned | blocked_on: -
P6 | B46 | READY | UI skeleton: `Script.txt` panes + decoded PCX/FLIC/CVR -> main menu -> new game screen, headless-friendly render | accept: `python3 -u -m sim.ui --shot` PASS | blocked_on: -

## DECISION (not a rung; do first — `docs/ADOPT-VS-BUILD.md`)

P0 | DECISION | READY | adopt-vs-build: can glsmac build/run here, load SMAC data and start a local single-player game? -> picks glsmac (mechanics+UI) vs sim (laws+parity oracle) | accept: `docs/ADOPT-VS-BUILD.md` verdict filled with the commands and outputs that decided it | blocked_on: -

## PARKED (reopen only as a BLOCKED slice naming the need)

- depth-first bit archaeology (M364-M393 family: diplomacy word bits, agenda pairs, expel-host helpers)
- netcode completion (secondary per ROADMAP)
- UI polish beyond a renderable screen
- M241 (#180) documented FAIL — stays FAIL

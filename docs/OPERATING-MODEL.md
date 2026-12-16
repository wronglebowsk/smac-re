# OPERATING MODEL v2 (s345, 2026-12-16) — the playable slice is the metric

**Status: ACTIVE.** Supersedes the "next open static lead" pick and the 3-analyse:1-build cadence
(note: this document is decision-level; it does not edit any historical milestone).

## Why (the numbers that forced this)

Measured at the end of s344 (`scripts/opmodel_facts.py` -> `evidence/opmodel_s345.txt`):

- history 2026-10-22 → 2026-12-16: 449 commits; milestone ids numbered to M393 and B40 — 237 M<n>
  and 50 B<n> commit subjects (`evidence/opmodel_s345.txt:2-5`).
- `MILESTONES.md` status board: **C4 research todo, C5 combat todo, C6 faction AI todo, U1/U2 UI
  todo, R2 playable slice todo** (`:9-14`; D1–D4, F1, F2, C1, C2, R1 done, C3 in progress).
- `sim/play.py` does not exist (`:15`). What `sim/` executes end-to-end is `sim.headless`, whose own
  docstring says units "never move: R1 has no AI" (`:16`): a turn clock plus an idle-energy model.
- Code ratio: **147,313 lines / 533 files in `scripts/` (instruments) vs 21,719 / 46 in `sim/`** —
  6.78× more measurement apparatus than product (`:6-8`).
- 30 NAMED blocks are numbered M364–M393 (`:17`) and the last five build rungs (B36–B40) were on
  the same corner: bit nouns of the faction-relations dword and its agenda pairs.

Diagnosis: the verification discipline is excellent and stays. What was wrong is **direction**: the
loop optimised per-claim provability (always achievable), the pick was "the next open static lead"
(an unbounded depth-first queue over ~5,968 unnamed functions), and the build track re-enacted the
last analysis milestone instead of pulling analysis toward a runnable game.

## 1. The metric — SLICE SCORE

The deliverable is a game that runs: `python3 -m sim.play --sav <file> | --new [--seed S]
[--turns N]` plays N turns fully headless (no `/proc`, no gdb, no Wine) and writes a canonical
state trace (`smac-sim-state/2`) with per-turn observables:

- year, turn, current player;
- per faction: energy, base count, unit count, techs completed, each base's queue/production;
- the action/event log: foundings, completions, moves, combat outcomes, tech discoveries.

**SLICE SCORE = the largest turn T such that for every turn ≤ T the sim's observables equal the
original's golden trace**, recorded by the Wine harness (`scripts/smac_play.py`,
`scripts/m55_boundary.py`, `scripts/smac_preflight.py`) with the seed captured. Observables are
compared field-by-field; a divergent field names the slice that owns it.

Baseline at s344: `sim.play` does not exist; `sim.headless` = turn clock + idle energy only.
New-game score 0; played-save score 0 beyond idle rounds.

## 2. The pick — `SLICE_QUEUE.md` is the single source

- A **slice** is a vertical capability that moves the deliverable. One build rung = one slice;
  slices are worked **breadth-first, in queue order** (a slice may leave sub-parts DECLARED).
  P1–P4 are **capability slices**: their accept is their own runnable oracle (the capability's
  parity vs a recorded artifact). The SLICE SCORE becomes computable at P5 (`sim.play`), whose
  accept pins it; P5–P6 raise the measured score. A slice before P5 raises the score only through
  the observable it makes parity-checkable — it must name that oracle in its accept.
- **BUILD is the default for every fire.** `python3 scripts/track_mode.py` reads
  `SLICE_QUEUE.md`, in this precedence:
  - a malformed queue line → `MODE=ERROR` (no slice is picked from a queue that did not parse);
  - a pending `## DECISION` line (state != DONE) → `MODE=DECISION slice=<id>`: execute the decision
    (docs/ADOPT-VS-BUILD.md), set it DONE, re-run track_mode;
  - head slice `READY` → `MODE=BUILD next_rung=B<n> slice=<P?>`: author the rung in
    `BUILD_SPINE.md` (definition + runnable accept + parity oracle + DECLARED UNMODELED), then build;
  - head slice `BLOCKED` on a named question → `MODE=ANALYSE question="..."`: one analysis fire
    answers **only** that question (static or one box probe), then sets the slice back to `READY`.
  (the verdict is pinned by `scripts/test_track_mode.py`, which also checks the shipped queue head)
- An ANALYSIS fire is **demand-driven**: it must cite the slice id it unblocks. Untargeted census
  picks are out of the model (see §5). There is no fixed analyse:build ratio any more.
- If a build fire discovers its slice is blocked on an unanswered question, it does **not** detour:
  it writes the slice `BLOCKED | blocked_on: <one sentence>` (plus whatever it already proved),
  closes as a checkpoint, and stops.
- The old pick material (`docs/pick-archive.md`, `NAMED.md` §CHAIN-PICKS, OPEN-LEADS) stays as
  reference for answering a BLOCKED question; it is not a pick source.

## 3. Proof tiering (keep the discipline, cut the fixed cost)

- **Tier A — load-bearing laws** (rules arithmetic, parity claims, any NAMED row marked V):
  unchanged: gate reads the bytes/trace/measured data, every VERIFIED row names the mutant that
  reddens it, mutation harness with a NO-OP control, digests twice, evidence file cited `path:line`.
- **Tier B — scaffolding / glue / UI** (new-game wiring, state containers, renderers, code moved
  from DECLARED oracles): runnable acceptance with at least one discriminating assertion (a wrong
  value must fail it); mutants only for the gates that make a V claim. No 1,500-line instrument and
  12-mutant harness to prove glue.
- **Tier C — docs / tooling** (this document, queue edits, script helpers): gate GREEN; the helper
  gets a small self-test if it has branching logic.
- What changes is **how many Tier-A rows a slice needs**: only the load-bearing law of that slice.

## 4. Adopt vs build (`docs/ADOPT-VS-BUILD.md`) — decision P0, one session, do it first

`glsmac` (C++/SDL2/OpenGL OSS reimplementation, 55k lines, local clone `~/reverse/smac/glsmac`,
prebuilt binary `build/bin/GLSMAC`, last upstream commit 2026-10-16) already has the presentation
and network layer the goal asks for ("recreate the full menus + game UI"). `sim/` has the decoded
laws. The decision gate (timebox: one session):
**if glsmac builds/runs here, loads the SMAC data, and starts a local single-player game, then the
reimplementation track targets glsmac** — mechanics in C++ on top of the decoded laws, UI inherited,
and `sim/` becomes the executable law spec + parity oracle for it. If not, `sim/` + a thin UI built
from `Script.txt` panes stands. Until the decision lands, the slice queue runs in `sim/` (it is the
parity oracle either way).

## 5. Parked (reopen only via a BLOCKED slice that names the need)

- Depth-first bit archaeology of the M364–M393 family (diplomacy word bit nouns, agenda pairs, expel
  host helpers) — reopen only if a slice is blocked on one of them, as a recorded question.
- One-off census scripts that feed no slice.
- Netcode completion (secondary per ROADMAP); UI polish beyond a renderable screen; `M241` (#180)
  stays a documented pre-existing FAIL.

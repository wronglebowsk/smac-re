# NEXT_PROMPT.md - footing (OPERATING MODEL v2 s345; last build B58 `c3d0bb8416f0f16f`; last analyse M393 `72f86628daea0dd9`. STATE: B1-B58 + M54A-M393; M241 (#180) pre-existing FAIL.)

Overflow: `docs/OPERATING-MODEL.md` (canonical), `SLICE_QUEUE.md` (the pick), `BUILD_SPINE.md`,
`docs/nextprompt-archive-m299-b20.md`, `docs/pick-archive.md`, NAMED §CHAIN-BUILDS/PICKS, skill `instrument-laws.md`.

## BUDGET — read before anything else (compression CANNOT be relied on)

Compression CANNOT be relied on: whatever is not done by ~150k tokens is not done. TOOL CALLS:
**0-6** brief + this file + notes tail; **6-30** the slice, **commit by call 15**; **30-40** STOP
(an ungreen acceptance IS the finding); **40-50** CLOSING ORDER, terse. JSON only, no XML; branch +
skeleton commit BEFORE probing. Survivability: cursor <=600 B before any >2-min step; never
`rm`/`git checkout --`; doc writes patch/append. **Batch: 5 static per census script, 1 box.**
Caps (what `evidence.py budget` prints): NEXT_PROMPT warn 12,000/fail 16,000 - CLOSE under 12,000;
SKILL.md warn 55,000; SESSION_NOTES warn 110 k; NAMED fail 250,000. Split rule: settled text
VERBATIM to a reference / `NAMED.md`; RULES + pointer stay.

## OPERATING MODEL v2 (s345) — canonical: `docs/OPERATING-MODEL.md`

- **THE PICK = `SLICE_QUEUE.md` — the only pick source.** A slice is a vertical capability that raises
  the **SLICE SCORE**: `python3 -m sim.play --new|--sav [--turns N]` vs the original's golden trace
  (per-turn observables: year, per-faction energy/base count/unit count/techs/queue, event log).
- **`python3 scripts/track_mode.py`** reads the queue: malformed line -> `MODE=ERROR`; pending
  `## DECISION` -> `MODE=DECISION slice=P0` (before any slice); head slice READY -> `MODE=BUILD
  next_rung=B<n> slice=<id>`; head BLOCKED -> `MODE=ANALYSE question="..."`. **BUILD is the default
  every fire** (no 3:1 ratio). Queue order is breadth-first. P1-P4 are capability slices (accept =
  their own oracle); the SLICE SCORE (`sim.play`) is computable from P5 and pinned by P5's accept.
- BUILD fire: **author the slice's rung in `BUILD_SPINE.md` FIRST** (definition, runnable accept,
  parity oracle, DECLARED UNMODELED), then implement in `sim/`, PR titled `B<n>`, no box/`/proc`/gdb.
  A slice whose accept needs a Wine recording names the exact recording command in its spec.
- ANALYSE fire: answers **only** the recorded `blocked_on` question (one sentence), cites the slice id,
  then sets the slice READY. No untargeted census picks. Analysis may use the box when the question needs it.
- If a build fire finds its slice blocked on an unanswered question: do **not** detour — write the
  slice `BLOCKED | blocked_on: <question>`, commit what you proved, close, stop.
- **s349 round 4 (same 6 lanes/worktrees/cron jobs; kickoff /home/paul/reverse/s346/lane-<lane>.md IS the round)**: board-live state --new 3 / --sav 17 (evidence/b45_play.txt; re-run board = B64). p0 P23/B64 board live re-pin; b44 P24/B65 `--new` n_bases parity (turn 4); b42 P25/B66 human-slot units_ours parity (turn 18; --sav -> 30); b41 P26/B67 human order injection in sim.play (`--orders-file`); b46 P27/B68 UI in-game HUD step; b43 P28/B69 combat law vs a recorded fight. Ratchet only golden-confirmed turns. NAMED 244,796/250,000 B: rotate a full block first.
- **P0 DECISION** DONE (`docs/ADOPT-VS-BUILD.md`): BUILD on sim (decided s346).
- **Proof tiering**: Tier A load-bearing laws (rules arithmetic, parity, any NAMED V row) = gates +
  named mutants + NO-OP control + digests (unchanged). Tier B scaffolding/glue/UI = runnable accept
  with >=1 discriminating assertion, mutants only for V rows. Tier C docs/tooling = gate GREEN +
  self-test if it branches.
- **PARKED** (reopen only as a BLOCKED slice naming the need): bit archaeology M364-M393 family;
  netcode completion; UI polish beyond a renderable screen; M241 #180 stays a documented FAIL.
- Old pick material (`docs/pick-archive.md`) is reference only.

## THE INSTRUMENTS (run FIRST)

1. `scripts/track_mode.py` — the verdict (queue head + git-derived rung number).
2. `scripts/sim_preflight`-free sim work needs no box. **Box runs only** (parity recordings): 
   `sudo -n python3 scripts/smac_preflight.py` + `accept_ready.py`; ptrace law s211 (restore yama PRE,
   harness uid 1000 — skill `wine-operations.md`).
3. Static-first kit: `field_census.py`, `name_global.py`, `m118_flag_never_set.py`, `fn.py 0xADDR`,
   `evidence.py audit|budget|prune`, `scripts/m308_site_list.py:parse_text` (shared dump engine;
   skill `instrument-laws.md`).

## LIVE FACTS / KIT

- **BOX**: UP per s344 only as last seen — RE-CHECK `accept_ready.py` + `smac_preflight.py` before arming.
- **Where things live:** map = `MAP_FORMAT.md`; rules = `data/alpha.json` (45 sections) + `ALPHA_RULES.md`;
  save = `SAVE_FORMAT.md` + `sim/save.py`/`sim/savewriter.py`; UI = `UI_MAP.md`, `script_parsed.json`;
  faction fields = `docs/field-atlas-faction.md` (§M297 first — the 0x94d104 phrasing is WRONG).
- **What `sim/` runs today** (cmds in NAMED §CHAIN-BUILDS; `python3 -u -m sim.<mod>`):
  `map`/`rules`/`save`/`turn` (B3) / `economy`+`base` (B4, B27-B30) / `savewriter` (B8) / `units`,
  `movesim` (B7, B25) / `headless` (B6: turn clock + idle energy; units never move, no AI) /
  `basefound`, `hubfound`, `podscan` (B10, B13, B14, B35) / `queue`, `production` (B11, B12) /
  **`play` (B45) = end-to-end entry**: `python3 -u -m sim.play --new|--sav --turns N`, `smac-sim-state/2`, SLICE SCORE.
- **ISOLATION (s254)**: if a fire is live (`ps`/`gh pr list`/`git status`), work only in your own
  `git worktree add ~/reverse/wt-s<N> -b milestone/<id> origin/main`; NEVER `git add -A`.

## TRAPS — rules (FULL s241 text: `docs/pick-archive.md` §s242-traps; laws: skill `instrument-laws.md`,
`wine-pitfalls.md`, `wine-operations.md`)

1. A `fired=` list is the MODEL's prediction, not events; a no-event is evidence only once the bp is
   CONFIRMED to exist there; a gate may only read a field the harness SETS.
2. Check the instrument before believing a no-event: deref-conditions silently never fire; a return-site
   bp prints the OLD eax; ZERO CALLS can be the GAME — scan /proc for the vptr.
3. Register semantics live in the ENCODING (an RMW through a COPIED register evades store-shape greps —
   a hw watchpoint on the FIELD answers "who writes it").
4-11. VERBATIM `docs/pick-archive.md` §trim-s256 (gdb printf/script + call-frame; >90 s census never
   foreground; a PASS on a non-discriminating shape is no PASS; hw-watchpoint read-back).
12-13. Both gdb-detach laws (`§trim-s268`): a census can leave gdb ATTACHED; the turn driver returns
   rc=0 while AI upkeep plays.
14-23. VERBATIM `§trim-s262` / `§trim-s245`: queue-tail STALE ids + id-0 sentinel + negatives-belong-to-
   TYPE; PRODFLAG 0x4efe60 attribute the sweep by its predecessor; list cursor read BEFORE seek =
   PREVIOUS cursor; dirty-tree start = stash/start/pop; objdump UPPERCASE; byte-field BIT OPS vs dword
   scans; a VALUE SAMPLER is NOT a STORE CENSUS.
24. **A PASSING ASSERTION IS NOT A GATE** — an assert that can pass on an UNMEASURED state is a defect;
   every Tier-A gate needs a NAMED mutant that reddens it; the harness must have a NO-OP control and
   declare exact gate sets (`m308_mutate.py` 8/8 reference; `docs/pick-archive.md` §trim-s296).
25. `milestone.py start` dies in a linked worktree (runs `git checkout main`) — create the branch
   directly (`git checkout -b milestone/<id> origin/main`); detached lanes first; review sidecars are
   TRACKED under `evidence/ai_review/` (never `mv` them out; `git checkout -- evidence/ai_review/`).
26. `ai_review.py` resolves the served model at run time (`$AI_REVIEW_MODEL` -> endpoint `/v1/models`
   loaded -> constant); llama-swap swaps ids, a hardcoded alias 404s. `gh pr edit` is unusable — patch
   titles with `gh api -X PATCH .../pulls/<n> -f title=...` and read it back BEFORE merge.

## CLOSING ORDER (full text: `docs/pick-archive.md` §trim-s269; bind)

1 `SESSION_CURSOR.md` FIRST (<=600 B); 2 `## Session` APPENDED to `SESSION_NOTES.md` (<=2 KB, each
number WITH its command); 3 `<ID>` block in `NAMED.md` (<=1 KB; patch earlier blocks IN PLACE; every
V row names its mutant); 4 `NEXT_PROMPT.md` BY SECTION to <=12,000 B (additions paired with
deletions; write the result line for the slice); 5 `SLICE_QUEUE.md`: set the slice DONE (or BLOCKED
with the question) and add the next slice if needed; 6 skill sync only if edited; 7 `git add
<explicit paths>` + commit, `gate.py --base main` GREEN + `review_lint.py --id <ID>` PASS; 8
`milestone.py submit --title ...` -> `ai_review.py <n>` -> read EVERY finding body, fix or dismiss
each in ONE reply comment, re-measure at head, merge ONLY on a verified PASS (then delete nothing;
audit the NAMED registry by heading identity after the merge).

- B41 (P1): PASS 10/10 `77d48caeb9fe3213` (`evidence/b41_newgame.txt:49`); mutants 12/12 (`evidence/b41_mutate.txt:13`).
- B46: `python3 -m sim.ui --shot` PASS 8/8 `2aadba087d2ed01d` (evidence/b46_ui.txt:32; b46_ui.png).
- B47 (P7): `python3 -m sim.terrain` PASS 9/9 `35b4451418c28f5f` (evidence/b47_terrain.txt:39); 20 mutants NO-OP MU10/11 (evidence/b47_mutate.txt:25).
- B57 (P16): `python3 -m sim.aidiplo` PASS 8/8 `53c80686f54baf50` (evidence/b57_aidiplo.txt:41); mutants 12/12 NO-OP MU10 (evidence/b57_mutate.txt:13).
- B42: PASS 7/7 `d53e4aa1f5cb07a0` (evidence/b42_research.txt:10); 11/11 (evidence/b42_mutate.txt:12).
- B44: PASS 9/9 `4c5edb1a92011258` (evidence/b44_ai.txt:44); 50 turns 2150->2200; 10/10 (evidence/b44_mutate.txt:11).
- B48: PASS 10/10 `71c8184032c26df1` (evidence/b48_roundtrip.txt:25); 11/11 NO-OP MU11 (evidence/b48_mutate.txt:12).
- B50: PASS 7/7 `a030db9cfbe73b9b` (evidence/b50_support.txt:10); 8/8 (evidence/b50_mutate.txt:9).
- B49: PASS 7/7 `edd7dba239cd5db7` (evidence/b49_growth.txt:11); 10/10 (evidence/b49_mutate.txt:11).
- B55: PASS 7/7 `9693c58b6cc92f6a` (evidence/b55_uiflow.txt:51); 12/12 NO-OP MU13 (evidence/b55_mutate.txt:14).
- B45: PASS 9/9 `c3d0bb8416f0f16f` (evidence/b45_play.txt:44); 13/13 (B58 start parity).
- B51: PASS 7/7 `5ead80dcdc5f76f7` (evidence/b51_diplo.txt:19); 12/12 NO-OP MU12 (evidence/b51_mutate.txt:13).
- B54: PASS 6/6 `275acfd0f4fd3856` (evidence/b54_orders.txt:21); 9/9 NO-OP MU8 (evidence/b54_mutate.txt:10).
- P3-ANS: PASS 6/6 `440291e9f8cff72e` (evidence/p3_attack_law.txt:36), 9 mutants NO-OP.
- B52: PASS 6/6 `2269ba678d88a622` (evidence/b52_combat.txt:23); 13/13 NO-OP MU11 (evidence/b52_mutate.txt:14).
- B56: PASS 8/8 `484499232196af3f` (evidence/b56_se.txt:51); 9/9 NO-OP MU9.
- B53 (re-measured B58): PASS 8/8 `1bc8ac41eb2bdf7c` (evidence/b53_pipeline.txt:77); 10/10 NO-OP MU9 (evidence/b53_mutate.txt:11).
- B63: `python3 -u -m sim.board` PASS 7/7 `0f45f952cd24ddef` (evidence/b63_board.txt:111); 9/9 NO-OP MU10; wl P17@1 P18@4 P19@18.
- B62 (P21): `python3 -u -m sim.uiwalk` PASS 7/7 `a9f7770701159c28` (`evidence/b62_uiwalk.txt:15`); 15 PNG screens + transcript; 10/10 NO-OP MU11 (`evidence/b62_mutate.txt:12`).
- B58 (s348-b41, P17): `python3 -u -m sim.startparity` PASS 7/7 `c3d0bb8416f0f16f` (evidence/b58_startparity.txt:26), 9/9 NO-OP MU9 (evidence/b58_mutate.txt:11); --new starts at the m289 turn-0 state, play SLICE SCORE --new 0->3 (50-turn, evidence/b45_play.txt:44); pipeline PASS 8/8 `1bc8ac41eb2bdf7c`.
- B60 (P19): `python3 -u -m sim.humanparity` PASS 7/7 `0a9c8cbc069474af` (`evidence/b60_humanparity.txt:57`); 8/8 NO-OP MU8 (`evidence/b60_mutate.txt:9`); human slot 6->3->5.
- B61 (P20): `python3 -u -m sim.aicombat` PASS 7/7 `849cb36490d8aa38` (`evidence/b61_aicombat.txt:58`); 15/15 NO-OP MU10 (`evidence/b61_mutate.txt:16`).

- B59 (P18): `python3 -u -m sim.foundparity` PASS 7/7 `4b67bf7f27584b61` (evidence/b59_foundparity.txt:28); 8/8 NO-OP MU8; --sav SLICE SCORE 17 (evidence/b59_play.txt:28).
- B67 (s349-b41): `python3 -u -m sim.orderplay` PASS `ca60add8a8c05917` (evidence/b67_orderplay.txt:25).

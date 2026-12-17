# NEXT_PROMPT.md - footing (OM v2 s345; highest B87 `04caca13fdfbe27c`; last analyse M393 `72f86628daea0dd9`. STATE: B1-B87 + M54A-M393; M241 #180 FAIL.)

Overflow: `docs/OPERATING-MODEL.md` (canonical), `SLICE_QUEUE.md` (the pick), `BUILD_SPINE.md`,
`docs/nextprompt-archive-m299-b20.md`, `docs/pick-archive.md`, NAMED §CHAIN-BUILDS/PICKS, skill `instrument-laws.md`.

## BUDGET — read before anything else (compression CANNOT be relied on)

TOOL CALLS:
**0-6** brief + this file + notes tail; **6-30** the slice, **commit by call 15**; **30-40** STOP
(an ungreen acceptance IS the finding); **40-50** CLOSING ORDER, terse. JSON only, no XML; branch +
skeleton commit BEFORE probing. Survivability: cursor <=600 B before any >2-min step; never
`rm`/`git checkout --`; doc writes patch/append. **Batch: 5 static per census script, 1 box.**
Caps (`evidence.py budget` prints): NEXT_PROMPT warn 12,000/fail 16,000 - CLOSE under 12,000;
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
  then sets the slice READY. No untargeted census picks; the box only if the question needs it.
- If a build fire finds its slice blocked on an unanswered question: do **not** detour — write the
  slice `BLOCKED | blocked_on: <question>`, commit what you proved, close, stop.
- **s353 round 8**: b43 B88 seed50 (box); b44 B89 `sim.rngcensus`; b42 B90 `sim.aifound`; p0 B91 `sim.board2`; b41 B92 combat4; b46 B93 `sim.basescreen`. NAMED: rotate a FULL block first.
- **P0 DECISION** DONE (`docs/ADOPT-VS-BUILD.md`): BUILD on sim.
- **Proof tiering**: Tier A load-bearing laws (rules arithmetic, parity, any NAMED V row) = gates +
  named mutants + NO-OP control + digests (unchanged). Tier B scaffolding/glue/UI = runnable accept
  with >=1 discriminating assertion, mutants only for V rows. Tier C docs/tooling = gate GREEN +
  self-test if it branches.
- **PARKED** (reopen only as a BLOCKED slice naming the need): bit archaeology M364-M393 family;
  netcode completion; UI polish beyond a renderable screen; M241 #180 stays a documented FAIL.

## THE INSTRUMENTS (run FIRST)

1. `scripts/track_mode.py` — the verdict (queue head + git-derived rung number).
2. sim needs no box. **Box only** (parity recordings): 
   `sudo -n python3 scripts/smac_preflight.py` + `accept_ready.py`; ptrace law s211 (restore yama PRE, uid 1000; skill `wine-operations.md`).
3. Static-first kit: `field_census.py`, `name_global.py`, `m118_flag_never_set.py`, `fn.py 0xADDR`,
   `evidence.py audit|budget|prune`, `scripts/m308_site_list.py:parse_text` (shared dump engine;
   skill `instrument-laws.md`).

## LIVE FACTS / KIT

- **BOX**: RE-CHECK `accept_ready.py` + `smac_preflight.py`.
- **Where things live:** map = `MAP_FORMAT.md`; rules = `data/alpha.json` (45 sections) + `ALPHA_RULES.md`;
  save = `SAVE_FORMAT.md` + `sim/save.py`/`sim/savewriter.py`; UI = `UI_MAP.md`, `script_parsed.json`;
  faction fields = `docs/field-atlas-faction.md`.
- **What `sim/` runs today**: map/rules/save/turn/economy/units/headless/founders/queue/play (B45)
  + ui/uiwalk/uiinput/session/playcli/orders/combat/diplo: `python3 -u -m sim.play --new|--sav --turns N`,
  `smac-sim-state/2`, SLICE SCORE.
- **ISOLATION (s254)**: work only in your own worktree; NEVER `git add -A`.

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

- B46: `sim.ui --shot` 8/8 `2aadba087d2ed01d` (b46_ui:32).
- B47: `sim.terrain` 9/9 `35b4451418c28f5f` (b47_terrain:39); 20mut NO-OP MU10 (b47_mutate:25).
- B42: 7/7 `d53e4aa1f5cb07a0` (b42_research:10); 11/11; 11mut NO-OP MU8 (b42_mutate:12).
- B44: 9/9 `4c5edb1a92011258` (b44_ai:44); 10mut NO-OP MU10 (b44_mutate:11).
- B48: 10/10 `71c8184032c26df1` (b48_roundtrip:25); 11mut NO-OP MU11 (b48_mutate:12).
- B50: 7/7 `a030db9cfbe73b9b` (b50_support:10); 8/8; 8mut NO-OP MU8 (b50_mutate:9).
- B49: 7/7 `edd7dba239cd5db7` (b49_growth:11); 10mut NO-OP MU8 (b49_mutate:11).
- B55: 7/7 `9693c58b6cc92f6a` (b55_uiflow:51); 12mut NO-OP MU13 (b55_mutate:14).
- B45: 9/9 `c3d0bb8416f0f16f` (b45_play:44); 13/13; 15mut NO-OP MU11 (b45_mutate:16).
- B51: 7/7 `5ead80dcdc5f76f7` (b51_diplo:19); 12mut NO-OP MU12 (b51_mutate:13).
- B54: 6/6 `275acfd0f4fd3856` (b54_orders:21); 9mut NO-OP MU8 (b54_mutate:10).
- B52: 6/6 `2269ba678d88a622` (b52_combat:23); 13mut NO-OP MU11 (b52_mutate:14).
- B56: 8/8 `484499232196af3f` (b56_se:51); 9mut NO-OP MU9 (b56_mutate:10).
- B53: 8/8 `1bc8ac41eb2bdf7c` (b53_pipeline:77); 10mut NO-OP MU9 (b53_mutate:11).
- B63: `sim.board` 7/7 `0f45f952cd24ddef` (b63_board:111); 9mut NO-OP MU10 (b63_mutate:11).
- B62: `sim.uiwalk` 7/7 `a9f7770701159c28` (b62_uiwalk:15); 10mut NO-OP MU11 (b62_mutate:12).
- B58: `sim.startparity` 7/7 `c3d0bb8416f0f16f` (b58_startparity:26); 9mut NO-OP MU9 (b58_mutate:11).
- B60: `sim.humanparity` 7/7 `0a9c8cbc069474af` (b60_humanparity:57); 8mut NO-OP MU8 (b60_mutate:9).
- B61: `sim.aicombat` 7/7 `849cb36490d8aa38` (b61_aicombat:58); 15mut NO-OP MU10 (b61_mutate:16).

- B59: `sim.foundparity` 7/7 `4b67bf7f27584b61` (b59_foundparity:28); 8mut NO-OP MU8 (b59_mutate:9).
- B67: `sim.orderplay` `ef48ba6df93b94a8` (b67_orderplay:25); 11mut NO-OP MU8 (b67_mutate:12).
- B64: `sim.board` 7/7 `1069dfa3c5a25bd6` (b64_board:110); 8mut NO-OP MU9 (b64_mutate:10).
- B65: sim.newfound 7/7 `05d26b780c6ecb14` (b65_newfound:27); 9mut NO-OP MU9 (b65_mutate:11).
- B68: 7/7 `ddc72b9598435a01` (b68_uiwalk:15); 12mut NO-OP MU13 (b68_mutate:14).
- B69: sim.combatrecord 5/5 `5867277359c94474` (b69_combatrecord:17); 9mut NO-OP MU9 (b69_mutate:10).
- B66: `sim.humanparity` 8/8 `f6d3159e570d500d`; SCORE 30; 9mut NO-OP MU10 (b66_mutate:11).
- B74: `sim.uiinput` 6/6 `c3443ba32d057216` (b74_uiinput:13); 6mut NO-OP MU7 (b74_mutate:8).
- B73: `sim.playcli` 6/6 `73128ed88c67f8ad` (b73_playcli:22); 7mut NO-OP MU7 (b73_mutate:8).
- B75: `sim.checkpoint` 7/7 `953df090e2ab3b41` (b75_checkpoint:22); 8mut NO-OP MU8 (b75_mutate:10).

- B72: `sim.orders2` 6/6 `e3c5f704d867e175` (b72_orders2:51); 15mut NO-OP MU15 (b72_mutate:16).
- B71: `sim.goldens` 7/7 `b69d138026a14a02` (b71_goldens:37); 11mut NO-OP MU12 (b71_mutate:13).
- B76: `sim.combat2` 9/9 `e7b2e22816a2750a` (b76_combat2:23); 8mut NO-OP MU9 (b76_mutate:11).
- B79: `sim.goldenband` 7/7 `858fc50b0870dd2b` (`b79_goldenband:96`); 8mut NO-OP MU9 (b79_mutate:10).
- B80(P39): sim.savemid 8/8 `33e0d9c0c51a0d90` (b80_savemid:26); 12mut NO-OP MU12 (b80_mutate:14).
- B77: sim.orders3 6/6 603e23280967a1e3 (b77_orders3:40) 20mut NO-OP MU20; 20mut NO-OP MU20 (b77_mutate:21).
- P29-ANS: RNG timeGetTime-seeded CRT `_rand` + LCG 0x999fa0, not in .SAV (`p29_rng.txt`); P29 -> B81.
- B81: `sim.golden50` 5/5 `37f295086f36d554` (b81_golden50:72); 50t secondary, sim 5 both modes, m289 30/30; 5mut NO-OP MU6 (b81_mutate:7).
- B84: `sim.bandwork` 7/7 `34c1de2152ea57ee` (`b84_bandwork:47`); 7mut NO-OP MU8 (b84_mutate:9).
- B85: `sim.combat3` 9/9 `6bf7ba511743b5ee` (`b85_combat3:22`); 9mut NO-OP MU10 (b85_mutate:12).
- B83: `sim.rng` 7/7 `3d66ad0dffa70970` (`b83_rng:12`); 9mut NO-OP MU10 (b83_mutate:11).
- B86: `sim.pathfind` 7/7 `a5b065dbbf679437` (b86_pathfind:18); 9m; qfix; 9mut NO-OP MU9 (b86_mutate:10).
- B87: `sim.metaflow` 6/6 `04caca13fdfbe27c` (`b87_metaflow:13`); 15 kinds, unknown rej; 14mut NO-OP MU8 (b87_mutate:16).
- B82: `sim.seedpin` 5/5 `24aa5a033cd060ac` (b82_seedpin:29); clock 0x12345678 => CRT+LCG 305419896; 2x30t equal; sim 6/30 both modes; 8mut NO-OP MU9 (b82_mutate:10).
- B90: `sim.aifound` 6/6 `ac9f2ef69a4b6e72` (b90_aifound:30); 10mut NO-OP MU11 (b90_mutate:12); forced nb 30/30 past t6; AI path 0 LCG.

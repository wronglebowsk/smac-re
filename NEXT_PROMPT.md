# NEXT_PROMPT.md - footing (OPERATING MODEL v2 s345; highest B84; last merged build B84 `34c1de2152ea57ee`; last analyse M393 `72f86628daea0dd9`. STATE: B1-B84 + M54A-M393; M241 (#180) pre-existing FAIL.)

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
- **s352 round 7 (kickoff lane-<lane>.md IS the round)**: b43 P40/B82 seed-pinned recording (`sim.seedpin`); b44 P41/B83 `sim.rng` LCG law; p0 P42/B84 `sim.bandwork`; b42 P43/B85 combat3; b41 P44/B86 pathfinder MP; b46 P45/B87 `sim.metaflow`. NAMED near cap: rotate.
- **P0 DECISION** DONE (`docs/ADOPT-VS-BUILD.md`): BUILD on sim.
- **Proof tiering**: Tier A load-bearing laws (rules arithmetic, parity, any NAMED V row) = gates +
  named mutants + NO-OP control + digests (unchanged). Tier B scaffolding/glue/UI = runnable accept
  with >=1 discriminating assertion, mutants only for V rows. Tier C docs/tooling = gate GREEN +
  self-test if it branches.
- **PARKED** (reopen only as a BLOCKED slice naming the need): bit archaeology M364-M393 family;
  netcode completion; UI polish beyond a renderable screen; M241 #180 stays a documented FAIL.

## THE INSTRUMENTS (run FIRST)

1. `scripts/track_mode.py` — the verdict (queue head + git-derived rung number).
2. `scripts/sim_preflight`-free sim work needs no box. **Box runs only** (parity recordings): 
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

- B41 (P1): PASS 10/10 `77d48caeb9fe3213` (`b41_newgame.txt:49`); mutants 12/12 (`b41_mutate.txt:13`).
- B46: `sim.ui --shot` PASS 8/8 `2aadba087d2ed01d` (b46_ui.txt:32).
- B47 (P7): `sim.terrain` PASS 9/9 `35b4451418c28f5f` (b47_terrain.txt:39); 20 mutants.
- B57 (P16): `sim.aidiplo` PASS 8/8 `53c80686f54baf50` (b57_aidiplo.txt:41); mutants 12/12 NO-OP MU10.
- B42: PASS 7/7 `d53e4aa1f5cb07a0` (b42_research.txt:10); 11/11.
- B44: PASS 9/9 `4c5edb1a92011258` (b44_ai.txt:44); 10/10 (b44_mutate.txt:11).
- B48: PASS 10/10 `71c8184032c26df1` (b48_roundtrip.txt:25); 11/11 NO-OP MU11 (b48_mutate.txt:12).
- B50: PASS 7/7 `a030db9cfbe73b9b` (b50_support.txt:10); 8/8.
- B49: PASS 7/7 `edd7dba239cd5db7` (b49_growth.txt:11); 10/10 (b49_mutate.txt:11).
- B55: PASS 7/7 `9693c58b6cc92f6a` (b55_uiflow.txt:51); 12/12 NO-OP MU13.
- B45: PASS 9/9 `c3d0bb8416f0f16f` (b45_play.txt:44); 13/13.
- B51: PASS 7/7 `5ead80dcdc5f76f7` (b51_diplo.txt:19); 12/12 NO-OP MU12.
- B54: PASS 6/6 `275acfd0f4fd3856` (b54_orders.txt:21); 9/9 NO-OP MU8.
- B52: PASS 6/6 `2269ba678d88a622` (b52_combat.txt:23); 13/13 NO-OP MU11 (b52_mutate.txt:14).
- B56: PASS 8/8 `484499232196af3f` (b56_se.txt:51); 9/9 NO-OP MU9.
- B53: PASS 8/8 `1bc8ac41eb2bdf7c` (b53_pipeline.txt:77); 10/10 NO-OP MU9.
- B63 (P22): `sim.board` PASS 7/7 `0f45f952cd24ddef` (b63_board.txt:111); 9/9 NO-OP MU10.
- B62 (P21): `sim.uiwalk` PASS 7/7 `a9f7770701159c28` (b62_uiwalk.txt:15); 10mut NO-OP MU11 (b62_mutate.txt:12).
- B58 (P17): `sim.startparity` PASS 7/7 `c3d0bb8416f0f16f` (b58_startparity.txt:26); 9mut NO-OP MU9 (b58_mutate.txt:11).
- B60 (P19): `sim.humanparity` PASS 7/7 `0a9c8cbc069474af` (b60_humanparity.txt:57); 8mut NO-OP MU8 (b60_mutate.txt:9).
- B61 (P20): `sim.aicombat` PASS 7/7 `849cb36490d8aa38` (b61_aicombat.txt:58); 15mut NO-OP MU10 (b61_mutate.txt:16).

- B59 (P18): `sim.foundparity` PASS 7/7 `4b67bf7f27584b61` (b59_foundparity.txt:28); 8mut NO-OP MU8 (b59_mutate.txt:9).
- B67: `sim.orderplay` PASS `ef48ba6df93b94a8` (b67_orderplay.txt:25); 11mut NO-OP MU8 (b67_mutate.txt:12).
- B64 (P23): `sim.board` PASS 7/7 `1069dfa3c5a25bd6` (b64_board.txt:110); 8mut NO-OP MU9 (b64_mutate.txt:10).
- B65 (P24): sim.newfound PASS 7/7 `05d26b780c6ecb14` (b65_newfound.txt:27); 9mut NO-OP MU9 (b65_mutate.txt:11).
- B68 (P27): PASS 7/7 `ddc72b9598435a01` (b68_uiwalk.txt:15); 12/12 NO-OP MU13.
- B69 (P28): sim.combatrecord PASS 5/5 `5867277359c94474` (b69_combatrecord.txt:17); 9mut NO-OP MU9 (b69_mutate.txt:10).
- B66 (P25): `sim.humanparity` PASS 8/8 `f6d3159e570d500d`; 9/9 NO-OP MU10; SCORE 30.
- B74 (P33): `sim.uiinput` PASS 6/6 `c3443ba32d057216` (b74_uiinput.txt:13); 6mut NO-OP MU7 (b74_mutate.txt:8).
- B73: `sim.playcli` PASS 6/6 `73128ed88c67f8ad` (b73_playcli.txt:22); 7mut NO-OP MU7 (b73_mutate.txt:8).
- B75 (P34): `sim.checkpoint` PASS 7/7 `953df090e2ab3b41` (b75_checkpoint.txt:22); 8mut NO-OP MU8 (b75_mutate.txt:10).

- B72 (P31): `sim.orders2` PASS 6/6 `e3c5f704d867e175` (b72_orders2.txt:51); 15mut NO-OP MU15 (b72_mutate.txt:16).
- B71 (P30): `sim.goldens` PASS 7/7 `b69d138026a14a02` (b71_goldens.txt:37); 11mut NO-OP MU12 (b71_mutate.txt:13).
- B76 (P35): `sim.combat2` PASS 9/9 `e7b2e22816a2750a` (b76_combat2.txt:23); 8mut NO-OP MU9 (b76_mutate.txt:11).
- B79 (P38): `sim.goldenband` PASS 7/7 `858fc50b0870dd2b` (`b79_goldenband.txt:96`); 8mut MU9 (`b79_mutate.txt:10`).
- B80(P39): sim.savemid PASS 8/8 `33e0d9c0c51a0d90` (b80_savemid.txt:26); 12mut MU12.
- B77: sim.orders3 PASS 6/6 603e23280967a1e3 (b77_orders3.txt:40) 20mut MU20
- P29-ANS: RNG timeGetTime-seeded CRT `_rand` + LCG 0x999fa0, not in .SAV (`p29_rng.txt`); P29 -> B81.
- B81 (P29): `sim.golden50` PASS 5/5 `37f295086f36d554` (`b81_golden50.txt:72`); 5mut NO-OP MU6; 50t secondary, sim 5 both, m289 30/30.
- B84 (P42): `sim.bandwork` PASS 7/7 `34c1de2152ea57ee` (`b84_bandwork.txt:47`); 7mut NO-OP MU8 (`b84_mutate.txt:8`).
- B85 (P43): `sim.combat3` PASS 9/9 `6bf7ba511743b5ee` (`b85_combat3.txt:22`); 9mut MU10
- B86: `sim.pathfind` PASS 7/7 `a5b065dbbf679437` (b86_pathfind.txt:18); 9mut.

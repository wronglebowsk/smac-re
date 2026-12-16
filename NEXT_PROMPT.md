# NEXT_PROMPT.md - footing (OPERATING MODEL v2 s345; last build B40 `0e18b5762f3e6980`; last analyse M393 s343-c6 `72f86628daea0dd9`. STATE: B1-B40 + M54A-M393; M241 (#180) pre-existing FAIL.)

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
- **s346 overnight round (worktrees ~/reverse/wt-p0, wt-b41, wt-b42, wt-b43, wt-b44, wt-b46; one cron
  lane each)**: round 1 = P0 (decision), P1/B41, P2/B42, P3/B43, P4/B44, P6/B46; round 2 = P5/B45 and
  P7-B51 (P7 terrain yields, P8 save/load round-trip, P9 pop growth, P10 support+morale, P11 diplo layer).
  NAMED headroom 9.1 KB (B15/B16/B21/B23/B20/M276/M328 rotated to `docs/named-archive-s346-rows.md`); lanes rotate a
  settled block of their own if the budget warns at close.
- **P0 DECISION** (`docs/ADOPT-VS-BUILD.md`): one session — does glsmac build/run/load SMAC data
  and start a local single-player game here? Verdict picks glsmac (mechanics + UI) vs sim (laws + parity oracle).
- **Proof tiering**: Tier A load-bearing laws (rules arithmetic, parity, any NAMED V row) = gates +
  named mutants + NO-OP control + digests (unchanged). Tier B scaffolding/glue/UI = runnable accept
  with >=1 discriminating assertion, mutants only for V rows. Tier C docs/tooling = gate GREEN +
  self-test if it branches.
- **PARKED** (reopen only as a BLOCKED slice naming the need): bit archaeology M364-M393 family;
  netcode completion; UI polish beyond a renderable screen; M241 #180 stays a documented FAIL.
- The old pick material (`docs/pick-archive.md`, NAMED §CHAIN-PICKS, OPEN-LEADS) is reference only.

## THE INSTRUMENTS (run FIRST)

1. `scripts/track_mode.py` — the verdict (queue head + git-derived rung number).
2. `scripts/sim_preflight`-free sim work needs no box. **Box runs only** (parity recordings): 
   `sudo -n python3 scripts/smac_preflight.py` + `accept_ready.py`; ptrace law s211 (restore yama PRE,
   harness uid 1000 — skill `wine-operations.md`).
3. Static-first kit: `field_census.py`, `name_global.py`, `m118_flag_never_set.py`, `fn.py 0xADDR`,
   `evidence.py audit|budget|prune`, `scripts/m308_site_list.py:parse_text` (the shared dump engine —
   never hand-roll a cache parse or a PE offset map: skill `instrument-laws.md`).

## LIVE FACTS / KIT

- **BOX**: UP per s344 only as last seen — RE-CHECK `accept_ready.py` + `smac_preflight.py` before arming.
- **Where things live:** map = `MAP_FORMAT.md`; rules = `data/alpha.json` (45 sections) + `ALPHA_RULES.md`;
  save = `SAVE_FORMAT.md` + `sim/save.py`/`sim/savewriter.py`; UI = `UI_MAP.md`, `script_parsed.json`;
  faction fields = `docs/field-atlas-faction.md` (§M297 first — the 0x94d104 phrasing is WRONG).
- **What `sim/` runs today** (cmds in NAMED §CHAIN-BUILDS; `python3 -u -m sim.<mod>`):
  `map`/`rules`/`save`/`turn` (B3) / `economy`+`base` (B4, B27-B30) / `savewriter` (B8) / `units`,
  `movesim` (B7, B25) / `headless` (B6: turn clock + idle energy; units never move, no AI) /
  `basefound`, `hubfound`, `podscan` (B10, B13, B14, B35) / `queue`, `production` (B11, B12) /
  `headless` is the only end-to-end entry — **`sim.play` does not exist yet** (slice P5).
- **B1-B40 MERGED**; `scripts/test_track_mode.py` pins the v2 verdict (7/7, incl. the shipped queue
  head); baseline facts `scripts/opmodel_facts.py` -> `evidence/opmodel_s345.txt`; glsmac pre-scan
  `scripts/p0_prescan.py` -> `evidence/p0_prescan_s345.txt`.
- **DOC CAP: NAMED 248,618/250,000 (1.4k free - ROTATE FIRST next fire; `b40_named_rotate.py` = pattern).**
- **ISOLATION (s254)**: if a fire is live (`ps`/`gh pr list`/`git status`), work only in your own
  `git worktree add ~/reverse/wt-s<N> -b milestone/<id> origin/main`; NEVER `git add -A`.
- **Skill sync**: the live skill is `~/.hermes/skills/smac-cvr-format/`; tracked copy `skill/`; the gate
  compares `skill/SKILL.md` only — `diff -rq skill/ ~/.hermes/skills/smac-cvr-format/` then rsync
  live->repo on content before the closing commit.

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

Recent merges: B38 `sim/socio.py` (SE matrix), B39 `sim/relapi.py` (relation APIs A/B), B40
`sim/expelhost.py` (expel host: counter-gated 0x2/0x100000 tail) — all 9-12/12, mutants per gate;
M389-M393 (diplomacy mask verbs, 0x4dabb0 dead, 0xfaeef378 masks, UNINIT leg, agenda pair-2) are in
`NAMED.md`; none of them is on the slice path unless a slice goes BLOCKED on it.

B41 (s346, P1) result: `python3 -u -m sim.newgame` -> PASS B41: 10/10 gates digest 77d48caeb9fe3213 (`evidence/b41_newgame.txt:49`); mutants 12/12 (`evidence/b41_mutate.txt:13`); NAMED ## B41; queue P1 DONE -> next P8/B48.
- B46 (s346): `sim/ui.py` `python3 -u -m sim.ui --shot` -> `PASS B46: 8/8 gates  digest 2aadba087d2ed01d` (`evidence/b46_ui.txt:32`), writes `evidence/b46_ui.png` (1280x768 deterministic; 1,357 panes, router, PCX/FLIC/CVR; turn.flc is 20 frames not 19 — skill corrected).
- B47 (s346, P7) result: `python3 -u -m sim.terrain` -> PASS B47: 9/9 gates digest 8f333d72df489009 (`evidence/b47_terrain.txt:37`); mutants 9/9 + NO-OP (`evidence/b47_mutate.txt:12`); static table `evidence/b47_table.txt`; queue P7 DONE -> next P8/B48.


- P0 DECISION (s346): **BUILD on sim** — `docs/ADOPT-VS-BUILD.md`; GLSMAC v0.3-75cb87e runs under Xvfb+llvmpipe but programs/ has 56/80 builtins (no terranx.exe, 0 wav) -> "Unable to find SMAC installation", research/AI/save absent (`evidence/p0_adopt_vs_build.txt:142-144,146-165,176-191`). P0 DONE; B41/B46 landed; next P7/B47.
- B43 (s346-b43) BLOCKED: P3 needs the attack-resolution law — 6 order transitions + alpha combat rows proved (`evidence/b43_blocked.txt:16`), but no recorded fight exists and smac_play.py has 0 `attack` order support; see SLICE_QUEUE P3 blocked_on.
- **B42 (s346-b42, merged)**: research rung — `python3 -u -m sim.research` -> `PASS B42: 7/7 gates` `d53e4aa1f5cb07a0` (`evidence/b42_research.txt:10`); live=alpha-1 map, chooser eligibility/depth/rescale/ledger, M90 trace parity; mutants 11/11 NO-OP MU8 (`evidence/b42_mutate.txt:12`).
- **s346-b44 B44 DONE** (`evidence/b44_ai.txt:44`): `python3 -u -m sim.ai` -> PASS B44 9/9 digest 4c5edb1a92011258; `sim/ai.py` runs 50 turns 2150->2200 no player input (6 founds / 52 completions / 6 discoveries; human 0 actions); mutants 10/10 (`evidence/b44_mutate.txt:11`).
- B48 (s346, P8): `python3 -u -m sim.roundtrip` -> `PASS B48: 10/10 gates  digest 71c8184032c26df1` (`evidence/b48_roundtrip.txt:25`); `python3 -u scripts/b48_mutate.py` -> `RUN PASS 11 mutants, NO-OP MU11` (`evidence/b48_mutate.txt:12`); `sim/headless.simulate` gained `energy0=`; queue P8 DONE.

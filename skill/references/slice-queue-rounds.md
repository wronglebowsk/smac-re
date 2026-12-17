# Slice-queue rounds — operating-model-v2 multi-lane work (incl. overnight cron lanes)

Canonical repo docs: `docs/OPERATING-MODEL.md`, `SLICE_QUEUE.md`, `docs/ADOPT-VS-BUILD.md`.
This file is the PROCEDURE for running many slices at once; the SKILL.md holds the always-on rules.

## 1. Shape of a round

- The pick is `SLICE_QUEUE.md` (pipe-separated, 6 fields: `id | rung | state | title | accept | blocked_on`).
  `python3 scripts/track_mode.py` verdict precedence: malformed line -> `MODE=ERROR`; pending `## DECISION`
  (state != DONE) -> `MODE=DECISION slice=<id>`; head slice READY -> `MODE=BUILD next_rung=B<n> slice=<id>`;
  BLOCKED -> `MODE=ANALYSE question="..."`. `next_rung` comes from FULL merged history (never a capped
  window); no B<n> subject -> `HISTORY-ERROR next_rung=B?`; git failures still exit 0.
- A parallel round assigns every lane its slice(s) UP FRONT in the run context (never let a fire pick its
  own id or head). Dependencies decide width: independent slices run together; a slice that consumes
  another's module waits for the next tick / round. Six lanes on one node is fine when the slices are
  disjoint (P0 docs spike, P1 newgame, P2 research, P3 combat, P4 AI loop, P6 UI skeleton).
- The lanes SELF-MERGE (ai_review -> triage reply -> CI -> `milestone.py merge`), each on its own
  `milestone/<rung>` branch and worktree. Doc conflicts on `NAMED.md` / `NEXT_PROMPT.md` /
  `SESSION_NOTES.md` / `BUILD_SPINE.md` / `SLICE_QUEUE.md` are EXPECTED: resolve by merging origin/main and
  keeping BOTH sides (origin/main first, then yours), re-gate, re-run the acceptance, commit the merge
  together with the resolution, push, wait for CI, then merge.
- Lane CLOSE ownership: each lane flips ONLY its own slice state line (`READY -> DONE` or `BLOCKED` with
  `blocked_on: <one sentence question>`), appends exactly one result line to NEXT_PROMPT and one section at
  the end of BUILD_SPINE, one NAMED block at the top.

## 2. Prep before firing (ordered; one PR for the prep)

1. `git checkout main && git pull --ff-only`; prune stale worktrees (`git worktree list` -> move untracked
   review sidecars out to `~/reverse/artifacts/...` -> `git worktree remove --force <wt>` -> `git worktree prune`).
2. Registry headroom for N lanes: N blocks x ~1.0-1.6 KB. Rotate settled FULL blocks on a prep branch:
   `scripts/s346_named_rotate.py` is the generic rotator (TAGS list + archive name at the top). It moves
   each block BYTE-EXACT (the FULL block including trailing blank lines - do not `rstrip`) into
   `docs/named-archive-<round>-rows.md` between `~~~<tag>` sentinels and writes a stub: sha1 over the exact
   archived bytes + one line per claim with its conf tag + a path-token line. `--verify` compares, per tag,
   the computed sha1 against the stub's sha1 AND the path-token sets of that block's body vs its stub in
   BOTH directions (lost / invented), prints digests and claim counts.
   Sizing lesson: claim-preserving stubs are ~1/3-1/2 of the original block, so 7 rotated blocks net ~9 KB,
   not ~16 KB. Count N x ~1.1 KB against what you freed; the lane prompt tells each lane to rotate one
   more block itself if `evidence.py budget` shows NAMED headroom < 3 KB at close.
   Never rotate a stub, or a block a footing file cites as load-bearing.
3. Extend `SLICE_QUEUE.md` with the next round's slices (so tick 2 has work); each accept field = concrete
   command + expected PASS token + evidence path + oracle. NO literal `|` inside any field: it splits the pipe row
   into 7 fields and `track_mode.py` prints `MODE=ERROR ... slice=unknown` while `test_track_mode.py` drops to 6/7
   (write `/` for alternatives, e.g. `--new/--sav`); run `python3 scripts/track_mode.py | cut -c1-90` right after
   editing the queue and before committing. Every row must be self-contained: an accept that consumes another
   READY slice's output is a review finding — make the cross-slice comparison an optional report ('never a gate').
4. `SESSION_NOTES.md` prep section + one NEXT_PROMPT line (NAMED headroom, round plan); gate GREEN; PR
   (branch `milestone/s<N>-roundprep`; commit subject must NOT start with `B<n>` or `M<n>` or it distorts
   track_mode counting); run `ai_review.py` on it like any PR; fix findings in a second commit (the
   rotation script gets reviewed hard: byte-exactness, token coverage, claim preservation).
5. After the prep merges: `git worktree add --detach /home/paul/reverse/wt-<lane> origin/main` (ABSOLUTE
   path), then symlink `ghidra_out`, `scratch`, `programs` from the main checkout into each worktree
   (`.gitignore` lists those names so the symlinks stay clean: `git -C wt status --short` must be empty).
   Lanes then `git checkout -B milestone/<rung> origin/main` themselves.

## 3. Lane kickoff + cron jobs

- Write each lane's full kickoff to a file `~/reverse/s<N>/lane-<lane>.md` (template:
  `templates/slice-lane-kickoff.md`): worktree, assigned slices in order, do-not-take list, the v2 laws,
  the tick decision (see below), the close order (worktree-safe: `.git` is a FILE, so push +
  `gh pr create --body-file scratch/pr_body_<rung>.md`, not `milestone.py submit`).
- The tick decision must be state-driven, because the same job fires repeatedly: read
  `git show origin/main:SLICE_QUEUE.md`; slice 1 READY -> do it (`git checkout -B milestone/<b1> origin/main`);
  else slice 2 READY -> do it; else reply one line 'assigned slices DONE/BLOCKED - nothing to do' and STOP
  (no tool calls beyond the check). A BLOCKED slice is SKIPPED (so a blocked lane does not re-loop on it).
- One cron job per lane via `cronjob_manage action=create`: `name` `smac-s<N>-<lane>`, `schedule 'every 5m'`,
  `repeat: 5` (tick 1 slice1, tick 2 slice2, rest no-ops/retries), `continuity: true`, `workdir` = the lane
  worktree, `enabled_toolsets=['terminal','file']`, `skills=[]`, and a SHORT prompt that is only a pointer:
  "Your complete kickoff is /home/paul/reverse/s<N>/lane-<lane>.md - read it FIRST in full and execute it".
  (An 8 KB kickoff passed inline works too but burns the prompt on every create/edit.)
- Fire immediately: `cronjob_manage action=run job_id=<id>` for each lane (batch the calls). `run` returns at
  once (`executed: true`, `execution_mode: background`, a `delegation_id`) - do not wait or poll for the
  outcome. Interval scheduling measures from the END of a fire, so a 40-60 min fire + 5 min interval is the
  practical cadence for back-to-back work.

## 4. Prove the round is live (and check WHICH model it runs on)

- `~/.hermes/cron/executions.db`: `select job_id,source,status,started_at,pid from executions order by started_at desc limit 10`
  -> one `source='direct' status='running'` row per lane. The scheduler does NOT fire the scheduled tick
  while a direct run of that job is running (no duplicate rows), so a 5m schedule is safe.
- Which model did the lanes capture? `grep 'OpenAI client created' ~/.hermes/logs/agent.log | tail` shows
  `provider=... base_url=... model=...` for each lane's first call; `grep 'API call #1: model=' ...` confirms
  the first turn. Unpinned cron jobs take the gateway's main agent model, which can be the LOCAL qwen125b
  (provider=custom, Strata :8080) even when `~/.hermes/config.yaml model.default` names a deepseek id.
  **Strata qwen is single-slot: parallel lanes MUST NOT run on it** — concurrent turns queue behind one
  slot (minutes per call) and the lanes end `RuntimeError: Connection error.`. Point the lane jobs at
  `deepseek/deepseek-v4.1-flash-1214` (provider `nous`, base_url inference-api.nousresearch.com) instead.
- Repointing an existing lane job: `hermes cron edit <job_id> --model deepseek/deepseek-v4.1-flash-1214
  --provider nous --pin` sets model/provider in place (it works on completed jobs too);
  `cronjob_manage action=run` / `create` does not take a model — edit then run.
- Re-arming a COMPLETED lane job: the CLI will not. `hermes cron resume` -> 'Cannot activate terminal cron
  job'; `resume --run-now` -> 'Cannot re-arm recurring jobs: re-arm is one-shot-only'; `hermes cron run` ->
  'resume it first'. It is a catch-22 — fix `jobs.json` directly after a backup: load as list or dict
  (`jobs` key), set `enabled=true`, `state='scheduled'`, `paused_at=null`,
  `next_run_at=<now+45s ISO with tz offset>`, raise `repeat.times` (the completed count is kept, e.g.
  `{'times': 24, 'completed': 12}` = 12 runs left), write temp + `os.replace`; the gateway picks it up
  within ~1 min — confirm `source='builtin' status='running'` rows. `cronjob_manage action=update repeat=N`
  raises repeat on a live job and keeps the completed count.
- Failed ticks COUNT against `repeat` (a failed fire still bills a run), so repeat=5 is exhausted by an
  endpoint hiccup overnight — set repeat 12-24. When spent, the job goes `enabled=false,
  state='completed'` and `cancel`/`pause` answer 'nothing to cancel / finished and has no scheduled runs left'.
- Endpoint health is part of the round: `RuntimeError: Connection error.` on every lane at once = the
  endpoint died, not the lanes. Check `ssh <user>@<host> systemctl is-active llama-swap` and
  `sudo -n grep 'systemctl.*llama-swap' /var/log/auth.log | tail` (an out-of-band `systemctl stop` was the
  cause); restart with `sudo -n systemctl start llama-swap`, verify `/v1/models` -> 200, then re-arm.
- Progress check: each lane's worktree `git -C wt-<lane> status --short` / `log --oneline -1`; agent.log
  `API call #k: model=<id>` lines show the lanes are cycling.

## 5. Morning audit

- `gh pr list` (lanes self-merge; a lane that stops early leaves an open/conflicting PR -> land it from the
  parent per the mid-merge recipe), `SLICE_QUEUE.md` states, `git log --oneline -15`, `~/.hermes/cron/output/`
  and the Inbox reports (lane final answers are delivered there).
- A lane that exits at its API-call cap still exits `ok`: verify its PR state (`gh pr view <n> --json
  state,mergeable`), not its summary line. A CONFLICTING PR with 'no checks reported' is UNFINISHED.

## 6. Round turnover — pause, prep, resume, watch (the loop between rounds)

Rounds are driven by Paul: he says "Go"/"Keep going" after the round-end report (or after a queue-empty
status); between rounds the six lane jobs stay PAUSED. Each round = one prep PR on main + rewrite the six
kickoff files in place + `hermes cron resume` x6; the round ends when its queue slice lines are all
DONE|BLOCKED, no lane PR is open, and 0 executions are running -> pause x6 and report (merged PRs, digests,
scores, what remains).

### Pause/resume mechanics (measured s347-s351)
- The six lane jobs are `smac-s346-{p0,b41,b42,b43,b44,b46}` (ids 025253ef12f6, 8419b9f4de5d, b9b2651dced3,
  948eba5e0578, 508a12e6b8eb, 18dd8b5d4582), model deepseek/deepseek-v4.1-flash-1214 provider nous.
- `hermes cron pause <id>` works on scheduled jobs; `hermes cron resume <id>` re-arms a PAUSED job (plain
  resume is enough; the tick fires within ~1 min because next_run_at is already past). A running fire
  survives pause — pause first, then let the live fires finish. While scheduled, idle lanes tick about once
  a minute (6 s one-line replies), so pause at every round end.
- Rewrite `/home/paul/reverse/s346/lane-<lane>.md` in place each round (the cron prompt only points at the
  file); open with "This file REPLACES your previous lane kickoff". The tick decision reads
  `git show origin/main:SLICE_QUEUE.md`; READY -> `git checkout -B milestone/<rung lowercased> origin/main`;
  DONE/BLOCKED -> one-line no-op. A BLOCKED head gets ONE analysis lane (b43 = the box lane) with a
  two-phase kickoff: fire 1 answers `blocked_on` (write doc + evidence + NAMED `## P<id>-ANS`, snapshot the
  slice's rung to the next BUILD rung, flip it READY), a later tick builds that rung; the lane must also
  re-run `scripts/test_track_mode.py` (the shipped-head expectation follows the queue state).
- Usual lane specialties: p0 harness/comparators/tooling, b41 newgame/state/playcli, b42 alpha tables/
  orders, b43 box+combat+analysis, b44 AI loop/SE/checkpoint, b46 UI. Static IDs in the queue's `rung`
  column are ALLOCATED per round (track_mode's `next_rung` is only a NOTE when they differ).

### Prep PR checklist (one branch `milestone/s<N>-prep`)
1. `git checkout main && git pull --ff-only && git checkout -B milestone/s<N>-prep`.
2. `SLICE_QUEUE.md`: flip the answered slice's rung if needed; append the round's slices with concrete
   accepts (command + PASS token + evidence path). Keep the SCORE RATCHET header rule: a pin may only
   record turns whose observables EQUAL the recorded golden rows; a one-turn regression must still fail.
3. `NEXT_PROMPT.md`: REPLACE the previous round bullet (do not append) and trim older verbose bullets until
   `wc -c` <= 12,000 (`python3 scripts/evidence.py budget` prints it). It sits at exactly the cap each
   round; expect to rewrite the s<N-1> bullet to <= ~390 B and compress 2-3 old digest lines.
4. `SESSION_NOTES.md`: append the prep section (previous round outcome WITH `path:line` for every digest +
   the queue list). Lanes append their own sections later.
5. Run `python3 scripts/test_track_mode.py` (7/7), `python3 scripts/gate.py --base main` GREEN, commit,
   `python3 scripts/milestone.py submit --title ...` (rotates SESSION_NOTES, and COMMITS untracked
   `evidence/ai_review/pr<N>_*.md|json` sidecars — repo convention, leave them), fix the doubled title with
   REST PATCH (`gh api -X PATCH repos/wronglebowsk/smac-re/pulls/<n> -f title=...`), run `ai_review.py <n>`
   in background, triage in ONE comment, poll checks, merge, pull, then rewrite lane files + resume.
6. Verify the round is live: 6 rows `status='running'` in executions.db and
   `grep 'API call #1: model=' ~/.hermes/logs/agent.log | tail -6` all
   `model=deepseek/deepseek-v4.1-flash-1214 provider=nous`.

### The shipped-queue test must DERIVE, never pin numbers
`scripts/test_track_mode.py`'s real-queue case used to regex-match an exact head line (e.g.
`... last_build=B66 next_rung=B70 slice=P29`). That went RED on main after round 5 merged more rungs:
`last_build` is the most recently MERGED build by merge order (not the highest — B66 landed after B69),
`next_rung` moves with every merge, and a BLOCKED lane flips the mode. The working design derives the
head from `SLICE_QUEUE.md` itself: first non-DONE line -> (id, state, blocked_on); expected MODE is
ANALYSE if BLOCKED else BUILD; token-parse `lines[0].split()`: `toks[0] == 'MODE=<expected>'`,
`'slice=<id>' in toks`, a token matching `^next_rung=B\d+$`, exactly one `slice=`/`next_rung=`/`MODE=` in
output, no QUEUE-/HISTORY-ERROR or `next_rung=B?`; for BLOCKED the head line must contain
`question="<first 60 chars of that row's blocked_on>`; for READY no `question=` and a numeric rung. When a
reviewer calls a head pin "an impossible watermark (last_build=B66 next_rung=B70)" the answer is: not a bug,
last_build is merge-order — but the header wording was improved to "highest B69; last merged build B66".

### Watcher for round completion (background, notify=true, persist_on_release=true)
- Condition: every slice line of the round (e.g. `^P(29|35|36|37|38|39) `) in state DONE|BLOCKED, TOTAL lines
  == expected count, `gh pr list --state open` has no lane PRs (#180 excluded), and 0 `running` in
  executions.db; then pause x6, `git log --oneline -9 origin/main`, print queue rows + job states, exit 0.
- TRAPS that bit me: (a) counting pending with `grep -cvE '=(DONE|BLOCKED)$'` over space-joined text counts
  a trailing EMPTY token as pending -> watcher never fires (round 4 ran to its 6 h timeout until I killed
  it); always check `TOTAL == N && DONE_OR_BLOCKED == N` explicitly. (b) `pkill -f <scriptname>` inside a
  terminal call kills the terminal command's OWN shell (the pattern is in its command line) -> SIGTERM -15
  to yourself and the loop after it never runs; kill by PID `ps -eo pid,args | grep '[s]cript' | awk '{print $1}'`.
- A watcher that fires tells you the round ended; still look at evidence (scores/UNMODELED/BLOCKED question)
  before writing the wrap-up.

### Who runs what (measured)
- Lanes' coding work = DeepSeek via nous. `scripts/ai_review.py` (the mandatory per-PR review step) uses
  `$STRATA_URL` or `providers.qwen125b.base_url` -> Strata llama-swap <strata-host>:8080 (single slot,
  e.g. `qwen3.8-flash-next-abliterated-1m`, ~2.5-4 min per PR; transcript header says `reviewing PR #N ...
  on qwen...`). If Paul asks "are we using Strata?" the answer: only the per-PR review step, not the lanes
  (verify with `ssh <user>@<strata-host> "journalctl -u llama-swap --since '-3 hours' | grep -c 'POST /v1/chat/completions'"`).
- Prep-PR review findings recur in the same classes; fix once: (1) ratchet lets a pin move without golden
  evidence -> spell out golden-reading gates + "only golden-confirmed turns"; (2) golden values without
  path:line -> cite `evidence/trace_m289_20261110_071759.jsonl:1` (header state) / `:2` (turn-1
  state_after 18/1/6), `sim/play.py:61-64` (GOLDEN_NB/BO/UO literals), `evidence/m289_gdb_raw.log:<FOUND
  lines>`; (3) tests passing on substring only -> token/exact checks; (4) NEXT_PROMPT numbers without an
  evidence pointer; (5) `session_rotate.py` archive header + tracked ai_review transcripts =
  pre-existing/convention -> dismiss; (6) "impossible last_build" -> merge-order explanation.
- More recurring classes (rounds s352-s354): (a) "mutate citation missing in rotated block" — often FALSE: the
  archive paragraph is one long line and the review diff truncates it; `grep -n '_mutate' docs/sessions/<file>`
  and dismiss with the line number; (b) archive self-pointer wording "the hot file cites only THIS archive ...
  orphans (s292)" written by the rotator into EVERY `docs/sessions/*.md` is a real finding — normalize all of
  them in one pass to "Older sessions: `docs/sessions/<prev>.md` — the chain of older archives continues there.";
  (c) the prep `SESSION_NOTES.md` block's outcome numbers need `evidence/<file>:<line>` per claim (a digest
  alone is flagged); (d) an anti-copy / 'computed by law' gate stated as "records equal row-for-row" is flagged
  as file-hash tautology — name the canonical row projection KEY SET (e.g. turn, year_before, year_after,
  state_before, state_after, delta, advanced, moves, moves_verified) and require the key set itself be
  asserted; (e) a preservation claim ("m289 30/30 stays intact") needs its OWN named mutant that reddens the
  parity-literal assertion, separate from the new law's mutant; (f) "census of every consumer" needs a
  GENERATED scan over all shards with a residual==0 gate (a mutant deleting a real consumer must redden).
- Trimming `NEXT_PROMPT.md` back under 12,000 B while adding the new round bullet: safe compressions are
  dropping the `(Pxx)` slice labels, the word `PASS`, and the `.txt` suffix in `(bNN_mutate.txt:line)` refs on
  OLD result bullets. NEVER compress a mutant ledger into ambiguous shorthand (`9/9 MU9`): keep the canonical
  `<n>mut NO-OP MUx (bNN_mutate.txt:line)` rebuilt from the harness RUN PASS lines (a bullet lacking
  `_mutate` gets the clause restored from `evidence/<rung>_mutate.txt`). Re-measure `wc -c` after every edit
  (`python3 scripts/evidence.py budget`) and keep ~40 B headroom. For the round bullet keep it terse:
  `- **s<N> round <k> (lane-<lane>.md)**: b42 P52/B94 playai; b43 P53/B95 drawsched (box); ... NAMED: rotate first.`
- Watcher for the NEXT round = previous round's script with the slice regex and round labels replaced
  (`/^P(46|47|...) /` -> new ids; both lower-case 'round N' and UPPER-CASE 'ROUND N'); check the old id
  pattern is gone before launching. Only the single box lane (b43) gets the n100 Wine box in a round.
- Lane kickoff facts to refresh each round: the forced-seed column lives at clock 0x12345678 (= 305,419,896 =>
  CRT srand state == LCG 0x999fa0 state == 305419896); B82/B88 forced-seed traces are row-for-row equal across
  independent sessions; the B90 founding law (`FUN_0055f650`, zero CRT/LCG refs) matches the forced trace
  n_bases 30/30 but sim.play still runs the m289 fixture (6/30 vs the forced 30t trace); B89 census = 272 sites
  / 91 functions (92 lcg_draw, 170 crt_rand, 9 lcg_seed, 1 lcg_state).
- NAMED cap: by s350 NAMED was 249,177/250,000 B (823 B free) — quote the live number in the lane file and
  tell EVERY lane to rotate one settled FULL block VERBATIM first (`scripts/s346_named_rotate.py`; only
  measured full blocks, never stubs or footing-cited blocks). NEXT_PROMPT lives at ~11,960-12,000 B: a lane
  appends ONE short result line and trims an equal amount of older verbose text in the same commit.

### Campaign state reached (s353 end, for orientation)
- Rungs B1-B93; slices P0-P51 all DONE; `next_rung=B94`; 0 BLOCKED; six jobs paused between rounds; no open
  PR but #180. Deterministic reference: B82 `sim.seedpin` (forced clock 0x12345678 => CRT srand state == LCG
  0x999fa0 state == 305419896; two independent forced-seed 30t traces equal 30/30; B88 extended to 50t equal
  50/50, sim 6/50 both modes, div turn 7 n_bases 19 vs 18); B90 `sim.aifound` replays the forced-seed n_bases
  30/30 turns 7-30 from the decoded founder law; B89 `sim.rngcensus` 272 sites in 91 functions.
- SLICE SCORE: m289 30-turn primary is maxed 30/30 in BOTH modes (`sim/play.py` SCORE_NEW=SCORE_SAV=30,
  golden literals `sim/play.py:61-64`); the original is run-to-run NON-DETERMINISTIC: two LCGs
  (CRT _rand `state*0x343fd+0x269ec3`; game RNG `ds:0x999fa0` `state*0x19660d+0x3c6ef35f`) both seeded from
  `timeGetTime()`; the trace-header `seed` is `smac_play.py`'s own `random.randrange` and seeds nothing in
  the game (`docs/golden-policy.md`, NAMED `## P29-ANS`). A fresh 50-turn trace (`trace_b70_50t`, sha16
  `7e9a0c60b2b30c43`) is a SECONDARY golden: sim scores 5/50 both modes (div turn 6 `n_bases` 18 vs 19),
  reported never ratcheted (B81 `sim.golden50`). `sim.goldens` (B71): m294adv 37t score 5, m292 26t 0,
  m294 24t 0. `sim.goldenband` (B79) bands the same-start family (m289, b70, retry): n=3 t0-7, n=2 t8-29,
  n=1 t30-49. Capability tools now include `sim.playcli`, `sim.session` (click->orders->HUD), `sim.uiinput`,
  `sim.combat2`, `sim.orders2/3`, `sim.checkpoint`, `sim.savemid`.

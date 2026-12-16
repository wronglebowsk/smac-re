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
   command + expected PASS token + evidence path + oracle (no '|' inside a field).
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
  endpoint died, not the lanes. Check `ssh paul@192.168.1.12 systemctl is-active llama-swap` and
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

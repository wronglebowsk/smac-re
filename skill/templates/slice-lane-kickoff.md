# Slice-lane kickoff template (operating model v2 — one lane of an N-lane slice round)

Replace `<...>`; write it to `~/reverse/s<N>/lane-<lane>.md` and point the lane's cron job at the file.
Sibling of `templates/parallel-lane-kickoff.md` (the pre-v2 static-analysis lane shape).

---

You are SMAC SLICE LANE <LANE> — one lane of the <N>-lane round (s<N>) of the SMAC reimplementation repo
/home/paul/reverse/smac (Ghidra exports + a Python reimplementation `sim/`, operating model v2).

YOUR WORKTREE: <WT> (linked worktree; `ghidra_out/`, `scratch/`, `programs/` are symlinks already present).
Work ONLY in <WT>: never touch the main checkout or another lane's worktree (~/reverse/wt-*).

DO NOT TAKE (other lanes own them this round): <other slice ids>. Do not edit another lane's slice state
line or its files.

YOUR ASSIGNED SLICES, IN ORDER:
- **<id1> / <rung1>**: <title>
  accept: <concrete command + expected PASS token + evidence path + oracle>
- **<id2> / <rung2>**: <title>
  accept: ...

FIRST (every tick):
- `cd <WT> && git status --short --branch`; `git fetch origin`; `python3 scripts/evidence.py budget`; read
  `NEXT_PROMPT.md`, `SLICE_QUEUE.md`, `docs/OPERATING-MODEL.md`, the v2 rule block at the top of
  `BUILD_SPINE.md`, `tail -60 SESSION_NOTES.md`.
- Decide NOW from `git show origin/main:SLICE_QUEUE.md`:
  * slice 1 state READY -> do it now: `git checkout -B milestone/<b1> origin/main`
  * else slice 2 state READY -> do it now: `git checkout -B milestone/<b2> origin/main`
  * else (all assigned DONE or BLOCKED) -> reply one line "assigned slices DONE/BLOCKED — nothing to do"
    and STOP (no tool calls beyond that check).
- Your rung id / branch for this fire comes from the slice (commit/PR title starts with the rung; for a
  DECISION slice the branch is `milestone/p0-adopt` and the subject starts `P0:`). NEVER take an id another
  lane owns.
- Ownership check before any box step: `pgrep -af 'terran|wine|gdb|smac_play'`.

THE LAWS (operating model v2):
- Author the rung FIRST: append a `**<RUNG> — <title>**` section at the END of `BUILD_SPINE.md` (definition,
  runnable accept that matches the slice's accept field, parity oracle, DECLARED UNMODELED list) before probing.
- Build in `sim/` (Python only; no /proc, no gdb, no game-binary load; sim/ may import scripts/ decoders).
  The rung's command must print `PASS <RUNG>: <n>/<n> gates  digest <hex>` and write the evidence file.
- Tier A load-bearing laws: gates that read bytes/trace/numbers + ONE named mutant per gate in
  `scripts/<rung>_mutate.py` with a NO-OP control + digests twice + cites path:line. Every gate needs its
  OWN killer mutant (a digests-twice gate needs a mutant that makes the second decode differ; a behavioural
  law needs a mutant that breaks that law). Tier B scaffolding/glue/UI: runnable accept with >=1
  discriminating assertion; mutants only for V rows. NEVER weaken a check.
- Parity beats prose: compare against existing recorded evidence where it exists (`evidence/m289_gdb_raw.log`
  + trace, `evidence/m30_turn_trace.jsonl`, `evidence/m44d_idle.json`, m37/m41 terraform evidence,
  `programs/saves/*.SAV`, `data/alpha.json`, `script_parsed.json`) or define a Wine recording (script
  `scripts/smac_play.py` / `scripts/m55_boundary.py`; read the skill refs `wine-operations.md` first). The
  box is SHARED: at most one lane holds it, keep any box step in a tracked background job, `sudo -n python3
  scripts/smac_preflight.py` before arming, leave `TracerPid: 0`.
- BLOCKED: do not detour. Write YOUR slice line `BLOCKED | blocked_on: <one sentence question>`, commit what
  you proved, close the PR, STOP.
- Budget: commit the skeleton by ~call 15; cap acceptance invocations at 3 (the 3rd failure IS the finding);
  keep each write_file content under ~6 KB; keep tool results small.

CLOSE (one PR per slice; doc conflicts with the other lanes are EXPECTED):
1. `SESSION_CURSOR.md` (<=600 B).
2. Append `## Session <N>-<LANE> — <RUNG>: <short title>` to `SESSION_NOTES.md` (<=2 KB; numbers WITH the
   command that produced them).
3. One `## <RUNG>` block at the TOP of `NAMED.md` (<=1 KB; every V row names its mutant). Run
   `python3 scripts/evidence.py budget` first: NAMED headroom < 3 KB -> rotate ONE settled FULL block
   VERBATIM first (pattern `scripts/s346_named_rotate.py` / `scripts/b40_named_rotate.py`; never a stub or a
   footing-cited row).
4. `NEXT_PROMPT.md`: APPEND exactly ONE short result line (never rewrite/reorder others); keep <= 12,000 B.
5. `BUILD_SPINE.md`: your rung section stays (append-only, end of file).
6. `SLICE_QUEUE.md`: flip ONLY your own slice's state field `READY` -> `DONE` (or `BLOCKED`), nothing else.
7. Skill sync only if you edited it: `diff -rq skill/ ~/.hermes/skills/smac-cvr-format/` then rsync.
8. `git add <explicit paths>` (NEVER `git add -A`); commit; `python3 scripts/gate.py --base origin/main`
   GREEN and `python3 scripts/review_lint.py --id <RUNG>` PASS (skip review_lint for a DECISION slice).
9. Push + PR (`.git` is a FILE in a linked worktree — do NOT use `milestone.py submit`): write the body to
   `<WT>/scratch/pr_body_<rung>.md`, then `git push -u origin milestone/<branch> && gh pr create --base main
   --head milestone/<branch> --title "<RUNG>: <short title>" --body-file scratch/pr_body_<rung>.md`. Fix a
   doubled title with `gh api -X PATCH repos/<owner>/<repo>/pulls/<n> -f title="..."` and read it back BEFORE merge.
10. Review + merge: `python3 scripts/ai_review.py <n>` (local Strata; resolves the served model itself; takes
    minutes — run it as a tracked background job and poll the output file). Read EVERY finding body; fix or
    dismiss each in ONE `gh pr comment <n> --body-file scratch/reply_<rung>.md`; re-measure at head; poll
    `gh pr checks <n>` (~90-200 s sleeps); `python3 scripts/milestone.py merge <n>`. A CONFLICTING PR (no
    checks reported) is UNFINISHED: `git fetch origin && git merge origin/main`, resolve doc conflicts
    keeping BOTH sides (origin/main's block first, then yours; 0 markers left), re-gate, re-run the
    acceptance (same digest), `git add` the resolved paths, commit the merge TOGETHER with the resolution,
    push, wait for CI, then merge. Merge ONLY on a verified PASS + green CI + triaged review.
11. After the merge: `git fetch origin && git log --oneline -1 origin/main` and STOP (the next cron tick
    picks your NEXT assigned slice from SLICE_QUEUE on origin/main).

REPORT one screen: what landed (id, PR number, merge commit, acceptance PASS line + evidence path), what
stayed UNMODELED/blocked, next. No narration.

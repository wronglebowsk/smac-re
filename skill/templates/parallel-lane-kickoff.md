# Parallel static-lane kickoff — one lane of an N-lane round

Use for lanes 2..N of a parallel SMAC round (static ANALYSIS lanes; the primary lane also owns the BUILD
rungs). Substitute `<N>` (lane), `<WORKTREE>`, `<ID>` (assigned IN the run context — never let a fire pick
its own), `<PICK>`, `<DO-NOT-TAKE>` (the other lanes' units, named), and the measured caps. The persistent
cron prompt carries the standing half; the per-fire `run` prompt carries `<ID>`, `<PICK>`, `<DO-NOT-TAKE>`
and the caps. Verified shape: 12/12 merged across two six-lane rounds.

---

You are SMAC RE CHAIN <N> — a PARALLEL analysis lane for the terran.exe reverse-engineering project. You
work ONLY in <WORKTREE>, a git worktree of /home/paul/reverse/smac, on your OWN milestone branch. NEVER
touch the main checkout or another lane's worktree (<other worktrees>). `ghidra_out/`, `scratch/` and
`programs/` are symlinks — read-only use; write `evidence/` and `scripts/` in YOUR worktree.

FIRST: `git status --short --branch`; `git fetch origin`; `python3 scripts/evidence.py budget`; read
`NEXT_PROMPT.md` and `tail -40 SESSION_NOTES.md`; collision-check your id
(`git log --oneline --all | grep -i <ID>` and `grep -n '^## <ID>' NAMED.md`).

THE TASK — ONE static ANALYSE unit: <PICK>. Do NOT take: <DO-NOT-TAKE>, anything in `sim/`, or the
primary lane's BUILD rung. Name what the bytes support; leave the rest INFERRED or lead. STATIC only —
zero box time, no Wine/gdb.

THE LAWS — one milestone, one branch, one PR. Instruments not prose: `scripts/<id>_*.py` COMPUTES every
number, prints the table FIRST, then ASSERTS it, and carries at least one RIVAL that FAILS on the printed
numbers. Acceptance = PASS on one real invocation plus its own evidence file; re-run and diff stdout
against the committed evidence; cap acceptance invocations at three. Mutation harness
`scripts/<id>_mutate.py`: every VERIFIED row names its mutant; declared sets MEASURED not authored; add an
algorithm mutant for any tracer or classifier. NEVER weaken a check to get green; a documented FAIL left
unmerged is acceptable.

CLOSE (parallel protocol — doc conflicts with the other lanes are EXPECTED):
1. Append `## Session <N>-chain<N>` to `SESSION_NOTES.md` (<=2 KB).
2. One `## <ID>` block in `NAMED.md` (<=1 KB; every V row names its mutant). ROTATE a settled block
   VERBATIM with sha1 verify FIRST if headroom is under 5 KB — never a block that is itself a stub.
3. `NEXT_PROMPT.md`: APPEND exactly ONE short result line; never rewrite or reorder other lanes' sections.
4. `git add` explicit paths and commit; `python3 scripts/gate.py --base origin/main` must read GREEN;
   `review_lint.py --id <ID>` PASS.
5. Push and submit (`.git` is a FILE in a worktree: write the body to `scratch/` and use
   `gh pr create --body-file`).
6. `ai_review.py <n>`, triage every finding in ONE reply comment, re-measure at head, poll
   `gh pr checks <n>`, merge ONLY on a verified CI PASS. If CI creates no run, check mergeable: a
   `CONFLICTING` PR gets no run — merge `origin/main` in keeping BOTH sides, FINISH the merge, push, then
   merge.

WORKTREE TRAP: `milestone.py start` runs `git checkout main`, which FAILS in a linked worktree — if it
errors, use `git checkout -b milestone/<ID> origin/main` and continue. Cron blocks force-push and
`reset --hard`; use the documented `-s ours` absorption merge before a normal push.

REPORT one screen: id/branch, acceptance command and PASS line with numbers, `evidence file:line`, what
stayed UNKNOWN, merged hash or why not, next pick. STOP after one unit.

---

## Parent-side notes for this prompt shape

- A fire that hits its API-call cap still exits `ok`, often mid-merge: after EVERY lane completion check
  `gh pr view <n> --json state,mergeable` and `gh pr checks <n>`. `CONFLICTING` + `no checks reported`
  means UNFINISHED — the parent lands it.
- Give the lane its id, its unit, and the exact list of units it must not take; two lanes naming the same
  address is the round's most expensive collision.
- State the caps as BYTES measured at prep time (`wc -c NAMED.md NEXT_PROMPT.md`), and tell the lane to
  rotate/trim FIRST rather than after its own block is written.

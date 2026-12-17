# Golden policy under the original's run-to-run RNG — P29 / B81 answer

Status: measured answer to P29's `blocked_on` (s351 lane b43). Evidence: `evidence/p29_rng.txt`,
`evidence/b70_blocked.txt`.

## The question

P29's original accept assumed a fresh 50-turn run from the standard start would carry the m289
30-turn golden prefix ("the first 30 must equal m289; turns 31-50 are the new ground"). B70 measured
that a fresh run does not: 10/30 rows equal, first mismatch 6th turn (year 2156, `n_bases` 19 vs
m289 18), and a same-save retry is a third trajectory (`evidence/b70_blocked.txt:5-8`). P29 asked:
fresh independent run golden (sim re-scores 5) or extend the horizon from an m289 turn-30 state?

## What was measured (sources of randomness)

1. **The trace header `seed` seeds nothing in the game.** `scripts/smac_play.py:2994` draws
   `run_seed = random.randrange(1 << 31)`; the comment at `scripts/smac_play.py:3047-3049` states it
   is the RUN seed because `scripts/smac_state.py` exposes no game RNG seed, and the trace pins the
   start state instead. `scripts/smac_state.py:19-32` has no RNG address.
2. **The game has two RNGs.** (a) CRT `_rand` (0x64c6f0): state in the per-thread block
   (`FUN_00651cb0` = TlsGetValue, `ghidra_out/shard_023.c:4804-4830`), stepped
   `state = state*0x343fd + 0x269ec3` (`shard_023.c:213-220`), default state 1
   (`shard_023.c:4795-4800`); `srand` is `FUN_0064c6e0` (`shard_023.c:195-202`) wrapped by the
   "Reseed to %d" helper `FUN_00530510` (`shard_013.c:20523-20527`). (b) The game's own LCG at
   `ds:0x999fa0` (`FUN_00625a0f`, `shard_020.c:15694-15708`): `state = state*0x19660d + 0x3c6ef35f`,
   result `((state & 0xffff)*(hi-lo) >> 16) + lo`; wrappers `FUN_00625ad4` (`shard_021.c:13-18`,
   ECX set to `0x999fa0` at 0x625adb) and `FUN_00625af1` (`shard_021.c:35-38`, 0x625afc). Prior
   measurement of that stream as the human tie-break draw: `docs/named-archive-m89-m221.md:109`.
3. **Both are seeded from the wall clock (`timeGetTime`, ms).** `FUN_005804a0`
   (`ghidra_out/shard_014.c:25938-25941`) does `timeGetTime() -> srand` then
   `timeGetTime() -> LCG state`. It is called at scene entry: new-game/start `FUN_00522850`
   (`shard_013.c:12763`), and load/scene paths `shard_014.c:25092, 25554, 25665, 26008`. A second LCG
   reseed from the clock follows world-climate adjust (`shard_015.c:26568-26569`), and a decision
   path brackets an LCG draw with clock reseeds (`shard_015.c:6817-6824, 7490-7493`).
   `DAT_0092a380` is LCG-drawn (`shard_012.c:11710-11711, 11769-11770`) and re-srands the CRT
   (`shard_013.c:12539`).
4. **Neither RNG state is in the .SAV.** The save sections (`SAVE_FORMAT.md:103-118`, read order
   `:27-44`) span 0x927590..0x92a270, 0x94d430..0x95da10, 0x985ab8..0x985dd4, 0x985e5c..0x991698,
   0x92bff0..0x92cff0, 0x92bf58..0x92bff0, 0x92d4a0..0x92fc40 plus units/bases — none covers
   `0x999fa0`, and block B ends at 0x92a270, 0x110 bytes before `0x92a380`. The CRT state is a TLS
   heap block (`shard_023.c:4815-4821`).
5. **Live confirmation** (two fresh loads of m54b_clean.SAV on n100): LCG state at the HUD was
   3613281997 (load A) and 2381211618 (load B); inverting the LCG by 6 steps gives
   3882359551 ms and 3882405436 ms — millisecond clock values 35.9 s / 40.9 s before each HUD read
   (`evidence/p29_rng.txt`, LIVE PROBE). Unchanged over 3 s idle; the two loads differ.

## The answer

- **The original cannot be replayed from a save.** Both RNGs are re-seeded from `timeGetTime` when
  the game loads the scene; neither state is saved, and the recorded trace never captured the seed.
  This is why m289, b70 and the retry are three trajectories from the same bytes
  (`evidence/b70_blocked.txt:7-8`).
- **Extending the horizon from an m289 turn-30 state is impossible**, not merely unavailable: no
  m289 turn-30 save exists, the seed of that session is unrecoverable, and a reload of any turn-30
  save would re-seed from the clock and continue a different trajectory.
- **A fresh independent 50-turn run is a valid observation but not a superset of m289.** Scored as
  an exact golden it measures sim's first 5 turns (`evidence/b70_blocked.txt:9-10`), never m289's
  30/30 (`evidence/b45_play.txt:18,31`).

## Policy (what B81 builds)

1. **Primary golden stays m289** (30 turns, score 30/30 both modes, pins `sim/play.py` SCORE_NEW /
   SCORE_SAV = 30) — never weakened by a 50-turn trace.
2. **The 50-turn golden is a pinned fresh independent trace**: `evidence/trace_b70_50t.jsonl`
   (sha16 `7e9a0c60b2b30c43`, 50 rows years 2151..2200, start 2150/18/pl3/1/6, seed field is the
   harness seed only). Built as `sim.golden50` (B81's accept command; no `sim.play`/`sim.board` flag
   was added): it reports sim's exact score against the trace (measured 5 both modes: first
   divergence turn 6, year 2156, `n_bases` 18 vs 19) alongside m289's 30/30, plus the per-turn table.
   The 50-turn score is **reported, not ratcheted and never a regression bar**; its turns 31-50 are
   the recorded new ground.
3. **Same-start-family traces are separate samples** (m289 prefix, b70 50t, retry 8t): the band over
   them belongs to P38/B79 `sim.goldenband`, not to an exact golden; no field is "expected" to equal
   another run's.
4. **Seed-controlled replay is the only route to an exact reproducible original trace**, and it is
   DECLARED UNMODELED here: it would pin `timeGetTime` at the seed sites (`shard_014.c:25938-25941`,
   `shard_015.c:26568-26569`, `shard_015.c:6817-6824, 7490-7493`) and re-record twice for equality.
   Not built in this fire.

## B81 sharpened accept

`python3 -u -m sim.golden50` prints `PASS B81: <n>/<n> gates  digest <hex>` and writes
`evidence/b81_golden50.txt`; gates (Tier A, named mutants in `scripts/b81_mutate.py`, NO-OP control,
digests x2):
- G0 pins `trace_b70_50t` sha16 `7e9a0c60b2b30c43`, 50 rows, header start 2150/18/pl3/1/6, years
  2151..2200; m289 trace pin unchanged.
- G1 comparator identity: score(50t vs 50t) == 50; a one-cell perturbation is rejected.
- G2 sim vs 50-turn golden == 5 both modes (div turn 6, `n_bases` 18 vs 19); m289 prefix vs the
  same trace == 10/30, first mismatch 6 — recorded as NOT a prefix-preserving extension.
- G3 primary scoreboard anchors: `sim.play --new/--sav` vs m289 stays 30/30; the 50-turn golden
  never writes SCORE_NEW/SCORE_SAV.
- G4 determinism: the report digest is identical across two runs.
DECLARED UNMODELED: clock-seeded deterministic replay; distribution band (B79); no exact target
beyond what the comparator measures for turns 31-50.

# Session notes archive — sessions 342-346

Rotated out of `SESSION_NOTES.md` by `scripts/session_rotate.py` to keep the hot
file readable in one context window. Same evidence file paths apply.

Older sessions: `docs/sessions/sessions-342-343.md` — the hot file cites only THIS archive, so
the chain onward lives here; without this line the older archives are orphans (s292).

## Session 342-chain6b — M393: the second agenda pair (+0x588/+0x590) has NO producer; two of its three reads are dead under the measured invariant

- **ACCEPT** `python3 -u scripts/m393_pair2_writer.py` -> **`PASS M393: 31/31`** `72f86628daea0dd9`
  (`evidence/m393_pair2.txt:106`), x2 identical (`evidence/m393_twice.txt:106`); **19/19**
  (`evidence/m393_mutate.txt:22`); static, zero box.
- **GEOMETRY**: stride 0x59c read at TWO scorer sites (`0x522dd3..de`, `0x522e62..6d`, `:19-26`);
  anchors `0x927b14/18/1c/20`; slot0 `0x927590`; `0x2ce0` = 8*stride.
- **NO PRODUCER, four censuses**: disp32 incl. every RMW op (`:27-29`: 0 at 0x588/0x590, 2 in-block
  at `+0`); per-function offset-folded tracker, reset at 10,227 function starts (`:32-49`), whose 6
  CONTROL hits are the randomizer's own first-pair stores (`0x5a1180/83/85`, `0x5a11d1/d4`,
  `0x5a120a`) and whose pair hits are **0**; string ops `rep stos/movs` **0** (`:50`); the 12
  window candidates (`:51-65`) all in functions with 0 in-block references; pair pointer seeds **0**
  (`:68`). 64,779 stores classified.
- **IMAGE** (`:13-14`): block inside `.data`'s virtual extent, past its file-backed end (0x6a9000)
  -> loader-zero, no static init. **ONLY BYTE WRITER = TRANSPORT** (`:72-77`): `FUN_00596540`
  de-obfuscates `fread` (`0x596578`) into `[ebp+0x8]`; args (file, 1, 0x2ce0, 0x927590); 20
  writer-shape sites enumerated, 0 on the pair -> **producers 0**.
- **READS**: 8 refs, 4 per field, all mov/cmp, 0 stores (`:78-88`). Under `pair2==(0,0)` the picker's
  `candidate==pair2` skip needs a comparable choice 0 (`and ecx,3` zero-skips) and the scorer's match
  needs a NONZERO grid cell equal to `choice2==0` - both impossible (`:97-99`); the mirror branch
  `A.pair1==B.pair2` reduces to `A.pair1==(0,0)`, and slot 0's first pair IS unset, so it FIRES
  (`:100-104`) - the one live read. Reserved field: its unset 0 is a VALID category.
- **PITFALLS**: (1) a `NONSTORE` list that contains `add/or/and/inc/rep` hides RMW and string stores -
  classify by destination, reads only. (2) seed `mov reg,imm` ABSOLUTELY (what makes `[edi-8]`
  visible) but reset per function; exclude `ebp/esp` bases (8 `esp+1388` false positives).
  (3) `disp==0x588` cannot see `0x927b18` - key on the AGGREGATE address.
- **NEXT**: the masked-agenda reader set (which callers reach slot 0), or `+0x594`'s readers.

## Session 344 — B40: the expel host FUN_0053f9f0 — counter-gated `0x551d70(...,0x2)` + `0x551cf0(...,0x100000)`

- **MODE**: `track_mode.py` -> `MODE=BUILD next_rung=B40`. B40 was not in `BUILD_SPINE.md`; authored there FIRST.
- **ACCEPT**: `python3 -u -m sim.expelhost` -> `PASS B40: 9/9 gates` `0e18b5762f3e6980`
  (`evidence/b40_expelhost.txt:46`), x2 identical (`:45`); `scripts/b40_mutate.py` 12/12 = 11 killers +
  NO-OP MU10 (`evidence/b40_mutate.txt:13`), every gate G0-G8 reddened.
- **LAW** (`:12`, `:17`): FUN_0053f9f0 (242 insns) sweeps units (`0x933278`, stride `0x34`) and relocates
  arg2's units off arg1 land (`0x5ab240`+`0x5ab320` H): ring 8x4 (`0x6784a0`/`0x6784c4`, lim `0x20`)
  anchored on the SAVED origin, never breaking, then FALLING THROUGH to the base teleport
  (`0x4e3700` = nearest-base ORACLE by Manhattan; base `0x95da10`, scale 304) - one unit counts 2.
  Only count>0 calls `0x551d70(f=arg2,p=arg1,0x2,1)` (word B) then `0x551cf0(f=arg2,p=arg1,0x100000,1)`
  (word A; lease 0). NAMES transposed (f=[ebp+0xc]); all 13 calls direct, family reached EXACTLY twice.
- **FILTERS** (`:22`): owner +0xe, type byte 0xb, land>=0x60, tile owner +7, veto rec+8&3 -> rec+2&0xf,
  mask `0xfcffbdff` x2, scales 52/52 (type-word seeded)/304/144. **PARITY** `:39` (M375 line 66:
  0053fcc4 / 0053fc90); six rivals fail `:42`; digests twice `:45`.
- **REVIEW #429**: 3 P1 + 7 P2 triaged and fixed in commit 2 (MU11 G8, MU12 fall-through, family call
  census, counter pair law, chain seeds, tight pushes, nearest-base oracle, sha pins, rotate row
  coverage, docs wording); reply on the PR.
- **DOCS**: B31 -> `docs/named-archive-b40-b31-rows.md` sha1 `332942a7ea33acb393051761b97d742bc2849eee`
  (8/8 rows; `b40_named_rotate.py --verify` PASS); NAMED 248,618 B; live skill (newer superset) rsynced.
- **UNMODELED**: helper bodies as world oracles; BSS ring tables/flags; noun of mask `0xfcffbdff` and
  `+0x11`/`+0x27`; live caller. **NEXT**: `track_mode.py` (B41) / masked-agenda reader set (M393).

## Session 345 — OPERATING MODEL v2: the playable slice is the metric

- **WHY** (`evidence/opmodel_s345.txt`): 8 wks / 449 commits; milestones to M393/B40 (237 M<n> + 50
  B<n> subjects); C4/C5/C6/U1/U2/R2 todo (`:9-14`); `sim/play.py` absent, `sim.headless` = turn clock
  + idle energy (`:15-16`); scripts 147,313 lines vs sim 21,719 = 6.78x (`:6-8`). Rules:
  `docs/OPERATING-MODEL.md`.
- **CHANGES**: metric = SLICE SCORE (`sim.play` vs golden trace, computable from P5); pick =
  `SLICE_QUEUE.md` (P1..P6 capability slices + P0 DECISION head); `scripts/track_mode.py` rewritten —
  MODE=DECISION (pending decision) > BUILD (READY head) / ANALYSE (BLOCKED question) / ERROR
  (malformed queue) / empty; full-history rung scan; `scripts/test_track_mode.py` 7/7 (incl. shipped
  queue head); proof tiering A/B/C; `docs/ADOPT-VS-BUILD.md` (P0 spike; pre-scan
  `evidence/p0_prescan_s345.txt`: glsmac 55,366 loc C++, 123 .gls.js game/UI scripts incl.
  attack_unit/production/economy, research 0 by name, prebuilt binary missing 4 libs); parked:
  M364-M393 bit archaeology, netcode, UI polish.
- **TOOLING**: `scripts/ai_review.py` resolves the served model at run time ($AI_REVIEW_MODEL ->
  /v1/models loaded (dict or str status) -> constant; --model); docs/AI-REVIEW.md updated.
- **REVIEW #430**: 2 P1 + 8 P2 triaged+fixed (DECISION head + ERROR on malformed queue, slice-score
  wording P1-P4/P5, resolve_model contract, full-history rung scan, OSError catch, real-queue test
  case, evidence scripts + cites, concrete accepts). **NEXT**: P0 adopt-vs-build spike, then P1/B41.

## Session 346 — overnight round prep: NAMED rotation + slice queue extended to P11

- **rotated** B15/B16/B21/B23/B20/M276/M328 VERBATIM (byte-exact incl. trailing blank lines) ->
  `docs/named-archive-s346-rows.md` (`scripts/s346_named_rotate.py --verify` PASS: 7/7 sha1 printed,
  bidirectional path-token coverage, claims deleted 0); NAMED 248,618 -> 240,939 B (9.1 KB headroom
  for the 6-lane round).
- **queue**: added P7 (B47 terrain yields+terraforming), P8 (B48 save/load round-trip), P9 (B49 pop
  growth), P10 (B50 support+morale), P11 (B51 diplo action layer) so round 2 can run 6 lanes
  (P5/B45, P7-B51). Round 1 lanes: P0 (adopt-vs-build decision), P1/B41, P2/B42, P3/B43, P4/B44, P6/B46.
- **operating model v2 unchanged** (track_mode -> MODE=DECISION slice=P0 on main).

## Session 346-b41 — B41: new game from scratch in sim (pods -> scan/dispatch/ledger -> write -> re-parse -> play)

- **BUILD** `python3 -u -m sim.newgame` -> `PASS B41: 10/10 gates  digest 77d48caeb9fe3213` (`evidence/b41_newgame.txt:49`), two in-process builds identical, written-image sha `1be1d97caa11e29d`; `python3 -u scripts/b41_mutate.py` -> `RUN PASS 12 mutants, NO-OP MU10` (`evidence/b41_mutate.txt:13`).
- **what**: `sim/newgame.py` composes B14 scan -> B13 dispatch -> B10 ledger -> B8 writer (`bases_override`) -> B2 `save.parse` -> B6 `headless.simulate` 5 turns; 6 inputs sha256[:16]-pinned (m54b_clean.SAV, m289 log/census/trace, planet.MP, alpha.json).
- **numbers**: pod round-trip 7/7; scan 7/7 esi==0 site val>0 ([12,11,6,1,1,1,15]); ungated rival loses fac1(27,29); op stream 9/9 pre-counts match, peak 24 end 23 == census POST 23; 5 surviving / 2 LIFO-destroyed foundings; image grew exactly 5 x 304 B to 244,059 B, tail identical; re-parse 23/23 records; play year 2150->2155, 7 factions x 5 rounds.
- **UNMODELED**: procedural planet generation + pod placement (`FUN_0059ce10`); pods are scenario markers, not in the unit array; 30-turn clock to POST year 2180 belongs to B21; base unit/queue interiors pass through.
- **DOCS**: NAMED ## B41 block at top; BUILD_SPINE B41 section; NEXT_PROMPT result line; SLICE_QUEUE P1 -> DONE; live skill rsynced (newer superset: slice-queue-rounds ref + slice-lane-kickoff template).
- **REVIEW #432**: 10 findings triaged — fixed G2 events/golden tie + narrowed cnt claim, G4 ungated target-coordinate check (+MU12), G7 owner-qualified absent check, G8 history rounds/distinct factions, real second digest printed, build() do_print removed; dismissed P2s (NAMED shorthand = repo convention; golden parity constants = oracle values; LIFO identity structural).
- **NEXT**: P8/B48 save/load round-trip.

## Session 346-b46 — B46: UI skeleton headless render (Tier B, 8/8)

- **ACCEPT**: `python3 -u -m sim.ui --shot` -> `PASS B46: 8/8 gates  digest 2aadba087d2ed01d`
  (`evidence/b46_ui.txt:32`), writes `evidence/b46_ui.png` (1280x768 RGB, 104,671 colors,
  sha256 `11154e5e39255bfc5201a5219a64e812...` deterministic, `:31`). Discriminating gate:
  SCENARIO->MAPMENU rival fails (`scripts/b46_mutate.py` 2/2 incl. NO-OP `:2`, MU1 `:3`,
  `evidence/b46_mutate.txt:5`).
- **GATES**: 1,357 panes (`:9`); TOPMENU 7 items (`:10`); 10 setup captions (`:11-20`); PCX
  1024x768 (`:21-22`); CVR Ni.cvr v10.1 5/5 objs 12 frames 22,550 vox 149 colors (`:25`);
  routes all exist (`:26-29`).
- **CORRECTION**: `programs/turn.flc` (4,473 B) has **20** frames @128 with sizes
  1081 + 5x196 + [132,120] + 4x196 + [120,132] + 5x196 + 16 = 4,345 -> EOF (`:23-24`).
  The skill's "1081+18x196+16=4473" was arithmetically false (4,625); fixed in
  `skill/references/ui-assets.md`. Frame 0 sha16 `ddf0b9bc6b8b7dc1`.
- **UNMODELED**: pane->pane edges (chain order inferred), widget geometry beyond `xs`, TTF
  text (PIL default font), FLIC chunk types beyond turn.flc frame 0, CVR voxel blit, `#wave`,
  `$NAME` substitutions. No box/proc/gdb.
- **NEXT**: P7/B47 terrain yields + terraforming.

## Session 346-p0 — P0 DECISION: adopt-vs-build verdict = BUILD on sim

- **spike** (`evidence/p0_adopt_vs_build.txt`): `apt-get install -y libsdl2-image-2.0-0 libglew2.2
  libossp-uuid16 libyaml-cpp0.8` -> `ldd ... | grep -c "not found"` 4 (`evidence/p0_prescan_s345.txt:12`)
  to 0 (`:67-77`, `:95-103`); prebuilt `GLSMAC v0.3-75cb87e` (`:142-144`) runs under
  `LIBGL_ALWAYS_SOFTWARE=1 xvfb-run` (`--help` `:103-140`), no fresh build needed.
- **data load FAILS**: `--smacpath /home/paul/reverse/smac/programs --quickstart` ran 40 s (exit 124,
  only accounts.yml, `:146-150`); Xvfb screenshot OCR "Unable to find SMAC installation. Enter SMAC
  path:" (`:151-154`). Detection (`:166-170`) needs terranx.exe+fonts+wav and ResolveBuiltins needs
  all 80 builtins; programs/ 56/80 (`:155-165`): no terranx.exe, 0 wav, no arialb/i/r.ttf, 11 SMAX pcx.
- **scripts** (`:171-191`): 952 lines game+rules (`:177`); research 0 matches in scripts (`:178-179`)
  and src/ (`:188-189`); no AI identifier (`:190-191`); no save module/.SAV (`:186`); combat
  placeholder (`:183-184`); rules.gls.js 4-line stub, alpha.txt never read (`:180`).
- **verdict**: `docs/ADOPT-VS-BUILD.md` -> BUILD on sim (data coupling blocks a solo game, 3/6
  capabilities missing/placeholder); P0 DONE in SLICE_QUEUE.md. REVIEW #435 fixed: NAMED rows OPEN
  (DECISION, no gate), cites split, src/ research+AI greps added, skill refs shipped.

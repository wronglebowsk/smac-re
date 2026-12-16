# Session notes archive — sessions 346-346

Rotated out of `SESSION_NOTES.md` by `scripts/session_rotate.py` to keep the hot
file readable in one context window. Same evidence file paths apply.

Older sessions: `docs/sessions/sessions-342-346.md` — the hot file cites only THIS archive, so
the chain onward lives here; without this line the older archives are orphans (s292).

## Session 346-b43 — B43: BLOCKED on the attack-resolution law (order half proved)

- **PICK**: lane B43, slice P3 (`SLICE_QUEUE.md` P3 READY on origin/main); rung B43 authored in `BUILD_SPINE.md` first. No box/proc/gdb.
- **BLOCKED**: P3's accept needs recorded fight outcomes; none exists: G2 reads `scripts/smac_play.py` 3066 lines, 0 `attack` occurrences, 51 ORDER_*/FOUND_* string labels with no attack/combat/fight label; 0/392 `evidence/*.jsonl` carry a quoted hp/damage/morale/fight key; `docs/pick-archive.md:1288` "Generate a combat/tech/victory pick before taking one: no footing exists" (`evidence/b43_blocked.txt:12-13`). Needed: an attack order in `smac_play.py`, then preflight + `smac_play.py --turns 3 --orders-per-turn 1 --tag b43fight`.
- **PROVED**: `python3 -u scripts/b43_probe.py` -> `PASS B43-PROBE: 3/3 gates  digest 38b534c38cbadbc0` (`evidence/b43_blocked.txt:16`; digest over the rendered gate lines, artifacts read twice, identical). G0: 6 `evidence/trace_m102hit*` runs record key `l` -> order 0->1 `sentry`, `verified true` (units 2/6/10/13/5/18), matching `#ORDERS[1]` Sentry/Board Transport key L (`:3-9`). G1: alpha `#ORDERS` 9, `#MORALE` 7, `#WEAPONS` 21, RULES `Combat ...` rows are exactly 21..41 (`:10-11`). `python3 -u scripts/b43_mutate.py` -> `RUN PASS 11 mutants, NO-OP MU4` (`evidence/b43_mutate.txt:12`), one killer per measured literal.
- **UNMODELED**: attack resolution (hit chance/damage/morale loss); `0x4cffa0`/`0x4cdc70` target-dispatch reading is INFERRED (NAMED names), not gated.
- **REVIEW #434**: 10 findings triaged — digest re-derived from rendered gate output, artifacts read twice; G2 now parses ORDER_* tables (AST) + regex fight keys; per-literal mutants MU5-MU11 added; shard_012 claim narrowed to name presence; `:16` is the PASS line (it contains the digest).
- **NEXT**: P3 BLOCKED on the recorded question; next lane fire picks P10/B50.

## Session 346-b42 — B42: research slice (chooser eligibility, depth/rescale, ledger, M90 parity)

- **MODE**: P2/B42 READY on origin/main; branch `milestone/b42`.
- **ACCEPT**: `python3 -u -m sim.research` -> `PASS B42: 7/7 gates` `d53e4aa1f5cb07a0`
  (`evidence/b42_research.txt:10`), x2 identical (`:8-9`); `scripts/b42_mutate.py` 11/11 = 10 killers +
  NO-OP MU8, every gate G0-G6 reddened (`evidence/b42_mutate.txt:12`).
- **LAWS** (`sim/research.py`): live tech index = alpha TECHNOLOGY index - 1 (6/6 anchors
  `evidence/b42_research.txt:2`); known/eligibility FUN_005a6cd0 + chooser FUN_005aa030
  (`ghidra_out/shard_015.c:20154-20171`, `:22025-22082`): p1 structural+known bit, known(p2), fac>0,
  both prereqs > -2 (`:3`); depth FUN_005a6d40 + 0x200 rescale `(score<<8)//max(depth p1,p2)` (`:4`);
  strict-max first-index ties, fac 0 -> -1, human+labs continuation -> current project, human
  faction refused without a callback (FUN_00625af1 UNMODELED); ledger completion round
  `start + (need-1)//income` == iterative oracle over 360 combos (`:6`).
- **PARITY** (`evidence/b42_research.txt:7`): M90 traces `evidence/m90tech1.gdblog` +
  `m90tech2.gdblog`: 6 picks match 7-way idx/fac/round agreement (TECH/CHR/ST/RB/A030/ENT);
  4 CONS->pick same-round pairs; picks on rounds {74,77,79} only (CTRL-only 75/76/78 have none);
  fac5 slot 0x957ba8 stable across recordings; names {AGrav,DigSent,Integ,Surface}.
- **UNMODELED**: FUN_005a90a0 scoring (recorded index taken as observation); human leg
  FUN_00625af1; which of the 4 rate ints is the RDT cost; bVar14; 0x200 continuation datum
  0x98adee; the 89th engine slot 0x58 (alpha supplies 88 live rows, so it is out of the modeled
  candidate set); M90 Alloys prereq corroboration (+0=30/+4=7) does not match alpha Subat(11)/
  IndAuto(45) under alpha-1 — flagged OPEN, unused by gates.
- **DOCS**: NAMED ## B42 at rest after B41/B46/B43; NEXT_PROMPT appended one result line;
  SLICE_QUEUE P2 -> DONE (P3 stays BLOCKED from origin); BUILD_SPINE B42 section (authored first) +
  slot-0x58 note. **REVIEW #436**: 6 findings triaged and fixed in commit 2 (human leg refused +
  MU10, rescale floor shape + MU11, pick-round message, empty-mask leaf law, ledger timing
  declared). **NEXT**: `track_mode.py` -> P9/B49 on the next lane tick.

## Session 346-b44 — B44: the AI turn loop (50 turns, no player input)

- **MODE**: `git show origin/main:SLICE_QUEUE.md` -> P4/B44 READY; branch `milestone/b44`; spine §B44 authored first.
- **ACCEPT**: `python3 -u -m sim.ai` -> `PASS B44: 9/9 gates  digest 4c5edb1a92011258`
  (`evidence/b44_ai.txt:44`), digest twice (`:42`); `python3 -u scripts/b44_mutate.py` 10/10 = 9 killers +
  NO-OP MU10 (`evidence/b44_mutate.txt:11`), every gate G0-G8 reddened (G3 by MU1/MU6).
- **RUN** (`evidence/b44_ai.txt:14-22`): 50 turns 2150->2200 from m54b_clean; human slot 3 = 0
  actions; counts (found/walk/continue/queue/complete/discover): fac1 0/0/0/9/7/1, fac2
  0/0/0/10/6/1, fac4 0/0/0/17/14/1, fac5 0/0/190/13/10/1, fac6 6/10/6/25/15/1, fac7 0/0/0/1/0/1;
  75 queue inserts, 52 completions, 6 discoveries.
- **LAWS**: expansion = B14 scan_esi + dispatch_leg + walk_target (2-tile fixture) + B13 dispatch +
  B10 ledger + B35 founder sig {1,3,6,7,26}; build = B11 Queue + B12 production.visit with price
  parsed from the m56 trace (head 2 = 9, `evidence/b44_ai.txt:29`) and alpha #UNITS cost for head 0
  (8); research = M99 raw=SUM base+0x104 -> block +0x3c8 vs +0x3d0 (M98), tech +0x1ac; economy = B4
  gross SUM base+0xfc - B29 upkeep.
- **PARITY**: m30 67/67 (`:11`); m289 golden 7/7 self-argmax, pre-op counts [18,19,20,20,21,22,23],
  ledger 18->23 (`:27`); m56 r0 arrival (29,42,2,3,0) only, no-income rival 0, 52 completions with
  the 52-B record fields (`:31`).
- **UNMODELED**: pod movement costs/MP (declared 2-tile step; "continue" keeps the issued order),
  pod identity via the save's 512x52 design table (slot 0 Colony Pod), threshold memo recompute
  aab70 (invalidate -1 only), new base gross/queue = 0, AI choice policy (pop1 -> item 0, else 2).
- **NEXT**: P5/B45 (`sim.play --new --turns 50 --seed S`, SLICE SCORE) or P6/B46.

## Session 346-b48 — B48: save/load round-trip (headless state -> savewriter -> sim.save -> run continues identically)

- **ACCEPT** `python3 -u -m sim.roundtrip` -> `PASS B48: 10/10 gates  digest 71c8184032c26df1` (`evidence/b48_roundtrip.txt:25`), image sha `16bf60882f62970c` x2; `python3 -u scripts/b48_mutate.py` -> `RUN PASS 11 mutants, NO-OP MU11` (`evidence/b48_mutate.txt:12`).
- **WHAT** direct 8-turn `sim.headless.simulate` on m54b_clean.SAV (year 2150->2158, 7 factions x 8 rounds) vs split: 3 turns -> boundary (year 2153, cur 3, tf 0, energy {1:6,2:15,3:3,4:27,5:12,6:9,7:0}, `evidence/b48_roundtrip.txt:7`) -> `savewriter.build_image(sv, year=, cur=, tf=)` -> 242,539 B, only offset 84 differs (year low byte 0x66->0x69), tail after bases identical (`:8`) -> `sim.save.parse` (18 bases / 67 units equal, `:9`) -> 5 turns with `energy0=` -> history == direct[3:] canonical sha `2875e15651d0ada3` both sides, final == direct, year 2158 (`:11,:19`).
- **RIVALS** no energy carry -> 30 (round,faction) economy rows differ (`:20`); 5 turns from the original save ends 2155 != 2158 (`:21`); second write/reload edge at round 5: image2 == build_image from original, continuation == direct[5:] (`:22`).
- **CHANGE** `sim/headless.py simulate(..., energy0=None)` (default all-zero; `python3 -u -m sim.newgame` still `PASS B41: 10/10 gates  digest 77d48caeb9fe3213`).
- **UNMODELED** energy ledger side channel (save faction-energy field unpinned, B6 ASSUMED); cur/tf only at boundary state; only savewriter-modeled fields; no mid-round save.
- **REVIEW #438** 10 findings triaged — fixed: G9 over image bytes + canonical continuation state (MU10 now perturbs returned state), shell-twice evidence file, G3 literal offset 84/0x66->0x69 + G4 literal cur 3/tf 0, full unit+base record byte compare, G6 energy-only delta, G1/G5 validator names, NAMED killer attribution; dismissed: whitespace-anchor harness convention (repo-wide, `--selftest`). Merge with origin/main kept B42-B44 blocks first; NAMED rotated M327 verbatim (`scripts/b48_named_rotate.py`, 3,425->1,696 B, NAMED 249,072 B, `--verify` PASS).
- **NEXT** P7/B47.

## Session 346-b43 — B50: unit support + morale (alpha #SOCSUPPORT/#SOCMORALE/#MORALE, 7/7)

- **PICK**: lane B43, slice P10 (`SLICE_QUEUE.md` P10 READY on origin/main; P3 BLOCKED). Rung B50 authored in `BUILD_SPINE.md` first. No box/proc/gdb.
- **ACCEPT**: `python3 -u -m sim.support` -> `PASS B50: 7/7 gates  digest a030db9cfbe73b9b` (`evidence/b50_support.txt:10`), two runs identical (`:8-9`); `python3 -u scripts/b50_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU8` (`evidence/b50_mutate.txt:9`), 7 killers cover G0-G6.
- **LAWS**: `#SOCSUPPORT` 8 rows -4..3 parsed from text: free/cost 0/2,0/1,1/1,1/1,2/1,3/1,4/1, rating 3 4-or-base-pop (`:2`); `#RULES` has exactly one support row, row 10 specialists -> per-unit law is NOT in `#RULES` (`:2`); `#SOCMORALE` 9 rows -4..4 mods -3..+3 def +2/+3 at 2/3 and `#MORALE` 7 levels (`:3`); `#UNITS` 14 rows, type id = 0-based row, recorded `q50=2` at `evidence/m52b_watch.log:388` = Scout Patrol (measured line numbers, `:4`); charge sweep + rating3 base-size + home split + morale clamp (`:5`).
- **PARITY (model vs recorded)**: m44d 12 idle rounds our faction 0 bases: model charge 0, recorded energy 15 (`:6`); m45f 10 rounds 1 base pop4 recorded nmine 1->6: model charge sum 17 minerals (garrison=recorded nmine, all at the single base ASSUMED), recorded energy flat 19 (`:6`); m46e 2 rounds recorded energy 19,19, model 19 + energy_delta 0 == recorded 19, model support 4 minerals/round (`:7`). Support is a MINERALS charge from the home base, not energy; the mineral attribution is model-only (no recorded mineral delta isolates it).
- **ROTATION**: NAMED headroom was 2,218 B (<3 KB); rotated settled ## B43 verbatim to `docs/named-archive-s346-rows.md` via `scripts/b50_named_rotate.py` (sha1 661c41e2..., 945 B; `--verify` PASS, 0 lost/invented tokens, 4/4 rows preserved incl. full conf cells).
- **UNMODELED**: disband path (m56/m78 qualitative, no pinned cadence); garrison = recorded nmine assumed all homed at the single base; mineral charge model-only; per-faction SE rating not decoded from save; promotions; defense-bonus arithmetic; government/trait modifiers; energy-ledger integration.
- **NEXT**: P10 DONE; next lane fire picks the next READY slice from SLICE_QUEUE.

## Session 346-b42b — B49: population growth (nutrient box, threshold, caps, +7 countdown)

- **MODE**: `git show origin/main:SLICE_QUEUE.md` -> P2/B42 DONE, P9/B49 READY; branch `milestone/b49` from `origin/main` (`b4725f2`); spine §B49 authored first.
- **ACCEPT**: `python3 -u -m sim.growth` -> `PASS B49: 7/7 gates  digest edd7dba239cd5db7` (`evidence/b49_growth.txt:11`), RERUN DIGEST same=True (`:8-9`, in-process twice); `python3 -u scripts/b49_mutate.py` -> `RUN PASS 10 mutants, NO-OP MU8` (`evidence/b49_mutate.txt:11`), every gate G0-G6 reddened (G1 MU2/MU10, G2 MU3, G3 MU4, G4 MU5, G5 MU5/MU6, G6 MU3/MU7/MU9).
- **LAWS** (`sim/growth.py`): alpha RULES 1/5/12/13 = 2/10/7/14 (`evidence/b49_growth.txt:1`); factor = FUN_004e40a0 (human 10, AI 9 modeled, score clamp -2..5, (rate*(10-score)+9)//10), T = factor*(pop+1) and trunc(T/2)==40 at pop 7 factor 10 == recorded W3C_E410D new=40 (`:2`, `evidence/m52a_watch.log:329`); box (+0x3c) += cc (+0xcc) live 40->37->34->31 cc -3 (`:3`, `evidence/m51f_watch.log:238,509,777`); box>=T -> pop+1, box:=0 then += cc_new (`:4`); at cap box := trunc(T/2)+cc; allowed = (pop<7 or 24 in fac) and (pop<14 or 25 in fac) (`:7`). Byte +7 is NOT the box: capture sets 0x32 (50) if prev owner (+5) != new (+4) (0x4f3a89, `evidence/b49_disasm.txt:12`); 0x4f5a70 tail ticks -1 (-2 when prev==owner) and sets prev:=owner at 0 (`:5`,`:6`).
- **PARITY**: autosave chain 5->4->3->2->1 (mtime order, 2208..2212): 116 same-owner pairs, 6 growths predicted with factor 9 (box>=9*(pop+1)) and box_new==cc_new, 0 false/missed; countdown series U.N. Court 16..12, Morgan Processing 39..35, Virgin Soil 3,2,1,0; m54b_clean(2150)->m112auto1(2160) Gaia 11->1, U.N. HQ 48->38; g7>0 => prev!=owner on 19 bases across 7 saves (`:4`,`:5`).
- **UNMODELED**: AI rate table 0x68cbb8[0x985aec] (modeled 9); pop-boom leg (Morgan Industries 4->6 recorded pair); `[0x927a80+owner*0x59c]` and owner(base[0x985b9c])==owner terms (0); starvation 0x59a3e0 gate (Fallow Time box -1 at 2212 is the negative-box witness); CHANGECONQUEST 0x14 set; cc tile-yield recompute (P7); the 2209->2210 autosave box residues (8 bases fell while mineral storage changed - reported, not gated).
- **REVIEW #441** 10 findings triaged — fixed: G5 parses the tick's branch targets from the disasm excerpt (je/jne 4f5f20/34/3b/4c), G1 exercises the difficulty branches (1->9, 0->8, scale 5/12) + MU10, G6 gates the cap branch (recorded pop-7 store -> 37 == 40 + cc -3) + MU9, G2 prints the 40 endpoint, G3 prints the six growth rows and scopes 0 false/missed to 114 modeled pairs, MU2 text 13 not 12.1, spine 96/110 -> 92/104; dismissed: fac17 IS growth_se (m51a_drive.py:323 prints the 0x94d694+0x20bc*owner SE growth rating as the 6th vararg); G4 recorded series are prev!=owner only (stated; double-decrement asserted in G5).
- **DOCS**: NAMED ## B49 at top (M354 rotated VERBATIM to `docs/named-archive-b49-m354-rows.md`, sha1 dcbce44780d4873fa163d0d91eda60320507d97d, `scripts/b49_named_rotate.py --verify` PASS: NAMED 249,115 -> 248,157 B before the block); NEXT_PROMPT appended one line; SLICE_QUEUE P9 -> DONE; BUILD_SPINE B49 section appended. **NEXT**: track_mode.py -> next READY slice per queue.

## Session 346-b47 — B47: terrain yields + terraforming ladder (Tier A, 9/9; review fixes)

- **ACCEPT** `python3 -u -m sim.terrain` -> `PASS B47: 9/9 gates  digest 35b4451418c28f5f` (`evidence/b47_terrain.txt:39`); mutants `python3 -u scripts/b47_mutate.py` -> `RUN PASS 20 mutants, NO-OP MU10 MU11  digest a8e5d540f0e0fb6f` (`evidence/b47_mutate.txt:25`). Table `python3 scripts/b47_table_extract.py` -> 20/20 `digest fc735089e18568cd` (`evidence/b47_table.txt:22`).
- **MODEL** `sim/terrain.py`: alpha `#TERRAIN` work vector (`evidence/b47_terrain.txt:10`) + `#RESOURCEINFO` (`:11`); template terran.exe .data VA 0x6938e0 (`shard_014.c:21588`); threshold 2x work + FUN_004cce50 (`shard_012.c:690-857`): all-20 plain (`:17`), solar 8/12/16 (`:18`), road 4/magtube 8 (`:19`), road forest/fungus 6 (`:20`); yields FUN_004e6960/6d40/7070 (`shard_012.c:15298-15835`) (`:28-33`); increments (`:34-37`): bonus special k adds 2 to resource k only (full delta matrix), farm +1, improved sea (2,1,3), adv-eco +1 mineral, recycling bits 3/0x1a (1,1,1).
- **PARITY** G4 pins 17 CHECK pairs (set digest e01537ba6924ba27, per-file counts over 10 files, 10 cited landmark lines) (`:21-23`); G5 parses TERRAFEXEC->CHECK->NOTYET/COMPLETE chains and replays: raise 5->6 10 events 4..24 (`:24`), raise 4->5 m37c2 (`:25`), road 2/C 0x108002->0x108006 (`:26`), magtube 2,4,6,C -> 0x10800e (`:27`); class5=1 inferred uniquely from recorded thresholds 4/8. G2 reads recorded STORE/ORDER bytes m39a:74 0x9, m41a:74 0xa, m38a:75 0x14, m37b:391 0xe (`:16`).
- **RETRACTION** "CLR disjoint" is FALSE: template rows 2,3,4,12,13,14 clear their own SET bit (clear-then-set); G1 pins self-overlap rows [2,3,4,12,13,14], 20-row oracle digest, and named bits independently (`:12-14`). 20 mutants incl. oracle-digest/overlap/named-bit/recorded-byte/recorded-chain perturbations, NO-OP MU10+MU11.
- **UNMODELED**: fungus faction yields, base/faction modifiers beyond recycling bits, mirror neighbour count, cap-tech identities, DAT_0092a2a0=0/DAT_0092a29c=2, random class5 bump on raise, chain work multipliers, AI +3, issue cost. No box/proc/gdb.
- **NEXT**: P8/B48 save/load round-trip.

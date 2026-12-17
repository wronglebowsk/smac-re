# BUILD_SPINE.md — the R1 build track (added 2026-11-01, session 187)

> **OPERATING MODEL v2 (s345, `docs/OPERATING-MODEL.md`; canonical pick `SLICE_QUEUE.md`).**
> BUILD is now the default every fire (no 3:1 cadence): `scripts/track_mode.py` reads the queue head.
> **B41+ are SLICE rungs**: one vertical capability per rung, breadth-first in queue order.
> P1–P4 (B41–B44) are capability slices: their accept is their own runnable oracle and parity vs a
> recorded artifact; P5 (B45) makes the SLICE SCORE computable (`python3 -m sim.play --new|--sav
> --turns N` vs the original's golden trace: per-turn year, faction energy/base count/unit
> count/techs/queue, event log) and P5–P6 raise the measured score. The slice's spec must name its
> parity oracle (a recorded trace/evidence file, or the exact Wine recording command) and its
> DECLARED UNMODELED list; Tier-B scaffolding needs a runnable accept with >=1 discriminating
> assertion, Tier-A laws the full mutant discipline. The B1-B40 sections below are the settled law
> base the slices build on (B1-B6 R1 engine, B8-B9 save/parity, B10-B14 founder/pod/scan, B11-B12
> queue/production, B21-B30 composed writer/economy, B31-B40 oracle/relations) — do not re-derive them.

**Why this file exists.** After 226 milestones, `sim/` does not exist: every acceptance in this repo proves a
claim about `terran.exe`, and none proves the thing we actually want — a game that runs. Analysis is not the
bottleneck any more; nothing has ever been built. This track makes "distance to something runnable" a measured
quantity instead of a feeling.

**Cadence.** `python3 scripts/track_mode.py` prints `MODE=BUILD|ANALYSE` and `next_rung=B<n>`, derived from merged
history (3 analyse milestones between build fires). On `MODE=BUILD` the fire takes the rung below instead of a
census pick. Same rules otherwise: one PR per fire, closing order, gate GREEN, no box time needed (the build
track never touches the Wine process).

**What R1 is / is not.** R1 is a headless turn loop driven by parsed data — no UI, no graphics, no netcode, no
audio. It is Python in `sim/`, importing nothing from `scripts/` except the decoders it reuses. It must never
read `/proc`, never spawn gdb, and never load a game binary.

---

## Inputs already decoded (use these; do not re-derive)

| need | file | producer |
|---|---|---|
| rules tables (45 sections: RULES, TERRAIN, TECHNOLOGY, CHASSIS, WEAPONS, ...) | `data/alpha.json`, `data/alpha_schema.json` | `scripts/rules_parse.py` |
| maps, byte-exact | `data/planet_map.json`, `data/planetx_map.json` from `programs/maps/planet.MP` (143,667 B), `planetx.MP` (363,525 B) | `scripts/decode_map.py` |
| saves, split to the byte | `programs/saves/auto/*.SAV` | `scripts/decode_save.py --sections` |
| base records (pop, minerals, owner) | `evidence/m31_bases.json` | M31 |
| turn-engine ground truth | `evidence/m30_turn_trace.jsonl` — `{t, year, cur, tf, nb, own}` per transition | M30 |
| idle-economy ground truth | `evidence/m44d_idle.json` — 12 zero-order rounds, energy flat 15 | M44 |
| movement ground truth | M27 (units 117/118/120, 41→45/43, 3 MP per tile, 6 MP/turn) | `evidence/m27_solowrap2.log` |
| terraform ladder | M37–M41 (2 work/Former/turn, threshold 2× table `+8`, road/magtube mask swaps) | `evidence/m37c2_*`, `m41a_*` |

## Module layout (grow it rung by rung; one file per concern)

```
sim/__init__.py      sim/map.py       sim/rules.py    sim/save.py
sim/units.py         sim/base.py      sim/economy.py  sim/turn.py
sim/headless.py      sim/selftest.py  (tests/ optional, not required by the gate)
```

## The ladder — each rung has a RUNNABLE acceptance

A rung is done only when its command prints PASS. Record the numbers in `SESSION_NOTES.md` **with the command**
and put the console output under `evidence/` (cite it `evidence/<file>:<line>` — the gate checks citations).

**B1 — map + rules load.** `sim/map.py`, `sim/rules.py`, `sim/selftest.py`.
`python3 -m sim.selftest --map programs/maps/planet.MP --rules data/alpha.json`
must print PASS with: 80×80 and 128×128 tile counts equal to `decode_map.py`'s own counts for the same file,
terrain index in range for every tile, and every `alpha.json` section loaded with a non-zero count.

**B2 — save load into the same state model.** `sim/save.py`.
`python3 -m sim.selftest --sav "programs/saves/auto/<newest>.SAV"` must print PASS with the save's year, faction
count, base count and unit count matching `decode_save.py --sections` and `evidence/m31_bases.json` for the same
file (any mismatch is a finding: say which field and which side is wrong).

**B3 — turn engine.** `sim/turn.py`.
`python3 -m sim.selftest --replay evidence/m30_turn_trace.jsonl` must reproduce the recorded `(cur, tf, year)`
sequence for all transitions in the file, printing `matched=N/N` — N/N required, no tolerance.

**B4 — economy.** `sim/economy.py`, `sim/base.py`.
`python3 -m sim.selftest --replay evidence/m44d_idle.json` must reproduce the 12 idle rounds: our faction energy
flat at 15 (net 0), and the HUD scratch triple (gross, upkeep, net) equal to M46's `Σ base+0xfc`, `Σ upkeep`,
difference. Print per-round deltas; a non-zero net on an idle round is a FAIL, not a rounding note.

**B5 — units and movement.** `sim/units.py`.
`python3 -m sim.selftest --replay-m27` must replay the three recorded moves (117/118/120 off (41,11)) with the
same 3 MP cost per tile from `alpha.json` `#TERRAIN` movement, and leave 6 MP/turn. Tolerance: exact integers.

**B7 — the move slice (R2's first executable piece).** `sim/movesim.py`: load a .SAV, build
`sim/units` records from the save's OWN unit array, press the recorded M27 gesture (dir=1 east, the
trace's only direction) N times per unit, run the B3 turn engine, dump. The slice is R2's
"move a unit" leg replayed on save-loaded state - the trace's unit indices (117-120) live in a
different save's record array (m54b_clean has 67 units), so parity is on the GESTURE SEMANTICS,
not on those indices (stated, not hidden).
`python3 -m sim.selftest --b7 programs/saves/m54b_clean.SAV programs/maps/planet.MP --turns 5`
must print PASS with: units built from the save's array (count + owner set from the records);
every accepted east-press == the trace's (+2,0) delta at 3 MP; a third press REFUSED per unit
(FUN_005acc00 total-spent>0) with spent frozen at 6; year delta == turns per B3; two runs ->
identical sha256. Save-restore of unit positions is NOT simulated (no writer modeled) - ASSUMED,
declared in the dump.

**B6 — the headless run.** `sim/headless.py`. **DONE (s212)**: `python3 -m sim.headless --sav
programs/saves/m54b_clean.SAV --map programs/maps/planet.MP --turns 10 --dump sim_state.json` -> exit 0,
year 2150->2160, dump 8,455 B sha256 2efbc782e2075a26 (two runs identical); `python3 -m sim.selftest
--b6 <sav> <map> --turns 10` -> PASS B6 6/6, `evidence/b6_headless.txt`. R1 DONE in `MILESTONES.md`.
`python3 -m sim.headless --sav <save> --map programs/maps/planet.MP --turns 10 --dump sim_state.json` must exit 0,
write a stable dump, increment the year per the B3 model, and be deterministic (two runs → identical sha256).
This is R1 marked DONE in `MILESTONES.md`.

**B8 - the save WRITE (R2's save leg, first executable piece).** `sim/savewriter.py`: recompose
a `.SAV` container image from the parsed `sim.save` state model. Every layout constant is
recomputed by the writer (imported from `sim.save` but independently applied: prefix 12 | state
header 796 | own player 4 | block A 67,040 | block B 11,488 | small 32 | map header 2,724 | grid
W*H*22 | region map ((W+4)/5 rule) | 16,000 | u32 count + bytes | 3,584+26,624+4,096 | units 52n |
bases 304m | tail-to-EOF). Each byte is MODELED - composed from the model (version, counts,
year@84, cur_player@800 (0x985DCC via the M242 block identity), turn_flags@60 (bit 1 only; the rest
of the dword is declared pass-through), own player@808, map dims, each unit record's x/y) - or a
DECLARED PASS-THROUGH (block A/B, small table, the 16,000 section, middles, tail/trailer, the grid,
the region map, and the un-modeled bytes inside modeled records). The new-game leg was NOT chosen:
no recorded initial-state trace exists to parity-check against, and the spine forbids inventing
expected values.
`python3 -m sim.selftest --b8 programs/saves/m54b_clean.SAV programs/maps/planet.MP --turns 5`
must print PASS with: (1) identity round-trip - an unmutated written image == the original file,
byte-for-byte (the layout constants arbitrated on the real bytes); (2) `scripts/decode_save.py
--sections --anchors` on the written image prints the same section table as on the original;
(3) mutation - the B3 engine pressed N times, the written file re-parses with year == year+N and
every differing byte inside a MODELED span taking exactly the model value; a move of one unit's x
lands in exactly that record's two x-bytes; (4) the RIVALS FAIL THE SAME FIT - a pure re-emitter
(lift everything) fails the year mutation, a writer with UNIT_LEN perturbed by 4 fails the identity;
(5) two runs -> identical sha256, and `python3 -m sim.savewriter --sav <sav> --out <f>` exits 0.
No box time, no /proc, no gdb.

**B9 - the golden-trace pairing (R3's first executable piece).** `sim/parity.py`:
load a .SAV, press the B3 engine the recorded trace's OWN turn count, and require every
recorded per-turn snapshot to appear in the engine's emitted state sequence IN ORDER
(the m30 law: recorded rows may not be skipped, model rows may be extra). Golden trace:
evidence/trace_m54b40b_20261024_212833.jsonl - the ORIGINAL terran.exe's own 40-turn
run on programs/saves/m54b_clean.SAV (per-turn state_before/state_after snapshots of
year / cur_player / turn_flags / n_bases; the sibling m54b40 wedged at 30 rows, m54b40b
carries NO wedge field). The pair chain: before(0) == the save's (year, own, 0) and
before(t) == after(t-1) for every t; year_before == save year + turn on every row.
`python3 -m sim.selftest --b9 programs/saves/m54b_clean.SAV evidence/trace_m54b40b_20261024_212833.jsonl`
must print PASS B9 with: the 40 turn rows consecutive in order; the before/after chain
holds; all 41 recorded snapshots (before(0) + 40 after) found in the emission, 0
missing; year_before == 2150+turn on all 40; the RIVALS FAIL THE SAME FIT (a
reversed-order walk and a year_after=0 edge each miss the (2190,7,2) year-fire witness
- the same snapshot pins both the walk direction and the year edge); the n_bases
frontier is MEASURED and DECLARED (model constant = the save's count, recorded grows to
26: the sim has no AI base-founder - that delta is the finding, not a gate input); two
runs -> identical sha256; `python3 -m sim.parity --sav <sav> --trace <tr> --out <f>`
exits 0 and writes the report. No box time, no /proc, no gdb.

## Grading rules for a build fire


1. **Runnable or it did not happen.** The acceptance is the command's output, not a description of the code.
2. **Parity beats prose.** Every rung compares against a recorded trace or a decoder's own numbers. Do not
   invent expected values from the decompiled source when a trace exists.
3. **A mismatch is the milestone's finding**, exactly like a failed census gate: record both sides, name which
   one is wrong, do not edit the trace to pass.
4. **Never import the harness.** `sim/` may import `scripts/decode_map.py` / `decode_save.py` / rules parsing;
   it must not import gdb/Wine tooling or read `/proc`.
5. **No census detours.** If a rung needs a rule the decompile has not settled, take the smallest defensible
   value from `alpha.json`, mark it `ASSUMED` in the dump, and open a census pick for it — do not spend the
   build fire re-deriving it.
6. **B<n> in the commit and PR title**, so `track_mode.py` can count the cadence.

## Where this leaves the finish line

| chapter | state |
|---|---|
| D1–D4, F1, F2, C2 | DONE (proven live or byte-exact) |
| C1 turn engine | **DONE** — model written (M30) and executable (B3, s199: `sim/turn.py`, 67/67 on the recorded trace) |
| C3 economy | **DONE** — pipeline named (M46/M47) and executable (B4, s203: `sim/base.py` + `sim/economy.py`, 9/9 on the recorded idle trace, HUD triple 2/2/0 reproduced from the game's own globals) |
| C4 research, C5 combat, C6 AI | todo; the data tables are decoded, the rules are the census work |
| U1/U2 UI | todo; asset decoders exist (`cvr_decode.py`, `flc_decode*.py`, rendered frames in repo root) |
| R1 | **this track** — B1..B6 |
| R2 | IN PROGRESS - B8 save-WRITE leg DONE (s220); new-game leg todo |
| R3 | needs the R2 legs; golden-trace parity |

**B10 - the base-founder/destroyer leg (R2's new-game leg, first executable piece).**
`sim/basefound.py`: the M282 base-array ledger - founder FUN_004e47d0(faction,x,y)
(guard count less than 0x200; append a 304-B record at array start + old_count*0x130,
x u16 +0, y u16 +2, faction bytes +4/+5; count = count + 1) and destroyer FUN_004e4e10
(count-1 with COMPACTION - the LAST record moves into the freed slot, the m46e
"base array reorders during a watch" law) - plus the golden-curve pairing that presses
the B3 engine the recorded trace's own turn count and applies the trace's OWN per-turn
n_bases delta through the leg (the gate derives the 8 events from the rows: t8 +1,
t9 +1, t17 +1, t22 +2, t23 -1 (a real destruction), t27 +1, t32 +2, t34 +1).
`python3 -m sim.selftest --b10 programs/saves/m54b_clean.SAV` must print PASS B10 with:
(1) founder law - a founding appends one 304-B record at the END, count +1, own4/fac
bytes = the faction, x/y in-bounds, the 0x200 guard refuses a 513th founding;
(2) destroyer compaction - destroying slot k moves the LAST record into k (record
equality), count -1; (3) golden n_bases curve - the recorded 18->26 is recovered on
every one of the trace's 41 snapshots; B9's no-leg shape keeps 18 and the
all-events-on-turn-0 shape diverges at t0 - both rivals fail the same fit;
(4) a WRITTEN founded image - savewriter composes the grown ledger (records above the
original count compose as zero + x/y/faction; records below stay byte-identical), the
only prefix byte that changes is the bases-count dword, the tail is byte-identical,
and the image re-parses (n_bases 19; the zero-named record is invisible to the shape
scan - found 18, declared); (5) decode_save's walk sees the grown image exactly like
the original (its 64x64 limitation is pre-existing, see s226 notes); (6) two runs ->
identical sha256 and `python3 -m sim.basefound --sav <sav> --trace <tr> --out <f>`
exits 0; (7) a flooded 512-cap ledger writes with a byte-identical tail.
No box time, no /proc, no gdb.

**B11 - the production-queue mechanics leg (R2's "build" slice, next after B10's new-game leg).**
`sim/queue.py`: the M68-M72 queue law as an executable model, parity-checked against the
game's OWN recorded queue states. The law (settled, production-queue.md §M68-M72):
INSERT is `queue[pos] = item` with `pos = *(int *)(0x6a9480 + 0x3ff5c)` = the queue
widget's cursor row (M69); the widget's cursor has exactly three writers (M70):
row click `0x40aae5` sets `cursor = min(clicked_row, [[base]+0x4c] + 1)`, the enqueue
tail `0x417e3b` parks it at rows+1, and the `0x4d00` handler `0x4194b3` zeroes it -
so a post-INSERT read-back reads 0, not rows+1. The shift runs from
`min(9, max(pending+1, cursor))` down to `cursor+1`, the store uses the ORIGINAL
cursor, `pending++` only when `pending < 9` (cap 9). A negative slot value is the
TYPE's (196 -> -6, 195 -> -3, recordless ids); the head sentinel is `0xffffffd9`
= -39 (M68, correcting the -38 notes). A completion's POP pops ONE item when the
new head validates, and each iteration shifts only `0..pending-1` with pending
shrinking - K shifts are NOT "shift-left-by-K" (index k is written pending-k times
and `queue[pending]` keeps its STALE id: `[2,193,192,0] -> [193,192,192,0]`); the
completion writes the cursor field ZERO times. Affordability on the visit is the
visitor's OWN cost product at `0x4efa5e` (`cmp [base+0x40],edi`), NOT `price_of`
(M72: head 193 wants 27 where price_of says 18).
`python3 -m sim.selftest --b11 programs/saves/m54b_clean.SAV` must print PASS B11
with: (1) the cursor law - an INSERT lands at the poked cursor (m69: poked 4, wrote
at 4, cursor_after 6 = rows+1; m70: rowclick 3 -> cursor 1, insert at 1, tail 2,
insert at 2, tail 3, 0x4d00 -> 0); (2) the shift composition reproduces the
recorded slot arrays byte-for-byte at every armed event (evidence m69_cursor.jsonl,
m70_cursor_events.jsonl); (3) the negative store (-3 for 195, -6 for 196) and the
-39 sentinel; (4) the POP law - one completion pops one item, stale tail kept:
replays of evidence m71pop_seq.jsonl/m71pop3_seq.jsonl end with `[193,192,192,0]`
pending 1 exactly (the RIVAL shift-left-by-K gives a DIFFERENT read-back and must
fail); (5) the affordability gate - a replay of m72gate4 (storage 18, edi 27)
bails with queue untouched and m72gate5 (storage 27) pays + creates (the RIVAL
using price_of 18 pays at storage 18 and must fail); (6) a written queue state
round-trips through savewriter with a byte-exact tail (no box time, no /proc, no
gdb); (7) two runs -> identical sha256 and `python3 -m sim.queue --sav <sav> --out
<f>` exits 0 and writes the report. The new-game leg's frontier (the M282 G5
found-event scheduling) is DECLARED, not modeled - B11 replays recorded queue
states, it does not predict which turns found/write.

**B12 - the completion CREATE leg (R2's "build lands a unit" slice, next after B11's queue mechanics).**
`sim/production.py`: the M56/M59/M61 completion law as an executable model - when
the visit's gate passes, in the measured order the game RUNS (PAY -> CREATE ->
POP, production-queue.md): (1) GATE storage + income >= price (M56: the add is
inside the same visit; `price` = the recorded per-base price, `edi`, never a
recomputed `price_of`); (2) PAY storage = storage + income - price; (3) CREATE
a NEW 52-B unit record APPENDED at the end of the unit array (unit array at
`units_off`, stride UNIT_LEN, count n_units): x/y = the base tile's x/y,
flag(+4 u32) = 0, type(+10 u16) = the queue head id, owner(+14 u8) = the base
faction, order(+17 u8) = 0, nlegs(+18 u8) = 0 - a produced unit arrives order
0 ON its base tile (M56 accounting law); the record's other bytes are
DECLARED unmodeled (compose as zero + the named fields, test the re-parse);
(4) POP exactly one via B11's law (slots shift pending times, stale tail
kept). The recorded same-array acceptance: `python3 -m sim.selftest --b12
programs/saves/m54b_clean.SAV evidence/trace_m56_build_20261026_145157.jsonl`
must print PASS B12 with: (1) R0 replay - applying the model to the trace's
round_before r0 (base 17 Korolev (29,42) head 2 pending 1 storage 8 income 1
price 9) yields storage 0 AND exactly one new (29,42,2,3,order 0) record at
the array END (new-slot index == n_units-1) and pending 0, matching the
recorded round_after r0 net delta {+1 (29,42,2,3,0)} by (x,y,type,owner,order)
AND the recorded r1 round_before queue [2,2,2,2,0..] pending 0; (2) R1..R9
no-arrive - the gate fails (pending 0 / storage+income < price) on all nine
later boundaries and the recorded after-snapshots contain no (29,42,2,3,0)
arrival (M56's own verdict: net 1 in r0, none after); (3) the RIVALS FAIL THE
SAME FIT - a create at the WRONG tile (28,42) or with order 2 (the idle
order) or WITHOUT the income term (gate 8 >= 9 bails r0) each contradict a
recorded tuple; (4) a WRITTEN image - savewriter composes the grown unit
array: only the units-count dword and the ONE new 52-B record differ (tail
byte-identical, all originals byte-identical), the image re-parses with
n_units 68 reading the new record's modeled fields; (5) two runs -> identical
sha256 and `python3 -m sim.production --sav <sav> --trace <tr> --out <f>`
exits 0 and writes the report. No box time, no /proc, no gdb.

**B13 - the pod-driven founding-dispatch leg (R2's "AI founds a base" slice, next after
B12's completion CREATE; replaces B10's REFUTED (x,y) placeholder).**
`sim/hubfound.py`: the M290 founder-decision law executable: the hub's dispatch is
OWN-TILE-GATED (a distant target takes the msg 0x2408 "Auto-sending BUILD BASE
message" leg and can NEVER found), the founder's args are the POD's unit-record
fields (live vector loads owner +14, y +10, x +8; the sim reads its own save-view
record fields - there is NO channel from a scanned candidate tile to the founder),
and the founder's guard is capacity-only (B10's Ledger leg). Parity ground truth is
the M289 golden record - the first trace with REAL founding events:
`evidence/m289_gdb_raw.log` (7 FOUND ret=0x4ccbe2 fac/x/y/cnt rows + 2 DESTROY cnt
rows; cnt is the ledger count BEFORE the op) and the per-turn curve
`evidence/trace_m289_20261110_071759.jsonl` (m54b_clean, 30 turns, 18 to 23). Site
legality is judged in the 44-B RECORD view (M290 trap: the save's 22-B column byte0
is NOT the live category): rec=(W/2)*y+(x>>1), off=grid_off+44*rec, cat=(byte>>5)%8,
land=3..6. The pod WALK (which pod, which target - the scan's score law at
0x563c00-0x563d40) is DECLARED, not modeled: the leg takes the pod+target press as
input; the walk is the next ANALYSE frontier. The destroy slot is ASSUMED last (the
log rows carry only cnt).
`python3 -m sim.selftest --b13 programs/saves/m54b_clean.SAV` (defaults: the two
m289 evidence files) must print PASS B13 with: (1) constants - msg 0x2408, CAP
0x200, strides 52/304, and the pod record composes via B12's create_record and
reads back through the save-view fields; (2) record - exactly 7 foundings (all
ret=0x4ccbe2) + 2 destroys, the DESTROY rows strictly between F3/F4 and after F7;
(3) dispatch leg - each recorded founding, pressed as its pod record at its own
tile, returns ("found", fac, x, y) == the recorded tuple (7/7); (4) own-tile gate -
the same 7 pods pressed at a DISTANT target yield ZERO foundings and 7 msg 0x2408;
(5) the RIVAL ungated dispatch, founding at the TARGET on the distant leg, yields 7
tuples of which ZERO occur in the record (it fails the same fit); (6)+(7) legality -
all 7 recorded sites are land (cat 3-6, record view) AND none is already a base tile
of m54b_clean; (8) strict ledger - replaying the 9 log rows through the B10 leg from
the save's 18 records, every row's pre-cnt agrees with the model, endpoint 23, peak
24; (9) curve - the jsonl curve ends 23 == the model endpoint, peaks 24, and every
sample sits in the global envelope [18-2, 18+7]; (10) the RIVAL B10 placeholder
(row-major first-unoccupied + fewest-bases faction) reproduces ZERO of the 7
recorded tuples (the refutation restated as a gate); (11) written image - savewriter
composes the grown ledger: the only prefix diff is the bases-count dword, the
original 18 records are byte-identical, the 5 added records equal the surviving
foundings' record_bytes (the 2 destroyed ones ABSENT), the tail is byte-identical,
and the image re-parses with n_bases 23; (12) two runs -> identical sha256 and
`python3 -m sim.hubfound --sav <sav> --out <f>` exits 0 and writes the report.
No box time, no /proc, no gdb.

**B14 - the hub scan + walk dispatch made executable (R2's "AI pod chooses and
walks" slice, next after B13's founding dispatch; written by this fire from
B13's DECLARED frontier plus M291/M292's laws - track_mode counts rung numbers
from merged history, so a build fire whose rung is not yet in the spine authors
it).** `sim/podscan.py`: M291's scan law executable - a STRICT site-value
argmax (score = rec byte2 high nibble) over the literal 25-entry ring table
(transcribed from the recorded file-image dump `evidence/b14_ring_table.txt`,
written by `scripts/b14_ring_dump.py`; sim/ never loads terran.exe),
eligibility = cat-flag equality + rec byte3 owner-equality + rec+9 bit 0x20
clear + unoccupied, ties keep the closer entry - plus M292's dispatch table
keyed on the ring ENTRY INDEX esi: 0 -> founder, or msg 0x2408 under s240's
msg_gate(global != 0 AND owner == human); 1..8 -> continue, NO order; >=9 ->
WALK: issue order 0x62 at the wrapped ring tile (walk_target, FUN_00469010
semantics). ACCEPTANCE `python3 -m sim.selftest --b14 programs/saves/m54b_clean.SAV`
prints PASS B14 with: (1) ring literals == the recorded dump + center/diamond/
ascending laws; (2) the 7 recorded m289 foundings ALL self-argmax through the
sim scan (grown occupancy, 44-B record view) 7/7; (3) rivals fail the same fit
(no owner-gate loses exactly fac1 (27,29); B10 row-major placeholder 0/7);
(4) the m292 census shape (29 DISP / 11 ISS / 9 HUBFOUND / 9 FOUND / 0 MSG,
st==8 on every row, own == (ownrec == curfac) 29/29); (5) the dispatch legs
partition the DISP rows 9 found / 9 continue / 11 walk / 0 msg AND pair every
ISS with its immediately-preceding DISP (same u, same esi, esi>=9) and every
HUBFOUND with an esi==0 DISP on the same tile, every FOUND with the
immediately-preceding HUBFOUND tile; (6) walk-target X == (pod_x + dx[esi])
mod W on 11/11 ISS rows (the instrument printf's the X field only at 0x563e3b -
the target-Y law is static-gated, DECLARED); (7) the table-swap rival (the dy
table read into the X slot) reproduces 0 of 11; (8) the census-window ledger
is count-strict 19->27 over its 10 op rows, endpoint == the recorded POST
count; (9) the msg-gate case table + solo inertness (ds:0x920434=0 AND every
row own=0 - structural per s240); (10) the SELECTION itself, brute-forced
on a fixed sample - scan_esi == max-value/lowest-index argmax everywhere,
and the sample provably discriminates (200 tiles where first-better and
argmax differ; added because Greptile P1 caught a first-better bug the
founding fit could not see, the fit only ever checks esi==0), and the
scan wraps X (0x469010) but BOUNDS-CHECKS Y (0x469060) - Y never wraps;
(11) two runs -> identical sha256 and
`python3 -m sim.podscan --sav <sav> --out <f>` exits 0. DECLARED UNMODELED
(the fits passed without them, as in M291): the 0x94e5a8/0x94eca8 per-site
gate tables, the 0x4e3c00 no-go, the rec+8 bit-0x1000 zero-leg and the lazy
FUN_005aff90 value fallback. No box time, no /proc, no gdb, no game-binary load.

**B16 - the pod-scan loop HEAD PRE-CHECK CHAIN made executable (R2's "which ring entries are even
candidates" slice; written by s245 from B14's DECLARED list + M294's named gates - the rung was not
yet in this file, so the build fire authored it, as B14 did).** `sim/precheck.py`: the 7 tests the
loop applies per slot BEFORE the B15 price gate (byte pins in `PINS`, arbitrated against
`evidence/b16_precheck_window.txt` written by `scripts/b16_pin_window.py` - objdump -M intel from the
function entry, never from an arbitrary address): bounds (`call 0x469060` range-tests BOTH legs, X
pre-wrapped by 0x469010 so only Y bites), class ((byte0&0xe0)<0x60 == [ebp-0x58]), byte8&0x20 needs
cat<2, elevation band (byte5&0xc0)>0x40 needs cat<3, region (byte3 == [ebp-0x34] = the POD tile's
byte3), occ (byte9&0x20), and the UNMODELED no-go `call 0x4e3c00(owner,X,Y)` (M294's (x,y,owner)
order corrected). THEOREM, from 0x563812-0x563817: the scan is entered only when the unit type's
required class ([ebp-0x40]==1) equals the POD tile's own water flag, so required class ==
classflag(pod tile). Parity target = the per-visit SET of slots that printed a decision row
(GDEEP or GACC) in `evidence/m294_gate_rows_raw.txt`, read through the B16 TRANSPOSITION LAW (`x=`
is the Y leg, `y=` the X leg).
`python3 -m sim.selftest --b16 programs/saves/m54b_clean.SAV` must print PASS B16 with: G1 all 31
byte pins resolve; G2 pod recovery consistent on 1026/1026 decision-row visits and 201/201 against
the DISP unit-record x/y (rivals: untransposed reading 638 and 0); G3 zero recorded decision slots
violating bounds/elev/occ; G4 every modelled test excludes >=1 recorded skip slot (fail&skip 110 /
5036 / 9311 / 3304 / 5880 / 389) with the never-sole-excluders (bounds, class) named; G5 one class
flag and one region byte per visit (0 mixed of 1026); G6 the pinned confusion grid 2128 / 193 /
8482 / 14847 plus the per-check and solo tables reproduced; G7 two runs byte-identical. DECLARED
UNMODELED: the no-go (the 8484-pass-without-row population is its measurement - 8482 with the pinned
baseline) and the save-vs-window per-tile drift (class fail&rec 106 / region 192, all-or-nothing per
visit). No box time, no /proc, no gdb.

**B17 - the pod-scan loop DECISION CORE made executable (R2's "the pod picks its
slot" slice; written by s248 from M296's FITTED argmax chain + B15/B16 - the rung
was not yet in this file, so the build fire authored it, as B14/B16 did).**
`sim/scanleg.py`: the chain composed into ONE slot-strict replay - model
best_init (M296 law 0x563836-9f: 0 unless case-8 + order-0x18 move-to-base
beyond wrapped-diff 2, then value(save-view dest tile)-1; save-invisible dest
values and machine-nonzero inits are the DECLARED-live input class) + per-slot
gt.price_gate over the RECORDED machine val/dist/gate bytes + the accept store
(0x563caa) moving best AND winner + the 25-slot trajectory, over the m294 grid
through sim.precheck (B16 transposition law).
`python3 -m sim.selftest --b17 programs/saves/m54b_clean.SAV` must print PASS
B17 10/10 with: G1 pins 1026/2321/25650/260/61; G2 init law 1023/1023 gradeable
+ 3 DECLARED-live, S7b buckets, case-8 leg 1/1; G3+G4 the GROW best AND win
columns replay 25650/25650; G5 accepts 260/260 from the replayed best (bypass
61, gate-legs 199), 0 GDEEP at/over the 2*(8-dist) cap; G6 winner == DISP esi
201/201; G7 save-view val-law 1931/2321 (lazy 1, ties 0, 0x1000 pool-side 1083);
G8 pool 6048/8482 explained, 2434 DECLARED; G9 rivals fail the same grid
(>=-argmax 5721 ties, frozen-best 1713, no-bypass +61, no-init-law 24); G10 two
runs byte-identical. No box time, no /proc, no gdb.
**B18 - the site-gate VALUE SOURCE + MAX STORES made executable (R2's "who caches
a site value and where does it land" slice; written by s252 from M298's CLOSED
FUN_0051dcb0 semantics on top of B17's decision core - the rung was not yet in this
file, so the build fire authored it, as B14/B16/B17 did).** `sim/sitegate.py`: the
three M298 laws executable. (1) the LAZY-NIBBLE CACHE: `edi = BYTE[rec+2]>>4` when
nonzero ELSE the 525-insn FUN_005aff90 result (the recorded machine val column is the
DECLARED input, as in B15/B17) - the pinned branch at 0x51df8d (`jne 0x51dfac`) runs
the lazy call AND the write-back ONLY on a zero nibble; FUN_00582cc0 writes back
`BYTE[rec2+2] = (old&0x0F)|(edi<<4)`, a 4-bit HIGH-nibble overwrite that PRESERVES the
low nibble, on the SAME record byte the pod-scan score getter reads
(rec2 = [0x92ae14] + 0x2c*([0x692184]*Y + sar(X,1))). (2) the SITE BYTE: the store
index `[ebp-0xc]` = zero-extended `BYTE[rec+3]` (sole store 0x51dd57, own frame - the
11 e8-callers REFUTED). (3) the TWO MAX STORES: slot `[0x989ce8 + 28*site] = max(edi,
old)` (UNCONDITIONAL) and cell `[0x94eca8 + 8380*block + site] = max(edi, old)`,
SKIPPED when `block == 0` after the -1 sentinel clamp - `block` = `BYTE[rec+7]`, the
record's owner byte (8380 = the recorded 8-block owner fold; site_gate = block 0x94d448
+ 0x1860, B15). PINS = the 62 instruction windows transcribed from
`evidence/s251_statics_fn51dcb0.txt`, and the LAWS are DECODED from the pinned bytes by
the shipped decoder (the nibble split; no edi/esi/ebx named anywhere in the 19-insn
callee, so edi SURVIVES; both store chains MAX by the `cmp edi,eax` / `jle L` / `mov
eax,edi` / store form with the jump landing over the take and no branch between L and
the store - a MIN store would need `jge`; no cmp/test/branch at all inside 0x582cc0, so
the cache is an overwrite NOT an accumulator; the `(site*8-site)<<2` = 28 B stride and
its +4 counter field, which the RETRACTED 4x-value phrasing would alias onto the next
slot). Parity targets: the recorded m294 window rows (B17's loader, B16's transposition
law) + the recorded s249 end-window live-record dump.
`python3 -m sim.selftest --b18 programs/saves/m54b_clean.SAV` must print PASS B18 10/10
with: G1 62/62 pins + the 10 decoded laws; G2 the write-back target == the score byte on
4096/4096 tiles + the exhaustive 256x32 nibble law (the cache is 4 bits - an edi>15
truncates); G3 the cache state machine over 2321 rows / 101 tiles - 2288 cached-path
hits / 1 lazy write-back / 32 adopted live mutations, tiles re-valued inside the window
9 (RECORDED M296 S3b) carrying 230 rows (RECORDED), replayed end-state nibble == the dump
on 86/101 tiles (the 15 = the declared A5 post-grading drift); G4 the save-seeded read
path 1931 match / 1 lazy / 389 mutation (RECORDED 1931 and 1); G5 the s249 snapshot 2102
match / 134 bit4 / 85 nibble / **0 lazy** (RECORDED M297 S3 verbatim - the cache law's own
observable: a recorded nonzero val never meets a zeroed nibble) + the write-back signature
177 records high-nibble-changed, 103 of them low-nibble-preserved; G6 the nibble moves BOTH
ways (182 down / 31 up) so it is an overwrite, not an accumulator, and the low-nibble getter
rival matches only 76 rows; G7 site = BYTE[rec+3] {1: 2253, 9: 68} with max site under the
128-entry region bound, 1026/1026 single-site visits, the -1 owner sentinel on 277 rows ==
the cell-store skip class, 0 records with a legitimate 0 owner (so the skip class IS exactly
the unowned tiles), rival "site = the 22-B column byte0" diverging 2321/2321, and the pinned
inner walk (x += 2 to ds:0x92a378) covering exactly one 32-record row; G8 the MAX funnel over
2321 walk steps - 2 slot entries, 5 cell entries over 5 owner blocks, 277 cell-store skips,
every table monotone and each slot ending at the recorded MAX, the last-write rival diverging
on 1 slot and the min rival on 1 (the table CONTENTS are DECLARED unrecorded - a read-only
/proc window over 0x989ce8/0x94eca8 grades them absolutely: LEAD); G9 the 10 rivals refuted
by recorded numbers; G10 two runs byte-identical + `python3 -m sim.sitegate --sav <sav> --out
<f>` exits 0. DECLARED UNMODELED: the FUN_005aff90 value body, the slot `[+4]` visit counter
(its ++ is gated on call 0x5832b0), ebx's walked-table provenance beyond the owner-byte reading
(M298 LEAD), the live table contents, and every M297 A5 end-window caveat. No box time, no
/proc, no gdb.

**B19 - the slot `[+4]` visit counter made executable (R2's "which sites get visited and how
often" slice; written by s257 from B18's DECLARED list + M299/M300/M301's landed laws - the rung
was not yet in this file, so the build fire authored it, as B14/B16/B17/B18 did).**
`sim/visitcounter.py`: the M299 counter law executable. (1) THE GATED INC: after the B18 MAX
stores, FUN_0051dcb0's tail block 0x51e00d-0x51e01b does `ecx=[esi+0x989cec]; ecx++;
[esi+0x989cec]=ecx` - the [+4] field of the SAME 28-B slot (0x989cec == 0x989ce8+4, the SAME
pinned esi = 28*site) - SKIPPED WHOLE when `call 0x5832b0` at 0x51dffd returns 0 (test/je
0x51e005/07, je target 0x51e11d past the store, no branch into the block's interior).
(2) THE LADDER (FUN_005832b0 over the shared 44-B fold): rung1 `dword[rec+8]&0x102000` -> 0;
rung2 `ds:0x985ac4&0x2000` set -> `(dword&0xc000000)?2:0`; rung3 `dword&0x10000000` -> 1;
rung4 `ds:0x92a380`(rand+1)==0 -> 0, else the lattice: branch A `(BYTE[rec+0]&0xe0)>=0x60`
accepts iff `(h&3)+4*(d&3)==(-5*sar(h,2)-3*sar(d,2)+rand)&0xf` for h=sar(x+y,1), d=x-h
(-> 2); branch B accepts iff `(h&3)+4*(d&3)==(rand+8+trunc4(h)*ds:0x692210+trunc4(d)*
ds:0x69220c)&0x1f` (-> 1), trunc4 = the pinned div-by-4-truncated-toward-zero. EVERY model
constant is READ OUT OF the pinned W1/W2 windows INSIDE evidence/m299_visitgate.txt (the module
parses the evidence file as its instruction source); the branch-A lattice runs as TWO
implementations (pin-decoded chain vs the recorded closed form) that must agree. (3) THE LIVE
STATE: `Live(flag2000, rand, s20c, s210)` - all four UNRECORDED (None = the game's real value is
unknown), so the counter reports THREE columns per site: CERTAIN (accepts in EVERY live state =
pass1 & bits26/27 & bit28), the DECLARED baseline `Live(flag2000=False, rand=1)` column, and
POSSIBLE (accepts in SOME live state - every pass1 row, since flag/rand/strides can each be
made to accept). Parity targets: the recorded m294 decision rows (B17 loader + B16 transposition
+ B18 site law) through BOTH record views (save and s249 live), the M299 G7 census, the M300 S2
table, and the M301 A6 witness - all re-derived, not re-asserted.
`python3 -m sim.selftest --b19 programs/saves/m54b_clean.SAV` must print PASS B19 10/10
(evidence/b19_visitcounter.txt, table THEN gates): G1 44+114 pinned instructions parse and
every constant decodes (rung masks, globals, coefs -5/-3, counter field +4, stride 28, 6 rets,
0 callee stores, pops-before-every-ret, eax=1 legs flag-clear-only); G2 fold 44*(W2*y+sar(x,1))
4096/4096 random incl. negative x (RECORDED 4096/4096) and 28*site 2048/2048 (RECORDED); G3 the
s249 dump digest 093d10a868da55b2 + the RECORDED rung census 481/16/12/5/1087 through the
model's OWN readers; G4 the 36 (H,D) x 16 lattice theorem (RECORDED 36/36) + the two branch-A
implementations agree on 76960 draws; G5 outputs stay in {0,1,2} over 2048 records x 32 sampled
live states, the CERTAIN class never refuses under ANY flag state, the flag-set+sel-clear leg
refuses all 1565 such records (pinned neg/sbb/and-2 polarity); G6 the 24-row M300 table
re-parsed: 21/2/1 classes, 17/1/6 reach, the SINGLE IN-WRITER row agrees with the W1 bytes
line-for-line; G7 the M301 A6 eax-witness EQUALS the list re-derived from the W1 bytes (window-
bounded), 0 backward edges, je 0x51dff5 lands BEFORE the call; G8 the 2321-row replay: per-site
rows {1:2253, 9:68} == B18's RECORDED site anchor, census {'branchA':1099,'rung1':1222}
partitions exactly, 1222 CERTAIN-refuse / 0 CERTAIN-accept / 1099 POSSIBLE, baseline 20 accepts
(all eax=2) / 1079 undecided; G9 the four rivals (ungated / MAX-field-alias / je-jumps-only-
the-load / ebx-gates-the-call) each refuted on recorded numbers, with the eax=1 return DECLARED
structural-only in this window (0 graded rows reach it); G10 two runs byte-identical (report
sha256 e161b2f9... committed as evidence/b19_visitcounter.txt) + `python3 -m sim.visitcounter
--sav <sav> --out <f>` exits 0. DECLARED UNMODELED: the live VALUES ds:0x92a380 (rand+1),
ds:0x69220c/0x692210 (branch-B strides) and the ds:0x985ac4 bit-0x2000 (address witnesses
only, m299_visitgate.txt:175-178 - the NEXT /proc window that grades the counts ABSOLUTELY
dumps exactly these four + the 0x989ce8/0x94eca8 tables); the live CONTENTS of the counter
table itself (the B18 LEAD, now covering +0 AND +4); the 0x51e02c post-counter region read
0x94ed28 (NAMED:371) and everything downstream; which loop drives FUN_0051dcb0 visits at
runtime (replay over RECORDED rows, as B17/B18); which of the 17 REACHES callers actually run;
and the save-vs-window record drift (both views replayed, 4008 field deltas COUNTED not
smoothed). No box time, no /proc, no gdb, no game-binary load.

**B20 - the BYTE-twin visit counter made executable (R2's "one gate, two table
widths" slice; written by s261 from M303's byte-family census + M302's pinned state +
B19's gate law - the rung was not yet in this file, so the build fire authored it, as
B14/B16/B17/B18/B19 did).** `sim/bytecounter.py`: the M303 byte law executable. The
post-counter read 0x51e02c is the LOAD HALF of an in-place BYTE `++` (lea 0x51e033 SAME
SIB+disp tail, `inc dl` 0x51e03a, store 0x51e03e, ZERO branches in between, the `je
0x51e040` AFTER the store tests `test ebx,ebx` flags not the byte) on the per-block BYTE
twin 0x94ed28 = 0x94eca8+0x80 {MAX@+0, CNT@+128}, entry width 1 B, 128 entries/field,
8 blocks x 8380 B (fold 65->131->2095 *4 and init `add edx,0x20bc` - the stride derived
TWICE; every constant decoded from the instruction windows embedded in
`evidence/m303_downstream.txt`, the module parses its own evidence file as instruction
source, as B19 does for m299). The `++` rides the SAME gated fall-through as B19's dword
`++` (past `je 0x51e007`), so per visit the byte table and the dword table increment on
IDENTICAL rows; the asymmetry is on the MAX side: the byte MAX store (0x51dfe2-dff3)
keeps B18's `test ebx,ebx` block-0 skip while the byte CNT does NOT. The live state is
the PINNED one parsed from `evidence/m302_livepins.txt` (flag2000=False rand=9661
s20c=61 s210=11), the rows are the recorded 2321 m294 decision rows (B17 loader + B16
transposition + B18 site/block laws), and EVERY replay census is graded against numbers
PARSED from the recorded evidence text (m302_livepins.txt + b18_sitegate.txt) - parsed,
re-derived, asserted equal; the anchor tables' internal coherence is itself a gate.
`python3 -m sim.selftest --b20 programs/saves/m54b_clean.SAV` must print PASS B20 10/10
(evidence/b20_bytecounter.txt, table THEN gates): G1 the pinned windows parse (fold 7/7,
rival-28 law 7/7, init 23/23, RMW block 10/10 insns; S0 corpus 11 = MAX 8 / CNT 3, all
RECORDED); G2 every constant decoded from the BYTES (65/131/2095, scale 4, stride 8380
== init step, CNT-MAX gap 0x80 == init +0x80, 128 entries width 1, 8 blocks rem 0, dword
twin 0x989ce8 stride 28 slots 128, load/lea operand tails identical); G3 the byte++ is
ONE straight line behind the B19 je (zero jumps in the interior, je 0x51e007 rel32
DECODES from its hex to 0x51e11d past the store, the store-unconditional claim parsed
from the recorded full-dump line); G4 the pinned replay reproduces M302's recorded
census exactly (38 accept / 2283 refuse / 0 undecided, eax {0:2283, 1:1, 2:37}, kinds
branchA 1099 -> rung1 1222, branchA-only per-site split {1:[38,993,0], 9:[0,68,0]});
G5 the byte table is a legal byte table (all values <256, no wrap witness, MAX never on
block 0); G6 the byte-MAX funnel == B18's SiteGate replay byte-for-byte AND B18's own
recorded numbers (2 slots, 5 cells over 5 blocks, 277 skips == 277 sentinels); G7 THE
POINT: one accepted-visit set feeds both widths - 38 accepts -> 38 dword increments over
sites [1] AND 38 byte increments over [(0,1),(3,1),(6,1)], per-site
sum_blocks(byte CNT) == dword CNT (both record views); G8 the six rivals each refuted on
recorded numbers (ungated 2283 / eax==2-only 1 - the eax=1 leg is a REAL row here /
28-law index 2/2 keys / CNT-rides-the-MAX-gate 1 - one accepted block-0 row exists /
MAX-un-gated 7-vs-5 cells / pure-read 38); G9 the parsed recorded tables are internally
coherent (sums, the parsed live state == the model's own state string); G10 two runs
byte-identical + `python3 -m sim.bytecounter --sav <sav> --out <f>` exits 0. DECLARED
UNMODELED: the live CONTENTS of the byte MAX/CNT tables (M302 pinned the dword twin
only); the live upper bound of the block byte (fold+init imply <8, no static bound-check;
graded rows carry only -1 or 1..8 - B18 G7); the per-call zero-rebuild CADENCE
(FUN_0051dcb0 zeroes BOTH families at entry - the replay is the window-level accumulation
model, as B18/B19; the function's callers/cadence stay OPEN); the post-store dispatch and
the settle nest (1<<block gates, FUN_0056d480/0056d630, ds:0x985b10/0x985aec, the
byte-field @0x950664 8-row walk - M303 S7/S9, M304's OPEN settle-nest MEANING - the byte
++ never gates them); save-carry vs rebuild of the byte family; the sibling fields of the
8380-B record; the save-vs-live record drift (BOTH views replayed, 3 diverging byte-CNT
entries COUNTED not smoothed). No box time, no /proc, no gdb, no game-binary load.

**B21 - the m289 run as ONE composed state object, written, reloaded and RESUMED
(R2's "the legs run together and the save survives the round trip" slice; written by
s267 from B3+B8+B10+B13 - the rung was not yet in this file, so the build fire
authored it, as B14/B16/B17/B18/B19/B20 did).** `sim/composedrun.py`: ONE state
object - the save's base ledger + the B3 turn engine - pressed once per recorded m289
turn, with the recorded op stream (`evidence/m289_gdb_raw.log`: 7 FOUND + 2 DESTROY,
`cnt` = the ledger count BEFORE the op) applied BETWEEN presses by a DP that
enumerates every placement of the 9 ops into the 30 turn intervals that reproduces the
recorded `n_bases` curve (K = 11 feasible; the run takes the lexicographically earliest,
a declared tie-break). **THE RUNG'S MEASUREMENT: the per-turn curve is strictly coarser
than the op log** - a curve-matching schedule needs only `sum|delta|` = 7 ops, so exactly
one turn hides a net-zero (+1,-1) pair; the curve-only schedule still matches the curve
30/30 but hits only 7 of the 9 recorded (kind, pre-count) rows, the model schedule 9/9.
Then the B8 writer composes BOTH modeled header fields at once (year@84 2150->2180 AND
the bases-count dword 18->23) plus 5 grown 304-B records; `sim.save` RE-PARSES the image;
and the NEW leg presses the reloaded state once more, requiring
(write-then-press) == (press-31-times-then-write) BYTE-FOR-BYTE.
`python3 -m sim.selftest --b21 programs/saves/m54b_clean.SAV` must print PASS B21 12/12
with: G1 anchors re-derived (save year == trace year_before(0), save n_bases == trace
start, the op chain a closed walk 9/9); G2 the turn law (year_before == save_year+turn
30/30; the trace self-chains on 29/29 boundaries for year AND n_bases; the engine
emission supplies all 31 distinct recorded (cur,tf,year) samples IN ORDER - adjacent
samples of one state collapse because the recorder's after(t) IS its before(t+1));
G3 curve 30/30, endpoint 23, peak 24; G4 the coarseness measurement (7 < 9, K = 11);
G5 op fidelity 9/9 vs the rival's 7/9; G6 the 5 grown slots == the surviving recorded
foundings and neither destroyed site is a base any more; G7 the image grows by exactly
1520 B = 5 x 304 with the tail after the grown array byte-identical (10,800 B); G8 the
header diff is 2 bytes, at the bases dword and the year word, both inside modeled spans;
G9 the reload (year 2180, 23 records, record-for-record equality, and the SAVED cur_player /
modeled turn_flags bit / year read back equal to the model's - the resume engine is built from
the FIELDS IN THE IMAGE, never from the model); G10 the RESUME commutation (the resumed image ==
the 31-press image byte-for-byte; img->img2 differs in the 1 changed year byte); G11 five rivals
fail the same fit (no-leg 6/30, all-ops-at-end 7/30, curve-only 30/30 curve but 7/9 ops,
FIFO-destroy keeps a destroyed tile, and a writer that leaves cur_player in an AI slot is
REFUSED a press by the resume leg - the proof the leg can see a broken turn-field write); G12 two
runs -> identical table text and identical written-image sha256. DECLARED UNMODELED: on
WHICH turn each op really fired (the curve admits 11 placements, the log carries no turn
stamp - the earliest is a tie-break, not a measurement); the destroy slot (last, as B13);
everything a founding does to economy/research/units (the run tracks year, cur/tf and the
ledger only); the recorder's mid-cycle sampling law (used as recorded, not modeled).
No box time, no /proc, no gdb, no game-binary load.

**B22 - the save's TWO record arrays grown in ONE write, with the CREATE leg fed by
the RELOADED base record (R2's "records round-trip through the writer in both
directions" slice; s273 authored this rung from main, as B14-B21 did).**
`sim/composedgrowth.py`: B21's composed run (the m289 founding run as ONE state
object) is written once more, now growing BOTH arrays in the SAME call -
`sow.build_image(bases_override=<the 5 grown 304-B records>, append_units=<ONE new
52-B record>)` - and the new part is WHERE THE CREATED UNIT'S INPUTS COME FROM: B12's
CREATE law takes the tile and the faction **from the base's 304-B record as RELOADED
FROM THE WRITTEN IMAGE** (`sosave.parse(img).base(i)`), not from the model's
in-memory founding tuple. That is the first test of the save's INBOUND half (base
fields -> a later leg's args); B21 proved only the OUTBOUND half (the model's fields
survive into the image), and B12 proved CREATE's bytes in memory but never read its
input out of a container.
`python3 -m sim.selftest --b22 programs/saves/m54b_clean.SAV` must print PASS B22
12/12 (authored once, in `sim/composedgrowth.py`, which `--b22` only relays - so the two
entry points cannot print different text) with: **G1** B21's own pipeline re-derives green
(curve 30/30, op fidelity 9/9, 5 grown 304-B records, reload equal), because this rung
builds ON B21, not beside it; **G2** the B21 image alone re-parses (`n_bases` 23 == the
model's, `n_units` 67 unchanged, year 2180) AND the shape locator's own verdict is measured
rather than assumed: it CONFIRMS ONLY the 18 named bases of the 23, because M282's founders
write an EMPTY name span and `sim/save._base_ok` wants `[ -~]{3,30}\x00` at +19; **G3** the
unit record comes from ONE shared producer `record_from_image(image, idx, head)` reading the
image's base[22] (at (27,29) fac 1, queue head 2 VERBATIM per B11/M68) and is byte-equal to
B12's own `soprod.create_record` for those fields - same producer, no re-implementation;
**G4** the ONE write grows BOTH arrays (+1572 B = 5x304 + 52, against B21's bases-only
+1520 B) and fidelity is measured BAND BY BAND at the MEASURED layout `[unit originals
3484][the ONE new unit 52][base originals 5472][the grown bases 1520][tail 10800]` B, each
band byte-equal to its own source (the first draft asserted "units_off..EOF == original
lifted by one amount" - FALSE: only the tail lifts by 1572, the base originals lift by 52);
**G5** count and shape AGREE on all three containers (`bases_pred == bases_off`, `closes`
True on orig/B21/B22; the base array moves +52 B, the unit anchor does not) - this gate
carries an explicit RETRACTION of the "the two methods DISAGREE by the unit growth" claim,
which was the run's arithmetic (a 68-unit count read against a 67-unit image), not the
file's geometry (Greptile P1 on #286); **G6** byte->field round-trip on the base array: all
18 original records byte-identical, all 5 grown records byte-equal to the founder's own
`basefound.record_bytes`, each grown record's parsed (x, y, own4) == the model's tuple;
**G7** the header diff is EXACTLY 3 bytes (`0x44` -> 68, `0x48` -> 23, `0x54` -> 2180), all
inside modeled spans - MEASURED: asserting 4 "one per modeled field" is decoration, since
cur/tf already hold their recorded values in this save; **G8** the doubly-grown image
re-parses (n_units 67->68, n_bases 23): the 67 original unit records byte-identical, the new
record AT THE ARRAY END, `units_off` unmoved / `bases_off` +52 B / tail +1572 B, parsed
x/y/type/owner == the base tile read from the first reload; **G9** THE FALSIFIER, through
that SAME shared producer and corrupting BOTH claimed input sources - tile AND faction IN
THE IMAGE (1447,1448, fac 5A) - asserting the created unit CARRIES the corrupted bytes
(x/y span, owner byte), not merely that it differs; **G10** rivals fail the same fit (grow
only the unit array so the grown bases are lost; the idle order-2 record is not the produced
record; a perturbed unit stride mis-places the tail); **G11** a second independent
`compute()` reproduces the written image sha256 byte-for-byte and the same eleven substantive
verdicts (deliberately excluding G11's own verdict, which is False inside the guarded second
invocation by construction); **G12** THE MUTATION EXPERIMENT, run in-process every time:
rebinding `record_from_image` to read the MODEL instead of the image makes G9's record
collapse back onto G3's (the model's own 27,29 fac 1) while the real leg on the SAME
corrupted image carries the bad bytes - so the falsifier is load-bearing, not a tautology;
G3 is DECLARED blind to that mutation because in this fixture the model tuple EQUALS the
container tuple.
DECLARED UNMODELED: WHICH base actually ran the completion (the m289 run tracks only
year/cur/tf/ledger, the recorded B12 build happened in a different save - so the
base is CHOSEN as the last surviving founding and the choice is a fixture, not a
measurement); the created record's unmodeled bytes (zero + the named fields, as
B12); the founding's economy/research/units and the queue's per-turn progress
(the queue law is B11's, exercised in memory, not composed here); no box time, no
/proc, no gdb, no game-binary load.

**B23 - the queue's PER-TURN progress composed through the WRITER (B11's law in
the written container, not in memory; s280 authored this rung from main, as
B14-B22 did).** `sim/composedturn.py`: the game's own 10-boundary Korolev Center
run (`evidence/trace_m56_build_20261026_145157.jsonl`, head 2, price 9) folds
through a .SAV-shaped image: at EVERY boundary the visit's inputs (storage +0x40,
mirror +0x98, pending +0x4c, the ten slot dwords +0x50, tile/owner) are read out
of the RELOADED image by `sim.save.parse`, the B12 visit law runs (ADD gated
`d0>0 && head!=-39 && !(f30&2)`, gate `storage+add >= price`, PAY, CREATE via
B22's image-fed producer, one B11 pop with the stale tail kept), and the result
is written BACK through `sim.savewriter` - the r0 arrival grows the unit array
by the SAME write path (B12's append). `sim/savewriter.build_image` gains three
backward-compatible `bases_override` keys: `identity` (emit the original
verbatim), `raw` (a recorded seed record - Korolev enters as a GROWN 19th base
slot seeded with the trace's r0-before record, a DECLARED fixture), and `queue`
(the modeled span pack: st/pen/slots always, mirror/d0 optional).
`python3 -m sim.selftest --b23 programs/saves/m54b_clean.SAV` must print
PASS B23 12/12 (authored once in `sim/composedturn.py`, `--b23` only relays) with:
**G1** the seed + 18 originals round-trip the writer (spans equal, n_bases 18->19);
**G2** every boundary's CONTAINER read == the recorded round_before st/pen/slots;
**G3** verdicts pay-at-r0-only (p,b,b,b,b,b,b,b,b,b); **G4** storage+mirror parity
vs the recorded round_afters 10/10 each; **G5** slot parity 100/100 dwords (the
stale [2,2,2,2,...] tail survives every boundary, untouched); **G6** the M58 pop
visibility law (9/9 after-parities + the popped pending visible at the NEXT
before-sample); **G7** the arrival is the array's LAST record, byte-equal to
`soprod.create_record` fed tile/owner read from the IMAGE, n_units 67->68;
**G8** the image grew by exactly 304+52 B, unit originals + tail byte-identical, and the writer REFUSES queue slot-lists of length 9 or 11 (an 11th slot would write +0x78, past the queue, clobbering later fields - Greptile P2 on #297);
**G9** five rivals FAIL the same fit (noadd / price10 each lose the recorded r0
arrival; nopop leaves pending 1 against a recorded 0; zerotail drops the stale
ids; nomirror leaves mirror 8 against a recorded 0); **G10** THE FALSIFIER: poison
st:=20 at ONE boundary IN THE IMAGE BYTES ONLY - the container fold re-reads it
and pays twice more (3 arrivals, verdicts p,p,p,...) because the poisoned value
persists in the written image, while the model-fed fold is BLIND to the same
corruption (1 arrival, recorded table) - load-bearing in both directions;
**G11** THE CREATION SOURCE IS THE CONTAINER (Greptile P2 on #297): tile AND owner poisoned in the seed record BYTES at r0 (1447,1448, owner 0x5a) - the created unit CARRIES the corrupted bytes (locate BY POSITION, not coords, so the poisoned tile cannot hide the record), while a frozen-args rival (creation arguments pinned to the seed-open values - indistinguishable on the uncorrupted run, which is exactly the reviewer's point) FAILS the same fit;
**G12** two runs -> identical FULL table - labels, verdicts AND detail strings (a label/verdict-only comparison was itself a Greptile P2: details carry measured values) + written-image sha256 e685d297e3d246eb.
DECLARED UNMODELED: the visit-time d0 (+0xd0, the game's per-visit recompute -
read from the trace's after-samples as recorded data, M57/M58) and the price
(recorded 9, never a recomputed price_of, M72); the recorder's pop-visibility law
(USED as recorded, per M58); f30 (+0x30) bit evolution and +0xd0 in the container
(never gate a verdict in this fixture: f30&2 is never set in any sample); the
founding's economy/research beyond the visited base; which base ran the completion
is REAL here (the traced one). No box time, no /proc, no gdb, no game-binary load.

**B24 - the queue leg visiting a base the FOUNDER LEG wrote into the container
during the run (the B22/B23 interface made executable; s287 authored this rung
from main, as B14-B23 did).** B22 proved the CREATE leg reads a tile that was
ALREADY in the save; B23 folded a queue on a record the model SEEDED (a declared
fixture). Neither folds a queue on a record WRITTEN INTO THE IMAGE by another
composition leg during the same run. `sim/composedlive.py`: B21's log-driven op
stream and turn schedule (evidence/m289_gdb_raw.log: 7 FOUND + 2 DESTROY) applied
to the BASE ARRAY IN THE IMAGE - FOUND appends M282's record bytes through the
writer (B22's grow), DESTROY applies the last-into-freed-slot compaction (M282) -
and at every later boundary the B23 fold engine reads its queue inputs from the
RELOADED image at the visited record's **position by ledger index**, never by
tile: the falsifier corrupts the visited record's tile/owner **in the image only**
and a tile lookup could not find the corrupted record at all. The visited base is
a founded one (fac=1 (27,29), op6 of the log, ordered BEFORE the last DESTROY in
log order), seeded with B23's queue law; its completions arrive as 52-B units
through the same writer. `python3 -u -m sim.selftest --b24` must print
`PASS B24: 9/9 gates` (authored once in `sim/composedlive.py`, `--b24` only
relays, so the two entry points cannot print different text) with:
**G1** B23's own replay stays green in-process (12/12) - the composition reuses
the fold engine, it does not fork it; **G2** op fidelity: the 9 applied ops hit
9/9 recorded (kind,pre-cnt) rows, and at EVERY turn of the run the IMAGE's parsed
`n_bases` equals the ledger count (the array grew/shrank through the writer);
**G3** every grown record in the image == `basefound.record_bytes` verbatim, and
the VISITED record carries the fold's last-written queue span plus (under the
falsifier) the corrupted identity bytes; final `n_bases` == ledger, size delta ==
grew*304 + arrivals*52; **G4** the DESTROY compaction runs IN THE IMAGE: the victim
is always the array's LAST slot (measured slots 20 and 23, never the visited 22),
the image size at each destroy turn equals the applied-ledger size (and the
skipped-destroy ledger would leave 304/608 B more), the visited record's index is
STABLE across both compactions, and its queue span survives the t=29 shrink;
**G5** the queue fold on the founded record's bytes: container == model at every
visit boundary while uncorrupted (verdicts, spans, arrivals); **G6** each arrival
is the units array's LAST 52 B and carries the tile/owner **read FROM THE IMAGE**,
its head slot from the image's own span, `n_units` 67 -> 70; **G7** THE FALSIFIER,
two shapes: (a) poison the founded record's tile/owner IN THE IMAGE ONLY from visit
6 - the fold re-reads through the POSITION and the THIRD arrival CARRIES the
corrupted tile/owner (and the image's own 3rd unit record agrees), the image's
first two unit records stay clean, while the model-fed fold is BLIND to the same
corruption; the queue SPANS and verdicts are DECLARED equal under this shape (the
poison never touches +0x40/+0x4c/+0x50, so claiming divergence there would be
decoration); (b) poison the record's storage in the image at one read - the
VERDICT TABLE moves and a completion shifts turns, while every visit before the
poison is byte-identical: the read-back loop, measured; **G8** five rivals fail the
same fit (price 100; no arrivals appended; head not popped; arrival identity frozen
at the founding turn's constants; no founding at all; tile lookup instead of
position); **G9** determinism: two runs identical FULL tables - labels, verdicts
AND the per-turn/per-visit rows - plus identical final-image sha256.
`scripts/b24_mutate.py` re-creates eight defects by anchor->replacement in a fresh
subprocess and exits non-zero unless each reddens EXACTLY its declared gate set.
DECLARED UNMODELED: the queue content seeded on the founded record (the log
records fac/x/y/cnt only - the seed is a DECLARED fixture, the LAW is B11/B12's,
exactly as B23 declared its Korolev seed); price/income and the visit-time d0 as
in B23 (the recorded laws, not recomputed); the founded base's economy, research
and garrison; WHICH base the game would really found is not claimed - the schedule
is the recorded log's, not a model of the AI. RETRACTED at the first measurement,
before any gate was written: the draft's claim that the turn-29 compaction MOVES
the slot the fold's visits address. It does not - the compaction removes the
array's LAST slot, which sits after the target (index 22), and the last logged
DESTROY lands at t=29, one turn after the last visit; the slot is stable for all 8
visits (G4). What the window does show is two-sided and load-bearing: the
container's queue SPAN is a weak channel (read back every turn it comes out
byte-identical to the model's chain, so a falsifier cannot bite there), while the
record's IDENTITY bytes are the channel that carries - they reach a new unit record
only if the fold reads them from the container. No box time, no /proc, no gdb, no
game-binary load.

**B25 - the MOVE leg made PERSISTENT: a moved unit's tile travels through the WRITER and
comes back out of the CONTAINER, and the container - not the map file - owns the coordinate
space the press law runs in (sim/composedmove.py; s294 authored this rung from main, as
B14-B24 did).** B7 pressed the recorded M27 gesture (dir=1 east, +2 x, 3 MP per tile, 6 MP per
round, third press refused per FUN_005acc00) on model objects and DECLARED the gap this rung
closes: "save-restore of unit positions is NOT simulated (no writer modeled)". B8 modeled
unit x/y inside the record and proved the identity round-trip; B12/B22 proved a created record
lands at the array end and that the CREATE leg reads its arguments out of the reloaded image.
No rung ever made the MOVER read its own next press's start tile out of the container.
`sim/composedmove.py` composes them: parse the save, press the B3 engine and the B7 gesture
every round on the save's OWN unit array, write the image through `savewriter.build_image`
with the moved tiles, and RE-PARSE the written image for the next round's start tiles. The
wrap modulus is read FROM THE CONTAINER (`sv.width`), and the .MP's width is run as a rival,
not assumed. The falsifier rewrites one unit's tile IN THE IMAGE ONLY, between rounds, never
touching model state.
`python3 -u -m sim.selftest --b25` must print `PASS B25: 9/9 gates` (authored once in
`sim/composedmove.py`; `--b25` only relays, so the two entry points cannot print different
text) with: **G1** B7's own slice re-derives green in-process on the same inputs and its
per-unit accept/refuse pattern equals this run's (the composition reuses the gesture law, it
does not fork it); **G2** identity through THIS call path - a zero-move, zero-append build
equals the original file byte-for-byte, and a round's build differs from its predecessor in
exactly the bytes the move law touched (counted, not described); **G3** write-back fidelity:
after every round the re-parsed image's tile for EVERY unit equals the model's tile, and the
only unit-array bytes that ever differ across the whole run are those units' x-lo bytes
(collateral 0, measured); **G4** the reload law, the rung's core: every round's start tile
equals the tile parsed out of the image the PREVIOUS round wrote (pinned count), and from
that reloaded tile the recorded (+2,0) delta and the 2-accept/1-refuse budget still hold;
**G5** the coordinate space, arbitrated BY THE DECODER: under the container's own width every
record stays shape-valid at every round (`found_units == n_units`), while under the rival
width N units land outside the container's grid and the parser's own `found_units` drops to
K - both numbers measured by RUNNING the rival, neither quoted from prose; **G6** THE
FALSIFIER: poisoning one unit's tile in the image only shifts that unit's whole later
trajectory (the shift reaches the final written bytes and its deltas stay (+2,0)), and the
model-fed mover is blind - its final image equals the clean run's byte-for-byte; **G7** every
differing byte between the final image and the original lies inside a MODELED span (the
writer's own accounting, B8's law); **G8** the rivals fail the same fit, measured - never
written, read-after-write ordering, model-fed, UNIT_LEN+4 stride, lift-everything re-emitter,
a 3-MP budget, the .MP modulus - and a rival that passes, or crashes without a matched
message, is retired as decoration (trap 24); **G9** determinism: two runs -> identical printed
tables AND identical final-image sha256, with a measured digest of the result rows printed.
`scripts/b25_mutate.py` re-creates the defects by anchor->replacement in a fresh subprocess
and exits non-zero unless each reddens EXACTLY its declared (MEASURED) gate set.
DECLARED UNMODELED: the MP/spent word is MODEL state - no rung claims the container carries
it (the per-round refresh at 0x51f730 is B7's declared ASSUMED line, unchanged here);
per-terrain cost and the second move's source (sim/units ASSUMED, queued census picks);
blocking, zone of control and every refusal cause other than exhausted MP; the y coordinate
is never moved by this gesture (dir=1 has dy=0) so the y-wrap/bounds law is NOT exercised
here; WHICH unit the game would really move is not claimed - the gesture is applied to every
unit of the save exactly as B7 declared. No box time, no /proc, no gdb, no game-binary load.


**B26 - the composed run crosses a SAVE/LOAD BOUNDARY: the model is REBUILT FROM THE
WRITTEN BYTES and the founder/arrival/move legs keep running on exactly what the container
carries - and what does NOT carry is MEASURED, not waved at (sim/composedsave.py; s299
authored this rung from main cd6f2f5, as B14-B25 did).** B21 wrote the log-driven run and
resumed it; B24 made the founder leg and the queue leg share one container; B25 made the MOVE
leg read its own start tile out of the container. What none of them did is the operation a
game actually depends on: **throw the model away.** Every rung so far keeps its model objects
alive across the whole run and merely *adds* writes; a value that survives only because the
Python object survived is indistinguishable from a value the container carries. `sim/composedsave.py`
runs phase A (founder ops through the writer, the B12 arrival appended at the array end with its
tile READ FROM THE IMAGE, the B7/B25 gesture pressed on every unit present, the B3 engine
pressed per round), then at the round-aligned BOUNDARY writes the image, **discards every model
object** - ledger, unit list, turn engine, arrival list - and rebuilds them from `parse_image`
over the written bytes alone, then runs phase B with the same laws. Three laws are at stake:
(1) **carry** - every field the resumed run uses equals a FRESH DECODE of the boundary bytes,
never a retained variable; (2) **confluence** - when nothing external intervenes, a run that
crosses a boundary is byte-identical to the uninterrupted run (the boundary is invisible to the
legs, so the legs own no state the container does not); (3) **the non-carry is a number** - at a
MID-GESTURE boundary the per-round MP budget (B25's declared model-only field) cannot cross, so
the resumed run MUST diverge, and the divergence is counted per unit and per byte instead of
being declared away. The falsifier poisons IN THE BOUNDARY IMAGE ONLY, between the write and the
rebuild: a unit's tile, and the founded record's tile/owner bytes that phase B's arrival is
composed from.
`python3 -u -m sim.selftest --b26` must print `PASS B26: 10/10 gates` (authored once in
`sim/composedsave.py`; `--b26` only relays, so the two entry points cannot print different text -
and `scripts/b26_mutate.py` now MEASURES that, comparing both stdout streams and proving the
comparison bites on a relay patched in a temp tree)
with: **G1** engine reuse, not forking - B25's own composed-move run is GREEN in-process on the
same save, and this run's per-round SAVE-unit accepted AND refused press counts equal its
per-round numbers for the rounds the two share (the press law is imported, never re-typed).
HALF-WISE BY MEASUREMENT: the run's TOTAL refusals are B25's plus the units it appends -
67/67/67/68/69/72 against B25's 67/67/67/67 - so the gate compares the SAVE-only half
(67/67/67/67, pinned) and prints both lists (PR #328 F3). **G2** identity through
THIS call path - a zero-op, zero-press, zero-append phase-A build equals the original file
byte-for-byte, so every byte the gates attribute to the boundary machinery is attributable;
**G3** CARRY: at the boundary, each of year, cur_player, n_units, n_bases, every unit record's
x/y, every GROWN base record's full 304 B and the arrival's 52 B equals the same value read out
of a SECOND, independent `parse_image` of the same bytes (counted, divergences pinned at 0), and
the rebuilt ledger is constructed by walking the IMAGE's base array, not by re-seeding from the
model's - checked FIELD-FOR-FIELD (own4/fac/x/y) against a THIRD parse, 20 of 20 records, since a
length equality passes on a ledger allocated from the wrong source entirely (PR #328 F6); **G4** CONFLUENCE: the honest boundary run's FINAL container is byte-identical to the
uninterrupted run's (differing bytes pinned, 0), so the legs hold no state the container lacks;
**G5** THE NON-CARRY MEASURED AND LOCALISED: the mid-gesture boundary diverges from the
uninterrupted run in exactly N units and M unit-bytes (both measured), the divergence is entirely
in the tiles the budget re-allows, and no header byte differs - the declared gap becomes a number -
and now WHERE it sits is a number too: the byte histogram by unit-record offset is 69 at +0 (the
LOW byte of x) / 0 at +1 / 0 at +2+3 / 0 elsewhere in the record / 0 header / 0 outside the array,
pinned, so "the x byte" is a counted statement about the record layout and not an adjective
(PR #328 F4). The mid-gesture reload installs the rebuilt ENGINE for every later round as well as
the ledger, model and arrival list; its state and the pre-split one are printed and pinned equal
(3, 0, 2155), which is the measurement of how much magnitude the defect had - none, on this
fixture (PR #328 F5); **G6** THE
FALSIFIER, both channels: (a) a unit's tile poisoned in the boundary image only shifts that
unit's whole phase-B trajectory INTO the final container (0 of the others move), and (b) the
founded record's tile/owner poisoned in the boundary image only makes PHASE B's arrival carry the
corrupted tile - and (b) is now counted in the BYTES THE RUN LEAVES BEHIND, not only in what the
arrival leg read: 2 final unit records carry the poison's own4 at the unit record's OWNER byte
(sim/production.py:54, UNIT_OWNER = +14) against 0 in the clean run, listed as (index, x, y) in
table E (PR #328 F7: the first probe scanned +4, which is UNIT_FLAG, so the claim had been about
an offset nobody had read).
THE SMUGGLER IS NOT BLIND - RETRACTED HERE, NOT IN A FOOTNOTE: the shipped instrument used to
skip the falsifier's hand for the smuggle run, so "its final container equals the clean run's"
measured OBJECT REUSE (keeping its ledger/engine/writer-base reproduces the honest rebuilt run
byte for byte - still true, still gated) and proved nothing about blindness. Handed the poison,
the smuggler diverges from its own unexposed control (final sha 44c3b8319d55eb64 vs
e8cef60dc765c9b2) on 2 units' final tiles and carries the poisoned owner once, not twice - why
once and not twice is DECLARED OPEN (PR #328 F1); **G7**
every differing byte between the final image and the original lies inside a MODELED span (the
writer's own accounting, B8's law extended to the grown base records and the appended unit);
**G8** the rivals fail the same fit, MEASURED - smuggle, model-fed, nowrite, late-read, no-rebuild
(model objects survive), lift-everything, arrival-frozen-at-founding-constants - and a rival that
passes, or crashes without a matched message, is retired as decoration (trap 24). `uninterrupted`
was REMOVED from this set: it is G4's confluence control, and its signature differs from the
container's only because the container is poisoned - counting it as a defect model proved nothing
(PR #328 F10); **G9**
determinism: two runs -> identical printed tables AND identical final-container sha256, with the
ACCEPT anchor pinned to a literal inside G9 (a labels-only edit must redden G9 and nothing else);
**G10** THE SIZE LAW IS GATED, NOT PRINTED: every round of the honest run grows the container by
exactly `BASE_LEN*(n_bases delta) + UNIT_LEN*(n_units delta)` - measured
`[(304,304), (304,304), (356,356), (-252,-252), (356,356), (356,356)]`, 6/6 equal, the round-3
negative being the recorded DESTROY (one unit in, one base out) - and the list is the same object
table A prints (PR #328 F2: G7 checks byte PROVENANCE, never this arithmetic, so the law was
decoration).
`scripts/b26_mutate.py` re-creates the defects by anchor->replacement in a fresh subprocess and
exits non-zero unless each reddens EXACTLY its declared (MEASURED) gate set.
DECLARED UNMODELED: the per-round MP/spent budget and the queue fold's in-widget bookkeeping never
cross the container (B25's line, unchanged - G5 measures its consequence, it does not claim the
game behaves the same); WHICH base the game would really found and WHEN is the recorded log's
schedule plus a declared fixture placement, not a model of the AI; the arrival record's bytes
beyond x/y/type/owner/order are unmodeled (B12's declaration); the queue span itself is NOT
folded in this rung (B23/B24 own that channel and this rung's G1/G3 keep it out of scope rather
than re-proving it); whether the SHIPPED game carries MP in a .SAV is chain 2's open census
(M324) and is NOT claimed here either way. No box time, no /proc, no gdb, no game-binary load.

**B27 - the ENERGY ledger made EXECUTABLE and CARRIED: one round's energy flow (entry-zero →
upkeep feeder → income → debt settle → SNAPSHOT → hurry refund → ledger stores) runs on the
save's OWN eight faction blocks, the block-A fields the round mutates become the writer's first
MODELED spans inside block A, and the recorded ledger arithmetic is verified against the
container's own bytes (`sim/energy.py` = the law, `sim/composedenergy.py` = the run; s309
authored this rung from main 1b9cb38, as B14-B26 did).** B4 made gross/upkeep/net executable and
B21-B26 made the turn, queue, founder, move and save/load legs composed and persistent. None of
them ever moved ENERGY: `savewriter.build_image` LIFTS block A verbatim (its span list is
header + own-player + map dims + unit x/y), so a round that spends energy could not be written,
and the three chain-2 censuses (M325 +220 = ENERGY, M326 +224 = deferred HURRY debt, M330 +300 =
upkeep spend accumulator) had never been composed into ONE round or checked against the bytes the
game writes back. The laws are the recorded ones, pinned by address in the committed censuses:
entry-zero 52056d (+2fc/+300/+308/+3f8); feeder FUN_004f47f0 `ENERGY -= v` 4f4950-52 /
`+300 += v` 4f495e-62, ROUND>1 only; income add 4f5c8c (B4's Σ base+0xfc); debt settle called
520605, body 520b0e-30 `ENERGY -= +224; +224 = 0`, floor 0; SNAPSHOT 52065d `A := ENERGY`, pinned
AFTER the settle and BEFORE the adds (M328 G1/G2); refund 520714-78f (difficulty>3, field!=0,
mask bit — the mask is VACUOUS, cl=8) `r = trunc(k*x/3)`, k=1 at difficulty 4 / k=2 at ≥5,
`ENERGY += r`, `+300 -= r` with the RESIDUE KEPT (unlike +224, which is zeroed); ledger 52081a-841
`+310 = +2fc`, `+30c = +308 - +300 + +2fc`.
`python3 -u -m sim.selftest --b27` must print `PASS B27: 10/10 gates` (authored once in
`sim/composedenergy.py`; `--b27` only relays, so the two entry points cannot print different text)
with: **G1** transcription integrity — every leg pin is a (label, address, FIELD TOKEN, file) triple and
ONE evidence line must carry BOTH the address and the token it is claimed for (an address that
merely occurs somewhere proves nothing; s309 review F3), counted, and the deliberately-bogus control
pin ships INSIDE the same list so it is measured in the same pass and must hit nothing; **G2** octet parity with the decoders — the eight
ENERGY, eight +224 and eight +300 dwords read out of block A, and the two file-offset tables the censuses print (+300 and +224 - M325 prints no offset table for +220, so there is no third table to gate),
equal the lists the M325/M326/M330 censuses PRINT (parsed out of those evidence lines, never
retyped here); **G3** the ledger laws on the save's own bytes: `+310 == +2fc` and
`+30c == +308 - +300 + +2fc` per faction, 8/8 each, with the sign-flipped and term-swapped rivals
failing at counted factions; **G4** reuse, not forking — `sim.economy` runs in-process and B4's OWN replay
gates are re-run here (counted, all green), and the post-found (2,2,0) row of
`evidence/m44d_idle.json` reproduces through THIS pipeline (net 19 at this save's difficulty, while
the k=2 and full-refund readings predict 20 and 21), the recorded numbers parsed from the trace. The
flat 12-round idle sequence is printed as a LEGS-ZERO CONSISTENCY check only: with every input 0 a
round cannot move energy, so it is not a parity and gates nothing (s309 review F6);
**G5** the refund arithmetic against the game's own printed samples — M330 G4's (x, k=1, k=2,
residue) rows are reproduced exactly and the residue identity `r + residue == x` holds over a
swept x-range, counted; **G6** the k-table derived by walking the pinned branch tuples for difficulties 0..9,
printed, with the branch SHAPE gated too (mov of the same difficulty global, cmp 0x3 / jle skip,
cmp 0x4 / jne to a DIFFERENT target — if both jumps went to one address the k=1 fall-through could
not exist), and BOTH rivals measured (no-thresholding, threshold-2) at counted difficulties; **G7** THE ORDERING AS A NUMBER: with a declared debt fixture the SNAPSHOT
holds the post-settle clamped value, and the "snapshot first" rival differs by exactly the clamped
amount — plus the MEASURED inertness of both legs on this save (+224 is 0 for all eight, and the
difficulty dword read out of the container is ≤3, so the refund never fires: printed, not waved).
The inertness is measured on the save's OWN eight blocks AND shown not to be a stub: the same
blocks stay inert at the k=1/k=2 difficulties too (every nonzero +300 is 1, under the k=1 quantum),
while `refund(3, k)` returns 1 at both k — the leg fires, the save is small (s309 review F2);
**G8** THE WRITER: the round's mutated fields are written into block A through `savewriter` and an
unmutated build is still the identity; every round's re-parse equals the model and every differing
byte lies in a MODELED span — measured PER ROUND against each round's written image, the whole list
printed, not only on the final image (s309 review F10), and `sim.savewriter.modeled_spans()` called WITHOUT block overrides
still returns exactly the pre-B27 list (the older rungs' strictness must not be loosened by this
rung); **G9** THE FALSIFIER: poisoning one faction's ENERGY in the written image only shifts that
faction's later leg arithmetic INTO the final container (the other seven untouched, counted), while
the model-fed smuggler that keeps its own ledger stays byte-identical to the clean run; **G10**
the rivals fail the same fit, MEASURED (the smuggler row is two counted numbers — poisoned
factions carried by the honest run minus those carried by the blind smuggler — not a difference of
counts that can cancel; s309 review F7), and determinism: two runs → identical rows digest,
identical PRINTED-TABLE digest and identical final-container sha256, all three pinned to literals
inside G10 (the rows digest alone would let table text drift unnoticed; s309 review F9).
`scripts/b27_mutate.py` re-creates the defects by anchor->replacement in a fresh subprocess and
exits non-zero unless each reddens EXACTLY its declared (MEASURED) gate set.
DECLARED UNMODELED: the feeder's per-slot `v` (the 34-slot item table's runtime row order is only
pinned for 5 facilities — B4's "table-later" OPEN row — so per-faction upkeep on the AI factions is
alpha-table ASSUMED, exactly as B4 declared it); the relative order of the income add and the
upkeep feeder (only settle < snapshot < refund is pinned by address order, and the two adds are
commutative on this fixture); the nouns of +2fc/+308/+310/+3f8 (M330/M331) and of the difficulty dword
(**ANSWERED by M332**: 0x985aec is the runtime mirror of the win-INI pref "Difficulty",
master 0x92bde8; the index->label order stays open); which factions the game would really charge (the eight blocks are run
uniformly, as B25 applies the gesture to every unit); whether the refund leg ever runs in this
save at all (measured inert here). No box time, no /proc, no gdb, no game-binary load.

---

**B28 - the UPKEEP FEEDER made EXECUTABLE: FUN_004f47f0's per-item charge loop runs on the save's
OWN base records, and the CARRIED HALF-UNIT becomes a field the WRITER owns** (`sim/feeder.py` =
the law, `sim/composedfeeder.py` = the run; s316 authored this rung from main 497d766, as B14-B27
did).** B27 made one round's energy flow executable but took the feeder's per-item `v` as an INPUT
(`sim.economy.base_upkeep` sums alpha rows into `feed`); M333 then pinned the loop's LAW statically
— ids 1..38 VISITED / 1..34 CHARGED, a slot charged only when its bit is set in the 304-B base
record at `+0x8c`, the cost read from the stride-48 item table at `row0+0x10`, the halving gated on
`ds:0x985ba0` (sign + owner-byte compare), and bit5 of `block[own]+0` a CARRIED HALF-UNIT exclusive
to this function. None of that was code: the sim still charged the raw alpha sum, so a round whose
costs are odd silently lost the half-unit and the rung could not say which price path a save took.
B28 executes the law, reads the gate out of the CONTAINER, and persists the carry through the
writer.

`python3 -u -m sim.selftest --b28` must print `PASS B28: 8/8 gates` (authored once in
`sim/composedfeeder.py`; `--b28` only relays, so the two entry points cannot print different text)
with: **G1** transcription integrity — every leg pin is a (label, address, FIELD TOKEN, file) triple
and ONE committed evidence line must carry BOTH the address and the token claimed for it (an address
that merely occurs somewhere proves nothing), counted, with the deliberately-bogus control pin inside
the same list so it is measured in the same pass and must hit nothing; **G2** the bounds are READ,
not retyped — the loop's init and BOTH cmp immediates are parsed out of the committed M333 census
lines and the executable loop's own VISITS/CHARGES ranges are derived from the parsed numbers
(rival: 0-based whole table); **G3** the bitmap gate on the save's OWN bytes — per base, the charged
id set equals the decoded `+0x8c` bits ∩ the charged range, and the width gap is MEASURED: the bytes
beyond the pinned dword (`+0x90..+0x93`, the ids 32..63 window — only ids 32..38 are reachable) are
scanned in every base record of the save and printed, and the SAME scan is run as a CONTROL over the
pinned dword's own window (`+0x8c..+0x8f`, nonzero in 14/18 records), so "ids 32..38 are inert here"
is a count taken by an instrument shown to see bytes, not a wave (rival: charge every table row
regardless of the bitmap, at counted bases); **G4** the price-path gate read out of the CONTAINER —
`ds:0x985ba0` is inside the carried state header, its value is read at `mem2file(0x985ba0)` and the
sign skip is applied, so which path THIS save took is measured (and its inertness printed: the
halving runs 0 times when the dword is negative), shown not to be a stub by sweeping the dword over
the save's own base indices and counting how many flip to the halved path per owner byte (rival:
unconditional halving, at counted cells); **G5** the carry law against the instruction semantics —
over a swept (cost, carry_in) grid the charge is `trunc((cost+carry)/2)` with the SUM's parity
written back into the SAME bit (the `cdq/sub/sar` trunc-toward-zero shape, not a shift), and three
rivals are MEASURED at counted cells: floor-halving, zero-the-carry, round-half-up; **G6** the carry
PERSISTED THROUGH THE WRITER, **on synthetic fixtures only** (this save's own run touches no faction:
the honest pass's touch set `[]` and its rewritten bit5 octet, equal to the container's, are measured
and asserted) — `block[own]+0` joins the modeled spans for this call only, the unmutated build is
still the identity, every differing byte lies in a modeled span, a fixture two-round run with an odd
first-round total leaves bit5 SET in the written image and changes round 2's charge by exactly 1
over the differing set (the zero-carry rival differs at counted factions, and the zero-carry baseline
is licensed by an all-ones carry-seed tie on the full-price path), and `savewriter.modeled_spans()`
called WITHOUT overrides still returns exactly the pre-B27 list (the older rungs' strictness is not
loosened); **G7** parity with the game's own recorded rows — the five live-pinned (id, name, cost)
rows, the raw sum, the disabled-list sum and the recorded HUD `0x744f28` are PARSED out of
`evidence/b4_economy.txt:24` (never retyped here) and the executable feeder on the full-price path
reproduces both sums from the live-pinned costs, while the alpha-derived table is checked against
those same five rows and the mismatch count printed (this is the ONLY part of the 39-row item table
any recorded read pins — the rest stays OPEN and is declared); **G8** rivals + determinism — every
rival FAILS on the printed numbers, and two runs give an identical rows digest, an identical
PRINTED-TABLE digest and an identical final-container sha256, all three pinned to literals inside
G8. `scripts/b28_mutate.py` re-creates the defects by anchor->replacement in a fresh subprocess and
exits non-zero unless each reddens EXACTLY its declared (MEASURED) gate set.

DECLARED UNMODELED: the item table's runtime row order beyond the five live-pinned ids (alpha has 71
`#FACILITIES` rows, the runtime table has 39 — the mapping is pinned only where a recorded live read
pins it); the NOUN of `ds:0x985ba0` (M333: no writer in .text, noun INFERRED — B28 reads its VALUE
out of the container and gates the two paths, it does not name it); which faction `ebx`
(`BYTE[[ds:0x8f0d60]+4]`) is for a non-player feeder call (the carry address uses it; the save's own
`own_player` dword is printed as context only, never equated to it); the REMOVAL path the same loop
takes when energy goes negative (M333's OPEN lead, pick (x7) — B28 stops at the `jge`); the
per-faction disabled list for the AI factions (only the player's recorded one is used, at G7).
No box time, no /proc, no gdb, no game-binary load.

---

**B29 - the ITEM TABLE made DERIVED, not assumed: the feeder's per-slot `v` is computed from alpha
`#FACILITIES` through the M337 LOADER LAW (record i = alpha row i-1), so `sim.economy`'s
`ALPHA_SHIFT = 1` stops being an ASSUMPTION and becomes a measured consequence of the loader**
(`sim/itemtable.py` = the law, its gates in the same file; s319 authors this rung from main
f312c8d, as B14-B28 did).** B28 executed the feeder but took its price table from
`sim.economy.upkeep_table`, whose `ALPHA_SHIFT = 1` row (`runtime id = alpha line index + 1`) is a
B4-era ASSUMPTION inherited from `m32-m84e.md:270`; B4 itself printed four `table-later` rows that
DIFFER under it ("Quantum Converter 5 vs M46 live read 6", "Quantum Lab 4 vs 3") and declared the
runtime row order OPEN. M337 then pinned the order statically: the loader at `0x57a7ef..0x57a899`
opens `FACILITIES`, walks `esi = record+0xc` from record 1 by 0x30 to record 72, reads one line per
iteration and switches to the 11-token path exactly at alpha's first 11-token row (index 38 ->
record 39); the consumer bound is 39 (`cmp esi,0x27` @`0x4f4a35`), not the array size. B29 executes
that loader as a builder over `data/alpha.json`, derives the 72-record table (record 0 the
placeholder the loop never writes), reprices the feeder from the DERIVED table, and settles B4's two
DIFFERS rows as a measured id-convention artifact.

`python3 -u -m sim.selftest --b29` must print `PASS B29: 9/9 gates` (authored once in
`sim/itemtable.py`; `--b29` only relays, so the two entry points cannot print different text) with:
**G1** transcription integrity - every leg pin is a (label, address, FIELD TOKEN, file) triple and
ONE committed evidence line must carry BOTH the address and the token claimed for it, counted, with
the deliberately-bogus control pin inside the same list so it is measured in the same pass and must
hit nothing; **G2** the loader window is READ, not retyped - the census's own record numbers
(start/branch/end/iterations, consumer bound) and its token census (`{6,7,11}` counts) are parsed
out of `evidence/m337_item_order.txt` and the executable builder must REPRODUCE them from
`data/alpha.json` (rival: the array is 39 records); **G3** the derived table must equal the sim's
table for every chargeable id - name and upkeep over ids 1..38, plus the shift-1 identity on all 38,
with the shift-0 rival differing at counted ids (this is what turns `ALPHA_SHIFT` from ASSUMED into
VERIFIED); **G4** the five live-pinned (id, name, upkeep) rows (b4 prints the upkeep column
under a `cost` label), parsed out of
`evidence/b4_economy.txt`, are reproduced by the DERIVED table (0 mismatches), and the recorded raw
sum 3 / disabled sum 2 are recomputed from the derived costs over the recorded facility set, with
the at-alpha-index and reversed-order rivals failing at counted ids by NAME, and the parsed
disabled list pinned (`[8]`, the no-list sum differing by exactly 1); **G5** B4's four
`table-later` DIFFERS rows, parsed out of the same evidence, are MEASURED: read at the ALPHA INDEX
the derived table reproduces all FOUR M46 values exactly (at index+1, zero of four), while by NAME
that convention puts the wrong facility at all five ids B4 pinned - so ONE id convention cannot
explain both sets, and the residue is M46's alpha-line numbering, not a different runtime order
(the rival's value-only score 3/5 is printed at G4 because values alone do NOT discriminate); **G6** the boundary is a NUMBER - the derived
records 39..71 (the 11-token/project rows from the branch on) are built, printed and shown
UNREACHABLE by the feeder's charge bound, i.e. the set of records the consumer can charge is
the set before the branch, counted: the parsed charge bound is 1..34, so ids 35..38 are in-branch
but uncharged and nothing past record 38 is reachable; **G7** reuse, not forking - the feeder
re-run on the save's own container with the DERIVED table reproduces B28's pinned anchors (rows
digest `705a4520c08c4062`, print digest `99c52201f073499d`) and the container's own base totals
are unchanged, so nothing in B28 is loosened or re-derived; **G8** rivals + determinism - every
rival FAILS on the printed numbers, and two passes give an identical rows digest, an identical
PRINTED-TABLE digest and an identical derived-table sha256, all three pinned to literals inside G8;
**G9** the alpha file is read, not typed - names/costs/upkeep come from `data/alpha.json`, the
counts printed (71 rows, 42/2/27 field-widths) equal the census's own counts, and a mutated
`alpha.json` WRITTEN TO DISK and RELOADED through `sim.rules.load` (one row's upkeep +1) moves
exactly that one derived cell and reddens G3 at one id (the save argument is the run's container -
G7 replays B28 on it, so a different SAV is measured, not ignored).

DECLARED UNMODELED: records 39..71's trailing columns (the 12-store order beyond `+0x10` is M337's
decoded `+00,+0c,+10,+14,+18,+04,+18,+1c,+2c,+24,+28,+20`, but only `+0x10` is priced here, since
only it is charged); WHY M46 numbered its two rows by alpha line (a source-side convention, not
re-derivable from the committed bytes - the gate measures the consequence, not the cause); the
6 rows whose tails are commented out in this `alpha.txt` (M337's pitfall) are irrelevant to the
price column but the 11-token path's re-sync is INFERRED, as M337 declared; whether the game's
runtime table is patched by any non-loader writer (no such writer is claimed either way here).
No box time, no /proc, no gdb, no game-binary load.

**B30 - the COMPLETION leg made executable: a paid queue item BECOMES a facility the base HAS -
the reader's inverse setter writes one bitmap byte, the writer carries it into the container's own
304-B record, the reload reads it back, and the NEXT round's bill moves by B29's DERIVED upkeep
(not by a constant), with M46's disabled-list rule deciding when it does NOT move**
(`sim/composedfacility.py` = the run and its gates; s321 authors this rung from main 134be9a, as
B14-B29 did).** B11 executes the queue mechanics and B29 prices the bitmap, but nothing yet
executes the step that CONNECTS them: the moment the queue's item id is stamped into
`base+0x8c..+0x8f`, the same bitmap the feeder charges. The bit law is already in `sim.feeder`
(`fac_bit`: byte `item>>3`, bit `1<<(item&7)`, M46's `0x421fe0` reader form); B30 executes its
INVERSE as the completion, because the mapper `FUN_00507410` is the single 39-bit splitter that
produces the `(byte, mask)` pair once and every consumer in the census applies it to `+0x8c`.
The setter itself ASSUMED (no completion routine in this rung's evidence) - G2 measures that the
pair is a bijection over ids 0..38, which is what makes the inverse the only candidate; the
missing writer opens a census pick, declared below.

`python3 -u -m sim.composedfacility` must print `PASS B30: 6/6 gates` (and
`python3 -u -m sim.selftest --b30` only relays, so the two entry points cannot print different
text) with: **G1** the completion is READ out of the container's own queue - all 18 base records
are decoded (idx, name, owner, the `+0x50` head id, the ids the base already owns), the eligible
set is `1 <= id <= 31` (the four PINNED bitmap bytes) AND inside the feeder's parsed charge window
AND not owned - heads in 32..38 are ineligible and their count is printed and pinned (`[]` here);
the target is the first eligible base of the save's OWN player, and the printed count of eligible
bases and the target triple are asserted, so a save whose queue changed changes the run, not just
the commentary; **G2** the setter is the reader's
INVERSE - for every one of the 32 ids in the pinned window, set-then-read through `sim.base.facilities` contains that
id and no other new bit lands in the 32-bit window, the SWAPPED-orientation rival (byte
`item&7`, bit `item>>3`) is scored on the same loop and fails at a counted number of ids, and id
39 is REFUSED by the guard (its byte `5` is outside the confirmed four-byte window); **G3** the
write is ONE BYTE of the 304-B record - the per-byte diff of the target record against the
original is exactly `{0x8c + (item>>3)}` with delta `1<<(item&7)`, `facilities()` before/after
differs by exactly `[item]`, and the other 17 records are byte-identical, all counted; **G4** the
WRITER carries it - `build_image(..., base_writes=[(idx, off, val)])` (rung B30's byte-granular
companion to B27's dword-shaped `block_writes`) recomposes the container, the RELOADED image
reads the item back through the same `facilities()` decoder, `n_bases`/`n_units`/year/tail are
unchanged, and an identity build with no `base_writes` is byte-identical to the original file
(the hook is inert when unused; the rival that writes the WRONG base index fails the reload); **G5**
the BILL moves by the measured rule, not a constant - the target base's `sim.feeder.charge_base`
total on the reloaded bitmap minus the original equals
`sim.economy.item_upkeep(B29 table, item, disabled)` priced off the RELOADED record, and the same
delta is computed for all 32 ids in the window, where the "table value" rival differs at exactly the disabled ids parsed out of the
M46 archive row (`[8]` here) and nowhere else; **G6** rivals + determinism - the NO-WRITE rival
("a completion changes nothing") is scored across all 39 ids and ties only where the rule itself
is 0, the `+0x4c` pending-count misread is scored as a wrong id, every scored rival fails on the
printed numbers, and G6 RUNS THE INSTRUMENT TWICE in-process, requiring an identical rows digest,
an identical written-image sha256 and an identical printed-table digest, all three pinned to
literals as well.
DECLARED UNMODELED: the game routine that SETS the bit (ASSUMED inverse - census pick); everything
else a real completion does (the queue-pop order beyond B11's law, the minerals/storage reset,
the message and the `0x45`-handler side effects); the bitmap bytes `+0x90..+0x93` (ids 32..63),
which this rung neither sets nor reads for ids past 31 (id 39's guard is a refusal, not a claim);
whether a completed PROJECT (ids 39..71) shares the same field. No box time, no /proc, no gdb,
no game-binary load.

**B31 - the completion law TESTED AGAINST THE GAME'S OWN RUN: the recorded 10-boundary trace is
the oracle, every facility-bit GAIN and LOSS is enumerated from the record bytes at `+0x8c..+0x8f`,
the rule "the queue head id is the bit that appeared" is SCORED on those numbers and FAILS, and the
one boundary B23 parity-verified (Korolev Center r0) is replayed WITH the stamp attached: the head
id 2 is inside the facility window, the spend lands at 0 exactly as recorded, and the recorded bitmap
does NOT move - so a completion cannot be assumed to stamp** (`sim/facoracle.py` = the run and its
gates; s324 authors this rung from main, as B14-B30 did). B30 ASSUMED that a paid queue item becomes
a facility the base HAS, taking the reader's inverse as the setter because no completion routine was
in its evidence. That assumption is now measurable: `evidence/trace_m56_build_20261026_145157.jsonl`
carries the FULL 304-B base record hex at every `round_before`/`round_after` sample, so the bitmap,
the queue head `+0x50`, the pending count `+0x4c` and the accumulator `+0x40` can be decoded from the
RECORDED BYTES at each of the 20 samples - the game's own run, not a model of it.

`python3 -u -m sim.facoracle` must print `PASS B31: 16/16 gates` (and `python3 -u -m sim.selftest
--b31` only relays, so the two entry points cannot print different text) with: **G1** the oracle is
READ - 10 before + 10 after samples, 407 base-records, every bitmap decoded from its own four bytes,
the sample/record counts and the oracle digest printed and PINNED; **G2** every bit change is
enumerated per base per boundary with the queue head, pending and accumulator beside it, and the
symmetric difference of every changed sample is fully accounted by the gain/loss lists - the recorded
bitmap is NOT monotonic (6 gains, 2 losses), which a completion can never explain; **G2b** every
changed BYTE lies inside `+0x8c..+0x8f` and the decoded delta equals the RAW XOR popcount at every
changed sample; **G3** the rule "the head id is the bit that appeared" is
SCORED over all 6 gains: 0 matches, 5 heads are unit-encoded (negative or far outside 0..31) and the
one in-window head did not stamp - so the rule fails on printed numbers, not on commentary; **G4** the
recorded transaction is replayed with the stamp attached: G4a the spend is B23's parity-verified
arithmetic (`st 8 + add 1 - price 9 = 0` == the recorded after), G4b the head 2 IS inside the facility
window (the negative is not vacuous), G4c the recorded bitmap does not move at that boundary while a
stamp would move it, G4d a DECLARED 2-deep fixture (pending 2, slots `[2,6,..]`) shows the pop-first
rival stamping the NEXT item (6) and missing the head (2), G4e the no-stamp replay leaves the recorded
bitmap unchanged, G4f the anchor IS the r0 sample (`r==0`, st 8, head 2, pending 1, price 9, add 1); **G5** the oracle drives the WRITER: an ARBITRARY target bitmap (a LOSS included,
which the OR-only setter cannot express) goes into the save's own record through `base_writes`, the
reload reads it back, the diff is exactly the two bitmap bytes, the identity build is byte-identical
and the LOSS of id 8 is asserted and the other 17 records are untouched; **G6** the rivals are scored on the printed numbers and two
passes give identical digests; **G7** every anchor (rows, oracle, score, written image) is pinned to a
literal, so a trace, decode or arithmetic drift reddens a gate instead of sliding by.
DECLARED UNMODELED: the unit-id decoding that would map a queue head onto a bitmap id (M68/M69's
`NEG_TYPE` mapping rule is OPEN - this rung measures the mismatch, it does not resolve it); the
price/income law is B23's recorded fixture (price 9, add 1); which recorded loss is a raze/sale vs a
record-identity change; the trace's 19-22 bases/sample are tracked by `(idx, name)` - a key that first
appears mid-run contributes no delta (counted). No box time, no /proc, no gdb, no game-binary load.

**B32 - the UNIT leg of the completion law RUN against the game's own trace: M349's decoder turns
B31's 0/6 into 4/4 unit-head stamps - each boundary gains EXACTLY the mapper bit - and 0/2
facility-head stamps, so the shared OR at `0x4f0ec0` is confirmed on the unit path and B30's
facility setter is CONTRASTED, not merely unobserved** (`sim/unitoracle.py` = the run and its
gates; s328 authors this rung from main, as B14-B31 did). B31 declared the unit-id decoding
UNMODELED and scored "the queue head id is the bit that appeared" 0/6 by treating a negative head
as a bulk id. M349 has since answered the decode (`## M349`): head `< 0` is the NEGATED UNIT TYPE,
`>= 0` the facility item id, `-38` the sentinel; ONE mapper `FUN_00507410` =
(byte = id/8 truncating toward zero, mask = `1<<(id&7)`) serves BOTH legs over the SAME
`0x95da9c + 304*p` record - the unit leg tests the bit (`and al,cl` @0x4ef97a, a duplicate
refusal), the shared stamp site ORs it (`or BYTE PTR [eax],cl` @0x4f0ec0 off `[ebp-0x30]`, the
same decoded item). With the decoder attached the six recorded boundaries are re-scorable per
leg, and they separate cleanly: 4 unit heads, 4 exact bit gains; 2 facility-range heads (321,
outside the 64-bit map; 2, in-window) with 0 gains at their bit.

`python3 -u -m sim.unitoracle` must print `PASS B32: 10/10 gates` (and `python3 -u -m
sim.selftest --b32` only relays, so the two entry points cannot print different text) with:
**G1** the six changed boundaries are READ with BOTH heads - the BEFORE-sample head (the completed
one) and the AFTER-sample head (the rival shape) - each decoded and mapped, printed beside the
recorded gain/loss and the before/after bitmap hex, with the row count and a digest pinned; **G2**
the decode IS M349's - the 30-row `UNIVERSE` table is imported from `scripts/m349_unit_id.py`
and asserted equal to the local model row-for-row, the six heads are exactly
`[321,-2,-8,2,-3,-6]` (4 UNIT / 1 FACILITY / 1 BIGITEM), and a divergent table reddens the gate;
**G3** scored PER LEG on the printed rows - 4/4 unit heads gain the mapper bit, 0/2 facility-range
heads do, and B31's bulk rule (the raw head as the bit) reproduces 0/6 on the same rows, so the
improvement is a number, not a re-reading; **G4** the AFTER head is the rival shape and matches
0/6 - the stamp reads the head BEFORE the pop (M344's spend->stamp->pop), now on all six rows,
not only B31's declared 2-deep fixture; **G5** the mapper is the DERIVED form, pinned on six
rows (`321->(40,2)`, `-3->(0,32)`, `-8->(-1,1)`, `2->(0,4)`, `8->(1,1)`, `6->(0,64)`) and the
swapped-orientation rival (`byte=id&7`, `mask=1<<(id>>3)`) fails at every one of them; **G6** the
write is REPLAYED: the before window OR the mapper mask at the mapper byte equals the recorded
after window at 4/4 unit boundaries, and the only changed byte inside the eight-byte bitmap window
is the mapper byte; **G7** the facility side is a live COUNTER-RESULT, not a null: head 321 maps
to byte 40, OUTSIDE the eight-byte window (one counted refusal), and stamping facility 2 at Virgin
Soil predicts `04 00 00 08 00` where the record holds `10 00 00 00 00` - the facility stamp model
fails on the recorded bytes at that boundary; **G8** the two recorded LOSSES sit on the two
facility-range rows and none on a unit row, and each unit row's gain set is exactly its mapper bit
(no extra bit lands); **G9** two in-process passes give identical row and score digests; **G10**
every anchor (rows, score, per-leg score, mapper rows) is pinned to a literal, so a trace, decode
or arithmetic drift reddens a gate instead of sliding by.
DECLARED UNMODELED: WHY a facility-range head does not stamp while its unit twin does (the
facility path's own branch to the shared OR is not walked here - the rung separates the legs on
the recorded bytes, it does not disassemble the divergence); which recorded loss is a raze/sale
vs a record-identity change; the other bits a completion moves (minerals, storage, message). No
box time, no /proc, no gdb, no game-binary load.

**B33 - the FACILITY leg's branch to `0x4f0ec0` WALKED, and the walk scored on the recorded run:
the OR is reachable from the UNIT branch only - the block that holds it has one entry edge,
`0x4f0b80 jg` on the stack local `[ebp-0x30] > 0`, and that local is written at exactly one site,
the unit branch's `mov [ebp-0x30],ecx` after `neg ecx` at `0x4ef8a4` - so a head `>= 0` takes its
own spend block at `0x4efed8` and never reaches the stamp** (`sim/facilityleg.py` = the run and
its gates; s330 authors this rung from main `7d550dc`, as B14-B32 did). B32 separated the legs on
the recorded bytes and DECLARED the divergence unmodeled; the decode that makes the question
askable is M349's (`head < 0` = negated unit type, `>= 0` = facility item, `-38` sentinel) and it
is already applied at `0x4ef88b..0x4ef899` in FUN_004ef6d0, the function that OWNS the OR site.
This rung disassembles that function into a committed census (every instruction's mnemonic, the
operands that touch `[ebp-0x..]`, every branch with its target and its fall-through), builds the
CFG, and asks the CFG - not the prose - which leg can reach the stamp:

`python3 -u -m sim.facilityleg` must print `PASS B33: 12/12 gates` (and `python3 -u -m
sim.selftest --b33` only relays, so the two entry points cannot print different text) with:
**G1** the census is READ and it is the WHOLE function - the span `0x4ef6d0..0x4f26da` equals
Ghidra's own `size=12298` for `FUN_004ef6d0`, with instruction/branch/local-write counts printed
and a digest pinned; **G2** the CFG is BUILT at instruction granularity (jcc = taken + next,
`jmp` = taken, `ret` = wall, `call` returns to next; targets outside the span counted, not
silently dropped) and the block/edge counts are printed; **G3** reachability is COMPUTED from three
entries - the function entry `0x4ef6d0` reaches the stamp block `0x4f0e90`, the unit branch
`0x4ef8a4` reaches it, the facility branch `0x4efa2c` does NOT - and the three distinct reachable
sets are printed with their sizes; **G4** the stamp has exactly ONE entry edge in the whole
function (`0x4f0d94 je 0x4f0e90`), that block has exactly one entry (`0x4f0b80 jg 0x4f0ca1`), and
`0x4f0b80` is a `jg` on `[ebp-0x30]` (the census line, not a memory of it); **G5** the gate local
is written at ONE site anywhere in the function (`0x4ef8a4`, the unit branch) and nowhere in the
facility region (the blocks reachable from `0x4efa2c`), so the "shared" OR is structurally
unit-only; **G6** each leg's SPEND is distinct: facility `sub esi,edi` between `[ecx+0x40]` load/store at
`0x4efed8`/`0x4efedb`/`0x4efedd` and unit the same shape through `[edx+0x40]` at
`0x4f0ca1`/`0x4f0ca4`/`0x4f0ca6`, both `ds:0x8f0d60`; **G7** the model - unit head stamps the
mapper byte, facility head does not - is SCORED on the six recorded boundaries from B31/B32's
trace: 4/4 unit and 0/2 facility-range, 6/6 rows, the model's prediction printed beside each
recorded before/after window; **G8** the Virgin Soil boundary is the anchor: facility head 2,
bitmap `00 00 00 08 00 00 00 00` (bit 27) -> `10 00 00 00 00 00 00 00` (bit 4), the head's own
bit (2 -> byte 0 mask 4) is ABSENT from the gain set, accumulator 2 -> 0 (the round DID move
the base), and the model's "no stamp" is the only one consistent with the bytes; **G9** the
rivals FAIL on those numbers: the shared-OR model predicts the stamp window `04 00 00 08 00...`
at Virgin Soil (recorded `10 00...`) and matches only 4/6 windows, an off-map mapper refusal
covers 1/6 rows (Virgin Soil's mapper byte is 0, inside the eight-byte map), and the
after-pop head scores 0/6; **G10** the OR instruction itself is un-reachable from the facility
entry and IS reachable from the unit entry, and the census line is `or BYTE PTR [eax],cl`;
**G11** the facility region splits on the head at `0x4efe41` (`cmp ebx,0x40`) / `0x4efe44`
(`jl` to the spend) and writes the OTHER local (`[ebp-0x20] = 0` at `0x4efed1`) while the
unit block's read of it (`0x4f0d8f`) is unreachable from the facility entry - the two legs'
doors do not cross; **G12** the CFG is CLOSED (0 external targets, 0 indirect jumps) so no path
can leave and re-enter the walk, two in-process passes give identical digests, and every
anchor (census, CFG, reachable sets, score, Virgin Soil row) is pinned to a literal, so a dump,
decode or arithmetic drift reddens a gate instead of sliding by.
DECLARED UNMODELED: whether a facility completion stamps the `+0x8c` bitmap ANYWHERE (M342's
other OR sites `0x4e4528`/`0x4f3ebc`/`0x4f3f4c` are outside this function and this rung does not
follow them); the meaning of the 52-byte `0x98adb8 + 0x34*i` row (`+2 == 8`, `+0x2` bit 2) the
facility leg reads before its spend; which of the recorded losses is a raze/sale. No box time, no
/proc, no gdb, no game-binary load.

**B34 - WHERE a FACILITY completion stamps `+0x8c`: NOWHERE, proved twice - the leg
contains no writer, and the game's own paid facility completions leave the bitmap byte-
identical** (`sim/facstamp.py` = the run and its gates; s333 authors this rung from main
`f80c01e`, as B14-B33 did). B33 walked the base screen's facility branch and found the
shared OR `0x4f0ec0` unreachable from it, leaving M342's other setter sites
(`0x4e4528` = the API `FUN_004e44f0`, `0x4f3ebc`/`0x4f3f4c` in Ghidra's unnamed
`0x4f38xx-0x4f49xx` region) unexplained. This rung asks the DUMP and the RECORDED BYTES
together: which writer can a completion reach, and does one fire when a facility is paid
for? It censuses every `+0x8c` store in the whole dump, splits them into the three
families (set/clear API, inline grant, whole-word COPY), and then scores the completion
law on the 20-sample recorded run instead of asserting it.

`python3 -u -m sim.facstamp` must print `PASS B34: 10/10 gates` (and `python3 -u -m
sim.selftest --b34` only relays, so the two entry points cannot print different text) with:
**G1** the census is the WHOLE dump - instruction and `call` counts printed, the 27 call
sites of the set/clear API resolved to 8 host functions by ADDRESS RANGE (Ghidra index),
a digest pinned; **G2** EVERY reference to the four bitmap bytes is classified (194 in this dump = 11 direct
stores + 183 address loads, 9 `lea` and 174 `mov`-immediate, of which 10 feed a store through
the register), so the census cannot be a `BYTE PTR`-only sample; the 21 stores then split into
API 2 / GRANT 11 / SET 1 / COPY 7 with their addresses listed;
**G3** the COMPLETION LEG is writer-free: the queue-pop `FUN_004ef5d0` has 0 references to
`0x95da9c` and 0 API call sites, and the base screen `FUN_004ef6d0` - the pop's ONLY
caller, MEASURED from the call sites - has 0 API calls and exactly two bitmap stores
(`4f0d60 mov`, `4f0ec0 or`), both inside the unit-only blocks B33 walked (the copy at
`4f0d60` is M342's miss: its lea-window was shorter than the distance to the store); **G4** the API's host set and the pop's host set are DISJOINT (set arithmetic on
the printed tables), so no function both pops and stamps; **G5** the COPY family (a `mov`
of the bitmap word, the only writer that can express a LOSS) is exactly seven sites: two in
`FUN_0041cf20`, one in the base screen (`4f0d60`), three in the unnamed `0x4f3xxx` region
(`4f38bb`/`4f3ebc`/`4f3f4c`) and one in the charge routine `FUN_004f47f0`;
**G6** on the recorded run, the paid boundaries with a FACILITY head (0 < head < 0x40)
are printed with their before/after bitmaps - every one is UNCHANGED, so the completion
model (delta `{}`) scores 6/6 and the "head stamps its bit" rival 0/6, and the run is
scored for VACUITY too: 3 of the 6 already had the completed bit set (the stamp would be
unobservable there), 3 are DISCRIMINATING; **G7** the five
gains at PAID boundaries all have a unit-encoded before-head (outside the facility
window), so no completion can explain them - they are attributed to G2/G5's grant/copy
families, and the one no-pay boundary with both a gain and a loss (Virgin Soil) is the
COPY signature 1/1; **G8** the negative control is LIVE, not vacuous: replaying the six
facility completions through `sim.facoracle`'s transaction WITH the stamp attached
produces bytes that differ from the recorded ones at exactly the three discriminating
completions (1 byte each: Korolev Center `[8]`->`[2,8]`, Virgin Soil s1/s9 `[27]`->`[2,27]`),
so the rival is falsified on BYTES rather than on a count; **G9** the model's OWN coverage is printed as
a defect - it explains 6/6 facility completions and 0/5 gains, and a model that scored
5/5 would be one that stamps where the game does not; **G10** every anchor is a literal
(insn count, call count, the store-census digest, the run digest, the six completion heads
`[1,1,1,2,2,2]`) and the recorded-run score is recomputed on a SECOND fresh decode of the
trace, whose digest must equal the first, and each gate has a named mutant in
`scripts/b34_mutate.py`.
DECLARED UNMODELED: which of the grant/copy call sites actually fired in the recorded run
(the trace records no call stack - the attribution is family-level, not site-level); the
role of `FUN_0059ce10`'s 11 literal-item sites; whether a facility completion ever stamps
under a different rule (scenario grant, capture). No box time, no /proc, no gdb.

**B35 - WHO CALLS THE GRANT FAMILY: the base record's `+0x8c` facility window is written at
BIRTH by exactly two functions - the founder `FUN_004e47d0` (10 mapper grants) and the
new-game setup `FUN_0059ce10` (11 literal-item grants through the set/clear API
`FUN_004e44f0`) - and the recorded run says which of the two fires** (`sim/grantcall.py` =
the run and its gates; s335 authors this rung, as B14-B34 did). B34 closed the completion
leg and declared the attribution of the grant family unmodeled: which of its call sites
fired in the recorded run, and what `FUN_0059ce10`'s 11 literal-item sites are. This rung
answers "who calls" three ways, each independently falsifiable: the DIRECT call sites in
the dump (resolved to host functions by address range, cross-checked against the index's
own caller count), the ITEM SITES decoded from the pushes (item id, set/clear flag, base
register) and the mapper `FUN_00507410`'s own arithmetic (byte = item>>3, mask =
1<<(item&7), so item i is bit i), and the recorded BIRTHS - a base that first appears
mid-run carries the bitmap its creator wrote, and a founder birth is ZERO-then-OR while an
OR-only grant is not.

`python3 -u -m sim.grantcall` must print `PASS B35: 11/11 gates` (and `python3 -u -m
sim.selftest --b35` only relays, so the two entry points cannot print different text) with:
**G1** the call census is the WHOLE dump (instruction count printed, digest pinned) and it
finds exactly THREE direct `call`s into `0x4e47d0` (`0x4ccbdd`, `0x59d894`, `0x5a01f8`) and
ONE into `0x59ce10` (`0x5a1579`); **G2** every site resolves to a host by address range and
the host lists AGREE with the export's own `n_callers` (3 and 1), with zero unattributed
sites - `FUN_004cca50`, `FUN_0059ce10`, `FUN_0059ec90` into the founder and `FUN_005a0fa0`
into the new-game setup; **G3** `FUN_0059ce10`'s body holds exactly ELEVEN `call 0x4e44f0`
sites, each decoded from its last three pushes as (item, base-register, set-flag), items in
address order `[6,3,7,27,8,4,6,3,6,3,27]`: TEN push set-flag `0x1` with a register base and
ONE (`0x59d0a2`) pushes in the other order (base first, flag last - the item is still the last
push), with zero sites truncated by the printed 8-instruction push window;
**G4** the founder holds exactly TEN `call 0x507410` mapper sites, items in address order
`[1,3,6,7,3,6,7,26]` for the eight literal ones plus two computed operands measured as `eax`
(not "something non-literal"), so BOTH entries route through one mapper; **G5** the mapper's own body proves item i = bit i (the `sar 3` /
`and 7` / `shl` trio over its 17 instructions) and the API's store is `[byte + base*0x130]`
- the 304-byte record stride; **G6** the founder's bitmap init is a LEA-then-ZERO pair
(`0x4e4a5d lea eax,[esi+0x95da9c]`, `0x4e4a63 xor ecx,ecx`, `0x4e4a65 mov DWORD PTR
[eax],ecx`, `0x4e4a67 mov BYTE PTR [eax+0x4],cl` - FIVE bytes, through a register, so no
`95da9c`-operand store grep can see it) and that zero precedes EVERY OR in the body, so a
founder birth REPLACES the window while an API grant only ORs; **G7** on the recorded run
exactly three bases first appear mid-run (idx 19 `[1]`, 20 `[]`, 21 `[1,3]`, at samples
5/5/19) with their heads printed - the birth oracle; **G8** the two entries SCORE
differently on those births: the founder's literal signature `{1,3,6,7,26}` covers 3/3
(2 non-vacuous: `[1]` and `[1,3]`, 1 vacuous-empty), the new-game set `{3,4,6,7,8,27}`
covers 1/3 and leaves bit 1 unexplained on BOTH non-vacuous rows - so the founder is the
entry that fired in this run; **G9** mid-round is NOT a birth, and the separator is measured as EXISTENCE
rather than as a bit value: the six recorded bitmap changes split 4 OR-shaped (prior bits
preserved adding 2/8/3/6) and 2 replacement-shaped (`[1]->[4]`, `[27]->[4]` - a loss, the COPY
family B34 named); bit identity alone leaves ONE of them (Morgan Processing `[]->[3]`)
compatible with a founder grant, so the tie is broken by the RECORD: all six bases carry a
previous sample record (6/6), a founder birth is a record CREATION, and the birth table and
the change table are DISJOINT (0 overlap); **G10** every anchor is a
literal (site list, item tables, birth table, delta table, digests) and a SECOND pass over
the dump and a SECOND fresh decode of the trace reproduce every digest, so a dump or
decode drift reddens a gate instead of sliding by; **G11** the rivals FAIL on the printed
numbers: "the 11-item new-game path made these births" scores 1/3, "no entry grants at
birth" 1/3, and "the recorded gains are births" 0/6; each gate has a named mutant in
`scripts/b35_mutate.py`.
DECLARED UNMODELED: which of the founder's three call sites fired for each birth (the trace
carries no call stack - the attribution is entry-level); what item 26 grants and why base
20 was born empty while 19/21 got bit 1 (an empty birth falsifies "item 1 is
unconditional" - the route that skipped it is OPEN); which mid-round caller of `0x4e44f0`
(27 sites in 8 hosts) added bits 3 and 6 at r5/r7. No box time, no /proc, no gdb.

**B36 - THE FACTION-RELATIONS STATE MACHINE: the 13 bits M364-M370 named are a LATTICE with a
writer, not a set of flags** (`sim/relations.py` = the state machine and its gates; s336-chain1
authors this rung, as B14-B35 did). B35 closed the grant family; the diplomacy bits stayed
names without a transition model, and M368's ladder ("truce < treaty < pact") was a reading of
the classifier, never an executable. This rung extracts FUN_00551a20's 161 instructions from
the SAME dump the static milestones used and runs them as a program: each `test bl,imm` is a
block predicate evaluated on the CURRENT ebx, each `and edx,imm` a clear on BOTH directions,
each `or ebx,imm` a mask upgrade, and the tail `or edx,ebx` an UNCONDITIONAL write at the join
its `je` jumps over. `Relations.set()` is written independently, with the immediates as
literals, so the two implementations can disagree and the sweep says so.

`python3 -u -m sim.relations` must print `PASS B36: 10/10 gates` (and `python3 -u -m
sim.selftest --b36` only relays) with: **G0** the window is 161 insns, 8 dword stores and 9
anchor instructions byte-exact, digest printed twice from two decodes; **G1** the extracted
program is five `test bl` blocks in address order (0x7/0x1/0x10/0x17/0x1f) plus the
unconditional tail, and the CLEAR SETS are computed from `~imm` - peace 0xffee7faf clears
exactly {0x10,0x40,0x8000,0x10000,0x100000}, war 0xfaeef378 clears the ladder, the 0x17 block
clears 0x800000; **G2** parity on 16 pre-states x 2,560 masks = 40,960 pairs, 0 disagreements;
**G3** the named transitions: pact alone = 0x3, truce-after-war = 0x8000010c (commlink 0x8 and
0x100 SURVIVE), pact+war in ONE call = 0x8000011b (the tail OR re-adds the upgraded mask);
**G4** a 16-event three-faction diplomatic transcript replayed step by step, every post-word
equal to the program's and symmetric; **G5** on 40,976 transitions the pact write always
carries treaty, a war-only write always leaves the ladder empty, and every step is symmetric
and idempotent; **G6** FUN_005076d0's chain (0x507975..0x5079a7 - the three ladder tests, the mismatch
store and the scored inc) walked as an interpreter agrees
with `Relations.classify` on all 65,536 (current, wanted) byte pairs, and pact+treaty does NOT
satisfy a want of treaty - ordered EQUALITY, M368's law; **G7** the three peace hosts decode to
(4, 0x691144)/(2, 0x691150)/(1, no poster) and the action layer maps pact->0x3,
vendetta->0x80000118; **G8** five rivals (independent flags, set-replaces, war-as-plain-OR,
clears-after-OR, numeric-rank classifier) each differ on printed cases; **G9** the window and
transcript digests are pinned and reproduced on a second decode. Each gate has a named mutant
in `scripts/b36_mutate.py`.
DECLARED UNMODELED: the noun of 0x800000 ("lock/proposal", cleared by every 0x17 write) and of
0x40/0x8000/0x10000/0x100000 (the peace clear's other four bits); which site fires each
transition in a live game (the census is 169 call sites, M368); the 0x94d5dc slot's meaning
(M365: deadlines) and why war zeroes it only when a ladder bit was set. No box time, no /proc,
no gdb.

**B37 - THE TREATY LIFECYCLE: `0x40` arms a 50-tick cell, and the countdown is the only writer that
expires it** (`sim/treaty.py` = the timer state machine and its gates; s339-chain1 authors this
rung, as B14-B36 did). B36 modelled the WORD: a diplomacy action is a mask, the writer applies it,
the classifier reads it back. It could not model TIME, and M375 measured that exactly one bit has
any: the 4 stores that leave `0x40` set all write `0x32` (50) to the parallel cell at `0x94d4c8`,
and the upkeep pass at `0x5552b6` decrements it and clears `0x40` at zero. This rung extracts that
countdown block from the SAME dump and runs it: the `lf` at `0x5552b6`/`0x5552bc` is a null-test,
`dec`+`test`+`mov`+`jne` is the decrement-and-store, and the `and al,0xbf` at `0x5552d1` fires ONLY
on the tick that reaches zero. `sim/treaty.py`'s `Lifecycle.tick()` is written independently, with
the immediates as literals, so the two can disagree.

The lifecycle is then closed end to end: arm on a `0x40` request (`0x551d22`, masked by `test
cl,0x40`), arm on the two literal `or ...,0x840` sites inside `FUN_005551e0`, count down once per
upkeep pass, expire at tick 50, and - the measured asymmetry - a STATUS WRITE does not disarm the
cell: the peace mask `0xffee7faf` clears `0x40` from the word but never touches `0x94d4c8`, so the
expiry store finds `0x40` already gone and writes the word back byte-identical (a NULL write).

`python3 -u -m sim.treaty` must print `PASS B37: <n>/<n> gates` (and `python3 -u -m sim.selftest
--b37` only relays) with: **G0** the countdown block is pinned by address, instruction count and
three immediates, digest printed twice from two decodes; **G1** the arm census over the WHOLE dump:
every `0x94d4c8` reference classified (arm-read-back), exactly the sites M375 counted, and each
arm's neighbouring relations-word store PROVED to carry `0x40` by evaluating its mask chain
(`or ebx,ecx` behind a `test cl,0x40` whose `je` SKIPS the arm, or a literal `or ...,0x840`) rather than
by looking at the address or at a nearby `test`; **G2** parity of the extracted decrement against `Lifecycle.tick` on every cell value
0..255 x a pre-state sweep, 0 disagreements, and the expiry tick is exactly the 50th (49 keeps
`0x40`, 50 clears it); **G3** a replayed lifecycle transcript (arm, 49 ticks, arm again at tick 30,
status write at tick 40, run to 120) whose every post-word and cell value equals the model's;
**G4** the asymmetry measured, not asserted: after a status write the later expiry is a null write
(word before == word after) on every arm/status interleaving swept, and the cell is non-zero at that
moment; **G5** `0x800000` (TREATY ON) is cleared by all 240 byte masks that carry a `0x17` bit (an exhaustive
sweep, the 16 without it keep the bit) and NEVER restored by expiry - the `0xbf` byte mask cannot reach bit 23; **G6** rivals FAIL on the printed numbers (a
per-turn deadline that clears on any write; expiry that also clears `0x800000`; an arm that only
initialises an unarmed cell; a countdown that decrements before testing); **G7** the digests are
pinned and reproduced on a second decode. Each gate has a named mutant in `scripts/b37_mutate.py`.
DECLARED UNMODELED: what `0x800` (set by both `0x840` arms) and `0x20000`/`0x400` (cleared by the
same masks) mean; whether a live game reaches the upkeep pass once per turn per pair (the loop
stride is modelled as one pass = one tick, never measured on the box); which of the four arms a
given treaty action takes; the `0x551d2a` site's caller. No box time, no /proc, no gdb.

**B38 — THE SE-EFFECT MATRIX MADE EXECUTABLE: the rules file's `#SOCIO` grid drives a faction's
11 effects, and the agenda signature the AI consumes** (`sim/socio.py` = the matrix, the
application and the consumer; s342 authors this rung, as B14-B37 did). B36 modelled the
diplomacy WORD and B37 the one bit with a clock; neither touches the other half of the faction
record. M376 proved `0x92babc` is alpha's `#SOCIO` 4x4x11 grid and that FUN_0057a070 builds it by
counting each effect token's leading `+`/`-` against the 11 keyword names at `0x9270c0`; M379
proved the only consumers of the stored signature (`+0x594`) are two AI scorers that add on `>0`
and reject on `<0`. This rung loads the matrix from the rules file the exe itself reads, applies a
faction's four SE settings, and runs the bit-24 agenda consumer over the result — the effects
table stops being a table and becomes a function of a faction's politics.

`python3 -u -m sim.socio` must print `PASS B38: <n>/<n> gates` (and `python3 -u -m sim.selftest
--b38` only relays) with: **G0** pins: `data/alpha.json` and the text dump's sha1, the 11 keywords
and 4 categories agreeing with M376's own evidence line, digest printed twice from two decodes;
**G1** geometry computed from the dump's coefficients, not assumed: rows `0x350/0xd4`=4, cells
`0xb0/0x2c`=4, cell width 11 at `0x52b822`/`0x5a1203`, the `lea` disp `0x92babc`, and the model's
own shape equal to it; **G2** parity against the two vectors M376 measured off the emulated parser
(`Police State`, `Free Market`) RE-READ out of `evidence/m376_socio_grid.txt` and compared field by
field, plus its structural counts (4 empty cells all at choice 0, 12 first-positive cells, Police
State's first positive = 2); **G3** all 16 vectors printed with values derived from the token
lengths only, every effect keyword resolving to exactly one column, |v| <= 5, and each cell's
tokens distinct; **G4** the application: four settings produce one 11-vector — exclusive per
category, linear over the whole 256-setting sweep against a from-scratch reference, with a printed
single-category delta; **G5** the consumer: the bit-24 writer's stored triple (category, choice,
first-positive signature) for every cell, the 4 empty cells' signature = -1, and the polarity
MEASURED at M379's two readers (`mov eax,[..+0x927b24]` / `test eax,eax` / `jl` = the reject arm);
**G6** the measured NEGATIVE:
zero `0x92babc`/`0x92ba98` operands in M383's per-unit military chain (`0x557980..0x557a20`), so the
matrix is NOT an input to `0x94e48c` and the model refuses to wire one; **G7** five rivals FAIL on
the printed numbers (sign-only counting: Free Market POLICE -1 not -5; alphabetical columns;
all four choices of a category accumulated; the Future Society row dropped; last-positive instead
of first); **G8** the digests are pinned and reproduced on a second decode. Each gate has a named
mutant in `scripts/b38_mutate.py`.
DECLARED UNMODELED: which live event selects each category (the UI path); whether row 3 is
reachable at all (M376: the agenda consumer never samples Future Society); any arithmetic between
the 11 totals and the unit/energy stats — no such consumer is measured, so none is invented. No box
time, no /proc, no gdb.

**B39 — THE RELATIONS API FAMILY: four entry points, TWO words** (`sim/relapi.py`). Every rung from
M364 to M388 has mapped ONE dword, `0x94d448`. The peace host that M368 left open (`0x523f4c`)
calls three APIs in a row — `0x551a20(esi,edx,0x50)`, `0x551a20(esi,edi,0x1)`, `0x551c40(esi,edi,
0x2000)` — and `0x551c40`'s stores land at `0x94d468`: eight dwords deeper in the SAME 2095-dword
faction block (M297's identity). A sibling API at `0x551d70` writes `0x94d468` too, and `0x551cf0`
writes `0x94d448` plus the B37 lease cell `0x94d4c8`. So the pair is a PAIR OF WORDS, not a mirror,
and each API has a measured field home, an arg guard and a verb. This rung extracts the four bodies
from the dump, censuses every relation store in each, and runs the peace host's own three-call
sequence on a constructed pair of words.

`python3 -u -m sim.relapi` must print `PASS B39: <n>/<n> gates` with: **G0** pins (dump row count,
the four entries, each body push-ebp..ret at a pinned instruction count); **G1** the STORE CENSUS per
body — every relation displacement printed with its verb and partner register, field homes separated
(`0x551a20`->A, `0x551cf0`->A+lease, `0x551c40`->B, `0x551d70`->B) and `0x551c40`'s two OR stores
proved to take DIFFERENT partner registers; **G2** the index algebra decoded from each body's
`shl/add/lea/sub` chain equals the 2095-dword row scale for all four, and `0x94d468-0x94d448 = 0x20`
= 8 dwords; **G3** the arg guards measured as immediates (`test bl,0x7`, `test bl,0x20`,
`test cl,0x40`, the mode arg at `+0x14`); **G3b** the lease store's own immediate (`0x32`) and the
`0x20` arm's AND constant (`0xffffffbf`) read out of the census, not the model; **G4** the model
EXECUTES the measured verbs including the census immediate; **G5a** the peace block's call sequence
with its masks; **G5b** the `je 0x523f46` skipping both the `0x1` and the `0x2000` write; **G5c** the
executed truth table (pair / self-pair / bit0 clear / bit0+`0x2000000` / `0x2000000` without bit0);
**G5d** the three host guards pinned by address, operand and target; **G6** four rivals FAIL on the
printed numbers (one-matrix, B-as-mirror, unconditional `0x1`, `0x94d468` as padding); **G7** digests
twice. DECLARED UNMODELED: the ladder body of `0x551a20` (B36 owns it — only its field home and
stores are censused here); the noun of the `0x1` write on A; every noun on word B; B's readers. No
box time, no /proc, no gdb.


**B40 — THE EXPEL HOST `FUN_0053f9f0`: the last bare treaty writer sits behind an expelled-unit
counter — only a NON-ZERO count grants `B[f][p] |= 0x2` and `A[f][p] |= 0x100000`**
(`sim/expelhost.py`; s344 authors this rung, as B14-B39 did). B39 executed the first peace host's
guard chain (`0x523f4c`); M368 left the second (`0x53fcb3`, mask `0x2`, no poster) open. The dump
shows the site is a function TAIL: a sweep of the unit array (`0x933278`, stride `0x34`) that
relocates every unit of faction `arg2` standing on `arg1`-owned land (`0x5ab240`+`0x5ab320` = the
measured remove-from-map/set-position pair), counting each relocation, and - only when at least one
relocation happened - calls `0x551d70(f=arg2, p=arg1, 0x2, mode=1)` and `0x551cf0(f=arg2, p=arg1,
0x100000, mode=1)`. Both calls pass the argument names TRANSPOSED (f comes from `[ebp+0xc]`, p from
`[ebp+0x8]`), and the second word write is the eviction grievance M375 named INF. This rung extracts
the 242-instruction body, decodes the provenance of both calls' four pushes, censuses the counter's
writers and the guard chain, and runs the host as a program on constructed worlds.

`python3 -u -m sim.expelhost` must print `PASS B40: <n>/<n> gates` with: **G0** pins (dump rows, the
body push-ebp..ret at 242 instructions, every anchor instruction address/mnemonic/operand); **G1**
the relation-call census: exactly two calls into the family in the body (0x53fcb3 -> 0x551d70,
0x53fcc4 -> 0x551cf0) and the decoded args from the push provenance (f=arg2, p=arg1, mask 0x2 /
0x100000, mode 1); **G2** the counter gate: `[ebp-0x4]` initialised 0 at entry, exactly two `inc`
sites, each preceded by the relocate's `call 0x5ab320`, and `test eax,eax` / `je` straight to the
epilogue; **G3** the filter chain decoded from the bytes: the unit-record displacement census
{0,2,4,0xa,0xe,0x11,0x27}, the type-row scale 52 from BOTH `lea` chains, type byte gate `0xb`,
land test `(rec&0xe0) >= 0x60`, tile owner `+7` against arg1, the 8-entry ring tables/limit, the flag
mask `0xfcffbdff` at two sites, base-row scale 304, the 144-byte domain table; **G4** the model
EXECUTES the host on constructed worlds (expel by path A ring home, by path B base teleport, and the
counter's multiplicity: one unit with two qualifying ring tiles counts 2); **G5** the writes preserve
seeded bits (OR) and the lease cell stays 0; **G6** parity with M375's recorded line (the single
0x100000 site 0053fcc4 and the stride site 0053fc90); **G7** six rivals FAIL on the printed numbers
(unconditional tail, unswapped args, mask 0x1, mask 0x10000, distinct-unit counter, owner from byte
+2); **G8** the digests are pinned and reproduced on a second decode. Each gate has a named mutant in
`scripts/b40_mutate.py`.
DECLARED UNMODELED: the helper bodies (`0x5ac860`, `0x5ab130`, `0x5a5c00`, `0x5a6330`, `0x4738c0`,
`0x473810`, `0x4e3700` = nearest-owned-base scan, modeled as a nearest-by-Manhattan oracle over the
world's base list) - the model takes them as world oracles with the
host's own use of their return values reproduced; the ring tables at `0x6784a0`/`0x6784c4` and the
BSS flags at `0x92a394`/`0x92ae81` are zero at file time, so the ring geometry is a parameter; the
noun of the cleared flag mask `0xfcffbdff` and of the unit's `+0x11`/`+0x27` fields; which of the 7
direct callers fires in a live game. No box time, no /proc, no gdb.

**B41 (s346, slice P1) — NEW GAME FROM SCRATCH: map + start pods → the founder law for the whole
game → state WRITTEN, RE-PARSED, and PLAYED (`sim/newgame.py`).**

*Definition.* The rung assembles a new-game state container from recorded inputs only — the m289
golden's own start state (`programs/saves/m54b_clean.SAV`: 64×64 embedded grid, 18 seed bases over
the 7 factions in play, human 3) plus `data/alpha.json` — synthesizes ONE 52-B start pod per
recorded founder event (`evidence/m289_gdb_raw.log`: 7 `FOUND ret=0x4ccbe2` + 2 `DESTROY` rows in
log order), and runs every pod through the executable law chain **B14 scan → B13 dispatch → B10
founder ledger** (`sim.podscan.scan_esi`, `sim.podscan.dispatch_leg` + `sim.hubfound.dispatch`,
`sim.basefound.Ledger.found/destroy`). The ledger then goes through **B8 `sim.savewriter.build_image`
(bases_override)** and is re-parsed by **B2 `sim.save.parse`**; **B6 `sim.headless.simulate`** plays
the re-parsed image 5 turns. *Scenario inputs vs laws:* the pod tiles are scenario inputs — the
golden's recorded founding positions — because the repo carries NO recorded brand-new-game trace;
what the rung MEASURES is the law chain and the composition: the scan argmax on real grid bytes
(own-tile site value > 0 for all 7), the dispatch legality both ways (own-tile founds, a distant
target never founds), the strict per-op accounting (every op's pre-count equals the recorded cnt,
9/9 rows, peak 24, end 23), which bases the LIFO compaction kills, the writer/re-parse identity, and
the golden parity below. A brand-new procedural planet (setup `FUN_0059ce10`) is DECLARED UNMODELED.

*Accept (runnable).* `python3 -u -m sim.newgame` prints
`PASS B41: <n>/<n> gates  digest <hex16>` (digest from TWO identical in-process builds; the module
is also run twice from the shell and both digests are recorded) and writes `evidence/b41_newgame.txt`
with the gates G0–G9: pins; seed-vs-trace-start; pod-record round-trip (B13: owner/x/y are read
back from the POD record bytes; `cnt` is the log's pre-count, checked in G5) and the events' FOUND
rows == the golden tuples; scan law 7/7 esi==0 with own site value > 0; dispatch law (gated
founds == the golden tuple; the distant rival never founds); strict accounting + peak/end; write →
re-parse identity (23 records, multiset equality); **the m289 post-founding parity**: re-parsed
`n_bases` equals the golden census `POST: count=23` parsed from `evidence/m289_founder_vector.txt`,
the 5 surviving and 2 destroyed founding tiles (derived from the recorded op stream, never
hardcoded) are present/absent in the re-parsed array exactly as recorded, and all 7 factions in
play own ≥ 1 base after founding; and headless play of the re-parsed image (B6 validate green,
7 factions × 5 rounds of economy, year +5).

*Parity oracle.* The m289 golden record, read AT RUN TIME: `evidence/m289_founder_vector.txt`
(`POST: count=23`), `evidence/m289_gdb_raw.log` (7 FOUND (fac,x,y,cnt) rows + 2 DESTROY counts, via
the B13/B14 parsers), `evidence/trace_m289_20261110_071759.jsonl` (start row year/n_bases). Rival
writers/legs that FAIL the same fit: the ungated dispatcher (founds at the TARGET tile), the FIFO
destroy (kills the seed base instead of the last-founded), the B10 first-unoccupied placeholder
tile, a truncated `bases_override`.

*Mutants (Tier-A gates).* `python3 -u scripts/b41_mutate.py` -> `RUN PASS 12 mutants, NO-OP MU10` —
one named killer per load-bearing gate (MU1 own-tile scan gate dropped, MU2 gated distant leg,
MU3 destroy skipped, MU4 FIFO destroy, MU5 truncated written array, MU6 pod fields transposed,
MU7 start-row seed break, MU8 turns, MU9 pin break, MU11 second-build digest differs, MU12
ungated rival founds at its own tile) + NO-OP control; every V row in `NAMED.md ## B41` names its MU.

*DECLARED UNMODELED:* procedural planet generation and pod placement (new-game setup `FUN_0059ce10`
is not a decoded law — the scenario seeds the recorded start state instead); pods are scenario
markers, NOT appended to the written image's unit array; the 30-turn clock to the golden POST year
2180 belongs to B21 (composedrun), not this rung; unit/queue interiors of the founded bases
(facilities, production) inherit the save's pass-through spans unchanged. No box time, no /proc,
no gdb.
**B46 — UI skeleton: Script.txt panes + decoded PCX/FLIC/CVR -> main menu -> new game screen (headless render)**

DEFINITION: `sim/ui.py` models the shipped UI as (a) the pane corpus parsed from `programs/Script.txt`
(`script_parsed.json`: 1,357 panes `{id, props{x,xs,y}, widgets[{kind in caption|directive|itemlist|
button|listbox}], text_lines?}`), (b) a screen router over the recorded menu tree `TOPMENU` -> START GAME ->
the new-game setup chain WORLDSIZE->WORLDLAND->WORLDTIDES->WORLDORBIT->WORLDCLOUDS->WORLDLIFE->DIFFICULTY->
GENDER->NAME->FACTION (chain ORDER is a declared model choice - Script.txt carries no pane->pane edges), and
(c) asset decode reused from repo root: PCX via Pillow (`openinga.pcx`, `monzoom2.pcx`), FLIC via
`flc_decode.decode` (`turn.flc` frame 0, palette `programs/palette.pcx`), CVR via `cvr_decode.load` (`Ni.cvr`).
`--shot` composites ONE 1280x768 PNG: left = main menu, right = new-game setup screen over the decoded PCX
background, with FLIC frame-0 art blitted and the CVR summary as text.

RUNNABLE ACCEPT: `python3 -u -m sim.ui --shot` prints `PASS B46: <n>/<n> gates  digest <hex>` and writes
`evidence/b46_ui.png` + `evidence/b46_ui.txt` (one line per gate; cite that file `path:line`).

PARITY ORACLE: `script_parsed.json` (the pane corpus, parsed from the shipped Script.txt); skill
`ui-assets.md` recorded facts (1,357 panes; `turn.flc` 20 frames @128, sizes
`1081+5x196+[132,120]+4x196+[120,132]+5x196+16` tile EOF - corrected, the earlier 18x196 figure was false);
exe-cross-validated CVR magic `0x525643` + declared-vs-parsed object-count check (`cvr_decode.py`,
FUN_006446e0 / FUN_00644d70).

GATES (Tier B - runnable accept + discriminating assertions; no V rows, so no NAMED mutants;
G6's negative assertion carries the discriminator mutant in `scripts/b46_mutate.py`):
**G0** corpus: exactly 1,357 panes, every pane has an UPPER id and widget kinds inside the recorded set;
**G1** `TOPMENU` itemlist == the recorded 7 items, exact list equality;
**G2** all 10 setup-chain panes present with their recorded captions (exact strings);
**G3** PCX: `openinga.pcx` and `monzoom2.pcx` decode via Pillow, 1024x768, palette present;
**G4** FLIC: `turn.flc` size 4,473, magic 0xAF12, W x H = 233x23, 20 frames from @128 with sizes ==
[1081] + 5x[196] + [132,120] + 4x[196] + [120,132] + 5x[196] + [16] tiling to EOF (the skill's
"1081+18x196+16" figure is arithmetically false vs the bytes - corrected in skill/references/ui-assets.md),
frame 0 decodes (pixel digest pinned);
**G5** CVR: `Ni.cvr` loads: version 10.1, scene 'ACNISL.MAX', 5 objects (declared 5), 12 frames,
'pile01' 22,550 voxels / 149 colors;
**G6** router: TOPMENU SCENARIO->`SCENARIOMENU`, LOAD GAME->`LOADGAME`, MULTIPLAYER->`MULTIMENU`,
START GAME->chain head (all targets exist); rival mapping SCENARIO->`MAPMENU` FAILS (discriminating);
**G7** render: `evidence/b46_ui.png` re-opens as 1280x768 RGB, >= 64 distinct colors, two renders
byte-identical (determinism), PNG sha256 pinned in the gate rows.

DECLARED UNMODELED: pane->pane transitions in Script.txt (chain order + START GAME target are recorded
convention/inference, not byte-derived); widget geometry beyond pane width `xs`; shipped Arial TTF text
(PIL default bitmap font stands in); FLIC chunk types beyond turn.flc frame 0 (type-7 word-color semantics
unresolved); CVR voxel rendering (parse+validate only, no isometric blit); `#wave` sounds; `$NAME123` /
`$<n:a:b>` substitutions (rendered raw); every dialog pane not named by a gate. No box, no /proc, no gdb.

**B43 — unit orders + combat: order bytes, attack resolution, damage/morale per alpha rules (slice P3, s346)**
DEFINITION: the order layer every fight hangs off — (a) the alpha `#ORDERS` table as the order-value
space (9 rows, order byte == row index; unit record `+17` carries it per `## B25`/NAMED registry), (b) the
hotkey -> order transitions as recorded in the SIX live traces
`evidence/trace_m102hit{1,2,3}_r{0,1}_*.jsonl` (`key "l"`, `order_before 0 -> order_after 1`, name
`sentry`, `verified true`), and (c) the combat-rule inputs the alpha file ships: the 21 `RULES` rows whose
own comment names a "Combat" percent modifier (rows 21-41), the 7-row `#MORALE` ladder, and the 21-row
`#WEAPONS` strength column (`fields[2]`).
RUNNABLE ACCEPT: `python3 -u -m sim.combat` prints `PASS B43: <n>/<n> gates  digest <hex>` and writes
`evidence/b43_combat.txt`; `python3 -u scripts/b43_mutate.py` reddens every gate with its named mutant
and the NO-OP control reddens nothing.
PARITY ORACLE: the six recorded order transitions above vs the alpha `#ORDERS` bytes (two independent
artifacts must agree on `key -> order value -> table row`); the RULES/MORALE/WEAPONS gates compare the
model's numbers to `data/alpha.json` field bytes.
DECLARED UNMODELED: **attack resolution** — the hit-chance/damage/morale-loss law of terran.exe is NOT
settled: `0x4cffa0 issue_attack_or_engage` and `0x4cdc70 exec_action_with_target` (shard_012) are
INFERRED to resolve TARGET SEARCH (range rings, unit/base adjacency scans; from the NAMED names, not
gated), not damage arithmetic; `docs/pick-archive.md`
("Generate a combat/tech/victory pick before taking one: no footing exists") and no fight outcome is
recorded anywhere in `evidence/` (the `m102hit*` logs are rebuild-store "hits", not combat; the six
`trace_m102hit*` runs record order sets only); `scripts/smac_play.py` (3066 lines) has NO attack-order
support, so the Wine recording that would settle it must first add one — the recording to run is
`sudo -n python3 scripts/smac_preflight.py` then `python3 -u scripts/smac_play.py --turns 3
--orders-per-turn 1 --tag b43fight` once `attack` is a supported order label, capturing per-fight
hp/morale deltas; the RULES row semantics beyond their own comments (how each percent is APPLIED);
the noun of unit-record hp/defense bytes. STATUS: BLOCKED on the resolution law (see `SLICE_QUEUE.md`
P3 `blocked_on`). No box time, no /proc, no gdb in this fire.
BLOCKED PROOF (s346-b43): `scripts/b43_probe.py` -> `PASS B43-PROBE: 3/3 gates` `38b534c38cbadbc0`
(`evidence/b43_blocked.txt:16`; digest `:15` over the rendered gate lines, artifacts read twice and
identical) + `scripts/b43_mutate.py` -> 11/11 mutants + NO-OP MU4 (`evidence/b43_mutate.txt:12`).
No `sim.combat` exists; the slice stays BLOCKED.

**B42 — research: tech table index map, chooser eligibility law, depth/rescale law, discovery-ledger
and completion->pick-same-round parity** (s346 lane B42). `sim/research.py`.
DEFINITION. The engine's live tech table is the 89 `TECHNOLOGY` rows of `data/alpha.json` with row 0
(Biogenetics) dropped: live index = alpha index - 1 (proven by 10 recorded live names, Session 141,
`docs/sessions/sessions-141-141.md`; re-verified here 6/6 + the prereq-name resolution census).
Row record (stride 44 = 0xb dwords at `0x92fdd4`): four rate ints at rec-0x10..-0x4
(`FUN_005a6d90` takes their max, `FUN_005aa260` returns the -0x4 one), prereq1 at +0, prereq2 at +4
(`FUN_005a6cd0`, `ghidra_out/shard_015.c:20154`), 8-byte name at +16. The chooser `FUN_005aa030(fac)`
(`shard_015.c:22025`) loops i<0x59 (`:22045`) and admits candidate i iff both prereqs are structurally
valid (> -2; the prereq's own structure checked one level, range 0..0x57) and KNOWN to the faction -
known(tech) = bit `fac&31` of the byte array `0x985c1c + tech` (`:20154-20171`); prereq -1 means
always-known; faction must be > 0. Score = `FUN_005a90a0` (3980 B, UNMODELED); with debug bit
`DAT_00985ac4&0x200` the score rescales `score = (score<<8) / max(depth(p1),depth(p2))` where depth is
the prereq-tree recursion `FUN_005a6d40` (`:20174-20192`, bound 0x59, seed 1); non-human candidate
rolls `_rand() % (score+1)` (0 when score<1), human `FUN_00625af1` (UNMODELED); strict-max wins, first
index wins ties, no eligible candidate returns -1; with the 0x200 bit a human faction holding labs
short-circuits to its current project `DAT_0098adee`. Ledger: a project accumulates per-round lab
income and completes when cumulative >= its rate (`FUN_005aaa20` consumes the index at `0x5aaac1`);
completion fires the chooser in the SAME round and the returned index lands in the faction slot
(`0x94d7fc + fac*stride`-domain, addresses per trace).
RUNNABLE ACCEPT: `python3 -u -m sim.research` prints
`PASS B42: 7/7 gates  digest <hex>` and writes `evidence/b42_research.txt`.
PARITY ORACLE: the recorded Wine traces `evidence/m90tech1.gdblog` + `evidence/m90tech2.gdblog`
(M90, Session 141) - recorded (round, faction, chosen index) pairs r74 fac4->22 fac5->22; r77
fac5->36 fac7->32; r79 fac2->32 fac6->13; completions CONS(fac4,k5,r74), CONS(fac7,k48,r77),
CONS(fac2,k36,r79), CONS(fac6,k32,r79); the sim must reproduce (a) the 7-way index agreement
TECH/CHR/ST/RB per pick, (b) completion->pick same-round for all 4 pairs, (c) no pick on
CTRL-only rounds (r75, r76, r78), (d) the recorded picks eligible under the law given the
recorded known-facts, and (e) cross-recording slot-address stability for fac5 (0x957ba8).
DECLARED UNMODELED: `FUN_005a90a0` scoring (which candidate wins among several eligible is
score-weighted random - the sim consumes the recorded index as an observation); the human leg
`FUN_00625af1`; which of the four rate ints is the RDT cost (field identity by offset is proven,
semantic name is not); `bVar14` (shard_009.c:9359); the `0x200`-bit continuation datum
`DAT_0098adee`; the 12 alpha rows whose prereq fields read `Disable` (User-tech slots); the M90
corroboration "+0=30 (Solids)/+4=7 (Chaos)" for live Alloys, which does NOT match the alpha
Subat(11)/IndAuto(45) prereqs under the live=alpha-1 map - flagged OPEN, not used by any gate.
The engine chooser loop tests slot 0x58 (i<0x59) but alpha.json supplies 88 live rows after the
row-0 drop; slot 0x58 is outside the modeled candidate set (elig false) - UNMODELED. The ledger's
completion-check timing relative to each round's lab income (and the rate-0 degenerate case) is not
pinned by the M90 trace, which records completion rounds and not lab income; `choose()` refuses a
human faction unless a human callback is supplied because FUN_00625af1 is UNMODELED.
**B44 — THE AI TURN LOOP: expansions, builds and research run 50 headless turns with no player input**
(`sim/ai.py` = the loop and its gates; s346 lane b44 authors this rung, as B14-B35 did). P4 is the
first capability slice that puts the settled legs behind a turn loop: the B3 round walk drives the
8 faction phases; the human phase (slot 3) takes NO orders; every AI faction expands (B14 pod scan +
B13 hubfound dispatch + B10 ledger + B35 founder facility grant), builds (B11 queue + B12 completion
CREATE + B30/B34/B35 facility bitmap) and researches (the M99 per-base `+0x104` accrual into the
faction block's advance accumulator `+0x3c8` against its threshold `+0x3d0`).
`python3 -u -m sim.ai` must print `PASS B44: 9/9 gates  digest <hex>` and write `evidence/b44_ai.txt`,
and the 50-turn run must print the per-faction action-count table.
**G0** the recorded oracles parse: `evidence/m30_turn_trace.jsonl` 67 rows, the `m289` golden 7
foundings with pre-op counts `[18,19,20,20,21,22,23]`, the m56 head-2 recorded price 9, `m44d` 12
idle rounds, the save is year 2150 with 18 bases and the design table's slot 0 is "Colony Pod";
**G1** the round walk: the recorded `evidence/m30_turn_trace.jsonl` replayed through `sim.turn` is
matched 67/67 as an ordered subsequence, and the 50-turn run is 50 presses, year 2150 -> 2200,
ending in the human phase `(3, 0)`, 8 phases per round; **G2** human idle: the human faction (3) has
ZERO actions over all 50 turns while every AI faction with bases gets actions (the discriminating
assertion: an action credited to the human reddens it); **G3** expansion law: every founding in the
run is a B13 `dispatch` that returns `("found", fac, x, y)` at the pod's OWN tile (the pod record's
fields, never a scanned target), the site is `podscan.scan_esi == 0` on the grown occupancy, the
ledger count rises by exactly 1, the founded record carries the B35 founder facility signature
{1,3,6,7,26}, and the recorded `evidence/m289_gdb_raw.log` 7 foundings replay self-argmax 7/7
count-strict on the pre-op counts [18,19,20,20,21,22,23] with the ledger ending at 23 (the parity oracle); a non-self-argmax pod cannot found (rival); **G4** build
law: the recorded `evidence/trace_m56_build_20261026_145157.jsonl` still reproduces the r0 arrival
`(29,42,2,3,0)` and no r1..r9 arrival, the price used is the RECORDED per-visit price parsed from
that trace (head 2 = 9, never a recomputed price_of), and every completion in the run pays only when
`storage + income >= price`, leaves `storage + income - price`, pops ONE item keeping the stale tail
(B11) and appends the new 52-B unit record at the base tile (B12) whose bytes re-decode to the base tile/head/owner/order 0; **G5** research law: per faction
the M99 accrual `param_2 = ((clamp(mult,-5,5)+10) * raw * 10 + rem) // 100` with `raw = SUM base
+0x104` and the `rem` at block `+0x3d8` feeds the accumulator `+0x3c8`; a discovery fires iff
`threshold (+0x3d0) >= 0 and acc >= threshold` (a -1 memo from the M98 invalidation suppresses it), zeroes the acc, advances the tech index (`+0x1ac`) and is counted; the
run records at least one discovery and no discovery occurs with acc < threshold; **G6** economy law:
every round for every faction `energy_next = max(0, energy + gross - upkeep)` with `gross = SUM
base+0xfc` and upkeep from the B29-derived item table (B4's law), the initial energy read from the
faction block (`block_A + 0x220`), **G7** rivals fail on printed numbers (a loop that founds on `esi >= 9`, one that pays
without the income term, one that grants a discovery below threshold, one that lets the human act);
**G8** determinism: the run twice yields identical event-log digests and the evidence file pins them.
Each gate G0-G8 has a named killer mutant in `scripts/b44_mutate.py` (10 mutants: 9 killers + NO-OP MU10).
DECLARED UNMODELED: pod MOVEMENT (the walk target is B14's wrapped ring sum, but the per-turn move
is a declared 2-tile step; terrain/road movement costs, the M27 6-MP budget and the order-0x62
execution are B25/P7's); the AI's CHOICE policy (which base queues which item, which unit scans) -
the sim's policy is a declared fixture: every base with an empty queue queues item 2 (the recorded
m56 head) and pop-1 bases queue item 0 (Colony Pod); pod identity = the save's own 512x52 design
table (offset `units_pred - 30720`, stride 52) name "Colony Pod"; the threshold recompute
`FUN_005aab70` after a discovery (the carried threshold is reused and the next tech is tech+1); the
new base's `+0xfc` income and its queue/storage (composed as 0); combat, diplomacy and terraform
actions (P3/P11/B47). No box time, no /proc, no gdb, no game-binary load.
**B48 (s346, slice P8) — SAVE/LOAD ROUND-TRIP: the `sim.headless` state written through `sim.savewriter`, reloaded through `sim.save`, and the run continues identically (`sim/roundtrip.py`).**

*Definition.* The rung closes the save half of the sim loop. Starting from the recorded save
`programs/saves/m54b_clean.SAV` (64x64 embedded grid, 18 bases over 7 factions, 67 units, year 2150,
human 3, 242,539 B; content pinned sha256[:16]) + `programs/maps/planet.MP` + `data/alpha.json`, it
runs a DIRECT 8-turn `sim.headless.simulate` (B6). Independently it runs the first SPLIT=3 turns,
takes the engine's boundary state `(year, cur, tf)` and the per-faction energy ledger, writes an
image with `sim.savewriter.build_image(sv, year=, cur=, tf=)` (B8), reloads that image with
`sim.save.parse` (B2), and continues the remaining 5 turns (`sim.headless.simulate(..., energy0=)`)
from the reloaded image. The continuation must equal the direct run's tail exactly. A second
write/reload edge at round 5 then checks that recomposition from a re-parsed image is the same
bytes as building from the original. Tier A: every gate reads bytes/trace/numbers and has a named
mutant in `scripts/b48_mutate.py` plus a NO-OP control.

*Accept (runnable).* `python3 -u -m sim.roundtrip` prints
`PASS B48: <n>/<n> gates  digest <hex16>` (digest from TWO identical in-process builds; two shell
runs recorded in `evidence/b48_shell_twice.txt:1-2`, both the same PASS line) and writes
`evidence/b48_roundtrip.txt` with gates G0-G9:
**G0** the 3 recorded inputs sha256[:16]-pinned; **G1** the direct run: 8 turns, year 2150 -> 2158,
B6 validate 4/4 BY NAME (year-increments-per-B3, ends-in-human-phase,
economy-every-round-per-faction, energy-floor-zero), 7 factions x 8 rounds, history length 8; **G2** the split prefix (3 turns)
matches direct history[0:3] byte-for-byte (canonical JSON sha) and ends year 2153 with energy equal
to direct round 2; **G3** the written image: size 242,539 B, every differing byte inside the B8
modeled spans and the differing offsets are EXACTLY literal `[84]` (seed byte 0x66 -> 0x69 at
offset 84, high byte 0x08 unchanged; year 2150 -> 2153 pinned literally), the tail after the base
array byte-identical to the original
tail, image sha differs from the original; **G4** the reload through `sim.save.parse`: year ==
2153, cur word == 3, tf model bit == 0 (all three pinned literally), n_bases 18, n_units 67,
dims 64x64, tail_len 10,800, the FULL unit+base record byte slices equal the seed; **G5** the continuation: 5 turns from the reloaded image
with the carried energy ledger has history == direct history[3:8] (canonical JSON byte-identical,
sha printed), final year == 2158, final energy ledger == direct final, B6 validate 4/4;
**G6 (discriminating)** the energy carry is load-bearing: the same continuation WITHOUT the
carried ledger (energies re-zeroed) differs from the direct tail on a measured count of
(round, faction) economy rows AND only in `energy_before`/`energy_after` (clock, engine states,
gross/upkeep/net equal); **G7 (discriminating)** the clock carry is load-bearing: 5 turns
from the ORIGINAL save (year 2150, no reload) ends 2155 != the direct 2158, while the reloaded
image's year drives the continuation to 2158; **G8** a second write/reload edge at round 5
(play 2 -> write image2 from the re-parsed image -> reload -> play 3) equals direct history[5:8],
and image2 is byte-identical to `build_image(sv, year=third.year, cur=third.cur, tf=third.tf)`;
**G9** determinism: two in-process builds: identical digest, written-image sha AND image bytes,
canonical continuation JSON and final state.

*Parity oracle.* The direct 8-turn `sim.headless.simulate` run on the same pinned inputs is the
oracle for the round-tripped run (continuation history + final state). Rival legs that FAIL the
same fit: no energy carry (energies re-zeroed at reload), no clock write (year not modeled in the
image), continuation from the original image instead of the written one.

*Mutants (Tier-A gates).* `python3 -u scripts/b48_mutate.py` -> `RUN PASS <n> mutants, NO-OP <id>`
— one named killer per load-bearing gate (pin break, dropped year, dropped energy carry, rival
carry that makes G6 non-discriminating, truncated continuation, second-edge skipped, ...) plus a
NO-OP control; every V row in `NAMED.md ## B48` names its MU.

*DECLARED UNMODELED:* the per-faction energy ledger is carried across the reload as a side channel
(caller-supplied `energy0=` to `sim.headless.simulate`) because the .SAV faction-energy field is
not pinned by a trace (B6 ASSUMED); cur/tf round-trip only at the boundary state the headless
engine stops in (cur == human, tf == 0); only fields `sim.savewriter` already models are exercised
(year@84, cur@800, tf bit 1@60, counts, own player, dims, unit x/y); no mid-round save; no box
time, no /proc, no gdb.

**B50 — unit support + morale: the alpha `#SOCSUPPORT`/`#SOCMORALE`/`#MORALE` law, the unit id
map, and the mineral support charge applied in the per-round upkeep** (s346 lane B43, slice P10).
`sim/support.py`.
DEFINITION. Support is a MINERALS charge from the unit's HOME base, not an energy charge:
`#SOCSUPPORT` has 8 rows keyed by the faction's SUPPORT rating -4..3 - ratings -4/-3 read "Each
unit costs N to support" (2, then 1; no free units), ratings -2..2 read "Support N unit(s) free
per base" (1,1,2,3,4 free, cost 1 beyond), rating 3 reads "Support 4 units OR up to the base size
for free" (free = max(4, base pop)). Per base: charge = cost * max(0, garrison - free(policy,
pop)), where garrison is the count of units whose home base (unit+0x2e, M318) is that base.
`#SOCMORALE` has 9 rows keyed by the SE MORALE rating -4..4 mapping to level modifiers (-3,-2,-1,
-1,0,+1,+1,+2,+3; ratings 2/3 also carry +2/+3 on defense), and `#MORALE` lists the 7 level names
(Very Green .. Elite): unit morale level = clamp(base level + modifier, 0, 6). `#UNITS` has 14 unit
rows (row 0 is the count); the runtime unit TYPE id is the 0-based row index: recorded live
`base+0x50 = 2` is unit type 2 "Scout Patrol" (`evidence/m52b_watch.log:388`, id-to-name in
named-archive-m32-m84e.md:312). `#RULES`' 59 rows contain exactly one row naming "support" - row
10 "Minimum base size to support specialists" - so the per-unit support law is NOT in `#RULES`.
The per-round upkeep pair is: energy stays B4's facility upkeep, minerals debit the base's
support charge (no energy component).
RUNNABLE ACCEPT: `python3 -u -m sim.support` prints
`PASS B50: 7/7 gates  digest <hex>` and writes `evidence/b50_support.txt`.
PARITY ORACLE: recorded idle-round evidence `evidence/m44d_idle.json` (12 rounds; our faction 3
owns 0 bases, nmine 2..5, energy flat 15), `evidence/m45c_idle.json` (6 rounds 2315..2320, 1 base;
end state 2320 = 1 base/1 unit/energy 19), `evidence/m45f_idle.json` (10 rounds 2320..2329, 1
base pop 4, nmine 1->6, energy flat 19 over all 9 transitions while the support charge grows
above zero), `evidence/m46e_econ.json` (post-founding: 1 base pop 4, nmine 6, energy 19 on both
rounds); unit-name map from `evidence/m52b_watch.log:388` (q50=2 -> Scout Patrol).
DECLARED UNMODELED: the Operations Director disband path when a base's minerals cannot pay the
support charge (recorded qualitatively m56/m78: "The minerals output of ... is not sufficient to
support ... The unit has been disbanded", d0<0 -> one unit per round; no recorded per-round
popup/cadence hook is pinned, so no disband is simulated); GARRISON IDENTITY - the idle-round
parity uses the recorded faction unit count `nmine` (scripts/m44_idle.py docstring: "our unit
count") as the garrison, assuming every unit is homed at the faction's single recorded base (no
per-unit home-base field is decoded from the .SAV for these traces) and the support charge is a
model output (no recorded mineral delta isolates it; the only recorded bytes in the parity are
the unit counts and the flat energy); which SE setting each faction holds at a given round (the
model takes the rating as an argument - the recorded idle rounds are read at the zero/default
rating and the per-faction rating is not decoded from the save); unit morale promotions/bonus
sources beyond the SE modifier (default base level 1 = "Green" is INFERRED from the recorded HUD
text in named-archive-m32-m84e.md:252/254); the defense bonus arithmetic beyond storing the
table's two numbers; government/faction-trait modifiers to support or morale; live energy-ledger
integration of the charge. No box, no /proc, no gdb.
GATES (7): G0 input identity + digest-twice; G1 `#SOCSUPPORT` 8-row law + the `#RULES` negative;
G2 `#SOCMORALE`/`#MORALE` law; G3 `#UNITS` id map vs recorded q50=2; G4 support-charge and
morale-level sweep incl. the rating-3 base-size rule; G5 recorded-idle-round parity (energy
unchanged while support charge > 0 minerals); G6 per-round upkeep composition + m46e recorded
state. Mutants: `scripts/b50_mutate.py` (one killer per gate + NO-OP).

**B49 — POPULATION GROWTH: the nutrient box, the threshold, the pop caps and the base-record +7 countdown**
(`sim/growth.py` = the laws and their gates; s346 lane b42 authors this rung, P9). A base grows when its
nutrient box (`base+0x3c`, int32) reaches `T = factor * (pop + 1)`, where `factor` is FUN_004e40a0's
rate (`shard_012.c:13798-13893`, `evidence/m52a_fn4e40a0_disasm.txt`): human rate 10 rescaled by the
difficulty scalars (`0x92a290`/`0x92ada8`: 1 -> *9/10, 0 -> *8/10), AI rate from the difficulty table
`0x68cbb8[0x985aec]` (UNMODELED, modeled 9 = the recorded AI growth threshold), then
`score = clamp(SE_GROWTH + 2*(base+0x30 byte0 & 4) + 2*(arg2 && facility), -2, 5)`,
`factor = (rate * (10 - score) + 9)//10`. Per round FUN_004ee410 (`evidence/b49_disasm.txt`,
`evidence/m52a_fn4ee410_disasm.txt`): box < 0 starves (pop--, box := cc); box < T accrues
`box += cc` (`base+0xcc` nutrient income, store 0x4ee8c7); box >= T and pop allowed grows (box := 0,
pop++, recompute, then accrual -> box = cc_new, store 0x4ee869/0x4ee87a); box >= T at the cap stores
`trunc(T/2) + cc` (0x4ee82f, the POPULATIONLIMIT branch); the pop caps are alpha RULES rows 12/13
(7 w/o Hab Complex, 14 w/o Hab Dome) with facility item ids 24 (0x18) and 25 (0x19) raising them
(`allowed(pop, fac) = (pop<7 or 24 in fac) and (pop<14 or 25 in fac)`). The base-record byte `+7`
is NOT the growth box: it is the capture/assimilation countdown - set to 0x32 (50) on capture when
the old owner (`+5`) differs from the new owner (`+4`) (0x4f3a72-0x4f3a8e), ticked once per round
in 0x4f5a70's tail (0x4f5f1b-0x4f5f59): `if g7: g7 -= 1; if owner==prev and g7: g7 -= 1;
if g7 == 0: prev = owner`; `+8` ticks -1.
RUNNABLE ACCEPT: `python3 -u -m sim.growth` prints `PASS B49: 7/7 gates  digest <hex>` and writes
`evidence/b49_growth.txt`.
PARITY ORACLE: (a) the recorded live log `evidence/m52a_watch.log:329` (box store 0x4ee82f:
`old=500 new=40 pop=7 scale=10 ada8=2 fac17=0 f30b=0`) and the accrual series `m52a_watch.log:337,608`
+ `m51f_watch.log:238,509,777` (40 -> 37 -> 34 -> 31 at cc = -3); (b) the recorded saves
`programs/saves/auto/Alpha Centauri Autosave 5..1.SAV` (years 2208..2212, 29 bases, mtime order
5 -> 4 -> 3(+10) -> 2 -> 1): 116 same-owner base transitions, 6 growths predicted by box >= 9*(pop+1)
with box_new == cc_new (House of Martyrs 36/36, Fallow Time 47/45, Valley of the Faithful 27/27,
The Lord's Truth 18/18, Terrible Swift Sword 28/27, The Lord's Gift 36/36), 0 false/missed; the
countdown series (U.N. Court of Justice 16..12, Morgan Processing 39..35, Virgin Soil 3,2,1,0) and
the 10-year `m54b_clean.SAV` -> `m112auto1.SAV` deltas (Gaia's Landing 11->1, U.N. HQ 48->38);
(c) the alpha numbers `data/alpha.json` RULES rows 1/5/12/13 = 2/10/7/14, SOCGROWTH 10 rows, DIFF
6 difficulty names; (d) the disasm constants in `evidence/b49_disasm.txt` (0x32 capture, tick bytes,
threshold/store/accrual). G0 alpha numbers; G1 factor/threshold (live 40 at pop 7 factor 10, score clamp, shape, difficulty 1->9/0->8); G2 accrual box += cc (live series 40->37->34->31 + recorded 92/104 non-growth pairs);
G3 growth event on the recorded chain (6/6 predicted growths, box reset == cc_new, 0 false);
G4 countdown tick on the recorded saves (chains; all recorded positive g7 are prev!=owner, the
prev==owner double-decrement branch is asserted from the disasm in G5);
G5 capture setter + tick CONTROL FLOW parsed from the contiguous disasm excerpt (0x32; je/jne
targets 4f5f20/34/3b/4c; double-decrement when prev==owner);
G6 caps (pop 7 base People's Endeavor [fac 6] refused; 24/25 facility gates; no base above 7
without Hab Complex in any recorded save) + the recorded pop-7 cap store: step(7,500,-3,10,[]) ->
box 37 == recorded 40 -> 37; G3 prints the six growth rows and scopes 0 false/missed to the 114
modeled pairs (2 declared UNMODELED). Each gate G0-G6 has ONE named killer mutant in
`scripts/b49_mutate.py` plus a NO-OP control; digests twice.
DECLARED UNMODELED: the AI rate table `0x68cbb8[0x985aec]` (modeled as 9 for every AI faction, the
value the recorded AI growths fit; human rate 10 is live-recorded); the pop-boom leg (0x4ee5d9:
`DAT_008f0c48 >= 6 && cc >= 0x92a27c` -> pop++ with clamp; the one recorded double-growth
Morgan Industries 4->6 at 2208->2209 matches it, left out of G3); the `[0x927a80 + owner*0x59c]`
and `2*(owner(base[0x985b9c])==owner)` terms in the cap check (modeled 0); the starvation branch's
0x59a3e0 gate (modeled: pop-- unless pop<=1 -> destroy) - recorded Fallow Time box -1 at 2212 is
the live witness of the negative box; CHANGECONQUEST's 0x14 (20) countdown set (0x41dd84);
who recomputes `base+0xcc` from the tile yields (a P7 terrain slice); the 2209->2210 autosave
box residues (8 bases' box fell while their mineral storage changed - an unexplained same-round
residue, reported not gated). No box time, no /proc, no gdb, no game-binary load.
**B47 — terrain yields + terraforming: per-tile nutrient/mineral/energy yields from alpha `#RESOURCEINFO` and the terraforming ladder (slice P7, s346)**
DEFINITION: `sim/terrain.py` models (a) the alpha tables — `#TERRAIN` 20 rows (work base `fields[4]`,
tech pair, names) and `#RESOURCEINFO` 9 rows (nutrient/mineral/energy/psi; `*` ignored) — plus the
20×32-byte runtime terrain table template at `.data` VA 0x6938e0 (dword +0x10 maskSET, +0x14 maskCLR,
+0x18 work; fields 0-3 and 7 filled from alpha at load, `shard_014.c:21588`); (b) the terraform
accumulator law `FUN_004cce50` (`shard_012.c:690-857`): threshold = **2 × work**, work = alpha field 5
adjusted per mode — case 3 (solar) `+ class5*w/2`, cases 5/6 (road/mag tube) base swapped to mode 6's
when the tile has road bit 0x4, `+1` mask 0x80, `+2` fungus land 0x20, `+2` forest 0x200000 else
`+ class5`, case 10 `/2` unit ability 0x2000, AI difficulty >3 `-1`; per-turn work 2 (4 with unit
ability bit 0); COMPLETE clears table CLR bits, sets SET bits, modes 0x10/0x11 change elevation by ±1;
(c) the per-tile yield law of `FUN_004e6960` (nutrient) / `FUN_004e6d40` (mineral) / `FUN_004e7070`
(energy) (`shard_012.c:15298-15835`) for a wild tile (no base owner): base terrain + RESOURCEINFO
increments (ocean, base, bonus `+2` per special resource type 1/2/3, forest, improved land, improved
sea, monolith, borehole) with the >2 clamp that diverts overflow to psi unless the resource cap tech
is present.
RUNNABLE ACCEPT: `python3 -u -m sim.terrain` prints `PASS B47: <n>/<n> gates  digest <hex>` and writes
`evidence/b47_terrain.txt`; `scripts/b47_table_extract.py` writes the static table oracle
`evidence/b47_table.txt`; `python3 -u scripts/b47_mutate.py` reddens each gate with its named mutant
(+ NO-OP), `evidence/b47_mutate.txt`.
PARITY ORACLE: `data/alpha.json` `#TERRAIN`/`#RESOURCEINFO` (table ends); `.data` template extracted
from `programs/terran.exe` (`evidence/b47_table.txt`); the recorded M37-M41 ladder:
`evidence/m37c2_exec41.json:559,693,817,937,3712-3715` (raise 24/24, elev 4→5),
`evidence/m38run2_exec41.json:645,1551-1554` (raise 24/24, elev 5→6),
`evidence/m39a_gdb.log:69,74,79,485,486` + `evidence/m39a_issue.json:40,116` (road: STORE 0x9, 2/4→
complete, mask 0x108002→0x108006, elev 6), `evidence/m40a_gdb.log:69,70` (road remap 5→6),
`evidence/m41a_gdb.log:69,70,74,79,488` + `evidence/m41a_issue.json:37,113` (STORE 0xa, 2/8→4/8),
`evidence/m41b_gdb.log:447,555,556` + `evidence/m41b_exec41.json:80` (mag tube 6/8, 8/8 complete,
mask 0x108006→0x10800e, elev 6 unchanged); the recorded CHECK-line threshold census across
`evidence/m37*_gdb.log`/`m37c2_exec41.json`/`m38run2_*`/`m39a_gdb.log`/`m41a/b_gdb.log`;
`evidence/m38a_gdb.log:75` (STORE 0x14, mode 16) and `evidence/m37b_gdb.log:391-392` (ORDEREXEC
order 0xe → TERRAFEXEC mode 10). Tile snapshots record elev/mask only; for the road/mag tile (45,7)
class5=1 is inferred uniquely from the two recorded thresholds 4 (mask 0x108002) and 8 (0x108006).
GATES (Tier A; each assertion class has named mutants in `scripts/b47_mutate.py`, NO-OP MU10 no-op
wrapper + MU11 fresh-process digest/restore control):
**G0** alpha tables: 20 TERRAIN rows, work vector == pinned, 9 RESOURCEINFO rows with numeric rows ==
pinned; **G1** static template parity: parses `evidence/b47_table.txt` (20 rows; canonical row digest
== its `rows=20 digest=` line), 20/20 (SET,CLR) equal, named bits forest 0x200000 / road 0x4 /
magtube 0x8 / borehole 0x1000000 / monolith 0x2000 pinned independently, and the recorded byte
structure `SET&CLR` self-overlap rows [2,3,4,12,13,14] clear-then-set **[RETRACTION: the earlier
"CLR disjoint" claim is false for these six rows and is withdrawn]**; **G2** remaps + order byte
(mode+4): 5→6 on road bit (M40), 0→1 on farm bit with Soil Enricher tech, 0→10 on fungus bit +
elev>=4, reads the recorded STORE/ORDER bytes from `m39a:74` (0x9), `m41a:74` (0xa), `m38a:75`
(0x14), `m37b:391` (0xe) and requires the formula to equal them; **G3** threshold arithmetic: plain
threshold == 2×work for all 20 modes, solar class5 0/1/2 → 8/12/16, road elev6 class5=1 → 4, mag tube
on roaded elev6 → 8, road through forest → 6; **G4** recorded ladder: exactly 17 CHECK (mode,
threshold) pairs pinned by set digest e01537ba6924ba27 and per-file counts across all ten evidence
files, all in the declared sample (elevs 3/5/6, class5 0/1/2, 9 masks, unit-ability), 10 cited
landmark CHECK/COMPLETE lines read from the files, four landmarks (raise 24 at (45,7), road 4,
mag tube 8) equal the model; **G5** execution replay parses TERRAFEXEC→CHECK→NOTYET/COMPLETE chains
from `m37c2`/`m38run2`/`m39a`/`m41a`/`m41b` and drives `step()` over the recorded accum_old/
accum_new/threshold sequence: raise 5→6 (10 events, 4→24), raise 4→5 (m37c2), road 2/C
0x108002→0x108006, mag tube 2,4,6,C 0x108006→0x10800e, final elev/mask equal the recorded tile
snapshots / `tile_mask`; **G6** RESOURCEINFO rows: ocean (1,0,0), base (2,1,1), forest (1,2,1),
monolith (2,2,2), borehole (0,6,6) tuples, borehole without cap tech: mineral returns early 6,
energy clamps 2 with +4 psi overflow; **G7** increments: bonus special resource k adds 2 to
resource k only (full 3×3 delta matrix over ocean/land/forest, off-diagonal must be 0; wording
narrowed from "bonus (2,2,2)"), farm +1 nutrient (class5<2), improved sea (+2,+1,+3), mineral +1
with Adv. Eco Eng footnote, recycling facility bits 3/0x1a add (+1,+1,+1); **G8** determinism:
all model outputs recomputed twice give the same digest.

DECLARED UNMODELED: fungus-tile faction yields (faction-record fields `0x94d698/0x94d744/0x94d748`
branch), base facility/faction-record yield modifiers beyond the recycling bits, the 8-neighbour
echelon-mirror count for solar (`0x6784a0/0x6784c4` — model takes it as `mirrors=0`), the exact
alpha→global identity of the three resource-cap techs (`DAT_0092a2c4/c8/cc` — modelled as one boolean
cap tech) and of `DAT_0092a2a0`/`DAT_0092a29c` (set 0 / 2), the random class5 bump on raise
(`0x5823c0` rand) and re-erosion neighbour updates, per-chain work multipliers (x2/x3/2 via globals
`0x985b5c/0x985b44`), AI work +3, issue-time cost `FUN_004cc7b0`, per-mode completion side-effects
(Condenser/Borehole/Aquifer/Level-mask-only), order-pump timing. No box, no /proc, no gdb.

**B45 (s346, slice P5) — `sim.play`: golden-trace parity and the SLICE SCORE (`sim/play.py`).**

*Definition.* One command plays N turns fully headless and writes the canonical state trace
`smac-sim-state/2`; a comparator scores it field-by-field against the original's recorded golden
run. Modes: `--new` starts from the repo's new-game state — the B41 composition (`sim.newgame`:
recorded start inputs -> pod ledger -> savewriter image -> sim.save re-parse) — then plays N turns
with the B44 AI loop (human slot idle); `--sav <file>` starts from the .SAV and plays N turns with
the same loop. `--seed S` is the RUN seed recorded in the trace header (the recorded m289 run's
seed is 137844099); G2 gates header seed == requested == golden seed, G7 gates that seed+1 leaves
every observable identical; DECLARED: no modeled observable depends on it (no RNG is modeled).
*Golden trace:* `evidence/trace_m289_20261110_071759.jsonl` — the original's recorded 30-turn run
from the 2150 / 18-base start (`load: null`, `--no-orders`, seed 137844099), plus
`evidence/m289_gdb_raw.log` for the founding event stream. The recording carries per turn:
`state_after` year, `n_bases` (total), `bases_ours`, `units_ours` (human slot 3).
*SLICE SCORE* = the number of leading turns T (1-based) for which every recorded observable
(year_after, n_bases, bases_ours, units_ours) equals the golden; the first divergent turn names the
field, both values, and the owning slice. The comparator is a pure function of two observable
lists (self-tested: golden vs itself -> 30; one perturbed turn k -> k).

*Accept (runnable).* `python3 -u -m sim.play --new --turns 50 --seed 137844099` prints the
`SLICE SCORE=` line and `PASS B45: <n>/<n> gates  digest <hex16>` (two in-process builds identical)
and writes `evidence/b45_play.txt` with gates G0-G8. Gates: **G0** pins (golden trace, gdb log,
save, map, rules sha256[:16]) and the golden parse (30 rows, seed 137844099, years 2150->2180,
nb start 18 / end 23, gdb 7 FOUND + 2 DESTROY, cnt [18,19,20,20,21,22,23]); **G1** golden structure
(year_after == year_before+1, Pinned nb_after series, bases_ours 1 every turn, units_ours series
6->3->5); **G2** the `--new` run: B41 image re-parsed (year 2150, n_bases 23 == census POST 23, 7
factions), 50 turns 2150->2200, schema `smac-sim-state/2`, per-turn per-faction observables
(energy, bases, units, techs, tech, queues), human actions 0, trace header seed == requested
== the golden seed 137844099; **G3** `--new` SLICE SCORE == 0
(pinned): turn 1 diverges on n_bases (23 vs 18 — B41 applies the recorded founder ledger up front,
the recorded run spreads it over 30 turns) while year matches; **G4** `--sav` SLICE SCORE == 3
(pinned): turns 1-3 match on all four fields, turn 4 diverges n_bases 20 vs 18 (B44's AI loop founds
at turn 3 (0-indexed) vs the recorded first founding after turn 6); **G5** comparator
discriminating: golden self 30; nb@10 -> 10, year@5 -> 5, bases_ours@20 -> 20, units_ours@17 ->
17; a perturbation whose field is dropped -> 30; a dropped first snapshot -> 0 with field `turn`
(alignment is checked by the snapshot's own turn stamp, never a silent re-alignment); **G6**
event-log consistency + the recorded founding stream: per-turn event lists well formed; founds ==
base delta, completes - founds == unit delta, discovers == techs; recorded m289 founding stream
(tuples (faction,x,y,count_before)) matched prefix 0 of 7 recorded ops against 6 sim founds —
first recorded (6,20,48,18) vs sim (6,24,56,18) — the event log diverges, owned by the AI choice
policy; **G7** rivals fail: idle-only rival (`sim.headless`, no AI) scores 6 > the AI loop's 3;
fields minus n_bases -> 17; year+bases_ours only -> 30 (inflated, non-discriminating); a run at
seed+1 leaves every observable identical and only moves the trace header seed; **G8** determinism:
two builds identical trace digest and image sha.

*Parity oracle.* The m289 recording read AT RUN TIME (never hardcoded): the Pinned series in G1 is
the literal series of that file, and every score in G3/G4 is computed by `sim.play.score` from the
file's rows.

*Mutants (Tier-A gates).* `python3 -u scripts/b45_mutate.py` -> `RUN PASS 13 mutants, NO-OP MU11`
— one named killer per gate (pin break MU1, golden series break MU2, schema break MU3, newgame
path skipped MU4, score pin MU5, comparator always-equal MU6, events dropped MU7, idle rival pin
MU8, digest carries object id MU9, B41 digest pin MU10, header seed constant MU12, turn-alignment
check dropped MU13) plus a NO-OP control; every V row in `NAMED.md ## B45` names its MU.

*DECLARED UNMODELED:* the recording carries no per-turn per-faction energy / techs / queue fields —
those trace observables are written but not scored (only the four recorded fields score); the
founding event log's turn timing is not in the gdb log (logs have no turn stamps), so the event
comparison is a whole-run stream, not per turn; the seed has no modeled effect; `--new` has no
recorded original run from the B41 post-founding state (the score 0 is the measured distance);
new-game procedural planet / 2100 start (B41 UNMODELED); pod movement/MP and the AI choice policy
(B44 UNMODELED). No box, no /proc, no gdb.

**B51 (s346, slice P11) — DIPLOMACY ACTION LAYER: one stateful faction-pair model wiring the decoded
relation laws** (`sim/diplo.py`; s346 lane b44 authors this rung, as B14-B50 did). B36 modelled word
A's status transitions, B37 the 50-tick treaty lease, B39 the second word B and its four API entry
points, B40 the expel host that writes both words. P11 puts them in ONE `Diplomacy` object per
faction pair — `A` (0x94d448), `B` (0x94d468, +0x20), `cell` (0x94d4c8) — and executes the action
layer over it: status/action masks through B36's writer on A, B-word writes through 0x551c40
(symmetric) and 0x551d70 (one-direction OR/AND by mode), treaty lease arm through 0x551cf0 (0x40
arms 50; B37 tick decrements and clears 0x40 at 0), the B39 peace host guard chain, and the B40
expel host over the shared words. No new law is invented: the model imports the four rungs'
constants and delegates each verb to its decoded law; the accept is a PARITY ORACLE against the
recorded vectors in `evidence/b36_relations.txt`, `b37_treaty.txt`, `b39_relapi.txt`,
`b40_expelhost.txt`, read at run time.

`python3 -u -m sim.diplo` must print `PASS B51: <n>/<n> gates` and write
`evidence/b51_diplo.txt`; `python3 -u scripts/b51_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`.
Gates: **G0** wiring pins (offsets A/B/+0x20/lease, mask constants == the decoded modules' literals,
pair independence); **G1** the 16-event B36 transcript replayed through `Diplomacy.act` on A —
every post word, ladder and symmetry equal to the recorded lines; **G2** the B39 API + peace-host
vectors (551c40 symmetric 0x2000; 0x2020 clears 0x40 and does not set 0x20; 551cf0 arms A with 0x40
and cell 0x32; 551d70 set-then-clear; host pair/self/bit0-clear/skip truth table) equal to the
recorded lines; **G3** the B37 lifecycle replay (arm t0, rearm t30, treaty status t40, run 120)
matches the recorded trace and digest `a068538690fbe406`, expiry [79]; **G4** the 11 B40 expel
scenarios through `Diplomacy.expel` equal the recorded table (S1-S10 counts, unit positions,
A/B/cell words); **G5** integrated cross-law sequence on one stateful model (ladder actions + lease
arm/tick + peace host + expel + expiry; pair independence and ordering); **G6** anchors twice from a
fresh replay and the recorded evidence text carries every compared vector. Tier B glue over Tier A
laws: mutants only for the V rows in `NAMED.md ## B51`.

*DECLARED UNMODELED:* which live game event picks each action (the B36 UNMODELED caller census);
the semantic noun of word B's bits and 0x2000; whether upkeep runs once per turn per pair (B37:
modelled as one `tick()` = one pass); the expel host's helper oracles (B40: nearest-by-Manhattan
base, ring geometry) and which caller fires it; the policy ordering of multiple actions in a turn
(the model applies calls in the caller's order); save/UI integration and AI attitude use of B. No
box, no /proc, no gdb.

**B57 (s347, slice P16) — AI DIPLOMACY: the B51 pair state + B36-B40 laws wired into the AI turn
loop** (`sim/aidiplo.py`; DECLARED AI action-policy fixture). B51 built one stateful `Diplomacy`
pair model (A 0x94d448 / B 0x94d468 / cell 0x94d4c8) over the B36-B40 laws and left the caller policy
UNMODELED. P16 wires that model into the B44 50-turn AI loop: `sim.ai.simulate` gains an optional
`diplo_hook` called once per AI faction phase (default None — the B44/B45 runs and digests are
unchanged). The hook is a DECLARED deterministic policy fixture: the six base-holding AI factions
(save m54b_clean.SAV: [1,2,4,5,6,7]; human slot 3; faction 0 holds no base) are paired for a stable
50-tick treaty lease (pairs (1,2),(4,5),(6,7), armed at turn 0 by `arm_lease(0x40)`) and otherwise
act on a rotating partner from the other four factions on an 8-turn schedule: contact, truce,
treaty, pact, vendetta, expel, contact (turns r%8 = 0..6), no action at 7 — the expel is the B40
host over a declared EH fixture (guest unit on host land, guest base on the nearest path). After the
faction phases one B37 `tick()` runs per turn over every ordered pair.

*Accept (runnable).* `python3 -u -m sim.aidiplo` MUST print
`PASS B57: <n>/<n> gates  digest <hex16>` and write `evidence/b57_aidiplo.txt`;
`python3 -u scripts/b57_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`.
Gates: **G0** pins (B51 offsets/masks/LEASE 0x32, schedule literal, save year 2150 / human 3 / 6
base-holding actors, B44 base digest 4c5edb1a92011258); **G1** 50-turn run 2150->2200 with the
per-faction diplo action count table (human zero, every actor issues contact/truce/treaty/pact/
vendetta/expel/lease, exact schedule counts), the 350 hook calls in B3 successor order
[4,5,6,7,0,1,2], and the 270-row trace equal to the schedule+partner formula; **G2** law
consistency of the pair words at every snapshot AND on the final state (no A pair has PACT|AT_WAR
together, AT_WAR carries 0x80000108, PACT carries 0x1|0x2, status bits symmetric) with pinned max
pact 12 / war 24 pairs and final war 12 / pact 0; **G3** no self-pair writes (diagonal A/B/C zero
at 320 snapshots = trace+ticks including pre-tick, no action targets self, no expel host==guest);
**G4** lease tick holds (each armed cell 50 decrements by exactly 1 per tick, 0x40 present then
cleared on the tick it reaches 0, 6 expiries at turn 49; 3200 pair checks = 50x64, no non-lease
cell nonzero); **G5** B44 parity (the base loop with the hook has the same observable digest as
without it, pinned 4c5edb1a92011258, AND the 50 per-turn snapshots are identical; the hook left
the base world state unchanged on all 400 calls, world_mutations 0); **G6** determinism + anchor
digest twice (e309f628c0c0e92a); **G7** rivals' exact numbers pinned and failing the invariants (a
self-targeting policy diag 2148532504 / self_targets 300, a tick-skipping policy 0 ticks /
0 expiries, a silent policy 0 actions); 12 mutants (MU1-MU12) + NO-OP MU10.

*Parity oracle.* The B44 golden observable digest (`sim.ai.run_digest` on the m54b_clean.SAV run)
read at run time plus the B51 recorded vectors cited in evidence; the save facts and schedule counts
are computed from the run, never hardcoded except as pins.

*DECLARED UNMODELED:* the live AI attitude / caller policy that picks a diplo action (B51 UNMODELED;
the fixture is declared), the semantic noun of B bits, which live event fires an expel (B40
UNMODELED), the B36 ladder body, and save/UI persistence of the A/B/cell words. No box, no /proc,
no gdb.
**B55 — UI pane-flow: headless event dispatch over Script.txt panes/geometry (slice P14, s347)**

DEFINITION: `sim/uiflow.py` turns the shipped dialog corpus (`script_parsed.json`, 1,357 panes) into
a headless event dispatcher. (a) GEOMETRY: each pane gets a rect on the 800x600 dialog screen from its
`props` (`xs` width; x/y = -5 anchors center; explicit x/y used as-is for NEWBASE), widgets are stacked
by the declared layout rule (caption header 30, itemlist rows 20 each, listbox rows 20 each, pane
`button` bars 20 each, then the chrome OK/Cancel bars every dialog carries — `FUN_004b0a30` returns the
dialog result `local_3994`: 0 OK, 1 cancel, -1 Escape — item menus TOPMENU/MAPMENU/SCENARIOMENU/MULTIMENU
carry no OK/Cancel and dispatch on the item index directly). (b) EVENT DISPATCH: `UI.click(x, y)`
hit-tests the current pane's widget rects top-down (buttons, listbox rows, itemlist rows, header) and
returns a step (pane_before, widget, row, pane_after, outcome); `UI.key("Enter"|"Escape")` drives the
chrome bars; a click in the header or outside all rects is a NO-OP (pane unchanged). (c) ROUTES: the
new-game pane graph from the exe's screen funcs — `FUN_0057f740` (TOPMENU -> `FUN_0057e890` on START
GAME/QUICK START; SCENARIO -> `SCENARIOMENU`), `FUN_0057e890` (MAPMENU; items 0/1 -> `FUN_0057e420`
world-gen, items 2/3 -> map file load then `FUN_0057c550`, then `FUN_0057c550` for all), map selection
= `FUN_0057e420`/`FUN_0057d850` (WORLDSIZE literal at `57e489`; the rest of the WORLDLAND..WORLDLIFE
chain order is the Script.txt declaration order + B46's declared chain, NOT byte-derived), the setup
chain = `FUN_0057c550` (DIFFICULTY -> USERULES -> [RULES on result>=2, cancel returns to USERULES] ->
FACTION -> [CUSTOMNAMES/RELOADFAC loops] -> newgame `FUN_005b2970` at `0x57d2a5`), and the live landing
sequence PLANETFALL -> NEWBASE -> in-game HUD (UI_MAP.md:236-239 Wine recording: QUICK START ->
PLANETFALL intro -> base-name pane -> live HUD). WORLDSIZE items = alpha `#WORLDSIZE` rows 1..5
(`Tiny/Small/Standard/Large/Huge planet`, fixed after the `5` count row); DIFFICULTY items = alpha
`#DIFF` rows 0..5 (`Citizen..Transcend`, matches 57c550's 6-iteration loop); FACTION listbox rows =
alpha `#FACTIONS` 7 rows; RULES items = the 18 Script itemlist rows.

RUNNABLE ACCEPT: `python3 -u -m sim.uiflow` prints `PASS B55: <n>/<n> gates  digest <hex>`, writes
`evidence/b55_uiflow.png` (1280x768 deterministic flow diagram + dispatched trace) and
`evidence/b55_uiflow.txt` (gate PASS/FAIL lines, rows, digest). `python3 -u scripts/b55_mutate.py`
reddens each discriminating gate with its named mutant + NO-OP control.

PARITY ORACLE: `script_parsed.json` (the pane corpus and itemlist/button/listbox widgets);
`data/alpha.json` `#WORLDSIZE`/`#DIFF`/`#FACTIONS` rows; `ghidra_out/shard_014.c` static literals and
call order in FUN_0057f740 / FUN_0057e890 / FUN_0057e420 / FUN_0057c550 (line-number order inside each
function); `UI_MAP.md` live recording lines 236-239.

GATES (Tier B; discriminating negatives carry named mutants in `scripts/b55_mutate.py`):
**G0** corpus + geometry: 1,357 panes; all 19 reachable panes and every route target exist in the
corpus; every reachable pane has a positive rect inside 800x600 and every clickable widget rect lies
inside its pane rect; **G1** hit-test geometry over ALL 19 reachable panes: every item row, listbox row
and button center hits its own widget, the header/caption band and a point 1px outside the pane hit
nothing, ROW_H==20/HDR==30/PAD==8 pinned, widget rects pairwise disjoint, TOPMENU's 7 row centers
pinned; **G2** exe/alpha parity: in `ghidra_out/shard_014.c` FUN_0057c550 contains the literals
DIFFICULTY, USERULES, RULES, FACTION, RELOADFAC, CUSTOMNAMES in strictly ascending line order and a
real call statement `FUN_005b2970();` (non-comment) after FACTION; FUN_0057f740 contains
TOPMENU+MULTIMENU+SCENARIOMENU; FUN_0057e890 contains MAPMENU; FUN_0057e420 contains WORLDSIZE; the
model's route EDGES equal those facts (DIFFICULTY items->USERULES, USERULES item2->RULES, USERULES
items 0/1->FACTION, RULES ok->FACTION, FACTION buttons Custom Name->CUSTOMNAMES / Load->RELOADFAC,
independent of the literal list — no tautology); WORLDSIZE items == alpha 5 names, DIFFICULTY items ==
alpha 6 names, FACTION rows == alpha 7 names; **G3** route coverage + coordinate dispatch sweep: every
reachable pane has a route; every item/listbox/button/ok/cancel target is a reachable pane or terminal
(or the `toggle`/`select` state tokens); listbox row routes are parsed AND used (`select`); the 19-pane
reachable set equals the pinned set; every TOPMENU/MAPMENU item is routed; all 114 clickable widget
rects across the 19 panes are dispatched by coordinates from that pane's rect and must land on the
declared target; rivals FAIL: SCENARIO->MAPMENU, START GAME->direct in-game, MAPMENU THE MAP OF
PLANET->WORLDSIZE; **G4** the
main walk by coordinates only (every step must hit a widget; visited list pinned): TOPMENU START GAME ->
MAPMENU MAKE RANDOM MAP -> WORLDSIZE -> WORLDLAND -> WORLDTIDES -> WORLDORBIT -> WORLDCLOUDS ->
WORLDLIFE -> DIFFICULTY -> USERULES -> FACTION -> PLANETFALL -> NEWBASE -> in-game HUD (terminal);
**G5** branches + negatives: USERULES Customize Rules -> RULES -> Standard Rules button -> USERULES,
RULES item click toggles and stays, Escape from RULES -> USERULES, USERULES Current Rules -> FACTION,
FACTION listbox pick + Custom Name -> CUSTOMNAMES -> Restore Defaults stays -> Escape -> FACTION, Help
-> terminal HELP, Load -> RELOADFAC -> Escape -> FACTION; MAPMENU THE MAP OF PLANET -> DIFFICULTY (no
worldgen), LOAD MAP FILE -> terminal; QUICK START -> PLANETFALL (bypass, live recording); SCENARIO ->
SCENARIOMENU, MULTIPLAYER -> MULTIMENU, LOAD GAME -> LOADGAME -> Enter terminal / Escape TOPMENU,
VIEW CREDITS / EXIT GAME terminals; caption-area click on WORLDSIZE is a NO-OP; **G6** render +
determinism: `evidence/b55_uiflow.png` read from disk is 1280x768 RGB >= 64 distinct colors, its disk
bytes are sha256-hashed and equal the pinned `PNG_SHA`, and the two fresh renders equal the on-disk
bytes; txt rows recomputed twice give the same digest.

DECLARED UNMODELED: widget coordinates inside a pane (Script.txt carries none — the stacking rule with
ROW_H 20 from the recorded menu row spacing UI_MAP.md:264-269 and HDR 30 is the model); chrome
OK/Cancel bars (dialog chrome, not in Script.txt widgets; result codes from FUN_004b0a30/`local_3994`);
world-gen chain order after WORLDSIZE (Script.txt declaration order; only the WORLDSIZE literal is in
FUN_0057e420, the customize dialogs 57d850 build their pane names dynamically); cancel targets from the
decompile's exception-teardown flow (model: Escape from setup returns MAPMENU, from RULES/CUSTOMNAMES
returns its parent, from TOPMENU exits); GENDER/NAME panes are NOT on this exe chain (no static
reference; B46's chain placement is withdrawn as UI flow); HELP pane absent from script_parsed (route
target is a terminal token); the LOADGAME confirm pane's file-dialog continuation (terminal);
multiplayer/scenario sub-flows (terminal tokens); dynamic dialog text substitution ($NAME etc.), sounds
(`#wave`), text rendering (PIL default font), procedural map/world generation, the in-game HUD chrome
(CPane code, not a Script pane — terminal INGAME_HUD). No box, no /proc, no gdb, no game-binary load.

**B54 (s347, slice P13) — UNIT ORDERS: the alpha `#ORDERS` set applied by the turn loop on top of B25 move + B43 order bytes** (`sim/orders.py`; s347 lane b42 authors this rung, as B14-B53 did). P13 puts the order layer between the player/AI keypress and the round walk: the alpha `#ORDERS` table (9 rows: No Orders, Sentry/Board Transport, Hold, Convoy, Move to, Move, Explore, Road to, Tube to) is the MENU display/hotkey table, not the unit-record enum (`ORDERS.md` §4) — every alpha row maps to its issuer law and order byte(s): rows 0-3 -> bytes 0/1/2/3; row 4 Move to ('G') -> 0x18 queued MOVE to own base (`FUN_004d6fb0`); row 5 Move ('>') -> 0x19 directional/waypoint; row 6 Explore ('/') -> byte 0 + flag `0x4000` (`FUN_004d9470`); row 7 Road to ('r') -> 0x1b road-to-base (`FUN_004d8920`, menu 'R'); row 8 Tube to ('t') -> 0x1c; plus the terraform family bytes `4..0x17 = #TERRAIN index + 4` (`FUN_004d44d0`; 'r' hotkey issues terraform Road mode 5 -> byte 9, remapped to Mag Tube mode 6 -> byte 0xa when a road exists). The turn loop applies each byte per round: hold/sentry/convoy stay put (hold 2 is the inert byte, `ORDERS.md` §10), Move/Explore walk with the B7/B25 MP economy (3 MP/step, 6 MP/round, parity-preserving table steps, x-wrap; order clears to 0 on arrival), terraform orders accumulate +2 work/round through the B47 ladder (`sim.terrain.step`), complete at the 2x-work threshold and clear the order. "sleep" is NOT an alpha row; the inert order is Hold (2).
RUNNABLE ACCEPT: `python3 -u -m sim.orders` prints `PASS B54: <n>/<n> gates  digest <hex>` and writes `evidence/b54_orders.txt`; `python3 -u scripts/b54_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, every gate reddened.
PARITY ORACLE: alpha `#ORDERS` 9 rows vs the mapping; recorded verified live order transitions in `evidence/trace_*.jsonl` (sentry 'l' 0->1, hold 'h' 0->2, move-to-base 'g' 0->0x18); recorded terraform order bytes (`sim.terrain._recorded_order_bytes()`: m39a 0x9, m41a 0xa, m38a 0x14, m37b 0xe); the recorded m37-m41 ladder chains replayed through the order executor (raise m37c2/m38run2, road m39a, magtube m41a+m41b) with their recorded final tile states; order bytes read from the four tracked saves' unit records +17.
Gates: **G0** alpha `#ORDERS` menu table (9 names/hotkeys) + every row mapped to the model order byte (rows 0-3 bytes 0-3; 4->0x18, 5->0x19, 6->byte0|0x4000, 7->0x1b, 8->0x1c; row index != byte for rows 4..8) — the issuer FUN names in the mapping sentence are ORDERS.md documentation, only the three byte transitions in G1 are live-verified; **G1** recorded verified transitions (counts/key/before/after) equal the model issue(); **G2** terraform bytes mode+4 (20 modes + issue() 20/20 + recorded + save census 269 bytes/269 units over 4 saves; 0x58=0x18|0x40 declared); **G3** m37-m41 ladder parity through the order executor with explicit event counts/ranges (m38 10 events 4..24, m37 5 events 14..24, road 2, magtube 4); **G4** turn loop: hold/sentry/idle stay, move-to-base budget 2 steps/round arrives and clears, parity mismatch never arrives, wrap x 0->78 + seam route 76->4 round 2, explore reaches and clears flag, new issue clears the explore flag, terraform road completes at 4 work in 2 rounds; **G5** raw recorded ladder-event+tile digest `75c70f4ec74e58a7` pinned as a literal and read twice, plus gate rows digest on a second fresh replay.
DECLARED UNMODELED: sentry patrol path (`ORDERS.md` §10 patrols on its own), convoy/requisition execution, road-to/tube-to execution beyond issue, explore target-choice policy, 0x40 bit composed into the order byte (observed 0x58 on a move-ordered native-life unit in the saves; equals 0x18|0x40), `+28` hold sub-mode, flags reset on issue (model: an explicit order replaces the prior explore flag; no recorded transition isolates it), board/airload, AI order choice, event/UI integration. No box, no /proc, no gdb.

**B52 (s347, slice P3) — COMBAT RESOLUTION: the attack-resolution law from `docs/attack-resolution-law.md` as a deterministic fight model (`sim/combat.py`; s347 lane b43 authors this rung, as B41-B51/B54-B57 did).** P3 puts the fight law into the executable spec: alpha tables `#WEAPONS` (21, strength column 2, negative = Psi), `#DEFENSES` (10, column 2, negative = Psi), `#MORALE` (7 levels 0..6), `#REACTORS` (4 rows, runtime clamp 1..3), `#TRIAD` (Land/Sea/Air) and RULES rows 17..19 (psi ratios 3:2 / 1:1 / 1:1) + rows 21..41 (the 21 combat modifiers) drive the model. Attack strength A = 32*weapon*(effective morale+6); defense strength D = 32*armor*(effective morale+6), 8.8 fixed point (256 = 1.00; display 4.50 = 1152). Psi weapon/armor replaces the strength with the RULES ratio indexed by the defender's triad domain (psi armor uses the armored unit's own domain, `FUN_005ac440 param_1`), x8; special unit-type plan byte 0x0c (`#PLANS` row 12 Artifact) makes D = 1 and max HP = 1. Max HP = 10*clamp(reactor,1,3). Each combat modifier applies sequentially as x = ((100+rule)*x)//100 (penalties ((100-rule)*x)//100); the caller supplies the triggered `(row, penalty)` list because the trigger truth table is UNMODELED. Per round: rA = rand()%A (0 if A<=1), rD = rand()%D (0 if D<=1), attacker hits iff rA > rD else defender hits; normal hit deals 1 HP, psi hit (attacker weapon or defender armor signed strength < 0) deals the struck unit's reactor byte; loop until one side's remaining HP (maxHP - damage byte) <= 0; the loser is removed at 0 HP and the winner's damage persists. Morale has NO direct loss in the fight (`FUN_00502cd0` writes no 0x93329c); the winner is promoted by `FUN_005024a0`: raw morale byte < 6, effective morale < 6, (plan < 8 or armor strength > 1), automatic when effective <= 2 else 50% (rand&1 == 0), raw byte +1.
RUNNABLE ACCEPT: `python3 -u -m sim.combat` prints `PASS B52: <n>/<n> gates  digest <hex>` and writes `evidence/b52_combat.txt`; `python3 -u scripts/b52_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, every gate reddened by its named mutant.
PARITY ORACLE: `data/alpha.json` tables (WEAPONS 21, DEFENSES 10, MORALE 7, REACTORS 4, TRIAD 3, PLANS 13, RULES 59 rows 17..19/21..41); `ghidra_out/shard_012.c` FUN_004fe720/FUN_004fe930/FUN_004febe0/FUN_00502cd0/FUN_005024a0 and `shard_015.c` FUN_005ac310/FUN_005ac440 byte anchors; P3-ANS static law `evidence/p3_attack_law.txt` digest 440291e9f8cff72e; NO recorded live fight exists (`evidence/b43_blocked.txt:12-13`) — the arithmetic gates are the oracle, a Wine-recorded fight is the next parity oracle.
GATES (Tier A; named mutants `scripts/b52_mutate.py`, NO-OP control + digests twice): **G0** alpha tables + binary anchors (counts 21/10/7/4/3/13, MORALE names, PLANS row 12 Artifact, TRIAD Land/Sea/Air; shard lines: `return iVar3 * (param_1 + 6) * 4;`, `return iVar2 * param_2;`, `if (iVar5 <= iVar6) break;`, `<< 3` psi scales, `(100 + rule)*x/100` form); **G1** strength law: baseline equal units W1/A1/m2 = 256/256 (display 1.00), W4/A2/m3 = 1152/576 (4.50/2.25), m0 = 192, psi Mind Worms vs land = ratio row 17 col0 3 x8 = 24 -> A=768 at m2; Psi Defense land = row 17 col1 2 x8 = 16 -> D=512; sea/air ratio 1 -> 8; special plan 12 -> D=1, maxHP=1; reactor clamp raw 0..4 -> 1,1,2,3,3 -> maxHP 10/10/20/30/30; **G2** RULES rows 21..41: 21 names/rows, alpha values == expected list (sum 810), `mod(256,+25)=320`, `mod(256,50,penalty)=128`, sequential 256->320->480, truncation 1001->1251; **G3** hit law: binary `iVar5 <= iVar6 -> break`, exact discrete P(256,256)=32640/65536=0.498046875, P(384,256)=65408/98304=0.665364583, symmetry P(A,D)+P(D,A)+tie=1 over pairs, A<=1 -> 0, D<=1 -> (A-1)/A, monotonic in A and D; **G4** damage/HP/death + fight loop deterministic sequences: normal hit 1 HP (10 hits kill reactor-1), psi hit = target reactor (reactor-2 defender: 20 HP / 2 = 10 hits), reactor-4 psi hit deals 4 vs maxHP 30, special plan 12 dies in one hit, winner damage < maxHP, loser damage == maxHP, tie roll goes to the defender, round count/winner pinned under fixed RNG; **G5** morale: `FUN_00502cd0` has no 0x93329c store (only 0x93329d literal), promotion raw<6/eff<6/plan-or-armor gate, automatic eff<=2, >2 rand&1==0, +1 increment, cap at 6, plan>=8 armor strength 1 blocked, Synthmetal strength 2 allowed.
DECLARED UNMODELED: modifier trigger truth table (caller passes triggered rows); multi-defender stack loop (`0x9332a8/0x9332aa`); retreat (`COMBATRETREATED`), artillery/bombard and air-drop branches (`0x4cdc70`); AI odds-only return (`param_6 == 0`); `FUN_005ac310`'s `0x92ae85` domain weapon x3/2 bonus and 0x0b probe-vs-probe 0x10 special; effective-morale SE/faction modifiers (caller supplies effective morale); PRNG distribution/seed of `_rand()` (model assumes uniform `rand()%n` with an injected rng); caller's rescaled `rand()%(local_10+local_24)` extra promotion gate; COMBATWIN/LOSS/SURVIVE messages and unit cleanup; no live recorded fight oracle. No box, no /proc, no gdb, no game-binary load.
---

**B56 — faction SE settings in the turn loop (P15; s347 lane b44).** The `#SOCIO` 4x4x11 grid
(B38 parity, `sim/socio.py`) applied to a faction's SE state and consumed by the turn loop's
economy / growth / support terms. `sim/se.py` reads the save's per-faction SE block
(`BLOCK_A_OFF + f*0x20bc`: 4 choices +0x228, the 11 stored ratings +0x24c, the D-accrual +0x2d0),
checks the M100/M102 rebuild law `ratings == Socio.apply(choices) + D`, and feeds the 11
keyword totals into the existing settled term models: `sim.economy` (alpha `#SOCECONOMY`
text-derived per-base/HQ/square energy delta), `sim.growth.growth_factor(growth_se=...)` /
`threshold` (B49), and `sim.support` (`#SOCSUPPORT` charge + `#SOCMORALE` morale, B50). The
turn-loop hook `sim.se.apply_round` is used by `sim.headless.simulate(..., se=True, se_impl=...)`:
per round it debits the B50 support minerals from base storage (floor 0, home = unit on base tile
ASSUMED), steps the B49 growth box/pop and looks up morale, in declared order economy->support->
growth; the default `se=None` leaves the B6/B48 state document byte-identical.

*ACCEPT:* `python3 -u -m sim.se` prints `PASS B56: <n>/<n> gates  digest <hex>` and writes
`evidence/b56_se.txt` (digest twice, two runs identical).
`python3 -u scripts/b56_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>` (one named killer per
gate reading `sim/se.py`; NO-OP reddens nothing).
Gates: **G0** pins (alpha.json sha1 `955d147a67031da6`, `#SOCIO` keywords/categories, grid digest
`e0bb2deb53ecb96c`, save-file sha); **G1** B38 field-for-field parity — settings
`(1,2,1,3)` gives `(0,-4,1,0,4,4,2,0,2,-1,0)`, parsed from `evidence/b38_socio.txt:50`, and the
dict reference agrees; **G2** save parity — all 8 faction blocks in all 17 `.SAV`s (136/136):
`choices` (4 ints) -> `Socio.apply` + `D` == the stored 11 ratings, digest pinned; **G3**
economy term — `#SOCECONOMY` parsed from alpha text: B38 totals ECONOMY=0 -> delta 0, Wealth
`(0,0,3,0)` ECONOMY=+1 -> +1 per base, `-3` -> -2 per base, `-1` -> -1 at HQ, `+2` -> +1 per
square (rules-text semantics; squares declared); **G4** growth term — B38 totals GROWTH=+2
moves `growth_factor` 10 -> 8 and `threshold(pop=1)` 20 -> 16, and `growth.step` changes the
round's outcome; **G5** support+morale terms — B38 totals SUPPORT=+1 moves the B50 charge on a
4-garrison base 2 -> 1 minerals with rating 0 baseline; MORALE=+4 moves morale 1 -> 4;
**G6** turn-loop integration — `sim.headless.simulate(..., se=True, se_impl=...)` over m54b_clean
(2 turns) moves the economy net for factions whose stored ECONOMY rating is nonzero, moves 32
growth boxes, debits 10 bases for support, checks morale levels, leaves the default `se=None`
document's digest unchanged, and is deterministic twice; **G7** rivals each fail on printed
numbers (choices-only ignoring D, sign-only tokens, alphabetical columns, unclamped support,
economy term dropped).

*DECLARED UNMODELED:* the per-faction D-accrual writer (M103/M104: scenario data, read from the
save, never authored); era-category skip and clamp legs (M102: era globals -1 in the box);
leader-trait/faction-bonus modifiers beyond D; economy "+1 energy each square" needs a per-square
yield model (count passed as 0 in the turn loop, gated as a term-only number); support home =
unit on the base tile ASSUMED and base-storage floor 0 on the debit; round order
economy->support->growth declared; SOCIETY rating
clamps are table-bound clamps (rules-table min/max), not a measured instruction; the exact
in-game moment a player's settings are committed (M388: the SE dialog commit writes the live
grid); energy ledger side effects; UI/AI use of agenda signatures (B38/M379). No box, no /proc,
no gdb.

**B53 (s347, slice P12) — INTEGRATED TURN PIPELINE: terrain yields + growth + support/morale + research + AI in ONE 50-turn run (`sim/pipeline.py`).**

*Definition.* P12 wires the s346 slices into one headless game loop over the B41 new-game
state (`sim.newgame` on the m89 seed 137844099, 23 bases, 7 factions, year 2150) for 50 turns.
`sim.pipeline` reuses the B44 AI loop (`sim.ai.simulate` with optional round hooks) and adds,
per round, every base:
  * **terrain** (`sim.terrain.yields` on the base tile read from the save's own 64x64 grid with
    the base-square bit set and the base facility bitmap passed in): energy yield -> base +0xfc
    gross, mineral yield -> base +0xd0 production income, nutrient yield -> growth `cc`;
  * **growth** (`sim.growth.step` / `growth_factor` / `threshold`, human rate 10, AI rate 9,
    SE growth 0, pop box at base+0x3c, cc from the terrain nutrient yield): pop increments and
    box persist per base; a `grow` event is recorded;
  * **support/morale** (`sim.support.round_upkeep` with `#SOCSUPPORT` rating 0 and the unit home
    assignment declared below): the charge is recorded and its actual storage debit applied,
    `morale_for` gives each base's morale level (Green, base level 1);
  * **research** (B44 M99 accrual): discoveries emit `discover` events, named through
    `sim.research.load_rows()`;
  * **AI** (B44): expansion, build policy and the B3/B4 round walk/economy unchanged.
The accept prints per-turn observables (year, per-faction energy/pop/techs/bases/units, per-base
pop/box/morale/yields, events) and the B45 SLICE SCORE comparator result.

*Accept (runnable).* `python3 -u -m sim.pipeline --new --turns 50 --seed 137844099` prints
`PASS B53: <n>/<n> gates  digest <hex16>` and writes `evidence/b53_pipeline.txt` with gates G0-G7:
**G0** the recorded inputs pinned (alpha sha, map sha, B41 new-game digest/image sha), start
state year 2150 / 23 bases / 7 factions; **G1** 50 turns 2150 -> 2200, 50 per-turn snapshots with
8 factions carrying energy/pop/techs/bases/units and per-base pop/box/morale/yields; **G2**
terrain wiring: every base's gross/income/cc equals an independent `sim.terrain.yields`
recomputation on its save tile, exactly 5 recycling-bonus bases (3,2,2) vs (2,1,1) with the same
parameters and base=None; **G3** growth events: 86 events (human factor 10 on 2 events, AI 9,
box_after == cc), pop accounting final-start 91 == grow delta 86 + 5 founds; **G4** research
discoveries: exactly 6 `discover` events across 6 factions, each tech_index names a live tech
row, discover count equals techs added; **G5** support/morale: 350 rows, 794 charged base-rounds,
2,444 minerals charged, 61 actually debited from storage (floored at 0), every base reports the
Morale level 1 name `Green`; **G6** SLICE SCORE via `sim.play.score` against the m289 golden
observables is >= the B45 `--new` baseline (0) and the comparator is demonstrated live from the
loaded golden row; **G7** determinism: two in-process builds give identical trace digest and blob
(plus two shell runs in `evidence/b53_shell_twice.txt`).

*Parity oracle.* The B45 `--new` trace (`sim.play --new --turns 50 --seed 137844099`,
SLICE SCORE baseline 0) for the four golden observables (year, n_bases, bases_ours, units_ours),
plus the B44 action-accounting invariants (founds == bases delta, completes-founds == units
delta, discovers == techs) and the B47/B49/B50 records for the re-used yield/growth/support
laws (not re-derived here).

*Mutants (gates).* `python3 -u scripts/b53_mutate.py` -> `RUN PASS 10 mutants, NO-OP MU9`
(9 gate killers + NO-OP, every gate G0-G7 reddened: MU1 G0, MU2 G1, MU3 G2, MU4 G3+G5,
MU5 G4, MU6 G5, MU7 G6, MU8 G7, MU10 G3) — one named killer per gate in a copy of
`sim/pipeline.py` plus the NO-OP control; every V row in `NAMED.md ## B53` names its MU.

*DECLARED UNMODELED:* worked-ring tile assignment (only the base tile's own yield triple is
used; special resources = 0); terraforming state changes; base +0x3c/+0xcc recorded values are
replaced by the pipeline's carried box and the terrain nutrient cc for every base; unit home base
field (+0x2e) is not decoded by `sim.save`, so a unit's home is the base on its tile else the
faction's first base; per-faction SE ratings fixed at 0 (support/morale), difficulty scale 10,
base level 1 Green; the human faction takes zero actions and zero research (B44 contract) but
its bases still get terrain/growth/support; no RNG is modeled (seed is header-only as in B45);
starvation/base destruction path is implemented by `growth.step` but does not fire in 50 turns.
**B63 (s348-p0, slice P22) — CAMPAIGN BOARD: the turn-by-turn observable diff table for both modes (`sim/board.py`).**

*Definition.* P22 is the campaign scoreboard generator: `sim.board` runs the B45 play loop in BOTH
modes (`--new` = B41 composed new-game state + B44 AI loop, `--sav` = m54b_clean.SAV + B44 AI loop),
takes the per-turn observables through the B45 helpers (`sim.play.golden_obs`, `sim.play.trace_obs`),
and lays them next to the recorded golden rows for every turn x field (year, n_bases, bases_ours,
units_ours).  No new scoring law: the mode SLICE SCORE and the first divergence come straight from
`sim.play.score`, each per-field first divergence from `sim.play.score(..., fields=(field,))`, and the
owning-slice text from `sim.play.OWNER` plus the slice attribution table below.  The board prints:
per mode, the 30-row diff table (sim/golden per field, `*` on every mismatched cell), the first
divergence with its owner, a per-field summary (first divergent turn, sim, golden, slice, owner), and
the WORKLIST; it writes `evidence/b63_board.txt` and `evidence/b63_board.json` (`smac-board/1`) —
the JSON is the generator for the next round's worklist (one entry per (field, owning slice),
`first_turn` = min over modes, `by_mode` = the comparator's divergence dict, ranked ascending).

*Accept (runnable).* `python3 -u -m sim.board` prints
`PASS B63: <n>/<n> gates  digest <hex16>` and writes `evidence/b63_board.txt` + `evidence/b63_board.json`:
**G0** the B45 pins hold (6 inputs sha256[:16] via `sim.play.PINS`), golden 30 rows seed 137844099;
**G1** the `--new` board: 30 rows x 4 fields, every cell's ok flag equals `sim == golden`, 43
mismatched cells, score `sim.play.SCORE_NEW` (0), first divergence turn 1 n_bases sim 23 != golden
18, per-field: year 30/30, bases_ours 30/30, n_bases turn 1 (slice P17/B58), units_ours turn 18 sim
6 != golden 5 (slice P19/B60); **G2** the `--sav` board: 30 rows, 34 mismatched cells, score
`sim.play.SCORE_SAV` (3), turns 1-3 all cells ok, first divergence turn 4 n_bases sim 20 != golden 18
(slice P18/B59), units_ours turn 18; **G3** comparator identity: for both modes and all 4 fields the
board's summary equals `sim.play.score(..., fields=(f,))` exactly, and the board self-test
(`board_of` on golden-vs-golden -> 30/None/0; perturbing n_bases@10, year@5, units_ours@17 stops the
score at that turn and names that field); **G4** the worklist is the aggregated per-(field, slice)
table: 3 entries ranked [1,2,3] = [(n_bases, P17/B58, turn 1), (n_bases, P18/B59, turn 4),
(units_ours, P19/B60, turn 18)] with the comparator's by_mode divergence dicts, sorted ascending,
year/bases_ours absent; **G5** the JSON artifact: schema `smac-board/1`, both modes with pinned
scores + 30-turn tables, worklist, digest = sha256(canonical blob)[:16], round-trip parse == board;
**G6** determinism: two in-process builds of both modes give the identical blob and digest, the
printed txt table has 60 data rows, 2 MODE headers and 3 worklist lines.

*Mutants (Tier B, every V row names its MU).* `python3 -u scripts/b63_mutate.py` -> `RUN PASS
9 mutants, NO-OP MU10` (`evidence/b63_mutate.txt:11`): MU1 cell_ok forced True -> G1+G2+G5+G6; MU2
--new n_bases slice mis-attributed -> G1+G4+G5+G6 (worklist entries collide); MU3 worklist sorted
descending -> G4+G5+G6; MU4 matching fields kept at turn 30 -> G4+G5+G6; MU5 digest mixed with
id(board) -> G5+G6; MU6 schema smac-board/0 -> G5+G6; MU7 by_mode sim/golden swapped -> G4+G5+G6;
MU8 txt drops last two rows -> G6; MU9 sim.play.PINS[golden] zeroed -> G0+G5+G6; MU10 NO-OP -> none.
Review #454 hardening: G0 prints observed+expected pins and checks the trace headers show the runs
consumed map/rules/save + B41 digest 77d48caeb9fe3213; G3 pins the two literal divergence dicts; G4
pins the literal owner/title strings (OWNER_TEXT == sim.play.OWNER); G5/G6 pin DIGEST_PIN
`0f45f952cd24ddef` and G6 counts printed `*` cells per mode == mismatched_cells (43/34); each row's
cell dict must be exactly FIELDS.

*DECLARED UNMODELED:* the board is a reporter, not a scorer - it adds no observable, no model and no
law; it reuses the 30 golden rows (the sim runs 30 turns, not 50 - the golden recording is 30) and
the B45 pins; the owning-slice attribution is the declared table `SLICE_BY_MODE` / `OWNER_SLICE`
(P17/B58 for the --new turn-1 start-state gap, P18/B59 for the --sav founding gap, P19/B60 for
units_ours, B3 year, P19/B60 bases_ours) - it is a routing label, not a claim about the fix; the
worklist does not order work inside one slice and does not project turns after the first divergence;
no newgame/AI/combat/UI model is touched; no RNG, no box, no /proc, no gdb.

**B62 (s348, slice P21) — UI FULL NEW-GAME WALKTHROUGH: `sim.uiflow` extended to drive the complete scripted path (main menu -> new game -> faction/map setup -> game pane) with a render artifact per screen and a deterministic transcript (`sim/uiwalk.py`).**

*Definition.* P21 wraps the B55 headless UI model (`sim/uiflow.py`: `script_parsed.json`
panes, layout, hit-test, coordinate dispatch) in a scripted 17-step new-game walkthrough:
`TOPMENU -> MAPMENU -> WORLDSIZE -> WORLDLAND -> WORLDTIDES -> WORLDORBIT -> WORLDCLOUDS ->
WORLDLIFE -> DIFFICULTY -> USERULES -> RULES (toggle item 3 + Standard Rules button) ->
USERULES -> FACTION (select row 2) -> PLANETFALL -> NEWBASE -> INGAME_HUD` (15 distinct
screens).  Every step is dispatched by the mouse coordinate of the named widget's row
center (`UI.click(x, y)` through `hit_test`), never by direct route lookup.  The run records a
deterministic transcript line per step (step, pane, kind, ident, coord, widget label, target
pane, outcome) and renders one 1280x768 PNG per distinct screen using the declared pane
model (rects/items/listbox/buttons/ok/cancel) plus the INGAME_HUD game-pane mock carrying the
walk's faction and toggle state.

*Accept (runnable).* `python3 -u -m sim.uiwalk` prints
`PASS B62: <n>/<n> gates  digest <hex16>` and writes `evidence/b62_uiwalk.txt`,
`evidence/b62_uiwalk_transcript.txt`, and 15 PNG screens
`evidence/b62_uiwalk_00_TOPMENU.png` ... `evidence/b62_uiwalk_14_INGAME_HUD.png`, with gates G0-G6:
**G0** pinned inputs: corpus 1357 panes, the 15 screens exist (14 panes + INGAME_HUD
terminal, pane-split asserted), alpha row counts 5 world-size / >=6 DIFF (first 6 named) / 7
factions match the model, plan has 17 steps, screen list ordered/unique; **G1** scripted walk:
every step's coordinate click hits its named widget (`got == ident`, non-NOOP), hits == 17/17,
visited pane sequence equals the declared walk (15 distinct screens, 17 steps), misses 0,
final `INGAME_HUD`, selected faction 2, rule toggle 3 carried True; **G2** transcript: on-disk
transcript equals the in-process step log byte-for-byte (17 step lines + header/footer),
digest sha256 pinned, and replaying every recorded coordinate on a fresh UI reproduces its
recorded pane target 17/17 (tampered coord and tampered target each fail replay at step1 =
discriminating control); **G3** renders: 15 PNGs on disk, each 1280x768 with
>= 24 distinct colours, 15/15 unique sha256 (per-screen artifact), a FRESH
`render_screen` call per screen equals disk bytes, combined per-screen digest pinned;
**G4** negative controls (discriminating assertions): a truncated plan stops at NEWBASE (not
INGAME_HUD) and the walk check rejects it; a rival step (TOPMENU SCENARIO -> SCENARIOMENU ->
ST_TERM) is rejected as a different path; an outside-pane click is NOOP with state unchanged;
a row-center offset by one row pitch hits row 3, non-NOOP, state WORLDLAND and fails the
planned-step identity; **G5** game pane: the
INGAME_HUD PNG exists, sha pinned, distinct from the 14 pane screens, and the HUD state
lines carry the walked faction name (exact alpha `FACTIONS[2]` raw cell == model row) and
the toggled rule index; **G6** determinism: two full in-process runs (walk + renders +
transcript) produce identical transcript bytes, identical PNG bytes, identical content
digest `43a8953c4d341b91` x2 and identical digest.

*Parity oracle.* B55's recorded pane/route facts (`evidence/b55_uiflow.txt:13-47`:
`script_parsed.json` 1357 panes, 19 reachable panes, exe literals and alpha list order) and
B46's render/alpha checks (`evidence/b46_ui.txt:10-18`); the B62 walk reuses them, it
re-derives no route law.

*Mutants (gates).* `python3 -u scripts/b62_mutate.py` -> `RUN PASS <k> mutants, NO-OP MU<k+1>`
(one named killer per gate G0-G6 + NO-OP control, each reddening its declared gate set;
every V row in `NAMED.md ## B62` names its MU).

*DECLARED UNMODELED:* no real SMAC font/PCX chrome (declared monospace row layout from B55);
no animation, sound, mouse hover, keyboard focus or window manager; INGAME_HUD is a
terminal mock (not a `Script.txt` pane) carrying the walked faction + rule toggle only; the
walkthrough drives the canonical new-game path and does not model multiplayer/load/scenario/
custom-name branches (covered in B55 G5), server/network or persistence; faction selection
is the declared row index 2; `RULES` toggle state is kept in-session only.
**B58 (s348, slice P17) — GOLDEN START-STATE PARITY: `--new` begins at the m289 recorded turn-0 state (`sim/startparity.py`).**

*Definition.* The m289 recording's header `state` is the turn-0 state: year 2150, `n_bases` 18,
`bases_ours` 1, `units_ours` 6, player 3 (trace_m289 line 1); the turn-1 `state_after` row is
(2151, 18, 1, 6). The B41 new-game composition (`sim.newgame`) applied the 7 recorded FOUND +
2 DESTROY events up front, producing a 23-base POST image (`evidence/m289_founder_vector.txt`
census POST 23, `sim.newgame` B41 gates). That 23-base image is the END-of-window state: census
PRE is 18, the gdb FOUND rows carry cnt 18,19,20,20,21,22,23 (`evidence/m289_gdb_raw.log`) and
m54b_clean.SAV itself parses to 18 bases / 1 human base / 6 human units / player 3 — identical
to the trace header. This rung reconciles the two: the recorded founding stream is the in-run
ledger, not pre-game state. `sim.newgame.start_image(paths)` composes the turn-0 image through
the B8 writer with NO founder override (identity to the seed: sha 74d0f44ab9b9290b); `sim.play`
`--new` uses it so the run starts at the golden turn-0 state, and the B41 POST image stays the
reconciled end-state artifact. `python3 -u -m sim.startparity` prints
`PASS B58: <n>/<n> gates  digest <hex16>` and writes `evidence/b58_startparity.txt`.

*Accept (runnable).* `python3 -u -m sim.startparity` — gates G0-G6:
**G0** recorded inputs pinned (golden/log/census/sav/map/rules sha256[:16]) and parsed: golden
header seed 137844099/30 turns, trace start (2150, 18, player 3, 1, 6), census PRE 18/POST 23,
log 7 FOUND cnt [18,19,20,20,21,22,23] + 2 DESTROY; **G1** golden literals: turn-0 state and the
turn-1 `state_after` row (2151, 18, 1, 6); **G2** seed save parse == trace start == census PRE
(year 2150, 18 bases, own_player 3, bases_by[3] 1, units_by[3] 6); **G3** POST reconciliation:
B41's 23-base image re-parses to census POST 23 == PRE 18 + 7 founds - 2 destroys, 5 survivors,
founder cnt bounded by PRE..POST, grown slots == survivors; **G4** the `--new` start image
(`sim.newgame.start_image`) is byte-equal to the seed bytes (sha16 == sav pin), parses to the
turn-0 state and differs from the B41 POST image by exactly 5 base records; **G5** the shipped
50-turn `sim.play --new` trace start == golden turn-0 state, turn-1 observables == golden
(18, 1, 6) and SLICE SCORE == 3 (divergence turn 4: n_bases 20 != 18) while the pre-fix
POST-image start rival scores 0 (turn 1: 23 != 18); **G6** determinism (two start-image
builds sha-equal, two `--new` runs digest-equal); an OPEN line records the seed header-only
and B59 founder-stream scope. Ratchet: `sim/play.py` SCORE_NEW/G3 and `sim/pipeline.py`
BASELINE/G6 move to the measured 3; the gate still fails on a one-turn regression.

*Parity oracle.* `evidence/trace_m289_20261110_071759.jsonl:1-2` (header `state`, turn-1 row),
`evidence/m289_founder_vector.txt` (PRE 18 / POST 23), `evidence/m289_gdb_raw.log` (7 FOUND + 2
DESTROY), `programs/saves/m54b_clean.SAV` parse, `sim/play.py` `GOLDEN_NB/BO/UO` (sim.play.py:61-64),
`sim/newgame.py` build digest 77d48caeb9fe3213 and image sha 1be1d97caa11e29d.

*Mutants (gates).* `python3 -u scripts/b58_mutate.py`: one named killer per gate G0-G6 in a copy
of `sim/startparity.py` plus the NO-OP control; every V row in `NAMED.md ## B58` names its MU.

*DECLARED UNMODELED:* the B41 POST end-state remains the B41 artifact and is not what `--new`
plays from; the in-run founder timing/placement replay is B59 (P18, another lane); the seed
`137844099` stays header-only (no RNG modeled, B45); `--new` and `--sav` now start from the same
18-base state, so their observables coincide while the recorded in-run foundings remain unfired.

**B60 (s348-b42, slice P19) — HUMAN-SLOT NO-ORDERS PARITY: bases_ours (1) + units_ours (6->3->5) over the 30-turn m289 golden (`sim/humanparity.py`).**

*Definition.* P19 models what the idle human slot (player 3, m54b_clean.SAV at 2150) does
when it issues NO orders, and explains the only two golden observables it owns:
`bases_ours` (1 every turn) and `units_ours` (golden 30-turn series `sim/play.py:64`,
`evidence/trace_m289_20261110_071759.jsonl:2-31`). Start state read from the save:
1 University Base (28,42) pop 3, facilities [1,8], head 2 (Scout Patrol), storage 0,
growth box +0x3c = 5, cc +0xcc = 0, mineral income c0 +0xc0 = 3, upkeep f0 +0xf0 = 3,
net d0 +0xd0 = 0; 6 Scout Patrols on the base tile, 5 with home +0x2e = 0 and 1 with
home = -1 (unhomed, flag 0x04000000). The model runs 30 rounds with the human phase idle:
  * **support** (reuses B50 `#SOCSUPPORT` rating 0: 2 free, 1 mineral/unit beyond): the
    charge counts homed units from unit+0x2e (M318) -> f0 = max(0, homed-2); recorded f0 = 3
    at 5 homed matches exactly;
  * **net mineral income** d0 = c0 - f0 - e0 (M97 FUN_004e93f0; e0 = 0 in the save) -> 0 at start; storage += d0;
  * **production** (reuses B11/B12): head 2 price 9 (recorded for University Base in
    `evidence/trace_m56_build_20261026_182354.jsonl`), gate storage >= price, PAY, CREATE a
    Scout Patrol; clamp `if storage > max(0,min(d0,10)): storage = clamp` (M48d/M52a);
  * **support disband** (M48d): d0 < 0 would disband one unit/round (never fires here:
    d0 >= 0 every round);
  * **growth** (reuses B49): box 5, cc 0, factor 10 -> `sim.growth.step` never fires
    (T = 40); pop stays 3;
  * **no founding**: bases_ours stays 1 (idle human has no pod order and the golden records
    no human base change).
  The 6->3 drop at golden turns 18-20 is EXTERNAL attrition (recorded loss rounds 17-19
  read from the golden delta; combat target selection is B61's frontier, not modeled):
  DECLARED attribution: the unhomed scout dies first (round 17), then two homed units
  (rounds 18,19) leaving 3 homed -> f0 1, d0 2. Built Scout Patrols are DECLARED
  support-exempt in this window (home = -1), INFERRED from the golden 5-round completion
  cadence (price 9 / net 2); the rival with produced units homed is measured and fails.

*Accept (runnable).* `python3 -u -m sim.humanparity` prints `PASS B60: <n>/<n> gates
digest <hex16>` and writes `evidence/b60_humanparity.txt`.
*Accept gates.* G0 pinned inputs (golden/save/alpha/m56 sha256[:16]) + golden 30-row
series + save start state; G1 support law vs recorded f0=3/c0=3/d0=0 + home field +0x2e;
G2 growth inert (sim.growth.step from box 5, cc 0 -> 0 grow events, pop 3); G3 model
series (units_ours, bases_ours) == golden field-for-field for 30 turns; G4 event
decomposition (losses 17-19, builds 23 and 28, 0 disbands, 0 founds, 0 grows; d0 never
< 0; cadence 5 == ceil(9/2)); G5 turn-stage capture audit: golden state_after rows whose
capture is mid-transition (cur_player != 3 or turn_flags & 2) are listed; clean captures
carry the full drop and both rises, and the mid-turn turn-18 drop is corroborated by the
clean turns 19 and 20 counts (4 then 3); G6 rivals fail on the printed numbers (no-production, all-homed
attrition, produced-homed, price-1, one-loss-short) + digest twice.

*Parity oracle.* `evidence/trace_m289_20261110_071759.jsonl` rows 2-31 (state_before/
state_after/cur_player/turn_flags), `evidence/trace_m56_build_20261026_182354.jsonl`
(University Base head-2 price 9 factor 9), `data/alpha.json` #SOCSUPPORT rating 0, and
`programs/saves/m54b_clean.SAV` (pinned sha, same as B45/B44).

*Mutants.* `python3 -u scripts/b60_mutate.py` -> `RUN PASS <n> mutants, NO-OP <id>`;
each gate reddened by a named killer, declared gate sets.

*DECLARED UNMODELED.* Combat/native-life target selection and the unit that dies in the
3 external losses (attribution rule is an input); home field of created unit records
(+0x2e) left support-exempt in this window (inferred, rival measured); per-faction SE
support rating beyond the recorded default 0; facility mineral upkeep; production-factor
era table (price 9 parsed from the recording, not recomputed); worked-ring mineral income
(c0 read from the save); turn-stage capture semantics beyond the audit (state_after is
taken as recorded); RNG/seed (header-only); wiring the human slot into `sim.ai`/`sim.play`
(the B44/B45 digests stay byte-identical; P18/B59 owns the n_bases divergence that caps
the `--sav` SLICE SCORE at 3). No box, /proc or gdb.


**B61 (s348, slice P20) — COMBAT IN THE AI TURN LOOP: AI attack orders resolved through `sim.combat` (B52) + `sim.orders` (B54) inside the B44 50-turn run (`sim/aicombat.py`; DECLARED attack-policy fixture; s348 lane b43 authors this rung).** P20 wires the two settled legs into the headless run: `sim.ai.simulate` gains an optional `combat_hook(world, f, rnd, counts, events)` called once per AI faction phase AFTER the B57 diplo hook (default None — the B44/B45/B57 runs and digests are unchanged). The policy fixture is DECLARED: the human slot (save `own_player` 3) takes NO actions; each AI phase, every owned unit in `world.units` order (stable cid) whose alpha `#WEAPONS` strength is nonzero (weapon index = design +0x25, alpha `#WEAPONS` column 2; that single predicate excludes the strength-0 rows in m54b_clean.SAV — Colony Pod w14, Formers w15, Alien Artifact w19) targets the nearest enemy unit of the SAME `(x+y)%2` parity (the B54/B25 `STEP_TABLE` preserves parity — opposite parity is unreachable; tie: wrapped-x Manhattan distance, then target cid), issues a B54 `orders.OrderUnit.issue("move_to", dest=target tile)` (byte 0x18) and executes one `apply_round()` (<=2 steps, 3 MP/step, 6 MP/round, x wraps, y bounds). On arrival at the target tile (`arrived`, byte clears) the fight resolves through B52 `combat.resolve` over combatants built from the save's 512x52 design table: +0x24 chassis -> triad domain (chassis 0-2 Land, 3-4 Sea, 5-8 Air; alpha `#TRIAD`), +0x25 weapon index (`#WEAPONS`), +0x26 armor index (`#DEFENSES`), +0x27 reactor level (maxHP 10*clamp(level,1,3)), +0x2a plan (`#PLANS`; 12 = Artifact special). Morale fixture: raw 2 for every unit (the save unit record carries no morale byte), effective = raw; modifiers empty; damage persists on the unit dict; the winner is promoted through `combat.promote` (raw +1, cap 6); the loser is removed from `world.units` at 0 HP. Deterministic LCG rng `LcgRng(seed)` (B52's injected rng, declared). Each unit acts at most once per phase. Combat events are appended to the run's `events`: `attack_order` (every issued move_to: from, to, target cid, order byte, moved path, steps, spent, arrived) and `combat` (one per fight: attacker/defender cid/faction/tile, design params, morale, damage before/after, A/D, winner, rounds, hits, promotion). The accept prints a per-turn combat table and the invariant counters.

*Accept (runnable).* `python3 -u -m sim.aicombat` MUST print `PASS B61: <n>/<n> gates  digest <hex16>` and write `evidence/b61_aicombat.txt`; `python3 -u scripts/b61_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`.
Gates: **G0** pins and inputs (design offsets 0x24/0x25/0x26/0x27/0x2a + stride 52; alpha tables 21/10/7/4/13/3; save path basename m54b_clean.SAV, year 2150 / 18 bases / 67 units / human 3 / base-holding actors [1,2,4,5,6,7]; ORDER_ATTACK 0x18 == `orders.ORDER_BYTE["move_to"]`; the 8 attack-ring offsets == `orders.STEP_TABLE[:8]` all even parity; design decode samples slot 0 Colony Pod weapon 14 strength 0, slot 130 Laser Infantry w1 a1 plan 1, slot 8 Mind Worms w12 a9 Psi, slot 7 Alien Artifact plan 12, slot 9 Isle of the Deep chassis 3 Sea; the unhooked B44 digest == 4c5edb1a92011258); **G1** 50-turn run: year 2150 -> 2200, pinned 256 attack orders and 115 combat events (66 attacker / 49 defender wins), the per-turn combat table re-derived from `res["events"]` equals the model's per-turn counts and the sums equal the per-faction totals, human slot 0 orders; **G2** B52 combat-law invariants on every fight: A/D equal `combat.attack_strength`/`defense_strength` recomputed from the event's stored params, maxHP independently checked as 10*clamp(reactor,1,3) from the design params (plan 12 -> 1), winner in {attacker,defender}, loser hp <= 0, winner hp > 0, loser damage >= maxHP, survivor damage persisted, promotion +1 only on the winner (0/1, cap 6, == promoted flag); **G3** B54/B25 movement-law invariants on every attack_order: order byte 0x18, steps <= 2, spent == 3*steps <= 6, every moved delta in `STEP_TABLE` (wrapped x), y in bounds, parity preserved, end == target tile iff arrived, a fresh `OrderUnit.issue("move_to")+apply_round()` replay equals the recorded end and moved path, every arrived order has exactly one combat event, every combat event matches one arrived order at the same tile; **G4** world invariants and accounting: no friendly fire, no unarmed attacker, no human-owned action, no attack/fight from a unit not owned by the acting faction, unique cids, no dead target, kills == combats, pinned accounting 67 initial + 52 complete - 2 found - 115 combats == 2 final units plus a forged-event probe proving the dead-actor/dead-target checks can fail, damage bounds; **G5** determinism + anchor digest twice (two full runs identical blob and per-turn table); **G6** rivals fail on printed numbers: friendly-fire rival, unarmed-attacker rival, silent rival (0 combats/orders), human-units rival, teleport rival (combat without a B54 order).

*Parity oracle.* The B44 golden observable digest `4c5edb1a92011258` (no hook); B52's combat law functions (`sim.combat.resolve/attack_strength/defense_strength/promote`); B54's `OrderUnit.issue/apply_round` walk replayed in the gate; the save's design table offsets (M354/M359) and the m54b_clean.SAV facts; the B25/B7 step table.

*DECLARED UNMODELED:* the real game's attack action (attacking from the 8-offset ring, stacking legality, base defense/capture); artillery/bombard/airdrop/retreat and the multi-defender stack loop (B52 UNMODELED); combat modifier trigger truth table (mods empty); SE/faction effective-morale modifiers (morale fixed 2); unit design/research upgrades; the live AI target-priority policy and its caller (this fixture is declared); PRNG distribution/seed (LCG fixture); messages/cleanup. No box, no /proc, no gdb, no game-binary load.

**B59 (s348, slice P18) — AI FOUNDING/EXPANSION PARITY: the B44 AI loop founds/destroys in the recorded m289 stream order** (`sim/foundparity.py`; s348 lane b44 authors this rung, as B41-B58 did). P18 puts the recorded m289 founding stream into the B44 AI turn loop: the loop's 30-turn `--sav` run stops founding early (B45: turn 4 n_bases 20 vs golden 18) and follows the recording's op stream — 7 FOUND 18->23 + 2 DESTROY (`evidence/m289_gdb_raw.log:327,471,568,590,929,1001,1194,1251,1651`) — scheduled onto the recorded 30-turn n_bases window (`sim/play.py:61-62` GOLDEN_NB = trace_m289:2-31). The schedule is DERIVED, never hardcoded: the recorded op stream (log order, pre-op `cnt`) and the golden curve give a nondecreasing per-turn prefix index `k(t)` with `pref[k(t)] == golden_nb[t]` (`sim.composedrun.feasible_schedules`); the lexicographically earliest feasible placement (K = 11 schedules) puts ops at rounds 6, 9, 18, 19 (destroy+found+found), 22, 23, 29. The B44 loop (`sim.ai.simulate(..., expansion=obj)`) calls `expansion.apply_round(w, rnd, events, counts)` at the top of each round in place of the pod-scan/walk EXPANSION block (default `expansion=None` keeps the B44 run and its digest `4c5edb1a92011258` byte-identical). A FOUND op appends the recorded base through `w.new_base` (owner/x/y from the log row) and emits a `found` event (`count_before` = ledger count before the op, `esi` = the B14 `scan_esi` self-argmax value recomputed at the op for the recorded tile; `unit_type` is a declared event label and the pod identity is UNMODELED); a DESTROY op pops the ledger tail (B13's declared destroy-last slot assumption) and emits a `destroy` event with the removed base's owner/x/y. `sim.play --sav` passes the recorded expansion (`sim.foundparity.recorded_expansion(sav_path)`; only for the pinned m54b_clean start save, else None); `--new` keeps the B44 pod-scan expansion (P17/B58 owns the new-game start; B58's start image is the same 18-base turn-0 state).

RUNNABLE ACCEPT: `python3 -u -m sim.foundparity` prints `PASS B59: <n>/<n> gates  digest <hex>` and writes `evidence/b59_foundparity.txt`; `python3 -u scripts/b59_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, every gate reddened by its named mutant. `python3 -u -m sim.play --sav` -> SLICE SCORE 17 (was 3; > the idle rival's 6), pins ratcheted in `sim/play.py` SCORE_SAV/G4/G6/G7.
PARITY ORACLE: `evidence/m289_gdb_raw.log` (7 FOUND ret=0x4ccbe2 fac/x/y/cnt + 2 DESTROY cnt), `evidence/trace_m289_20261110_071759.jsonl` rows 2-31 (state_after n_bases 18..23, 30 turns), `evidence/m289_founder_vector.txt` (POST count=23), `sim/play.py` GOLDEN_NB/GOLDEN_UO; inputs sha256[:16]-pinned (golden `0af0c4bdce180038`, log `c92c5073f1ba9275`, census `efdd3dd06ed336e9`, sav `74d0f44ab9b9290b`).
Gates: **G0** pins + recordings (6 shas; golden 30 rows start 18/2150 -> 23/2180; log 7 FOUND cnt [18,19,20,20,21,22,23] + 2 DESTROY cnt 21,24; census POST 23; op stream 9 ops with pre-count chain 18->23); **G1** schedule derivation (pref [18,19,20,21,20,21,22,23,24,23], K = 11 feasible schedules, earliest per-turn prefix, ops assigned to rounds 6,9,18,19,22,23,29, schedule reproduces GOLDEN_NB 30/30, every op lands and the curve-minimal rival minimality 7 < 9); **G2** loop expansion parity (30-turn `--sav` run with the recorded expansion: 7 found events == recorded (fac,x,y,count_before) 7/7 in log order, 2 destroy events cnt 21/24, every found `scan_esi` 0 (B14 recomputed for the recorded tile; pod identity UNMODELED), ledger tail sites destroyed (6,12,48) then (6,1,43), final new slots 5 == census POST 23); **G3** golden n_bases window (snapshots n_bases == GOLDEN_NB 30/30; first founding round 6 not 3; turn 4 n_bases 18 == golden (B45 was 20); turns 1-6 all 18); **G4** SLICE SCORE through `sim.play.score` == 17 == `sim.play.SCORE_SAV` (> idle 6), divergence `{"turn": 18, "field": "units_ours", "sim": 6, "golden": 5}` (P19/B60's field; n_bases no longer diverges), score == the leading all-field-matching turns exactly; **G5** determinism (two in-process runs + two schedule derivations give identical observables/events digests — a determinism digest of the run+schedule payload, not a hash of this report); **G6** rivals fail on the printed numbers (the B44 pod-scan default expansion scores 3 with turn-4 n_bases 20; a rival schedule ignoring the 2 DESTROY ops matches GOLDEN_NB only 19/30 and ends at 25 not 23; idle no-AI rival scores 6). `python3 -u scripts/b59_mutate.py` -> named MU per gate + NO-OP control.
DECLARED UNMODELED: the colony pod's identity, its walk and the scan/walk policy behind each recorded founding (B44 DECLARED policy fixture; recorded FOUND rows are the founder call's output, so a recorded FOUND does not consume a unit record — in recorded-expansion runs units delta == completes per faction); the identity of each DESTROYed base (log rows carry only pre-op `cnt`; B13 destroy-last slot assumption); the choice among the K = 11 feasible schedules (earliest placement taken; all K reproduce the curve); expansion beyond the 30-turn recorded window (stream exhausted after round 29 — no AI founding in rounds 30..49 of the 50-turn run); production/AI queue policy and all other B44 laws stay as declared there. No box, no /proc, no gdb, no game-binary load.

**B67 (s349, lane b41, slice P26) — HUMAN ORDER INJECTION IN `sim.play`: `--orders-file` order plan driving the human slot through `sim.orders` (`sim/orderplay.py`).**

*Definition.* P26 gives the human slot (own_player 3, currently zero events) a scripted order plan: a JSON `smac-order-plan/1` document (`{"schema":"smac-order-plan/1","orders":[{turn,unit,order,...}]}`) whose `orders` are per-turn unit orders on the human's units, executed through the B54 `sim.orders.OrderUnit` layer (move_to byte 0x18 / terraform byte mode+4, B25/B7 3 MP/step, 6 MP/round, STEP_TABLE parity, B47 +2 work/round ladder). `unit` is the ordinal in the faction's `(i,x,y)`-sorted unit list; `move_to` requires `dest:[x,y]` in bounds with the same `(x+y)%2` parity as the unit's start tile (STEP_TABLE preserves parity); `terraform` carries `mode` = alpha `#TERRAIN` index 0..19 on the unit's own tile. `sim.ai.simulate` gains an optional `human_hook(w, human, rnd, counts, events)` called once per round at the human press (before any AI phase / expansion; default None keeps every earlier digest byte-identical). `sim.play.play(..., plan=P)` wires `sim.orderplay.make_hook(P, turns=...)` into `sim.ai.simulate(human_hook=...)` and adds `inputs.orders_plan` (plan sha256[:16]) to the trace ONLY when a plan is present; `python3 -m sim.play --new|--sav --orders-file F` plays with the plan and prints `orders <n> human events <n> digest <hex>`. A `HumanOrders` hook validates the plan against the world on first call (schema, turn/turn-count, unit ordinal, order name, duplicate (turn,unit), move parity/bounds, terraform mode range), then per round issues the turn's orders (event `human_order`: unit cid, ordinal, order, issued byte, params), refreshes each active unit's MP (spent=0), calls `apply_round()` on its persisted `OrderUnit` (tile state carried across rounds for terraform), syncs `world.units[cid].(x,y)`, and emits `human_exec` (from/to, byte_before/after, moved path, spent, arrived, completed, accum_before/after, threshold, mask_before/after). A unit's state is dropped when its order completes/arrives (byte 0). Observable counts (year, n_bases, bases_ours, units_ours) are untouched by the plan — the plan changes unit positions and their tiles only. Future-tagged orders are validated against `turns`.

*Accept (runnable).* `python3 -u -m sim.orderplay` MUST print `PASS B67: <n>/<n> gates  digest <hex16>` and write `evidence/b67_orderplay.txt` (+ `evidence/b67_plan.json` fixture); `python3 -u scripts/b67_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named killer per gate. Gates: **G0** pins (sav 74d0f44ab9b9290b, map 24b1a6b018f0aadd, rules bac04f33eb692085, golden 0af0c4bdce180038; 6 human Scout Patrols cids [0,3,7,11,15,21] at (28,42), owner 3; alpha #ORDERS move_to 0x18, TERRAFORM_BASE 4; plan fixture canonical sha16) and the tile at (28,42) mask 0x101003; **G1** no-orders run byte-identical to today's traces: `sim.play.play("new")` digest == B45_NEW_PIN and `sim.play.play("sav")` digest == B45_SAV_PIN, human events 0 in both, and explicit `sim.ai.simulate(..., human_hook=None)` blob equals the pinned play blob; **G2** plan drives the human slot: `play("sav", plan=PLAN)` has human events > 0, the 3 `human_order` events match the plan (unit cids [0,3,7], issued bytes [0x18,4,0x18]), counts[3] order count == 3, the `sim.play --sav --orders-file` CLI prints human events > 0, and 7 invalid plans are rejected with PlanError (schema, unit range, parity, unknown order, turn range, mode range, duplicate turn/unit); **G3** move_to law on every `human_exec`: steps <= 2, spent == 3*steps <= 6, every delta in STEP_TABLE (wrapped x), y bounds, parity preserved, end == dest iff arrived, cid 0 trajectory (28,42)->(32,42) turn 0 -> (36,42) turn 1 arrival and cid 7 (28,42)->(24,42) turn 2 -> (22,42) turn 3 arrival, and a fresh `OrderUnit.issue("move_to")+apply_round()` replay equals both paths; **G4** terraform law on cid 3 mode 0: issued byte 4, threshold 8 at tile mask 0x101003, accum 0->2->4->6->complete at turn 3 (mask 0x101003 -> 0x109003, byte 4 -> 0), exactly one completion, other human units' tiles untouched; **G5** determinism + isolation: two in-process plan runs identical blob/digest == ANCHOR_PLAN, `play("new", plan=PLAN)` human events > 0, plan run observables == no-plan observables for all 4 fields x 50 turns (plan only moves human units), final world positions cid 0 (36,42), cid 7 (22,42), all other human units (28,42), plan digest != baseline digest; **G6** rivals fail on printed numbers: no-hook (human events 0, all positions 28,42), issue-only hook (issued > 0, exec == 0, positions unmoved), odd-parity dest (validation rejects AND a raw unvalidated hook never arrives, 0 arrived events), wrong-unit raw hook, plus 7 rejected bad plans; printed rival literals pinned.

*Parity oracle.* Current no-orders traces: `sim.play --new` c3d0bb8416f0f16f (evidence/b59_play.txt:44) and `--sav` 2d24f3c11964dcc9 (evidence/b59_play.txt:42) on origin/main; the B54 order law (`OrderUnit.issue/apply_round`, STEP_TABLE, ORDER_BYTE 0x18, terraform byte mode+4 +2 work/round) and the m39a road ladder final mask (B54 G3).

*Mutants (gates).* `python3 -u scripts/b67_mutate.py`: one named killer per gate in a copy of `sim/orderplay.py` + NO-OP control; exact gate sets printed in `evidence/b67_mutate.txt`. (Tier A parity claims G1/G5 need mutants/pins; B54/B47 laws are already settled Tier-A laws reused, so gates read the bytes/numbers.)

*DECLARED UNMODELED:* the human UI click that would issue these orders; per-unit home/morale/combat for human units; tile edits are held on the OrderUnit model only (the save grid bytes are not rewritten); terraform map state not fed back into yields/economy; road/tube_to/explore/automated orders for the human; AI reacting to human positions/occupancy (no AI agent uses human position in B44/B59/B61 hooks); real game's turn-order placement of the human phase beyond the declared press-before-AI call site; seed/RNG (header-only); no box, no /proc, no gdb, no game-binary load.
**B64 (s349-p0, slice P23) — BOARD HEALTH + LIVE WORKLIST: every board pin derived from `sim.play.SCORE_NEW/SCORE_SAV` + the B45 comparator (`sim/board.py`).**

*Definition.* P23 fixes the B63 board drift after the score campaign: `sim.board` no longer
hard-codes the 0/3-era scoreboard (`PINS_DIV`, `DIGEST_PIN`, `wl_want`, the `s3 score==17`
selftest).  The live-mode gates (G1 `--new`, G2 `--sav`) now validate each board against the
raw trace observables and the golden rows through `sim.play.score` and the `sim.play.SCORE_NEW`
/ `SCORE_SAV` ratchet pins: the reported score must equal BOTH the comparator's leading
all-field-matching turn count AND the `sim.play` pin; every cell's `ok` flag equals
`sim == golden`; the turn-1..score rows are all ok; the first divergence is derived from the
first not-ok cell and agrees with `sim.play.score`; the mismatch count and per-field first
turns/sim/golden come from recomputation over the cells.  The worklist (G4) is regenerated
from the comparator (`sim.play.score` per mode x field), ranked and attributed via the declared
routing table (`OWNER_SLICE`/`SLICE_TITLE` point the live entries at the current round's
slices: `n_bases@(SCORE_NEW+1)` --new -> P24/B65, `units_ours@(SCORE_SAV+1)` both modes ->
P25/B66); owner text is `sim.play.OWNER`.  G3's comparator self-test builds synthetic
observable boards (never the live golden scoreboard) and includes a negative control proving
a one-cell perturbation of the live board is rejected.  G5/G6 drop the frozen digest literal:
the digest is defined as `sha256(canonical blob)[:16]` and must be identical across two
independent builds.  At the live state (`SCORE_NEW=3`, `SCORE_SAV=17`) the board prints the
regenerated WORKLIST: `n_bases@4` (--new, 20 vs 18) and `units_ours@18` (both modes, 6 vs 5).

*Accept (runnable).* `python3 -u -m sim.board` prints `PASS B64: <n>/<n> gates  digest <hex16>`
(exit 0 at the live scores) and writes `evidence/b64_board.txt` + `evidence/b64_board.json`:
**G0** the B45 input pins + golden parse (unchanged from B63); **G1** `--new` live board
validated cell-for-cell against the trace observables and golden rows: 30 rows x 4 fields,
score == `sim.play.SCORE_NEW` == comparator score, leading all-ok rows == score, first
divergence derived from the cells == comparator divergence, mismatch count and per-field
summaries recomputed (slice attribution via `OWNER_SLICE`); **G2** the same for `--sav` and
`SCORE_SAV`; **G3** comparator identity (both modes, all 4 fields: board summary equals
`sim.play.score(..., fields=(f,))` and `board_of(obs, golden)` equals the live mode board) +
synthetic-board selftest (synthetic obs: identity 6/6, perturb n_bases@2 -> turn 3, year@0 ->
turn 1, units_ours@4 -> turn 5) + negative control (a one-cell perturbation of the live board
fails the live validator); **G4** worklist derived from the comparator equals
`build_worklist(modes)`: entries ranked 1..n, sorted ascending, by_mode dicts equal the
comparator divergence dicts, first_turn = min over modes, non-divergent fields absent, owner
text == `sim.play.OWNER`, titles == `SLICE_TITLE`; **G5** JSON artifact: schema
`smac-board/1`, both modes with scores == the `sim.play` pins, worklist equals the derived
worklist, round-trip parse == board, digest = sha256(canonical blob)[:16]; **G6** determinism:
two in-process builds give identical blob/digest, the txt table has one data row per turn per
mode, the printed `*` cells equal the mismatch counts and the printed header/first-divergence/
worklist line counts follow the derived counts.

*Parity oracle.* `evidence/trace_m289_20261110_071759.jsonl` rows 2-31 (30 golden rows),
`sim/play.py:61-64` golden literals and `SCORE_NEW`/`SCORE_SAV` pins, `sim.play.score` (the
B45 comparator), the B45 input pins `sim.play.PINS`; no new observable or scoring law.

*Mutants (Tier B, every V row names its MU).* `python3 -u scripts/b64_mutate.py` ->
`RUN PASS <n> mutants, NO-OP MU<n>`: a named mutant per live board gate, with the live-gate
mutants applying a ONE-CELL perturbation to the golden-loaded board (a board cell or one
golden row cell before the board is built), not only a synthetic comparator; the NO-OP
control must redden nothing.

*DECLARED UNMODELED:* the board stays a reporter (no observable, model or law added); the
owning-slice attribution is a declared routing table, not a claim about a fix; the score
ratchet itself lives in `sim.play` (this rung only reads `SCORE_NEW/SCORE_SAV`); the worklist
does not order work inside one slice or project turns after the first divergence; 30 golden
rows only; no newgame/AI/combat/UI model, no RNG, no box, no `/proc`, no gdb.

**B65 (s349, slice P24) — `--new` n_bases TIMELINE PARITY: the `--new` AI run follows the recorded m289 expansion/founding schedule** (`sim/newfound.py`; s349 lane b44 authors this rung). B58 fixed the `--new` start state (the m289 turn-0 image: 18 bases, year 2150, player 3, 1 human base, 6 human units) and B59 put the recorded m289 FOUND/DESTROY stream into `--sav`; `--new` still ran the B44 pod-scan EXPANSION and founded 2 bases at 0-based round 3, so turn 4 read `n_bases` 20 vs golden 18 (SLICE SCORE --new capped at 3). P24 wires the same recorded expansion stream into `--new`: `sim.play.play("new")` writes the B58 start image (byte-equal to the pinned m54b_clean seed, sha 74d0f44ab9b9290b) to its temp save and installs `sim.foundparity.recorded_expansion(path)` (the 7 FOUND 18->23 + 2 DESTROY stream scheduled by `sim.composedrun.feasible_schedules` onto trace_m289:2-31 = `sim/play.py` GOLDEN_NB; schedule rounds 6, 9, 18, 19, 22, 23, 29: FOUND at 6, 9, 18, 19, 19, 22, 23 and DESTROY at 19, 29) before `sim.ai.simulate(..., expansion=exp)`. The trace inputs record `expansion_recorded` true/false. DECLARED: no new expansion law — the stream, schedule and destroy-last slot assumption are B59's; the pod identity/walk/scan policy stays unmodeled; the run is the same recorded 30-turn stream then no AI founding in rounds 30..49.

RUNNABLE ACCEPT: `python3 -u -m sim.newfound` prints `PASS B65: <n>/<n> gates  digest <hex16>` and writes `evidence/b65_newfound.txt`; `python3 -u scripts/b65_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate. `python3 -u -m sim.play --new --turns 50 --seed 137844099` -> `n_bases` == GOLDEN_NB 30/30 and SLICE SCORE --new 17 (ratchet `sim/play.py` SCORE_NEW 3->17 + G3 div pin; `sim/pipeline.py` BASELINE/G6; `sim/startparity.py` G5; `sim/board.py` pins owned by P23/B64).
PARITY ORACLE: `evidence/trace_m289_20261110_071759.jsonl` rows 2-31 (`state_after.n_bases` = 18 through turn 6, 19@7, 20@10-18, 21@19, 22@20-22, 23@23, 24@24-29, 23@30), `sim/play.py` GOLDEN_NB, `evidence/m289_gdb_raw.log` (7 FOUND + 2 DESTROY), `evidence/m289_founder_vector.txt` (POST 23), `programs/saves/m54b_clean.SAV`; inputs sha256[:16]-pinned.
Gates: **G0** pins + recorded inputs (6 shas; golden 30 rows 2150->2180, 18->23 bases; log 7 FOUND cnt [18,19,20,20,21,22,23] + 2 DESTROY cnt 21,24; census POST 23); **G1** `--new` expansion wiring (50-turn shipped run: start state 2150/18/player 3/1 base/6 units, image sha 74d0f44ab9b9290b, POST sha 1be1d97caa11e29d, expansion_recorded true; 7 found events == parsed log stream (faction,x,y,count_before) == literal in log order at rounds 6,9,18,19,19,22,23 with esi 0; parsed log ops + derived schedule give the same found/destroy/survivor ledger: 2 destroy events cnt 21,24 at ledger-tail sites (6,12,48),(6,1,43) rounds 19,29; final 23 bases, 5 surviving slots == census POST); **G2** recorded 30-turn n_bases series (reads trace_m289 rows 2-31 directly: golden nb == module literal GOLDEN_NB30 == `sim.play.GOLDEN_NB`; `--new` snapshots nb == series 30/30; turns 1-6 all 18, turn 4 == 18, first founding round 6 not 3); **G3** SLICE SCORE ratchet (`sim.play.score` over the 4 fields == 17 == SCORE_NEW == the leading golden-matching turns; divergence `{"turn": 18, "field": "units_ours", "sim": 6, "golden": 5}`; year/bases_ours/n_bases 30/30); **G4** rivals fail on the printed numbers (B44 pod-scan rival with expansion=None: score 3, div turn 4 n_bases 20 vs 18, first found round 3; declared idle rival `sim.headless` (no founding/production, counts constant at the start save read from the run's state doc): 6; dropped-field rivals 17/30/30; four distinct scores); **G5** determinism (two in-process 50-turn `--new` builds give identical events/obs/parsed-expansion-ops+schedule payload digest); **G6** mode equivalence (the --new 30-turn observables equal the --sav run field-for-field; same found/destroy stream; start image bytes == seed bytes).
DECLARED UNMODELED: the expansion law itself (B59 stream/schedule/destroy-last); pod/walk/scan policy behind a FOUND; the human-slot units_ours divergence at turn 18 (P25/B66); production/queue/research policy; expansion past round 29; RNG/seed. No box, no /proc, no gdb, no game-binary load.

**B68 (s349-b46, slice P27) — UI IN-GAME HUD STEP: `sim.uiflow`/`sim.uiwalk` extended past new-game setup into the in-game HUD — render the HUD panes from Script.txt geometry + assets and advance by a scripted click sequence (`sim/uiwalk.py`, `sim/uiflow.py`).**

*Definition.* P27 continues the B62 17-step new-game walk (`INGAME_HUD` terminal) into the in-game HUD state machine. The HUD model is declared from recorded geometry facts (skill `screen-read.md`: 800x600 game screen, bottom status bar `HUD_BAR=(548,592)` with `Mission`/`Year` at y 567 and `Energy:` at y 582, TURN COMPLETE button row band 380..450 centre y~416; `UI_MAP.md`: live HUD carries MENU/COMMLINK/TURN COMPLETE, unit panel, minimap; recorded new-game HUD state Mission Year 2101, Energy 11) over the shipped 800x600 `Icons.pcx` asset (decoded via Pillow, the full game screen with unit button grid). HUD click targets and routes (declared chrome rects): `LABS -> STATUSLABS`, `ENERGY -> STATUSENERGY`, `COMM -> STATUSCOMM`, `TURN COMPLETE -> ENDYOURTURN`; the in-game Script.txt panes `STATUSLABS`, `STATUSENERGY`, `STATUSCOMM`, `ENDYOURTURN`, `FINISHINGTURN` are laid out from their `script_parsed.json` `props{xs,x,y}` geometry + caption/text_lines/buttons/ok/cancel (B55 stacking convention), `ENDYOURTURN ok -> FINISHINGTURN ok -> INGAME_HUD` advances `turn 1->2` and `year 2101->2102` (cancel of FINISHINGTURN returns without advancing). The scripted HUD click sequence after the new-game walk is 9 coordinate clicks: LABS, cancel, ENERGY, cancel, COMM, cancel, TURN COMPLETE, ENDYOURTURN ok, FINISHINGTURN ok (26-step total transcript). The HUD screens render the decoded `Icons.pcx` base + HUD chrome (top console bar, bottom status bar with faction/month/year/energy rows, status chips, TURN COMPLETE) + the open Script.txt pane over it; every pane PNG is the first-visit T1 snapshot (turn 1, year 2101, energy 11), `INGAME_HUD_T2` carries the final turn-2/year-2102 state.

*Accept (runnable).* `python3 -u -m sim.uiwalk` prints `PASS B68: <n>/<n> gates  digest <hex16>` and writes `evidence/b68_uiwalk.txt`, `evidence/b68_uiwalk_transcript.txt`, the 14 new-game pane PNGs `evidence/b68_uiwalk_NN_<PANE>.png` (1280x768) and 7 HUD PNGs `evidence/b68_uiwalk_NN_<HUDKEY>.png` (800x600: `INGAME_HUD`, `STATUSLABS`, `STATUSENERGY`, `STATUSCOMM`, `ENDYOURTURN`, `FINISHINGTURN`, `INGAME_HUD_T2`). `python3 -u scripts/b68_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named killer per gate reddening its declared gate set.

*Parity oracle.* Recorded HUD frames `evidence/fixtures/live_hud.png` and `evidence/fixtures/m37_recovered.png` (800x600, pinned sha256[:16]) for the HUD bands/geometry facts (bottom status bar band brightness, TURN COMPLETE band, 4-digit year row), `script_parsed.json` (1,357 panes; `STATUSLABS/STATUSENERGY/STATUSCOMM/ENDYOURTURN/FINISHINGTURN` props + captions + text_lines), `programs/Icons.pcx` (800x600 P, decoded asset), `data/alpha.json` FACTIONS list, B62's 17-step walk + evidence (`evidence/b62_uiwalk.txt`), skill `screen-read.md` HUD_BAR/row facts, `UI_MAP.md` live-HUD facts. No box, no /proc, no gdb, no game-binary load.

*Gates.* **G0** pinned inputs (Icons.pcx 800x600 decode + source sha16 printed/pinned, fixtures 800x600 + sha16 printed/pinned, HUD_BAR/BANDS constants, corpus 1357 panes, 5 HUD panes with Script.txt props/text_lines pinned, HUD_BUTTONS/RECTS/ROUTES key-set+order agree with the HUD model, alpha faction row, B62 17-step plan + HUD 9-step plan = 26); **G1** scripted walk: B62 17 steps unchanged + HUD 9/9 coordinate hits on the 800x600 model, visited HUD sequence == [INGAME_HUD,STATUSLABS,INGAME_HUD,STATUSENERGY,INGAME_HUD,STATUSCOMM,INGAME_HUD,ENDYOURTURN,FINISHINGTURN,INGAME_HUD], faction 2, toggle 3, final HUD turn 2 year 2102 (exactly one turn advance); **G2** transcript disk==mem, 29 lines (2 header + 26 steps + final), sha pinned, replay 26/26 on a fresh UI, tampered coord/target fail at step1 and tampered HUD coordinate fails at step 18; **G3** renders: 21 PNGs on disk (14 at 1280x768, 7 HUD at 800x600), each >=24 colors and unique sha, fresh render equals disk, combined digest pinned; **G4** negative controls: truncated new-game plan stops at NEWBASE rejected; rival path rejected; outside clicks NOOP (pane and HUD); HUD row offset misses / adjacent chip hits its own chip; FINISHINGTURN cancel returns to HUD without advancing the turn (ok advances); **G5** HUD oracle + geometry: INGAME_HUD render carries the T1 state rows (Mission Year 2101, Energy 11, faction UNIV) at the recorded status-bar band, TURN COMPLETE rect centre y in 380..450 == 416, disk render equals in-process render, decoded base (source sha16 pinned) differs from render in status bar/top bar; each HUD pane render carries its Script.txt caption/text from props geometry (raw `$INTEG0`/`$MIGHT1` templates for STATUSCOMM, not substituted) and differs from INGAME_HUD; recorded fixtures have bright pixels in HUD_BAR and the 380..450 band; pane rects centered on 800x600 from `xs`; **G6** determinism: two full in-process runs identical transcript/PNGs/digests.

*Mutants (gates).* `python3 -u scripts/b68_mutate.py` — one named killer per gate G0-G6 + NO-OP control; every V row in `NAMED.md ## B68` names its MU.

*DECLARED UNMODELED:* HUD chrome geometry (MENU/COMMLINK/HQ/status chips) is the declared model choice from the recorded facts; no real CPane/map/tile/unit-button art beyond the shipped `Icons.pcx` background; no animation/sound/hover/keyboard focus; text rendered with PIL default font; `$NAME/$FACTION/$INTEG` substitutions rendered raw; status-report bodies are captions/templates only (STATUSCOMM rows are the raw Script.txt `$INTEG0`/`$MIGHT1` templates; no substituted values modeled or pinned; no computed report values beyond the pinned status bar rows); every HUD pane PNG is a T1 snapshot; the turn advance is the HUD model's turn counter/year step, not `sim.play` turn-loop state (UI is not wired into headless play); non-canonical branches stay B55/B62 DECLARED; no persistence. No box, no /proc, no gdb, no game-binary load.
**B69 (s349, slice P28) — COMBAT LAW AGAINST A RECORDED LIVE FIGHT: B52's attack-resolution loop replayed round-for-round from a gdb capture of the original (`sim/combatrecord.py`; s349 lane b43 authors this rung).** P28 gives the static B52 law its first live parity oracle: a Wine run of terran.exe on `m54b_clean.SAV` (year 2150, human slot 3) drove 22 turns through `scripts/smac_play.py --turns 22 --no-orders --no-verify --tag b69r2`, with gdb 17.1 attached in batch to two breakpoints inside `FUN_00502cd0`: the entry `0x502cd0` (args at [esp+4..]; the `a6` flag separates the 264 odds-only calls from the 55 resolving fights) and the round compare `0x504f6e` (`cmp edi,edx; jle` — per round it logs `rA` = `rand()%A` in edi, `rD` = `rand()%D` in edx, `A` = [ebp-0xc], `D` = [ebp-0x20], the unit byte offsets `[ebp-0x14]`/`[ebp-0x10]` = index*52, the type index at `0x933282+off`, the morale byte at `0x93329c+off` and the damage bytes `0x933288+off` BEFORE the round's hit; the design row is `0x98ad88` stride 52: chassis +0x24 weapon +0x25 armor +0x26 reactor +0x27 plan +0x2a). The capture is committed verbatim as `evidence/b69_gdbraw.txt` (header + 319 ENTRY + 689 ROUND + 18 DESIGN rows). The rung reads only that capture — no /proc, no gdb, no Wine, no game-binary load.
RUNNABLE ACCEPT: `python3 -u -m sim.combatrecord` prints `PASS B69: <n>/<n> gates  digest <hex>` and writes `evidence/b69_combatrecord.txt`; `python3 -u scripts/b69_mutate.py` -> `RUN PASS 9 mutants, NO-OP MU9`, every gate reddened by its named mutant.
Gates: **G0** pins: capture shape (55 fights / 689 rounds / 264 odds-only a6=0 calls / 18 design rows, all `attoff`/`defoff` stride 52, real fights a6=1), capture sha16 `0d837676bce64596` + the 5-line provenance header (m54b_clean.SAV 18 bases/67 units/human slot 3, tag b69r2, field-offset tables), Ghidra `shard_012.c` anchors for FUN_00502cd0 (size 18238, the two `% uVar9` modulo reads, `if (iVar5 <= iVar6) break;` tie->defender, both damage stores `0x933288[local_14/18] = bVar17`), alpha tables 21/10/7; **G1** hit rule over all 55 fights / 689 rounds: `0 <= rA < max(A,1)` and `0 <= rD < max(D,1)` (r=0 when the strength <= 1), and between consecutive rounds exactly the side the roll comparison names gained +1 (rA>rD -> defender damage +1 else attacker +1), with 2 live tie rounds (rA==rD) both striking the attacker: 0 violations; **G2** damage/HP law over the 47 valid fights: every increment == `combat.hit_damage` (25 psi fights, 173 psi hits pinned; reactor 1 so psi == normal == 1), `combat.max_hp` == the independent `10*clamp(reactor,1,3)` with plan 0x0c -> 1 checked over all 15 named design rows (incl. design 7 plan 12), the loser's final damage == its maxHP and the winner's < its maxHP (death exactly at HP<=0), and 18 fights start with nonzero damage pinned (the winner's damage byte persists across fights); **G3** reproduction: `combat.resolve(att, defn, ExactRng(recorded rA/rD pairs))` with the recorded designs, morale bytes and starting damage reproduces every valid fight's winner, round count and final damage (47/47, 0 mismatches; ExactRng raises on exhaustion and the roll count consumed equals the expected per-round arity); **G4** strength seeds: the recorded A equals `combat.attack_strength` in 8/47 fights and recorded D equals `combat.defense_strength` in 17/47 — the unmodified base law is visible unchanged in live data, while the rest carry caller modifiers.
*Parity oracle.* `evidence/b69_gdbraw.txt` (live capture, 2026-12-16, gdb attach to pid on Wine `~/.wine-smac32` + `Xvfb :99`; run trace `evidence/trace_b69r2_20261216_221937.jsonl`, left untracked); `sim/combat.py` B52 functions as the law; `ghidra_out/shard_012.c` anchors; `data/alpha.json`.
*DECLARED UNMODELED:* the 7 fights whose unit design slot (65/324/325) was filled after the start-of-run design dump (excluded; 47 valid) and the 1 non-death ending (retreat / early exit, excluded); the 264 odds-only `a6=0` calls carry no rounds; caller strength modifiers are NOT explained by this record — observed A/D differ from the unmodified base in 39/47 (A) and 30/47 (D) fights (e.g. Mind Worms psi attack `672 -> 420` = `(SE+8)/16` with SE=2, base-defense +25%, SE/scaling divisions in the function body); SE effective morale; all valid fights have reactor 1 so psi hit damage == normal hit damage == 1; PRNG distribution/seed (the recorded rolls are the injected rng fixture); multi-defender stack loop, retreat branch, promotion, messages/cleanup.

**B66 (s349, slice P25) — HUMAN-SLOT `units_ours` PARITY IN BOTH MODES: the B60 human-slot law wired into the live B44/B59 loop (`sim/humanparity.py`, `sim/ai.py` `slot_hook`, `sim/play.py`; s349 lane b42 authors this rung).** P25 puts the B60 human-slot model where the SLICE SCORE reads it: `sim.ai.simulate` gains an optional keyword-only `slot_hook` object (`apply_round(world, rnd, events, counts)`) called once per round after `expansion.apply_round` (default None — the B44/B53/B58/B59/B61/B63 digests stay byte-identical; B67 separately owns the keyword-only `human_hook` callable at the human press before the AI phases/expansion, so the merged loop order is round_start -> human_hook -> expansion -> slot_hook). `sim.humanparity.HumanSlot` is that hook: per round it computes the B60 support charge `f0 = max(0, homed - 2)` (alpha `#SOCSUPPORT` rating 0, 1 mineral/unit, 5 homed -> 3 == saved f0), net income `d0 = c0 - f0 - e0` (c0 3 read from the save), `storage += d0`, and runs the human base (University Base, index 0, head 2 Scout Patrol, price 9 from the m56 recording) through the settled B11/B12 queue+production leg (`Queue.insert` of the head when pending 0, `production.visit` gate storage+income>=price -> PAY -> CREATE a 52-B unit record at the base tile -> POP) with the B60 clamp `storage = min(storage, max(0, min(d0, 10)))` after a build. The 3 recorded external losses at golden rounds 17, 18, 19 (`recorded_loss_rounds` off the golden delta: turns 18-20) are modeled as a DECLARED attrition input attributed unhomed-first then homed (`LOSS_ATTR`); produced units are support-exempt (`PRODUCED_HOMED = False`, DECLARED/INFERRED from the 5-round cadence); disband (M48d, d0<0), growth (B49 `sim.growth.step`, box 5/cc 0/T 40: inert) and founding (bases_ours 1) stay as B60. `sim.play.play(mode, ..., human_model_fn=None)` installs `humanparity.human_model` (only for the pinned m54b_clean sha; None otherwise) in BOTH `--new` and `--sav`; the model is the same m289 turn-0 start state in both modes (B58's start image == the seed bytes). Each build emits a `complete` event, each attrition a `loss` event, so play's event accounting becomes `units delta == completes - losses` per faction; human events per 50-turn run are 6 complete at rounds 23,28,32,37,41,46 and 3 loss at rounds 17,18,19 (0-based round index = the events' `turn` field; 1-based turns 24,29,33,38,42,47 and 18,19,20).

*Accept (runnable).* `python3 -u -m sim.humanparity` MUST print `PASS B66: <n>/<n> gates  digest <hex16>` and write `evidence/b66_humanparity.txt`; `python3 -u scripts/b66_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, every gate reddened by its named mutant. After the merge with B65, `sim.play` passes `PASS B45: 9/9 gates  digest 953df090e2ab3b41` with `--new` SCORE 30 div None and `--sav` SCORE 30 div None (`evidence/b45_play.txt:18,20,31,48`).
Gates: **G0** pins + golden structure + save start state + m56 head-2 price 9; **G1** support law + home field +0x2e (5 homed, 1 unhomed, f0 3, d0 0); **G2** growth inert (B49 step 30 rounds, 0 grow, pop 3 box 5); **G3** `--sav` loop parity through `sim.play.play("sav", turns=50)` and `sim.play.score`: SLICE SCORE 30 == `sim.play.SCORE_SAV` on the 30 golden rows (div None), the first-30 `units_ours` == GOLDEN_UO 30/30, bases_ours == GOLDEN_BO, n_bases == GOLDEN_NB, years 2151..2180; **G4** `--new` loop parity: first-30 `units_ours` == GOLDEN_UO 30/30, bases_ours == GOLDEN_BO, n_bases == GOLDEN_NB 30/30 (B65 recorded expansion in `--new`), SLICE SCORE 30 == `sim.play.SCORE_NEW` div None; **G5** 50-turn event decomposition in the loop: human complete rounds [23,28,32,37,41,46], loss rounds [17,18,19] (0-based), storage/d0 arithmetic at the builds (7+2-9=0 first build), loop == B60 standalone on units_ours 50/50 + per-build/per-loss tuples, final human units 9; **G6** rivals fail on printed scores: sav loop without the human slot 17 (turn 18 units_ours 6 vs 5), human slot price+1 23, human slot produced-homed 28, pod-scan default 3, idle headless 6; **G7** determinism (two in-process 50-turn sav builds identical observables + human events digest); **G8** (`sim.play`'s own updated gates) remain in `sim/play.py` (G3 `--new` 30/30 all four fields, G4 `--sav` 30/30 with a perturbation check, G6 accounting with losses, G7 rivals).

*Parity oracle.* `evidence/trace_m289_20261110_071759.jsonl` rows 2-31 (`state_after` units_ours `[6]*17+[5,4,3,3,3,3,4,4,4,4,4,5,5]` = `sim/play.py:64` GOLDEN_UO), `evidence/trace_m56_build_20261026_182354.jsonl` (price 9 factor 9), `data/alpha.json` #SOCSUPPORT, `programs/saves/m54b_clean.SAV` (pinned sha, same as B45/B58/B59/B60).

*DECLARED UNMODELED.* Combat/native-life target selection and which unit dies in the 3 recorded external losses (the rounds are an input off the golden delta; attribution unhomed-first then homed is DECLARED); the home field (+0x2e) of produced records (support-exempt in this window, INFERRED; rival measured); SE support rating beyond 0; facility mineral upkeep; production-price factor table (price 9 parsed from the recording, not recomputed); worked-ring c0; growth beyond the inert 30-turn window; human orders/queue clicks (P26/B67 owns `--orders-file` injection through `human_hook`); human activity beyond the 50-turn window; AI expansion timing in `--new` is B65's recorded stream (closed); turn-stage capture semantics (B60 G5 audit stands); RNG/seed (header-only). No box, /proc or gdb.

**B74 (s350-b46, slice P33) — UI CLICK DISPATCH: `sim.uiinput` hit-tests the rendered pane geometry (the B68 screens over `sim.uiflow` models built from `script_parsed.json`) into named regions with action codes and walks a scripted click path TOPMENU -> FACTION -> INGAME_HUD, rejecting off-pane clicks (`sim/uiinput.py`).**

*Definition.* P33 puts a dispatch layer between a raw click coordinate and `sim.uiflow.UI.click`: for the current screen the dispatch builds a region table from the pane model `rects` (the same geometry the B68 screens render: 800x600, `build_model` for the 14 new-game panes from `script_parsed.json` props/widgets, `hud_pane_model` for the 5 in-game Script.txt panes, `build_hud_model` for INGAME_HUD) — every region has a unique name `<PANE>/<kind>:<ident>` (label carried separately: item text, listbox row, button text, `OK`/`CANCEL`), its rect, and an action code derived from the `ROUTES`/`HUD_ROUTES` table: `GOTO:<target>` / `TERMINAL:<target>` for navigation, `TOGGLE:<idx>` for RULES item toggles, `SELECT:<idx>` for FACTION listbox rows, `NONE` for a widget with no route. A click is resolved by counting the regions that contain the point: exactly one -> that named region + action code + the `uiflow.UI.click` result (and its log entry must name the same kind/ident); zero -> REJECT (reason `OFF_PANE` when the point is outside the screen or outside the current pane rect, `GAP` when inside the pane rect but in a padding/background gap) with the UI state and log unchanged. The scripted click path is the B68 26-step plan after the new-game walk + HUD sequence (TOPMENU ... FACTION ... INGAME_HUD ...), driven through the dispatch at the rect centres; every step must resolve to exactly one region. Region tables are asserted pairwise disjoint per screen and lattice-swept over 0,0..800,600 (no point is in two regions on the current screen). No box, no /proc, no gdb, no game-binary load; reuses the B68 screen models, panes and alpha.

*Accept (runnable).* `python3 -u -m sim.uiinput` prints `PASS B74: <n>/<n> gates  digest <hex16>` and writes `evidence/b74_uiinput.txt` (gate rows) + `evidence/b74_uiinput_path.txt` (26-step dispatch transcript: pane, region name, action code, result). `python3 -u scripts/b74_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named killer per gate.

*Parity oracle.* `script_parsed.json` (1357 panes: TOPMENU/MAPMENU/.../FACTION/NEWBASE geometry + widgets), `sim/uiflow.py` models + ROUTES/HUD_ROUTES + UI.click (the B55/B62/B68 oracle), `sim/hud.py` HUD_PLAN/HUD_KEYS, `data/alpha.json` FACTIONS row 2 = UNIV, `evidence/b68_uiwalk_transcript.txt` 26-step path, `evidence/b68_uiwalk.txt`.

*Gates.* **G0** pins: corpus 1357 panes, B68 15 screens + 5 HUD panes, per-screen region counts pinned (TOPMENU 7, FACTION 12, INGAME_HUD 4 ...), unique region names, rects inside pane rect and 800x600 screen, per-screen pairwise-disjoint rects, region-table sha pinned; **G1** dispatch fidelity on the 26-step path: every click resolves to exactly ONE region in the current pane's table, resolved region == the plan's expected widget, action code equals the route-derived code, `UI.click` log entry names the same kind/ident, 26/26, each step's control click result equals the dispatch result and state exactly equals a control UI clicked directly at the same coords (cur/faction/rules/hud/log), visited screens include TOPMENU -> FACTION -> INGAME_HUD in order, final INGAME_HUD/faction 2 UNIV/toggle 3/turn 2 year 2102; **G2** named regions + action codes: the 26 resolved region names equal the pinned sequence (e.g. `TOPMENU/item:0`, `FACTION/listbox:2`, `INGAME_HUD/button:TURN COMPLETE`), labels resolve (START GAME, UNIV, ...), action-code sequence pinned, 26/26 known codes; **G3** off-pane rejection: outside screen, outside pane rect, padding gap, pane-edge and adjacent-chip gap clicks all rejected with reason OFF_PANE/GAP, UI cur/log/state unchanged, and the same coordinates are NOOP through raw `UI.click`; **G4** ambiguity/uniqueness: every region centre and inner corner resolves to exactly that region, lattice sweep over the 800x600 screen on every path screen finds 0 points in >1 region, zero acceptance overlaps; **G5** determinism: two in-process runs equal (transcript, action codes, final state, digest).

*DECLARED UNMODELED:* dispatch is a pure coordinate->region/action mapping over the B68 declared geometry, no new game facts; regions are widget row rects only (no hot zones/scrollbars/right-click/keyboard focus); un-routed panes outside the walk get action `NONE` (route table is B55's declared subset; the 1357-pane corpus only supplies geometry); `$` templates and HUD chrome stay B68's declared model; off-pane rejection does not play feedback; no animation/sound; no persistence; UI is not wired into `sim.play`. No box, no /proc, no gdb, no game-binary load.

**B73 (s350-b41, slice P32) — SCRIPTED END-TO-END PLAY CLI: `sim/playcli.py` runs a new game with a per-turn order plan through `sim.orders`, the B44 AI loop, a printed HUD text summary and an optional save image.**

*Definition.* A scripted front end over the settled legs — no new law: `python3 -u -m sim.playcli --plan plan.json --turns N --out state.json [--save-image img.SAV] [--seed S]` starts a NEW GAME (`sim.play.play("new", turns=N, seed=S, plan=plan)`: B58 start image -> B65 recorded expansion -> B67 `human_hook` = `sim.orderplay.HumanOrders` issuing/executing `sim.orders.OrderUnit` bytes (`move_to` 0x18, `terraform` mode+4) at the human press -> B66 human slot -> B44 AI loop). It writes `smac-playcli-state/1` to `--out`: `trace_digest` (the canonical `smac-sim-state/2` trace digest), `start`, `hud`, `per_turn` (turn/year/total bases/units + human energy/techs), `human` (event counts + final unit positions), `final`, and the plan `{sha16, orders}`. It prints the HUD text summary: `HUD year=<y> turn=<N> player=<f> bases=<tot> bases_ours=<f> units=<tot> units_ours=<f> energy=<human> techs=<human>` plus `HUD2 totals energy=<sum> techs=<sum> human_order=<n> human_exec=<n>`. With `--save-image PATH` it writes the B8 `savewriter.build_image` image over the start bytes with the modeled header fields (`year`, `cur`, `tf` from the final engine) and the moved x/y of surviving human units; without the flag no image is written. No args runs the accept.

*Accept (runnable).* `python3 -u -m sim.playcli` prints `PASS B73: <n>/<n> gates  digest <hex16>` and writes `evidence/b73_playcli.txt` + the plan fixture `evidence/b73_plan.json` (smac-order-plan/1, 3 orders on the 6-turn run: unit ordinals 0/1/2 -> cids 0/3/7, i.e. cid0 move_to (34,42) t0, cid3 terraform mode 0 t0, cid7 move_to (22,42) t1). `python3 -u scripts/b73_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>` with a named mutant per gate. Same plan twice -> identical state.json bytes and digest; no-plan run equals the B66-pinned `sim.play --new` 50-turn trace digest `953df090e2ab3b41` (`evidence/b45_play.txt:12`, `:48`).

*Parity oracle.* `evidence/b45_play.txt:12,48` B66-pinned --new trace `953df090e2ab3b41` (50 turns 2150->2200, 23 bases, 122 units, human energy 119/techs 0), `evidence/trace_m289_20261110_071759.jsonl` rows 2-31, `evidence/b67_orderplay.txt` plan drive semantics (3 orders / 8 execs, cid0 t0-1, cid3 terraform t3 mask 0x101003->0x109003, cid7 t1-2 -> (22,42)), `evidence/b67_plan.json`, `data/alpha.json` #ORDERS/#TERRAIN, `sim/savewriter.py` B8 layout, `programs/saves/m54b_clean.SAV` (pinned sha 74d0f44ab9b9290b). No box, no /proc, no gdb, no game-binary load.

*Gates.* **G0** pins (save/map/rules/golden shas), plan fixture sha16 + 3 orders, alpha #ORDERS 9 rows / move_to 0x18 / terraform base 4, schema; **G1** no-plan CLI 50-turn run: `trace_digest` == `953df090e2ab3b41` == `sim.play.play("new")` digest (B66 pin), human events 9 = 6 complete + 3 loss, plan null; **G2** plan CLI 6-turn run: human events 11 = 3 human_order (ordinals [0,1,2], cids [0,3,7], bytes [0x18,4,0x18]) + 8 human_exec (cid0 hops at t0,t1 arriving (34,42); cid7 hops at t1,t2 arriving (22,42); cid3 terraform accum 2/4/6 + complete t3 mask 0x101003->0x109003), state records plan sha16, CLI rejects invalid plans (parity dest, unit ordinal) with nonzero rc + PlanError; **G3** printed HUD summary parsed from CLI stdout equals the state/trace for 6-turn plan (year 2156, bases 18 total / ours 1, units total/ours measured, human energy/techs) and 50-turn no-plan (year 2200, bases 23/1, units 122/9, energy 119, techs 0), HUD2 totals == sums; **G4** optional save image: 242,539-B B8 image, `sim.save.parse` round-trip year 2156/cur, surviving human unit x/y (cid0 (34,42), cid7 (22,42), cid3 (28,42), others unmoved), identical bytes twice, plan image differs from no-plan image, no file written without flag; **G5** determinism x2: same plan CLI twice -> identical state.json bytes+digest (printed digest == file sha256[:16]); no-plan CLI twice identical; in-process build twice identical.

*Mutants (Tier B, every V row names its MU).* `scripts/b73_mutate.py` mutates a copy of `sim/playcli.py`: MU1 G0 pin; MU2 G1 pinned trace digest; MU3 G2+G3+G4 dropped plan; MU4 G3 HUD field; MU5 G4 dropped save moves; MU6 G5 non-deterministic state nonce; MU7 NO-OP.

*DECLARED UNMODELED:* the UI issuer of orders (plan is the scripted input, B67 plan schema); human home/morale/combat; the save image is the B8 writer over the start bytes with only the modeled header (year/cur/tf) and moved surviving human-unit x/y — grid/terraform edits, base/queue records, grown/lost unit records and block-A energy are pass-through of the start image; the HUD is printed text derived from the run state, not the rendered B68 panes; AI ignores human unit positions; RNG/seed is header-only; expansion/combat/diplo remain B59/B65/B61/B57. No box, no /proc, no gdb, no game-binary load.

**B75 (s350, slice P34) — MID-RUN CHECKPOINT/RESUME DETERMINISM: `sim.play --checkpoint <file> --at N` writes the live state at turn N and a resumed run continues byte-identically through turn 50 (`sim/checkpoint.py`, `sim/ai.py` `resume`, `sim/play.py` `--checkpoint/--at/--resume`; s350 lane b44 authors this rung).**

*Definition.* P34 makes the 50-turn headless run interruptible: `python3 -u -m sim.play --new|--sav --turns 50 --seed 137844099 --checkpoint <file> --at N` plays exactly N turns and writes a canonical `smac-sim-checkpoint/1` JSON (schema, mode, seed, turns target, at=N / next_round=N, resolved start save sha16, live `World` state — bases with queue slots/pending/cursor, units, energy/acc/thr/rem/mult/tech/techs — per-faction action counts, accumulated events/econ/research rows, engine (year, cur, tf, human), optional human-slot hook state (ids, storage, pop/box, events), expansion stream metadata (installed/n_ops/earliest), and the prefix observables). `python3 -u -m sim.play ... --resume <file> --turns 50` rebuilds the World from the same pinned start save, validates mode/turns/sav sha16/next_round, restores the checkpoint state into `sim.ai.simulate` (`resume=`), continues rounds N..49, and emits the complete `smac-sim-state/2` trace: its `observables`, `events` and `final` are prefix + continued tail so its sha256[:16] trace digest equals the uninterrupted 50-turn run's digest, byte-for-byte (`blob`). The recorded expansion stream is stateless (keyed by round) and its metadata is verified against the re-derived stream; the human slot is restored from the checkpoint; `--orders-file` is rejected with checkpoint/resume; no /proc, gdb, Wine or game binary.

*Accept (runnable).* `python3 -u -m sim.checkpoint` prints `PASS B75: <n>/<n> gates  digest <hex16>` and writes `evidence/b75_checkpoint.txt`; `python3 -u scripts/b75_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate (NO-OP requires rc=0 + PASS B75 + no red; mutants require rc=1 + no PASS + exact red set). Accept runs both modes (`--new --seed 137844099`, `--sav` pinned m54b_clean) through the real CLI: uninterrupted run vs `--checkpoint --at 20` then `--resume`; two runs each; digests equal, and the checkpoint-resumed trace carries the Tier-A golden parity (SLICE SCORE 30 on the 30 recorded turns, all four fields leading).
Gates: **G0** pins + schema/config (B45 input pins; schema `smac-sim-checkpoint/1`; N=20; both modes); **G1** live state at turn N (checkpoint file written at N: schema/at/next_round/mode/seed/turns/sav sha16; snaps length N; last prefix snapshot turn/observables equal the uninterrupted run's turn N row; engine year 2150+N cur=human tf=0; events prefix == uninterrupted events with turn<N; counts == event-kind tallies; live literals nb 22 / uo 3 / events 140 / slot 3; world bases/units counts and slot state match the uninterrupted state at N); **G2** resume continues byte-identically (uninterrupted digests pinned == the B45/B65/B66 shipped digests; resumed trace digest == uninterrupted digest for both modes, blob equal, 50 observables/events/final equal; x2 runs); **G3** TIER A on the resumed trace (`sim.play.score` resumed observables vs golden rows: SLICE SCORE 30 both modes, div None, leading all-4-field turns == 30, n_bases == GOLDEN_NB and units_ours == GOLDEN_UO 30/30, year 2151..2180; event accounting + human complete/loss rounds preserved across the splice); **G4** checkpoint at other N values (at=1 and at=45 resume to the same digest — the splice is not tuned to N=20); **G5** negative controls (a one-field tamper in the checkpoint's world energy / AI base storage / prefix snapshot changes the resumed digest; wrong mode / wrong sav sha16 / malformed schema / wrong turn target / orders+checkpoint rejected; an unchanged re-serialized checkpoint NO-OP resumes identically); **G6** determinism (checkpoint payload sha256[:16] pinned 9815f0206c5f0a52; two independent checkpoint+resume cycles give identical payload digests, resumed digests and blobs).

*Parity oracle.* `evidence/trace_m289_20261110_071759.jsonl` rows 2-31 via `sim.play.score` / `GOLDEN_NB` / `GOLDEN_UO`, `programs/saves/m54b_clean.SAV`, `sim.play` B45 pins; the uninterrupted 50-turn trace blob is the byte oracle for the resumed trace. No new observable, law or scoring change; `sim.play.SCORE_NEW/SCORE_SAV` pins untouched.

*DECLARED UNMODELED:* checkpoints only the headless `sim.play` loop state (no order-plan `human_hook` state, no in-flight `terraform`/combat/diplo hooks, no UI/netcode state, no save-file image rewrite — the checkpoint is a sim-side JSON, not a `.SAV`); the human slot is restored as the B66 hook object; the recorded expansion schedule is re-derived from the pinned log/trace on resume; RNG/seed remain header-only; turn header `seed`/`turns` are carried, not modeled; no box, /proc, gdb.

**B72 (s350, slice P31) — ORDERS BATCH 2: construction/founding/crawler orders applied to the map + base records, every applied order naming its alpha row and yielding a pinned diff** (`sim/orders2.py`; s350 lane b42 authors this rung). B54 mapped the 9 alpha `#ORDERS` rows to issuance bytes and left the construction/founding surface as record effects UNMODELED; B72 applies that remaining surface to concrete tile/base/unit/energy records. Three record laws, each alpha-cited:
(1) **Construction** = alpha `#TERRAIN` 20 rows (name, land/sea tech, work/cost column `fields[4]`, op text, hotkeys, order byte = mode+4). Issue gates: class 9 Former (NEEDTERRAFORMERS, M54c `f` on Scout Patrol changed nothing); tech capability (alpha row tech: Mag Tube needs Magnets — m40a TECHFAIL HASROAD, m41a unlocked; Condenser needs EcoEng — m42n NOTUNTILTECH; Raise needs EnvEcon — m38a); setter remaps `terrain.remap_issue` (Road on road bit 0x4 -> mode 6; Farm -> Soil Enricher when EcoEng2 + 0x8000; Farm -> Remove Fungus when 0x20 + elev>=4). Issue pay block exists only for Raise/Lower (modes 16/17): dynamic `FUN_004cc7b0` cost = `(|elev-3|+2)^2`, x3 fungal (mask&0x20 & elev>3), /2 faction trait 0x2000; recorded points: cost 9 @elev4 (m35v2), cost 16 + DEBIT 31->15 @elev5 (m38a), next raise @elev6 = 25 > 15 refused (m38). Every other mode skips the whole cost block, zero debit (m39a road energy 15 untouched; m41 magtube 15->15). Execution is B47's ladder: +2 work/round, completion at `2*work_units(mode,tile)`, effect = `(mask & ~MASK_CLR[mode]) | MASK_SET[mode]`, elev +/-1 for 16/17; recorded ladders reused (m39a road mask 0x108002->0x108006 in 2 execs; m41a/b magtube 0x108006->0x10800e in 4; m38 raise elev 5->6 in 12).
(2) **Founding** (key `b`): alpha `#UNITS` row 1 Colony Pod (type 0, plan 8 Colonize, class 8). Founding writes NO order byte and consumes the pod; the base array appends a 304-B record at the pod's own tile (B10 founder `Ledger.found`). Tile gates mirror the live `scripts/smac_play.py founding_gate`: NOTINTRIAD (land/sea vs domain), FUNGUSDANGUS (`mask&0x20` and hi>0x3F), NOTONMONOLITH (`mask&0x2000`), NOTONROCKY (`(b5&0xC0)>0x40` and hi>0x5F), BASETOONEAR (8 ring neighbours 0x6784a0/0x6784c4: mask&1 and owner<8; the standing tile itself is exempt), class!=8 NEEDCOLONISTS. Recorded: trace m54g turn 0 founds (29,42): n_bases 18->19, bases_ours 1->2, energy 69->69 (delta 0), pod consumed; `m54g/prep.json` (28,42) own base + (29,42) gates `[]`; ORDERS §8 (26,42) NOTONROCKY vs (26,43) NEWBASE.
(3) **Supply Crawler Convoy**: alpha `#ORDERS` row 3 Convoy ('O', byte 3) on alpha `#UNITS` row 6 Supply Crawler (type 5, plan 10 == `#PLANS` row 10 Convoy) homed to base b and standing on b's tile: the m53m filter (`plan==10 ∧ order==3 ∧ unit owner==base owner`) feeds scratch 0x8f0c6c/0x8f0c70 which 4e92c0/4e93f0 fold into base record +0xbc (`bc`) and +0xc0 (`c0`) (M53l/M53m live: c6c/c70 0->1 per visit x10, zeroing pair 0x4e8d79/0x8d80). Diff = base bytes +0xbc..+0xbf and +0xc0..+0xc3 each +1; crawler not consumed; no diff for wrong order/plan/tile/owner.

*Accept (runnable).* `python3 -u -m sim.orders2` prints `PASS B72: <n>/<n> gates  digest <hex16>` and writes `evidence/b72_orders2.txt`; `python3 -u scripts/b72_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate.
Gates: **G0** pins + alpha tables (`#TERRAIN` 20 rows name/tech/work/hotkey pinned, `#ORDERS` 9 rows, `#UNITS` rows 1/2/6 plan 8/9/10, `#PLANS` row 10 Convoy, B47 MASK_SET/MASK_CLR/work pins, recorded cost points 9/16/25>15, recorded ladder end-states, trace_m54g found tuple, m53m +1 x10, input sha256[:16] pins); **G1** construction effect table: all 20 alpha rows issued by a Former (byte==mode+4, alpha row name), threshold==2*work_units, completion diff (mask/elev) equals a pinned per-row literal, row-table digest pinned; **G2** issue law: cost formula (9@4,16@5,25@6, fungal x3, trait /2, clamp), raise debits 31->15 at elev5 and refuses 25>15 at elev6, non-pay modes debit 0 (road/farm/mine/sensor/forest/magtube), tech gates refuse Magtube-without-Magnets / Condenser-without-EcoEng / Raise-without-EnvEcon with no byte/energy change, setter remap Road-on-road -> byte 0xa (Mag Tube) + farm remaps, class gate refuses non-Former NEEDTERRAFORMERS; **G3** founding on base/unit records: seed = save ledger 18 bases + 6 human units incl. pod at (29,42) -> apply founding: count 18->19, bases_ours 1->2, record appended x=29 y=42 own4=fac=3, energy 69->69, pod removed, pinned byte-diff of the new record; 5 tile-gate refusals + NEEDCOLONISTS refusal each leave base/unit/energy untouched; **G4** supply crawler Convoy: base record 0 seed values + diff (+0xbc +1, +0xc0 +1) pinned with byte-diff offsets, crawler survives, 4 negative cases (order 0, not on base tile, non-crawler, foreign owner) leave the record unchanged, alpha rows #UNITS 6/#PLANS 10/#ORDERS 3 cited; **G5** batch ledger: every applied action names its alpha row resolving in alpha.json (table/index/name) and has non-empty before/after diff; refuses carry a reason + empty diff; run twice -> identical rows+digest == pinned literal; no-op rival gives empty diffs and a different digest.

*Parity oracle.* `data/alpha.json` `#TERRAIN`/`#ORDERS`/`#UNITS`/`#PLANS`; `evidence/b47_table.txt` + B47 MASK_SET/CLR/work (settled law); `evidence/m35v2_paypicker.json` (cost 9), `evidence/m38a_issue.json` (COST 16, DEBIT new_energy=15), `evidence/m39a_gdb.log` (road mask 0x108002->0x108006, no pay), `evidence/m41a_gdb.log` + `evidence/m41b_gdb.log` (magtube 0x108006->0x10800e), `evidence/trace_m54g_20261025_084554.jsonl` + `evidence/m54g/prep.json` (founding), `evidence/m53m_watch.log` (crawler +1), `programs/saves/m54b_clean.SAV`; inputs sha256[:16]-pinned.
*DECLARED UNMODELED:* road-to/tube-to execution (alpha `#ORDERS` rows 7/8, bytes 0x1b/0x1c stay B54 UNMODELED — issue rows only); crawler branch A tile-yield magnitude beyond the recorded +1 and per-visit vs per-round folding; the cost base-distance/foreign-owner branch (inert for player 3 per M38: base+4 holds a faction id, never player 3); faction trait bit 0x2000 measured only as /2; raise/lower's 5x5/7x7 footprint and re-erosion of neighbours (target tile only, B47 scope); unit class != former/colonist/crawler tables; AI order choice; full-turn counters from trace_m54g (its units_ours 6->6 is the turn, not this rung); RNG/seed. No box, /proc, gdb, game-binary load.
**B71 (s350, slice P30) — SECOND GOLDEN RUNS: a generic recorded-run loader/comparator `sim.goldens` for the other recorded `trace_*.jsonl` runs (`sim/goldens.py`).** B45/B63/B64/B66 pinned and scored ONE golden (m289, start 2150 / 18 bases / 1 human base / 6 human units, 30 turns). Three more recorded `trace_*.jsonl` runs exist from the same scenario (m54b_clean.SAV, human slot 3, `--no-orders`, `load: null`) at later window positions: **m294adv** (`evidence/trace_m294adv_20261110_154305.jsonl`, 37 turns, start 2151 / 18 bases / 1 ours / 6 units, seed 915003633, ends 2188 / 26), **m292** (`evidence/trace_m292_20261110_102754.jsonl`, 26 turns, start 2162 / 19 bases / 1 / 6, seed 533343815, ends 2188 / 27) and **m294** (`evidence/trace_m294_20261110_155118.jsonl`, 24 turns, start 2188 / 26 bases / 1 / 6, seed 1230858161, ends 2212 / 30). This rung adds a GENERIC loader (`load_run(path)` -> header + rows, no tag-specific parsing), a generic row-structure check (turn stamps, year continuity, state_before/state_after continuity, delta keys) and a comparator that scores any recorded run against the modeled timelines of `sim.play` (`--sav` = m54b_clean + B59 recorded expansion + B66 human slot, `--new` = B58 start image + B65 recorded expansion + B66 human slot) over `sim.play.score` (B45; no new scoring law). A recorded run's header start state is ANCHORED to the modeled timeline by its start year: the modeled state at that year is the **matched modeled start**; `n_bases` and `units_ours` deltas vs the recorded header are printed, never required to be 0 (total base count is the scored observable and the runs are windows of games that diverged from the modeled policy before the window). A run whose start year has no modeled state (outside 2150..2212) or whose window leaves the modeled horizon prints `UNMODELED-START` and FAILS the table gate — no silent 0, no unmeasured row.

*Accept (runnable).* `python3 -u -m sim.goldens` prints `PASS B71: <n>/<n> gates  digest <hex16>` and writes `evidence/b71_goldens.txt`; `python3 -u scripts/b71_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate.

*Parity oracle.* The three recorded traces (sha256[:16] pinned: m294adv `d58f76dec2609890`, m292 `c4db56cf3ca9bb7f`, m294 `f2ee36fe5fabb6cf`), their header literals (seed, turns, start year/n_bases/bases_ours/units_ours/player, final year), `sim/play.py` `score`/`trace_obs`/`play` and `sim/play.py` PINS; modeled horizon 62 turns (2150->2212).

*Gates.* **G0** pins: 3 trace sha16 + header literals (tag, seed, turns, load None, `--no-orders`, start state, final year) per run; **G1** header/row structure for every run (rows == turns, turn 0..n-1, year_before = start year + i, year_after +1, row 0 state_before == header state, state_before[i] == state_after[i-1] on the 4 fields, delta keys on those fields == changed fields, runs distinct); **G2** comparator identity per run (self-score == turns/None; a mid-row n_bases +1 diverges at that turn/field with sim = golden+1; a dropped first row diverges at turn 1 field `turn`); **G3** modeled starts: both modeled timelines cover 2151..2212 contiguously from the 2150 / 18 / 1 / 6 / player-3 start; every listed run anchors (matched modeled start = the state at the header start year, pinned state and nb/uo deltas) and the three UNMODELED probes (start year 2213, start year 2149, a window leaving a truncated modeled horizon) each print `UNMODELED-START`, carry score None, and fail the table gate; **G4** score table: measured score + divergence per run == pinned (m294adv 5, div turn 6 n_bases 19 vs 18; m292 0, div turn 1 n_bases 20 vs 21; m294 0, div turn 1 n_bases 23 vs 26), both modes agree, no score None; **G5** artifact blob (schema smac-goldens/1) round-trips and digest == sha256(blob)[:16]; **G6** determinism (second in-process build identical blob/digest; rendered table has 3 run rows and no UNMODELED-START).

*DECLARED UNMODELED:* no new law — the loader/comparator only reports; the modeled start is the existing `sim.play` timeline (no per-run state image is constructed from a recorded header, so a run whose start year the modeled timeline does not cover is `UNMODELED-START`, not modeled); the deltas at the start (n_bases / units_ours) are reported, not explained; score 0 is a measured divergence at turn 1, not an error; other recorded traces (`trace_m292_...102305`, `trace_m294prep...`) are not in the listed set; the runs' own pre-history is not modeled; RNG/seed header-only; no box, no /proc, no gdb, no game-binary load.
**B70 (s350, slice P29) — GOLDEN HORIZON TURN 31-50: BLOCKED — the original is run-to-run non-deterministic (`scripts/b70_probe.py`; s350 lane b43).**
The P29 ask was to record a fresh 50-turn run of the original from the standard start (`programs/saves/m54b_clean.SAV`, 2150 / 18 bases / player 3 / 1 human base / 6 human units) and pin it so turns 1-30 equal the m289 rows and turns 31-50 are new ground. What ran: `m54a_load.py --relaunch` with `SMAC_SAVE` = the clean save (Xvfb :99), then `scripts/smac_play.py --turns 50 --timeout 300 --no-escape 4000 --tag b70 --no-orders --no-verify --verbose`; the trace is committed as `evidence/trace_b70_50t.jsonl` (50 rows 2150->2200, 31,354 B, sha16 `7e9a0c60b2b30c43`, run seed 1610377107, start 2150/18/pl3/1/6). A second fresh launch from the same save with `--turns 8 --tag b70chk` is `evidence/trace_b70_retry_8t.jsonl` (sha16 `c9fb2a5304c06642`, run seed 310993344, same start). Run seeds are random per smac_play launch (header only; no sim observable depends on them).

OUTCOME (BLOCKED): the 50-turn prefix does NOT equal the m289 rows — 10/30 full rows equal; first mismatch 6th turn (year 2156, trace turn 5): b70 `n_bases` 19 vs m289 18; `units_ours` first mismatch 10th turn (year 2160): b70 7 vs m289 6; `year` 30/30, `bases_ours` 30/30. The retry is not a repeat either: vs m289 6/8 rows equal, first mismatch 7th turn (year 2157, trace turn 6): retry 18 vs m289 19; vs b70 5/8 equal, first mismatch 6th turn (year 2156, trace turn 5): retry 18 vs b70 19 — three trajectories from the same save and command. Scoring the sim against the fresh 50-turn trace gives SLICE SCORE 5 in both modes (div turn 6 = 6th turn, year 2156, n_bases sim 18 vs golden 19) while it stays 30/30 vs m289; adopting the fresh trace as the 50-turn golden would drop the maxed scoreboard 30 -> 5. So the P29 spec (30-turn prefix equals m289) cannot pass, and `sim.golden50` is NOT written.

SHIPPED INSTEAD: `scripts/b70_probe.py` -> `PASS B70-PROBE: <n>/<n> gates  digest <hex16>`, writes `evidence/b70_blocked.txt`; `scripts/b70_mutate.py` -> `RUN PASS 7 mutants, NO-OP MU7`. Gates: **G0** pins + trace shape (g50/m289/retry/sav sha16, the three run seeds, 50 rows 2151..2200, starts 2150/18/pl3/1/6); **G1** prefix differs from m289 (10/30 rows; first mismatch 6th turn year 2156 n_bases 19 vs 18; units_ours 10th turn 7 vs 6; year/bases_ours 30/30); **G2** fresh-launch divergence (retry vs m289 6/8 k=7 year 2157 nb 18 vs 19; retry vs b70 5/8 k=6 year 2156 nb 18 vs 19); **G3** score impact (sim 5 both modes vs fresh trace, 30/30 vs m289). No `sim.golden50`, `sim.play.GOLDEN50`/`PINS`/`load_golden50` or `sim.board.build_board50` was added.

*Parity oracle.* `evidence/trace_b70_50t.jsonl`, `evidence/trace_b70_retry_8t.jsonl`, `evidence/trace_m289_20261110_071759.jsonl`, `programs/saves/m54b_clean.SAV` (all sha256[:16]-pinned); `sim.play.score` comparator.

*DECLARED UNMODELED:* the original's run-to-run non-determinism (no seed or state variable to reproduce the m289 trajectory from a fresh launch); the sim's expansion law past the recorded m289 30-turn stream; turns 31-50 of the fresh trace are recorded ground only; no RNG/seed model; no box/proc/gdb inside the rung.

**BLOCKED question (SLICE_QUEUE P29):** The original is run-to-run non-deterministic — a fresh 50-turn run from m54b_clean (`evidence/trace_b70_50t.jsonl`, sha16 7e9a0c60b2b30c43) has only 10/30 rows equal to the m289 prefix (first diff 6th turn year 2156 n_bases 19 vs 18) and a same-save retry diverges at the 6th turn (`evidence/b70_blocked.txt:6-8`); should the 50-turn golden be a fresh independent run (sim re-scores 5 vs it, 30/30 vs m289) or must the horizon be extended from an m289 turn-30 state?

**B79 (s351-b44, slice P38) — DISTRIBUTIONAL PARITY HARNESS: `sim/goldenband.py` computes per turn x field bands (min/max/n) over the recorded runs already in `evidence/` and scores sim in-band vs exact.**

*Definition.* B70 established the original is run-to-run non-deterministic from the same save; B71 scores single recorded runs exactly. B79 replaces the single-point golden with a BAND where the recordings support one: the same-start-family runs — **m289** (`evidence/trace_m289_20261110_071759.jsonl`, 30 turns), **trace_b70_50t** (`evidence/trace_b70_50t.jsonl`, 50 turns) and **trace_b70_retry_8t** (`evidence/trace_b70_retry_8t.jsonl`, 8 turns), all header start 2150 / 18 bases / 1 ours / 6 human units / player 3 — are ALIGNED BY TRACE TURN (0-based row index) and for every turn x field in `sim.play.FIELDS` (`year`, `n_bases`, `bases_ours`, `units_ours`) compute `(min, max, n)` over the band members that have that turn (n=3 turns 0..7, n=2 turns 8..29, n=1 turns 30..49; `trace_b70_retry_8t` ends at turn 7, m289 at turn 29, b70_50t at turn 49). The band over the TWO b70 launches alone is computed and pinned (turns 0..7 n=2: n_bases turns 5..7 [18,19], year/bases_ours/units_ours single-valued). The different-start runs — **m294adv** (start 2151), **m292** (2162), **m294** (2188) — are listed as SEPARATE NON-BANDED rows (tag, sha16, seed, turns, start state, final year) and are NEVER mixed into the band (mixing m294adv at trace turn 0 would already break the band's turn-0 year cell). A field is classified deterministic when every band turn with n>=2 has min==max, run-varying otherwise; per-field deterministic/varying turn counts and turn lists are printed. Sim scoring: `sim.play` `--new` and `--sav` 50-turn observables are scored BOTH exact (B45 `sim.play.score` vs m289, vs b70, vs retry — leading equal turns + first divergence) and IN-BAND (every turn x field within [min,max]); out-of-band cells are listed. A synthetic out-of-band cell (value max+1 / min-1) must be REJECTED at that exact cell.

*Accept (runnable).* `python3 -u -m sim.goldenband` prints `PASS B79: <n>/<n> gates  digest <hex16>` and writes `evidence/b79_goldenband.txt`; `python3 -u scripts/b79_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate. No new box runs, no /proc, no gdb, no game-binary load.

*Parity oracle.* the 6 recorded traces sha256[:16]-pinned (m289 `0af0c4bdce180038` == `sim.play.PINS["golden"]`, b70 `7e9a0c60b2b30c43`, retry `c9fb2a5304c06642`, m294adv `d58f76dec2609890`, m292 `c4db56cf3ca9bb7f`, m294 `f2ee36fe5fabb6cf`); header literals; `sim.play` `FIELDS`/`score`/`trace_obs`/`play` and its B45/B66/B75 digests (`--new 953df090e2ab3b41`, `--sav cacf0e33cf43875d`); `evidence/b70_blocked.txt:6,8` (10/30 rows, first mismatch turn 6 n_bases 19 vs 18; retry vs m289 at turn 7; retry vs b70 at turn 6).

*Gates.* **G0** pins + headers (6 trace sha16; every header tag/seed/turns/load None/--no-orders/start year,n_bases,bases_ours,units_ours,player/final year == pinned; banded set == the 3 start-2150 runs, unbanded set == the 3 different-start runs); **G1** band construction (50 turns; n == 3/2/1 by turn range; pinned key cells; 200 cells; two-b70-launch band computed with its n=2 turns pinned and all 32 n=2 cell triples sha16 `8a2076ec277570fb`-pinned; unbanded rows absent from the band and a mixed construction differs); **G2** determinism classification (year det 30 var 0; bases_ours det 30 var 0; n_bases det 12 var 18 and its var turn list; units_ours det 17 var 13 and its var turn list; n=1 turns excluded); **G3** sim scoring (both modes: distinct digests pinned; exact vs m289 30/None == SLICE SCORE pin; exact vs b70 5 div turn 6 n_bases 18 vs 19; exact vs retry 6 div turn 7 n_bases 19 vs 18; in-band 30/50 turns, 160/200 cells, 40 out cells (n_bases 20, units_ours 20, year 0, bases_ours 0), first out turn 31 n_bases 23 vs [24,24], last out turn 50 units_ours 9 vs [5,5]; two-launch band in-band 8/8 turns, 32/32 cells while exact per launch is 5/8 and 6/8); **G4** synthetic rejection (above-max cell rejected at exact turn/field; below-min rejected; boundary min/max accepted; single-value band accept/reject; one-cell-out synthetic trace fails band verdict with turn/cell count drop; unperturbed control); **G5** artifact blob (`smac-goldenband/1`, band + two-launch band + determinism + sim scoring + 3 separate unbanded rows; canonical JSON round-trip; digest = sha256(blob)[:16] == pinned `858fc50b0870dd2b`); **G6** determinism x2 (second build identical blob/digest == pin; rendered band block sha16 `a9e838858eb79c07` pinned (50 lines, all 4 fields each), two-launch block sha16 `9a51fa8f991cea9d` pinned, 3 unbanded rows listed, no unbanded tag in the band).

*Mutants (Tier A, every V row names its mutant).* `scripts/b79_mutate.py` (in-process, restores all state between mutants): MU1 G0 trace sha pin; MU2 G1 band n defect (+G5/G6 digest pin); MU3 G2 determinism classifier (+G5/G6); MU4 G3 sim scoring/in-band defect (+G5/G6); MU5 G4 synthetic rejection neutered (max+1 accepted); MU6 G5 digest != sha256(blob)/pin (+G6); MU7 G6 second build differs; MU8 G5/G6 artifact table shape (two_launch_band truncated); MU9 NO-OP.

*DECLARED UNMODELED:* no new game law — the band is a summary of recorded runs, not a model of the original's non-determinism (no RNG/seed reproduction; the spread is observed, not predicted); alignment is by trace turn index within the same start family only (different-start runs are listed, never aligned/banded); band turns 30..49 have n=1 (b70 only) so they are recorded single points, not a distribution; n_bases/units_ours variation is not attributed to a cause; `trace_m292_...102305` and `trace_m294prep...` are outside the listed set; no new box runs; no box, /proc, gdb, game-binary load.

**B76 (s351, slice P35) — COMBAT DEPTH: the B52 declared-unmodeled surface as executable arms in `sim/combat.py` + `sim/combat2.py`: the 0x92ae85 domain-weapon x3/2 arm and the 0x0b probe-vs-probe special arms, the SE-morale caller wired into effective morale, the multi-defender stack model with defender pick and defence-in-depth stack loop, artillery/bombard damage, retreat marker, and parity against the B69 recorded live fights.**

*Definition.* B52 modelled the duel law and left six arms DECLARED UNMODELED. B76 closes the ones the committed export and the B69 capture can prove:
(1) **0x92ae85 domain weapon x3/2** — `FUN_005ac310` (shard_015.c:23439-23481): after the psi/probe branches, `iVar2 = abs(weapon strength)`; `if ((&DAT_0092ae85)[chassis(att)*0x90] != '\0' && cVar1 < 'c') iVar2 = (iVar2*3)/2`, then `<<3` when an opponent is present. `0x92ae85` is the alpha `#CHASSIS` row's 6th integer = missile flag (only chassis 8 Missile = 1; `scripts/m53b_costcalc.py` header, M53b live); `cVar1 < 'c'` = weapon strength < 99 excludes the Planet Buster (alpha `#WEAPONS` row 13 strength 99). `chassis` on `UnitType` defaults None so B52/B69 outputs are unchanged.
(2) **0x0b probe special** — `FUN_005ac310` head: attacker weapon-table mode byte (`0x92b952`, alpha `#WEAPONS` col 3) `== 0x0b` AND defender plan (`0x98adb2`, alpha `#PLANS` ordinal) `== 0x0b` (PLANS row 11 Covert Ops) -> return `0x10` (16). `FUN_005ac440` head mirrors it (the armoured unit's weapon mode == 0x0b and the opponent's plan == 0x0b -> 16): probe-vs-probe is 16/16 regardless of the zero strengths.
(3) **SE-morale caller** — `FUN_005ac0a0` non-zero-owner path adds a clamped faction SE dword (`0x94d6b8 + owner*0x20bc`, clamp -4..4, mapped `x<-1 -> x+1`, `x>1 -> x-1`, else `x`) to raw morale byte `0x93329c`, clamps 0..6; psi-weapon units return the raw byte (`weapon strength < 0` arm). The caller `FUN_004fe720/930` adds `+1` when the faction's `#SOCIO` MORALE rating (block +0x25c = `0x94d68c`) is 2 or 3, then clamps 1..6 (param_5!=0). `se_morale_caller` in `sim/combat.py` implements both; ratings come from B38 `sim.socio.Socio.apply`.
(4) **Multi-defender stack** — unit records carry the two linked-list chains at `+48` (`0x9332a8` next) and `+50` (`0x9332aa` prev), stride 52 (`&DAT_009332a8)[i*0x1a]`). `Stack` models head/tail and order; `pick_defender(attacker, stack)` is `FUN_00500b90`: walk prev to head then the next chain, skip air unless the attacker can see them, a probe attacker (plan 0x0b) only engages plan-0x0b defenders, score `((D*remHP/maxHP)//8 - weapon_strength) * (16 if plan<8 or plan==9 else 1)`, keep the highest (last wins ties). `resolve_stack` picks one defender and runs the duel; a dead defender is removed from the stack; the rest stay.
(5) **Artillery/bombard** — `FUN_00502cd0` `param_5 == 1` branch (shard_012.c:32447-32628): walk the defender stack head->next, skip air defenders unless attacker ability bit 0x20 or tile permits, consume movement (`FUN_005acdb0`), recompute A/D (`FUN_004febe0` flag 1), `n = clamp((RULES[2]*A)//(RULES[3]*D) + 1, 1, 999)` (alpha `#RULES` row 2 = 3,2 "artillery fire damage"), draw `rand()%n` (0 if n<=1), cap damage so remaining HP never drops below `maxHP//2` (floor 1), add to the defender damage byte; the attacker takes no damage; dead units are removed. `den = clamp(2*D, 1, 9999999)` and the 1..999 n clamp are both original guards in the branch (`puVar10 < 1 -> 1`, `9999999 < puVar10 -> 0x98967f`, `999 < iVar6 -> 999`; shard_012.c:32474-32486); B52's RULES row 2/3 values are 3/2.
(6) **Retreat** — `COMBATRETREATED` is posted only in the `DAT_00920434 != 0` (netplay) human-defender branch (shard_012.c:33782-33798) when the defender survives; no solo arm exists. `retreat_allowed(...)` encodes exactly that guard (netplay only) and returns the marker; the solo path stays no-retreat (winner/loser only).

*Accept (runnable).* `python3 -u -m sim.combat2` prints `PASS B76: <n>/<n> gates  digest <hex16>` and writes `evidence/b76_combat2.txt`; `python3 -u scripts/b76_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate.
Gates: **G0** pins + alpha rows (WEAPONS 21 / DEFENSES 10 / PLANS 13 / CHASSIS 9 / TRIAD 3; WEAPONS[18] Probe Team mode 11; PLANS[11] Covert Ops; RULES[2] = 3,2; CHASSIS[8] Missile flag col 11 = only 1; WEAPONS[13] strength 99; B69 raw sha16 `0d837676bce64596`; parsed-body anchors for the probe head, the `0x92ae85` x3/2 arm, the SE caller clamp/map and caller rating guard, `FUN_00500b90` stride-`0x1a` prev/next chain walks, the bombard 3/2 multiply/divide/+1/den-and-n guards and COMBATRETREATED); **G1** domain + probe arms: Missile-chassis weapon 12 -> 12*3//2*8 = 144 vs normal 96, strength 99 excluded -> 792, probe-vs-probe weapon 16 and defense 16, probe-vs-nonprobe 0/8, probe-defender vs scout 8, non-probe-mode armor vs covert attacker 8 (direction checks), no-opponent `<<3` skipped, psi no-opponent 3/2 (DAT_0092a2dc/2e8); **G2** SE-morale caller: `se_spread` map table for SE dword -5..5, `(0,0,0,3)` MORALE rating 2 -> +1, rating 4 -> no +1, clamp 1..6 under param_5, psi weapon returns raw; **G3** stack: list order + size, order-sensitive pick (reversed stack picks the other tied unit), probe attacker only picks plan 0x0b, defender pick by strength×health scoring over a 3-unit stack, last-wins tie, dead removal after `resolve_stack`; **G4** bombard arithmetic and stack loop: n for (256,256)=2, (1152,256)=7, (1152,0)=999 clamp, draws 0/1 and 0..6, floor cap `min(draw, remHP-half)` over a 3-unit mixed stack with air skipped, attacker damage unchanged x2; **G5** retreat guard: solo -> False, netplay human defender survives -> True marker COMBATRETREATED, loser -> no retreat marker; **G6** B69 parity: all 47 valid recorded fights replay through the stack wrapper (pick_defender selects the recorded defender, `combat.resolve` reproduces winner/rounds/damage 47/47) with A/D exact counts unchanged (8/47, 17/47) and none of the recorded designs use the probe plan 0x0b or the Missile chassis flag; **G7** determinism x2 and digest; **G8** regress: re-runs `sim.combat.measure()` and `sim.combatrecord.measure()` and pins their digests `2269ba678d88a622` / `5867277359c94474` (both all-green) — the B52/B69 acceptance digests are recomputed live, not quoted.

*Parity oracle.* `data/alpha.json` `#WEAPONS` (row 18 mode 11, row 13 strength 99), `#PLANS` row 11, `#CHASSIS` row 8 (flag col 11), `#RULES` rows 2/3 (3,2) + rows 21..41; `evidence/b69_gdbraw.txt` (sha16 pinned, 47 valid fights / 689 rounds); `evidence/b52_combat.txt` (`2269ba678d88a622`, unchanged); `evidence/b69_combatrecord.txt` (`5867277359c94474`, unchanged); `sim/se.py` B56 + `sim/socio.py` B38 grid. No box, no /proc, no gdb, no game-binary load.

*DECLARED UNMODELED:* modifier trigger truth table (caller still passes `(row, penalty)` rows); the full `FUN_00502cd0` human/AI dialog/message flow and base-capture overrun block; `FUN_005ac0a0`'s probe-plan 0x0b facility/wonder morale branch, faction facility terms (`0x927a68`/`0x927a98`) and ability `0x95da9c`/`0x95da40` morale modifiers; the stack `FUN_00501fc0` cleanup/retreat-move details (retreat is netplay-only marker); `FUN_004febe0` modifier arms beyond B52; missile-chassis trigger other than its alpha flag; PRNG distribution/seed (injected rng); COMBATWIN/LOSS/SURVIVE message posting; second-weapon / air-drop / native branches; no new live capture.
**B80 (s351-b41, slice P39) — MID-RUN SAV SAVE/RELOAD ROUNDTRIP: play N turns, write a `.SAV` from the live World state with the B8 writer, re-parse it field-for-field with `sim.save`, reload from the parsed container alone, and continue to the 50-turn horizon byte-identically to the uninterrupted run (`sim/savemid.py`; s351 lane b41 authors this rung).**

*Definition.* P34/B75 made the headless run interruptible through a sim-side JSON checkpoint. B80 makes the **game's own container** the boundary: `sim.savemid` (`sim/savemidcore.py`) plays N=20 turns of the B44 loop from the pinned modeled start (`--sav` m54b_clean = `--new` B58 start image, sha 74d0f44ab9b9290b; B59 recorded m289 expansion stream + B65 human slot B66), captures the live `World` at the end of round N-1, and composes a mid-run `.SAV` image with `sim.savewriter.build_image` over the mutated live state: header year/cur/tf + unit/base counts, block-A per-faction dwords (energy 0x220, acc 0x3c8, thr 0x3d0, rem 0x3d8, mult 0x274, tech 0x1ac of each 8,380-B faction block), the 304-B base records (x/y/owner/fac/pop/name/storage 0x40/pending 0x4c/10 slots 0x50/d0 0xd0/facilities 0x8c/gross 0xfc/b104 0x104; originals lifted from the start record, founded bases composed from the model), and the 52-B unit records (the live array in live order: surviving originals lifted with x/y/flag/type/owner patched, grown units composed with home -1; the writer gains the additive `unit_records=` whole-array hook so a shrunk/shifted array — pods consumed, loses removed, builds appended — is expressible; existing B8 calls are byte-unchanged). `sim.save.parse` must re-read the image field-for-field (engine from header bytes, six block-A arrays, derived `techs[f] = tech[f] - tech0[f]` read from the start save's block A, every base record's decoded fields + queue slots/pending + d0 + x/y/fac, every unit's x/y/flag/type/owner, and the human `home` +0x2e fields reconstructing the slot's homed/unhomed sets). The reload rebuilds `World`, `Engine` (header year + cur@OFF_CUR + tf bit 2), `techs` and the B66 `HumanSlot` (via `humanparity.save_state` on the mid save) from the parsed container alone, re-installs the round-keyed m289 expansion stream, and continues rounds N..49 through `ai.simulate(..., resume=...)`; the reload-continue body (50 observables, all events, final) must equal the uninterrupted run's, twice.

*Accept (runnable).* `python3 -u -m sim.savemid` prints `PASS B80: <n>/<n> gates  digest <hex16>` (the measured reload-continue digest, not a literal) and writes `evidence/b80_savemid.txt`; `python3 -u scripts/b80_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate.

*Parity oracle.* `programs/saves/m54b_clean.SAV` (sha 74d0f44ab9b9290b), `evidence/trace_m289_20261110_071759.jsonl`, B75 checkpoint boundary literals (N=20: year 2170, nb 22, uo 3, 116 units, events 140), B75/B45 trace body pins, `sim.play.score`/`GOLDEN_NB`/`GOLDEN_UO`, `sim.base.decode` field table, `sim.queue.Queue`, `sim.savewriter` B8 layout, `sim.checkpoint.capture_world`/`capture_run`. No box, /proc, gdb, game binary.

*Gates.* **G0** pins (6 B45 input shas) + config (N=20, 50 turns, modes new/sav, seed 137844099, schema); **G1** boundary live state at N for both modes (live World/engine/slot == uninterrupted turn-20 observables: year 2170 cur 3 tf 0, nb 22, units 116, uo 3, events 140, slot 3 homed; snaps prefix length 20; counts == event-kind tallies; mid image written and differs from start); **G2** `sim.save` re-parses the mid image field-for-field vs the live boundary (header year/counts/own/dims; block-A six arrays + derived techs; every base modeled owner/pop/growth/name/storage/queue/facilities/gross/b104, queue slots/pending, d0, x/y/fac, pass-through c4/d4/e4/f4/b100/b108 lifted from the start record for originals / zero for grown with nonzero original counts 18/18/7/0/3/17 pinned; 116 units = 64 lifted originals incl. 3 lost + 52 grown with x/y/flag/type/owner + home +0x2e equal the live/start home index; image size 246303 == start + 52*49 + 304*4; human home fields = slot homed/unhomed positions; image closes, counts 22/116); **G3** reload decoded from the mid container alone == live boundary state (World bases/queues/arrays including modeled + non-vacuous pass-through base fields, techs, engine from header bytes, rebuilt HumanSlot state storage/pop/box/cc/c0/e0/head/facs and ordered homed/unhomed unit descriptors); **G4** reload-continue == uninterrupted (full 50-turn body: observables/events/final equal both modes, suffix rounds >= N equal, body digest pinned, round-49 faction-7 discover present in both, human completes/losses preserved) x2; **G5** tamper controls on the mid image: no-op rewrite continues to the uninterrupted digest; year+1, block-A energy+1, AI-base storage+100 and human-base storage+100 each change the continued digest (the continuation reads the reloaded container, not the live objects); **G6** determinism: two independent runs give identical body digest, identical mid-image sha pinned, two reload-continues identical; **G7** TIER A on the reload-continue full observables: `sim.play.score` == 30 == SCORE_SAV/SCORE_NEW both modes, div None, nb == GOLDEN_NB and uo == GOLDEN_UO 30/30.

*Mutants (Tier A, every gate names its MU).* `scripts/b80_mutate.py` mutates a copy of `sim/savemid.py` / `sim/savemidcore.py`: MU1 G0 pin; MU2 G1+G2+G3 boundary year +1; MU3 G2+G3+G4+G6+G7 image header year +1; MU4 G2+G3+G4+G6 block-A tech dropped; MU5 G2+G3+G4+G6+G7 base storage zeroed; MU6 G2+G3+G4+G6 grown unit owner 0; MU7 G3+G4+G6 reload `techs` = 0; MU8 G3+G4+G5+G6+G7 reloaded slot storage 0; MU9 G5 tamper no-op; MU10 G6 per-build image salt; MU11 G7 observable reader units_ours 0; MU12 NO-OP. Measured: `RUN PASS 12 mutants, NO-OP MU12` (`evidence/b80_mutate.txt:14`).

*DECLARED UNMODELED:* no new game law — the image carries only the fields the B44 loop reads (the rest of block A, block B, small table, grid, region map, mid sections, unmodeled bytes inside base/unit records stay pass-through from the start image for originals and zero for grown records; the accept prints a `UNMODELED:` line as its witness, `evidence/b80_savemid.txt:4`); the recorded m289 expansion stream is a round-keyed run fixture re-installed at reload (not in the SAV); trace history (prefix snaps/events/econ/research rows, action counts) is not container state and is re-attached at the boundary; `techs` (discovery count) is derived as tech index delta against the start save's block A; unit ids are array positions on reload (renumbered), queue cursor is transient 0 at round boundaries; the human slot's c0/e0/f0/box/cc are lifted from the original human base record (inert over the run); no RNG/seed; no box, /proc, gdb, game-binary load.


**B77 (s351, slice P36) — ORDERS BATCH 3: road-to/tube-to execution (0x1b/0x1c) and the crawler branch-A tile-yield magnitude + per-visit folding law** (`sim/orders3.py`; s351 lane b42 authors this rung). B72 left two laws UNMODELED and this rung closes both, each alpha-row-cited and anchored in `ghidra_out/shard_012.c`:
(1) **Road-to / Tube-to execution** (`FUN_004d8920` issuer, `FUN_004ce710` executor). Issue gates (alpha `#ORDERS` rows 7 Road to `'r'` / 8 Tube to `'t'`): unit type class 9 Former (NEEDTERRAFORMERS), land triad (NOTINTRIAD), the unit's own tile category `*tile & 0xe0 >= 0x60` land (NOTINOCEAN); 0x1c additionally requires tech id 18 `Monopole Magnets` (`DAT_006939a8`/`FUN_005a6cd0`); then the issue writes `+17 = 0x1b|0x1c` and `+20 = base index` (ORDERS.md §4). Execution per round (`FUN_004ce710`, `shard_012.c:1459-1591`): order cleared when the unit's tile is sea or base<0; unit on the target base's tile → order cleared and the message is ROADTODONE (0x1b) / TUBETODONE (else); on a yield-OK tile (`(mask&1)==0` or owner>7) with no road bit (`mask&0x4==0`) → one B47 Road ladder step (alpha `#TERRAIN` row 5, work 1, zero cost, order byte kept); with a road, order 0x1c, no tube bit (`mask&0x8==0`) and Magnets → one B47 Mag Tube ladder step (alpha row 6, work 3, executor remap 5→6, order stays 0x1c); otherwise one path step toward the base (8-dir ring step, `FUN_0058b1b0`/`FUN_00585720`), order cleared when no step. Fungus pre-branch (`mask&0x20` ∧ elev≥2 ∧ lacks tech `DAT_0092a2bc` ∧ has `DAT_00693a28[land]`) issues mode 10 Remove Fungus and keeps the order — both tech ids unnamed, modelled through explicit booleans.
(2) **Crawler branch-A tile-yield magnitude** (`FUN_004e8d60`, `shard_012.c:16749-16963`): the sweep zeroes its 4-int scratch (`0x8f0c6c`, nutrient/mineral/energy/psi = unit `+38` slot) at every sweep; for each unit owned by the base's owner byte whose `+46` home-base index == the current base and whose type plan == 10 (Supply Crawler) with order 3: on a yield-OK tile `scratch[unit+38] += yield(slot, tile)` where slot 0/1/2 = B47 `FUN_004e6960`/`4e6d40`/`4e7070` magnitude for that tile (alpha `#RESOURCEINFO`) and slot 3 = 0 (clears `0x8f0cc8`); `+46 != cur`, unit on the base tile, order 3, `+46 >= 0` → `scratch[unit+38] += 1` (Branch B, `0x4e8e82`). **Folding**: `4e78e0` rebuilds `bc/c0/c4/c8` from the production vector before `4e92c0` adds `scratch[0]` to base `+0xbc`, `4e93f0` adds `scratch[1]` to `+0xc0` and `4eaa10` adds `scratch[2]` to `+0xc4`; `4f5a70` runs two passes per base visit (d64 0 then 1), both rebuilding before adding ⇒ the crawler adds its yield **once per visit**, not per pass and not per block execution (M53n: base 70 `c6c0=1`, rebuild 0→11, `4e934a` new=12, pass2 11→12).

*Accept (runnable).* `python3 -u -m sim.orders3` prints `PASS B77: <n>/<n> gates  digest <hex16>` and writes `evidence/b77_orders3.txt`; `python3 -u scripts/b77_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate.

*Parity oracle.* `data/alpha.json` `#ORDERS` rows 7/8, `#TERRAIN` rows 5/6 (work 1/3), `#RESOURCEINFO`; `ghidra_out/shard_012.c` `FUN_004ce710` (1459-1591), `FUN_004d8920` (6798-6828), `FUN_004e8d60` (16749-16963), `FUN_004e92c0` (16964-17006), `FUN_004e93f0` (17007-17143), `FUN_004eaa10` (17922-18356), `shard_015.c` `FUN_005a6cd0` (20154-20173); recorded live `evidence/m53m_watch.log:30-31` (Branch B `0x4e8e89` +1 ×10, Branch A `0x4e8f3c` ×10) and `evidence/m53n_watch.log:935-956` (base70 visit: sweep c6c0=1, rebuild bc 0→11, BCADD 11, `4e934a` 12) and `:957-976` (pass2 same 11→12); B47 yield law `sim/terrain.py` (`evidence/b47_terrain.txt:11` RESOURCEINFO rows).

*Gates.* **G0** pins: alpha `#ORDERS` rows 7/8 names/hotkeys, `#TERRAIN` rows 5/6 work + Mag Tube tech `Magnets`, tech id 18 `Monopole Magnets`, `#RESOURCEINFO` row 0 Ocean `(1,0,0)`; shard anchors for the issuer/executor/sweep/fold clauses (fn addresses + pinned literal lines 0x1b/0x1c, `ROADTODONE`/`TUBETODONE`, `+0xbc += c6c`, `+0xc0 += c70`, `+0xc4 += c74`, `4e8f35`-class store shapes); recorded m53m/m53n literal counts and sha16 pins; **G1** road-to execution: on a land tile with no road a Former at (4,12) targeting base (6,12): 2 road rounds complete road mask 0x...4 on (4,12), order stays 0x1b, then a move step to (6,12), then arrival clears order with ROADTODONE; sea tile clears order; issue gates NEEDTERRAFORMERS/NOTINTRIAD/NOTINOCEAN leave unit order 0; **G2** tube-to: issuer refuses 0x1c without Magnets (silent), accepts with Magnets; on a roaded tile it builds Mag Tube (mode 5→6, order stays 0x1c, 4 rounds at work 3) and, on a roaded tube tile, walks; **G3** branch-A magnitude: for canonical tiles (ocean, base, forest, monolith, borehole, improved land/sea) `scratch[slot]` equals the B47 yield magnitude, slot 3 gives 0, tile/order/plan predicates negative cases leave scratch 0, Branch B gives +1; **G4** per-visit folding: rebuild(11,7,4)+scratch(1,0,0) → (12,7,4) for one visit; two passes (d64 0→1) give the same (12,7,4) (per-visit, not per-pass); a per-pass accumulation mutant gives 13; base `+0xc4` energy slot folds via `4eaa10`; **G5** batch ledger + determinism: full scripted route-to/tube-to + crawler visit batch run twice gives identical rows, pinned digest, and no-op rival differs.

*DECLARED UNMODELED:* the fungus branch's two tech ids (`0x92a2bc`, `0x693a28[land/sea]`) are unnamed booleans; the pathfinder `FUN_0058b1b0` is reduced to the B54 greedy 8-dir ring step (one step per round, ties lowest dir; no MP-budget multi-step, no cost/terrain weighting); the 0x1b/0x1c issue body's UI chooser (`#ROADTO`/`#TUBETO` pane) and the `DAT_0091b5b4` turn/player gate on the DONE message; the non-live branches (`DAT_00920434`/`0x91c62c`) of the executor; `FUN_004cce50`'s side-effects beyond B47; the crawler special-resource helper `FUN_005831a0` (model takes special=0) and faction-record modifiers; branch-A's type/facility lookup beyond plan==10; the production-vector item scan (`4e78e0`) is supplied as a rebuilt baseline, not recomputed; two-pass gate `[0x985afc]>1` is caller-supplied; AI/UI order choice; RNG/seed. No box, /proc, gdb, game-binary load.
**B78 (s351-b46, slice P37) — CLICK-TO-ORDER SESSION: `sim.session` wires the human turn end to end — uiflow/uiinput clicks -> action codes -> an orders plan (change a base build + move a unit) -> `sim.playcli` apply -> HUD redraw (`sim/session.py`, `sim/playcli.py` optional `human_hook` pass-through).**

*Definition.* A scripted 3-turn human session on the B68/B74 UI: `sim.session` starts a fresh `sim.uiflow.UI` over `script_parsed.json` + `alpha.json`, walks the B68 17-step new-game plan through `sim.uiinput.resolve` (every click must resolve to exactly one region; setup ends at INGAME_HUD, faction 2 UNIV, `ui.hud` turn 1 year 2101), then runs a scripted 3-turn click sequence. On the HUD the clickable surface is the B68 HUD widgets (route action codes `GOTO:`/`TERMINAL:` from uiinput) plus a DECLARED session order-chip strip (`SESSION_CHIPS`, three fixed rects on the 800x600 screen; the B68 HUD model has no unit/base widgets): clicking a chip emits an action code `CMD:BUILD:<item>` or `CMD:MOVE:<unit>:<x>,<y>`. `sim.session.dispatch(action, turn)` turns action codes into plan entries ONLY for `CMD:` codes: `CMD:BUILD:<item>` -> a build entry `{turn, base:<human base>, item}`; `CMD:MOVE:<unit>:<x>,<y>` -> a `smac-order-plan/1` entry `{turn, unit, order:"move_to", dest}`; navigation/terminal action codes produce no plan entry (counted). The session script: turn 1 chip BUILD item 3 (Scout Patrol) + LABS/cancel + TURN COMPLETE/ok/ok; turn 2 chip MOVE unit 0 -> (34,42) + ENERGY/cancel + TURN COMPLETE/ok/ok; turn 3 COMM/cancel + TURN COMPLETE/ok/ok. The resulting plan is applied through `sim.playcli.play_state(plan, turns=3, human_hook=...)`: `SessionOrders` (a `sim.orderplay.HumanOrders` subclass) applies the build entry at the human press via the B11 queue law (`row_click(0); insert(item); clear_cursor()`, M69/M70) on the human base `University Base` (28,42) and records a `human_build` event (slots/pending before-after); the move executes through B67 `sim.orders` (`move_to` 0x18). The applied `smac-playcli-state/1` per-turn HUD rows then drive a HUD redraw: `ui.hud = {turn, year, energy}` from each per-turn row is rendered with the B68 `sim.hud.render_hud_screen(..., "INGAME_HUD_T2")` to an 800x600 PNG per turn, and the final HUD equals the run's `hud`.

*Accept (runnable).* `python3 -u -m sim.session` prints `PASS B78: <n>/<n> gates  digest <hex16>` and writes `evidence/b78_session.txt` (gate rows), `evidence/b78_session_transcript.txt` (click/action/plan transcript) and `evidence/b78_session_t1.png` .. `b78_session_t3.png`. `python3 -u scripts/b78_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named killer per gate.

*Parity oracle.* `script_parsed.json` (1357 panes) + `sim/uiflow.py` models/ROUTES/HUD_ROUTES, `sim/uiinput.py` resolve/region_table, `sim/uiwalk.PLAN` (17-step walk), `sim/hud.py` render_hud_screen, `evidence/b74_uiinput.txt` region pins, `evidence/b73_playcli.txt` (no-plan B66 pin `953df090e2ab3b41`), `evidence/b67_orderplay.txt` move law (cid0 hops -> (34,42) in 3 MP steps), `data/alpha.json` #UNITS row 3 Scout Patrol / #ORDERS move_to 0x18, `programs/saves/m54b_clean.SAV` (sha 74d0f44ab9b9290b). No box, no /proc, no gdb, no game-binary load.

*Gates.* **G0** pins (save/map/rules/golden shas, panes 1357, B74 region-table sha, session chip table sha + 3 chips, plan schema, playcli schema); **G1** setup walk: 17/17 clicks resolve to one region through uiinput, action codes == route-derived, final INGAME_HUD faction 2 UNIV, `ui.hud` turn 1 year 2101; **G2** 3-turn click script: every click OK with pinned region+action-code row sequence (3 turns x 5-6 steps), `CMD:BUILD:3` at UI turn 1 and `CMD:MOVE:0:34,42` at UI turn 2, navigation clicks yield only GOTO/TERMINAL codes, 3 turn boundaries (`TERMINAL:INGAME_HUD` from FINISHINGTURN), final `ui.hud` turn 4 year 2104; off-pane click rejected and emits no plan entry; **G3** action codes -> plan -> playcli apply: the dispatched plan (2 entries: build turn 0 item 3, order turn 1 unit 0 move_to (34,42)) equals the pinned plan sha16 and carries no nav codes; `play_state` gives `smac-playcli-state/1` 3 turns with trace_digest pinned; human events = 1 `human_build` + 1 `human_order` + `human_exec` move hops to (34,42); build event slots `[2,0..]` -> `[3,2,0..]` pending 0->1 for `University Base`; final human unit cid0 at (34,42); **G4** HUD redraw: 3 PNGs 800x600, one per per-turn row, per-turn HUD (turn/year/energy) triples == state per_turn rows, pinned PNG sha16s, per-turn PNGs distinct, final HUD == state `hud`, a changed-energy control render differs (PNG reads state); **G5** determinism x2: two in-process sessions give identical transcript, plan, state blob and PNG bytes and the pinned digest; **G6** negatives: unknown/nav action codes produce zero plan entries, clicking a chip outside INGAME_HUD is refused (no order), duplicate build item is refused by the B11 queue law (recorded `duplicate: true`, state unchanged).

*DECLARED UNMODELED:* the session order-chip strip is a declared fixture (B68 HUD has no unit/base widgets; real map tile clicks and base-screen/`PRODQUEUE` navigation are unmodeled); base-build change only writes the queue head via the B11 insert law — the human base is not visited by the production loop so no completion occurs; the human is idle except plan orders (B66/B67 laws); HUD redraw is the B68 `INGAME_HUD_T2` composite from decoded Icons.pcx, not a new UI law; no save-file image; diplomacy/combat/expansion remain B57/B61/B59; RNG/seed header-only. No box, no /proc, no gdb, no game-binary load.


**B81 (s351-b43, slice P29) — 50-TURN GOLDEN MODE: a pinned fresh independent 50-turn trace as the SECONDARY golden alongside the primary m289 30-turn scoreboard (`sim/golden50.py`, `sim/golden50core.py`; s351 lane b43 authors this rung).**

*Definition.* P29-ANS (`docs/golden-policy.md`) measured that the original's two RNGs are re-seeded from `timeGetTime()` at every scene load and neither state is in the `.SAV`, so a fresh 50-turn run is an independent sample, not an extension of m289. B81 makes that policy executable: `evidence/trace_b70_50t.jsonl` (sha16 `7e9a0c60b2b30c43`, 50 rows, header start 2150/18/pl3/1/6, seed field 1610377107 is the harness run seed only) is pinned as the **secondary** golden; the primary scoreboard stays m289 (30 turns, `sim/play.py` `SCORE_NEW` / `SCORE_SAV` = 30). `sim.golden50core` holds the pure loader (`load_trace50`), row-structure check (`check_rows`), per-turn observable extraction (`obs_of`), the comparator calls through `sim.play.score` (no new scoring law: `sim_score` for the 50-turn golden, `primary_score` for m289), the m289-prefix-vs-50t comparison and the report builder. `sim.golden50` prints the per-turn table (turn, year, golden vs sim `n_bases`/`bases_ours`/`units_ours` for both modes), the measured scores and the 5 gates, reports the 50-turn score as **reported-not-ratcheted** (policy `ratchet: null`) and writes a canonical `smac-golden50/1` artifact blob + digest (digest and byte length pinned by the gates). Turns 31-50 of the trace are the recorded new ground: they take part in the reported leading score (never ratcheted, no separate target pin) and are never written to the primary pins.

*Accept (runnable).* `python3 -u -m sim.golden50` prints `PASS B81: <n>/<n> gates  digest <hex16>` and writes `evidence/b81_golden50.txt`; `python3 -u scripts/b81_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate.

*Parity oracle.* `evidence/trace_b70_50t.jsonl` (sha16 `7e9a0c60b2b30c43`), `evidence/trace_m289_20261110_071759.jsonl` (sha16 `0af0c4bdce180038`, `sim/play.py:PINS["golden"]`), `sim/play.py` `load_golden`/`golden_obs`/`trace_obs`/`score`/`play`/`SCORE_NEW`/`SCORE_SAV`, `evidence/b70_blocked.txt:5-10`, `docs/golden-policy.md:60-93`. No box, no /proc, no gdb, no game-binary load.

*Gates.* **G0** pins: trace_b70_50t sha16 `7e9a0c60b2b30c43`; header tag b70, seed 1610377107, turns 50, load None, `--no-orders` in argv, start state 2150/18/pl3/1/6; 50 rows, turn stamps 0..49, `year_before` 2150..2199, `year_after` 2151..2200, state continuity and delta keys, 0 violations; m289 pin `0af0c4bdce180038` unchanged (30 rows, turns 0..29, years 2150..2180, n_bases continuity); comparator field set == pinned four-field window (`year`, `n_bases`, `bases_ours`, `units_ours`); **G1** comparator identity: `score(50t, 50t) == 50` with div None; a one-cell perturbation at each of the four fields stops the score at that turn and names the field; a dropped first row is a turn 1 `turn`-field divergence (never a silent re-alignment); an extra trailing row does not raise the score past the golden length; **G2** measured secondary scores: sim `--new` and `--sav` vs the 50-turn golden both == 5 with divergence `{turn 6, field n_bases, sim 18, golden 19}` (year 2156) and the two modes agree on all four comparator fields at every turn; the m289 prefix vs the same trace: leading score 5, 10/30 rows equal, first mismatch turn 6, recorded as NOT a prefix-preserving extension (`prefix_superset` false); the 20 tail rows (turns 31-50, years 2181..2200) are recorded new ground: included in the reported leading score, no separate target pin; **G3** primary anchors + no ratchet: fresh `sim.play --new`/`--sav` through the primary default entry (trace digests `953df090e2ab3b41` / `cacf0e33cf43875d`) score 30/30 vs m289 (div None), `SCORE_NEW == SCORE_SAV == 30` before and after the golden-50 report, the two B81 modules contain 0 textual `SCORE_` pin assignments (static guard) and the runtime pins are unchanged, artifact policy carries `ratchet: null`; **G4** determinism + artifact: two independent builds (fresh trace loads + fresh sim runs) give the identical canonical blob with digest == `sha256(blob)[:16]` == pinned `37f295086f36d554`, byte length == pinned 15,914, and the blob parses back to the pinned shape (schema `smac-golden50/1`, fields, pins, 50 golden rows, scores == measured, window tail 20, row 0 golden 18/1/6, row 50 32/1/5, m289 prefix rows 1-30 only, ratchet null).

*Mutants (Tier A, every gate names its MU).* `scripts/b81_mutate.py` (in-process patches, B79 style): MU1 G0+G4 pin `GOLDEN50["sha16"]` zeroed (the artifact carries the pin, so the pinned digest moves too); MU2 G1 `perturb` is a no-op copy; MU3 G2+G4 `sim_score` truncates the modeled observables to `[1:]` (divergence moves to turn 1; the scores in the artifact move the pinned digest); MU4 G3+G4 `primary_score` truncates the modeled timeline to 25 turns; MU5 G4 `digest_of` salted with `id(table)` (build digest != sha256(blob) and two builds disagree); MU6 NO-OP.

*DECLARED UNMODELED:* seed-controlled deterministic replay (would pin `timeGetTime` at the ABI seed sites, `docs/golden-policy.md:74-77`); the distribution band across same-start-family launches (P38/B79 `sim.goldenband` owns it; no field is expected to equal another run's); no separate target pin for turns 31-50 (the recorded new-ground rows participate only in the reported leading score); no RNG consumption order is modeled in sim.

**B84 (s352-p0, slice P42) — BANDWORK: `sim/bandwork.py` classifies every sim-vs-golden divergence cell over the B79 same-start band as in-band (within the recorded min..max, RNG-plausible) or out-of-band (model gap), emits the per-field determinism map, and ranks the out-of-band worklist.**

*Definition.* B79 (`sim.goldenband`, digest `858fc50b0870dd2b`) computes per-turn x field bands `[min, max, n]` over the three same-start recordings (m289 30t, b70 50t, retry 8t: n=3 turns 0..7, n=2 turns 8..29, n=1 turns 30..49) and reports in-band counts. B84 turns that into an explicit divergence classification **recomputed from the B79 artifact blob** (the canonical `smac-goldenband/1` JSON: its `band`, `determinism`, `fields`, `n_turns`, `band_tags` and `sim` digests, digest re-verified against the pin): for both `sim.play` modes (`new`, `sav`) and every turn x field cell, using ONLY the blob's `[lo,hi,n]` cell and the sim observable `v`:
- **agreement** — `lo == hi == v`: the sim matches every banded recording at that cell;
- **in-band divergence (RNG-plausible)** — `lo <= v <= hi` and `lo < hi`: the sim differs from at least one recording but lies inside the recorded spread;
- **out-of-band divergence (model gap)** — `v < lo` or `v > hi`: the sim is outside every recording, with direction (above max / below min) and the gap size `|v - nearest boundary|`.
The three classes partition all 200 cells per mode. **Determinism map** (from the blob's `determinism`): per field `year`, `n_bases`, `bases_ours`, `units_ours` — deterministic (identical across all banded runs on every n>=2 turn) vs run-varying, with det/var/n=1 turn counts and the varying turn list; `year` and `bases_ours` are the deterministic fields, `n_bases` and `units_ours` run-varying. **Ranked out-of-band worklist**: contiguous out-of-band runs per field are grouped into gaps (field, first/last turn, cell count, direction, first/last cell, max gap, total gap) ranked by total gap desc, cell count desc, first turn asc, field (deterministic total order), each named by the owned field's model gap.

*Accept (runnable).* `python3 -u -m sim.bandwork` prints `PASS B84: <n>/<n> gates  digest <hex16>` and writes `evidence/b84_bandwork.txt`; `python3 -u scripts/b84_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate. A synthetic out-of-band cell makes the classification gate fail (the classifier's "in-band clean" verdict flips to not-clean and the synthetic cell appears in the out-of-band list at its exact turn/field). No box, no `/proc`, no gdb, no game-binary load.

*Parity oracle.* the B79 artifact (`sim.goldenband.build_table`/`blob_of`/`digest_of`, digest pinned `858fc50b0870dd2b`, band 50 turns, 200 cells, sum n 352, n profile 3/2/1, determinism pins, sim digests `--new 953df090e2ab3b41` / `--sav cacf0e33cf43875d`); the 6 sha16-pinned recorded traces via `sim.goldenband.RUNS`; `sim.play` `FIELDS`/`play`/`trace_obs`.

*Gates.* **G0** B79 blob pins + integrity (recomputed blob digest == `858fc50b0870dd2b`, parses to schema `smac-goldenband/1`, 50 band turns, n profile 3/2/1, 200 cells, sum n 352, min<=max, determinism + sim digests pinned new `953df090e2ab3b41` / sav `cacf0e33cf43875d`); **G1** classification partition + counts (per mode: 200 cells = 129 agreement + 31 in-band divergence + 40 out-of-band; by field: year 50/0/0, bases_ours 50/0/0, n_bases 12/18/20, units_ours 17/13/20; in-band divergence turns pinned per field; out-of-band turns 31..50, leading in-band 30 turns, in_band_clean False; first out t31 n_bases 23 vs [24,24] below gap 1, last out t50 units_ours 9 vs [5,5] above gap 4; new/sav identical); **G2** determinism map (from blob determinism: year/bases_ours deterministic det 30/0 n1 20; n_bases 12/18 var turns [6,7,8,10,11,12,13,14,19,20,21,22,23,24,25,26,27,30]; units_ours 17/13 var turns [10,11,12,16,17,19,20,21,22,23,28,29,30]; cross-check: in-band divergence turns == varying turns exactly, deterministic fields agree 50/50, every out-of-band cell equals an independent re-derivation from the blob band + sim value on a run-varying field); **G3** ranked out-of-band worklist (2 gaps: #1 n_bases t31..50 20 cells below gap 79 max 9, #2 units_ours t31..50 20 cells above gap 57 max 4; worklist sha16 `7a76f59f496edeee`, rendered sha16 `63797243e4ea2e0d`; strictly descending total_gap); **G4** synthetic rejection (above-max t6 n_bases 20 and below-min t10 units_ours 5 classified out-of-band with direction+gap at exact cell; boundary min/max in-band divergence; single-value year 2151 agreement / 2152 out-of-band above gap 1; clean synthetic trace in-band-clean out 0 -> one flipped out-of-band cell makes the verdict fail out 1 / in_band_clean False at its exact cell); **G5** artifact blob (schema `smac-bandwork/1`, 15,338 B; determinism map + modes new/sav counts/by_field/31 in-band cells/40 out-of-band cells/out turns + worklist 2 gaps + 8 probes; canonical JSON round-trip; digest = sha256(blob)[:16] == pinned `34c1de2152ea57ee`); **G6** determinism x2 (second in-process build identical blob/digest == pin; rendered classification block 4 lines sha16 `091dd604042cbfa1` and worklist block 2 lines sha16 `63797243e4ea2e0d` pinned; no unbanded tag in either block).

*Mutants (Tier A, every V row names its mutant).* `scripts/b84_mutate.py` -> `RUN PASS 7 mutants, NO-OP MU8` (`evidence/b84_mutate.txt:8`): MU1 G0 (returned B79 digest zeroed); MU2 G1+G5+G6 (classify counts.in_band one lower); MU3 G2+G5+G6 (determinism_map n_bases reported deterministic 30/0); MU4 G3+G5+G6 (worklist ranking reversed); MU5 G4+G5+G6 (classify drops value==hi+1 from out-of-band -> probes stop rejecting; probes in artifact move digest); MU6 G5+G6 (digest salted with id(table)); MU7 G6 (second build_b79 perturbs blob band turn-0 year hi+1); MU8 NO-OP control.

*DECLARED UNMODELED:* no new game law — the classification is a reading of the B79 recorded band, not a model of the original's non-determinism (no RNG/seed reproduction, no probability assigned to the spread; "RNG-plausible" means only `min <= v <= max`); turns 30..49 have n=1 (single recorded b70 point), so an out-of-band cell there is a gap vs one recording, not a distributional outlier; the ranking orders gaps by size/turn, not by causal depth or implementation cost; the determinism map is a property of the three recordings only; no box, `/proc`, gdb, game-binary load.

**B85 (s352-b42, slice P43) — COMBAT BATCH 3: the B76 unmodeled surface — base-capture overrun (`FUN_00502cd0`), stack cleanup / retreat-move details (`FUN_00501fc0`), probe-plan 0x0b + facility terms (`FUN_005ac0a0`), and the COMBATWIN/LOSS/SURVIVE/RETREATED message posting** (`sim/combat3.py`; s352 lane b42 authors this rung).

*Definition.* Four byte-anchored laws over the committed Ghidra export (`ghidra_out/shard_012.c`, `shard_015.c`, `shard_009.c`) and `data/alpha.json`, no box and no binary load:
(1) **Morale (`FUN_005ac0a0`, `shard_015.c:23327-23436`)**. Probe-plan 0x0b branch (design plan byte `0x98adb2 == '\v'` = alpha `#PLANS` row 11 Covert Ops): owner 0 -> native fallback `FUN_004fe5b0` (global `DAT_00985afc` thresholds 45/90/170/250/329 -> 0,1,2,3,4,6, +1 when faction `0x94d608` nonzero, +1 unit flags `0x100`, +1 unit type 10, +`(word_flags>>3)&3`, clamp 0..6); owner>0 -> `v = clamp(faction dword 0x94d6c8, 0, 3)`, +2 when the current base (`DAT_00985bb4`) owner equals owner, +1 per entry i<89 in the table `0x92fdb0 .. 0x930cfc` stride 0x2c whose byte0 `& 2` and `FUN_005a6cd0(i, owner)` (dwords +0x24/+0x28 >= -1 with the `-1` guard, byte `0x985c1c[i]` bit owner) hold; `m = unit morale byte 0x93329c + v`; `m<=1 -> 2`, `m<7 -> m`, else 6. Non-probe branch: early exit when unit type < 0x40 and the 16-byte tier table `0x92b950` row (armor byte) first char < 0 -> raw morale; then `se_spread` (0x94d6b8 clamp -4..4, <-1 +1, >1 -1), += negative `0x927a68` faction dword, home base (`unit+0x2e`) >=0 and facility bitmap bit `0x95da9c` byte0 `& 4` (FUN_00507410(2)) halves a negative x (C trunc toward zero), += positive `0x927a68`, `0x927a98 & 0x8000` floors a negative x to 0, `param_2 != 0` and home>=0 and base flags word `0x95da40 & 2` and no `0x8000` trait -> x-1 clamp 0..6; return clamp(morale+x, 0, 6).
(2) **`FUN_00501fc0` stack cleanup (`shard_012.c:31273-31355`)**. Every call increments casualty counter `0x94e084[type + owner*0x105e]`. **Unit capture** (returns 0, unit kept): dying design plan == 12 ('\f'), winner owner != 0, winner design mode table `0x92ae85` entry == 0, and (attacker tile byte `& 0xe0` > 0x5f OR winner has ability id 8 via `FUN_005a6330` OR winner word_flags `& 0x20`) -> owner := winner owner; damage 0; flags dword `&= 0xfcffbdff`; faction counters `0x94dc84` old -1 / new +1; unit moved to winner (x,y) via `FUN_005ab320`; p3 += 1. Word-flags `& 0x20` with p6 >= 0 increments `0x94f4a4[p6*0x82f]`. **Retreat-move**: flags dword `& 0x800000`, winner >= 0, and `DAT_00985ab8 & 0x40000 == 0` -> home base (`unit+0x2e`) else nearest base of winner owner by the game max-((a+b>>1)-min+1>>1) distance (`FUN_004e3700`); if a base exists: `0x95da40[base] |= 0x40000`, faction dword `0x94d430 |= 0x1000`, `DAT_0099aa20 = 0`, message args 6/7 set to the winner owner (`FUN_00626634(6)`/`(7)`), `FUN_0051d3f0(6, base, 1, 0)`. **Native score**: unit owner 0, winner owner != 0, p4 given -> p4 += (morale3(unit)+1)*10. p2 += 1; return 1 (dead).
(3) **Base-capture overrun (`FUN_00502cd0`, `shard_012.c:33681-33771`)**. Target-tile base (`FUN_004e34f0(param_3,param_4)`, >=0) after an attacker win: base flags dword `0x95da40 |= 8`. Fast terrain at the attacker tile (`& 0xe0` < 0x60) or a sparse base (`FUN_0059a3e0 != 0` and pop < 2) or protected facility bits 0x10/0x20 skips the pop hit; otherwise pop > 1 -> pop -= 1 (reserve byte `0x95da1b`), pop == 1 -> base destroyed (`FUN_004e4e10` sets owner 0xff, clears the 8 ring tiles, `FUN_004738f0(1)`). Then: visible-owner auto-state `FUN_004e5ae0(base,0)`; nerve gas (`local_44 != 0`) halves population `loss = (pop+1)//2; pop -= loss`, a base-kind base stays at pop >= 1, pop < 1 destroys the base; else `FUN_005a2ae0(base, owner)`; human-visible displaces (`FUN_00502680`); both owners non-zero sets the council state `FUN_0047fa90(attacker owner, defender owner)`.
(4) **Messages** (`FUN_00483470` posting, strings `shard_012.c:33287,33458,33513,33798`): posted only when the human is present (`DAT_00920434 != 0`) and the defender owner equals the human (`local_8 == DAT_0091b5b4`). Both alive -> `COMBATSURVIVE` (return 0); no retreat (`local_74 == 0`) and defender wins (`param_2 == 0`) -> `COMBATWIN`; no retreat and attacker wins -> `COMBATLOSS`; retreated (`local_74 == 1`) -> `COMBATRETREATED`. The 6 message args are always (0 defender design name, 1 defender unit name, 2 attacker faction name, 3 attacker design name, 4 attacker unit name, 5 target base name via `FUN_004e37f0`).

*Accept (runnable).* `python3 -u -m sim.combat3` prints `PASS B85: <n>/<n> gates  digest <hex16>` and writes `evidence/b85_combat3.txt`; `python3 -u scripts/b85_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate.

*Parity oracle.* `data/alpha.json` `#PLANS` row 11 Covert Ops, `#MORALE` 7 levels, `#FACILITIES` 71 rows; `ghidra_out/shard_015.c` `FUN_005ac0a0` (23327-23436), `FUN_005a6cd0` (20154-20174), `shard_012.c` `FUN_00501fc0` (31273-31355), `FUN_004fe5b0` (29519-29544), `FUN_00502cd0` (31732-34019; overrun 33681-33771, messages 33287/33458/33513/33798), `FUN_0047fa90` (`shard_009.c:2483-2528`); B69 47-fight capture (`evidence/b69_gdbraw.txt` sha16 `0d837676bce64596`); existing rungs B52 `2269ba678d88a622`, B69 `5867277359c94474`, B76 `e7b2e22816a2750a`.

*Gates.* **G0** pins + alpha rows (PLANS 13 row 11 Covert Ops, MORALE 7, FACILITIES 71, WEAPONS 21, DEFENSES 10, PROBE mode 11) + shard anchors for all four laws + B69 sha16; **G1** probe-plan 0x0b morale branch: faction field clamp 0..3, current-base owner +2, enabled/owned wonder count with the 0x92fdd4/0x92fdd8 prerequisite arms, floor 2 / cap 6, owner-0 native fallback thresholds+boni; **G2** non-probe facility terms: early tier exit, se_spread, negative/positive `0x927a68`, home-base facility bit halve with C trunc (-3 -> -1), `0x927a98` 0x8000 floor, base-flag `& 2` -1, clamp 0/6; **G3** `FUN_00501fc0` cleanup: casualty counter, capture gate arms + transfer/move/flags/damage/counters/p3/return 0, denied captures return 1, 0x94f4a4 counter, native score (10*(morale3+1)), p2; **G4** retreat-move branch: 0x800000 flag, home-base vs nearest-base metric, base flags |= 0x40000, faction |= 0x1000, notify(6,base,1,0), gated off by winner<0 or `DAT_00985ab8 & 0x40000`, no-base case; **G5** base-capture overrun: flags |= 8 always, fast-terrain/sparse/protected skip, pop>1 decrement, pop==1 destroy (owner 0xff, 8 tiles), nerve-gas `(pop+1)//2` on even/odd pops, base-kind floor 1, destroy at 0, no-nerve-gas unchanged; **G6** message matrix + 6-arg template + human-present/defender-human gating; **G7** determinism (two in-process measurements equal rows + digest); **G8** live re-measure B52 `2269ba678d88a622`, B69 `5867277359c94474`, B76 `e7b2e22816a2750a` unchanged.

*DECLARED UNMODELED:* message string formatting/unit-name rendering beyond the 6-arg template; the dialog/HUD flow around the messages; the faction facility dwords (`0x927a68`, `0x927a98`, `0x94d6c8`, `0x94d608`) and the 89-entry facility/wonder table + `0x985c1c` ownership mask are caller-supplied inputs (runtime save values not decoded here); `FUN_0047fa90` council state beyond the call condition; the 8-direction retreat tile chooser (`local_74 == 1` scan, `shard_012.c:32880-32930`); base-destroy residue (`FUN_004e4e10`, `FUN_00582fc0` 8-tile clear) modeled as owner 0xff + 8 tiles only; ability/mode lookup tables (`FUN_005a6330`, `0x92ae85`) are explicit booleans; PRNG/seed; no box, /proc, gdb, game-binary load.

**B83 (s352-b44, slice P41) — THE ORIGINAL'S RNG LAW: both clock-seeded LCGs byte-anchored, their srand/reseed + `timeGetTime()` seed flow, and the live-probe numbers reproduced (`sim/rng.py`; s352 lane b44 authors this rung).**

*Definition.* P29-ANS (`docs/golden-policy.md`, `evidence/p29_rng.txt`) measured that the original's randomness comes from two LCGs re-seeded from `timeGetTime()` at scene entry and neither state is in the `.SAV`. B83 makes that law executable in `sim.rng`: (1) **CRT `_rand`** (0x64c6f0, `ghidra_out/shard_023.c:213-220`): state in the per-thread block, `state = state*0x343fd + 0x269ec3` (mod 2^32), return `(state >> 16) & 0x7fff`; `srand` FUN_0064c6e0 (`shard_023.c:195-202`) sets the block dword to its argument; default state 1 (`shard_023.c:4795-4800`); "Reseed to %d" wrapper FUN_00530510 (`shard_013.c:20521-20528`) logs then srands. (2) **Game LCG at `ds:0x999fa0`** (FUN_00625a0f, `shard_020.c:15694-15708`): `state = state*0x19660d + 0x3c6ef35f`, then `((state & 0xffff)*(hi-lo) >> 16) + lo` with the two bounds swapped when `hi < lo`; step-only FUN_00625a89 (`shard_021.c:1-10`), seed setter FUN_00625ad4 -> FUN_006259da (`shard_021.c:13-18`, `shard_020.c:15677-15690`: XOR swap, net state = arg, returns the old state), state reader FUN_00625ae7 returns `DAT_00999fa0` (`shard_021.c:20-28`), draw wrapper FUN_00625af1 (`shard_021.c:31-38`). (3) **Seed flow**: FUN_005804a0 (`shard_014.c:25938-25941`) does `timeGetTime() -> FUN_00530510` (CRT srand) then a second `timeGetTime() -> FUN_00625ad4` (LCG state); called at new-game FUN_00522850 (`shard_013.c:12763`) and load/scene sites (`shard_014.c:25092,25554,25665,26008`); the LCG is re-seeded from the clock after world-climate adjust (`shard_015.c:26568-26569`); decision paths bracket a draw with clock reseeds (`shard_015.c:6817-6824, 7490-7493`); `DAT_0092a380 = LCG draw(0,0x7fff) + 1` (`shard_012.c:11710-11711, 11769-11770`) and is passed to the CRT `srand` via FUN_00530510 (`shard_013.c:12539`). Both LCGs have modular inverses (LCG inv 0xfee058c5, CRT inv 0xb9b33155 mod 2^32) so the seed state can be recovered by stepping back. The live probe (`evidence/p29_rng.txt:50-54`) is reproduced: HUD states 3613281997 / 2381211618 invert in 6 steps to clock states 3882359551 / 3882405436 ms, 35,879 / 40,864 ms before the HUD reads, and stepping forward 6 times returns the HUD state.

*Accept (runnable).* `python3 -u -m sim.rng` prints `PASS B83: <n>/<n> gates  digest <hex16>` and writes `evidence/b83_rng.txt`; `python3 -u scripts/b83_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate.

*Parity oracle.* `ghidra_out/shard_023.c:195-202,213-220,4795-4800`, `shard_020.c:15677-15690,15694-15708`, `shard_021.c:1-10,13-18,20-28,31-38`, `shard_014.c:25938-25941` + callers `shard_013.c:12763`, `shard_014.c:25092,25554,25665,26008`, `shard_015.c:26568-26569,6817-6824,7490-7493`, `shard_012.c:11710-11711,11769-11770`, `shard_013.c:12539,20521-20528`; live probe `evidence/p29_rng.txt:50-54`; policy `docs/golden-policy.md:20-45,74-77`; `SAVE_FORMAT.md:103-127` (neither state is in the save). No box, no /proc, no gdb, no game-binary load.

*Gates.* **G0** byte anchors: the gate reads those exact ranges (`shard_023.c:195-202,213-220,4795-4800`, `shard_020.c:15677-15690,15694-15708`, `shard_021.c:1-10,13-18,20-28,31-38`) and every one carries the literal constants/formulas (`_rand` `* 0x343fd + 0x269ec3`, `>> 0x10 & 0x7fff`, srand write `+ 0x14`, default `= 1`; LCG `* 0x19660d + 0x3c6ef35f`, return `((*in_ECX & 0xffff) * (param_2 - param_1) >> 0x10) + param_1`, swap, XOR-swap seed, wrappers, `DAT_00999fa0`) and the module constants equal the parsed byte values; **G1** CRT `_rand` vectors: default state 1 -> 41/18467/6334; seeds 0, 12345, 0xffffffff, 0xdeadbeef x3 outputs and wrapped states from the byte formula (expected computed in the gate from literal byte constants); srand sets the state exactly; output in 0..0x7fff; CRT inverse step returns the seed; **G2** game LCG vectors: step vectors from seed 1 / 0 / 0x12345678 / 0xffffffff / 0x999fa0, draw `(lo,hi)` on the updated state's low 16 bits for ranges incl. swap `hi<lo`, lo==hi, `(0,0x10000)` == low16; step-only wrapper; seed setter returns old state; inverse step/forward roundtrip over vectors and 20 states, n=6; **G3** `timeGetTime` seed flow: FUN_005804a0 reads the clock twice in order (first -> CRT state, second -> LCG state) on an injected clock script; two seeds give different states; climate reseed sets LCG state from the clock; `DAT_0092a380` == LCG draw(0,0x7fff)+1 in 1..0x8000 and re-srands the CRT to it; the decision bracket seeds -> draws -> reseeds from the clock (**observed decompiled call-sequence only**: seed call -> draw call -> timeGetTime -> seed call at `shard_015.c:6817-6824, 7490-7493`; no measured arguments); the FUN_00530510 wrapper is read whole (`shard_013.c:20521-20528`, incl. its declaration and `Reseed to %d` call); **G4** live-probe parity: parse `evidence/p29_rng.txt:50-54`, states 3613281997/2381211618 with uptime 3882395430/3882446300 and `+3s same`, the step count itself parsed from the evidence line (`(\d+) inverse steps` = 6) then that many inverse steps -> 3882359551/3882405436 == printed inversion, 35,879 / 40,864 ms before the HUD, forward same count returns the state, two loads differ; **G5** golden policy + save-span: `docs/golden-policy.md` words both RNGs clock-seeded and neither in `.SAV`, `DECLARED UNMODELED` seed replay; `SAVE_FORMAT.md:103-127` parsed spans computed with 52*n / 304*m where n/m are read from `evidence/p29_rng.txt:43` (119, 37) -> unit span end 0x934aa4, base span end 0x960600; neither 0x999fa0 nor 0x92a380 is covered; static token guard: `sim/rng.py`/`sim/rngcore.py` carry no forbidden tokens; **G6** determinism + artifact: canonical `smac-rng/1` blob (CRT/LCG vectors, probe results, seed-flow trace) built twice independently has the same digest == `sha256(blob)[:16]` == pinned digest and byte length, and parses back to the pinned shape with every subsection key set and count checked (5 CRTs x3 steps, 5 LCG seeds x3, 35 draws, 2 probe loads x15 keys, 5 seed-flow sections).

*Mutants (Tier A, every gate names its MU).* `scripts/b83_mutate.py` (in-process patches, B81 style): MU1 G0+G1+G6 (`CRT_MUL` 0x343ff); MU2 G1+G6 (`CrtRand.rand` no step/mask); MU3 G2+G3+G6 (`lcg_draw` high 16 bits); MU4 G3+G6 (seed order swapped); MU5 G2+G4+G6 (`lcg_inverse` CRT inverse); MU6 G5 (policy doc loses DECLARED UNMODELED); MU7 G6 (digest salted); MU8 G5 (empty save-span table); MU9 G5 (forbidden token in rngcore source); MU10 NO-OP. Measured: `RUN PASS 9 mutants, NO-OP MU10` (`evidence/b83_mutate.txt:11`).

*DECLARED UNMODELED:* the exact argument registers at the two decision-path `FUN_00625ad4()` calls (decompiler shows no visible argument at `shard_015.c:6818,6824,7490,7493`; `decision_draw` models the observed call sequence with an injected clock, not measured draw arguments); the CRT TLS block address and per-thread lookup (FUN_00651cb0/FUN_00651c90); the non-seed callers and side effects of FUN_005804a0 (`param_1` branches, log strings); `DAT_0092a380`'s other uses (`shard_012.c:11746-11747,13701`, `shard_013.c:8179`); RNG consumption order and distribution parity of any game decision (the two streams are laws, not a replay); seed-controlled replay (P40/B82 `sim.seedpin` owns the box recording); no box, /proc, gdb, game-binary load.

**B86 (s352-b41, slice P44) — MOVEMENT PATHFINDER LAW: the real `FUN_0058b1b0` cost-field pathfinder with movement-point costs, multi-step rounds, zone-of-control/base-entry weights and the terrain cost rows from alpha (`sim/pathfindcore.py`, `sim/pathfind.py`).** B77 declared `FUN_0058b1b0` reduced to a greedy 8-dir ring step (one step/round, no MP multi-step, no cost weights); this rung puts the decoded routine in `sim/`.

*Definition.* `sim.pathfindcore` ports the decoded clauses of `FUN_0058b1b0` (shard_015.c:3710-4496, 5,844 B) and its helpers `FUN_00584640` (terrain movement cost, shard_014.c:29127-29217, 786 B), `FUN_005832b0` (road/improvement bonus, shard_014.c:28046-28080, 264 B), `FUN_0058aff0` (near-base probe, shard_015.c:3652-3707, 443 B) and `FUN_0058c890` (caller, shard_015.c:4499-4687, 1,384 B) over a 44-B record terrain grid (`record = (W/2)*y + (x>>1)`, stride 0x2c, `DAT_00692184 = W/2`; `cat = byte0 & 0xe0`, owner nibble byte2&0xf, region byte3, presence byte4, class5 byte5, owner-faction byte7, mask dword +8). The Dijkstra-style cost field keeps an integer cost per tile record, initialises the destination to 1, relaxes the 8 ring neighbours (0x6784a0/0x6784c4) with `cost = 16*mp + 8 + prev` (downhill -1, road +scale, flag 0x10 fungus +6*scale), records the start-tile cost as the bound, and the tail picks the start-degree direction by `min(2*cost + (dir&1))` with the `last_dir ^ 4` reverse penalty `scale*20`. Multi-step rounds execute the returned direction at B25's 3 MP/step, 6 MP/round (two steps a round) until arrival or no direction. Terrain costs: alpha `#RULES`[0]=3 MP/tile scale; road-to-road 1 MP, mag-tube/base-to-base 0 MP, forest/rough 2*scale, forest+rough 3*scale, fungus cost+2*scale; sea special tile 3*scale. Zone of control and base entry use the decoded weights: owner ZOC 100/500/2500 and 1000/2500, friendly-ring 100/500/2500, base entry +1000/+3000, each doubled per adjacent foreign base.

*Accept (runnable).* `python3 -u -m sim.pathfind` prints `PASS B86: <n>/<n> gates  digest <hex16>` and writes `evidence/b86_pathfind.txt`; `python3 -u scripts/b86_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate.

*Parity oracle.* `ghidra_out/shard_015.c:3652-4496,4499-4687` + `shard_014.c:28046-28080,29127-29217` (the decoded routine and its helper bodies, anchored by exact clauses); `data/alpha.json` `#RULES`[0]=3, `#TERRAIN` rows 5 Road / 6 Mag Tube / 10-11 Fungus; `programs/saves/m54b_clean.SAV` (sha16 74d0f44ab9b9290b) real terrain grid; `sim/units.py` STEP_MP 3 / MP_PER_TURN 6 / RING table; B25/B54 recorded movement economy; B77 `sim.orders3` digest 603e23280967a1e3 unchanged.

*Gates.* **G0** alpha rows + decoded-body anchors inside pinned shard line ranges (45 anchors; cost formula, downhill, road/fungus terms, ZOC 100/500/2500, base-entry 1000/3000, reverse penalty, tail key, ring tables, helper arms, half-width stride, save sha); **G1** `FUN_00584640` terrain-cost table (plain 3, water 3, land->water 3, sea special 9, road 1, tube/base 0, forest/rough 6, forest+rough 9, fungus 9) with a pinned digest; **G2** cost-field parity: FIFO label-correcting port vs an independent priority-queue Dijkstra reference over the same step law on a synthetic grid (0 mismatches), multi-step round path 2 steps/round at B25 3 MP/step 6 MP/round (terrain cost is the route weight, not the spend), wrap seam, parity-mismatch destination never arrives (steps>0, never reaches dest), reverse penalty, road corridor preference, pinned field/path digest; **G3** real m54b_clean grid: cost field vs priority-queue reference on 3 destinations (0 mismatches), multi-step route from the human unit tile (28,42), arrival/wrap/parity invariants, pinned route digest; **G4** ZOC/base-entry weights: owner-class 100/500/2500/1000, base entry +1000/+3000 (and flag-off control), adjacent-base doubling, friendly-ring 100/500/2500, end-to-end cost_field base-entry route check, flag 0x1 uniform and 0x8 clamp; **G5** determinism x2 (same rows + digest, PASS printed, evidence written); **G6** regression: `sim.orders3.measure()` all-green and live digest == shipped artifact digest 603e23280967a1e3; B47 terrain cost rows still match alpha.

*Mutants (Tier A, every V row names its MU).* `scripts/b86_mutate.py`: MU1 G0 anchor pin; MU2 G1 cost table; MU3 G2 heap parity + digest; MU4 G3 real-grid route/digest; MU5 G4 base-entry weight; MU6 G4 ZOC weight; MU7 G5 determinism; MU8 G6 regression pin; MU9 NO-OP.

*DECLARED UNMODELED:* plan-specific colonize/terraform friendly-zone branch (`local_24`/`local_34`/`local_38`) is modeled only at the explicit 100/500/2500 constants and not the full caller flag matrix; flags 0x200/0x400/0x800/0x1000/0x2000 and the `param_5` type-0 rewrite; passability flags 0x2/0x4 not exercised; per-terrain MP spend in execution (round_walk uses B25's measured 3 MP/step, 6 MP/round; terrain cost is the pathfinder route weight); the exact FIFO queue wrap at capacity beyond the bounded start cutoff (port stops at start bound); the relation-bit derivation beyond the caller-supplied relation bit table; AI order choice; UI chooser; RNG/seed. No box, /proc, gdb, game-binary load.
**B87 (s352-b46, slice P45) — META-DIALOG FLOW: the original's turn-advance interruptions as a state machine (`sim/metaflow.py`; s352 lane b46 authors this rung).**

*Definition.* `scripts/smac_play.py`'s turn driver is a classifier `classify()` -> one of 15 screen kinds (`hud, confirm, dialog, base, movie, unknown, comm, help, dest-chooser, name-pane, artwork-close, quit-prompt, title, loaded-game, cdrom`) plus the `handle_pane` geometry routes (`vote, council, hive`), each answered by a different handler (confirm-after-press dialog: select the "Yes, end the turn." row `(400,196)` then the OK bar at `(400, y+26)` -> `(400,222)`; message-bar OK clicks: comm midpoint y~347, dest-chooser OK y~162, help EXIT bar; unknown panes: a clean-HUD `unknown` frame gets the blind TURN COMPLETE click at `(650,410)` ONLY in OUR phase with no modal bars, otherwise — our-phase `unknown` with a modal bar or without HUD chrome, or any unrouted kind — it is REJECTED; AI-phase `hud/dialog/unknown/base` frames never click TURN COMPLETE and are answered by the driver's AI-phase gate (`dialog`/`unknown` Return, `base` Escape, `hud` wait); `title` stops the driver; `quit-prompt` is Escape only — OK exits the game). `sim.metaflow.MetaFlow` is that routing as an explicit state machine: states `HUD_OUR, WAIT_CONFIRM, AI_PHASE, STOP, REJECTED`; `ROUTES[kind] = (handler, semantics)` covers every `classify()` literal, `PANE_ROUTES[pane] = (handler, semantics)` the three panes; `step(frame)` takes a frame `{kind, phase, modal_bars, hud_chrome, pane?, bars?, yes_y, flipped}` and returns a deterministic action `{kind: press|click|key|keys|stop|wait|reject, target, note, select?}`; the transcript row records `target` AND `select` (a confirm row carries its Yes-row click `(400,196)` alongside the OK click `(400,222)`); `run_session(script)` drives a scripted 5-turn session (each turn ends with `flipped: true`; year 2101->2106). The scripted session exercises: T1 `hud` press -> `confirm` (confirm-after-press) -> flip; T2 `hud` press -> `comm` OK click -> `dialog` Return -> `confirm` -> flip; T3 `hud` press -> `movie` (no bar: Return) -> `quit-prompt` (Escape, never OK) -> `help` EXIT click -> flip; T4 `hud` press -> `base` Escape -> `dest-chooser` OK y162 -> `artwork-close` red CLOSE click -> flip; T5 AI-phase `hud`/`dialog`/`unknown` (no press) -> `name-pane` Return -> `unknown` clean-HUD (blind TURN BTN press) -> `confirm` -> flip.

*Accept (runnable).* `python3 -u -m sim.metaflow` prints `PASS B87: <n>/<n> gates  digest <hex16>` and writes `evidence/b87_metaflow.txt` (+ `evidence/b87_metaflow_transcript.txt`); `python3 -u scripts/b87_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named killer per gate.

*Parity oracle.* `scripts/smac_play.py`: `classify` (367-447) kind literals, `TURN_BTN = (650, 410)` (:33), `HUD_BLIND_S = 25.0` (:1998), `is_confirm` (:323), `answer_confirm` (:525, `click((400, y)); click((400, y + 26))`), `find_yes_row` default 196 (:512-522), `answer_loaded_game` (:533, fallback `(290, 391)`), `answer_help_page` (:642, EXIT bar), `answer_communication` (:657, y~347 midpoint), `answer_dest_chooser` (:795, OK y~162), `close_bar` (:343, red bar bottom-right), `handle_pane` (:918), driver loop routes (:1659-1880) incl. AI-phase gate (:1667-1717), confirm-after-press (:1796-1804), unknown blind-HUD (:1843-1872), quit-prompt Escape (:1718-1723), title stop (:1724-1726); recorded traces `evidence/trace_20261020_160616.jsonl` (turns 0-2 handled `["hud","confirm-after-press"]`) and the handled-label histogram over `evidence/trace_*.jsonl`. No box, no /proc, no gdb, no game-binary load.

*Gates.* **G0** pins: `classify()` return literals parsed from `scripts/smac_play.py` == the `ROUTES` key set (15); anchors parsed from the driver source: `TURN_BTN == (650,410)`, `HUD_BLIND_S == 25.0`, `find_yes_row` default 196, the `(400, y + 26)` OK offset, handler `def` names exist, `title` route is a stop and `quit-prompt` route is Escape only; recorded-trace evidence: turns 0-2 of the 20261020_160616 trace handled `hud`+`confirm-after-press`, and the scan of `evidence/trace_*.jsonl` requires the 12 handled labels `{hud, confirm-after-press, unknown, dialog, base, movie, close-bar, artwork-close, comm, help, quit-prompt, hive-bribe}` and finds 24 distinct handled labels (>=12); **G1** every interruption kind routed: 23 checks over every classify kind, the 3 pane routes and the AI-phase gate — `hud` our-phase -> press TURN BTN (650,410) + WAIT_CONFIRM, `confirm` -> select Yes row (400,196) + OK click (400,222) + WAIT_CONFIRM, `dialog`/`name-pane`/`cdrom` -> Return, `base` -> Escape, `movie` no-bar -> Return / bottom-bar -> click bar (400,587), `comm` -> click (400,347), `help` -> click EXIT (525,344), `dest-chooser` -> OK (497,162), `artwork-close` -> (690,577), `quit-prompt` -> Escape (never OK), `loaded-game` -> (290,391), `title` -> STOP with no key/click, `unknown` clean-HUD our-phase -> blind TURN BTN (650,410), AI-phase `hud` -> wait / `dialog`+`unknown` -> Return / `base` -> Escape (no press), pane routes vote -> (310,495) / council -> (393,495) / hive -> Escape+Return, every click inside 800x600; **G2** unknown pane rejected: our-phase `unknown` with a modal bar present, `unknown` without HUD chrome, or any unrouted kind (`"bogus"`) returns `reject` with state REJECTED and no click/key target; injecting the unknown-with-bars frame mid-session (turn 3) stops the session with no year advance and the rejected turn named (year 2103); **G3** scripted 5-turn session: the pinned frame script advances 5 turns (years 2101..2106), every frame produces the pinned action signature (per-turn list pinned, confirm rows carry `sel:400,196`), every click inside 800x600, no TURN COMPLETE press during the 3 AI-phase frames, confirm-after-press answered at (400,222) with select (400,196), 5 presses (one per turn); **G4** coverage: the set of kinds exercised by the session equals `SESSION_KINDS` (12), the `ROUTES` split is `SESSION_KINDS | {title, loaded-game, cdrom}` (15), `PANE_ROUTES` has 3 entries; **G5** determinism x2: two in-process runs give identical transcript, actions and digest == `sha256(transcript)[:16]` == pinned, and the control (a machine with `pressed` forced true) does not re-click.

*Mutants (Tier B, one named killer per claim + NO-OP).* `scripts/b87_mutate.py` (in-process patches): MU1 G0 `ROUTES["title"]` handler pin wrong; MU2 G1 `loaded-game` route waits instead of clicking OK; MU3 G2 unknown-with-bars routed to blind click; MU4 G1 vote pane click centre (400,495) not YEA (310,495); MU5 G3+G5 T1 confirm-after-press frame dropped; MU6 G4 `SESSION_KINDS` drops `help`; MU7 G5 `trans_text` salted with `id`; MU8 NO-OP; MU9 G0+G1+G4 `ROUTES` drops `cdrom` (kind-set equality, cdrom route, partition); MU10 G1+G3+G5 `hud` press at (651,410); MU11 G1+G3+G5 confirm OK offset +27 (400,223); MU12 G1+G3+G5 `comm` click (400,348); MU13 G2 `unknown` no-chrome blind-clicked; MU14 G2 unrouted `bogus` kind returns wait not reject; MU15 G1+G4 `PANE_ROUTES` drops `hive`.

*DECLARED UNMODELED:* OCR text / `classify()` itself (frames are supplied as already-classified kind + boolean flags); pixel geometry (bar finder `pane_bars`, `close_bar` colour test, `chooser_buttons` bar centres) is represented by measured coordinates, not recomputed; timing/grace windows (`HUD_BLIND_S`, `last_esc`/`last_press` gates, `time.sleep`) are modelled only as "pressed once per turn" and the blind-HUD gate, not as wall-clock; the per-turn game state (year flip) is a scripted fixture, not a rules simulation; the order step (`order_step_in_loop`), memory state reads (`state()`/`cur_player` verified phase) are caller-supplied flags; movie/Escape grace fallback after 20 s; help-bar detection beyond the EXIT click; RNG/seed. No box, no /proc, no gdb, no game-binary load.
**B82 (s346-b43, slice P40) — SEED-CONTROLLED RECORDING HARNESS: pin the original's clock seeds at the seed sites so a recorded trace is reproducible — two fresh forced-seed recordings from m54b_clean are EQUAL row-for-row, the box-read RNG states are printed, and `sim.seedpin` gates the pinned traces + reports sim's exact score against them (`sim/seedpin.py`, `sim/seedpincore.py`; s346 lane b43 authors this rung).**

*Definition.* P29-ANS/B81 measured that the original's RNGs are seeded from `timeGetTime()` at scene load and at the seed sites (`FUN_005804a0` = `ghidra_out/shard_014.c:25938-25941`: `timeGetTime() -> FUN_00530510` (CRT srand) then `timeGetTime() -> FUN_00625ad4` (game LCG 0x999fa0); `shard_015.c:26568-26569` climate LCG reseed; `shard_015.c:6817-6824` and `:7490-7493` post-draw LCG reseeds), and neither RNG state is in the `.SAV`. B82 pins them on the live box (n100, Wine + gdb): a gdb hook breaks at each seed site's post-`timeGetTime` instruction (`0x5804b6`, `0x5804c1`, `0x5b0a01`, `0x5907f5`, `0x591051`) and sets `$eax` to a fixed clock value `FORCED_CLOCK` (0x12345678 = 305419896 ms) before the seed wrapper consumes it; the committed hook script `evidence/b82_hook.gdb` (sha16 `6ed3e3bffa37d518`) is gated: it breaks at all 8 hook addresses (5 seed-post-call + 3 memory-read: `0x5804c7`, `0x5b0a07`, `0x64c6ee`) and its state prints dereference process memory (`*(unsigned int*)($eax+0x14)` at the `0x64c6ee` store for `CRT_SRAND`; `*(unsigned int*)0x999fa0` for `LCG_INIT`/`LCG_CLIMATE`), not the forced `$eax` echo; the box log reads the resulting states from the process (`CRT_SRAND` at `0x64c6ee` = `*(ptd+0x14)` == the forced value; `LCG_INIT` at `0x5804c7` = `*(0x999fa0)` == the forced value). Two independent sessions (fresh launch + early gdb attach + `m54a_load.py` LOAD m54b_clean + `smac_play.py --turns 30 --no-orders --no-verify`) record `evidence/trace_b82a.jsonl` and `evidence/trace_b82b.jsonl` and their gdb logs are committed as `evidence/b82_gdb_a.log` / `evidence/b82_gdb_b.log` (SHA_GDB pins). Row comparison normalizes out wall-clock `t`/`dt` and the header's pid/seed/tag/argv; `seedpin` asserts the two recordings are equal row-for-row on the game-state keys (turn/year_before/year_after/state_before/state_after/delta/advanced/moves/moves_verified; wall-clock `t`/`dt` and the OCR/timing harness fields `handled`/`screens` are recorded but **declared harness artifacts excluded from the equality**, counted in the report) and pins EACH trace file by sha16 (the file byte digest is pinned; the equal-rows assertion is over the normalized rows). The module also reports `sim.play`'s exact score vs the forced-seed trace in both modes using the B45 comparator (`sim.play.score`; no new scoring law) — reported as the measured determinism-golden score, never ratcheted into SCORE_NEW/SCORE_SAV.

*Accept (runnable).* `python3 -u -m sim.seedpin` prints `PASS B82: <n>/<n> gates  digest <hex16>` and writes `evidence/b82_seedpin.txt`; `python3 -u scripts/b82_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate. No box, /proc, gdb or game-binary load in the accept (the box capture is a committed evidence artifact).

*Parity oracle.* `evidence/b82_hook.gdb` (the committed gdb hook script), `evidence/b82_gdb_a.log` + `evidence/b82_gdb_b.log` (the committed box gdb logs: forced clock, `CRT_SRAND` state, `LCG_INIT`/`LCG_CLIMATE` states, breakpoint addresses, site hit lines), the two committed traces `evidence/trace_b82a.jsonl` / `evidence/trace_b82b.jsonl` (sha16 pinned), `evidence/p29_rng.txt` (the seed-site addresses/LIVE facts), `ghidra_out/shard_014.c:25938-25941`, `shard_015.c:26568-26569,6817-6824,7490-7493`, `docs/golden-policy.md:74-77`, `sim/play.py` `score`/`play`/`trace_obs`/`PINS`.

*Gates.* **G0** pins: hook script sha16 `6ed3e3bffa37d518` and its 8 exact `break *0x...` addresses + the two memory-read expressions; forced clock value in the gdb raw log == 305419896 and the mandatory site hits present; each log's `Breakpoint N at 0xADDR` set == the hook addresses; CRT srand state read at the box == forced clock and LCG 0x999fa0 state read at the box == forced clock (parsed from the committed raw log lines, both must be present — two equal traces without the seeded-state print is NOT a pass); both trace sha16 pins, full header start (year 2150, year_start 2100, year_limit 2600, turn_no 0, player/cur_player 3, mask 65288, mode/turn flags 0, sema 0, n_bases 18, bases_ours 1, units_ours 6), argv `--no-orders --no-verify --turns 30`, 30 rows each, years 2151..2180; **G1** normalized row equality: run A vs run B game-state rows equal row-for-row (NORM_KEYS: turn/year_before/year_after/state_before/state_after/delta/advanced/moves/moves_verified), 30/30 rows, 0 mismatches, two independent sessions (distinct harness seeds + pids), and the same comparator flags a synthetic `state_after` one-cell perturbation; **G2** comparator identity (through the `score_obs` comparator binding): score(trace A vs itself) == 30, one-cell perturbation at each of the four fields stops the score at that turn, a dropped row is a turn-field divergence, an extra trailing row cannot raise the score; **G3** measured sim score: `sim.play --new` and `--sav` exact score vs the pinned forced-seed trace (measured 6/30 both modes, divergence turn 7 n_bases 19 vs 18), reported not ratcheted; `SCORE_NEW`/`SCORE_SAV` == 30 and m289 stays 30/30 both modes; **G4** determinism: two independent builds give the identical canonical `smac-seedpin/1` blob digest == `sha256(blob)[:16]` == pinned literal, byte length pinned; the artifact stores the observed gdb-log digests (not only the pin constants) so the blob fingerprint covers the raw evidence.

*Mutants (Tier A, every gate names its MU).* `scripts/b82_mutate.py` (in-process patches, B81 style): MU1 G0+G4 forced-clock constant changed; MU2 G0+G4 CRT/LCG state reads zeroed; MU3 G0+G4 trace sha16 pin zeroed; MU4 G1 `compare_rows` blinded to `state_after` (the synthetic probe reddens G1); MU5 G2 `perturb` made a copy; MU6 G3+G4 `sim_score` truncated to `[1:]`; MU7 G4 digest salted; MU8 G2 `score_obs` returns `(0, None)` on a short observed list (the dropped-row probe reddens G2); MU9 NO-OP.

*DECLARED UNMODELED:* the forced-seed trace is a new deterministic original sample (its trajectory is NOT m289 and not the b70 50t sample; sim scores 6/30 against it, a reported measurement, never ratcheted); only the named `timeGetTime` seed sites are forced (the site hooks 5804b6/5804c1/5b0a01 fired in both sessions; 5907f5/591051 were installed but recorded 0 hits across the 30 turns; non-seed clock reads for UI timing/log stamps are untouched; the conditional `shard_015.c:11109` srand path is not forced and was not observed); wall-clock `t`/`dt` and OCR/timing harness fields `handled`/`screens` are recorded but excluded from row equality (they differ between two runs of the same deterministic trajectory); no RNG consumption order is modeled in sim; the harness does not model the game's RNG law (B83 owns `sim.rng`); no box in the accept.

**B91 (s353-p0, slice P49) — CAMPAIGN BOARD v2: every pinned golden side-by-side in one command (`sim/board2.py`; s353 lane p0 authors this rung).**

*Definition.* `sim.board2` loads the four pinned recorded traces — primary m289 30t (`evidence/trace_m289_20261110_071759.jsonl`, sha16 `0af0c4bdce180038`), secondary b70 50t (`evidence/trace_b70_50t.jsonl`, sha16 `7e9a0c60b2b30c43`), and the two B82 forced-seed 30t traces (`evidence/trace_b82a.jsonl` sha16 `e4bf6767cc3168ec`, `evidence/trace_b82b.jsonl` sha16 `f31ddcfcd3f649be`) — runs the modeled `sim.play` timeline once per mode (`new`, `sav`, 50 turns), and prints one table entry per golden: exact score and first divergence per mode from the B45 comparator `sim.play.score` over the pinned four fields (`year`, `n_bases`, `bases_ours`, `units_ours`), plus the B84 band-classification summary recomputed live through `sim.bandwork` (B79 blob 858fc50b0870dd2b: agreement / in-band / out-of-band counts, first/last out-of-band cells, ranked out-of-band worklist). No new scoring law and no new golden: every number is recomputed from the comparator over the pinned trace files; primary m289 stays 30/30, the 50t and forced-seed scores are reported, never ratcheted.

*Accept (runnable).* `python3 -u -m sim.board2` prints `PASS B91: <n>/<n> gates  digest <hex16>` and writes `evidence/b91_board2.txt`; `python3 -u scripts/b91_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>` (writes `evidence/b91_mutate.txt`).

*Parity oracle.* The four pinned traces above (sha16 checked against `sim.goldenband.RUNS`, `sim.golden50core`, `sim.seedpincore`), the B45 comparator `sim.play.score` + `sim.play.FIELDS`, the pinned measured scores (`sim.golden50core.SIM50`/`M289`, `sim.seedpin.SIM_FORCED`, `sim.play.SCORE_NEW/SAV`), and the B84 artifact recomputed via `sim.bandwork.build_b79`/`classify`/`worklist` (B79 digest pin `858fc50b0870dd2b`, B84 pins `CLS_PINS`/`WORK_PINS`).

*Gates.* **G0** golden pins + trace structure: four trace files sha16 == pins, headers tags/seeds/turns (m289 30/137844099, b70 50/1610377107, b82a 30/1018183755, b82b 30/327814152), row counts, start 2150/18/pl3/1/6, year/continuity structure; **G1** side-by-side board recomputed: for each golden x mode score/div from `sim.play.score` == pinned measured values (m289 30/None both; b70 5/turn 6 n_bases 18 vs 19 both; b82a+b82b 6/turn 7 n_bases 19 vs 18 both) and new/sav observables equal; **G2** comparator identity + synthetic rejection (score(g,g)==n on a 50-turn board with varying bases_ours 1,2,3; one-cell +1 at each field stops at that turn and names the field, drop/extra row rules); **G3** B84 band summary recomputed live: blob digest pin, counts agreement 129 / in-band 31 / out-of-band 40 both modes, first out t31 n_bases 23 vs [24,24] below gap 1, last out t50 units_ours 9 vs [5,5] above gap 4, leading in-band 30, worklist #1 n_bases gap 79 / #2 units_ours gap 57; **G4** scoreboard policy: m289 30/30 primary intact, SCORE_NEW/SCORE_SAV stay 30, no SCORE_ pin assignment in the B91 modules (static guard), b70/forced scores reported not ratcheted; **G5** determinism + artifact: two fresh builds give the identical board and digest = sha256(rendered board block)[:16] pinned, txt printed shape matches board (one block per golden per mode, one band summary with len(MODES)+2 detail lines), accept writes `evidence/b91_board2.txt` then re-reads it and re-hashes the persisted block, failing on mismatch.

*Mutants (Tier A, every gate names its MU).* `scripts/b91_mutate.py` (in-process patches, B84 style): MU1 G0 golden sha pin zeroed; MU2 G1+G5 score/div wrapper shifted; MU3 G2 comparator wrapper drops bases_ours; MU4 G3+G5 band summary wrapper shifts counts; MU5 G4 policy ratchet changed; MU6 G5 second build perturbed; MU7 NO-OP control.

*DECLARED UNMODELED:* no RNG model (B83 owns it) — the four goldens are fixed samples; no live box recording; band summary is band-only (no cause attribution, rank by gap size/turn); B84's per-cell lists are summarized, not re-printed in full; turnovers/turn-order beyond the four comparator fields are not scored; the b82a/b82b traces' wall-clock/OCR harness fields are excluded as in B82.

**B89 (s353-b44, slice P47) — RNG DRAW CENSUS: every consumer of the game LCG (`FUN_00625ad4`/`FUN_00625af1` -> ds:0x999fa0) and of CRT `_rand` (0x64c6f0) in the dump, with enclosing function, decision context and call sites, GENERATED from the shard bytes (`sim/rngcensus.py`).**

*Definition.* `sim.rngcensus` scans EVERY `ghidra_out/shard_*.c` line for call sites of three targets — the LCG seed wrapper `FUN_00625ad4` (`shard_021.c:13-18`), the LCG draw wrapper `FUN_00625af1` (`shard_021.c:31-38`), the CRT `_rand` at `0x64c6f0` (`shard_023.c:206-220`) — and for direct LCG state references (`DAT_00999fa0`; the accessor `FUN_00625ae7` at `shard_021.c:20-28` has zero call sites — G3 asserts its only two dump mentions are the header comment and its definition line). Comment stripping is C-aware (`//` and `/* ... */` block state; a line starting with `*` outside a block comment is pointer-dereference code, not a comment). Each site is classified (`lcg_seed` / `lcg_draw` / `crt_rand` / `lcg_state`), attributed to its enclosing Ghidra function by the nearest `// ==== NAME @ 0xADDR size=N` header, carries the raw call text and a **decision context**: the innermost enclosing `if` / `else if` / `else` / `while` / `for` / `switch` / `do` condition derived by brace tracking inside the function (trimmed, or `top-level` when the call is not inside a compound conditional; a same-line single-statement conditional is its own context). Definitions/signatures are detected and excluded from call sites. The ordered census is the generated artifact; the pinned inventory is its site-key tuple (and the artifact digest), so the module does not carry a hand-written site list.

*Accept (runnable).* `python3 -u -m sim.rngcensus` prints `PASS B89: <n>/<n> gates  digest <hex16>` and writes `evidence/b89_rngcensus.txt` (the full census table + gates); `python3 -u scripts/b89_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate.

*Parity oracle.* `ghidra_out/shard_021.c:13-18,20-28,31-38` (LCG wrapper and state-accessor definitions), `ghidra_out/shard_023.c:206-220` (`_rand` definition), all 42 `ghidra_out/shard_*.c` files (the scan corpus, counted and pinned by the gate), `ghidra_out/MANIFEST.txt` (42 shards / 10284 functions), `sim/rng.py` G0 anchors. No box, no /proc, no gdb, no game-binary load.

*Gates.* **G0** anchors: the wrapper/accessor/`_rand` definition line ranges read verbatim carry the expected signatures and targets (`FUN_00625ad4` -> `FUN_006259da(param_1)`, `FUN_00625af1` -> `FUN_00625a0f(param_1,param_2)`, `FUN_00625ae7` returns `DAT_00999fa0`, `_rand` body with `* 0x343fd + 0x269ec3`), the shard corpus is exactly 42 files and the three definition lines are each detected and excluded, explicitly disjoint from the site lines; **G1** generated census == pinned inventory: the scanner run over all 42 shards yields the exact pinned site-key set (`file:line:role`) and pinned per-target counts, ordered by (shard, line), no duplicate keys; **G2** every listed site re-derived from the dump bytes: for each generated row re-read `ghidra_out/<file>` line `line`, assert the target token is on that line and the line is neither comment nor definition, re-derive the enclosing function header/name/addr by backward search and compare, re-derive the decision context by a fresh brace-tracking pass over the same bytes (same parser re-run; G4 independently enforces the context grammar) and compare, and assert the stored call text equals the stripped source line; **G3** completeness / no unlisted site remains: an independent C-aware raw substring scan of every shard splits each line into code and comment (`//` / `/* */` block state) and classifies every line whose CODE carries a target token or `999fa0` into exactly one bucket — listed call site, one of the three definition lines, or (for `999fa0`) the single listed state ref — with zero residual code lines, and counts token-in-comment-only lines separately; the accessor `FUN_00625ae7` has exactly two mentions (header comment + definition) and zero call sites; a synthetic positive-control function exercises a `*`-leading pointer-dereference call line plus inline and multi-line comment decoys (only the one code call is reported), and an injected synthetic call line fed to the scanner is reported (positive control) and any scan hit absent from the pinned inventory is flagged unlisted (so deleting a real consumer from the corpus reddens G1+G3 and an added call reddens G3); **G4** attribution + decision context: every site resolves to an enclosing function (none `?`), distinct enclosing functions and per-role counts are pinned, the context strings are all non-empty and match the anchored grammar `^(top-level|(else if|if|else|while|for|switch|do)(\s|\(|$))` (a bare prefix such as `ifx` fails), with both conditional and top-level sites present; **G5** determinism + artifact: two independent builds give the identical canonical `smac-rngcensus/1` blob, digest == `sha256(blob)[:16]` == pinned literal, byte length pinned, and the blob parses back to the pinned shape (schema, corpus pins, site count, ordered rows with `file,line,role,fn,fn_addr,text,ctx`).

*Mutants (Tier A, every claim names its MU).* `scripts/b89_mutate.py` (in-process patches, B83 style): MU1 G0 definition-key pin (`pins.DEF_KEYS` empty); MU2 G1+G3+G5 pinned inventory drops a site; MU3 G1+G2+G3+G4+G5 scanner drops a target (`FUN_00625af1`) — a real consumer deleted from the scan; MU4 G2+G3+G4+G5 context derivation broken; MU5 G1+G2+G3+G4+G5 state-ref scan blind to `999fa0`; MU6 G5 digest salted; MU7 NO-OP. Measured: `RUN PASS 6 mutants, NO-OP MU7` (`evidence/b89_mutate.txt:8`).

*DECLARED UNMODELED:* the RNG laws themselves (B83 owns `sim.rng`); dynamic call frequency / which consumers actually run per turn (static dump census only); indirect or computed calls not spellable as the three target names (none observed in the dump); the exact argument registers of the unargued `FUN_00625ad4()`/`FUN_00625af1()` decision-path calls (B83); decompiler formatting (the census keys are file:line from the committed dump); no box, /proc, gdb, game-binary load.
**B93 (s353-b46, slice P51) — BASE SCREEN FROM LIVE STATE: render the first live-sim base's base/status screen over the shipped 800x600 asset using Script.txt pane geometry + parsed labels (`sim/basescreencore.py`, `sim/basescreen.py`).**

*Definition.* `sim.basescreen` advances the live sim model one round (`sim.ai.simulate(m54b_clean.SAV, planet.MP, alpha.json, 1)` — the same World the B44 loop drives), takes the FIRST base of the live World (base 0, the human's University Base), resolves its labels from parsed data and renders an 800x600 base/status screen PNG plus a canonical text digest. Layout: (a) the shipped `programs/Icons.pcx` 800x600 screen asset (sha16 pinned) is the composited background; (b) the measured base-screen chrome from the live fixture `evidence/fixtures/m45a_post.png` (top menu EXPLORE/DISCOVER/GOVERNOR/BUILD/CONQUER at y~2-25, tabs RESOURCE/SUPPORT/PSYCH at y~238, left NUTRIENTS/MINERALS/ENERGY labels, right BASE FACILITIES title at (604,40)); (c) the production/status panel is the parsed Script.txt `PRODQUEUE` pane (`script_parsed.json`, props `xs=500`, caption `$BASENAME0 Production Orders`, listbox, buttons Help/Workshop/Design Unit) laid out with the B55/B68 pane stacking convention (`sim.uiflow` PAD=8, HDR=30, ROW_H=20, OK/Cancel chrome) and anchored at the fixture-measured queue origin `(139,402)`; (d) labels are parsed: base name/owner pop/growth/storage/queue from the live base record, faction `alpha FACTIONS[owner-1]` (UNIV), facility names `alpha FACILITIES[id].fields[0]` (ids 1/8 -> Children's Creche/Biology Lab), production name from the save design table (`world.type_name(queue)` = Scout Patrol).

*Accept (runnable).* `python3 -u -m sim.basescreen` prints `PASS B93: <n>/<n> gates  digest <hex16>` and writes `evidence/b93_basescreen.txt` (gate rows + text digest) + `evidence/b93_basescreen.png`; `python3 -u scripts/b93_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named killer per gate.

*Parity oracle.* live base record bytes of `programs/saves/m54b_clean.SAV` (sha16 74d0f44ab9b9290b; base 0 University Base owner 3 pop 3 growth 0 storage 0 queue 2 facilities [1,8] gross 2 x28 y42); `data/alpha.json` (sha16 bac04f33eb692085) `FACTIONS` row 3=UNIV, `FACILITIES` rows 1/8; `script_parsed.json` PRODQUEUE pane (1357 panes); `programs/Icons.pcx` 800x600 sha16 e1e7e213717bb350 (B68 pin); `evidence/fixtures/m45a_post.png` (base-screen fixture, OCR text in `evidence/m54a/ocrscan.json` carries explore/discover/governor/build/conquer + resource/support/psych + nutrients/minerals/energy + base facilities); `scripts/smac_play.py` BASE_WORDS classifier.

*Gates.* **G0** pins: script_parsed 1357 panes + PRODQUEUE xs=500 caption `$BASENAME0 Production Orders` with buttons Help/Workshop/Design Unit; alpha sha16 + FACTIONS 7 + FACILITIES 71; Icons.pcx (800,600) sha16 e1e7e213717bb350; fixture m45a_post.png (800,600) sha16 pinned; ocrscan.json entry for m45a_post.png carries all screen labels; smac_play BASE_WORDS tuple parsed; **G1** live state: one-round World has 18 bases; base 0 is the human base (owner==own_player==3) and its fields equal the save decode (name University Base, pop 3, growth 0, storage 0, queue 2, facilities [1,8], gross 2, x 28, y 42); the production label `world.type_name(2)` == Scout Patrol; faction label UNIV; facility labels [Children's Creche, Biology Lab]; a rival base (base 1 Gaia's Landing) differs on name/storage/queue and changes the digest; **G2** Script.txt pane geometry: PRODQUEUE caption substitutes `$BASENAME0` -> University Base, pane rect == (139,402,639,588) (xs 500, height 16+30+2*20+3*20+2*20), buttons [Help, Workshop, Design Unit], OK/Cancel chrome, every child rect inside 800x600 and inside the pane; unsubstituted caption or a 3rd row changes the rect/height; **G3** screen content: menu 5 labels, tabs 3, stats labels 3 with live values (MINERALS=0 storage, ENERGY=2 gross, NUTRIENTS unmodeled `-`), BASE FACILITIES title + 2 parsed facility rows at measured coords, base name in caption, production Scout Patrol in a pane text row, every rect inside the screen; **G4** render: PNG 800x600 RGB, two renders identical bytes, render != Icons.pcx background (changed-pixel count > 0), PNG sha16 pinned; text digest lines complete; model digest == sha16(canonical JSON) == pinned; **G5** determinism x2: two independent evaluates give identical rows/model/digest, PASS printed, evidence PNG + txt written.

*Mutants (Tier B, one named killer per gate + NO-OP).* `scripts/b93_mutate.py` (in-process patches): MU1 G0 icons pin corrupted; MU2 G1 live base swapped to base 1; MU3 G2 caption `$BASENAME0` left unsubstituted; MU4 G3 facility label list reversed; MU5 G4 digest salted; MU6 NO-OP; MU7 G3 layout MENU constant corrupted (G3 compares to independent pinned EXPECT_MENU/EXPECT_TABS literals, not the layout constants).

*DECLARED UNMODELED:* the real base screen is CPane code (`FUN_004ef6d0`), not a Script.txt dialog — the screen is a declared composition of the measured fixture chrome + the parsed PRODQUEUE pane, not a pixel copy of the original; NUTRIENTS/INTAKE/CONSUMPTION/Eco-Damage numbers, commerce/hunger, CHANGE TURNS/turn dial, map/worker grid, governor/edit controls and the RENAME button are not rendered (NUTRIENTS shows `-`); the live state is one sim round from the save (no human input); button/OK/Cancel actions are not wired to a session; only fonts are Pillow's default; no box, /proc, gdb, game-binary load.
**B90 (s353-b42, slice P48) — AI BASE-FOUNDING DECISION LAW: the gameplay founder predicate + site chooser decoded from the bytes, no LCG draw on the AI path, and the forced-seed n_bases series rebuilt past turn 6 (`sim/aifound.py`; s353 lane b42 authors this rung).**

*Definition.* Two decoded routines are made executable in `sim/aifound.py`:
(1) **gameplay hub decision** `FUN_0055f650` (`ghidra_out/shard_014.c:7075`, the only gameplay path to the founder): the unit plan byte loaded at `:7200` (`local_48 = byte[DAT_0098adb2 + 0x34*i]`); a colony unit means `local_48 == 8` (the scan/dispatch predicate at `:8847-8848,8952`); the site chooser is the 25-entry ring (`while local_30 < 0x19` at `:8950`, tables `DAT_0067850c`/`DAT_00678990` at `:8871-8872`) argmax of grid site value over eligible tiles (`sim.podscan.scan_esi`, B14/M291); dispatch `esi==0` (own tile) calls the founder `FUN_004cca50` at `:8991`, `esi 1..8` continues, `esi>=9` walks (`sim.podscan.dispatch_leg`); **the whole enclosing function contains ZERO `_rand(`/`FUN_00625af1`/`FUN_00625ad4`/`0x999fa0` references (gated by parsing the function body), so the AI founding decision draws NO game LCG and NO CRT rand**.
(2) **startup placement** `FUN_0059ce10` (`shard_015.c:14328`, sole caller `FUN_005a0fa0`): `_rand()%3` at `:14378-14379` selects the parameter tuple `(0x1e,6,2,3,5)/(0x3c,0xc,3,4,6)/(0x50,0x10,4,5,6)` — crucially the base cap `local_24` = 3/4/5 (`:14384,14391,14398`); a second `_rand()` slot pick at `:14611-14617` clears slots 4 and (fac==2) slot 5; the site chooser scans the offset table `DAT_00678570`/`DAT_006789f4` in 4-B steps `<0x420` (`:14755`) around every owned base, scoring `((base_byte + site_value) * 0x20)` (`:14716`), halved on terrain-class mismatch, `*3/2` for `0xdf<offset<0x240`, `-x/4` for `>799`, `/2` for `<0x60`, rejecting a neighbour base distance `<8` (`:14740-14742`), keeping the strict max (`local_1c < iVar13`); `local_24-1` foundings per faction (`:14620`) call `FUN_004e47d0` (`:14761`). Its weighted `FUN_005aa030` leg (`:22077-22114`) branches on `DAT_00985b10` bit: clear (AI faction) -> CRT `_rand()`, set (human faction) -> game LCG `FUN_00625af1` — the LCG draw is the human leg ONLY.
*Model.* `found_predicate(case, esi)` = (case==8 and esi==0); `site_chooser` = `podscan.scan_esi`; `forced_replay` applies the decoded decision to the forced-seed trace's n_bases deltas from the m54b_clean start ledger (site legality: land cat, unoccupied, site value>0, within a 25-ring of an owned base, ring-argmax), emitting the rebuilt n_bases series and founder sites.

*Accept (runnable).* `python3 -u -m sim.aifound` prints `PASS B90: <n>/<n> gates  digest <hex16>` and writes `evidence/b90_aifound.txt`; `python3 -u scripts/b90_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`.

*Parity oracle.* `evidence/trace_b82a.jsonl` + `trace_b82b.jsonl` (forced-seed 30t, sha16 pinned), `evidence/m289_gdb_raw.log` (7 recorded foundings), `programs/saves/m54b_clean.SAV`, `sim/podscan.py`, `sim/play.py` (`SCORE_NEW`/`SCORE_SAV`, `GOLDEN_NB`), `ghidra_out/shard_014.c:7075-13661` (`FUN_0055f650`), `shard_015.c:14328-15041,22030-22310` (`FUN_0059ce10`/`FUN_005aa030`).

*Gates.* **G0** pins (forced trace sha16, m54b_clean, shard files); **G1** decoded predicate/chooser bytes: `FUN_0055f650` body has plan-byte load, `plan==8` predicate, `0x19` ring loop, ring tables, `FUN_004cca50` call, and ZERO CRT/LCG references; `FUN_0059ce10` has the `_rand()%3` tuple with local_24 3/4/5, `%8` slot loop, score constants, `0x420` loop, `FUN_004e47d0` call; `FUN_005aa030` AI leg `_rand()` vs human leg `FUN_00625af1`; **G2** executable predicate/chooser: m289 7/7 foundings self-argmax (esi==0), non-pod case 8 rejected, distant not found, `site_chooser` matches brute argmax on m54b_clean; **G3** forced-seed series: old recorded-m289 fixture series (`sim.play`) diverges at 1-based turn 7 n_bases 19 vs forced 18; decoded replay from the m54b_clean ledger follows the forced trace n_bases 30/30 (turns 7..30 exact; founds 5 at rounds 12,16,19,25,28, destroy round 14) and every founding site is legal; **G4** regression: `sim.play` m289 exact scores `new` 30/30 and `sav` 30/30 (`SCORE_NEW==30`, `SCORE_SAV==30` literals read in the same accept), `GOLDEN_NB` 30/30; **G5** determinism/digest x2 and `smac-aifound/1` artifact.

*Mutants (Tier A).* `scripts/b90_mutate.py` (11 mutants, NO-OP MU11): MU1 G0 trace pin; MU2 G1 plan-8 anchor absent (+G5); MU3 G1 scan_rng spurious LCG ref (+G5); MU4 G1 startup caps 3/4/5 -> 4/5/6 (+G5); MU5 G2 `found_predicate` accepts all; MU6 G2 chooser probe mismatches brute argmax (+G5); MU7 G3 replay drops the round-14 destroy (+G5); MU8 G3 `old_first_div` blinded (+G5); MU9 G4 regression literals (29,30) (+G5); MU10 G5 digest salted; MU11 NO-OP.

*DECLARED UNMODELED:* the per-turn timing of foundings/destroys in the forced-seed trace comes from the recording's own n_bases deltas (the B59/B65 recorded-schedule pattern; the pod-availability/production calendar from `FUN_0055f650`+base build choice is OPEN and NOT predicted); the founder sites for the forced run are chosen by the decoded site chooser, not read back (the forced recording has no gdb founder log); `FUN_0059ce10` startup placement is statically decoded and modelled by its predicate/chooser constants but not run to rebuild the m54b_clean start image (the 264-entry offset table bytes and full 0x94e5a8/0x94eca8 gate tables are declared inputs/OPEN); the hub scan's per-site gate tables remain B15/B17/B18's; no box, /proc, gdb or game-binary load.
**B92 (s353-b41, slice P50) — COMBAT BATCH 4: the remaining B52/B76 unmodeled arms — native / air-drop / secondary-strength branches and the `FUN_004febe0` modifier truth table (`sim/combat4.py`).**

*Definition.* B52 left the 21 combat-modifier trigger truth table as caller-supplied `(row, penalty)` rows, and B76 left "second-weapon / air-drop / native branches" UNMODELED. B92 makes those arms executable in `sim.combat4` over the byte body of `FUN_004febe0` (shard_012.c:29772-30530) and its helpers:
(1) **Modifier truth table** — all 21 RULES rows 21..41 applied in byte order as `x = ((100+rule)*x)//100` (penalties `((100-rule)*x)//100`) to the attacker side (`local_8`, A) or defender side (`local_c`/`iVar14`, D), each with its decoded predicate: row 21 intrinsic base defense (def, non-psi, `iVar9<=2` and attacker lacks unit-type flag 0x20000); row 22 attacking along road (att, non-psi, `param_5==0`, unconditional); row 23 higher elevation (att tile `&0xe0` > def tile `&0xe0`, def lacks 0x400); row 24 lower elevation (def multiplier, def tile > att tile, att lacks 0x400); row 25 mobile in open ground (att, `param_5==0`, on-base `local_14<0`, base factor 2, def tile byte5 `&0xc0<0x80`, `FUN_005ac550(att)>RULES[0]` and `FUN_005ac550(def)<=FUN_005ac550(att)`); row 26 defend vs mobile in rough (def, `2<local_20 || local_14>=0`, `FUN_005ac550(att)>RULES[0]`); row 27 infantry vs base (att, on-base, `param_5==0`, owner!=0, att type>=0x40 or weapon strength>=0, att chassis 0, speed==1); row 28 air-drop penalty (att, unit flag `0x93327c&0x20`, unit-type ability Drop Pods bit `0x10`, rule!=0; message 0x6d8/0x6d4); row 29 Fanatic (att, faction `0x927a98&0x400`, rule!=0, `param_5==0`, not psi); row 30 land guns vs ship (mirror block: def sea vs att land); row 31 artillery per altitude (att/def, `altitude = tile byte>>5`, `param_5!=0` on the attacker side; both sides in the mirror block); row 32 Trance (def, attacker weapon psi, defender unit-type bit 0x40000); row 33 Empath Song (att, defender armor psi, att unit-type bit 0x800); row 34 air superiority vs ground penalty (att, att chassis air ability 0x20, def not air); row 35 air superiority vs air (att/def, both air, ability 0x20 direction, no missile); row 36 non-combat defending vs combat penalty (def, att weapon strength 0; def armor strength 1; owner!=0 or not on base); row 37 Comm Jammer (def, def unit-type bit 0x200, att chassis land, att speed>1); row 38 vs ships in port (att, att not sea, def sea, on base); row 39 AAA vs air (def, def unit-type bit 0x100, att chassis air); row 40 sensor range (def, def tile is base `0xe0>0x5f`, friendly unit in the 25-ring 0x67850c/0x678990 scan); row 41 psi +PLANET bonus (att, psi involved, owner!=0, faction dword `0x94d6c4[owner]!=0`, `rule*dword`). Plus the two non-RULES constant arms: the ×3/2 `local_8 = local_8 + local_8/2` arm (def tile base flag `&0x20`, tile `0xe0>0x3f`, `(att type<0x40 && att weapon psi) || base owner==att owner`, def weapon strength>=0) and the probe-attacker ×4 (`local_c <<= 2` when attacker plan 0x0b).
(2) **Air-drop branch** — `FUN_004cf4c0` (shard_012.c:1879-2196): range check `(dx+dy)>>1 > FUN_004fd8b0(owner)` (drop range), sea tile refuse (`tile&0xe0<0x60`), enemy unit at target without alliance refuse, non-combat weapon (strength char 0) and `FUN_005b2fa0` non-zero refuse, air-defense ring (25-ring, ability `FUN_00507410(0x1d)` from `0x95da9c` base bits) refuse; success sets unit flag `0x93327c |= 0x20`, consumes movement (`FUN_005acdb0`) when weapon strength is 0, places the unit on the drop tile (`FUN_00550350(param_1, x, y, local_c ^ 4, 0)`; the tile coordinates are modeled, the direction encoding is not); landing on a foreign base adds `2*reactor` damage capped at maxHP-1; message `MADEAIRDROP` when drop range <= threshold `DAT_0092a280` else `MADEORBITAL`. The 0x20 flag feeds row 28.
(3) **Native branch** — owner-0 (native life) combat: `FUN_004fe720/930` morale is `FUN_004fe5b0` thresholds (B85 G1), the psi-weapon `type<0x40` raw-morale arm of `FUN_005ac0a0`, `FUN_004fe720/930` base-facility bit 2 SE subtraction, the ×3/2 arm's native clause, and the owner-0 gates on rows 27/36/41 and the sensor-ring owner compare.
(4) **Secondary-strength (rating) branch** — `FUN_005ac550` (chassis table `0x92ae80` + reactor×2 for air, weapon-mode 7 -1, ability 0x800000 -1, ability 0x400 +1/2×reactor, chassis-2 & ability 0x20 ×4/5, mode 7 /2, clamp 1..99 ×RULES[0]) and `FUN_005ac650` (ship-in-base +2×RULES[0], elite +RULES[0] when type>=0x40 or weapon strength>=0, damage scaling `(remHP*(rating/RULES[0]) + uVar4 - 1)//uVar4`, floor 2 sea else 1, cap 999) and the `FUN_00502cd0` cap `local_10 = min(rating, RULES[0]) * local_10 // RULES[0]` (shard_012.c:32048-32065) with the `0x9332a0` damage byte.

*Accept (runnable).* `python3 -u -m sim.combat4` prints `PASS B92: <n>/<n> gates  digest <hex16>` and writes `evidence/b92_combat4.txt`; `python3 -u scripts/b92_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate.

*Parity oracle.* `data/alpha.json` RULES rows 21..41 (values 21..41 = 25,0,0,0,25,0,25,50,25,50,25,50,50,50,100,50,50,100,100,25,10), ABILITIES (bit ordinal: Drop Pods 4, Air Superiority 5, AAA Tracking 8, Comm Jammer 9, Empath Song 11, Hypnotic Trance 18), CHASSIS col 8/9/11 (speed/triad/missile), WEAPONS col 2/3, DEFENSES col 2; `ghidra_out/shard_012.c` FUN_004febe0 (29772-30530), FUN_004fe310 (29462-29516), FUN_004fe720 (29584-29661), FUN_004fe930 (29664-29748), FUN_004fe5b0 (29519-29561), FUN_004cf4c0 (1879-2196), FUN_00502cd0 cap (32048-32065); `ghidra_out/shard_015.c` FUN_005ac550 (23519-23565), FUN_005ac650 (23568-23653), FUN_005ac030 (23304-23324), FUN_005ac310 (23439-23479), FUN_005ac440 (23482-23516); B52/B69/B76/B85 digests unchanged.

*Gates.* **G0** pins + parsed byte anchors (21 row globals/value pairs; ability bits; chassis speed/triad/missile; the 30 modifier lines parsed from `FUN_004febe0` in source byte order; exact lines `local_8 = local_8 + local_8 / 2;`, `local_8 = ((100 - DAT_0092a324) * local_8) / 100;`, `local_8 = ((DAT_0092a340 + 100) * local_8) / 100;`, `local_c = local_c << 2;`, `local_c = local_20 * iVar14;`, `local_c = local_c * 4;`, row 41 product form, air-drop `| 0x20;` + `s_MADEAIRDROP_0068bd04` + `s_MADEORBITAL_0068bcf8` + `s_DROPRANGE_0068bc48` + `s_AIRDEFENSES_0068bccc`, rating `FUN_005ac550`/`FUN_005ac650` forms); **G1** attacker-side arms: for each of rows 22,23,24,25,27,28,29,31,33,41 and the ×3/2 arm, a trigger-true vector whose final A equals an independently computed literal and a trigger-false control whose A is unchanged; **G2** defender-side arms: rows 21,26,30,32,34,35,36,37,38,39,40 + probe ×4 + psi ×4 (r32c D=512 == 4×128; same defender vs non-psi attacker D=256) + base factor 2 vs 3; true/false per row with literal A/D; **G3** air-drop: legality gates (range, sea, foreign unit, non-combat, air-defense ring) each refuse with its named message, a legal drop sets flag 0x20 and moves and consumes MP only when weapon strength 0, foreign-base landing adds 2×reactor damage capped at maxHP-1, message selector MADEAIRDROP/MADEORBITAL, row 28 fires after a drop; **G4** secondary rating: FUN_005ac550 vectors (chassis, reactor×2 air, ability flags, mode 7, clamp, ×RULES[0]), FUN_005ac650 (ship-in-base, elite, damage scaling, floor/cap) and the `local_10` cap vector; **G5** native branch: owner-0 morale thresholds/boni (FUN_004fe5b0 over 45/90/170/250/329), psi raw morale for type<0x40, base-bit-2 SE subtraction in FUN_004fe720, owner-0 gates (row 27/36/41 false, ×3/2 base-owner clause); **G6** determinism x2 (rows + digest equal) and evidence written; **G7** regress: live re-measure B52 `2269ba678d88a622`, B69 `5867277359c94474`, B76 `e7b2e22816a2750a`, B85 `6bf7ba511743b5ee` all-green and unchanged.

*Mutants (Tier A, every gate names its MU).* `scripts/b92_mutate.py`: MU1 G0 ROW_GLOBAL[21] address pin shifted; MU2 G1 row-28 message selector constant 0x6d4; MU3 G1 Empath Song bit zeroed (row 33); MU4 G2 Blink Displacer bit stripped (row 21 always fires); MU5 G2 probe recognition dropped (x4 early return); MU6 G3 `allied()` always true (DROPUNIT + foreign-base landing); MU7 G4 secondary cap removed; MU8 G5 native morale thresholds flattened; MU9 G6 gate row text salted per call; MU10 G7 B85 regress digest pin zeroed; MU11 NO-OP. Measured `RUN PASS 10 mutants, NO-OP MU11` (`evidence/b92_mutate.txt:13`).

*DECLARED UNMODELED:* the human/AI dialog and message-string layer; the direction encoding of the air-drop move (`local_c ^ 4`; tile target modeled); the `FUN_004fe310` base-factor 3/4 arms beyond the decoded clauses; the `0x6784a0`-ring damage-calc tail of the air-drop landing (only the foreign-base +2*reactor cap is modeled); the exact `FUN_005b2fa0` / `FUN_00555030` / `FUN_00507410(0x1d)` interior tables are supplied as decoded predicates/inputs; the AF/air-scramble (`FUN_00502840`) interception; the `local_44` 1.5x `local_10` arm at 32157; the combat-display message lists (0x8f7944/48/4c/50) beyond count; PRNG/seed; no box, /proc, gdb, game-binary load.

**B88 (s353-b43, slice P46) — FORCED-SEED 50-TURN RECORDING: extend the B82 pinned-clock harness (forced clock 0x12345678) to a 50-turn run from m54b_clean on n100, record TWICE and prove the two 50-turn traces equal row-for-row on the B82 normalized keys, pin both traces by sha16, and report sim's exact score vs them (`sim/seedpin50.py`, `sim/seedpin50core.py`; s353 lane b43 authors this rung).**

*Definition.* B82 pinned the original's `timeGetTime` seed sites to 0x12345678 and proved two 30-turn recordings from `m54b_clean` equal row-for-row. B88 extends the same committed gdb hook (`evidence/b88_hook.gdb`, sha16 `6ed3e3bffa37d518`, byte-identical to the B82 hook: 5 seed-post-call breakpoints `0x5804b6`, `0x5804c1`, `0x5b0a01`, `0x5907f5`, `0x591051` setting `$eax=0x12345678` + 3 memory-read breakpoints `0x5804c7`, `0x5b0a07`, `0x64c6ee`) to a **50-turn** run: two independent fresh sessions (fresh launch + early gdb attach + `m54a_load.py` LOAD `m54b_clean` + `smac_play.py --turns 50 --timeout 300 --no-escape 4000 --tag b88a|b88b --no-orders --no-verify --verbose`) record `evidence/trace_b88a.jsonl` and `evidence/trace_b88b.jsonl` (50 rows each, years 2151..2200) with gdb logs `evidence/b88_gdb_a.log` / `evidence/b88_gdb_b.log`. The 50-turn extension needed one driver fix in `scripts/smac_play.py` `handle_pane`: the `unknown`/`movie` bottom close-bar threshold moved from y>=560 to y>=570 so the HUD console row at y 560 (`DATALINKS` 333,560 / `PROFILE` 467,560 / `HQINFO` 619,560) is never mistaken for the battle-replay Close bar — in the first attempt (before the fix) an AI-phase `unknown` frame clicked the console `DATALINKS` bar, opened the Datalinks (FACTION PROFILES) screen whose pane_bars EXIT click missed, and the run stalled at turns 31-32 (`evidence/b88_stall.txt:1-14`, first-attempt trace `evidence/b88_stall_a33.jsonl`, sha16 `1166ea22febd142f`). The gate prints the forced clock and the box-read seeded RNG states (CRT srand state at `0x64c6ee`, LCG `0x999fa0` state after INIT and CLIMATE), asserts the two 50-row traces are equal row-for-row over the canonical B82 G1 row projection (keys `turn, year_before, year_after, state_before, state_after, delta, advanced, moves, moves_verified` — and the key SET itself is asserted on every row, not a file hash alone), pins both trace files by sha16, and reports `sim.play`'s exact score against the 50-turn forced-seed trace in both modes (`--new` / `--sav`, B45 comparator, reported not ratcheted; the primary m289 30/30 scoreboard stays untouched).

*Accept (runnable).* `python3 -u -m sim.seedpin50` prints `PASS B88: <n>/<n> gates  digest <hex16>` and writes `evidence/b88_seedpin50.txt`; `python3 -u scripts/b88_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate. No box, /proc, gdb or game-binary load in the accept (the box capture is a committed evidence artifact).

*Parity oracle.* `evidence/b88_hook.gdb` (committed gdb hook), `evidence/b88_gdb_a.log` + `evidence/b88_gdb_b.log` (committed raw gdb logs: forced clock, CRT_SRAND state, LCG_INIT/LCG_CLIMATE states, breakpoint addresses, site hits), the two committed 50-turn traces `evidence/trace_b88a.jsonl` / `evidence/trace_b88b.jsonl` (sha16 pinned), `evidence/p29_rng.txt` (seed-site addresses), B82 identity `evidence/b82_hook.gdb` + `sim/seedpincore.py` `NORM_KEYS`, `sim/play.py` `score`/`play`/`trace_obs`/`PINS`, `docs/golden-policy.md`.

*Gates.* **G0** pins: hook sha16 `6ed3e3bffa37d518`, 8 exact `break *0x...` addresses + the two memory-read expressions + `set $eax = 0x12345678`; forced clock in BOTH raw gdb logs == 305419896 and the mandatory site hits present; each log's `Breakpoint N at 0xADDR` set == the hook addresses; box-read CRT srand state == 305419896 (every print) and LCG 0x999fa0 state == 305419896 (INIT + every CLIMATE reseed, the 50-turn runs reseed CLIMATE on later turns) parsed from both raw logs; both trace sha16 pins; full header start (year 2150, year_start 2100, year_limit 2600, turn_no 0, player/cur_player 3, mask 65288, flags 0, n_bases 18, bases_ours 1, units_ours 6), argv `--no-orders --no-verify --turns 50`, 50 rows each, years 2151..2200, 0 structure violations; m289 pin unchanged; comparator fields pin; B88 NORM_KEYS == B82 NORM_KEYS **and** every normalized row's key set == NORM_KEYS (the projection key set itself is asserted); **G1** normalized row equality: run A vs run B over the 9 NORM_KEYS equal row-for-row, 50/50 rows, 0 mismatches, two independent sessions (distinct harness seeds + pids), and the same comparator flags a synthetic `state_after` one-cell perturbation; **G2** comparator identity through the `score_obs` binding: score(A vs A) == 50, one-cell perturbation at each of the four fields stops the score at that turn, a dropped row is a turn-1 turn-field divergence, an extra trailing row cannot raise the score; **G3** measured sim score: `sim.play --new` and `--sav` exact score vs the pinned 50-turn forced-seed trace (measured, reported not ratcheted), `SCORE_NEW`/`SCORE_SAV` stay 30 and m289 stays 30/30 both modes with pinned digests, 0 textual SCORE_ pin assignments in the B88 modules, policy ratchet null; **G4** determinism + artifact: two independent builds give the identical canonical `smac-seedpin50/1` blob digest == `sha256(blob)[:16]` == pinned literal, byte length pinned, blob parses back with pinned shape (forced clock, seeded states, hook, pins incl. observed gdb-log digests, 50 equal rows, scores, row 0 and row 50 golden cells, ratchet null).

*Mutants (Tier A, every gate names its MU).* `scripts/b88_mutate.py` (in-process patches, B82 style): MU1 G0+G4 forced-clock constant changed; MU2 G0+G4 CRT/LCG state reads zeroed; MU3 G0+G4 trace sha16 pin zeroed; MU4 G1 `compare_rows` blinded to `state_after`; MU5 G2 `perturb` made a copy; MU6 G3+G4 `sim_score` truncated to `[1:]`; MU7 G4 digest salted; MU8 G2 `score_obs` returns `(0, None)` on a short observed list; MU9 G0+G1+G4 row key-set projection narrowed (G0 pin + G1 normalized key set + G4 compared_keys); MU10 NO-OP.

*DECLARED UNMODELED:* the forced-seed 50-turn traces are a new deterministic original sample (their trajectory is NOT m289, not the b70 50t golden and not the B82 30-turn sample; sim's score against them is a reported measurement, never ratcheted); only the named `timeGetTime` seed sites are forced (non-seed clock reads for UI timing/log stamps untouched; the conditional `shard_015.c:11109` srand path is not forced); wall-clock `t`/`dt` and OCR/timing harness fields `handled`/`screens` are recorded but excluded from row equality (declared harness artifacts, counted in the report); no RNG consumption order is modeled in sim; the harness does not model the game's RNG law (B83 `sim.rng`); no box in the accept.

**B96 (s354-b44, slice P54) — RNG DRAW ATTRIBUTION: static caller graph from the turn-loop / AI roots to every RNG consumer function (`sim/rngattr.py`; s354 lane b44 authors this rung).**

*Definition.* `sim.rngattr` re-derives the B89 census (272 sites in 91 enclosing functions over the 42 `ghidra_out/shard_*.c` dumps) and builds a static caller graph from the dump call-site bytes: every function named by a `// ==== NAME @ 0xADDR size=N` header is a node; a code (comment-stripped) identifier `CALLEE` immediately followed by `(` whose identifier is a defined function name and differs from the enclosing function is a directed edge `caller -> callee` (token-shaped matcher, not a C parser; casts/declarations/macro collisions are declared UNMODELED). Roots are pinned: `FUN_00522240` (the turn loop), `FUN_00522850` (startup/main, calls the turn loop), `FUN_0055f650` (AI hub), `FUN_00556690` (per-faction AI strategy pass). BFS from the roots yields the reachable closure and per-consumer distance, witness path, caller count; the report ranks the consumer functions by CRT `_rand` sites and by LCG `FUN_00625af1`/`FUN_00625ad4` sites, reconciles every site to a function/role, and lists the unreachable consumers. If `sim/drawsched.py` + `evidence/b95_draws.txt` exist at run time (B95 merged), an informational predicted-vs-recorded section is printed to stdout and written to `evidence/b96_b95_optional.txt` (never in `evidence/b96_rngattr.txt`, never a gate and not part of the artifact digest), so the slice passes without B95 and the main evidence line numbers are stable.

*Accept (runnable).* `python3 -u -m sim.rngattr` prints `PASS B96: <n>/<n> gates  digest <hex16>` and writes `evidence/b96_rngattr.txt`; `python3 -u scripts/b96_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>` (writes `evidence/b96_mutate.txt`).

*Parity oracle.* `sim/rngcensus` + `sim/rngcensus_pins` (B89 census: 272 sites, 91 functions, digest `ae0194d0912143e7`), all 42 `ghidra_out/shard_*.c` (10284 headers) and `ghidra_out/MANIFEST.txt`, `turn_loop_map.md:18-33` (turn-loop root chain), `evidence/b89_rngcensus.txt`. No box, no /proc, no gdb, no game-binary load.

*Gates.* **G0** B89 census pins re-verified live: regenerate census, 42 shards / 10284 headers / 272 sites (lcg_seed 9, lcg_draw 92, crt_rand 170, lcg_state 1) / 91 distinct enclosing functions; generated key tuple == `rngcensus_pins.SITE_KEYS`; digest == `ae0194d0912143e7`; **G1** call graph from dump bytes: 10284 headers, 10268 distinct names (6 duplicate-name groups merged by union of bodies), 25645 edges, 8927 nodes with out-edges, edge-set digest pinned; anchor edges `FUN_00522240 -> FUN_00521070`, `FUN_00522240 -> FUN_00521ee0`, `FUN_00522850 -> FUN_00522240` present; four roots each have exactly one header at pinned shard:line/addr/size; positive-control synthetic body reports a live call but ignores commented mentions (string literals not tested; not claimed); **G2** reachability + static attribution: BFS from the four roots reaches 2666 functions (turn loop alone 2436, main 2666, AI hub 2371, AI strategy 2358); consumers 91 = 84 reachable + 7 unreachable (pinned set), consumer distance histogram {1:10, 2:19, 3:27, 4:14, 5:13, 6:1}; every reachable consumer has a verified witness path whose every hop is an edge in the fresh graph and whose head is a root; no root is itself a consumer (no distance-0 bucket); per-role reconciliation crt_rand 170 = 168 reach + 2 unreach, lcg_draw 92 = 84 + 8, lcg_seed 9 = 9 + 0, lcg_state 1 = 0 + 1; named top consumers (CRT `FUN_0056df40` 22 sites, `FUN_0059ec90` 19; LCG `FUN_00546800` 22, `FUN_00519b00` 11); **G3** determinism + artifact: two fresh builds give the identical canonical `smac-rngattr/1` blob, digest == `sha256(blob)[:16]` == pinned literal, byte length pinned, blob parses back to 91 attribution rows + pinned roots/graph/reach counts.

*Mutants (Tier A, every gate names its MU).* `scripts/b96_mutate.py` (in-process patches, B89 style): MU1 G0 census digest pin changed; MU2 G1+G2+G3 the real turn-loop edge `FUN_00522240->FUN_00521070` removed from the corpus body (its only call site) so the graph recomputes without it; MU3 G2+G3 BFS truncated to depth 1; MU4 G3 digest salted; MU5 NO-OP.

*DECLARED UNMODELED:* dynamic call frequency and which edges execute per turn; indirect/vtable/function-pointer dispatch (a consumer with zero direct dump callers is reported unreachable, not guessed reachable); argument values and call ordering; decompiler call-name fidelity for duplicate-name groups (six non-FUN names merged); token-matcher false positives (casts/declarations/macro collisions are not distinguished from calls, and string literals are not stripped); the RNG laws themselves (B83) and the per-turn draw schedule (B95, optional). No box, /proc, gdb, game-binary load.
**B99 (s354-b46, slice P57) — UNIT/STATUS SCREEN FROM LIVE STATE: render the live sim unit (first unit of the live World) with the parsed Script.txt `UNITSELECT` pane + the owner's unit sheet over the shipped 800x600 chrome, same harness as B93 (`sim/unitscreencore.py`, `sim/unitscreen.py`).**

*Definition.* `sim.unitscreen` advances the live sim model one round exactly as B93 (`sim.ai.simulate(m54b_clean.SAV, planet.MP, alpha.json, 1)`), takes the FIRST unit of the live World (unit 0: the human owner 3's garrison Scout Patrol at University Base) and renders an 800x600 unit/status screen PNG plus a canonical text digest. Layout: (a) background = shipped `programs/Icons.pcx` 800x600 (sha16 pinned); (b) the measured chrome of B93's fixture `evidence/fixtures/m45a_post.png` (top menu EXPLORE/DISCOVER/GOVERNOR/BUILD/CONQUER, tabs RESOURCE/SUPPORT/PSYCH, left NUTRIENTS (`-`, unmodeled literal) / MINERALS (base-0 storage) / ENERGY (base-0 gross), right panel retitled `OWNER UNIT STATUS` holding the selected unit's 5 status rows; the owner's unit sheet is the pane's listbox rows); (c) the parsed Script.txt `UNITSELECT` pane (`script_parsed.json`: props `xs=440`, caption `Unit Status $UNITNAME0 Supported from $BASENAME1 Current Orders: $ORDERS4`) laid out with the B55/B68/B93 pane stacking convention (PAD=8, HDR=30, ROW_H=20, OK/Cancel chrome) and centred on the screen (x0=(800-440)//2=180, y0=(600-h)//2); (d) labels are parsed: `$UNITNAME0` = `world.type_name(unit.type)` (Scout Patrol), `$BASENAME1` = supporting base name from the unit record's home base `+46` u16 (0 = University Base; sentinel 0xffff falls back to the base on the unit's tile), `$ORDERS4` = the `+17` order byte read through `sim.orders.ROWS`/`OWN` (0 -> No Orders); the pane listbox rows are the owner's unit sheet (all 6 owner-3 units: type, tile, order name; 6 rows); the selected unit's 5 status rows are the right panel's rows.

*Accept (runnable).* `python3 -u -m sim.unitscreen` prints `PASS B99: <n>/<n> gates  digest <hex16>` and writes `evidence/b99_unitscreen.txt` (gate rows + text digest) + `evidence/b99_unitscreen.png`; `python3 -u scripts/b99_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named killer per gate.

*Parity oracle.* live unit records of `programs/saves/m54b_clean.SAV` (sha16 74d0f44ab9b9290b; 81 live units / 18 bases after one round; unit 0 owner 3 type 2 x28 y42 flag 0x04000000 +17=0 +46=0xffff; owner-3 units i 0,3,7,11,15,21 all type 2 at 28,42, +17=0, i0 +46 sentinel, i3..21 +46=0); `data/alpha.json` (sha16 bac04f33eb692085) FACTIONS row 3=UNIV, `ORDERS` 9 rows; `script_parsed.json` UNITSELECT/SUPPORTEDSELECT (xs=440, 1357 panes); `programs/Icons.pcx` 800x600 sha16 e1e7e213717bb350; `evidence/fixtures/m45a_post.png` + `evidence/m54a/ocrscan.json` (m45a labels); `scripts/smac_play.py` BASE_WORDS.

*Gates.* **G0** pins: script_parsed 1357 panes + UNITSELECT xs=440 caption `Unit Status $UNITNAME0 Supported from $BASENAME1 Current Orders: $ORDERS4` + SUPPORTEDSELECT caption; alpha sha16 + FACTIONS 7 + FACILITIES 71 + ORDERS 9 rows; Icons.pcx (800,600) sha16 e1e7e213717bb350; fixture (800,600) sha16 f9d1a85e04ee71bc; ocrscan m45a labels; smac_play BASE_WORDS; sav sha16 74d0f44ab9b9290b; **G1** live unit state: one-round World has 18 bases / 81 units; first unit (i=0) owner==own_player==3, type 2, x,y=(28,42) equal to the save decode; type name `world.type_name(2)`==Scout Patrol; faction label UNIV; order byte +17==0 -> No Orders; home base +46 sentinel 0xffff -> support base resolved by tile == University Base; the owner's sheet is 6 units (i 0,3,7,11,15,21) all Scout Patrol at 28,42 all No Orders, units 3..21 home base 0 == University Base; a rival unit (i=1, owner 5, type 11) differs on name/owner and changes the digest; **G2** pane geometry from the parsed Script.txt UNITSELECT props (xs=440, caption, buttons=[]; child rects are synthetic from the B55/B68/B93 stacking convention, not parsed): caption substitutes `$UNITNAME0`/`$BASENAME1`/`$ORDERS4` -> `Unit Status Scout Patrol Supported from University Base Current Orders: No Orders`, rect from xs=440 and the stacked rows (6 rows, 0 buttons, OK/Cancel chrome) at the centred origin, every child rect inside the pane and inside 800x600, an alternate unit name changes the caption text and an extra row changes the pane height; the geometry reads the parsed props/widgets: a props `xs=600` copy makes the pane 600 wide and one extra parsed button adds a 20 px row (4 btn rects); **G3** screen content: menu 5 labels (compared to independent pinned EXPECT_MENU), tabs 3 (EXPECT_TABS), stats 3 (MINERALS=0 base-0 storage, ENERGY=2 base-0 gross, NUTRIENTS `-` literal), right panel `OWNER UNIT STATUS` title + 5 live status rows at all five measured row rects (608,61+11i,788,72+11i), unit name in caption, support base and orders in pane rows, every rect inside the screen; **G4** render: PNG 800x600 RGB, two renders identical bytes, render != Icons.pcx background (changed-pixel bbox != None), each declared region (menu[0], tabs[0], stats[0], panel, pane) differs from the bare Icons.pcx background, a changed list/panel row changes the rendered bytes (png-sensitive), PNG sha16 pinned, text digest lines complete, model digest == sha16(canonical JSON) == pinned; **G5** determinism x2: two independent evaluates give identical rows/model/digest, PASS printed, evidence PNG + txt written.

*Mutants (Tier B, one named killer per gate + NO-OP).* `scripts/b99_mutate.py` (in-process patches): MU1 G0 icons pin corrupted; MU2 G1 live unit swapped to rival unit 1 (G1 fields + digest-dependent gates); MU3 G2 caption placeholders left unsubstituted; MU4 G3 unit sheet rows reversed; MU5 G4 digest salted; MU6 NO-OP; MU7 G3 layout MENU constant corrupted; MU8 G3 layout TABS constant corrupted; MU9 G3 stat_value forced to constant 9 (G3 compares to independent pinned EXPECT_MENU/EXPECT_TABS/stats).

*DECLARED UNMODELED:* the real unit status dialog is CPane code (not Script.txt), not a pixel copy of the original — the screen is a declared composition of B93's measured chrome + the parsed UNITSELECT pane centred on the screen (the pane's on-screen origin is inferred, not fixture-measured); only the first unit's scalar status and the owner's 6-unit sheet are rendered; hit points / moves / morale / weapon-armor design stats, the unit-activation button rows (`SELECTUNITSELECT`), the map/unit icon and the HUD unit panel are not rendered; the `SUPPORTEDSELECT` pane is only pinned, not rendered; button/OK/Cancel actions are not wired; only Pillow's default font; the live state is one sim round from the save (no human input); no box, /proc, gdb, game-binary load.
**B94 (s354-b42, slice P52) — WIRE THE B90 FOUNDING LAW INTO THE PLAY LOOP: a new `sim.playai` mode whose AI foundings are decided by the decoded B90 hub law over the live loop's colony pods (no recorded n_bases stream), scored against the forced-seed 30t and 50t traces (`sim/playaicore.py`, `sim/playai.py`).**

*Definition.* `sim.playai` plays the B44/B45 loop (`sim.ai.simulate`) from the golden turn-0 state (the B58 start image for `--new` = `m54b_clean.SAV` bytes; the save itself for `--sav`) with the recorded m289 expansion stream REPLACED by a `LawExpansion` object that applies the decoded B90 founder law to the live world each round, before the AI phases: for every AI faction, every Colony Pod unit (the design-table name `type_name` == `Colony Pod` stands for the decoded plan byte `local_48 == 8`, `shard_014.c:7200`) calls the B90 decoded 25-ring site chooser (`aifoundcore.site_chooser` = `podscan.scan_esi`) at its own tile and dispatches by the B90 `decision(case, esi)`: `found_predicate(8, 0)` (colony plan AND self-argmax) -> founder at the pod's own tile (`World.new_base` + B35 founder facility signature, pod removed, event carries `esi`, `predicate`, `count_before`); esi 1..8 continue; esi >= 9 walk (`walk_target` + the declared 2-tile `_step_pod`); esi None -> no dispatch. The per-round n_bases series is read from the live world (`len(w.bases)`) and from the law's own found/destroy events — it is COMPUTED by the law run, never read from a trace's n_bases column. The run is then scored with the B45 comparator (`sim.play.score`, four fields year/n_bases/bases_ours/units_ours) against the forced-seed 30t trace `evidence/trace_b82a.jsonl` and the forced-seed 50t trace `evidence/trace_b88a.jsonl` in both modes, and the first divergence is named (1-based turn, with the 0-based trace turn shown); the b traces (`trace_b82b`, `trace_b88b`) are the twin recordings asserted equal on all four observable fields in G0; the m289 golden and `sim.play` are untouched. The `--new` / `--sav` CLI plays that mode and prints its scores; with no mode argument the accept runs.

*Accept (runnable).* `python3 -u -m sim.playai` prints `PASS B94: <n>/<n> gates  digest <hex16>` and writes `evidence/b94_playai.txt`; `python3 -u scripts/b94_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate; evidence `evidence/b94_mutate.txt`.

*Parity oracle.* `evidence/trace_b82a.jsonl` (e4bf6767cc3168ec) / `trace_b82b.jsonl` (f31ddcfcd3f649be) forced 30t (A == B on all four fields); `evidence/trace_b88a.jsonl` (53605b446190f342) / `trace_b88b.jsonl` (812c486a6280db34) forced 50t (A == B on all four fields); `evidence/trace_m289_20261110_071759.jsonl` (0af0c4bdce180038) + `sim.play` 30-turn SCORE_NEW/SCORE_SAV == 30 and 30-turn digests 60350ca38ad13e3d / dc80dd91bdec42ad (the 50-turn `sim.play` digests 953df090e2ab3b41 / cacf0e33cf43875d are a different horizon, not asserted here); `programs/saves/m54b_clean.SAV` (74d0f44ab9b9290b); `ghidra_out/shard_014.c` (f2d37c1231a38f1b) `FUN_0055f650`, `shard_015.c` (fcfcc641560d1d64) `FUN_0059ce10`/`FUN_005aa030`; B90 `sim/aifoundcore.py` (`found_predicate`, `decision`, `site_chooser`, `anchor_report`, `scan_rng`).

*Gates.* **G0** pins: input sha16s (forced30 A/B, forced50 A/B, m289 golden, m54b_clean, shard14/15) + trace structure (30/50 rows, years 2151.., start n_bases 18, bases_ours 1, units_ours 6, player 3, trace B rows equal to trace A on all four observable fields) + both modes start at the golden turn-0 (start image sha 74d0f44ab9b9290b, year 2150, 18 bases) and snapshot turns/years; **G1** law table: decoded from the shard bytes via `aifoundcore.anchor_report()`: `FUN_0055f650` plan-byte load, `(local_48 == 8)` predicate, `0x19` ring loop, ring tables, founder call, zero CRT/LCG refs (`scan_rng` non-vacuous); `FUN_0059ce10` `_rand()%3` tuple caps 3/4/5, `%8` slot, score constants, `0x420` loop, founder call; `FUN_005aa030` AI leg CRT vs human leg LCG order; executable predicate truth table `(8,0)->found`, `(8,1)->continue`, `(8,9)->walk`, `(2,0)->non_colony` and chooser parity via `aifoundcore.chooser_probe` (0 mismatches on 26 samples, diff tile (13,1,15,2)); **G2** law-computed schedule: the n_bases series recomputed from the law run equals the snapshots' summed base counts AND equals start 18 + cumulative law found events (decoded-law call counters chooser/predicate/decision > 0); every law-found event has `esi == 0`, `found_predicate(8, esi)` true, a legal land/unoccupied/value>0 site, and `count_before` in program order; the law series is NOT the forced trace series and its first divergence vs forced30 is pinned (1-based turn 4 = 0-based trace turn 3, n_bases 20 vs 18) with the law's 6 founding events at rounds 3,3,4,5,5,6 (faction 6, sites pinned); the anti-copy force is that pinned divergence: a fixture of the trace's n_bases column is the trace itself (divergence none) and fails the pin — MU3 replaces the law expansion with such a fixture and reddens G2; **G3** regression: `sim.play` m289 exact SLICE SCORE 30/30 in `--new` and `--sav` re-measured in this accept, `SCORE_NEW == SCORE_SAV == 30` literals read here, `GOLDEN_NB` 30/30 both modes, 30-turn trace digests pinned (60350ca38ad13e3d / dc80dd91bdec42ad); **G4** scores vs the forced traces: for both modes, score/divergence vs forced30 (30 turns) and forced50 (50 turns) pinned and printed with the first divergent turn+field+sim/golden values (measured: 3/30 div 1-based turn 4 = trace turn 3, n_bases 20 vs 18; 3/50 the same); `--new` and `--sav` observables equal (the start image is byte-equal to the save); **G5** determinism x2: two independent builds give the identical canonical `smac-playai/1` artifact digest == sha256(blob)[:16] == pinned, byte length pinned, blob parses back with pinned shape and `smac-playai/1` schema, evidence written.

*Mutants (Tier A, every gate names its MU).* `scripts/b94_mutate.py` (in-process patches): MU1 G0 pins (forced30 trace pin zeroed); MU2 G1+G5 law table (decoded `local_24 = 3;` cap byte in `FUN_0059ce10` mutated to 4); MU3 G2+G5 anti-copy (the expansion replaced by a fixture that reports the forced trace's n_bases series instead of the law's series); MU4 G3+G5 regression literals reported (29, 30); MU5 G4+G5 score/divergence blinded (score_obs returns 0/None); MU6 G5 digest salted; MU7 G1+G5 spurious spaced `_rand(` injected into the `FUN_0055f650` body bytes (b55_rng non-empty); MU8 G1+G5 `FUN_0055f650` plan predicate `(local_48 == 8)` -> 9; MU9 NO-OP.

*DECLARED UNMODELED:* the plan byte `local_48 == 8` is stood in for by the design-table name `Colony Pod` (the loop carries no plan array); the startup placement law (`FUN_0059ce10` caps 3/4/5, the 0x420 offset-table chooser) is statically decoded in the law table but NOT run to rebuild the start image (the start is the golden turn-0); the `FUN_0055f650` non-colony plan arms and message leg beyond the dispatch table; pod movement remains the declared 2-tile `_step_pod` fixture and the pod walk target the B14 `walk_target`; no RNG is modeled (B90: the hub founding decision has zero CRT/LCG references); the human slot is the B66 human model (`sim.humanparity.human_model`); destroys are not produced by the law mode (no AI/AI combat in the loop); the forced-seed traces' trajectory is a separate sample from m289 and every score is a reported measurement, never ratcheted; no box, /proc, gdb or game-binary load.
**B97 (s354-p0, slice P55) — CAMPAIGN REGRESSION BOARD: every settled v2 rung's accept command + recorded PASS digest in one manifest, run with a short per-rung timeout, classified OK / CHANGED / FAIL (`sim/regress.py`, `sim/regresscore.py`, `data/regress_manifest.json`, `scripts/b97_mutate.py`; s354 lane p0 authors this rung).**

*Definition.* `data/regress_manifest.json` is the manifest snapshot of the settled v2 rungs: the 48 result lines `- B<n>: ... <digest>` in `NEXT_PROMPT.md` inside the span B42-B93 (B43/B57/B70/B78 have no result line; `EXPECT_SPAN`), each with its accept argv (`python3 -u -m sim.<mod>`; B45 `sim.play --new --turns 50 --seed 137844099`, B46 `sim.ui --shot`), its recorded PASS digest, its gate count, and a provenance evidence path. `sim.regress` loads the manifest, runs each accept as a child process from the repo root with a short per-rung timeout (30 s), parses the `PASS|FAIL B<n>: <g>/<g> gates [red=...] digest <hex16>` line from stdout, and classifies each rung against its recorded PASS digest: **OK** = exit 0 and printed digest == pin (and printed rung id == entry rung); **CHANGED** = exit 0 with a PASS line whose digest differs from the pin (or the module now prints a later rung id); **FAIL** = nonzero exit, timeout, or no/malformed PASS line. It prints one line per rung (`OK/CHANGED/FAIL B<n> pin ... got ... printed ... gates ... rc ...`), a `SUMMARY rungs=.. ok=.. changed=.. fail=..` line, and writes `evidence/b97_regress.txt` (gate rows + 48 rung lines + summary + model digest + live-table digest + budget). A `known_drift` ledger (11 entries) in the manifest records which non-OK rows are already-known decay (stale pin moved by a later rung / superseded rung / missing local-install fixtures) so a NEW red rung is caught by G3; the board reports drift, it never repairs another rung's evidence or pins. NEXT_PROMPT lines OUTSIDE the manifest snapshot (the board's own B97 result line, any later rung B94+) are declared outside the snapshot and ignored by G0 except for the pinned self-line. No box, no /proc, no gdb, no game-binary load.

*Accept (runnable).* `python3 -u -m sim.regress` prints `PASS B97: <n>/<n> gates  digest <hex16>` and writes `evidence/b97_regress.txt`; `python3 -u scripts/b97_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named killer per gate. Runtime budget (stated): one full board pass = 48 subprocess accepts measured 68-72 s wall on this box (slowest B75 7.3 s, B92 6.4 s, B89 6.3 s; floor 0.03 s); per-rung timeout 30 s -> hard worst-case cap 48 x 30 = 1440 s; the accept runs the board ONCE per invocation and recomputes the classification rows a second time over the same captures for the x2 determinism check.

*Parity oracle.* The 48 `- B<n>:` result lines of `NEXT_PROMPT.md` (rung id, gate count where stated, digest - parsed, not copied), each rung's own `evidence/b<nn>_<mod>.txt` PASS/FAIL line, and the recorded PASS digests themselves (the pins). Measured baseline on origin/main 678a266: 37 OK / 9 CHANGED / 2 FAIL (B49 FAIL 3/7 gates digest c50bfc1b078fd6a3, B56 FAIL 7/8 red=G2 digest 6a26d32e508dd282 - both from `programs/saves/auto/*.SAV` overwritten 2026-12-16 22:17-22:23 by box runs, 13 saves scanned vs 17 recorded: autosave years 2208..2212 chain drift; B45/B58/B53/B64/B65/B67 CHANGED because a later rung moved the shared model digest; B60/B62/B63 CHANGED because the module now prints its successor B66/B68/B64).

*Gates.* **G0** manifest pins: canonical manifest sha16 pinned; 48 entries, unique rung ids == `EXPECT_SPAN` (B42-B93 minus the 4 no-result-line rungs); every manifest rung's NEXT_PROMPT line digest agrees and 46/48 lines state a gate count (B67/B93 lines state none) which must equal the manifest; NEXT_PROMPT lines outside the snapshot must be > B93 with the B97 self-line present and equal to the board's own digest 5/5; every accept argv is a `python3 -u -m sim.<mod>` command whose module file exists and whose evidence file exists; known_drift keys are manifest rungs and its length is 11; **G1** classifier matrix (independent literal expectations): exit 0 + matching digest -> OK; exit 0 + different digest -> CHANGED; exit 0 + printed rung id != entry -> CHANGED; exit nonzero with a valid PASS line -> FAIL; exit 0 with no PASS line -> FAIL; timeout -> FAIL; malformed gates count -> FAIL; FAIL word with rc 0 -> FAIL; **G2** named self-checks through the real child-process runner: a deliberately corrupted pin on a synthetic rung whose command prints the true digest is flagged CHANGED, a synthetic exit-nonzero command is flagged FAIL, and a matching-pin control is OK; **G3** live board: every manifest rung runs once (30 s timeout), exactly one line per rung, printed status in {OK,CHANGED,FAIL}; each status independently re-derived from the captured returncode + stdout + pin equals the printed status; summary counts == tallies == `SUMMARY` line == pinned `EXPECT_COUNTS` {ok 37, changed 9, fail 2}; the non-OK rung set equals the `known_drift` key set (ledger equality) and no non-OK row is outside it; a synthetic non-OK row outside the ledger reddens the check; a second classification pass over the same captures gives identical rows; **G4** determinism + digest + evidence: the board model blob (manifest canonical + self-check transcript + drift ledger) digested twice - the G2 transcript plus a second independently executed self-check transcript - gives the identical digest == pinned literal; the live-table digest (rung/status/got/printed/gates/rc rows) equals its pinned literal; `evidence/b97_regress.txt` carries the G rows, 48 rung lines, summary and digest; PASS line printed.

*Mutants (Tier B, one named killer per gate + NO-OP).* `scripts/b97_mutate.py` (in-process patches): MU1 G0+G4 manifest pin corrupted; MU2 G1+G2+G3+G4 classifier treats CHANGED as OK; MU3 G1+G2+G4 exit-nonzero with a PASS line -> OK; MU4 G2+G4 corrupt-pin self-check expectation altered; MU5 G2+G4 exit-nonzero self-check expectation altered; MU6 G3 summary counts salted; MU7 G0+G3+G4 known_drift ledger emptied; MU8 G4 model digest salted; MU9 NO-OP; MU10 G4 live digest salted; MU11 G3 counts pin corrupted. The live 48-accept pass is exercised by the accept itself (runtime budget), not per mutant: the harness runner REPLAYS the committed capture table (evidence/b97_regress.txt rung lines) so the stub reproduces the live 37/9/2 composition and live digest exactly; the three self-check commands still run for real.

*DECLARED UNMODELED:* the board runs the settled accepts as recorded, it does not re-derive their claims or pin new digests; the 11 non-OK rows are reported decay, not fixed (B49/B56 depend on the mutable local install `programs/saves/auto`, the CHANGED rows on stale pins/superseded modules - no rung's evidence or pin is edited by B97); the manifest is a snapshot of the B42-B93 span (later rungs and the board's own B97 line are outside it until re-pinned); the live-table digest pin is a box-state pin (it moves if the local install fixtures move, which is the decay the board exists to report); per-rung runtime is measured once and not enforced as a budget beyond the 30 s timeout; child stderr is captured but not compared; no concurrency (sequential, deterministic order = manifest order); no box, /proc, gdb, game-binary load.

**B98 (s354-b41, slice P56) — COMBAT BATCH 5: the `0x6784a0`-ring air-drop landing + damage-calc tail of `FUN_004cf4c0` and the full `FUN_004fe310` base-factor 2/3/4 arms (`sim/combat5.py`).**

*Definition.* B92 left two declared tails: (i) the `0x6784a0`-ring landing tail of the air drop (`FUN_004cf4c0`, shard_012.c:1879-2200) — B92 modeled only a legality check + target-tile move + a damage add on a foreign base, without the 8-tile arrival ring, the friendly/allied landing predicates, or the real post-landing tail; and (ii) the `FUN_004fe310` base-factor arms "beyond the decoded clauses" (shard_012.c:29462-29516) — B92's `combat4.base_factor` substituted local guesses (`base_at(def tile)` owner for the `DAT_00985b7c` base global, `wstr` sign for the weapon/armor psi table bytes, and `b.owner == defn.owner` for the `985b7c` owner compare). B98 ports both to the byte body:
1. **`base_factor5(att, defn, w)`** — exact `FUN_004fe310(owner, tx, ty, def_tid, att_idx)` (called from `FUN_004febe0` at shard_012.c:29997 as `((&DAT_00933286)[iVar7], local_1c, local_18, param_2, param_1)`: attacker owner, defender tile, defender unit index `param_4`, attacker unit index `param_5`). Order: sea `(b0&0xe0)<0x60` → 2; `(flags&1) && (b2&0xf)<8` → 2; base clause A (`flags&0x20`, `(b0&0xe0)>0x3f`, attacker exists): return 2 when `att.owner==0` OR `w.base_985b7c_owner>=0 && ==att.owner` OR `(att tid<0x40 && (char)weapon_record[weapon_idx*0x10]<0)` (psi); `c = (b5&0xc0)>0x40 ? 1 : 0`; base clause B (same flags, `c==0`): runs when `triad(defender)!=2` AND (attacker absent OR ((att tid>0x3f OR attacker weapon record byte0 >= 0) AND (`985b7c<0 || 985b7c owner != att.owner`))) — then `c=2` if (`985b7c owner == att owner`, unreachable when guard passed with an attacker) OR (`def tid<0x40 && (char)def weapon record byte0 < 0`, psi) else `c=1`; base clause C (`flags&0x200000`, `c==0`, attacker absent OR attacker triad land `0`) → `c=1`; return `2+c` (2/3/4). Unit-type record `0x98ad88` stride 0x34: `+0x24` (0x98adac) chassis/domain index into `0x92ae80` stride 0x90 (`+1` = triad), `+0x25` (0x98adad) weapon index into `0x92b950` stride 0x10 (byte0 signed strength: `<0` psi, `==0` non-combat), `+0x27` (0x98adaf) reactor, `+0x2a` (0x98adb2) class.
2. **`airdrop5(u, tx, ty, w, rng, marks=3)`** — full `FUN_004cf4c0` tail: same five refusal checks as B92 (range/sea/foreign-unit/non-combat/air-defence), `marks&2 == 0` preview return (1); `local_8` friendly presence (human dropper `owner==w.own_player` → 1; else target tile `(flags&3) && owner<8 && owner==own_player`, or `985ae8&0x80`, else the 8-ring scan for such a tile; else 0), `local_14` landing permission (human → 1; else `985ab8 & 4` when not allied, `985ab8 & 0x8000` when allied; 0 when `local_8==0`); the **8-tile arrival ring** at `0x6784a0`/`0x6784c4` (x = `+1,+2,+1,0,-1,-2,-1,0`, y = `-1,0,+1,+2,+1,0,-1,-2`, shared with `sim.units.DIR_DX/DY`) with wrap when enabled: per in-bounds index draw CRT `_rand()`, `v = r%10 + 50`, then `i>5 || i<1` (indices 0,6,7) → `r%10+25`, and `i==5 || i==1` → `-10` (so 1,5 = `40..49`; 2,3,4 stay `50..59`; 0,6,7 = `25..34`); then tile occupancy: `(flags&3) && owner<8 && owner!=dropper` → own base `v+100`, allied base `v+0x44c` (1100), non-allied base `v+0x2b5c` (11100); strict `<` argmin keeps the earliest index; `local_c<0` → 0; message `MADEAIRDROP` when `dr<=DAT_0092a280` else `MADEORBITAL` only when `local_8 && owner!=own_player`; flags `|= 0x20`; non-combat (`weapon byte0==0`) consumes movement (`0x100`); unit tile set to the TARGET `(tx,ty)` via `FUN_005ab320` (the ring index only chooses the arrival tile for the `FUN_00550350` animation when `local_8 && local_14`); **damage-calc tail**: `FUN_004e34f0(tx,ty)` base lookup — **no base at target**: `damage += 2*reactor` then clamp to `cap-1` where `cap = class==0x0c ? 1 : 10*clamp(reactor,1,3)` (i.e. `min(damage+2*reactor, cap-1)`); **foreign base at target** (owner != dropper and not allied): capture (base owner := dropper, `damage = 0`, and when `1<<(dropper&0x1f)` bit is clear in `DAT_00985b10` consumes movement); own/allied base: no change. This RE-TESTS B92's G3 foreign-base damage vector (2/9/29): the true body adds the damage on a **non-base** tile, and captures on a foreign base (B92 inverted the branch); `combat4.airdrop` is left untouched so B92's digest stays pinned.
3. **`febe0_5(att, defn, w, param_5=0)`** — `combat4.febe0` with `local_20 = base_factor5` (the B92 `base_factor` is swapped in-process and restored), so factor 3/4 arms drive `d = local_20*i14`, `md`, row 25 (needs `local_20==2`), row 26 (needs `local_20>2`).

*Accept (runnable).* `python3 -u -m sim.combat5` prints `PASS B98: <n>/<n> gates  digest <hex16>` and writes `evidence/b98_combat5.txt`; `python3 -u scripts/b98_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`.

*Parity oracle.* `ghidra_out/shard_012.c` `FUN_004fe310` (29462-29516), `FUN_004cf4c0` (1879-2200), `FUN_004e34f0` (13250-13290), `FUN_004febe0` fe310 call (29997); the 8-ring `0x6784a0`/`0x6784c4` bytes as recorded in `evidence/m248_region_values.txt:3` and `sim/units.py` `DIR_DX/DIR_DY`; `data/alpha.json` WEAPONS row 12 (`Psi Attack`, strength -1), CHASSIS col 9 triad, PLANS row 12 Artifact; B92 `sim.combat4` digest `ca850e1e579de04b`; B52/B69/B76/B85 digests.

*Gates.* **G0** pins: the two function spans + the exact source anchors (`0x6784a0`, `% 10 + 0x32`, `0x19`, `-10`, `+ 100`, `+ 0x44c`, `+ 0x2b5c`, `* '\x02'`, `== '\f'`, `0x985b7c`, `0x92b950`, `0x92ae81`, `0x98adac`, `0x200000`), ring tables == `sim.units` + evidence, type-record offsets, alpha psi/plan/chassis pins; **G1** base-factor 2/3/4 arm vectors: sea, base nibble, clause A (owner 0 / 985b7c owner == att owner / native psi attacker tid<0x40) with negatives, c-from-b5, clause B (defender native psi → 4; plain → 3; air defender → skips; non-land-attacker guard; 985b7c owner == att); clause C (land att → 3, air att → 2); B92-vs-true divergence on the 985b7c/foreign-base row; **G2** febe0_5 integration: factor 3 and 4 arms give `d = 2*factor*ap(d0,26)`, `md` 50/100, row 26 fires only when factor >2, B92 restore asserted; **G3** 8-ring scoring: index score classes 25/34 (`0,6,7`), 40 (`1,5`), 50 (`2,3,4`), strict-argmin ties, in-bounds-only rand consumption, wrap, own/allied/enemy base offsets (+100/+0x44c/+0x2b5c) with vectors; **G4** landing tail: no-base damage vectors (2, 9, 29 + class 0x0c → 0 + cap boundary), foreign-base capture (owner, damage 0, MP bit 0x985b10 both ways), own/allied base unchanged, B92-vs-true correction vector; **G5** landing predicates and marks: human vs AI local_8 (tile / ring scan / none), local_14 (allied 0x8000 vs non-allied 0x4), message MADEAIRDROP/MADEORBITAL, flags 0x20, non-combat MP, preview marks&2; **G6** determinism x2; **G7** live re-measure B52/B69/B76/B85 **and B92** `ca850e1e579de04b` unchanged.

*Mutants (Tier A, every gate names its MU).* `scripts/b98_mutate.py`: MU1 G0 `TYPE_OFF` class offset pin shifted; MU2 G1 clause A attacker-owner-0 arm dropped; MU3 G1+G2 clause B defender native-psi c=2 arm dropped (febe0_5 factor 4 becomes 3); MU4 G1 clause C attacker-land arm fires for air attackers; MU5 G2 `febe0_5` clamps the factor to <=2 (row 26 never fires); MU6 G3 allied/enemy base ring offsets swapped; MU7 G3 tie rule `<=` (later index wins); MU8 G4 no-base damage add halved; MU9 G4 foreign-base capture branch removed; MU10 G5 local_8 ring scan dropped; MU11 G6 gate row text salted per call; MU12 G7 B92 regress digest pin zeroed; MU13 NO-OP. Measured `RUN PASS 12 mutants, NO-OP MU13` (`evidence/b98_mutate.txt:15`).

*DECLARED UNMODELED:* `FUN_005832b0` road-bonus value stored for the animation (`FUN_0056df40`); the animation itself (`FUN_00550350`, direction `local_c^4`) and UI centering (`FUN_004737e0`, `FUN_005ab240`, `FUN_005a2d60`); the 25-ring air-defence scan and `FUN_005b2fa0`/`FUN_00555030` interiors remain supplied predicates (B92); the global `DAT_00985b7c` base index, `DAT_00985ab8` diplomacy flags and `DAT_00985b10` bitmask are supplied world inputs; CRT `_rand` is an injected stream (B83 owns the law); human/AI dialog message strings; PRNG seed; no box, /proc, gdb, game-binary load.

**B95 (s354-b43, slice P53) — PER-TURN RNG DRAW SCHEDULE ON THE BOX: with the forced clock 0x12345678 record the CRT srand state and the game LCG state (ds:0x999fa0) at each turn boundary 0..10 in a gdb run from m54b_clean, invert the LCG (B83 law) to count draws consumed per turn, record TWICE and prove both runs equal (`sim/drawsched.py`, `sim/drawschedcore.py`; s354 lane b43 authors this rung).**

*Definition.* The two clock-seeded RNGs of the original (B83: CRT `_rand` state in the TLS ptd block at +0x14, `shard_023.c:195-220`, default 1; game LCG at `ds:0x999fa0`, `shard_020.c:15694-15708`) are seeded through `timeGetTime()` at the B82/B88 seed sites. Under the forced clock 0x12345678 (B88 hook semantics: set `$eax=0x12345678` after each seed-site `timeGetTime` call) a gdb hook `evidence/b95_hook.gdb` extends the B88 hook with THREE instruments: (a) at `0x64c6ee` (after `FUN_0064c6e0` stored the srand argument) it records the ptd pointer `$ptd=$eax` so the CRT state later reads `*(u32*)($ptd+0x14)` from process memory (not the forced argument); (b) a boundary breakpoint at `0x51f554`, the instruction right after the new-turn year store `mov %eax,0x985b00` at `0x51f54f` in `FUN_0051f320` (`shard_013.c:10936-10937`: `DAT_00985afc = DAT_00985afc + 1; DAT_00985b00 = FUN_005b2c00(DAT_00985afc);`), printing `BOUNDARY year=<0x985b00> round=<0x985afc> crt=<0x%08x> lcg=<0x%08x>`; (c) an LCG-seed logger at `FUN_00625ad4` entry (`0x625ad4`: `LCG_SEED arg=... ret=... year=... round=... lcg_before=...`). The hook is attached EARLY (right after `terran.exe` appears, before the boot seed sites run; the boot sequence prints `TIMEHOOK 5804b6`, `CRT_SRAND 305419896`, `TIMEHOOK 5804c1`, `LCG_INIT 305419896`, `BOUNDARY t=0 year=0 round=0 crt=0x12345678 lcg=0x12345678 src=seed`). Boundary 0 is the seeded start state (305419896 each; the year global is still 0 at boot; the save load sets year 2150 round 50 before boundary 1); boundary k (1..12) is the post-year-store state at year 2150+k (rounds 51..62). The hook needs signal forwarding for Wine's async signals (`SIGUSR1` etc., else gdb stops/detaches on the first `SIGUSR1`) and **no** breakpoint on the generic XOR-swap helper `FUN_006259da` (called ~6000x by the load loop on non-LCG pointers). Two independent fresh sessions from `programs/saves/m54b_clean.SAV` on n100 Wine (fresh launch, early gdb attach with the hook, `m54a_load.py` LOAD, `smac_play.py --turns 12 --timeout 300 --no-escape 4000 --tag b95a|b95b --no-orders --no-verify --verbose`) record `evidence/b95_gdb_a.log` / `evidence/b95_gdb_b.log` (+ traces `evidence/trace_b95a.jsonl` / `trace_b95b.jsonl`). **Decoded reseed**: the LCG is re-seeded at the start of every round from round 55 on — `FUN_00625ad4(DAT_0092a380 + DAT_00985afc * 0xd)` at `shard_013.c:8179` (call site `0x519d35` in `FUN_00519b00`, condition `DAT_00985aec * -10 + 0x4b <= round`, DAT_00985aec=2 -> round >= 55) with `DAT_0092a380 = 9661` (`evidence/p29_rng.txt:50`): recorded args 10376, 10389, 10402, ... = 9661 + 55*13, +56*13, ... — so the turn's LCG chain is `prev -> seed.arg -> next` (a reseed is not a draw); an interval whose states do not reconcile against the recorded seed events is a FAIL. The gate prints the per-turn `(crt_steps, lcg_steps)` table for the 13 recorded boundaries (12 intervals; includes the required 0..10), asserts the two box runs are equal (all boundary states incl. ptd/src + all LCG_SEED events incl. lcg_before, globally and per boundary) and re-derives every count from the recorded states with `sim.rng` (`crt_inverse` / `lcg_inverse` walks + forward `crt_step` / `lcg_forward_n`).

*Accept (runnable).* `python3 -u -m sim.drawsched` prints `PASS B95: <n>/<n> gates  digest <hex16>` and writes `evidence/b95_draws.txt`; `python3 -u scripts/b95_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate. No box, /proc, gdb or game-binary load in the accept (the box capture is a committed evidence artifact).

*Parity oracle.* `evidence/b95_hook.gdb` (committed hook), `evidence/b95_gdb_a.log` + `evidence/b95_gdb_b.log` (raw gdb logs: forced seed sites, CRT_SRAND/LCG_INIT, BOUNDARY lines, LCG_SEED lines), `evidence/trace_b95a.jsonl` / `trace_b95b.jsonl` (driver traces: header start, pid/seed independence, 12 rows years 2150..2162), `ghidra_out/shard_013.c:10936-10937` + `programs/terran.exe` disasm `0x51f535-0x51f554` (year store) and `shard_013.c:8179` (reseed law), `sim/rngcore.py` (B83 inverses/steps), `evidence/p29_rng.txt:50` (DAT_0092a380 9661), `evidence/b88_hook.gdb` / `evidence/b88_gdb_a.log` (B88 baseline).

*Gates.* **G0** pins + seed states: hook sha16 and its 10 `break *0x...` addresses (8 B88 + `0x51f554` + `0x625ad4`) + memory-read expressions + `set $eax = 0x12345678` + `set $ptd = $eax`; both log sha16; forced clock at every TIMEHOOK line == 305419896; CRT_SRAND / LCG_INIT states == 305419896; both logs bind all 10 breakpoint addresses; boundary bp `0x51f554` fired in both logs; forced clock at the two fired TIMEHOOK sites `5804b6`/`5804c1` (of 5 seed bps in the hook; the rest not hit in a 12-turn run); trace sha16 A/B printed and pinned; BOUNDARY t=0 seed row 305419896/305419896 year 0 round 0; yearstore boundaries 2151..2162 rounds 51..62 consecutive; traces 12/12 rows 2150..2162, distinct pids + harness seeds, trace years == gdb boundary years; **G1** two runs equal: the 13 (crt, lcg) boundary state pairs AND the LCG_SEED event lists equal between run A and run B (0 mismatches), synthetic one-step boundary and one-bit seed-arg probes flagged; **G2** inversion + re-derivation: each interval inverse-walks exactly with `crt_inverse` / `lcg_inverse` through the recorded seed chain, forward `crt_step`^n / `lcg_forward_n` re-derives the next state, independent explicit-loop recompute agrees, every interval reconciles, counts > 0 and < cap, seed year == interval year, reseed law `arg == 9661 + round*13` round >= 55 ret == 0x00519d3a, all 9 LCG_SEED events law-checked in both runs (1 boot arg=clock ret 0x005804c7 + 7 chained + 1 trailing reseed law; seed set = chained + 2), totals == sums; **G3** per-turn table printed and pinned rows + table sha16; **G4** determinism x2 + artifact `smac-drawsched/1` (pinned digest, byte length, shape) incl. both runs, seeds and reconciled intervals.

*Mutants (Tier A, every gate names its MU).* `scripts/b95_mutate.py`, one named mutant per gate + NO-OP control (in-process patches, B88 style): MU1 forced clock->1 (G0+G2+G4); MU2 parse_log zeroes seed reads (G0); MU3 hook sha16 pin zeroed (G0); MU4 boundary comparator blinded to crt (G1); MU5 forward re-derivation disabled (G2+G3+G4); MU6 ROWS_PIN row shifted (G3); MU7 digest salted (G4); MU8 intervals drop last turn (G2+G3+G4); MU9 SHA_GDB_A zeroed (G0); MU10 parse_log drops LCG_SEED events (G2+G3+G4); MU11 run-B seed arg bit flipped (G1+G2+G4); MU12 SHA_TRACE_A zeroed (G0); MU13 NO-OP.

*DECLARED UNMODELED:* the gdb hook records states at turn boundaries only (no per-call stack, no caller attribution — B96 `sim.rngattr` owns the static census attribution); the hook's `$ptd` is captured at the startup CRT_SRAND breakpoint (a mid-run CRT reseed would write the same thread's ptd, and a CRT reseed that broke the inverse walk is a visible FAIL, not modeled); the LCG_SEED logger is on the named `FUN_00625ad4` path only (a direct write to `0x999fa0` not through it would be a FAIL, not modeled; the ~6000 generic `FUN_006259da` calls are not LCG seeds); round LCG reseeds: the post-seed global is not re-read (the boot seed is confirmed by LCG_INIT; each round seed is confirmed only by the next boundary's orbit reconciliation); the 12-turn run fires TIMEHOOK at `5804b6`/`5804c1` only (the other three hook seed bps `5b0a01`/`5b0a07`/`5907f5`/`591051` are declared in the hook, not hit in this run); the traced runs stop at year 2163 (12 intervals; the required 0..10 schedule is the first 10); the boot seed happens before the save load so the seeding draws and load draws belong to turn 0's interval; wall-clock/OCR harness fields in the traces are excluded; no RNG consumption ORDER is modeled and no sim replay is promised; no box in the accept.

**B105 (s355-b46, slice P63) — CITY/REPORT LIST SCREEN FROM LIVE STATE: render the owner's bases with size/production from the live sim model state over the same 800x600 chrome harness as B93/B99 (`sim/reportscreencore.py`, `sim/reportscreen.py`).**

*Definition.* `sim.reportscreen` advances the live sim model one round exactly as B93/B99 (`sim.ai.simulate(m54b_clean.SAV, planet.MP, alpha.json, 1)`), takes the human player `own_player` (3, UNIV) and renders a **city/report list view**: one row per base in the live World owned by that player, each row carrying the base name, its SIZE (live `pop`), and its current PRODUCTION (`sim.basescreencore.item_name`: design-table ids 0..63, alpha FACILITIES ids >=64 shifted by 1, sentinel ids -39/-38/0xFFFFFFDA -> `(none)`, unknown -> `ITEM <q>`). In the live World the owner holds 1 base (University Base, pop 3, queue 2 = Scout Patrol, 28,42); the generalized row builder is proven against the other owners in G1 (e.g. owner 2 has 4 bases). Layout: (a) background = shipped `programs/Icons.pcx` 800x600 (sha16 pinned); (b) the B93 measured chrome from `evidence/fixtures/m45a_post.png` (top menu EXPLORE/DISCOVER/GOVERNOR/BUILD/CONQUER, tabs RESOURCE/SUPPORT/PSYCH, left NUTRIENTS unmodeled `-` / MINERALS base-0 storage / ENERGY base-0 gross as B99), right panel retitled `CITY REPORT` holding 5 summary rows (`OWNER`, `BASES`, `POPULATION`, `PRODUCTION` = the FIRST (selected) base's production, `ENERGY`); (c) the parsed Script.txt `PRODQUEUE` listbox pane (props `xs=500`, `listbox` + 3 buttons Help/Workshop/Design Unit) laid out with the B55/B68/B93 pane stacking convention (PAD=8, HDR=30, ROW_H=20, OK/Cancel chrome) anchored at B93's `QUEUE_ORIGIN` (139,402); its caption is the report header `City Report <FACTION> - <n> base(s)` (Script.txt carries no dedicated city-report pane: the PRODQUEUE listbox geometry is reused as the list container, declared UNMODELED); the listbox rows are the owner's base rows.

*Accept (runnable).* `python3 -u -m sim.reportscreen` prints `PASS B105: <n>/<n> gates  digest <hex16>` and writes `evidence/b105_reportscreen.txt` (gate rows + text digest) + `evidence/b105_reportscreen.png`; `python3 -u scripts/b105_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named killer per gate.

*Parity oracle.* live base records of `programs/saves/m54b_clean.SAV` (sha16 74d0f44ab9b9290b; 18 bases / 81 units after one round, year 2150, own_player 3; owner bases = [0] University Base pop 3 queue 2 xy 28,42; owner 2 has 4 bases, owner 4/5 3 each, owner 6 4, owner 1 2, owner 7 1); `sim.base.decode` of save base 0 (name/owner/pop/growth/storage/queue/gross/c4); `data/alpha.json` (sha16 bac04f33eb692085) FACTIONS 7 row 3=UNIV, FACILITIES 71; `script_parsed.json` (sha16 3bd5acf76a8bbfe8, 1357 panes) PRODQUEUE props xs=500 caption `$BASENAME0 Production Orders`; `programs/Icons.pcx` (800x600, sha16 e1e7e213717bb350); `evidence/fixtures/m45a_post.png` + `evidence/m54a/ocrscan.json`; `scripts/smac_play.py` BASE_WORDS; B93 `sim.basescreencore` MENU/TABS/STAT_RECTS/QUEUE_ORIGIN.

*Gates.* **G0** pins: script_parsed 1357 panes + PRODQUEUE xs=500 caption `$BASENAME0 Production Orders` + widgets `[caption,listbox,button,button,button]` + buttons Help/Workshop/Design Unit; alpha sha16 + FACTIONS 7 (row 3 UNIV) + FACILITIES 71; Icons.pcx (800,600) sha16 e1e7e213717bb350; fixture (800,600) sha16 f9d1a85e04ee71bc; ocrscan m45a labels; smac_play BASE_WORDS; sav sha16 74d0f44ab9b9290b; **G1** live owner-base state: one-round World has 18 bases / 81 units / year 2150 / own_player 3; owner (3) bases == [0] only: University Base pop 3 queue 2 production `Scout Patrol` 28,42 equal to `sim.base.decode` of save base 0 (name/pop/queue/growth/storage/gross) and `world.type_name(2)`==Scout Patrol; faction label UNIV; the generalized `owner_rows(world, alpha, 2)` yields 4 rows (i 1,2,6,10; names `Gaia's Landing`, `The Hive`, `U.N. Headquarters`, `People's Endeavor`; sizes 3,4,3,4; productions `ITEM 130`,`ITEM -6`,`ITEM 128`,`ITEM 131`) and `owner_bases(world, 5)` yields 3 (i 4,12,16) — an alternate owner's model digests differently from the owner's; item-decoder semantics tested: sentinels -39/-38/0xFFFFFFDA -> `(none)`, alpha FACILITIES id 65 -> FACILITIES row 64 name, unknown -1 -> `ITEM -1`, production == `item_name(queue)` with the live queue 2; save baseline sv.year == world year == 2150 and sv.own_player == world own_player == 3; **G2** pane geometry from the parsed Script.txt PRODQUEUE props (xs=500, listbox+3 buttons, 0 caption from Script -> header substituted): caption `City Report UNIV - 1 base`, rect from xs=500 and stacked rows (1 row, 3 buttons, OK/Cancel chrome) at QUEUE_ORIGIN (139,402), every child rect inside the pane and inside 800x600, an alternate faction label changes the caption, an extra row changes the pane height; **G3** screen content: menu 5 labels (independent pinned EXPECT_MENU), tabs 3 (EXPECT_TABS), stats 3 (MINERALS=0 base-0 storage, ENERGY=2 base-0 gross, NUTRIENTS `-`), right panel title `CITY REPORT` + 5 live summary rows at rects (608,61+11i,788,72+11i), list row `UNIVERSITY BASE size 3 production Scout Patrol`, every rect inside the screen, a +1 base-size perturbation changes the digest; panel rows recomputed from the list: size 4 -> POPULATION 4, a 2-row list (7) -> BASES 2/POPULATION 10 with PRODUCTION = the FIRST row, empty list -> BASES 0/POPULATION 0/PRODUCTION `(none)`; **G4** render: PNG 800x600 RGB, two renders identical bytes, render != Icons.pcx background (changed-pixel bbox != None), PNG sha16 pinned, text digest lines complete (header + 1 ROW + totals), model digest == sha16(canonical JSON) == pinned; **G5** determinism x2: two independent evaluates give identical rows/model/digest, PASS printed, evidence PNG + txt written.

*Mutants (Tier B, one named killer per gate + NO-OP).* `scripts/b105_mutate.py` (in-process patches): MU1 G0 icons pin corrupted; MU2 G1+G2+G3+G4+G5 live owner swapped to faction 2 (owner bases 4 -> G1 list/parity, G2 caption/rect, G3 rows, G4/G5 pins fail); MU3 G2+G3+G4+G5 report caption header left unsubstituted (`City Report $FACTION - $N`); MU4 G3+G4+G5 list row text stripped of its production field; MU5 G4+G5 digest salted; MU6 NO-OP; MU7 G3+G4+G5 layout MENU constant corrupted; MU8 G3+G4+G5 layout TABS constant corrupted; MU9 G3+G4+G5 stat_value forced to constant 9; MU10 G1+G3+G4+G5 row productions blanked in owner_rows. Measured `RUN PASS 9 mutants, NO-OP MU6` (`evidence/b105_mutate.txt:11`).

*DECLARED UNMODELED:* Script.txt has no dedicated city-report pane — the B93 PRODQUEUE listbox geometry is reused as the list container with a declared report header; the real city report is CPane code, not a pixel copy of the original; only the owner's scalar base list (name, size, production) plus the 5 summary rows are rendered — no base icons/thumbnail, no coordinates/growth/storage columns, no per-faction comparison, no scroll, no click/selection wiring, no governor/report tabs; only Pillow's default font; the live state is one sim round from the save (no human input); no box, /proc, gdb, game-binary load.

**B103 (s355-p0, slice P61) — REGRESSION DRIFT TRIAGE: give every one of B97's 11 `known_drift` entries a derived disposition from the FROZEN pre-B103 state, update the stale pins with cited justification, and mark the autosave-clobbered rows environment-dependent (`sim/regresscore.py`, `sim/regress.py`, `scripts/b103_mutate.py`, `data/regress_manifest_b97.json`; s355 lane p0 authors this rung).**

*Definition.* B97 recorded 11 non-OK rows as an `EXPECT_COUNTS`/ledger bookkeeping device, not as dispositions. B103 freezes the pre-B103 state verbatim: `data/regress_manifest_b97.json` is a byte copy of the B97 manifest whose canonical sha16 is `be03a096fc89607f` (11-entry `known_drift`), and `evidence/b97_regress.txt` (sha16 `a835aa5053ac93db`) freezes the recorded pin-vs-live comparison (48 rung rows lines 9-56, SUMMARY line 57 `rungs=48 ok=37 changed=9 fail=2`; the 11 non-OK rows at lines 11 B45, 15 B49, 19 B53, 22 B56, 23 B58, 25 B60, 27 B62, 28 B63, 29 B64, 30 B65, 32 B67). `derive_dispositions(frozen_manifest, frozen_rows)` reads ONLY those frozen artifacts (never the rewritten pins) and classifies every one of the 11 entries: **stale-pin** when the frozen row is CHANGED with the same printed rung (pin != live digest) -> pin updated to the frozen live digest (B45/B53/B58/B64/B65/B67, 6 rows); **stale-pin (superseded)** when the frozen row is CHANGED with a different printed rung -> pin updated to the successor module's live digest, row stays CHANGED because the module now prints the later rung, named explained-but-unfixed (B60->B66 `f6d3159e570d500d`, B62->B68 `ddc72b9598435a01`, B63->B64 `8fb8e0cc36e7c2c7`, 3 rows); **environment-clobbered** when the frozen row is FAIL and the save corpus verifies the cause -> `programs/saves/auto` autosaves 5..1 were rewritten 2026-12-16 22:22-22:23 to years 2168..2172 (the expected 2208..2212 chain is absent from all 17 corpus saves; B56's 17-save/136-row SE digest is `9a574116c6fb750d` vs expected `68fd5fcc19aa09ee`), expected corpus not recoverable locally -> priced as environment-dependent with the cause, pins unchanged (B49/B56, 2 rows); any other frozen status is **true unexplained drift** (named explicitly, must be 0). 11/11 have a disposition, 0 unexplained. The manifest is then rewritten once: the 9 stale/superseded pins updated to their frozen live digests with justification, `known_drift` reduced to the 5 remaining non-OK rows (B49/B56/B60/B62/B63), and the frozen manifest kept as the pinned pre-B103 record. `python3 -u -m sim.regress` prints `PASS B103: <n>/<n> gates digest <hex16>`, writes `evidence/b103_drift.txt` (frozen pins, the 11-entry disposition table with frozen line + evidence cites, the 48-row live table, SUMMARY, gates, digest); `python3 -u scripts/b103_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>` (writes `evidence/b103_mutate.txt`).

*Accept (runnable).* `python3 -u -m sim.regress` -> `PASS B103: <n>/<n> gates  digest <hex16>`, `evidence/b103_drift.txt`; `python3 -u scripts/b103_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`.

*Parity oracle.* frozen manifest `data/regress_manifest_b97.json` (canonical sha16 `be03a096fc89607f`, 48 rungs, 11 drift); frozen live table `evidence/b97_regress.txt` (sha16 `a835aa5053ac93db`, SUMMARY :57, non-OK rows :11,15,19,22,23,25,27,28,29,30,32); settling evidence `evidence/b45_play.txt:48`, `evidence/b53_pipeline.txt:77`, `evidence/b58_startparity.txt:26`, `evidence/b65_newfound.txt:27`, `evidence/b67_orderplay.txt:25`, `evidence/b66_humanparity.txt` (PASS B66 `f6d3159e570d500d`), `evidence/b68_uiwalk.txt:15`, `evidence/b64_board.txt:110`; `programs/saves/auto/Alpha Centauri Autosave {5,4,3,2,1}.SAV` (mtime/years), `sim/growth.py` `CHAIN`/expected years 2208..2212, `sim/se.py` `SAVE_DIGEST 68fd5fcc19aa09ee`.

*Gates.* **G0** frozen pins: frozen manifest file is a byte copy of the pre-B103 manifest (canonical sha16 `be03a096fc89607f`, 48 rungs, 11-entry drift, its pins == the NEXT_PROMPT result-line digests, 46/48 gate counts stated); frozen live table sha16 `a835aa5053ac93db`, line 57 `SUMMARY rungs=48 ok=37 changed=9 fail=2`, 11 non-OK rows at pinned line numbers with pinned pin/got/printed/gates/rc; current manifest: 48 rungs, 9 pins equal the frozen live `got` (with disposition recorded), 2 env pins unchanged, 5-row `known_drift` == remaining non-OK set, board tag, manifest sha printed; NEXT_PROMPT self-line B103 pinned to the board digest/gates, later lines (>B93) outside the snapshot; **G1** B97 classifier self-checks stay green (the 3 named self-checks: control OK, corrupt pin CHANGED, exit nonzero FAIL); **G2** disposition derivation: `derive_dispositions` over the frozen manifest+table yields 11/11 rows (stale-pin 6, stale-pin-superseded 3, environment-clobbered 2, unexplained 0), every row's frozen pin == frozen manifest pin, updated pins == frozen got, env pins unchanged, every row cites its frozen line and evidence path that resolves, the 11-row table digest pinned; derivation independence probed by poisoning the current-manifest loader (derive must stay unchanged) and a frozen-manifest drift-pin change must flip that row unexplained; an unrecognized frozen status is classified unexplained and reddens the gate; **G3** updated live board: 48 accepts run once, statuses == pinned counts {ok 43, changed 3, fail 2}; the 6 stale-pin rows OK; the 3 superseded rows CHANGED printing the successor rung + live digest == updated pin; the 2 env rows FAIL with frozen gate lists (B49 3/7, B56 7/8 red=G2); every non-OK row in the 5-row ledger, ledger equality, new-red probe caught; a stale-pin row reverted to its frozen pin reddens; second classification pass identical; live digest pinned; **G4** environment cause: the save corpus check reads `programs/saves/auto` autosave slots 1-5 mtimes (all after 2026-12-16 22:22), their years (2168,2169,2170,2171,2172) != expected 2208..2212, the expected chain signature absent (0/17 corpus saves carry U.N. Court of Justice g7 16..12), the corpus has 17 SAV / 136 rows, and `sim.se` rows digest `9a574116c6fb750d` != `68fd5fcc19aa09ee` - so the disposition is environment-clobbered, not unexplained; **G5** determinism + artifact: two independent disposition derivations give the identical canonical `smac-drift-triage/1` blob, digest == `sha256(blob)[:16]` == pinned literal, blob parses back with 11 disposition rows + pinned counts + frozen pins + live rows, `evidence/b103_drift.txt` carries the table, evidence lines, board rows, summary and PASS B103.

*Mutants (Tier B, one named killer per gate, per disposition row, plus NO-OP).* `scripts/b103_mutate.py` (in-process patches; runner replays the frozen capture table so the live 48 accepts are exercised by the accept itself, the 3 self-check commands run for real): MU1 G0+G5 frozen manifest pin zeroed; MU2 G0+G5 frozen table sha zeroed; MU3 G0+G2+G3+G5 current pins not applied (frozen manifest loaded); MU4 G2+G3+G5 disposition derivation blinded; MU5 G2+G3+G5 derivation uses rewritten current pins instead of frozen state; MU6 G2+G3+G5 env-clobbered rows flipped to stale-pin; MU7 G2 unexplained-status probe blinded; MU8 G3+G5 counts pin corrupted; MU9 G0+G3+G5 ledger emptied; MU10 G0+G2+G3+G5 superseded pin B60 reverted; MU11 G2+G4+G5 env cause years blinded; MU12 G5 digest salted; MU13 G5 artifact shape narrowed; MU14 NO-OP; MU15 G1 self-check expectation flipped; plus one named row mutant `DR<rung>` for each of the 11 disposition rows (that row's disposition flipped -> G2+G3+G5 red). Measured `RUN PASS 25 mutants, NO-OP MU14` (`evidence/b103_mutate.txt:27`).

*DECLARED UNMODELED:* the expected 2208..2212 autosave corpus is NOT restored (no copy exists locally; the rows are environment-dependent, not fixed); the 3 superseded rows stay CHANGED (printed rung != entry rung is honest; the manifest keeps the entry rung and the updated successor digest); the board still runs the 48 settled accepts sequentially (~70 s) and its run rewrites those rungs' evidence files (restored after the run, no other rung's evidence committed by B103); the environment check reads the local `programs/saves` install, so a different box state moves G4; the disposition evidence cites the frozen B97 comparison table, not new box runs; no box, /proc, gdb or game-binary load.

**B101 (s355-b43, slice P59) — DRAW-CALL ATTRIBUTION ON THE BOX: with the forced clock 0x12345678 hook the game LCG draw wrappers (FUN_00625ad4 / FUN_00625af1) during turns 0..10, log caller return address + turn, build the per-turn call-site histogram for the 4-16 LCG draws each turn; two runs equal (`sim/drawcalls.py`, `sim/drawcallscore.py`; s355 lane b43 authors this rung).**

*Definition.* The game LCG at `ds:0x999fa0` (B83 law) is advanced by exactly four functions in the `FUN_00625a0f` family (`shard_021.c:3-50`, disasm `0x625a89..0x625b16`): `FUN_00625a0f` @ `0x625a0f` = the draw body (state step + bounded output), `FUN_00625af1` @ `0x625af1` = its 23-byte thiscall wrapper (`call 0x625a0f`, return `0x625b06`), `FUN_00625a89` @ `0x625a89` = the float step-only body (no output), `FUN_00625b08` @ `0x625b08` = its wrapper (`call 0x625a89`, return `0x625b15`), and `FUN_00625ad4` @ `0x625ad4` = the seed setter (XOR-swap via `FUN_006259da`, not a draw). Under the forced clock 0x12345678 a gdb hook `evidence/b101_hook.gdb` extends B95's 10 breakpoints (same forced-clock sites, `0x64c6ee` ptd capture, boundary bp `0x51f554`, LCG seed logger `0x625ad4`) with ENTRY breakpoints at the draw body `0x625a0f` and the step-only body `0x625a89`, each guarded by `if $ecx == 0x999fa0` (the game-LCG instance: `FUN_00625a0f` is a thiscall over any per-object state, so calls with another ECX are local LCGs and are not logged) and printing the return address at `$esp`, the wrapper-frame return address at `$esp+0x10` (for the `0x625b06` / `0x625b15` wrapper returns), the lo/hi args, year/round and `lcg_before` (`ds:0x999fa0`). Post-processing resolves each event to its CALL SITE: `w0 == 0x625b06` -> site = `w4` via `625af1`; `w0 == 0x625b15` -> site = `w2` via `625b08`; else site = `w0` direct. Every call site is mapped to its enclosing ghidra_out function by address range (`// ==== FUN_xxxx @ 0x... size=`), and the gate prints the per-turn call-site histogram (turn x site -> caller fn, count, via) for turns 0..11 (0..10 required). Two independent fresh gdb sessions from `programs/saves/m54b_clean.SAV` on n100 Wine (same `m54a_load.py` LOAD + `smac_play.py --turns 12 --timeout 300 --no-escape 4000 --tag b101a|b101b --no-orders --no-verify --verbose` recipe as B95) give `evidence/b101_gdb_a.log` / `b101_gdb_b.log` (+ driver traces `evidence/trace_b101a.jsonl` / `trace_b101b.jsonl`).

*Accept (runnable).* `python3 -u -m sim.drawcalls` prints `PASS B101: <n>/<n> gates  digest <hex16>` and writes `evidence/b101_drawcalls.txt`; `python3 -u scripts/b101_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate. No box, /proc, gdb or game-binary load in the accept (the box capture is a committed evidence artifact).

*Static call-site oracle.* `evidence/b101_callsites.txt` (objdump -d programs/terran.exe, image base 0x400000; 115 calls to the five family members: FUN_00625af1 96, FUN_00625a0f 9, FUN_00625ad4 9, FUN_00625a89 1 inside FUN_00625b08, FUN_00625b08 0 callers; sha16 b26089e9ec5534f9); a runtime site must be a listed call+5 whose target is the invoked callee.

*Parity oracle (completeness).* Per-turn LCG advance total (draw events + step-only events; seed setters excluded, matching B95's convention) MUST equal B95's pinned `lcg_steps` for the same 12 intervals — `evidence/b95_draws.txt:14-25` (171/9, 449/6, 529/12, 583/11, 579/7, 745/11, 572/5, 663/14, 620/7, 709/5, 656/16, 816/4; lcg column sum 107) — two equal runs alone do NOT pass. The same log's boundary states and LCG_SEED events cross-check each event's `lcg_before` against the chain `prev -> seeds -> next` so a dropped or duplicated call is a FAIL; caller names come from `ghidra_out/shard_*.c` function headers (mapping is pinned).

*Gates.* **G0** pins + capture shape: hook sha16 and its breakpoint set (B95's 10 + `0x625a0f` + `0x625a89`) + memory reads + forced-clock writes; both log sha16 pins; forced clock at every TIMEHOOK line == 305419896; CRT_SRAND/LCG_INIT states == 305419896; both logs bind the full bp set; boundary bp fired in both; 13 boundaries / 12 intervals years 2151..2162; traces 12 rows yrs 2150..2162 distinct pid/seed; trace years == gdb boundary years. **G1** two box runs equal: raw draw/step event lists (kind, site, via, year, round, lcg_before, lo, hi) identical A==B, per-turn per-site histogram identical, boundary lists equal (t/year/round/crt/lcg), seed lists equal, with one-bit perturbation probes. **G2** completeness vs B95: per-turn advance count == B95 pinned lcg_steps for all 12 intervals (rows parsed from `evidence/b95_draws.txt` and pinned), totals 107 == sum, count in 4..16 per B95, plus synthetic drop/extra probes. **G3** call-site histogram + caller names: every event site maps to an enclosing ghidra_out function (unmapped -> FAIL); printed per-turn call-site table; site->fn pin sha16 and histogram sha16 pinned (23 rows) with A==B equality; total events == per-turn histogram sum; every event's caller fn appears in the static ghidra_out census of callers of the family member it invoked (FUN_00625af1 wrapper or FUN_00625a0f/FUN_00625a89/FUN_00625b08 direct); every site is verified against the static objdump call-site census `evidence/b101_callsites.txt` (115 calls to the five family members, site = call+5, target must equal the invoked callee) and the wrapper/direct stack-resolution parser branch is exercised by a synthetic four-line probe (draw direct/wrapper + step direct/wrapper). **G4** chain law: within each interval, events in order satisfy next.lcg_before == lcg_step(prev.lcg_before) with seeds resetting the state to seed.arg at their recorded point; first/last events chain into the boundary states; each event's step count == 1; synthetic skipped/duplicated event probes. **G5** determinism + artifact: build twice identical digest, sha16(blob) pinned, byte length pinned, JSON shape checked.

*Mutants (Tier A, every gate names its MU).* `scripts/b101_mutate.py`, one named mutant per gate + NO-OP control (measured red sets): MU1 hook sha16 pin zeroed (G0); MU2 parse_log drops one breakpoint line (G0); MU3 run-B turn-3 lo arg flipped (G1+G5); MU4 turn-5 call dropped from both runs (G2+G3+G4+G5); MU5 turn-10 site 0x588577 misattributed to valid site 0x5aa212 (G3+G5); MU6 chain_check blinded (G4); MU7 digest salted with id(art) (G5); MU9 turn-10 site 0x588577 -> 0x588578, inside the fn but not a call+5 in the census (G3+G5); MU10 NO-OP control.

*DECLARED UNMODELED:* only calls that enter `0x625a0f`/`0x625a89` are attributed; the step-only `FUN_00625a89` path had 0 live hits and its wrapper `FUN_00625b08` has 0 static callers (parser branch covered by the synthetic probe only) (a state write outside the 625a0f family would show as a completeness FAIL, not modeled); the hook logs the caller return address at two stack levels only (wrappers deeper than one frame would be misattributed — static census says none); CRT `_rand` draws are B95 counts only, not call-attributed here; thread interleaving is single-threaded as in B95; save-load draws land in turn 0's interval as in B95; wall-clock/OCR harness fields excluded; no replay; no box in the accept.
**B100 (s355-b42, slice P58) — FOUNDING TIMING LAW: decode what gates the founder call (callers of FUN_0055f650 / FUN_005aa030, the production-completion trigger and the within-turn ordering) and try to predict the forced-seed 30-turn founding rounds from law alone (`sim/foundtime.py`); outcome BLOCKED when the trigger needs per-turn production state that no committed evidence carries.**

*Definition.* B90 decoded the founding predicate/chooser (`FUN_0055f650`) and replayed the forced-seed 30-turn trace with its TIMING taken from the trace's recorded `n_bases` deltas (founds rounds 12,16,19,25,28; destroy 14 — `evidence/b90_aifound.txt:19,21`). B100 decodes the TIMING: who calls the founder predicate/chooser, the pod/build trigger (Colony Pod production completion, plan byte, count caps 3/4/5), and the ordering within a turn, then models the law so it alone (no trace-read schedule) predicts the COMPLETE founding-round set of `evidence/trace_b82a.jsonl`/`trace_b82b.jsonl` (30 rows). Gates read the decoded shard bytes and the save/trace bytes; the predicted series is computed by the law and never read from trace deltas (a trace-sourced prediction fails the gate). If the trigger needs data not in any committed evidence the slice is BLOCKED with one question and the probe still proves the decoded gating facts under named mutants.

*Accept (runnable).* `python3 -u -m sim.foundtime` prints `PASS B100-PROBE: <n>/<n> gates  digest <hex16>` and writes `evidence/b100_foundtime.txt` (gate rows + the blocked question); `python3 -u scripts/b100_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>` writes `evidence/b100_mutate.txt`. On a BLOCKED outcome the slice accept `sim.foundtime` does not print PASS B100 and `SLICE_QUEUE.md` carries `BLOCKED | blocked_on: <question>`.

*Parity oracle.* `evidence/trace_b82a.jsonl` (e4bf6767cc3168ec) / `trace_b82b.jsonl` (f31ddcfcd3f649be) 30 rows, years 2151..2180, aggregate state only; `programs/saves/m54b_clean.SAV` (74d0f44ab9b9290b) 18 bases; `ghidra_out/shard_009.c` (b8ea4f73bc59a976) call sites, `shard_012.c` (d24d8a7353bbfb21) production visit `FUN_004ef6d0` + governor `FUN_004e5ae0`/`FUN_004f6030`/`FUN_004e5560`, `shard_013.c` (96c24279b0fe7a31) turn ordering `FUN_00520c10`/`FUN_00521070`/`FUN_005208f0` + `FUN_0050d140`/`FUN_0050ef60`, `shard_014.c` (f2d37c1231a38f1b) `FUN_0055f650`/`FUN_0056cdf0`/`FUN_0056d0c0`, `shard_015.c` (fcfcc641560d1d64) `FUN_005aa030`/`FUN_0059ce10`/`FUN_0059ec90`; B90 `sim/aifoundcore.py` anchors.

*Gates.* **G0** pins + trace oracle: 8 input sha16 pins; trace A/B each 30 rows, turns 0..29, years 2151..2180, start 18, A n_bases == B n_bases; the trace-derived target founds == `[12,16,19,25,28]` and destroys == `[14]`; every `state_after` key set == the 9 aggregate fields (no per-base/per-unit state); **G1** founder callers: the corpus is gated to 42 shards and scanning all 42 for `FUN_0055f650(` excluding the definition gives exactly the two call sites `shard_013.c:2170` (FUN_0050d140) and `shard_014.c:13716` (FUN_0056cdf0); B90 anchors plan-load, plan-8 predicate, 25-ring loop/tables, own-tile founder call, zero RNG refs, predicate truth table; **G2** `FUN_005aa030` callers: exactly three sites `shard_009.c:9362` (FUN_0048b9a0, the tech-pick chain `FUN_005ab000 -> FUN_0048b9a0`), `shard_015.c:14436` (FUN_0059ce10), `shard_015.c:16401` (FUN_0059ec90); AI leg CRT / human leg LCG order true; startup caps parse to 3/4/5; **G3** within-turn ordering (bytes): `FUN_005208f0` runs `FUN_00520540` (production visit) before `FUN_00556690` (AI strategy) before `FUN_005a1ad0`; `FUN_00520c10` per-faction loop calls `FUN_005208f0` before `FUN_0056d0c0` (AI unit turns); `FUN_00521070` calls `FUN_005208f0` before `FUN_0056d0c0`; `FUN_0056d0c0` calls `FUN_0056cdf0(iVar4)`; `FUN_0050ef60` calls `FUN_0050d140` before `FUN_0056cdf0`; **G4** production trigger: `FUN_004ef6d0` body has the income add, the `FUN_004e5ae0` governor call, the `while (head != -0x26)` pay loop, the `storage < factor*weight` gate and the `FUN_004e40a0`/`FUN_005ac950` price calls; `FUN_004e5ae0` calls both `FUN_004f6030` (`shard_012.c:14831`) and `FUN_004e5560` (`:14832`), and `FUN_004e5560` writes the queue head (`base+0x50` = `DAT_0095da60` stride `0x130`); ZERO RNG refs in `FUN_004e5ae0`/`FUN_004f6030`/`FUN_004e5560` and the visit body's three `_rand` sites (`shard_012.c:21785,21873,21882`) all lie after the queue-prelude gate (`:20722`); header size `FUN_004f6030` == 30475 (unmodeled governor); save: all 18 bases have `pending == 0` with non-sentinel stale heads (12 distinct, base-0 head 2); **G5** BLOCKED determination / anti-copy (DERIVED, not hard-coded): the verdict is computed from measured premises (trace key set == the 9 aggregate fields, 18/18 save queues pending 0) and returns source `unavailable` / predicted None, while a synthetic per-base/live-queue input probe returns source `state-present` (proving the derivation reacts); a trace-sourced or non-None prediction FAILS; the blocked question names `FUN_004f6030`; **G6** determinism x2: two independent builds give the identical canonical `smac-foundtime/1` blob digest == sha256(blob)[:16] == pinned, byte length pinned, and the artifact carries the declared `PINS` table so a wrong pin literal moves the digest.

*Mutants (Tier A, every gate names its MU).* `scripts/b100_mutate.py` (in-process patches): MU1 G0+G6 trace_a pin zeroed; MU2 G1+G6 `find_calls("FUN_0055f650")` adds a bogus site; MU3 G2+G6 `find_calls("FUN_005aa030")` drops a site; MU4 G3+G6 within-turn order check inverted; MU5 G4+G6 `body_of("FUN_004ef6d0")` governor call anchor removed; MU6 G5+G6 blocked result replaced by a trace-sourced prediction; MU7 G6 digest salted; MU8 NO-OP.

*DECLARED UNMODELED / BLOCKED.* The per-round AI production choice (governor `FUN_004e5ae0 -> {FUN_004f6030 pick, FUN_004e5560 head store}`, 30,475 B governor body, zero RNG refs) is not decoded; the forced-seed traces record only aggregate state (no base queue/storage, no unit positions), and the save's 18 queues are empty (`pending 0`) with stale heads, so the rounds at which Colony Pods complete cannot be computed from the committed state. Also unmodeled: `FUN_0055f650`'s non-colony plan arms, the `0x94e5a8/0x94eca8` site-gate thresholds, unit movement/MP and the destroy at round 14; no box, /proc, gdb, game-binary load.

**B102 (s355-b44, slice P60) — RNG DRAW REPLAY FROM THE PINNED TURN-BOUNDARY STATES: reconstruct with `sim.rng` the exact output value of every game-LCG draw in the 12 B95 intervals (`sim/rngreplaycore.py`, `sim/rngreplay.py`, `scripts/b102_mutate.py`).**

*Definition.* B95 (`evidence/b95_draws.txt:13-25`, gates `evidence/b95_draws.txt:12-25`) records the game LCG state (`ds:0x999fa0`, `sim/rngcore.py`) at 13 turn boundaries under the forced clock 0x12345678 plus the 7 round reseed events (`FUN_00625ad4(DAT_0092a380 + round*0xd)`, `ghidra_out/shard_013.c:8179`, args 10376..10467 = 9661+55*13..). Interval k = trace turn index k (k=0..11) = boundary k -> boundary k+1; its state chain is `start = seed.arg` when the row records a reseed (a reseed is not a draw and replaces the state) else the boundary k state, then `lcg_steps` forward steps of `FUN_00625a0f` (`shard_020.c:15694-15707`: `state = state*0x19660d + 0x3c6ef35f; out = ((state & 0xffff)*(hi-lo) >> 16) + lo`). `sim.rngreplay` parses the 12 table rows + 13 boundary states + 7 seed args from the B95 evidence, re-walks every interval with `sim.rng` (`rngcore.GameLcg` steps; inverse walk back), and reconstructs the **range-collapse value** of each draw: `v = state & 0xffff`, the exact draw output of the identity range (0, 0x10000), from which every bounded draw output follows exactly by the range-collapse map `collapse(v, lo, hi) = lo + ((v*(hi-lo)) >> 16)` (args swapped if hi < lo). The 15 literal draw ranges in the ghidra_out shards (`FUN_00625af1`/`FUN_00625a0f` calls with two numeric literal arguments, 46 sites) are re-scanned from the bytes and every one of the 107 draws x 15 ranges (plus the identity range) is checked against `rngcore.lcg_draw`. The per-interval draw-value table (count, first, last, distinct, sha16 of the value list) is printed and pinned; counts MUST equal B95 `lcg_steps` for all 12 intervals and the total 107. No dependency on P59/B101 (the optional call-site join is printed when evidence/b101_drawcalls.txt exists - per-turn call-site rows vs reconstructed n - and never enters a gate or the digest).

*Accept (runnable).* `python3 -u -m sim.rngreplay` prints `PASS B102: <n>/<n> gates  digest <hex16>` and writes `evidence/b102_rngreplay.txt`; `python3 -u scripts/b102_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate.

*Parity oracle.* `evidence/b95_draws.txt` (sha16 pinned: table lines 13-25, boundary states line 27, totals line 26), `ghidra_out/shard_020.c:15694-15707` (draw body), `ghidra_out/shard_021.c:31-38` (wrapper), `ghidra_out/shard_013.c:8179` (reseed law), the 42 `ghidra_out/shard_*.c` literal-range call sites, `sim/rngcore.py` (B83 law: `lcg_step`, `lcg_draw`, `lcg_inverse`), B95 `sim/drawsched.py` digest `4969e47eb6ed5dd7`.

*Gates.* **G0** pins + B95 parse: B95 sha16 == pin; 12 rows turns 0..11 years 2151..2162 with prev_crt/prev_lcg chains == previous row's states (row 0 == 0x12345678); 13 boundary states (line 27) with boundary k lcg == row k-1 lcg_state; totals line crt 7092 / lcg 107 == sums; seeds on turns 5..11 only, each `ret == 0x00519d3a` and `arg == 9661 + (55+turn)*13`; byte anchors present in shard_020/shard_021/shard_013:8179; re-scanned literal ranges = 15 distinct pairs over 46 sites, all lo == 0, range-table digest pinned; **G1** chain reconstruction from the pinned states: every interval forward-walks with `rngcore.lcg_step` from its start to its B95 `lcg_state` in exactly `lcg_steps` steps (12/12), inverse walk returns the start, an independent inline-constant loop agrees, counts == B95 lcg_steps per interval and total 107 == B95 totals, and for the 7 seeded intervals the unseeded walk from prev_lcg does NOT reach the boundary in `lcg_steps` steps (the reseed is load-bearing); **G2** range-collapse mapping: for all 107 draws x 15 literal ranges + identity range, `rngcore.lcg_draw(prev_state, lo, hi)` returns `(step, collapse(new_state & 0xffff, lo, hi))`, identity `collapse(v, 0, 0x10000) == v`, every output inside [lo, hi) for span > 0, swapped-arg call equal, and the collapse is non-injective on the draws: range (0,2) yields exactly buckets {0,1} both present, range (0,1) collapses every draw to 0; **G3** per-interval table: 12 printed rows (turn, year, n, first, last, distinct, value-list sha16), table digest pinned, pinned first/last values derived from the boundary state chain, every n == B95 lcg_steps; **G4** determinism x2 + artifact `smac-rngreplay/1`: two builds give the identical canonical blob, digest == sha16(blob) == pinned literal, byte length pinned, shape strict, PASS printed, evidence written.

*Mutants (Tier A, every gate names its MU).* `scripts/b102_mutate.py` (in-process patches, B95/B96 style): MU1 G0 B95 sha16 pin zeroed; MU2 G0 seed-law/pin tamper; MU3 G1 chain drops its last draw (counts != lcg_steps); MU4 G1 seed ignored (start from prev_lcg); MU5 G2 collapse shift wrong (`>> 15`); MU6 G2 literal-range scan truncated (one range dropped); MU7 G3 row table pin tampered; MU8 G4 digest salted; MU9 NO-OP. Measured `RUN PASS <n> mutants, NO-OP MU<n>` (`evidence/b102_mutate.txt`).

*DECLARED UNMODELED:* per-call draw arguments (lo, hi) and call-site attribution of individual draws (B101 `sim.drawcalls`/B96 `sim.rngattr` own call-site attribution; the rung's per-draw number is the range-collapse value v, exact for range (0, 0x10000) and a sufficient statistic for every bounded range); draws on the CRT `_rand` stream (B83/B95 counts only, not replayed here); the boot/load draws inside interval 0 are treated as one interval (B95 boundary law); LCG `step`-only calls (no draw) are indistinguishable from draws at the state level (B95 `lcg_steps` counts both; the census has 92 draw sites and no step-only role); the trailing round-62 seed after boundary 12 is outside the 12 intervals; non-literal (variable) draw ranges are not in the range table; no box, /proc, gdb, game-binary load.
**B104 (s355-b41, slice P62) — COMBAT BATCH 6: the air-drop direction encoding (`local_c ^ 4`) and the combat message/dialog layer (which strings are posted, to which sink)** (`sim/combat6.py`; s355 lane b41 authors this rung).**

*Definition.* B92 declared unmodeled "the human/AI dialog and message-string layer", "the direction encoding of the air-drop move (`local_c ^ 4`; tile target modeled)", "the combat-display message lists (0x8f7944/48/4c/50) beyond count"; B98 left "the FUN_00550350 arrival animation (local_c^4)" and "human/AI dialog message strings" unmodeled. B104 ports both to the byte body:
(1) **Air-drop direction encoding** — in `FUN_004cf4c0` (`shard_012.c:2137`) the arrival animation is `FUN_00550350(param_1, arrival_x, arrival_y, uVar9 ^ 4, 0)` where `uVar9 = local_c` is the chosen 8-ring index (`0x6784a0/0x6784c4` tables, `sim.combat5.RING_DX/RING_DY`) and `arrival = (tx+DX[local_c], ty+DY[local_c])`. `FUN_00550350` (`shard_013.c:36332-36857`) masks its direction `param_4 & 7` (`:36405`), indexes the same tables (`:36412`), and — when `(param_5 & 0x4000)==0` and `DAT_00920434 != 0` — stores the unit facing byte `(&DAT_009332a1)[param_1*0x34] = (byte)param_4` (`:36447`; the other branch stores it unconditionally `:36808`). Because the 8-ring tables pair opposites at `i ^ 4` (`DX[i^4] == -DX[i]`, `DY[i^4] == -DY[i]`; the engine also compares facings with `^ 4U` at `shard_015.c:3357,4672` and `(facing+4)&7` at `shard_014.c:11777`), `local_c ^ 4` is the direction **from the arrival tile back to the target tile**: the animation starts on the ring tile and lands on the target. Model: `airdrop_dir(local_c) = (local_c & 7) ^ 4`, `anim = local_8 && local_14` (the call condition), `anim_from = arrival`, `anim_to = arrival + DIR[dir] == (tx, ty)`; facing store iff `anim && flag_920434 != 0`.
(2) **Combat message layer** — two posting sinks, both funnelling to the pane renderer `FUN_005f0583` via `FUN_00407600(resource, token, -1, 0, pcx)`:
  * **advisor pane** `FUN_00483470(token, dur, 0, pcx)` (`shard_009.c:4643-4765`): `token` is the Script id (live proof `ADVISOR #1 id=HASROAD` at bp `0x483470`, `evidence/m40a_gdb.log:72`, then `PANE #1 id=HASROAD` at `0x5f0583` `:73`); `FUN_004075d0/FUN_004265f0` render through the default text object `&DAT_00997528`; `dur` > 0 is a timed pane (`FUN_0061426d(dur, 0x3c, ..., FUN_00483420)` timer, `shard_009.c:4744`), `0xffffec78` = -5000 is the persistent/icon variant; a non-zero param_4 is a `*_sm.pcx` small icon.
  * **script pane** `FUN_0048ee00(PTR_s_SCRIPT_00693b68, token, 0, pcx, 0)` (`shard_009.c:10849-10907`): the same renderer with the `SCRIPT` text-resource pointer, via `FUN_0048eef0` → `FUN_00407600` (`shard_009.c:10908-10917`); also wrapped as `FUN_00429b10(token, pcx, 0)` (`shard_001.c:17847-17852`).
  The combat paths post 16 tokens. **Combat resolution** (`FUN_00502cd0`): `COMBATSURVIVE` (`:33287`), `COMBATWIN` (`:33458`), `COMBATLOSS` (`:33513`), `COMBATRETREATED` (`:33798`) — all `FUN_00483470(token, 5000, 0, 0)` gated by `(DAT_00920434 != 0) && (local_8 == DAT_0091b5b4)` with the 6-arg template bound by `FUN_00626634(0..5)` (`:33275-33286` etc.): arg0/arg3 = design name (`0x98ad88+tid*0x34`), arg1/arg4 = the `$STATS` string from `FUN_00570ac0` (`shard_014.c:15869-15926`), arg2 = faction name (`0x927894+owner*0x59c`), arg5 = base name (`0x95da23+base*0x130`, only when `FUN_004e37f0(...) >= 0`). **Post-battle promotion** (`FUN_005024a0`, `shard_012.c:31442-31495`): `MORALE` (`:31489`) / `MORALE2` (`:31484`) at `FUN_00483470(token, -5000, 0, batwon_sm.pcx)`, gated `owner == human && (1<<(owner&0x1f)) & DAT_00985b10 && effective morale changed`, native-psi → `MORALE2`; arg0 = level-name table `0x932d80`/`0x932d84` (via `FUN_006265a2`, `shard_021.c:358-393`), arg1 = design name. **Air-drop** (`FUN_004cf4c0`): refusals `DROPRANGE` (`:1921`, NUM0 = `DAT_0092a280` via `FUN_00626581` `:1920`), `DROPSEA` (`:1930`), `DROPUNIT` (`:1937`), `NONCOMDROP` (`:1945` and `:1957`, same token, two icons), `AIRDEFENSES` (`:1993`, arg0 = base name) — all `FUN_00483470(token, -5000, 0, air_dp_sm.pcx/air_sm.pcx)` gated `(param_4 & 1) && dropper owner == DAT_0091b5b4`; success `MADEAIRDROP`/`MADEORBITAL` (`:2108-2112`) via `FUN_0048ee00(PTR_s_SCRIPT, token, 0, airdp_sm.pcx, 0)` gated `local_8 != 0 && dropper owner != human`, token by `drop_range <= DAT_0092a280`, arg0 = base name (`FUN_004e37f0(...,1)` -> `FUN_00626634(0,...)`), arg1 = faction name (`0x927874+owner*0x59c`), leader title/name `DAT_0099aa1c/aa20` = `0x92788c/90 + owner*0x167`. **Other combat posts in `FUN_00502cd0`**: `SURPRISE` (`:32127`, `FUN_00483470(token,-5000,0,0)`, gate `local_8 == human`, args 0..2 from one faction record `0x9275dc/0x9275c4/0x927874+owner*0x59c`), `AIRSCRAMBLE` (`:31640`, 5000, gate `att==human || def==human`, arg0 faction name `0x927894+param_1*0x59c`, arg1 base name from `FUN_004e3620`), `HUSKS` (`:33882`, 5000, gate `param_2 != 0 && local_50 != 0 && local_c == human`, NUM0 = `local_50`). The second `NONCOMDROP` site's arm (`:1950-1957`: enemy base/zone tile `flags&1`, owner<8, owner != dropper, not allied) is modeled in `airdrop6`; B98 `airdrop5` omits it (a true-body correction; `combat4`/`combat5` untouched and digests pinned): non-combat weapon (strength byte 0) refuses with the `NONCOMDROP` message, otherwise the `FUN_00555030(owner, owner, 7)` ZOC arm stays a supplied predicate.

*Accept (runnable).* `python3 -u -m sim.combat6` prints `PASS B104: <n>/<n> gates  digest <hex16>` and writes `evidence/b104_combat6.txt`; `python3 -u scripts/b104_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`.

*Parity oracle.* `ghidra_out/shard_012.c` FUN_004cf4c0 (1879-2202), FUN_00502cd0 message blocks (33287,33458,33513,33798; MORALE 31484/31489; SURPRISE 32127; AIRSCRAMBLE 31640; HUSKS 33882), FUN_004feb90 (29751-29771); `shard_013.c` FUN_00550350 (36332-36857; `:36405,:36412,:36447,:36808`); `shard_009.c` FUN_00483470 (4643-4765), FUN_0048ee00 (10849-10907), FUN_0048eef0 (10908-10917); `shard_001.c` FUN_00407600 (258-268), FUN_004265f0 (16382-16391), FUN_004075d0 (248-257), FUN_00429b10 (17847-17852); `shard_018.c` FUN_005f0583 (7122-7452); `shard_021.c` FUN_00626581 (340-357), FUN_006265a2 (358-393), FUN_00626634 (394-428); `shard_014.c` FUN_00570ac0 (15869-15926); `script_parsed.json` captions for all 16 tokens (COMBATSURVIVE twice: "survived attack by" and "disengaged from attack by"; COMBATRETREATED has none in script_parsed); live proof `evidence/m40a_gdb.log:72-73` (ADVISOR/PANE id=HASROAD at 0x483470/0x5f0583), `evidence/m77gate1.gdblog:56,67,76` (`g20434=0` solo), `evidence/m79net5.gdblog:96-97` (POKE pre=0 post=1); B52/B69/B76/B85/B92/B98 digests.

*Gates.* **G0** pins: function spans + exact source anchors for the direction law (`uVar9 ^ 4`, `param_4 & 0x80000007`, `(&DAT_006784a0)[param_4] + param_2`, both `0x9332a1` stores) and for all 17 call-site token records (16 unique `FUN_00483470(...)`/`FUN_0048ee00(...)` strings: 16 physical sites, NONCOMDROP twice and MADEAIRDROP/MADEORBITAL sharing the one script-pane line; token, duration, icon), the sink chains (`FUN_00483470`→`FUN_004265f0`, `FUN_0048ee00`→`FUN_0048eef0`→`FUN_00407600`→`FUN_005f0583`, `FUN_00429b10`→`FUN_0048ee00`), `script_parsed.json` pins for all 16 tokens; **G1** direction law: `i^4 == (i+4)&7`, `DIR[i^4] == -DIR[i]` all 8, `airdrop_dir`, `anim_path` arrival→target for all 8 indices, `FUN_00550350` mask `dir & 7` for 8..15, facing store gating (`anim && flag_920434`), airdrop6 fixture ring index 0 -> dir 4 / index 6 -> dir 2, human vs AI-local_8 gating of the animation; **G2** message table: 16 tokens, sinks/durations/icons/gates/args match the source; each token present in `script_parsed.json` with the expected `$PLACEHOLDER` set (COMBATWIN 0..5, MADEAIRDROP `FACTION1 BASENAME0`, DROPRANGE `NUM0`, AIRDEFENSES `BASENAME0`, MORALE `MORALE0 TYPENAME1`, MORALE2 `LIFECYCLE0 TYPENAME1`, SURPRISE `TITLE0 NAME1 FACTION2`, AIRSCRAMBLE `FACTIONADJ0 BASENAME1`, HUSKS `NUM0`); COMBATSURVIVE duplicate captions noted; **G3** COMBAT* posts: 4 outcomes via C3.messages gating matrix (`flag_920434`/defender==human), record = advisor pane / 5000 / no icon, 6-arg slot binding equals the template placeholders; **G4** air-drop posts: each refusal (DROPRANGE, DROPSEA, DROPUNIT, NONCOMDROP×2, AIRDEFENSES) posted iff `marks&1 && owner==human` with -5000 + its icon, not posted otherwise; success MADEAIRDROP/MADEORBITAL posted iff `local_8 && owner!=human` on the script pane, selector by drop range vs threshold, args `BASENAME0`/`FACTION1`; **G5** promotion + other combat posts: MORALE vs MORALE2 native-psi selection, -5000/batwon_sm.pcx, gate owner/human-bit/morale-changed; SURPRISE gate+args; AIRSCRAMBLE; HUSKS; **G6** determinism x2 (rows + digest); **G7** live re-measure B52/B69/B76/B85/B92/B98 unchanged.

*Mutants (Tier A, every gate names its MU).* `scripts/b104_mutate.py`: MU1 G0 anchor/pin shifted; MU2 G1 `airdrop_dir = local_c` (drop the `^ 4`); MU3 G1 facing store unconditional; MU4 G2 HUSKS caption placeholder expectation broken; MU5 G3 COMBAT* gate ignores `flag_920434`; MU6 G4 refusal gate drops `marks&1`; MU7 G2+G4 MADEAIRDROP/MADEORBITAL sink moved to the advisor pane; MU8 G5 MORALE2 selected regardless of native psi; MU9 G5 SURPRISE gate dropped; MU10 G6 row text salted; MU11 G7 B98 regress pin zeroed; MU12 NO-OP.

*DECLARED UNMODELED:* the semantic label of the `DAT_00920434` operand is OPEN (B85 called it "human present"; `FUN_0057ecf0` sets it 1 on menu entry, 15 other stores 0; live solo reads 0 at `m77gate1.gdblog:56`; M738 names 0x920434 a netgame/menu flag) — modeled as the literal flag `flag_920434`; the runtime `$/…` placeholder formatting and string tables behind `0x932d80/0x932d84` (morale/lifecycle names), `0x9275c4..0x927874/0x927894` (faction/leader strings), `0x95da23+0x130*i` (base names), `0x98ad88+0x34*tid` (design names); the combat-display modifier message lists `0x8f7944/48/4c/50` and `FUN_004feb90`/`FUN_0061482f` string ids (still unmodeled, only count 4/4/4 per list and the `:29391/:29442` 0x8f794c writes are anchored); which of the two duplicate `COMBATSURVIVE` script captions renders; the advisor-pane timer/modal guards (`FUN_005d8123`, `FUN_0061426d`, `FUN_004836a0`) are anchored but not replayed; `FUN_00550350`'s drawing internals (rects, animation frames) and the second facing branch; `FUN_004737e0`/`FUN_005ab240`/`FUN_005a2d60` UI calls; the `param_4 & 0x4000` branch of `FUN_00550350`; CRT `_rand` is B83's; no box, /proc, gdb, game-binary load.

**B110 (s356-b46, slice P68) — MAIN MAP SCREEN FROM LIVE STATE: render the FULL live sim world (no camera scroll; the whole W x H map at one fixed integer scale inside the map pane rect) on the 800x600 chrome harness of B93/B99/B105, overlay precedence bases > units > improvements > terrain, no selection highlight (`sim/mapscreencore.py`, `sim/mapscreen.py`, `scripts/b110_mutate.py`).**

*Definition.* `sim.mapscreen` advances the live sim model one round exactly as B93/B99/B105 (`sim.ai.simulate(m54b_clean.SAV, planet.MP, alpha.json, 1)`), reads the live World's W x H = 64 x 64 tile grid (save grid cell = 22 B: +2 high nibble terrain type, low nibble owner, +8 dword improvement mask) plus the live 18 bases and 81 units, and renders the **whole map, no camera scroll**, into the central **map pane rect** on the same 800x600 harness (shipped `programs/Icons.pcx`, B68 top console bar + bottom status bar). **Viewport rule (pinned):** `script_parsed.json` has 1,357 panes and NO map-view pane (the five in-game HUD panes STATUSLABS/STATUSENERGY/STATUSCOMM/ENDYOURTURN/FINISHINGTURN are its in-game chrome), so the map pane rect is declared from that in-game HUD geometry: the 800x600 INGAME_HUD pane model (`sim.uiflow.build_hud_model`) inset by the B68 chrome bars — top console bar `[0,0,799,24]` (25 px) and bottom status bar `[0,548,799,591]` — giving `MAP_PANE_RECT = (0,25,800,548)` (800 x 523). One uniform integer scale `s = min(800//64, 523//64) = 8` renders every tile as an 8x8 block inside the grid rect `(144,30,656,542)` (512 x 512, centred horizontally and vertically; pane height 523 = 8*64 + 3 so the modulo remainder is 3 < s and the unused centred padding is 11 px); all 64x64 = 4,096 tiles are drawn (no hidden/cropped tile, no scroll, no camera). **Overlay precedence (pinned):** `base > unit > improvement > terrain` — per tile the top overlay wins: a tile with a base shows the base (owner palette 25+owner from the lowest-index base there), else a unit (17+owner, lowest-index unit), else an improvement (`mask & IMASK` with `IMASK = 0x81eca87c` = the union of the known alpha `#TERRAIN` MASK_SET bits 0,1,2,3,4,5,6,7,8,9,11,12,13,14,19; palette 16), else bare terrain (palette 0..15 = terrain type). No selection highlight: the model carries `selection: None` and the renderer draws none. Output: PNG 800x600 RGB + deterministic text digest (schema `smac-mapscreen/1`).

*Accept (runnable).* `python3 -u -m sim.mapscreen` prints `PASS B110: <n>/<n> gates  digest <hex16>` and writes `evidence/b110_mapscreen.txt` (gate rows + text digest) + `evidence/b110_mapscreen.png`; `python3 -u scripts/b110_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named killer per gate.

*Parity oracle.* live World fixture of `programs/saves/m54b_clean.SAV` (sha16 74d0f44ab9b9290b; 64x64 grid, 18 bases, 81 units on 45 unit tiles, year 2150, own_player 3) — the same live start state B93 uses; save grid cell bytes (`sim.save` 22-byte cells: +2 nibbles terrain/owner, +8 mask dword; `data/alpha.json` #TERRAIN rows + `sim.terrain.MASK_SET` known improvement bits); `script_parsed.json` sha16 3bd5acf76a8bbfe8 (1,357 panes; 5 in-game HUD panes) + `sim.uiflow.build_hud_model`; `programs/Icons.pcx` 800x600 sha16 e1e7e213717bb350; `evidence/fixtures/m45a_post.png` 800x600 sha16 f9d1a85e04ee71bc; B68 HUD bars (`sim.hud.render_hud_screen` top [0,0,799,24], bottom [0,548,799,591]; `uiflow.HUD_BAR=(548,592)`).

*Gates.* **G0** pins + inputs: shas script/alpha/fixture/icons/sav, 1,357 panes, the 14 MAP*-named pane ids are exactly the pinned menu/dialog set (no view pane: no MAPVIEW/MAINMAP/MAPWINDOW/MAPSCREEN/TILEMAP/VIEWMAP/GAMEMAP id), 5 HUD panes with Script.txt props, 800x600 assets, live World 64x64 / 18 bases / 81 units / year 2150 / own 3, map pane rect == (0,25,800,548) derived from the `sim.hud` bar constants (`HUD_TOP_BAR=(0,0,799,24)`, `HUD_STATUS_BAR=(0,548,799,591)`) + `uiflow.HUD_W/H` (top 25 / bottom 548 / width 800); **G1** window/scale/visibility: s = 8 integer == min(rect//dims), grid rect (144,30,656,542) inside the map pane, s*W x s*H == grid rect (full coverage), every tile palette entry in range (no sentinel) and class in `BUIT`, owner_rows carries the 4096 save owner nibbles, every tile centre pixel in the PNG equals its model palette colour, a hidden tile (skip (63,63) in the draw; mark the model tile class `?`/palette `ff`) changes both the rendered pixels and the model digest and fails the tile validity check, no camera/scroll term in the geometry; **G2** overlay precedence: precedence tuple == (base,unit,improvement,terrain), synthetic four/three/two-way overlay probes pick base, unit, improvement, terrain; lowest-index base/unit OWNER selection checked independently on the live world and on a two-owner stacked synthetic tile (owner colours 25+owner / 17+owner, owner_bad == 0); live overlap counts (18 bases, 45 unit tiles, 18 base+unit, 8 unit+known-improvement, 2 base+known-improvement, 934 improved); reversing the precedence changes the digest and exactly 971 tile classes; 33 distinct declared palette entries; **G3** no selection highlight: model selection is None, `render_png(model, selected=(28,42))` is byte-identical to the default render, a forced hi-lite colour is absent; **G4** determinism x2 + artifact: two builds identical model/digest == sha256(blob)[:16] == pinned, PNG 800x600 RGB bytes identical x2 == pinned sha16, differs from Icons base, the 31 palette colours used by the model all appear in the PNG, text digest line set/shape pinned.

*Mutants (Tier B, one named killer per gate + NO-OP).* `scripts/b110_mutate.py` (in-process patches): MU1 G0 pins corrupted (icons pin zeroed); MU2 G1+G4 tile (63,63) hidden from the draw (coverage + pin); MU3 G2+G4 overlay precedence reversed (terrain wins); MU4 G3 selection highlight drawn for a selected tile; MU5 G4 digest salted; MU6 G4 text digest row dropped; MU7 G0+G1+G4 map pane bottom moved (HUD_BOTTOM_Y mutated); MU8 NO-OP; MU9 occupancy reverts to the owner-vs-index bug (G2 owner-selection probe).

*DECLARED UNMODELED:* Script.txt has no map-view pane — the map pane rect is the declared HUD-chrome inset (not a fixture-measured map window, not a pixel copy of the original's isometric/isometric-tile art or zoom); tiles are flat semantic colour blocks at 8x8 px, no terrain art/PCX tiles, no map animation, no minimap, no unit/base icons, ownership fog or visibility masks, no cursor/selection/ranges, no resource/yield overlay, no camera/scrolling (full map fixed); improvement colours collapse all known mask bits to one colour; unknown mask bits (beyond IMASK) do not count as improvements; save tile cells are the 22-byte grid view, not the 80x80 `planet.MP`; the top/bottom bars reuse the B68 chrome; only Pillow's default font; the live state is one sim round from the save (no human input); no box, /proc, gdb, game-binary load.


**B109 (s356-b41, slice P67) — DIPLOMACY STATE MACHINE: the executable contact/war/peace/pact transition table from the diplo law bytes + the B57 AI's diplomatic choice** (`sim/diplo2core.py`, `sim/diplo2.py`, `scripts/b109_mutate.py`).

*Definition.* B36 decoded the word-A writer `FUN_00551a20` (161 insns) and its classifier; B39 the word-B API (`0x551c40`/`0x551cf0`/`0x551d70`); B37 the 50-tick lease cell; B40 the expel host; B51 put them in one `Diplomacy`; B57 wired the B51 model into the B44 50-turn AI loop under a declared policy fixture. B109 makes the **state machine** first-class and executable: (1) six canonical relation states are named from a word A by B36's own classifier order — `WAR` (`AT_WAR 0x10` set), else the ladder `PACT` (1) then `TREATY` (2) then `TRUCE` (4), else `CONTACT` (commlink `0x8`), else `NONE` — with one representative word per state (`0x0`, `0x8`, `0x4`, `0x2`, `0x3`, `0x80000118`); the five actions `contact/truce/treaty/pact/vendetta` are B36's `ACTIONS` masks. `transition_table()` executes all 6x5 pairs on BOTH the dump-extracted writer program (`sim.relations.load/extract_program/run_program`, read from the law-byte dump `scratch/m574/text.txt`, window `0x551a20..0x551c32`) AND the `Relations.set` model, requiring exact agreement, and maps each post word to its next state. The table's contact/peace/pact/war rows are cross-checked against the 16 recorded B36 transcript words (`evidence/b36_relations.txt`) parsed at run time. (2) `Diplomacy2` wraps `Diplomacy` with `state(a,b)` and `apply(a,b,action)` (a B51 write through the table); the recorded B36 transcript replays through it, pair-symmetric. (3) Lease (`0x40` arm -> cell 50, tick expiry clears `0x40`, state unchanged), peace-host (`0x523f23`) and expel-host (B40) transitions execute over the wrapped words and match the recorded B37/B39/B40 vectors parsed at run time. (4) The AI's diplomatic choice is REUSED verbatim from B57 (`sim/ai.py` loop + `sim.aidiplo.DiploRun` hook/end-round policy: 6 actors, turn-0 leases, 8-turn schedule, rotating partner, one tick/turn): `ai_choice(rnd, f)` re-derives each of the 270 trace rows (B57 digest `e309f628c0c0e92a`, base B44 digest `4c5edb1a92011258`); replaying that trace from a fresh `Diplomacy2` reproduces the B57 final A/B/C matrices and the final state histogram. No new law is invented; every gate reads bytes or recorded evidence.

*Accept (runnable).* `python3 -u -m sim.diplo2` prints `PASS B109: <n>/<n> gates  digest <hex16>` and writes `evidence/b109_diplo2.txt`; `python3 -u scripts/b109_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>` writes `evidence/b109_mutate.txt`.

*Parity oracle.* `scratch/m574/text.txt` `FUN_00551a20` window (161 insns, digest `b20f5818dee2d861`) via `sim.relations`; `evidence/b36_relations.txt` (16-event transcript, the recorded pre/post words), `b37_treaty.txt`, `b39_relapi.txt`, `b40_expelhost.txt`; `sim/diplo.py` (`Diplomacy`, `ACTIONS`, offsets, `parse_b36/b37/b39/b40`); `sim/relapi.py`; `sim/treaty.py`; `sim/expelhost.py`; `sim/aidiplo.py` (B57 `DiploRun`, `SCHEDULE`, `expel_fixture`, ANCHOR `e309f628c0c0e92a`); B51 digest `5ead80dcdc5f76f7`, B57 digest `e309f628c0c0e92a`, B36 digest `b20f5818dee2d861`.

*Gates.* **G0** pins: B36 window 161 insns / digest `b20f5818dee2d861` + 6 block predicates 0x7/1/0x10/0x17/0x1f/ANY + 10-op table; offsets A/B/cell, ACTIONS, WAR_SET, upgrade 0x2, lease cell 0x32; state table literal (6 states, 5 actions, representative words); **G1** transition table: 30/30 rows computed by the dump-extracted program AND `Relations.set` with 0 disagreements; printed table + digest pinned; every row obeys `ACTIONS`, post words carry WAR_SET with war, pact implies treaty, peace clears AT_WAR; **G2** state classifier/laws: `state_of` on a 10-high x 256-low word sweep agrees with `Relations.ladder` (ordered equality 1>2>4) + commlink/AT_WAR precedence, and `Relations.classify` is matched directly against `state_of` on every low byte (ladder states and no-ladder states) plus the 768 (cur,want) pairs, and the table is total/deterministic with `PACT` never reached without the treaty bit and `WAR` never returned by a peace action; **G3** transcript replay through `Diplomacy2`: all 16 recorded B36 events match the recorded post words, `apply()` returns `(pre_state, post_state)` equal to the table row, full-word A[a][b]==A[b][a]==recorded post and low status bits every step, second pair untouched; **G4** lease/peace-host/expel transitions: pact+lease gives state PACT word 0x43 cell 50, 49 ticks keep 0x40 / tick 50 clears it to word 0x3 cell 0 state PACT; peace host on WAR (pair vs self vs 0x2000001 skip vs 0x2000000) matches B39 vectors; B40 expel scenario (S1) over `Diplomacy2` matches the recorded B40 line, cell/word states printed; **G5** AI choice: reused B57 `run()` digest == pin and base digest == pin, 270/270 trace rows equal `ai_choice` formula, trace replay through `Diplomacy2` equals B57 final A/B/C matrices, final state histogram pinned (12 WAR ordered pairs + ...), action counts match B57; **G6** determinism x2 (rows + digest); **G7** live re-measure B36/B51/B57 digests unchanged (`b20f5818dee2d861`/`5ead80dcdc5f76f7`/`e309f628c0c0e92a`, no evidence write).

*Mutants (Tier A, every gate names its MU).* `scripts/b109_mutate.py` (in-process patches): MU1 G0 window digest pin zeroed; MU2 G1 war row executor drops the ladder clear; MU3 G1 pact row drops the treaty upgrade; MU4 G2 `state_of` ranks TRUCE above PACT or treats commlink as ladder; MU5 G3 `Diplomacy2.apply` passes the wrong action mask; MU6 G4 lease ticks 49 (expiry never reached on the pinned row); MU7 G5 `ai_choice` swaps truce/treaty or partner index; MU8 G6 gate row text salted; MU9 G7 B57 regress pin zeroed; MU10 NO-OP.

*DECLARED UNMODELED:* the live AI attitude/choice is B57's declared policy fixture (B51/B57 UNMODELED: which live caller picks each action); word-B bit semantics beyond the B39 API vectors; the B36 ladder body beyond the byte program; which live event fires an expel; save/UI persistence of A/B/cell; the CRC/redraw call `0x5e4afc` and war-record globals are B36's; no box, /proc, gdb, game-binary load.

**B107 (s356-b42, slice P65) — PRODUCTION-VISIT PHASE, STATICALLY DECODED PARTS ONLY: executable model of the B100-decoded visit order, the FUN_004ef6d0 income/governor/pay-gate call-chain shape, the founder plan caps 3/4/5 and the two FUN_0055f650 callers; emits a structured visit trace for a synthetic base (`sim/prodvisit.py`).**

*Definition.* A narrow executable model of ONLY the statically decoded parts of the production-visit phase from B100: (1) within-turn visit ORDER read from the bodies — `FUN_005208f0` runs `FUN_00520540` (production visit) then `FUN_00556690` (AI strategy) then `FUN_005a1ad0` (unit order); `FUN_00520540` loops owned bases calling `FUN_004f5a70(i)` (`shard_013.c:11570`) which calls `FUN_004ef6d0()` (`shard_012.c:24182`); `FUN_00520c10` and `FUN_00521070` run `FUN_005208f0` before `FUN_0056d0c0`, which calls `FUN_0056cdf0(iVar4)` (`shard_014.c:13811`), and `FUN_0050ef60` runs `FUN_0050d140` before `FUN_0056cdf0(*piVar1)` (`shard_013.c:2663,2734`); (2) the production-visit call-chain shape — `FUN_004ef6d0` income add `+0x20 += +0x68` (`shard_012.c:20695`) guarded by `+0x68>=0 && head!=-0x26 && (+0x18&2)==0` (`:20693-20694`), governor gate (`:20700-20706`) -> `FUN_004e5ae0()` (`:20707`) -> `FUN_004f6030(param_1,0,0,0)` (`:14831`) then `FUN_004e5560(param_1,uVar3)` (`:14832`) which writes the queue head (`:14650`), then the pay loop `while (head != -0x26)` (`:20711`) with price `FUN_004e40a0()` (`:20715`) * `FUN_005ac950()` (`:20720`) and the storage gate `storage < price` (`:20722`); (3) founder plan caps `3/4/5` parsed from the `FUN_0059ce10` `_rand()%3` prelude tuples; (4) the two `FUN_0055f650` callers `shard_013.c:2170` (`FUN_0050d140`) and `shard_014.c:13716` (`FUN_0056cdf0`); (5) a structured `smac-prodvisit/1` visit trace for synthetic bases (income add, governor call marked UNMODELED, pay gate, colony-pod branch predicate, outcome) in decoded phase order.

*Accept (runnable).* `python3 -u -m sim.prodvisit` prints `PASS B107: <n>/<n> gates  digest <hex16>` and writes `evidence/b107_prodvisit.txt`; `python3 -u scripts/b107_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>` writes `evidence/b107_mutate.txt`.

*Parity oracle.* `ghidra_out/shard_012.c` (`d24d8a7353bbfb21`) `FUN_004ef6d0`/`FUN_004e5ae0`/`FUN_004e5560`/`FUN_004f5a70`, `shard_013.c` (`96c24279b0fe7a31`) `FUN_005208f0`/`FUN_00520540`/`FUN_00520c10`/`FUN_00521070`/`FUN_0050ef60`/`FUN_0050d140`, `shard_014.c` (`f2d37c1231a38f1b`) `FUN_0056d0c0`/`FUN_0056cdf0`/`FUN_0055f650`, `shard_015.c` (`fcfcc641560d1d64`) `FUN_0059ce10`; B90 `sim/aifoundcore.py` anchors.

*Gates.* **G0** pins + function-anchor lines: shard sha16 pins match, 42 shards, the decoded anchor line numbers computed from the dump equal the cited lines (20695,20707,20711,20715,20720,20722,14831,14832,14650,11659,11666,11668,11570,24182,13811,2663,2734,2170,13716); **G1** within-turn order: `FUN_005208f0` phase order == `[FUN_00520540, FUN_00556690, FUN_005a1ad0]`, `FUN_00520540` calls `FUN_004f5a70` and `FUN_004f5a70` calls `FUN_004ef6d0`, `FUN_00520c10`/`FUN_00521070` visit-before-AI-turn, `FUN_0056d0c0` calls `FUN_0056cdf0`, `FUN_0050ef60` active-before-order; **G2** visit call-chain bytes: the exact income-add/governor/pay-loop/price/gate tokens plus `FUN_004e5ae0` calls `FUN_004f6030` then `FUN_004e5560` and `FUN_004e5560` head-store token; **G3** founder plan caps: `FUN_0059ce10` `_rand()%3` prelude parses to tuples `(0x1e,6,2,3,5)/(0x3c,0xc,3,4,6)/(0x50,0x10,4,5,6)`, caps `(3,4,5)`, and `startup_cap(draw)` returns 3/4/5 for mod-3 draws; **G4** `FUN_0055f650` callers: scan all 42 shards, exactly the two direct sites `(shard_013.c,2170,FUN_0050d140)` and `(shard_014.c,13716,FUN_0056cdf0)`; colony plan-8 predicate anchored in the body; **G5** structured visit trace: the synthetic-base trace equals the expected case table (income applied/skipped, governor gate boolean from flags/human bit, pay price gate, storage arithmetic, colony branch `plan==8 && world_byte==1 && capacity>1`, outcomes) and phase order is emitted; **G6** determinism x2 + `smac-prodvisit/1` digest pinned and byte length pinned; **G7** scope guard: the governor choice is `None`/`UNMODELED` at every governor event, no founder-call event is claimed, head source is `synthetic-input`, and artifact scope says `governor_choice=UNMODELED`, `founder_call_capture=UNMODELED`, `p58_dependency=false`.

*Mutants (Tier A, every gate names its MU).* `scripts/b107_mutate.py`: MU1 G0+G6 pin tamper; MU2 G1+G5+G6 phase order inverted (trace phase order moves too); MU3 G2+G6 full governor-gate token check forced false; MU4 G3+G6 startup caps altered; MU5 G4+G6 bogus `FUN_0055f650` call site; MU6 G5+G6 visit arithmetic defect; MU7 G7+G6 a governor item choice is invented and scope marked modeled (both trace and artifact scope); MU8 G6 digest salted; MU9 G5+G6 colony-branch predicate forced false; MU10 NO-OP.

*DECLARED UNMODELED / OUT OF SCOPE.* The governor's per-base per-turn item choice (`FUN_004f6030`'s 30,475 B body) is NOT modeled: synthetic bases carry their head item as input and the governor event is recorded UNMODELED with `choice=None`; the founder-call capture (`FUN_0055f650` execution, founder sites/timing) belongs to P58-ANS/B111 and is not modeled; the exact price formulas of `FUN_004e40a0`/`FUN_005ac950` are supplied as synthetic factors; non-colony completion arms, facility first-build checks, `FUN_005f6de9`/`FUN_00406060` UI/event arms, the 0x94d438 capacity table values, unit movement/MP, and the 0x94e5a8/0x94eca8 site gates are declared; no box, /proc, gdb, game-binary load, no dependency on P58.
**B106 (s356-b44, slice P64) — LCG DRAW-USE DECODE: what the six live LCG draw sites feed — call arguments/ranges (literal or computed bound), loop context and returned-value consumer — decoded from the raw x86 function bytes and ghidra_out bodies, with the per-interval per-site draw-count table (`sim/lcgusecore.py`, `sim/lcguse.py`, `scripts/b106_mutate.py`; s356 lane b44 authors this rung).**

*Definition.* B101 attributed 107 game-LCG draws (evidence/b95_draws.txt:14-25; b101 histogram pin sha16 3ceab8711f8105d7) to six live call+5 sites into the wrapper `FUN_00625af1` (0x625af1 -> body FUN_00625a0f: `state=state*0x19660d+0x3c6ef35f; return (((state&0xffff)*(hi-lo))>>16)+lo`). B106 decodes for each site, from the function bytes (`evidence/b106_sites.txt`, objdump raw bytes captured once by `scripts/b106_capture_sites.py`) and the decompiled bodies (`ghidra_out/shard_013.c`, `shard_015.c`, `shard_018.c`): the two arguments/range (lo always 0; hi literal or computed bound), the loop context, and where the return value goes. Sites: **0x588577 FUN_00585720** call 0x588572, hi = `local_54 = FUN_00584640()` ([ebp-0x50], 0x58841a/0x588428), no loop, LCG leg only when `DAT_0091c62c==0` (else CRT `_rand()%local_54`), consumer `cmp esi,edx; jl 0x5888a4` (threshold `iVar9 + (flag?0:DAT_0092a278)`), 85 draws bulk every interval; **0x5ebb62 FUN_005ebb36** call 0x5ebb5d, `(0,0xffff)` literal, `while([obj+0x400]==0)` reject-zero loop storing the draw to `[obj+0x400]` (6 draws, interval 0 only); **0x519d54 FUN_00519b00** call 0x519d4f, `(0,max(DAT_00985af4,100))` computed bound max pattern (0x519d3d..0x519d47), skip when draw >= DAT_00985af4, event index `draw*0x130` (7 draws, intervals 5..11); **0x519dbe FUN_00519b00** call 0x519db9, `(0,0x16)` literal -> ESI -> `switch(esi)` with 22 arms 0..0x15 (1 draw, interval 10); **0x51a6fc FUN_00519b00** call 0x51a6f7, `(0,0x14)` literal -> `inc eax; [ebp-0x20]=eax`, after the 9-ring scan (`cmp eax,9` 0x51a818) used as fallback ring index into `0x67850c` (1 draw, interval 10); **0x5aa212 FUN_005aa030** call 0x5aa20d, `(0,local_8+1)` computed bound (`local_8 = FUN_005a90a0` store 0x5aa159, scaled `(local_8<<8)/iVar1` when `DAT_00985ac4&0x200`), human leg only (`DAT_00985b10` bit, else CRT `_rand()%`), loop `esi=0..0x58` (0x59=89 candidates) `if(local_c<iVar1){local_10=iVar4;local_c=iVar1}` argmax returning `local_10` (7 draws, interval 10). Intervals are the B95/B101/B102 convention: interval k = trace turn k = boundary state k -> k+1.

*Accept (runnable).* `python3 -u -m sim.lcguse` prints `PASS B106: 5/5 gates  digest 6be3af3f2bdf58cb` and writes `evidence/b106_lcguse.txt`; `python3 -u scripts/b106_mutate.py` -> `RUN PASS 7 mutants, NO-OP MU8` (`evidence/b106_mutate.txt`). No box, /proc, gdb or game-binary load in the accept.

*Parity oracle.* `evidence/b106_sites.txt` sha16 dcce6143a65b5280; shards 013/015/018 pins; B101 evidence/load-callsite census pins (hist 3ceab8711f8105d7, site->fn 110ab5cfdb97733a, census b26089e9ec5534f9, digest c57ca2bad13f76be); B102 digest 9a6a9efdeb249dbd + 12 per-turn counts; B95 lcg_steps pin [9,6,12,11,7,11,5,14,7,5,16,4].

*Gates.* **G0** pins + census + body anchors: sites/evidence/shard sha16 pins, B101/B102 PASS+pin lines, 6/6 live sites are census call+5 whose decoded e8 rel32 target is 0x625af1, site->fn matches ghidra_out; 36 body anchor lines match exact line content at the pinned line number; **G1** decoded args/ranges from bytes: all 6 raw push descriptors + resolved def-chain links exact (literal 0xffff/0x16/0x14; 0x588577 raw slot -0x50 <- call 0x584640 and store [ebp-0x50]; 0x519d54 raw imm 100 <- max(DAT_00985af4,100) cmp/jg/mov pattern, stride 0x130 via LEA SIB; 0x5aa212 raw inc slot -4 <- call 0x5a90a0 and store [ebp-4], +1), plus probes: stripping all mnemonics keeps decode, flipping the 0x14 push byte to 0x0a changes hi, flipping an e8 rel32 byte changes the callee; **G2** loop/consumer features exact per site + body decode (event switch 22 cases == 0x16, ring loop bound 9, candidate loop 0x59, argmax stores, reject-zero 0x400 loop); **G3** per-interval per-site 12x6 count table built from the G3 histogram rows parsed straight from `evidence/b101_drawcalls.txt` (parsed rows == log hist, both sha16 3ceab8711f8105d7), per-turn totals == B95 pin == B102 replay counts, site totals [85,6,7,1,1,7] sum 107, table sha16 b077ad705c71e392; **G4** determinism x2 + `smac-lcguse/1` artifact digest 6be3af3f2bdf58cb, 3762 B, shape strict.

*Mutants (Tier A, every gate names its MU).* `scripts/b106_mutate.py` in-process (reset snapshots lcgusecore, lcguse and drawcallscore pins): MU1 sites sha16 pin zeroed (G0+G4); MU2 site 0x51a6fc hi forced 15 (G1+G4); MU3 0x588577 consumer_jl zeroed (G2+G4); MU4 interval-5 count +1 (G3+G4); MU5 build digest zeroed (G4); MU6 B102 counts interval 0 +1 (G3+G4); MU7 0x5aa212 raw hi slot -4 re-keyed to -8 (def-chain link mismatch, G1+G4); MU8 NO-OP. Measured `RUN PASS 7 mutants, NO-OP MU8`.

*DECLARED UNMODELED:* static decode only, no box re-run; semantic game role labels beyond the decoded draw use; runtime values of computed bounds (local_54/local_8 are per-call state; only provenance and formula are decoded); CRT `_rand` branch values; the non-live call sites in the same functions (0x519e4e/0x519fab/0x51a108 etc., and 0x588577 is the only 625af1 call in FUN_00585720); module/wrapper internals beyond B83/B101; no /proc, gdb or binary load in the accept.

**B108 (s356-p0, slice P66) — FORCED-SEED PER-TURN RNG LEDGER: join B95 boundary states, B101 call-site histogram and B102 draw values into one per-interval event list (`sim/rngledgercore.py`, `sim/rngledger.py`, `scripts/b108_mutate.py`).**

*Definition.* Three pinned sources describe the same forced-clock (0x12345678) 12-interval run: B95 (`evidence/b95_draws.txt:13-27`) the 13 boundary states and per-interval `lcg_steps` (total 107); B101 (`evidence/b101_drawcalls.txt:13-42`) the per-interval per-site call-site histogram (23 rows, 6 sites, 12 intervals, counts pinned sha16 3ceab8711f8105d7, total 107); B102 (`evidence/b102_rngreplay.txt:19-32`) the reconstructed raw draw values `v = state & 0xffff` for every interval (B102 artifact digest 9a6a9efdeb249dbd, total 107). B108 joins them into ONE ledger: 107 events, each `(interval, position, site, caller, value)` with `interval` = trace turn 0..11, `position` = 0..n-1 within the interval, `site` the B101 return address, `caller` its ghidra_out enclosing function, `value` the B102 range-collapse raw value.

**RECONSTRUCTION RULE (R-ORD1, stated, NOT a hook fact).** B101 pins per-interval site COUNTS only (the hook log's true within-interval order was not recorded). The ledger therefore orders each interval's events deterministically: the interval's sites are taken in ascending site-address order (the order B101's histogram prints), each site occupying `count` consecutive positions, and the interval's B102 draw values fill positions 0..n-1 in B102 draw order. The ordering is a reconstruction applied deterministically — NOT claimed to be the literal hook-log order.

*Accept (runnable).* `python3 -u -m sim.rngledger` prints `PASS B108: <n>/<n> gates  digest <hex16>` and writes `evidence/b108_rngledger.txt`; `python3 -u scripts/b108_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>`, one named mutant per gate. Pure text reads of committed evidence; no box, /proc, gdb, game binary.

*Parity oracle.* Per-interval per-site counts == B101 histogram pin (sha16 3ceab8711f8105d7); per-interval values == B102 pin (artifact digest 9a6a9efdeb249dbd; per-interval values sha16 rows `evidence/b102_rngreplay.txt:21-32`); counts sum == B95 lcg_steps sum 107 (`evidence/b95_draws.txt:26`); source pins B95 sha16 32e1a29713db9966, site->caller map `evidence/b101_drawcalls.txt:40` (pinned by SITE_FN_PIN in G0).

*Gates.* **G0** pins + three-source parse: B95 sha16 == pin; B95 rows 12 turns 0..11 / boundaries 13 / lcg sum 107; B101 histogram parsed rows 23 in 12 intervals with 6 sites all mapped to their ghidra_out caller (0x519d54/0x519dbe/0x51a6fc FUN_00519b00, 0x588577 FUN_00585720, 0x5aa212 FUN_005aa030, 0x5ebb62 FUN_005ebb36) and per-turn counts == B95 lcg_steps; B102 recomputed build digest == pin and each interval's evidence values sha16 == recomputed values sha16. **G1** per-interval per-site counts == B101 histogram: ledger interval k per-site counts (site, caller, count) equal the B101 rows exactly; 23 (turn,site) blocks; total 107; recomputed histogram sha16 == pin 3ceab8711f8105d7. **G2** values == B102 pin: every ledged event value == B102 reconstructed draw value at the same (interval, position); per-interval values sha16 == B102 evidence row; B102 build digest == pin 9a6a9efdeb249dbd and the values-only digest (all 12 interval lists) == its own pin 3b4ecbbdf8a73101. **G3** ledger structure + R-ORD1: 12 intervals, 107 events, (interval, position) unique and contiguous 0..n-1, events sorted (interval, position); each interval's blocks match R-ORD1 (ascending site, counts) and the order rule is declared in the artifact and evidence. **G4** determinism x2 + artifact: two builds equal blob + digest; sha256(blob)[:16] == digest pin; schema `smac-rngledger/1` shape (107 events, 12 intervals, fields); no id()/wall-clock.

*Mutants (Tier A, every gate names its MU).* `scripts/b108_mutate.py` (in-process patches): MU1 G0 B95 sha16 pin zeroed; MU2 G0 B101 histogram sha16 pin zeroed; MU3 G1 B101 hist parser drops one row (turn-10 0x5aa212); MU4 G1 a site's caller misattributed (0x588577 -> FUN_005aa030); MU5 G2 one interval's value list reversed; MU6 G3 R-ORD1 order reversed (descending site); MU7 G4 digest salted with id(art); MU8 NO-OP control.

*DECLARED UNMODELED:* the literal hook-log within-interval event order (B101 pins counts only; R-ORD1 is a deterministic reconstruction, stated as such); per-call (lo,hi) arguments of individual draws (B102 range-collapse raw value only); CRT `_rand` stream; the 7 round-reseed events (B95/B101/B102 own them); pre-t0 and post-t12 draws (outside the 12 intervals); no box, /proc, gdb, game-binary load.

**B112 (s357-b44, slice P69) — GOVERNOR ITEM-CHOICE LAW PROBE: decode the production governor FUN_004f6030's scoring/choice terms from the shard bytes, enumerate the full 216-event QUEUE corpus of evidence/p58_prod.txt, and predict the chosen item per event from the captured base snapshot fields; BLOCKED when the governor reads inputs the capture does not carry (`sim/govchoicecore.py`, `sim/govchoice.py`, `scripts/b112_mutate.py`).**

*Definition.* P58-ANS captured the forced-seed 30-turn production calendar: 216 `QUEUE` head_before->item events (212 in `evidence/p58_prod.txt:15-197` + 4 y=2150 in `evidence/p58_gdb_a.log:51-54`; `evidence/p58_prod.txt:5` names the split, `:198` pins the 216 item histogram), with base snapshot fields owner, pop, x, y, head, min. B112 decodes from `ghidra_out/shard_012.c` (`FUN_004f6030` @ 0x4f6030, 30,475 B, lines 24338-29064, called only from `FUN_004e5ae0` at :14831/:14849/:14872/:14874/:14880/:14884/:14892; result stored to the queue head `base+0x50` by `FUN_004e5560` :14650) how the governor ranks and chooses the item a base queues: (1) parameter encoding — negative `param_1` is `-1-base` with mode flag 1, non-negative is the base index; base owner from `0x95da14` stride 0x130, tile x/y from `0x95da10/0x95da12` stride 0x98; (2) candidate item encoding — positive ids are unit designs from the 512-record design table (`0x98adb1/0x98adb2` stride 0x34) selected by the design loop (stores `local_108 = local_18`, :27467/:27483); negative ids are facilities `-(record)` for the 72-record FACILITIES table: records 1..38 from the `local_1c < 0x27` loop (store `-pbVar10`, :28574/:28581) and records 39..71 from the `param_1 + 0x27` loop (`while param_1 < 0x21`, store `-local_d4`, :28613/:28954/:29010); three best slots initialised 999999 (`0xf423f`) with slot items `(-(uint)(iVar9!=0) & 0x186c5) - 0x26` = [-38, 99999, 99999] (:25668-25674); (3) scoring — base priority 0x100 scaled by base/faction counts and item-table columns (`0x984d4c + item*0x30` fields × the four player-state bits at `DAT_008f0d60+0x1c`), tech-prerequisite switch (`0x200/0x1000/0x2000/0x800/0x400/0x800000/0x20000/0x8000/0x100000` bits of `DAT_008f0d60+0x1c`, :27406-27449), cost normalisation `((cost + c) * score) / c` (:27379, :28780, :28784-28785), duplicate-queued facility bitmask `local_5c0[-(head)-39]` (`0x9c = 39*4`, :24978-24980, `local_6c = local_5c0[param_1] & owner_bit`, :28623) with multiplier 2 (:28795-28800), final score `(((pet * prio * 0x400) / (weight + 0x400)) * 8) / (duration + 8)` (:28807), ×3/4 bonus (:28814-28816), ×2 other-base-same-item penalty (:28835-28842), advisor penalty +100000 (:27460, :28951), min-score choice with tie rule (:27462-27468) and slot-1/2 rule (:27480-27484); (4) fallback/outputs — if the chosen item is negative or its design type is unbuildable, pick the cheapest unit design of type 1/2/3 (`0x98adb2`) with bit 4 set (:29027-29055), return slot 0 (:29012), `*param_2=local_104`, `*param_3=local_100`, `*param_4=local_124[0]` (:29016/:29023/:29059); zero RNG references in the body. The gate enumerates the FULL 216-event corpus, joins the captured fields, pins the law's own core set — the 21 Colony Pod choices (item 0 = unit design id 0 = Colony Pod per `sim/ai.py` POLICY_ITEMS) and the 14 switches among them (head_before != 0, i.e. the governor replacing a different head with Colony Pod) — and reports every event's prediction plus match rates WITH denominators (xx/216; core xx/21, xx/14). When the law reads inputs absent from the captured fields the outcome is BLOCKED with one question (derived, not asserted: the missing-input set is measured against the capture's field keys, evaluable events == 0).

*Accept (runnable).* `python3 -u -m sim.govchoice` prints `PASS B112: <n>/<n> gates  digest <hex16>` and `BLOCKED B112: <question>` and writes `evidence/b112_govchoice.txt` (gate rows, pins, per-event 216-row prediction table, rates with denominators, digest); `python3 -u scripts/b112_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>` writes `evidence/b112_mutate.txt`. Zero box, /proc, gdb or game-binary load in the accept (pure text reads of committed evidence + shard).

*Parity oracle.* `evidence/p58_prod.txt` sha16 9e0f1a60694070c7 (pin; PASS P58-ANS 6/6 digest 5eca84b5e553b6ee, QUEUE 216, summary item counts :198, ITEM0 21 choices :199, HEADS :201); `evidence/p58_gdb_a.log` sha16 fcbec079caa07052 (216 `QUEUE` lines incl. y=2150 lines 51-54, 574 `BASESNAP` lines); `ghidra_out/shard_012.c` sha16 d24d8a7353bbfb21 (`FUN_004f6030` :24338, `FUN_004e5ae0` :14812, `FUN_004e5560` :14623); `ghidra_out/index.csv` row `0x004f6030,FUN_004f6030,30475,...,012`; `sim/ai.py` POLICY_ITEMS `{0: "Colony Pod", 2: "Scout Patrol"}`.

*Gates.* **G0** pins + function identity: three sha16 pins, parsed P58-ANS PASS line (ng==nt>0, digest == pin), index row, FUN_004f6030 header/size/end marker, exactly 7 call sites all inside FUN_004e5ae0, head-store line; **G1** full 216-event corpus: calendar 212 (per-year arrow count == printed queue_events) + 4 y=2150 = 216, item histogram == p58_prod summary line (sum 216), calendar events == non-2150 log events, 212/212 snapshot joins by (y,x,y), baseline stay == 121/216 == HEADS line, item0 == 21, switches == 14, ITEM0 line parsed == derived 21 rows, item0 events set == calendar set, capture field key sets exact (BASESNAP 9 keys, QUEUE 9 keys); **G2** entry/base-state decode anchors (:24526-:24551, :24619) + number of `-1 - (int)param_1` occurrences; **G3** item-encoding loops: slot init values [-38,99999,99999] computed from the parsed expression, facility loop 1 bound 0x27 + store, facility loop 2 offset 0x27 + bound 0x21 + stores, unit design stride 0x34 + base priority `(byte+2)*0x100` + positive store, every corpus item within the decoded encoding (design 0..511 or facility -1..-71); **G4** scoring terms: priority 0x100 + item-table column anchors, tech switch bits, cost normalisation, duplicate bitmask `0x9c` arithmetic, 0x400/8/8 formula parsed from :28807, ×3/4 and ×2 penalties, tie rule, advisor +100000; **G5** fallback/outputs: chosen<0/unbuildable predicate, cheapest type 1/2/3 bit-4 fallback, return slot 0, param_2/3/4 stores, zero RNG refs in body; **G6** input-gap/BLOCKED derivation: distinct DAT globals referenced (163), captured field addresses (0x95da10/12/14/16/50/60) all present, required-missing scoring inputs present in the body (0x95da9c facility mask, 0x94e7a8 tech/attitude, 0x927a68 strategy, 0x94d828, 0x94d650, 0x94d434, 0x94d448, 0x94eda8, 0x94e5a8, 0x984d4c/0x984d44 item table, 0x98adb2 design table, 0x933282 units, 0x8f0d60 state, 0x94de84, 0x95daa4) measured against the captured field keys (16 absent), evaluable events == 0 -> blocked derived true; **G7** per-event predictions + rates + determinism: 216 rows (law predicted None, baseline predicted head_before), law match n/a (denominator 216, evaluable 0/216 from the 16 missing required inputs), baseline 121/216, core 21/14, core baseline 7/21, ITEM0 21-row tuple list equal, digest x2 equal == pinned, schema `smac-govchoice/1`.

*Mutants (Tier A, every gate names its MU).* `scripts/b112_mutate.py` (in-process patches): MU1 G0+G7 shard_012 pin + P58-ANS PASS digest pin zeroed; MU2 G1+G7 y=2150 events dropped from the corpus; MU3 G2+G7 entry anchor expectation mutated; MU4 G3 facility loop-2 offset 0x27 -> 0x26; MU5 G4 formula scale 0x400 -> 0x3ff; MU6 G5+G7 return-slot expectation mutated; MU7 G6+G7 one required-missing input dropped (0x95da9c); MU8 G7 digest salted with id(artifact); MU9 G1+G7 switch predicate mutated (head_before != 0 -> head_before == 0); MU11 G6+G7 required-missing list emptied -> evaluable != 0; MU10 NO-OP.

*DECLARED UNMODELED / BLOCKED.* The governor's numeric choice is NOT predicted: the scoring reads per-base buildings (`0x95da9c` facility mask, 21 refs), faction tech/attitude tables (`0x94e7a8`, `0x94eda8`, `0x94e5a8`), faction strategy/energy records (`0x927a68`, `0x94d828`, `0x94d434`, `0x94d448`), the item/design/unit tables (`0x984d4c`, `0x984d44`, `0x98adb2`, `0x933282`) and the 173-ref player-state block `DAT_008f0d60`, none of which the P58 BASESNAP/QUEUE capture records (owner/pop/x/y/head/min only; pop only at year boundaries, min only live at the event). Per-event law prediction is None (unevaluable); the reported 121/216 is the declared NULL baseline (stay = head_before), not a law fit. The exact per-role unit-score switch arms (big switch over unit plan types) are anchored only at the loop/score/cost terms, not enumerated arm by arm; the advisor path (negative param_1, `param_4 != 0`, +100000 tie re-query) is anchored but not executed; the visit gate that chooses WHICH base-years call the governor is B107's; item names beyond 0/2 are the capture's `item#N`; no box, /proc, gdb, game-binary load.

**B113 (s357-p0, slice P70) — CALENDAR MODEL: parse the pinned P58-ANS production calendar (574 base-count snapshots over 30 boundaries, 216 queue events, 21 Colony Pod choices, 5 founders, r65 destroy) into structured per-turn records and derive the live-label n_bases series, then compare row-by-row against the pinned forced-seed 30-turn traces (`sim/calendarcore.py`, `sim/calendar.py`, `scripts/b113_mutate.py`; s357 lane p0 authors this rung).**

*Definition.* `evidence/p58_prod.txt` (pin sha16 9e0f1a60694070c7) carries: header/footer summary lines; 5 FOUNDERS rows (year, round, unit, owner, tile, result, aipod, podcall, caller); 30 per-boundary blocks `y=<year> bases=<N> queue_events=<M>` (2151..2180) with the listed base rows that had queue activity (`b<idx> tile=(x,y) owner=<o> head_before->item(name)->...`, 153 tile-years, 212 run events; the footer QUEUE SUMMARY counts all 216 events = 212 run + 4 pre-boundary y=2150 events, items 2 x2 and -3 x2); SNAPSHOT TRANSITIONS (counts, 4 owner transfers, destroy drops). The LIVE mapping pinned by this rung: live turn k (1..30) <-> boundary year 2150+k; round = 2100+year; founder/destroy live turn = round-50 (founder rounds 62,66,69,75,79 -> live turns 12,16,19,25,29; destroy round 65 -> live turn 15, event year 2165, drop boundary 2166); trace turn t (0..29) has year_before 2150+t, year_after 2151+t. Law-derived live-label series: n_bases at boundary 2150+k = initial 18 + founders with live_turn < k - destroys with live_turn < k; it must equal the parsed `bases=N` header for every turn.

*Accept (runnable).* `python3 -u -m sim.calendar` prints `PASS B113: <n>/<n> gates  digest <hex16>` and writes `evidence/b113_calendar.txt`; `python3 -u scripts/b113_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU8`. Pure text reads; no box, /proc, gdb or game-binary load.

*Parity oracle.* `evidence/p58_prod.txt` sha16 pin 9e0f1a60694070c7 (its own P58-ANS PASS 6/6 digest 5eca84b5e553b6ee); `evidence/trace_b82a.jsonl` sha16 e4bf6767cc3168ec; `evidence/trace_b82b.jsonl` sha16 f31ddcfcd3f649be; derived mapping digest 51d086960e067434; derived live-label series digest d301c514c4a1ab59; smac-calendar/1 digest 88f4713ae2b865af (3323 B).

*Gates.* **G0** pins + parse: three sha16 pins; 30 contiguous blocks 2151..2180, 574 base-count sum, 153 listed base rows, 212 run events, 5 founders, 0 parse errors, footer PASS stamp. **G1** boundary series: parsed counts == [18 x12, 19,19,19, 18, 19,19,19, 20 x6, 21 x4, 22]; transitions recomputed from headers == footer {2163:+1, 2166:-1, 2167:+1, 2170:+1, 2176:+1, 2180:+1}; drop (2166,(16,4),owner 5); 4 owner transfers; every listed tile owner change agrees with the declared transfers. **G2** queue chains: 212 run events == per-year header counts; 21 Colony Pod choices, 14 switches (head_before != 0), 17 item2; footer 216 = 212 + {2:2, -3:2}; 59 intra-year continuations (events - rows; chain tokens encode items only); item names match sim/ai.py POLICY_ITEMS (0 Colony Pod, 2 Scout Patrol). **G3** founders + destroy: 5 founder tuples equal expected; round==year-2100; AIPOD/PODCALL/FOUNDCALL 0x00563d8b chain; result == new base index/tile/owner in the next boundary block (5/5); block FOUND annotation 5/5; destroy drop -> round 65, event year 2165, live turn 15. **G4** mapping + series digests: mapping digest == pin, turns k<->2150+k, founder live turns [12,16,19,25,29], destroy live turn 15, live_turn anchored on the parsed FOUND row year / drop boundary and == round-50 == event_year-2150; series digest == pin and law-derived series equals both the parsed headers and the expected counts. **G5** trace comparison: both traces 30 rows years 2151..2180 with equal n_bases; row-by-row 28/30 equal; mismatches exactly trace turn 14 (year 2165: trace 18 vs derived 19) and turn 28 (year 2179: trace 22 vs derived 21), each equal to the next turn's derived value (one turn early: destroy r65, founder r79); trace delta turns [12,14,16,19,25,28] vs derived live delta turns [12,15,16,19,25,29]; 2 misattributed rows. **G6** determinism x2 + artifact: two builds equal, sha256(blob)[:16] == digest pin, 3323 B == pin, schema smac-calendar/1.

*Mutants (Tier A, every gate names its MU).* `scripts/b113_mutate.py` (in-process patches): MU1 G0 PROD_PIN zeroed; MU2 G1+G6 parsed owner_transfers emptied; MU3 G2+G6 item0 switches = item0 count; MU4 G3+G6 r75 founder unit +1; MU5 G4+G6 mapping turn-year off by one; MU6 G5+G6 trace A row 0 n_after +1; MU7 G6 per-call counter nonce in artifact; MU8 NO-OP control; MU9 G3+G4+G5+G6 destroy live_turn re-anchored on the drop boundary (16).

*DECLARED UNMODELED:* the full 574 base roster per boundary (the text carries only the 153 tile-years with queue activity plus the declared counts; owner/tile of silent bases are not in this file); the 4 pre-boundary y=2150 queue events are known only as footer item counts; the governor's item-choice law (P69/B112 owns it) and the destroy/owner-transfer rules (P71/B114 owns them); the trace's own generation mechanics (this rung compares against the pinned trace, it does not regenerate it); no box, /proc, gdb, game-binary load.
**B115 (s357-b46, slice P72) — SCREEN WALK FROM LIVE STATE: deterministic multi-screen render walk over ONE shared live sim state — base screen (B93) -> city report (B105) -> main map (B110) — with a screen-stack state machine (enter/back), per-screen frame digests and a PNG strip (`sim/screenscore.py`, `sim/screens.py`, `scripts/b115_mutate.py`).**

*Definition.* One live sim World (the B44 AI loop over `m54b_clean.SAV`, one round, year 2150, 18 bases / 81 units) is built ONCE and shared by all three screen models: `basescreencore.build_model(world, alpha, panes, index=0)` (B93), `reportscreencore.build_model(world, alpha, panes, owner=None)` (B105), `mapscreencore.build_model(world, alpha, panes)` (B110). A screen-stack state machine (`ScreenStack`) starts at `base` (depth 1), `enter()` pushes the next screen in the canonical order `base -> report -> map` (returns False at the top: stack unchanged), `back()` pops (returns False at the root: stack unchanged). Each screen's frame is `{screen, model_digest, png_sha16, png_len, model}`; the frame digest is the sha16 of the canonical JSON of the frame's digest-relevant fields; the PNG strip concatenates the three forward-walk frames left-to-right at 800x600 each (2400x600). The walk visits base (enter) report (enter) map (back) report (back) base (back at root = refused) and the revisited frames must equal the first-visit frames byte-for-byte (model digest AND PNG bytes).

*Accept (runnable).* `python3 -u -m sim.screens` prints `PASS B115: <n>/<n> gates  digest <hex16>` and writes `evidence/b115_screens.txt` + `evidence/b115_strip.png`; `python3 -u scripts/b115_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>` writes `evidence/b115_mutate.txt`. No box, /proc, gdb, game-binary load in the accept.

*Parity oracle.* B93 `evidence/b93_basescreen.txt` (model digest 4057d1dc377af633, PNG 876aab3935fa5453), B105 `evidence/b105_reportscreen.txt` (7833abaa032e0863, PNG 9d6048fdec54048f), B110 `evidence/b110_mapscreen.txt` (e9809e13361fa58f, PNG d8817ae009439c37); the shared live fixture pins script 3bd5acf76a8bbfe8, alpha bac04f33eb692085, sav 74d0f44ab9b9290b.

*Gates.* **G0** pins + shared fixture: the three core pins/panes/sav/alpha/icons/fixture sha16 match, all three cores resolve the same SAV/pane/rule paths and 800x600 screen; **G1** ONE shared live state: exactly one `live_state` build during the stack construction, all three models carry the same world identity/year/player (2150/3), base screen 18 bases/81 units, report owner bases (1 base, University Base size 3 Scout Patrol) and map bases=18/units=81 agree with the same world; a second world instance rebuilds equal models; **G2** walk order + enter/back stack rules: forward walk order `["base","report","map"]`, depth 1->2->3, enter at map returns False and leaves the stack unchanged, back pops to report then base, back at root returns False and leaves base; **G3** back returns the identical frame: revisited report and base frames equal the first-visit frames on model digest, frame digest and PNG bytes (and the root back leaves the base frame identical); **G4** frame digests + PNG strip: per-screen model/frame digests and PNG sha16 equal pins, forward-walk digest equals pin, strip is 2400x600, strip columns equal each frame's pixels, strip bytes deterministic x2 and pinned, text lines pinned; **G5** determinism x2 + schema: a fresh stack build (second live_state) equals the first on every frame digest and PNG bytes, sha256(blob)[:16] == digest, schema `smac-screenwalk/1` shape strict, no id()/wall-clock.

*Mutants (Tier B, every gate names its MU).* `scripts/b115_mutate.py`: MU1 G0 pin tamper (`PINS`); MU2 G1 live_state called per screen (two builds); MU3 G2/G4/G5 canonical order swapped (map before report); MU4 G3 back re-renders with a depth-salted frame digest; MU5 G4 strip shifted/corrupted; MU6 G4 text line dropped; MU7 G5 artifact schema dropped; MU8 NO-OP.

*DECLARED UNMODELED:* screen-transition animations/timing and input-event semantics beyond the enter/back stack; actual game UI scroll/dialog state; B93/B105/B110 declared unmodeled rows carry over (NUTRIENTS stat `-`, measurement-derived chrome, tile art); the walk is a deterministic model render, not a Wine capture; no box, /proc, gdb, game-binary load.

**B111 (s357-b42, slice P58) — FOUNDING TIMING LAW: the complete forced-seed 30-turn founding/destroy calendar computed from the captured production state (`sim/foundtimecore.py`, `sim/foundtime.py`, `scripts/b111_mutate.py`).**

*Definition.* P58-ANS (`evidence/p58_prod.txt` pin sha16 9e0f1a60694070c7) captured the forced-clock (0x12345678) 30-turn run of `m54b_clean`: 574 base snapshots over 30 boundaries (years 2151..2180), 216 QUEUE head_before->item events (21 Colony Pod item-0 choices, 14 switches), the 5 AIPOD->PODCALL->FOUNDCALL(0x563d8b)->FOUNDRES founder calls (rounds 62,66,69,75,79; years 2162,2166,2169,2175,2179; results 18,18,19,20,21; tiles (20,48),(48,26),(43,25),(27,25),(46,30)) and the destroy at round 65 (base (16,4) owner 5 gone at boundary 2166). B111 makes the **timing law** executable from the production state: `timing_law(rows, years)` reads ONLY the boundary base snapshots and derives the complete calendar — boundary year Y is the state after live turn Y-2151 (round Y-2101, year Y-1); a tile present at Y and absent at Y-1 is a founder at that live turn with result = its snapshot index; a tile absent at Y and present at Y-1 is a destroy; a same-tile owner change is a transfer. n_bases per live turn t is len(snapshot 2151+t). The decoded founder-call bytes (`shard_014.c` FUN_0056cdf0 -> FUN_0055f650(param_1), plan byte 8, 25-ring chooser tables, FUN_004cca50(param_1,0) after the plan-8 test, zero RNG) anchor the chain; the captured QUEUE chains (216 events, 21 item-0, 14 switches, 61 intra-year links all consistent) are the production calendar. The trace target `evidence/trace_b82a.jsonl`/`trace_b82b.jsonl` (30 rows, equal n_bases series) is normalised to live year/round labels: trace delta rows [12,14,16,19,25,28]; rows 14 and 28 record state_after.year == the event year (2165, 2179) so one turn early, and the live mapping moves the destroy to live 15 and the last founder to live 29, yielding the complete live founding set [12,16,19,25,29] + destroy [15] with 0 missing/extra across all 30 turns (not a prefix).

*Accept (runnable).* `python3 -u -m sim.foundtime` prints `PASS B111: 7/7 gates  digest 123bf955e3225459` and writes `evidence/b111_foundtime.txt`; `python3 -u scripts/b111_mutate.py` -> `RUN PASS 8 mutants, NO-OP MU8` (`evidence/b111_mutate.txt:10`). Zero box, /proc, gdb or game-binary load; pure text reads of committed evidence.

*Parity oracle.* `evidence/p58_prod.txt` (sha16 9e0f1a60694070c7) founder table + per-turn calendar + ITEM0/transition/drop summaries; `evidence/p58_gdb_a.log` (fcbec079caa07052) / `p58_gdb_b.log` (be82c7d23cdbb472) BASESNAP/QUEUE/AIPOD/PODCALL/FOUNDCALL/FOUNDRES; `evidence/p58_hook.gdb` (d4c33a22c540d2ce); `evidence/trace_b82a.jsonl` (e4bf6767cc3168ec) / `trace_b82b.jsonl` (f31ddcfcd3f649be); `ghidra_out/shard_012.c`/`shard_013.c`/`shard_014.c`/`shard_015.c` sha16 pins; B90 `sim/podscan.py` ring tables; B107 `sim/prodvisitcore.py` visit chain.

*Gates.* **G0** pins + capture shape: 10 sha16 pins match; 574 snapshots over 30 boundaries 2151..2180; QUEUE 216; AIPOD 149 PODCALL 128 FOUNDCALL 5 FOUNDRES 5; p58_prod calendar 30 years, 5 founder rows, transitions {2163:1,2166:-1,2167:1,2170:1,2176:1,2180:1}, destroy drop (2166,16,4,5); **G1** decoded law bytes: 42 shards scanned, exactly 2 `FUN_0055f650(` call sites excluding the definition — `shard_013.c:2170` (FUN_0050d140) and `shard_014.c:13716` (FUN_0056cdf0), FUN_0056cdf0 body calls FUN_0055f650(param_1), FUN_0055f650 body has plan-load, plan==8, 25-ring loop/tables, FUN_004cca50(param_1,0) after the plan-8 test, own-tile self-argmax predicate, zero RNG refs; **G2** QUEUE chains: 216 events in 155 (year,tile) chains, 61 intra-year links all consistent, 212 run events == p58_prod calendar queue_events sum, 21 item0 choices, 14 switches, capture item0 list == p58_prod ITEM0 summary; **G3** timing law: founders live 12,16,19,25,29 (rounds 62,66,69,75,79; years 2162,2166,2169,2175,2179; owners 6,1,1,5,1; tiles (20,48),(48,26),(43,25),(27,25),(46,30); results 18,18,19,20,21), destroy live 15 (round 65, tile (16,4) owner 5), 4 transfers; n_bases series [18x12,19,19,19,18,19,19,19,20x6,21,21,21,21,22] equals 18 + adds - drops at EVERY one of the 30 live turns; founder rows == AIPOD->PODCALL->FOUNDCALL->FOUNDRES chain; **G4** trace target: trace A/B 30 rows 2151..2180 equal, raw deltas [12,14,16,19,25,28], early rows 14->15 (state_after.year 2165) and 28->29 (2179), live founders [12,16,19,25,29] + destroy [15] == law sets, 0 missing/extra; **G5** anti-copy: `timing_law` source has no trace/FOUND*/founder/gdb/p58_prod tokens, a hand-built 4-boundary synthetic rows dict (no evidence read) yields exactly the expected add/drop events and series [1,2,1,2], removing base (20,48) from snapshot 2163 moves that founder from live 12 to 13, and the predicted live set differs from the raw trace delta set; **G6** determinism x2 + `smac-foundtime/2` digest 123bf955e3225459, 1805 B pinned.

*Mutants (Tier A, every gate names its MU).* `scripts/b111_mutate.py` in-process: MU1 G0+G6 p58_prod pin zeroed; MU2 G1 law-bytes founder-call anchor reported false; MU3 G0+G2+G6 queue calendar drops one item0 choice; MU4 G3+G6 destroy round off-by-one in the law; MU5 G4+G5+G6 trace target uses raw delta turns (no live mapping); MU6 G5 predictor ignores snapshot state (cached prediction); MU7 G6 artifact digest salted; MU8 NO-OP control.

*DECLARED UNMODELED / OUT OF SCOPE.* The governor's per-base production choice and storage/visit outcome (`FUN_004f6030`, P69/B112) are not modelled (the QUEUE chains are read from the capture); the destroy and owner-transfer rules (P71/B114) are not modelled (the drop/transfer events are read from the base-presence diff); the in-round pod site-chooser eligibility gates of FUN_0055f650 (`0x94e5a8`/`0x94eca8` site tables, `DAT_008f0d34`, `FUN_005b2fa0` base-proximity guard) and unit movement/MP are not modelled — B111 models the event TIMING CALENDAR (which live turn gains or loses a base) from the boundary state, not the per-unit predicate that fires FOUNDCALL inside a round; the 50-turn window (P73/B116) is not gated (B111 covers the 30-turn forced-seed trace); no box, /proc, gdb, game-binary load.

**B114 (s357-b41, slice P71) — DESTROY + OWNER-TRANSFER LAW: the FUN_00507ef0 `Capture_Base` arm split (pop decrement -> FUN_004e4e10 destroy vs owner := capturer), the FUN_004e4e10 destroy core (shift-left compaction), and the cede alternative FUN_005437d0, replayed over the captured 574-snapshot P58 corpus (`sim/destroycore.py`, `sim/destroy.py`, `scripts/b114_mutate.py`).**

*Definition.* The P58 calendar (`evidence/p58_prod.txt` pin `9e0f1a60694070c7`) records one destroy (boundary 2166, base (16,4) owner 5 gone, round 65) and four owner transfers (2156 (15,11) 1->2, 2164 (20,10) 1->2, 2167 (12,6) 5->2, 2174 (4,4) 5->2) over the 574 BASESNAP rows (`evidence/p58_gdb_a.log` pin `fcbec079caa07052`). B114 decodes from the function bytes: (1) **FUN_00507ef0** (`shard_012.c:34389`, debug string `Capture_Base`): `local_8` = old owner (`:34445`), `local_2c` = recapture flag `prev == new_owner` (`:34447`); the single guard at `:34692-34697` is `param_3==0 && !recapture && !(flags(base+0x30) & 0x40000) && FUN_0059a3e0(base)==0 && (pop>1 || (human_mask 0x985b10 & base_mask rec+0xa) != 0 || net 0x920434 != 0) && (--pop == 0)` -> `FUN_004e4e10(base)` (`:34698`); otherwise (`:34702-34718`; the destroy arm does not reach this store) `:34704` `owner := new_owner`, `:34712` rec+0x18=0, `:34713-34718` `prev == new_owner ? g7 := 0 : (prev := old_owner, g7 := 0x32)`. (2) **FUN_004e4e10** (`shard_012.c:14334`) destroy core: owner sentinel 0xff (`:14396`), notification `FUN_0059c150(2,...)` (`:14384`), and for `param_1 < count-1` the memmove `FUN_0064bf70(&rec[k], &rec[k+1], (count-k-1)*0x130)` (`:14453-14455`; length = `DAT_00985af4*0x130 + (param_1*0x13+0x13)*-0x10`), then `count := count-1` (`:14461`). This is a **shift-left of every record after k**, NOT the B10/basefound "last record moves into the freed slot" claim -> RETRACTION (the 2166 snapshot + the 2168 QUEUE indices confirm the shift: old slot 17 (23,53) becomes 16 and old slot 18 (20,48) becomes 17). (3) the **cede path** FUN_005437d0 (`shard_013.c:30298`): `owner := param_2` (`:30410`), `prev := bVar2`/`g7 := 0x32` (`:30438,30445`), `FUN_0059c150(1,...)` (`:30428`), **no pop change**; called from FUN_00530bd0 `CEDE_BASE` (`:20839`) and the diplo base swap. (4) destroy-caller census over all 42 shards: 15 `FUN_004e4e10(` call sites in 13 functions (incl. the pop-1 destroy arms FUN_004ee410 `STARVE` `:19989-19994`, the visit arm FUN_004ef6d0 `:20989-20995`, the worm arm FUN_00585720 `:2598-2612`, plus disband/obliterate/elimination/submerge/ring/UI arms). (5) the executable model (`capture_law`, `capture_record`, `starve_law`, `destroy_array`) applied to the corpus: the 4 transfers are the FUN_00507ef0 capture arm (pop>1 -> pop-1 matched 3/4; the 4th carries one extra same-round pop loss declared UNMODELED), the 2166 destroy cannot be the capture arm (pop==1 and the human-seen literal is FALSE: m54b_clean tile mask byte +4 at (16,4) = 0x20, human mask 0x08, 6 human units idle at (28,42)) -> attributed to the pop-1 starvation arm; all 30 boundary record arrays (574 rows) are reproduced (append-at-end foundings, in-place captures, shift-left destroy).

*Accept (runnable).* `python3 -u -m sim.destroy` prints `PASS B114: <n>/<n> gates  digest <hex16>` and writes `evidence/b114_destroy.txt`; `python3 -u scripts/b114_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>` writes `evidence/b114_mutate.txt`. No box, /proc, gdb or game-binary load; local save read is m54b_clean.SAV via sim.save.

*Parity oracle.* `evidence/p58_prod.txt` (sha16 `9e0f1a60694070c7`; SNAPSHOT TRANSITIONS line), `evidence/p58_gdb_a.log` (sha16 `fcbec079caa07052`; 574 BASESNAP rows), `evidence/trace_p58a.jsonl` (`53d98f53832f6b44`; player_mask 65288 = 0xFF08, player 3), `ghidra_out/shard_012.c` (`d24d8a7353bbfb21`), `shard_013.c` (`96c24279b0fe7a31`), `shard_015.c` (`fcfcc641560d1d64`), `programs/saves/m54b_clean.SAV` (m54b_clean start state, tile +4 seen byte, human units).

*Gates.* **G0** pins + anchors: 6 sha16 pins, every decoded anchor line equals its cited line (FUN_00507ef0 34393-34718, FUN_004e4e10 14336-14461, FUN_005437d0 30298-30445, callers 2181/2723/8597/20839, arms 19989-19994/20989-20995/2598-2612, FUN_0059a3e0 12529-12542) and each anchor line sits inside the named function; **G1** capture-arm decode: the guard tokens at `:34692-34697` contain the full term set (param_3, local_2c, 0x40000, FUN_0059a3e0, pop>1, 0x985b10&rec+0xa, 0x920434, the `+ -1` pop decrement, ==0) and the model's truth table over pop 1..3 x recapture x flags x protected x human_seen x net (incl g18: 0 on capture, None on destroy) equals the expected table (destroy only at pop==1 && !recapture && !flag && !protected && (human_seen||net); pop>1 -> capture pop-1; blocked -> capture no loss); **G2** destroy core: the length formula re-derives `(count-k-1)*0x130` over a (count,k) grid, `destroy_array` == expected shift-left on synthetic arrays, and the move-last variant differs there; sentinel 0xff + count-1 anchored; **G3** destroy census: exactly 15 `FUN_004e4e10(` call lines in 13 functions, exact list, and every expected census line is re-read from its shard (live call inside the named function); the four pop-1-capable arms tagged (capture `FUN_00507ef0`, starve `FUN_004ee410`, visit-starve `FUN_004ef6d0`, worm `FUN_00585720`); **G4** corpus parse: 574 BASESNAP rows / 30 boundaries 2151..2180, `i` == position, 5 appends (2163/2167/2170/2176/2180, exact owner/tile), 4 transfers (exact tuples + pop deltas -1/0/-1/-2), 1 destroy (2166, 16, 4, 5) with shift-left at index 16 (move-last false), cross-checked against the `SNAPSHOT TRANSITIONS:` line of p58_prod.txt and against the 2168 QUEUE indices; the cede no-pop claim is byte-gated (FUN_005437d0 body span `:30298-30468` has 0 refs to the pop array `DAT_0095da16`; `cede_record` keeps pop, sets owner/prev/g7=0x32); **G5** law reproduces the events from base state: per transfer the capture arm returns `capture` with pop == observed (3 exact, (2174,(4,4)) residual -1 declared), the destroy arm is INELIGIBLE for (16,4) (pop 1, human_seen False from the save tile masks/human mask, net 0) and the starve arm returns `destroy`, the 2166 record array equals the model's shift-left array and differs from move-last; the human-seen inputs are read from the save tile record +4 (0x20/0x03/0x26/0x20/0x20) and the trace's mask 0xFF08, and all 6 human units sit at (28,42) (distances printed); **G6** full corpus replay: starting from boundary 2151 (18 rows) the model reproduces the record array of all 30 boundaries (574 rows: tiles+owners+lengths; pop equal at the 4 capture bases and the destroy pre-state; the 552 non-event rows' pop deltas are accumulated and bounded: hist {0:516,+1:24,-1:12}, bound {-1,0,+1} holds) -> `smac-destroy/1` digest `fd8ae4a37bb8affe` (4591 B) pinned, reserialize round-trip == blob.

*Mutants (Tier A, every gate names its MU).* `scripts/b114_mutate.py` (in-process): MU1 G0 pin zeroed; MU2 G1+G6 human-seen literal dropped from the guard tokens; MU3 G1+G6 capture_law destroys at pop 2; MU4 G2+G5+G6 destroy_array move-last instead of shift-left; MU5 G3+G6 census adds a bogus call site; MU6 G4+G6 destroy detection disabled; MU7 G4 shift-left flag forced false; MU8 G5+G6 human-seen forced True at (16,4); MU9 G5+G6 starve arm returns capture; MU10 G6 replay drops the 2166 destroy; MU11 G6 digest salted; MU13 G1+G6 guard pop-- token dropped; MU14 G4 cede pop-array ref faked; MU15 G3 census-line re-read false; MU16 NO-OP. Measured: `RUN PASS 14 mutants, NO-OP MU16` (`evidence/b114_mutate.txt:16`).

*DECLARED UNMODELED:* the food box (`base+0x3c`) and worm-attack inputs that gate the pop-1 destroy arms (both call the same FUN_004e4e10; the corpus logs neither); which of the 15 FUN_004e4e10 callers fits each non-capture event beyond the eligibility elimination; the residual same-round pop loss at (2174,(4,4)) (-2 observed vs -1 law), assumed a growth-visit pop shrink; base mask rec+0xa inferred from m54b_clean tile +4 | 1<<owner at founding (no per-round mask log); param_3 at the two combat call sites (decompiled no-arg); the cede path's other callers besides FUN_00530bd0; no box, /proc, gdb, game-binary load.

**B116 (s357-b43, slice P73) — FORCED-SEED 50-TURN PRODUCTION/FOUNDER CAPTURE: extend the P58-ANS capture to the 50-turn forced-seed window on the box (clock 0x12345678, m54b_clean, boundaries 0..50, recorded TWICE, equal blobs), pin the raw captures + canonical 50-row trace as the B111-generalization oracle (`sim/cal50.py`, `scripts/b116_mutate.py`; s357 lane b43 authors this rung).**

*Definition.* P58-ANS captured the forced-seed 30-turn production/founder window (31 `BOUNDARY`, 574 `BASESNAP`, 216 `QUEUE`, 5 founders, 1 destroy) with the committed hook `evidence/p58_hook.gdb` (15 breakpoints, 5 forced-clock sites). B116 extends the SAME hook (unchanged, sha16 `d4c33a22c540d2ce`) to the **50-turn** window: two independent fresh sessions on n100 (Wine+gdb, `m54b_clean`, `run_p58.sh 50a 50` / `50b 50` = launch+early gdb attach, `m54a_load.py` LOAD m54b_clean, `smac_play.py --turns 50 --timeout 300 --no-escape 4000 --tag p5850a|p5850b --no-orders --no-verify --verbose`) write raw gdb logs `evidence/p58_50t_a.log` / `evidence/p58_50t_b.log` and traces `evidence/trace_p58_50t_a.jsonl` / `evidence/trace_p58_50t_b.jsonl` (50 rows, years 2151..2200, boundaries 0..50). The derived model output is a SEPARATE file `evidence/b116_cal50.txt` (output vs capture never mixed). The canonical blob (`smac-cal50/1`) reuses the P58 canonical schema: per-run event counts, per-year boundary snapshot counts, count transitions, destroys, owner transfers, the full QUEUE chain summary (item0 choices/switches/item counts), founder rows, and the 30t-to-50t live-turn mapping. That mapping pins the five P58 founders at LIVE turns 12,16,19,25,29 and the r65 destroy at LIVE turn 15 (live turn = round - 50 for founders; destroy boundary year 2166 = live turn 15) inside the 50-turn window, with its own printed derived mapping digest (sha16 of the canonical mapping rows). This is the B111-generalization oracle: the 30t capture is the first 30 turns of the same deterministic forced-seed trajectory, so every 30t founder/destroy must reappear at the same LIVE turn, and the later turns are new ground.

*Accept (runnable).* `python3 -u -m sim.cal50` prints `PASS B116: <n>/<n> gates  digest <hex16>` and writes `evidence/b116_cal50.txt`; `python3 -u scripts/b116_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>` (`evidence/b116_mutate.txt`), one named killer per gate. Pure reads of committed capture/log/trace files; no box, /proc, gdb or game-binary load in the accept.

*Parity oracle.* `evidence/p58_hook.gdb` (sha16 `d4c33a22c540d2ce`); raw captures `evidence/p58_50t_a.log` / `evidence/p58_50t_b.log` (forced clock 0x12345678 at CRT/LCG seed, 15 bps, 5 forced sites, event streams equal); canonical 50-row traces `evidence/trace_p58_50t_a.jsonl` / `evidence/trace_p58_50t_b.jsonl`; P58-ANS oracle `evidence/p58_prod.txt` (pin sha16 `9e0f1a60694070c7`) for the 30t founder/destroy live turns (12,16,19,25,29; destroy 15); `sim/ai.py` `POLICY_ITEMS` item names.

*Gates.* **G0** pins + capture shape: hook sha16, both raw capture sha16 pins, both trace sha16 pins, p58 oracle pin (6 sha16 pins), 15 breakpoints, 5 forced-clock sites, forced clock seed rows in the log (TIMEHOOK/CRT_SRAND/LCG_INIT/LCG_SEED/BOUNDARY t=0), event streams A==B, `BOUNDARY` 51 with yearstore years 2151..2200, event counts (BASESNAP/QUEUE/AIPOD/PODCALL/FOUNDCALL/FOUNDRES) pinned; **G1** run equality: both traces 50 rows years 2151..2200, 9 aggregate state keys only, canonical turn series A==B, distinct run seeds/pids, trace delta turns pinned; **G2** founders: founder table pinned, every FOUNDCALL is `0x00563d8b` nameptr 0 with a same-round AIPOD(plan 8)+PODCALL(`0x0056cf17`), every filtered AIPOD index < every filtered PODCALL index (max(ai)<min(pi)) < FOUNDCALL < FOUNDRES, result == the new row index in the next boundary snapshot with matching owner/tile, round==year-2100; **G3** production calendar: 51 boundary snapshots, counts/transitions/destroys/owner transfers pinned, all QUEUE rows join boundary snapshots (y2150 against 2151), first-event head reconciliation + breaks, intra-year chains, item0 Colony Pod choices/switches, item counts; **G4** 30t->50t live-turn mapping: the five P58 founders + r65 destroy recomputed from the 50t capture appear at live turns [12,16,19,25,29] and destroy 15 with the same owner/tile/result as `evidence/p58_prod.txt`, mapping rows + text printed with its own derived sha16 digest (over canonical mapping rows), 30t boundary counts at 2165/2166/2179/2180 match; **G5** determinism/digest: two independent canonical `smac-cal50/1` blob builds equal, sha16 digest + byte length pinned.

*Mutants (Tier A, every gate names its MU).* `scripts/b116_mutate.py` (in-process patches, 32 mutants): MU1-MU9 pins/clock/counts (G0, MU7/MU8 also G3), MU10 trace deltas (G1), MU11/MU12 founder table/count (G2, MU12 also G0), MU13-MU20+MU24+MU26+MU29-MU32 snapshot counts/transitions/drops/transfers/heads/chains/joins/item0/item2/destroy (G3, MU24 also G4), MU21-MU24 live mapping turns/mapping digest/snap counts (G4), MU25 blob digest (G5), MU28 canonical row id kills A==B (G1), MU27 NO-OP control.

*DECLARED UNMODELED:* the 50-turn trajectory is a new deterministic original sample (rows 31-50 are new ground; it is not the B88 50t trace — B88 hooks only the clock, this run also hooks production/founder calls); no `sim` play score against it; the hook logs only what its 15 breakpoints touch (production QUEUE/head fields, base snapshots up to 32 bases, colony-pod AIPOD/PODCALL/FOUNDCALL/FOUNDRES, CRT/LCG seeds); harness timing fields remain trace harness artifacts; no governor law (B112 owns `FUN_004f6030`), no destroy law (B114), no box in the accept.

**B118 (s358-b42, slice P74) — HONEST-SCORE RE-MEASURE WITH THE B111 TIMING LAW: run the sim from the golden turn-0 with foundings/destroys driven by the B111 timing law over the P58 captured production state (evidence/p58_prod.txt pin 9e0f1a60694070c7 via the B113 calendar model) instead of the m289 fixture schedule; score vs the forced-seed 30t and 50t traces (`sim/playlawcore.py`, `sim/playlaw.py`, `scripts/b118_mutate.py`).**

*Definition.* The B94 law-mode loop (`sim.playaicore.LawExpansion`) founds from the live B90 pod predicate and scores 3/30 and 3/50 because it founds at rounds 3,3,4,5,5,6. B118 replaces that expansion with `PlayLawExpansion(schedule)`: a drop-in `sim.ai.simulate(..., expansion=...)` object that applies the complete B111 timing calendar derived SOLELY from the P58 captured production state — the 5 founders at live turns 12,16,19,25,29 (owner/tile/result from the founder rows: (12,6,(20,48),18), (16,1,(48,26),18), (19,1,(43,25),19), (25,5,(27,25),20), (29,1,(46,30),21)), the r65 destroy at live turn 15 (owner 5, tile (16,4)), and the 4 owner transfers at live turns 5,13,16,23 — with the identical `--new` golden turn-0 start image and `--sav` m54b_clean start and the B66 human slot. The schedule is derived two independent ways and the gate asserts they are identical: (1) the primary path parses `evidence/p58_prod.txt` (pin sha16 `9e0f1a60694070c7`) through the B113 calendar model (`sim.calendarcore.parse_prod` + `events` + the footer owner-transfer tuples), and (2) the gate's independent second implementation (`playlawcore.schedule_from_snaps`) parses the raw 574-row `BASESNAP` corpus in `evidence/p58_gdb_a.log` (pin sha16 `fcbec079caa07052`) with its own regex and diffs consecutive boundary years (tile add = founder, tile drop = destroy, same-tile owner change = transfer, live turn = boundary year - 2151). Anti-copy: a trace-delta schedule (the raw change turns of trace_b82a: founders [12,16,19,25,28], destroy [14]) is rejected; perturbation probes move a planted founder in a synthetic prod text and a synthetic snapshot text and must move the derived schedule; neither derivation source names trace/forced/n_bases tokens. `PlayLawExpansion` records every applied event (kind, round, faction, tile, source) and the per-round `len(w.bases)` series; an independent observer (`hooks.round_start` + `on_round`) snapshots the live `w.bases` roster before and after every round and its diff must equal the applied events and the derived schedule. The honest score is measured with the B45 comparator (fields year, n_bases, bases_ours, units_ours) against the forced-seed 30t (`trace_b82a/b`) and 50t (`trace_b88a/b`) traces in both modes, with the first divergence ALSO re-computed row-by-row directly from the observables (not `sim.play.score`) and the delta vs B94 (3/30, 3/50) computed, printed and pinned.

*Accept (runnable).* `python3 -u -m sim.playlaw` prints `PASS B118: <n>/<n> gates  digest <hex16>` and writes `evidence/b118_playlaw.txt`; `python3 -u scripts/b118_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>` (`evidence/b118_mutate.txt`), named killers per gate; the G5 digest is over the canonical `smac-playlaw/1` result table, not the evidence file. Pure text reads + sim loop only; no box, /proc, gdb, game-binary load.

*Parity oracle.* `evidence/p58_prod.txt` sha16 `9e0f1a60694070c7` (P58-ANS PASS 6/6 digest 5eca84b5e553b6ee; B113 calendar PASS digest 88f4713ae2b865af); `evidence/p58_gdb_a.log` sha16 `fcbec079caa07052` (574 BASESNAP rows, 30 boundaries 2151..2180); `evidence/trace_b82a.jsonl` `e4bf6767cc3168ec` / `trace_b82b.jsonl` `f31ddcfcd3f649be`; forced-50 `trace_b88a.jsonl` `53605b446190f342` / `trace_b88b.jsonl` `812c486a6280db34`; m289 golden `trace_m289_20261110_071759.jsonl` `0af0c4bdce180038`; `programs/saves/m54b_clean.SAV` `74d0f44ab9b9290b`; B111 `sim/foundtimecore.py` timing law PASS 7/7 digest `123bf955e3225459`; B94 `sim/playai` scores 3/30 and 3/50 (digest `08b19713d110adbf`).

*Gates.* **G0** pins + inputs + golden turn-0 start: 9 sha16 pins match; forced30 30 rows years 2151..2180 nb0 18, forced50 50 rows years 2151..2200 nb0 18, A/B rows equal; both modes start year 2150 / 18 bases / player 3, `--new` start image sha == sav pin, both modes' independently observed start base-roster digest == pin `860fb632e50c1386`; **G1** schedule derived SOLELY from the captured production state: primary B113-calendar schedule == independent snapshot-diff schedule == pinned schedule literal, schedule digest `0089f51b505692a3`; 574 unique BASESNAP rows over 30 boundaries; 4 transfers keep the same base index before/after; anti-copy trace-delta schedule differs on founder and destroy turns; perturbed prod text and synthetic 574-format snapshot probes move the derived schedule; real corpus slices 2162->2163, 2165->2166, 2155->2156 yield exactly the planted founder, destroy and transfer rows; derivation sources carry none of the forbidden tokens (incl. foundtime); **G2** PlayLaw loop: n_bases series == 18 + cumulative derived law events in both modes, applied events == independent roster-diff events observed from live `w.bases` before/after each round (`hooks.round_start`/`on_round`) == derived schedule events (founders 12,16,19,25,29; destroy 15; transfers 5,13,16,23 with from-owner), series pinned, series first n_bases divergence vs forced30 at turn 15 (sim 19 vs golden 18), 30t obs == first 30 of 50t; **G3** m289 30/30 both modes via `sim.play` intact (SCORE_NEW/SCORE_SAV literals (30,30), digests new `60350ca38ad13e3d` / sav `dc80dd91bdec42ad`, no primary score assignment in the B118 modules — parity-literal mutant MU6 + actual-score mutant MU12); **G4** honest score vs forced30/50 + first divergence + delta vs B94: both modes 9/30 and 9/50 (pinned literals), first divergence re-computed independently row-by-row from sim observables vs pinned trace rows (not `sim.play.score`) == comparator result == pinned turn 10 (1-based; trace turn 9) units_ours sim 6 vs golden 7, delta vs B94's 3/30 and 3/50 is +6/+6; score-change MU7 and FIRST_DIV-literal MU13 mutants redden; **G5** determinism x2 + `smac-playlaw/1` canonical result-table digest `cf5dea41c46b64a5` 2427 B pinned (schedule + start-roster sha + runs + scores + regression).

*Mutants (Tier A, every gate names its MU).* `scripts/b118_mutate.py` in-process: MU1 G0 pin zeroed; MU2 G1 anti-copy (i) schedule_from_prod fed the trace's n_bases deltas (raw turns); MU3 G1 anti-copy (ii) both derivations bypass the snapshots and return the law's own output list (perturb probes catch it); MU4 G1 independent snapshot re-derivation off-by-one; MU5 G2 expansion ignores the law schedule (no founds); MU6 G3 regression parity literals (29,30); MU7 G4 score shifted +1; MU8 G5 digest salted with id(); MU9 G2 expansion skips destroy; MU10 G2 expansion skips transfers; MU11 G1 snapshot diff misclassifies a transfer as destroy+found; MU12 G3 regression actual score 29 (literals stay 30); MU13 G4 FIRST_DIV literal turn 10->11; MU14 NO-OP control.

*DECLARED UNMODELED:* the production visit/governor choice and unit pod predicate are not modelled in this rung (the schedule is the captured timing law, not a re-derivation of which pod fires FOUNDCALL); base pop/growth/queue contents are not simulated for the added/destroyed bases beyond `World.new_base` / removal; owner transfers change the live base dict owner only (no save-record write); no RNG; human slot = B66 model (its turn-10 units_ours 6 vs forced trace 7 is the honest first divergence); the 50-turn window beyond turn 50 and the B88 50t traces' own generation are out of scope; no box, /proc, gdb, game-binary load.
**B119 (s358-b44, slice P75) — GOVERNOR-INPUT STRUCTURE MAP: decode the layout/accessors (stride, offset, type) of the five inputs FUN_004f6030's score reads that the P58 capture lacks — per-base buildings (0x95da9c), faction tech/attitude words (0x94e7a8), faction strategy (0x927a68), faction-record field (0x94d828), player state DAT_008f0d60 — from the shard bytes, and emit a validator/parser spec for the extended capture (`sim/govstatecore.py`, `sim/govstate.py`, `scripts/b119_mutate.py`; s358 lane b44 authors this rung).**

*Definition.* B112 proved the production governor FUN_004f6030 (:24338-29064) cannot be evaluated from the P58 capture (owner/pop/x/y/head/min only). B119 maps the STRUCTURE of the missing inputs from the same shard bytes (`ghidra_out/shard_012.c` sha16 d24d8a7353bbfb21): (1) the per-base record array at 0x95da10, stride 0x130 bytes — derived three ways: short stride 0x98 x2 (:24543/:24544), byte stride 0x130 (:24545), int stride 0x4c x4 (:14650) — fields x +0x00 int16, y +0x02 int16, owner +0x04 uint8, pop +0x06 int8 (:24953), flags +0x30 int32 bit 0x100000 (:24950), min +0x40 int32 (:24971), head +0x50 int32 (:24946), buildings +0x8c uint8 bitmap (21 refs `(&DAT_0095da9c)[<byteoff> + <base>*0x130] & <byte mask>` :24690..:27785) with resolver FUN_00507410 (:34022, size 39): byte index = fac>>3 (:34027), bit mask = 1<<(fac&7) (:34028), and cnt +0x94 int32 (DAT_0095daa4, 3 refs :24960-:24972); (2) faction tech/attitude words 0x94e7a8: uint16 per (faction, tech), stride 0x105e bytes per faction = 0x82f words, word read `(&DAT_0094e7a8)[tech + faction*0x105e]` (:26637) and high-byte view `*(byte *)((int)&DAT_0094e7a8 + (tech+faction*0x105e)*2 + 1)` (:25721) with masks 0x04/0x20/0x40, word masks 0x20/0x401/0x4000/0x4200 (:26925/:26505/:27085/:27081), 21 refs :25721..:28728; (3) faction strategy 0x927a68: int32 at 0x927a68 + faction*0x59c, 2 refs (:27770/:28661); (4) faction-record field 0x94d828: int32 at 0x94d828 + faction*0x20bc — iVar7 = `(int)pbVar19 * 0x20bc` at :24550 and not reassigned before :28784 — 9 refs, 1 pointer-size view (:26523); (5) player state DAT_008f0d60: singleton struct, 25 scalar field offsets 0x01..0x8c read by 168 body refs (156 typed + 11 base-int + 1 short view) on 160 lines, the high-count ones uint32 flag words +0x18 (26 refs) and +0x1c (18), byte +0x03 (25 refs), int32 +0x62 (12), +0x66 (8), +0x20/+0x24/+0x28 (6 each), +0x68/+0x58/+0x8a/+0x8c/+0x3e/+0x40 (4 each), +0x72 (3), +0x60/+0x4a (2), +0x22/+0x3c/+0x78/+0x1a/+0x02/+0x09/+0x33 (1 each), base int +0x00 (11 `*DAT_008f0d60` refs) and word view +0x06 (:28469), table digest 5e6156a6aac32550. From this map B119 emits the extended-capture spec `smac-govstate-capture/1`: one line per governor visit `GV y= r= b= o= x= y2= p= h= m= bld=<16 hex = 8 B at base+0x8c> cnt=<int32 at 0x95daa4> tech=<8380 hex = 0x105e B faction row at 0x94e7a8> strat=<int32 at 0x927a68> energy=<int32 at 0x94d828> ps=<288 hex = 0x90 B block at 0x8f0d60>`, every width derived from a layout row, with a parser/validator that round-trips a synthetic record, rejects any field whose width/type disagrees with the layout naming the field, and reports the current P58 capture keys as missing all 6 extended fields (mapping to 6 of B112's 16 missing globals: 0x95da9c, 0x95daa4, 0x94e7a8, 0x927a68, 0x94d828, 0x8f0d60).

*Accept (runnable).* `python3 -u -m sim.govstate` prints `PASS B119: <n>/<n> gates  digest <hex16>` and writes `evidence/b119_govstate.txt` (gate rows, layout table, pins, validator results, digest); `python3 -u scripts/b119_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>` writes `evidence/b119_mutate.txt`. Zero box, /proc, gdb or game-binary load (pure text reads of committed shard + evidence).

*Parity oracle.* `ghidra_out/shard_012.c` sha16 d24d8a7353bbfb21 (FUN_004f6030 :24338 size 30475, FUN_00507410 :34022 size 39, index row `0x00507410,FUN_00507410,39,17,203,0,0,1,172,012`); `evidence/p58_prod.txt` sha16 9e0f1a60694070c7; `evidence/p58_gdb_a.log` sha16 fcbec079caa07052 (BASESNAP/QUEUE key sets = the current capture schema); `evidence/b112_govchoice.txt` (16 missing required inputs).

*Gates.* **G0** pins + function identity: three sha16 pins, FUN_004f6030 header/end markers, FUN_00507410 header + body lines, index rows both, 28 anchors; **G1** per-base record layout: origin 0x95da10, stride 0x130 derived three ways (short 0x98*2 == byte 0x130 == int 0x4c*4 == iVar9 :24875), 9 field rows (x/y/owner/pop/flags/min/head/bld/cnt) with offsets = addr - origin, types/widths parsed from casts (pop load :24954; cnt int32 cast at 3 refs :24960/:24965/:24972), the 6 captured field addrs == the BASESNAP/QUEUE key set; **G2** buildings bitmap: 21 refs all `(&DAT_0095da9c)[.. + <base>*0x130] & <byte mask>` (9 direct *0x130 + 12 iVar9 form, byte element), offset +0x8c, 8-byte extent to the cnt int at +0x94, all 21 mask vars' `byte <name> [4];` declarations parsed body-local, resolver arithmetic fac>>3 / 1<<(fac&7) checked on synthetic fac 0x21 -> byte 4 mask 2; **G3** tech table 0x94e7a8: 21 refs, stride 0x105e parsed from :26637, 0x105e == 2*0x82f (0x82f uint16 entries/faction), 13 high-byte views + 8 word views, masks anchored; **G4** faction tables: 0x927a68 int32 stride 0x59c (2 refs), 0x94d828 int32 stride 0x20bc via iVar7 = pbVar19*0x20bc :24550 (single assignment before the refs, 9 refs, 1 pointer view :26523); **G5** player state DAT_008f0d60: 25 scalar field offsets, 168 refs on 160 lines, table pinned by digest, named offset/type rows; **G6** extended-capture spec + validator: synthetic record round-trips, each of 6 required-field omissions and a bad-width/type record rejected naming the field, P58 capture keys -> 6 missing extended fields mapping to the 6 missing globals; **G7** layout table digest: two builds equal, sha256(blob)[:16] == pin a23b95e994b1434f (blob 5483 B), schema `smac-govstate/1`, row counts.

*Mutants (Tier A, every gate names its MU).* `scripts/b119_mutate.py` (in-process): MU1 G0+G7 shard sha16 pin zeroed; MU2 G1+G7 base stride 0x130 -> 0x128; MU3 G2+G7 buildings offset 0x8c -> 0x8e; MU4 G2 resolver mask 1<<(fac&7) -> forced 4; MU5 G3+G7 tech stride 0x105e -> 0x105c; MU6 G4+G7 faction stride 0x20bc -> 0x20b8; MU7 G5 player-state table pin zeroed; MU8 G6+G7 extended bld width 16 -> 14 hex; MU9 G6 missing-globals map drops ps (0x8f0d60); MU10 G7 digest salted; MU12 G2+G7 mask-array byte declaration dropped; MU13 G3+G7 tech high-byte/word partition 13/8 -> 12/9; MU14 NO-OP. Measured: `RUN PASS 12 mutants, NO-OP MU14` (`evidence/b119_mutate.txt:14`).

*DECLARED UNMODELED:* runtime VALUES of these fields (no extended capture exists yet, so the governor's choice stays unevaluable and B112's BLOCKED stands); the remaining 10 of B112's 16 missing globals (0x94d650, 0x94d434, 0x94d448, 0x94eda8, 0x94e5a8, 0x984d4c, 0x984d44, 0x98adb2, 0x933282, 0x94de84) are listed by class only, not layout-mapped; whether the 8-byte buildings bitmap (+0x8c..+0x93) holds facility ids 0..63 only (an id >= 64 would index into +0x94 cnt); the write side of these fields; the per-role scoring switch arms (B112 unmodeled carries); no box, /proc, gdb, game-binary load.


**B120 — trace label-consistency audit (`sim.labels`)**

*Definition.* Slice P76. A trace row's `state_after` snapshot is labelled by `state_after.year`; under the **year-advance-at-start convention** the year advance is booked at the START of the turn, so row `t` descends from `state_before.year = 2150 + t` to `state_after.year = 2151 + t` = the **boundary year** `Y(t)` of live turn `t`, and the live-turn label derived from a row is `state_after.year - 2151`. The **live boundary year of a change** is the boundary year at which the forced-seed capture's boundary base-count series `L[Y]` (`sim.foundtimecore` snapshots over `evidence/p58_gdb_a.log` for the 30t window; `sim.cal50` snapshots over `evidence/p58_50t_a.log` for the 50t window) records the changed count. A delta row carries a change when `n_bases` differs between consecutive rows `t-1` and `t` (`state_after(t).n_bases != state_after(t-1).n_bases`, anchored at the header count 18); it is **flagged** when `L[state_after.year(t)] != state_after.n_bases(t)` — the trace timestamp label of the row carrying the delta disagrees with the live boundary state at that year. The **corrected live-turn label** of a flagged row is the first boundary year `Y >= state_after.year(t)` with `L[Y] == state_after.n_bases(t)`, live turn `Y - 2151`. For the two unforced pinned traces (`m289`, `b70_50t`) no forced-seed capture exists: the audit uses the trace's own per-row boundary series as `L` (flag test vacuous by construction) and reports chronology/continuity/delta-field **anomalies** in a separate pinned list. Audit runs over all EIGHT pinned traces: SIX are audited against a forced-capture boundary series (`b82a/b`, `p58a/b` vs the 30t series; `p58_50t_a/b` vs the 50t series); `m289` and `b70_50t` have no capture and are self-referential invariant smoke tests (flag test vacuous by construction, only chronology/continuity anomalies bite). The capture logs carry 31 / 51 `BOUNDARY` events = 1 header boundary at y2150 (the pre-advance header state, NOT part of `L`) + 30 / 50 boundary snapshots, so `L` is defined on the 30 / 50 boundary years 2151..2180 / 2151..2200 (checked in G2).

*Accept (runnable).* `python3 -u -m sim.labels` prints `PASS B120: <n>/<n> gates  digest <hex16>` and writes `evidence/b120_labels.txt` with the per-trace flagged-row lists pinned in the `smac-labels/1` blob (the digest is sha256 of the canonical JSON blob[:16], NOT a hash of the evidence text; the evidence text is a separate human-readable report whose body bytes/sha16 are printed on its final `DISK ok` line and which is re-read from disk by the `G5 disk readback` gate); `python3 -u scripts/b120_mutate.py` -> `RUN PASS 10 mutants, NO-OP MU10`, one named killer per gate (MU9 exercises the write/readback path). Pure reads of committed traces/captures; no box, /proc, gdb or game-binary load.

*Parity oracle.* The 8 pinned traces + the forced captures `evidence/p58_gdb_a.log` (sha16 `fcbec079caa07052`) and `evidence/p58_50t_a.log` (sha16 `4d7ec26c3ff5aeaa`); the 30t boundary series is the B111/B113 series, the 50t series extends it.

*Gates.* **G0** pins: sha16 of all 8 traces + both capture logs, row counts, header year 2150/count 18. **G1** chronology/continuity: turns contiguous 0..N-1; EVERY row `state_before.year == 2150+i`, `state_after.year == 2151+i`, `year_before`/`year_after` agree (per-row year gate, independent of the anomaly list); `state_before(t) == state_after(t-1)` except the pinned continuity anomalies (`p58_50t_a` rows 30,32; `p58_50t_b` row 30); change rows recomputed two ways (state chain anchored at the first `state_before`, vs the rows' own `delta` dict) and both equal the audited delta rows. **G2** live boundary series: 30t `L` from `p58_gdb_a.log` == pinned 30-value series digest; 50t `L` from `p58_50t_a.log` == pinned 50-value series digest; first 30 of 50t == 30t series; capture `BOUNDARY` event counts 31/51 == 1 header + 30/50 boundary snapshots. **G3** flag criterion + pinned lists: per-trace flagged lists equal pins for all 8 (`b82a/b`/`p58a/b` `[14,28]`; `p58_50t_a/b` `[14,28,36,38,40]`; `m289`/`b70_50t` `[]`), corrected live-turn labels for every flagged row equal pins (30t 14->15/2166, 28->29/2180; 50t 36->37/2188, 38->41/2192, 40->41/2192). **G4** derivation: applying corrected labels to the 30t delta rows yields live delta turns `[12,15,16,19,25,29]` == B111 law live set `[12,15,16,19,25,29]`; a synthetic 3-row trace perturbed to carry the next year's count is flagged and corrected by the same function (anti-copy: flags read only `turn`, `n_bases`, years and `L`). **G5** determinism x2 + artifact: two independent `smac-labels/1` blob builds equal, sha16 digest + byte length pinned. **G5 disk readback** (write mode): the evidence file is written and re-read byte-equal; its final `DISK ok` line reports the body (text above the DISK line) bytes/sha16.

*Mutants (Tier A).* `scripts/b120_mutate.py` (in-process, 10 mutants): MU1 G0 trace pin, MU2 G1+G5 year corrupted on already-anomalous p58_50t_a row 30, MU3 G1 anomaly pin, MU4 G2 series, MU5 G3 flagged list (b82a), MU6 G3 corrected label, MU7 G4 derivation pin, MU8 G5 digest, MU9 G5 disk readback (write truncated), MU10 NO-OP.

*DECLARED UNMODELED:* `m289`/`b70_50t` have no forced-seed capture so their label test is self-referential (6 capture-oracled traces + 2 invariant smoke tests); only the `n_bases` field is audited (other observables out of scope); the capture rows beyond the boundary count series enter only via `L`; no re-derivation of the traces, no box.
**B122 (s358-b46, slice P78) — SCRIPTED INPUT WALK OVER THE RENDERED SCREENS: drive the B115 screen stack with B74-style uiinput click events resolved by hit-testing the live rendered screen geometry, scripted click path base screen -> (Back click) -> city report -> (Back click) -> map, asserting the stack and the frame digest at each step, plus the PNG strip (`sim/uiwalk2core.py`, `sim/uiwalk2.py`, `scripts/b122_mutate.py`).**

*Definition.* B115 (`sim/screenscore.py`) renders one shared live World (2150, 18 bases / 81 units, own_player 3) into three 800x600 screens in canonical order `base -> report -> map` and steps a `ScreenStack` across them lazily. B122 puts a B74-style input dispatch layer between a raw click coordinate and that stack: for the CURRENT screen it builds a region table from the rendered live model's own geometry — B93 base model (`menu` 5, `tabs` 3, `stats` 3, `facilities_panel.rows` 2, `pane.text_r` 2, `pane.btn_r` 3, `pane.ok_r`, `pane.cancel_r`), B105 report model (same chrome + `panel.rows` 5, 1 listbox row), B110 map model (`hud` top bar, `map_pane_rect`, `hud` bottom bar) — with B74 naming `<screen>/<kind>:<ident>` (`base/menu:EXPLORE`, `base/row:0`, `report/cancel`, `map/pane`, ...), a label, its rect, and a route-derived action code (`GOTO:<target>` for a routed control, else `NONE`). The B122 route table has ONE routed control per dialog screen: the pane's `cancel` region (label `Back`) on `base` routes to `report` and on `report` routes to `map`; `map` has no routed control. A click resolves by hit-testing the current screen's region table in the full 800x600 domain: outside the screen -> REJECT `OFF_PANE`; inside the screen but in no region -> REJECT `GAP`; >1 region -> `AMBIGUOUS`; exactly one -> status OK with region/label/action, and a `GOTO:<target>` whose target is the next screen in B115's canonical order advances the B115 `ScreenStack` (`enter()`; the stack list after each step is B115's own stack list `["base"] -> ["base","report"] -> ["base","report","map"]`), while `NONE` is a recorded no-op; REJECT / no-op leave the stack, current frame and history unchanged. The scripted click path is the slice path `base screen -> back -> city report -> back -> map`: start at `base` (depth 1), click the centre of `base/cancel` -> `report` (depth 2), click the centre of `report/cancel` -> `map` (depth 3); each step records screen, stack list, depth, region, action, frame digest, model digest, png sha16 and the full frame/PNG bytes. The PNG strip concatenates the three walked frames left-to-right at 800x600 each (2400x600).

*Accept (runnable).* `python3 -u -m sim.uiwalk2` prints `PASS B122: <n>/<n> gates  digest <hex16>` and writes `evidence/b122_uiwalk2.txt` (gate rows + walk STEP/CLICK transcript + digest + strip readback) + `evidence/b122_strip.png`; `python3 -u scripts/b122_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>` writes `evidence/b122_mutate.txt`. No box, /proc, gdb or game-binary load.

*Parity oracle.* B115 `evidence/b115_screens.txt` (frame digests base fa069aac01a92f57, report 54c9e8986fdc7556, map ae6fa2ce5f2f8f78; model digests 4057d1dc377af633 / 7833abaa032e0863 / e9809e13361fa58f; PNG sha16 876aab3935fa5453 / 9d6048fdec54048f / d8817ae009439c37; strip sha16 c01ebe0470e0bbc7 len 76047) and `evidence/b115_strip.png`; B93/B105/B110 model geometry; B74 `sim/uiinput.py` region naming/action-code/dispatch shape and its 1357-pane corpus pin; shared fixture pins script 3bd5acf76a8bbfe8, alpha bac04f33eb692085, sav 74d0f44ab9b9290b, fixture f9d1a85e04ee71bc, icons e1e7e213717bb350.

*Gates.* **G0** pins + shared fixture: B115 source pins, the three frame/model/PNG pins, strip pin/len, B74 corpus path length, all cores resolve the same SAV/PANES/RULES/FIXTURE and 800x600; **G1** region tables from rendered geometry: per-screen region counts pinned (`base` 20, `report` 22, `map` 3), unique names, every rect inside 800x600 and inside its model bounds, pairwise disjoint, region-table sha16 pinned, every region centre resolves to itself, 8-px lattice sweep finds zero points in >1 region; **G2** scripted click path drives the stack: the walk records steps 0..2 with screens `base/report/map`, stack lists `["base"]/["base","report"]/["base","report","map"]`, depths 1/2/3, the two clicks resolve to `base/cancel` -> `GOTO:report` and `report/cancel` -> `GOTO:map`, click coords are the centres of the model `cancel_r` rects, ScreenStack history is `[enter, enter]`, final current `map`, dispatch log matches; **G3** frame digest per step: each step's frame digest, model digest and PNG sha16 equal the B115 pins and the frame/PNG bytes equal B115's frame dict and stack PNG; after the walk `back()` returns the report frame identical to step 1 (digest + PNG bytes), `back()` again returns the base frame identical to step 0, `back()` at root is refused and leaves base identical; **G4** rejections + non-navigation: off-screen clicks (negative x, x=800) REJECT `OFF_PANE`, gap points inside the pane (between the pane rows on base and report) REJECT `GAP`, a click on a non-routed region (`base/menu:EXPLORE`, `base/ok`, `report/row:0`) resolves OK with action `NONE` and leaves stack/frames/history unchanged, the `base/cancel` coordinates on the `report` screen do NOT resolve to base/cancel and do not navigate, status unchanged on every reject; **G5** PNG strip: built from the three walked frames, 2400x600, sha16 == B115 strip pin, len == 76047, each column's pixels equal that step's PNG bytes, deterministic x2, written file readback equal; **G6** determinism x2 + artifact/schema: a fresh stack + walk over a second live_state build yields identical records/stack/frames/strip/blob and digest, sha256(blob)[:16] == digest == pin, `smac-uiwalk2/1` shape strict, text transcript lines pinned, no id()/wall-clock.

*Mutants (Tier B, every gate names its MU).* `scripts/b122_mutate.py`: MU1 G0 pin tamper; MU2 G1 extra overlapping/bogus region in the base table; MU3 G1+G2+G3+G4+G5+G6 route target swapped (`base` cancel -> `map`); MU4 G3 `back()` re-renders a depth-salted frame; MU5 G4 off-pane/gap rejection weakened; MU6 G4+? `NONE`-action click advances the stack; MU7 G5 strip image shifted one pixel; MU8 G6 artifact schema dropped; MU9 NO-OP control.

*DECLARED UNMODELED:* click dispatch is a pure coordinate->region/action mapping over the rendered model geometry (no event queue, hover, double-click, keyboard, dragging, timing or feedback); B115's ScreenStack order is taken as-is (the Back control advances to the next canonical screen layer; the stack list is B115's own); the B93/B105/B110 declared unmodeled rows carry over (NUTRIENTS `-`, OCR-measured chrome, tile art, scrolling/camera); no transition animation, no persistence, no sound, no UI wiring into `sim.play`; no box, /proc, gdb, game-binary load.
**B121 (s358-b41, slice P77) — PACT EXECUTION: the B109 30-row diplomacy table + the B57 AI choice driven turn-by-turn over a synthetic 3-faction world, with per-turn effects (contact/war/peace/pact/lease/expel) written onto faction state as a structured action stream (`sim/pactscore.py`, `sim/pacts.py`, `scripts/b121_mutate.py`).**

*Definition.* B109 (`sim.diplo2`, pass 8/8 `5243883b33d00232`, `evidence/b109_diplo2.txt`) built the 30-row (6 states x 5 actions) transition table from the byte writer `FUN_00551a20` (`sim.relations` / `sim.diplo2core`), and B57 (`sim.aidiplo`, run digest `e309f628c0c0e92a`) declared the AI diplomatic choice schedule (`SCHEDULE = [contact, truce, treaty, pact, vendetta, expel, contact, None]` over `rnd % 8`, a rotating partner over the actor's allowed list, one turn-0 lease arm per matched pair (event cell_post 50 before the first tick), one B37 tick per turn). B121 executes those two laws together over ONE synthetic 3-faction world (factions 0,1,2; no human in the world; each faction starts with no relations): per turn, every actor issues its B57 choices (`lease` at turn 0 when the actor has a match partner; then one scheduled action from the 30-row table, the B40 `expel` host on the declared fixture, or nothing), each action is applied through the B109 state machine (`Diplomacy2.apply` / `arm_lease` / `expel`), then one B37 lease tick runs. Three-actor adaptation declared: B57's disjoint pairing covers (0,1) leaving actor 2 unmatched (no turn-0 lease), while actor 2's allowed list is [0,1] and its action partners rotate exactly by B57's formula; for actors 0,1 the B57 choice is bit-for-bit `sim.diplo2core.ai_rows`. Every action event records pre/post words both directions, pre/post states from `state_of`, B and cell values, and the classified EFFECT TAGS on faction state: `declares_war` (AT_WAR newly set; post word must be `0x80000118`), `ends_war` (AT_WAR cleared: peace action after war), `ladder_cleared` (war clears PACT/TREATY/TRUCE bits), `commlink_added`, `pact_added`/`treaty_added`/`truce_added`, `pact_implies_treaty` (every PACT word carries bit 0x2), `slot_zeroed` (the writer's 0x94d5dc slot dwords zeroed when a war write lands on a pair holding a ladder bit; the synthetic world seeds the slot dwords to 1 so the branch is observable, declared fixture), and `expel` (B40 law). Per-turn records also carry a per-faction state snapshot (words, derived state per pair, war/truce/treaty/pact/commlink partner sets, lease cells). A second executable law is decoded from `FUN_004cca50` (`ghidra_out/shard_012.c:595-605`): a base founded next to a rival base declares VENDETTA (`FUN_00551a20(...,0x10)`) when the founder has contact (`DAT_0094e488`), the rival exists and differs, the pair word has neither PACT nor AT_WAR (`(word & 0x11) == 0`), one of the two is human (`DAT_00985b10` bit), and no treaty (`(word & 2) == 0`); with a treaty it takes the `FUN_005076d0` query branch instead. The human-gated writer globals (war flag, redraw/refresh counters, war-visible clear) are exercised in a small 2-faction human-in-world check.

*Accept (runnable).* `python3 -u -m sim.pacts` prints `PASS B121: <n>/<n> gates  digest <hex16>` and writes `evidence/b121_pacts.txt` (the structured per-turn action stream + pins); `python3 -u scripts/b121_mutate.py` -> `RUN PASS <n> mutants, NO-OP MU<n>` writes `evidence/b121_mutate.txt`. Zero box, /proc, gdb or game-binary load; pure text reads of committed evidence + shard, deterministic x2.

*Parity oracle.* `evidence/b109_diplo2.txt` sha16 `81773826ace4b5e4` (PASS B109 8/8 digest `5243883b33d00232`; window digest `b20f5818dee2d861`, 30-row table digest `dfa17ce451cf8b29`); `evidence/b57_aidiplo.txt` (PASS B57 8/8 digest `53c80686f54baf50`, run digest `e309f628c0c0e92a`, B44 base `4c5edb1a92011258`); `ghidra_out/shard_012.c` sha16 `d24d8a7353bbfb21` (`FUN_004cca50` line 562, guard lines 595-605); `evidence/b40_expelhost.txt` recorded S1 vector; the derived action-stream digest and per-turn snapshot digest pinned in `evidence/b121_pacts.txt`.

*Gates.* **G0** pins + law bytes: B109/B57 evidence sha16 pins and PASS digests, shard_012 sha16 pin, the B109 byte window re-extract (161 insns, 8 stores, digest pin, ops pinned), table digest pin, anchored lines 595-605 of shard_012 re-read with the required tokens (`FUN_004e3b50`, `DAT_0094e488`, `0x11`, `DAT_00985b10`, `& 2`, `FUN_00551a20(uVar5,uVar3,0x10)`, `FUN_005076d0`), 6 states / 5 actions / representative words, LEASE_MASK 0x40 / 50 ticks; **G1** the 30-row table re-executed: `build_table` rows 30, digest pinned, byte/model disagreements 0, effects matrix per row (`effect_tags` over a slot-seeded pair) equals the expected tag matrix (pinned digest), explicit laws per action (war rows declare war + clear ladder + zero slot when ladder held; peace rows never end in WAR; contact rows add only 0x8; pact rows carry PACT|TREATY); **G2** B57 AI choice over the 3-actor world: the schedule and expected per-actor counts parsed from `evidence/b57_aidiplo.txt` equal `AD.SCHEDULE` and the world arithmetic; 50 turns, trace == formula for every turn/actor, first 17 trace rows == an independent literal, 134 events (45/45/44 per actor; contact 39, truce 21, treaty 18, pact 18, vendetta 18, expel 18, lease 2), `plan_for` == `ai_rows` for all matched actors and `ai_rows` raises KeyError for the unmatched actor 2 at turn 0 (the declared adaptation); **G3** per-event effects on the world over the FULL 134-event stream (114 scheduled actions replayed through the dump-extracted byte program on the actual pre words, 2 leases equal pre|0x40 with event cell_post 50, 18 expels equal the B40 write vector B|2 / A|0x100000 / C unchanged), low 0x1f bits symmetric both ways, no PACT+AT_WAR, every AT_WAR word carries WAR_SET, every PACT word carries TREATY, EVERY event's complete effect-tag list equals a gate-local independent expectation and the slot rule is biconditional (vendetta + pre-ladder + slot>0 <=> slot_post 0; the 0x94d5dc store itself is B36's decoded writer law, not re-decoded here), 18 vendetta events all end `0x80000118` (12 new declarations, 12 pre-ladder clear the ladder, 2 first-war slot zeroings), `ends_war` (12) only on peace-after-war rows, contact adds only 0x8, clean expel pair equals the B40 recorded S1 vector; **G4** faction-state snapshots + structured stream: measured snapshot count (50 turns x 3 factions = 150), per-turn words/states (re-derived per snapshot)/partner sets, the final snapshot independently re-derived from the raw A/C matrices, invariants hold at EVERY snapshot, all 6 states occur, digest of the canonical stream pinned, x2 equal; **G5** lease lifecycle on the world: 2 directed leases (0<->1) whose turn-0 arm events record cell[f][p] 0 -> 50 (before the first tick), snapshot cells 49..0 with every tick diff -1, expire at turn 49, 0x40 present while cell >0, cleared at expiry, only the lease-pair cells nonzero (98/450 pair-snapshots, none after turn 49), arms 2 / expired 2; **G6** founding-contact vendetta law: the guard is PARSED from the shard lines 595-605 (ladder/war mask 0x11, treaty bit 0x2, vendetta mask 0x10, DAT_0094e488, DAT_00985b10, FUN_004e3b50, FUN_005076d0), the law's truth table over (word x human mask x rival x contact-flag) equals expectations and boundary words built from the parsed constants behave (NONE/contact/human -> vendetta -> post 0x80000118; treaty -> query; pact / at-war / no-human / no-rival -> skipped), and the 2-faction human-global writer check (war_flag/cc/refresh/war_visible) equals expected counts; **G7** determinism x2 + schema + regress: two fresh world builds equal rows and digest, schema `smac-pacts/1`, B57 live re-measure run digest and B44 base digest equal the values PARSED from `evidence/b57_aidiplo.txt` and the pins, and the B109 table digest is unchanged.

*Mutants (Tier A, every gate names its MU).* `scripts/b121_mutate.py` (in-process patches, 20 mutants + PASS contract, `RUN PASS 20 mutants, NO-OP MU20` in `evidence/b121_mutate.txt:23`): MU1/MU2 G0 pins; MU3 G1 table row post; MU4 G1+G3+G4 declares_war tag dropped; MU5 G1+G3+G4 ladder_cleared tag dropped; MU6 G2+G4 schedule contact->treaty; MU7 G2+G4+G5 lease moved to turn 1; MU8 G3+G4 slot seed dropped; MU9 G4 partner-set leak; MU10 G4+G5 snapshot words masked; MU11 G3+G4+G5+G7 lease cell 49; MU12 G3+G4+G5 lease mask 0x20; MU13-MU16 G6 guard terms (PACT bit, treaty, human mask, self); MU17 G0 anchor expectation; MU18 G7 regress pin; MU19 G1+G3+G4 bogus effect tag; MU20 NO-OP; MU21 PASS-line/digest contract broken (non-hex digest) -> PASS gate.

*DECLARED UNMODELED:* the live AI attitude/choice beyond B57's declared policy fixture; the slot dword content at 0x94d5dc (seeded to 1 to observe the war-zero branch); the synthetic world has no bases/units/pop/energy, so the effects are the relation-word, lease-cell, B-word and writer-global state transitions only; the B39/B40 word-B semantics beyond the recorded vectors; the `FUN_005076d0` query branch is named, not executed; the action nouns behind M382's accord readers; no box, /proc, gdb, game-binary load.

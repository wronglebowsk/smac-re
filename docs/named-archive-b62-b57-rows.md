# NAMED.md `## B57` - ROTATED VERBATIM (byte-exact) by scripts/b62_named_rotate.py (s348 lane b46, B62 headroom rotation)

~~~B57
## B57 (s347-p0, P16, 8/8, 12 mutants NO-OP MU10) — AI diplomacy in the B44 50-turn loop: B51 pair model A/B/cell over B36-B40 laws (`sim/aidiplo.py`, `sim/ai.py` diplo_hook/diplo_end), declared policy fixture (6 base-holding AI factions, stable 50-tick leases (1,2),(4,5),(6,7), 8-turn ladder, B40 expel fixture, one B37 tick/turn). `python3 -u -m sim.aidiplo` -> **`PASS B57: 8/8 gates`** `digest 53c80686f54baf50` (`evidence/b57_aidiplo.txt:41`); 12/12 (`evidence/b57_mutate.txt:13`).
| claim | evidence | conf |
|---|---|---|
| G0 pins A/B/cell/lease/actions/schedule + save 2150/human 3/actors [1,2,4,5,6,7] + unhooked B44 digest 4c5edb1a92011258 | `evidence/b57_aidiplo.txt:8` | V MU1 |
| G1 50-turn run 2150->2200, 270 diplo actions (45/actor), human 0, 50 ticks; hook fired 350 times in B3 order [4,5,6,7,0,1,2]; trace == schedule+partner formula | `evidence/b57_aidiplo.txt:22` | V MU2 MU3 MU5 MU6 MU11 MU12 |
| G2 every-snapshot + final law checks 0 violations; pinned max pact 12 / war 24 pairs, final war 12 / pact 0 | `evidence/b57_aidiplo.txt:25` | V MU2 MU3 MU7 MU11 |
| G3 no self-pair writes: diagonals A/B/C 0 at 320 snapshots (trace+ticks), self_targets 0, 36 expels distinct | `evidence/b57_aidiplo.txt:28` | V MU2 |
| G4 B37 lease tick: 6 arms cell 50 -> 0 over 50 ticks, 0x40 held then cleared, 6 expiries t49; 3200 pair checks (50x64), nonlease max 0 | `evidence/b57_aidiplo.txt:31` | V MU4 MU5 |
| G5 B44 parity: observable blob + 50 snapshots identical with/without hook (4c5edb1a92011258), world_mutations 0 on 400 calls | `evidence/b57_aidiplo.txt:34` | V MU1 |
| G6 determinism + anchors twice, digest e309f628c0c0e92a | `evidence/b57_aidiplo.txt:37` | V MU2-MU8 MU11 MU12 |
| G7 rivals pinned exact: self-target diag 2148532504 / self_targets 300, tick-skip 0 ticks/expiries, silent 0 actions | `evidence/b57_aidiplo.txt:40` | V MU3 MU6 MU7 MU9 |
| POLICY DECLARED actors [1,2,4,5,6,7] from save, human 3 excluded, schedule literal; live AI attitude/caller UNMODELED | `evidence/b57_aidiplo.txt:4` | OPEN |
| ACCEPT digest 53c80686f54baf50; 12/12 NO-OP MU10 (`scripts/b57_mutate.py`) | `evidence/b57_mutate.txt:13` | V MU1-MU12 |
~~~B57
~~~M329
## M329 (s307, pick (viii), STATIC, zero box; ACCEPT `python3 -u scripts/m329_scratchtree.py` -> 13/13, digest `757e40a7ed04abda`, 2 runs byte-identical; harness `scripts/m329_mutate.py` 26/26, base reddened `[]`) - `FUN_0041a8f0` = `ui_governor_options_pane(widget, page)`. FULL-LENGTH TABLE VERBATIM at `docs/named-archive-m329-rows.md:5` (sha1 `ccee72a56f16b4b4`); this stub governs, one line per claim

| # | claim (one line) | conf |
|---|---|---|
| 1 | `FUN_0041a8f0` (1,403 B) is a thiscall member of the widget singleton `0x6a9480` (`mov edi,ecx`) | V |
| 2 | exactly 4 direct `e8` call sites / 4 owners (`0x41e3bd`, `0x49b306`, `0x4a9e0e`, +1) | V |
| 3 | naming basis: the only `push imm32>=0x400000` in frame = `0x6899ec`='GOVOPTIONS' @`0x41aba5` -> save writer `0x6267a5` | V |
| 4 | 3 chains in the frame fold to stride 304 = the own-faction base array `304*idx+0x95da10` | V |
| 5 | `ds:0x99aa38` = the pack staging dword: 20 stores, 19 legs, 19 distinct record masks | V |
| 6 | write-back: of the 19 legs, 11 resolve to a direct `or mask @addr` on the record | V |
| 7 | `0x94d600`-field census: exactly 8 refs, 3 writers (2 textual forms of one site) | V |
| 8 | `[rec+0x38]` bit `0x40` = the ARRIVAL test @`0x41ade4`, after the publish, arg==0 phase only | V |
| 9 | 6 rivals refuted on the printed numbers (free function / cursor-driven / unit array / dword overwrite / ...) | V |
| 10 | mutant sets MEASURED (`M329_MUT_MEASURE=1`): 25 scored + 1 NO-OP, every gate covered | V |
| 11 | OPEN: what the 19 record bits MEAN (4 published, 15 stay); who fills the scratch `+0x00..+0x18` in other frames | OPEN |
| 12 | REVIEW meta: this rotation family (`m329_named_rotate*.py`) already moved two settled blocks out of NAMED.md | meta |
| 13 | REVIEW box time: ZERO - everything is `scratch/m574/text.txt` + `ghidra_out/index.csv` | meta |

Every `V` row above is the archived row's verdict verbatim: its mutant (MU1-MU25) and its `evidence/m329_*.txt:line` cites stay in `docs/named-archive-m329-rows.md` (same row order), so no V row here is unattested.
~~~M329
~~~B11
## B11 (s230, BUILD, production-queue mechanics leg - R2's "build" slice) 13/13
- sim/queue.py: the M68-M72 queue law executable. INSERT = queue[pos]=item with pos = the
  queue widget's cursor row (shift min(9,max(pending+1,cursor))..cursor+1 up one, store at the
  ORIGINAL cursor, pending++ only when pending<9, enqueue tail parks cursor at rows+1, 0x4d00
  zeroes it). Duplicate id refused. Negative slot = the TYPE's (195->-3, 196->-6 verbatim;
  mapping rule OPEN). Head sentinel 0xffffffd9 = -39 (NOT -38). POP = ONE item, for k in
  range(pending): slots[k]=slots[k+1], pending-=1 -> queue[pending] keeps its STALE id
  (measured [2,193,192,0]->[193,192,192,0]). Affordability = the visitor's OWN edi at 0x4efa5e
  (head 193 wants 27, price_of says 18).
- PASS: python3 -m sim.selftest --b11 programs/saves/m54b_clean.SAV -> 13/13
  (evidence/b11_queue_mechanics.txt; sha256 29753b325093c6e1). Replays the game's OWN
  m69_cursor.jsonl (poked cursor 4, INSERT 0 -> [4,0], p4->5, stale 193->5, cursor 6),
  m70_cursor_events.jsonl (rowclick 3->1; insert193@1 p1 cur2; insert192@2 p2 cur3; 0x4d00->0),
  m71pop_seq/m71pop3_seq, m72gate4 (18 vs 27 BAILS x2) + m72gate5 (27 PAYS) - byte-for-byte.
- RIVALS fail the same fit: shift-left-by-K -> [193,192,0..]; price_of 18 pays (game bails).
- WRITE: queue_bytes() composes pending@0x4c + slots@0x50..0x77 into a 304-B base record;
  savewriter lift patches exactly those dwords, tail byte-exact, decode_save re-reads
  pending 1 head 988, section walk rc 0. B8/B9/B10 regressions green.
- FRONTIER (declared): the M282 G5 found-event SCHEDULING (which turns found/write) is NOT
  modeled - B11 replays recorded queue states only. OPEN: cursor-vs-pending store order on the
  write side; negative-id table stride (-v)*48 vs *16 (M70).

~~~B11
~~~M282
## M282 (s225, 7/7 static) - AI bases are founded by the SAME function as the player's; FUN_004e47d0 is the only live base-array creator
- BASE ARRAY = DAT_0095da10, record stride 0x130 (304 B, = the .SAV 304-B stride), count
  DAT_00985af4, cap 0x200 (512 slots). FOUNDER = FUN_004e47d0(faction,x,y): guard
  `count < 0x200`, `count = count + 1` @0x4e484a, writes new record at
  &DAT_0095da10 + old*0x130 (x short +0, y +2, faction bytes +4/+5), faction base counter
  DAT_0094e488[faction*0x82f] += 1 (0x82f*4 = 0x20bc = faction-record stride, M280).
- CALLERS (exactly 3): FUN_004cca50 (LIVE: player 'b' hotkey case 0x62 -> FUN_004d1280;
  action dispatcher FUN_0052bce0 case 0x4408; AI hub FUN_0055f650), FUN_0059ce10 (new-game
  placement, sole caller FUN_005a0fa0), FUN_0059ec90 (faction-create, via FUN_005a0aa0
  called by AI mover FUN_00585720 / step exec FUN_00502cd0 / energy FUN_005208f0).
- COUNT WRITERS = 12 sites / 11 funcs: +1 idiom ONLY in the founder (0x4e484a) and the
  load-time scenario-table rebuild FUN_0059b830 (0x59b842/0x59b8c3); -1 ONLY 0x4e515d
  (FUN_004e4e10 destroy+compact, moves LAST record into freed slot = m46e reorder); all
  other sites store 0 (0x52283f prelude `xor eax,eax` verified from exe bytes).
- B9 FRONTIER EXPLAINED: sim has no founder and no case-0x4408 leg -> n_bases stays const
  at the save's 18 while the real game grows to 26. Models replay TURN-COMPLETE presses
  only; a colony-pod founding leg does not exist in B3.
- ACCEPTANCE: `python3 scripts/m282_base_founder.py` -> SUMMARY M282: 7/7 gates PASS
  (evidence/m282_base_founder.txt).
~~~M282

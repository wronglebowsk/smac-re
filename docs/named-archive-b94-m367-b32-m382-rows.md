# NAMED.md `## M367` - ROTATED VERBATIM (byte-exact) by scripts/b94_named_rotate.py (s354 lane b42, B94 merge headroom rotation)

~~~M367
## M367 (s335-c3, 27/27) — the 13 relations labels ARE labels.txt lines: element = off/4, line = 10+element. ACCEPT `python3 -u scripts/m367_label_index.py` -> **`PASS M367: 27/27`** `a48d5dd630542166` (`evidence/m367_label_index.txt:104`, digest `:105`); harness 30/30 (`evidence/m367_mutate.txt:36`). `:N` = line of that evidence.
| `0x997b20` = heap LINE-POINTER array; one body (0x614681) runs count(0x997b24) -> `shl 2` -> alloc -> store, and 0x997b24 takes the 0x5ea484 return (atoi of the line read) | `:3-14` | V MU1,2,3,25,26 |
| element i = labels.txt line 10+i (count 1089 == the 1089 following lines; elem 0 = `Mission Year`; 3 lines past it unread) | `:16-23` | V MU4,5,6 |
| builder FUN_004db480: 13 add_item rows = 13 of 18 clamp sites, ids = the sync's 13 in order; 0x61482f VALIDATES (arg read by mov/cmp only, 1 compare) | `:24-60` | V MU7,9,10,12,13,14 |
| anchor: 0x4120c4 tests bit 0x1; the je FALLTHROUGH loads 0xa14 `Pact`, its target 0xa10 `Treaty` | `:62-71` | V MU15,16,17 |
| TEXT (13/13 pinned triples): 0x1 Pact, 0x2 Treaty, 0x4 Truce, 0x8 Commlink, 0x10 Vendetta, 0x20 I-want-revenge, 0x400 I-shall-betray, 0x1000 I-have-infiltrator, 0x2000 I-want-to-talk, 0x40000 I-am-atrocity-victim, 0x2000000 I-have-surrendered; high dw 0x80000008 Fight-to-the-death, 0x80002000 Fix-current-status-as-permanent; title `Diplomacy for` | `:73-87` | V MU11,17,19,23,27,28,29 |
| RIVALS refuted: inline strings, no-shift map, ordinals, high=low alias, one page | `:90-101` | V MU20,21,22,23,24 |
| QUALIFIED M364: bit 0x8's label = `Commlink`; AT WAR came off the vendetta case keys (contact-gate reading INF) | `:75` | OPEN |
| ANCHORED by M368: 0x2 = Treaty and 0x4 = Truce also have BEHAVIOURAL keys (0x4 posts `ENEMYTRUCE`, 0x2 posts `ENEMYTREATY`) — see `## M368` | - | V |
~~~M367
~~~B32
## B32 (s327 BUILD; ACCEPT `python3 -u -m sim.unitoracle` -> **`PASS B32: 10/10`** `e6875c63c8c2f911` x2 (`evidence/b32_unitoracle.txt:53-54`); harness **13/13** `155781675e5086a1` (`evidence/b32_mutate.txt:16`)) — the UNIT leg on the recorded trace: 4/4 unit heads stamp the mapper bit, 0/2 facility-range do, the post-pop head 0/6. NAMED cap: B30 rotated VERBATIM to `docs/named-archive-b32-rows.md:5`, sha1 `7a11114cc0b2ee78ef113acdb95260b5228cffa0`, `--verify` 7/7 (`evidence/b32_named_rotate.txt:9`). `:N` = a line of the ACCEPT evidence.

| claim | evidence | conf |
|---|---|---|
| heads `[321,-2,-8,2,-3,-6]` = 4 UNIT / 1 FAC / 1 BIG; local decode == M349's 30-row `UNIVERSE` row-for-row | `:43` | V MU11 |
| before-sample head PER LEG: 4/4 unit heads gain exactly the mapper bit (`-2`->2, `-8`->8, `-3`->3, `-6`->6); 0/2 facility; B31's bulk rule 0/6 | `:25`, `:51` | V MU3,MU7 |
| the AFTER-sample head scores 0/6 -> the stamp reads the head BEFORE the pop (M344's order) | `:28`, `:45` | V MU5 |
| before OR mask == the recorded after window at 4/4 unit boundaries; only the mapper byte moves | `:35-39`, `:47` | V MU6,MU13 |
| facility side: 321 -> byte 40 (off the 8-byte map, 1 refusal); facility 2 at Virgin Soil predicts `04 00 00 08 00` vs recorded `10 00 00 00 00` | `:34`, `:37`, `:48` | V MU10 |
| 2 losses, both on the 2 non-unit rows; each unit row's gain set is exactly its bit | `:49` | V MU9 |
~~~B32
~~~M382
## M382 (s341-c2, 35/35) — the 0xc00 cluster = **15** readers (every mask meets 0xc00); 0x5468c7 is NOT one; 0x5552ff is the only 0x400-only reader. ACCEPT `scripts/m382_treaty_readers.py` -> **`PASS M382: 35/35`** `90cb89f84ce7feeb` (`evidence/m382_treaty_readers.txt:131`), 24 mutants (`evidence/m382_mutate.txt:29`). `:N` = evidence line.
| claim | ev | conf/mutant |
|---|---|---|
| POPULATION 15 = 5 inline pair-tests (0x4ec9c3 0x523a7c 0x563165 0x56a8a2 0x5859ae) + 8 register + 2 that ask 0x800 alone (0x558cbd/0x56c153, 0x810) | `:9` `:22` | V MU1 MU4 MU6 MU10 MU17 |
| paired inline masks: 0xc30 / 0x40c30 / 0xc30 / 0xc10 / 0xc11 — all five ⊇ {0x400,0x800}; extras {0x30,0x40030,0x10,0x11} per-caller | `:51` | V MU2 MU3 MU5 |
| RETRACTION: 0x5468c7 asks bits **2|16** (`test al,0x4`, `test eax,0x10000` -> at-war flag); the cluster reader in FUN_00546800 is 0x546cde (`ah,0x8`) | `:35` | V MU8 |
| register readers: 144 loads scanned (bounded 8-insn, stops on a write to the base) -> 8 (0x503727 0x546cde 0x5552ff 0x5567bb 0x558b9d 0x559d04 0x560b77 0x56b652) | `:22` | V MU7 MU9 MU11 MU13 |
| 0x5552ff = lone 0x400-only -> gates M378's proposal roll; 0x560b77 = lone 0xc00-only | `:22` `:46` | V MU7 MU9 MU22 |
| the ask: `(pair & mask) != 0` = an accord standing -> veto hostile action (0x4ec9c3 -> 0x4ed94e; 0x5859ae -> 0x587078) or cooperative selector (0x563165, 0x56a8a2, 0x523a7c) | `:75` | V MU16 MU23 MU11 / INF for the action nouns |
| hosts: the 15 span 8 functions (5 for the named 6); AI hub FUN_0055f650 holds 5 of 15; 2095-fold proved at all 5 inline sites (seed mov + register used as the index) | `:107` `:100` | V MU12 MU14 MU15 MU19 |
| 9 dynamic-mask sites CLOSED by M385: no site can ask 0x800 or the 0xc00 pair; 0x400 IS asked at 0x4dacf7/0x4dad22 (so 0x5552ff is not alone) | `:9` | V M385 |
| OPEN: register-through-copy / stack-copy readers and uses beyond the 8-insn window (M385 walked only the 9 sites) | `:9` | OPEN |
~~~M382

# NAMED.md `## B55` / `## M314` / `## M343` / `## B26` - ROTATED VERBATIM (byte-exact) by scripts/b106_named_rotate.py (s356 lane b44, B106 merge headroom rotation)

~~~B55
## B55 (s347-b46, P14, Tier B 7/7, 12 mutants NO-OP MU13) — UI pane-flow: headless event dispatch over `script_parsed.json` panes/geometry (`sim/uiflow.py`). `python3 -u -m sim.uiflow` -> **`PASS B55: 7/7 gates`** `digest 9693c58b6cc92f6a` (`evidence/b55_uiflow.txt:51`), on-disk PNG 1280x768 sha256 `ca0fe8ba0d7f34ed0e27149b8694dcb2be09209dc378cf7aac3fe32d11dbe531` (`evidence/b55_uiflow.txt:49`); `python3 -u scripts/b55_mutate.py` 12/12 NO-OP MU13 (`evidence/b55_mutate.txt:14`).
| claim | evidence | conf |
|---|---|---|
| G0 corpus 1,357 panes; 19 reachable routed; every target exists | `evidence/b55_uiflow.txt:8` | V MU1 |
| G1 hit-test on all 19 panes: row/lb/button centers, header/outside NO-OP, ROW_H=20, disjoint | `evidence/b55_uiflow.txt:10`, `:11-12` | V MU2 MU3 |
| G2 exe/alpha parity: 6 literals ascending + `FUN_005b2970();` call; model edges; alpha WORLDSIZE/DIFF/FACTIONS | `evidence/b55_uiflow.txt:13-16` | V MU4 MU5 MU8 |
| G3 coverage + rivals refused + 114-widget coord sweep lands declared targets; listbox select used | `evidence/b55_uiflow.txt:36`, `:39` | V MU1 MU6 MU7 |
| G4 coordinate walk TOPMENU>MAPMENU>6 worldgen>DIFFICULTY>USERULES>FACTION>PLANETFALL>NEWBASE>INGAME_HUD | `evidence/b55_uiflow.txt:41-42` | V MU5 MU8 |
| G5 branches/cancels/QUICK START bypass/NO-OP | `evidence/b55_uiflow.txt:43-48` | V MU3 MU5 MU6 MU7 MU8 MU9 MU10 |
| G6 on-disk PNG bytes hashed == pinned sha256, deterministic vs 2 renders | `evidence/b55_uiflow.txt:49` | V MU11 MU12 |
| OPEN: widget coords, chrome OK/Cancel, worldgen order after WORLDSIZE, cancel targets, GENDER/NAME not on exe chain | `evidence/b55_uiflow.txt:51` | OPEN |

~~~B55
~~~M314
## M314 (s282, STATIC, 27/27) — FUN_004c5d60 = the token-keyed tour/dialog dispatcher (pick (i'') CLOSED).

FULL BLOCK VERBATIM at `docs/named-archive-m350-rows.md:7` (sha1 `decdd34b21f8dadbb475a7648efdca8bcf00f4d6`); these stubs govern nothing the archive does not carry — one line per claim, labels cut mechanically, evidence and confidence copied:

| claim (first clause) | evidence | conf |
|---|---|---|
| DISPATCHER… | `evidence/m314_tour_family.txt:1,2` + `evidence/m314_mutate.txt:2,3,4` | V |
| WRAPPERS 0x4c2e90/f00/f70/fe0 (112 B each)… | `evidence/m314_tour_family.txt:3,4` + `evidence/m314_mutate.txt:5,6` | V (census) / INFERRED (clamp role) |
| RESULT HANDLERS 0x4c5c40/ca0/cf0… | `evidence/m314_tour_family.txt:5,6,7,8,9` + `evidence/m314_mutate.txt:7,8,9,10,11,12,13` | V (bytes) / INFERRED (pane roles) |
| REGISTRATION… | `evidence/m314_tour_family.txt:10,11` + `evidence/m314_mutate.txt:14,15,16,17,25,26` | V |
| TOUR DRIVERS 0x4c3050/0x4c32f0/0x4c3540/0x4c3760… | `evidence/m314_tour_family.txt` (A2 family window) | INFERRED (semantics) |
| PUMP CORRECTION… | `evidence/m314_tour_family.txt:12,13,14,15,16,17` + `evidence/m314_mutate.txt:18,19,20,21,22,23,24,27,28` | V |

ACCEPT `scripts/m314_tour_family.py` 18/18 `cf54a7ca907344c6` x2; `scripts/m314_mutate.py` 27/27 (merged #299).
~~~M314
~~~M343
## M343 (s323-chain2, STATIC 9/9, review #365 hardened) — the M339 OPEN `[obj+0xa40]` writer: THREE dialog-family methods publish the SELECTED item there; the runner only reads it

ROTATED VERBATIM to `docs/named-archive-m343-a40-rows.md` (sha1 `a7f9573ef60c5314`); this stub governs: one line per claim; acceptance `scripts/m343_a40_writer.py` -> **`PASS M343: 9/9`** `bcdace84a0352b4a` x2; harness 12/12 `[]`.

| claim (one line each; full rows in the archive) | evidence | conf |
|---|---|---|
| census: 97 refs name 0xa40 = 25 indexed (12 fns) + 72 field, all dword (47 stores / 25 reads); 0 `lea ..+0xa40`, 0 `,0xa40` immediate | `evidence/m343_a40_writer.txt:5-22` | V MU1 |
| writers: FUN_005f5759 x4, FUN_005f58fa x3, FUN_005f5a11 x2 (ds:0x9977f0); runner FUN_005f1394 = 1 read, 0 stores; ctor FUN_00405ef0 0 refs | `:66-77`,`:24-26` | V MU4,MU5,MU2 |
| receiver fingerprint = {[+0x21d0] container, [+0x2350] state}: exactly 4 fns; the '>=3 of {21d0,2350,30a8,3100}' rival admits 2 more | `:28-64` | V MU3,MU9 |
| identity chain 0x5f13b2 -> 0x5f3f45 `[ebp-0x394]+0xa40`; 5a11 reloads ds:0x9977f0 and both stores reach it (10 links, adjacency asserted) | `:79-88` | V MU7,MU10 |
| value law: each writer publishes {0, `[this+0x2228]->[+8]->+0xec`, `FUN_005fdcf7(+0x21d0)`}; the -1 @0x5f581c needs arg==-2 and `[+0x30a8]&0x40` | `:89-99` | V MU6,MU8,MU11 |
| ACCEPT `scripts/m343_a40_writer.py` -> `PASS M343: 9/9` `bcdace84a0352b4a` x2; harness 12/12 `[]` | `:118`, `evidence/m343_mutate.txt:25` | V MU0 |
| OPEN: dispatcher of the +0x64 slot (19 `call [reg+0x64]`, 0 direct); the container past +0xec; consumers of `[this+0x3100]` | - | lead |
~~~M343
~~~B26
## B26 (s299 BUILD + PR #328 review remediation; settled, ROTATED by s324-chain2) — the composed run crosses a SAVE/LOAD boundary: the container is LOADED, not just written, and the non-carry is counted, not declared away. ACCEPT `PASS 10/10` + harness 19/19 scored + 1 declared NO-OP + selftest 8/8 + entry identity 2/2, anchor `ae43e0ab9c8cfc3d`. FULL-LENGTH BLOCK VERBATIM at `docs/named-archive-b26-governing.md` (sha1 `543c1243f00c`); long-form reasoning at `docs/named-archive-b26-rows.md`; this stub governs

| claim | conf |
|---|---|
| the boundary is a fresh decode checked against an independent second parse: 69/69 unit tiles and 20/20 base records field-wise | V (archived row 1) |
| UNMODELED / OPEN (B26's own): the non-carry is measured on ONE mid-gesture configuration; in-progress turn state beyond the budget not modeled; whole-record growth INFERRED; `found_units` 69 -> 0 while `n_units_img` stays 70/71 (printed, NOT gated); smuggler owner 1 vs 2 UNKNOWN; zero box time | lead |
~~~B26

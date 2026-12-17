# NAMED.md `## B64` + `## M334` - ROTATED VERBATIM (byte-exact) by scripts/b98_named_rotate.py (s354 lane b41, B98 merge headroom rotation)

~~~B64
## B64 (s349-p0, P23) — board health + live worklist: derived pins. `python3 -u -m sim.board` -> `PASS B64: 7/7 gates` `1069dfa3c5a25bd6` (`evidence/b64_board.txt:110`); 8/8 NO-OP MU9 (`evidence/b64_mutate.txt:10`).
| claim | evidence | conf |
|---|---|---|
| G0 pins+golden | `evidence/b64_board.txt:87` | V MU5 |
| G1 new 3==pin==cmp, 34 mism, t4 nb 20/18 P24/B65 | `evidence/b64_board.txt:92` | V MU1 MU3 MU6 |
| G2 sav 17==pin==cmp, 13 mism, t18 uo 6/5 P25/B66 | `evidence/b64_board.txt:97` | V MU2 MU3 MU6 |
| G3 board==board_of; synthetic selftest; one-cell controls | `evidence/b64_board.txt:100` | V MU1 MU2 MU6 |
| G4 wl==OWNER_SLICE P24/B65@4 new, P25/B66@18 both; cmp/cells | `evidence/b64_board.txt:103` | V MU1 MU2 MU7 |
| G5 JSON round-trip, contents==board_of, digest def | `evidence/b64_board.txt:106` | V MU1 MU2 MU3 MU7 MU8 |
| G6 determinism x2 1069dfa3c5a25bd6; 60 rows/2 MODE/2 wl | `evidence/b64_board.txt:109` | V MU4 MU8 |
| OPEN: reporter; routing | `evidence/b64_board.txt:83` | OPEN |
~~~B64
~~~M334
## M334 (s316-chain2, STATIC, zero box) - FUN_004f47f0's upkeep-FAILURE branch = a DIFFICULTY-GATED AUTO-SELL of one facility; ENERGY is ASSIGNED the price, not refunded (closes pick (x7); CORRECTS `docs/named-archive-m32-m84e.md:268`). FULL-LENGTH ROWS VERBATIM at `docs/named-archive-b29-rows.md:5` (sha1 `579f90da7d8c`); this stub governs, one line per claim

- 3-way dispatch after `ENERGY -= cost`: A `cmp [block+0x8],1` -> clamp, B `cmp [base+0x50],neg(item)` -> clamp, C sell; the zero source is `xor eax,eax` @0x4f4960 (`evidence/m334_powershort_census.txt:4-10`) - V MU1-6,MU35,ME2.
- `block+0x8` = EFFECTIVE DIFFICULTY: create 0x59eed6 = `ds:0x985aec` / imm 3, save-load 0x57ef57 through `[ecx*4+0x94d438]` with ecx = 2095*eax => difficulty<2 never sells (`:11-18`) - V MU7-9,MU26,MU33,MU38,ME1,ME5.
- the sell clears the SAME bitmap bit the charge tests (derived 304*base + byte + 0x95da9c) (`:19-24`) - V MU10-13,MU22-24,MU27,MU28,MU39,ME3 + RIVAL2.
- `ENERGY := FUN_004e40a0(owner,1,-1) * row[item]+12` with 0 reads of block+0x220 => the archived "refund (+=)" is REFUTED (`:25-29`) - V MU14-17,MU29,MU30,MU36,MU37 + RIVAL1.
- announced `FUN_0048f100('POWERSHORT',0x10000,0xe,'genwarning_sm.pcx',0)` + `FUN_006265a2(1,row[item]+0,-1,-1)` (`:30-34`) - V MU18-20,MU25,MU31,ME6.
- no loop exit after a sale => several facilities can go in one round; 0 folded refs to block+0x220 (control: 10 image-wide) (`:35-39`) - V MU21,MU22,MU34,ME3,ME4.
- INFERRED/OPEN: `base_rec+0x50` = queue head; `row+12` runtime value (.bss) => numeric ENERGY outcome; FUN_004e40a0 = ECONOMIC FACTOR - lead (`:39`).
- ACCEPT `scripts/m334_powershort_census.py` 7/7 `5b5ece39af02baba`; harness 45/45 `a5a5091e533f7883`, selftest 6/6 (`evidence/m334_mutate.txt:47-49`).

~~~M334

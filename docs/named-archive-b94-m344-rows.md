# NAMED.md `## M344` - ROTATED VERBATIM (byte-exact) by scripts/b94_named_rotate.py (s354 lane b42, B94 merge headroom rotation)

~~~M344
## M344 (s323-chain1, ANALYSE, static; ACCEPT `scripts/m344_completion_caller.py` -> **`PASS M344: 8/8 gates`**, digest `034bf0e1a1606d2c`, 2 runs identical (`evidence/m344_completion_caller.txt:148`); harness `scripts/m344_mutate.py` -> **10/10**, NO-OP `[]` (`evidence/m344_mutate.txt:14`)) — NO API caller completes production: the stamp is the base screen's inline `or` @`0x4f0ec0`.

ROTATED VERBATIM to `docs/named-archive-m344-rows.md` (sha1 `e7b59fa35e2635c8`); this stub governs: one line per claim; acceptance `scripts/m344_completion_caller.py` -> **`PASS M344: 8/8 gates`** `034bf0e1a1606d2c` x2; harness 10/10 `[]`.

| claim (one line each; full rows in the archive) | evidence | conf |
|---|---|---|
| all 27 item args resolve (imm 18 / callret 3 / clamped 2 / loopctr 2 / param 2); split 16 set=1 / 8 set=0 / 3 variable; 0x40dd3c is the only divergent row | `:4-38` | V MU1,MU2,MU3 |
| 0/27 items' resolved class is QUEUE; 0/8 caller fns calls the pop | `:34`,`:40-49`,`:141` | V MU4 |
| the 4 register-item set=1 sites: 0x41c6f8, 0x41d8fc, 0x508c85/0x508cee | `:127-131` | V MU5 |
| stamp = `or BYTE PTR [eax],cl` @0x4f0ec0 in FUN_004ef6d0; 0x86 precedes the pop @0x4f0f46 | `:51-70`,`:143` | V MU6,MU8 |
| the block spends `[edx+0x40]` by edi then reads `[edi*48+0x984d38]`, edi unwritten between | `:112-124` | V MU7 |
| the build-finished posts go to the text bank whose consumer M348 found (Script.txt `#PRODUCEXQ/G`); FUN_00636b1e is the Create Session dialog | `evidence/m348_slot_template.txt:63-69` | V MU12 (M348) |
| the 8 caller ROLES; `edx` at 0x4f0ca1 = the base record; +0x40 = accumulated minerals; edi = the completed item | `:40-50` | INFERRED |
| ACCEPT `scripts/m344_completion_caller.py` 8/8 `034bf0e1a1606d2c` x2; harness 10/10 `[]` | `:148`, `evidence/m344_mutate.txt:14` | V MU0 |
~~~M344

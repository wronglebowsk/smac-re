# NAMED.md `## B28` - ROTATED VERBATIM (byte-exact) by scripts/b83_named_rotate.py (s352 lane b44, B83 headroom rotation)

~~~B28
## B28 (s316 BUILD, zero box) — the UPKEEP FEEDER made EXECUTABLE on the save's OWN base records; the CARRIED HALF-UNIT becomes a modeled block-A field (`sim/feeder.py` law, `sim/composedfeeder.py` run, spine §B28). ACCEPT `python3 -u -m sim.selftest --b28` -> **`PASS B28: 8/8 gates`** digest(rows) `705a4520c08c4062` / print `99c52201f073499d` / container `38bba29ab857654b`, 2 runs byte-identical (`evidence/b28_feeder_exec.txt:9`); harness `python3 -u scripts/b28_mutate.py` -> **`HARNESS PASS 18/18`** digest `3974d739da3af55f`, 8/8 gates covered, NO-OP `[]` (`evidence/b28_mutate.txt:20-23`). Post-#351-review: G4 asserts the pinned offset+value (244 / -1), G3 asserts the inert window against a control scan, G7 asserts the exact 7/8 and its miss, G6 measures the honest run's zero touch set.

ROTATED VERBATIM to `docs/named-archive-b28-feeder-rows.md` (sha1 `bd196a95e56c8016`); this stub governs: one line per claim; acceptance `python3 -u -m sim.selftest --b28` -> **`PASS B28: 8/8 gates`** digest `705a4520c08c4062`, harness `scripts/b28_mutate.py` -> **18/18** `3974d739da3af55f`.

| claim (one line each; full rows in the archive) | evidence | conf |
|---|---|---|
| `ds:0x985ba0` is CARRIED in the save's state header (file offset 244) and reads -1 in m54b_clean; the 4f48dc sign skip fires and the halving runs 0 times here | `evidence/b28_feeder_exec.txt:5` | V MU6 |
| the container's own `+300` octet is the executable feeder's full-price total 8/8; the no-list rival's exact 7/8 and its single miss `[own_player=3]` are asserted | `:8` | V MU5/MU9/MU10/ME3 |
| bounds are the PARSED immediates 1 / 0x22 / 0x27: VISITS 1..38, CHARGES 1..34, upkeep dword at row+0x10 | `:3` | V MU4/ME2 |
| charged only when the bit is set in the base's own `+0x8c` bitmap (18/18); ids 32..38 inert here (0/18 in `+0x90..+0x93`, 14/18 control windows nonzero) | `:4` | V MU5/MU9/ME6; bitmap WIDTH past `+0x8f` OPEN |
| charge = `trunc((cost+carry)/2)` (cdq/sub/sar, not a shift), parity written back into bit5; full-price leaves the carry | `:6` | V MU1/MU2/MU3/MU8 |
| FIXTURE-ONLY persistence: no carry written by the save's own run; honest run touches `[]` and rewrites bit5 unchanged | `:7` | V MU3/MU7/MU8/MU11/MU12/ME4/ME5 (fixture-only) |
| the NOUN of `ds:0x985ba0`; `ebx` == the charged base's owner | M333 G6 (no .text writer) | INFERRED |
~~~B28

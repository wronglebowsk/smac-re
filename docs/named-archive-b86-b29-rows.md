# NAMED.md `## B29` - ROTATED VERBATIM (byte-exact) by scripts/b86_named_rotate2.py (s352 lane b41, B86 headroom rotation 2)

~~~B29
## B29 (s319 BUILD, zero box) — ITEM TABLE DERIVED from alpha through M337's LOADER LAW (`sim/itemtable.py`): `ALPHA_SHIFT=1` becomes a measured consequence (rec i = alpha row i-1); B4's four `table-later` DIFFERS rows are M46's alpha-INDEX numbering. ACCEPT `python3 -u -m sim.selftest --b29` -> `PASS B29: 9/9` rows `e4b1c98e68ff8685` print `377094bc16aa8f27` table `fa829fcd87cf43d5` (`evidence/b29_item_table.txt:85-86`), 2 runs + direct entry identical; harness `HARNESS PASS 9/9` `ae1f8e0292a59ed3`, NO-OP `[]` (`evidence/b29_mutate.txt:10`), ST 4/4.
- window == census: 72 recs, branch 39, widths 42/2/27 (`:77`) — V MU2.
- derived == sim table 38/38 name+upkeep; shift-0 differs 22 by value / 38 by name (`:78`) — V MU1/MU3.
- five pinned 5/5, raw 3 / disabled 2 == 0x744f28; at-index rival 0/5 by name (its value-only 3/5 is printed as NON-discriminating) (`:79`) — V ME4.
- four DIFFERS: at the alpha index 4/4 M46 values, at index+1 0/4 (`:80`) — V ME2.
- recs 39..71 built, 0 reachable (bounds 1..34); bound 39 == branch (`:81`) — V MU2/ME3; B28 re-run fed the derived table reproduces `705a4520c08c4062` / `99c52201f073499d` / `38bba29ab857654b`, honest touch `[]` (`:82`) — V MU1/MU3 (G7).
- OPEN: why M46 numbered by alpha line; rec 39..71 trailing columns; the 11-token re-sync INFERRED.

~~~B29

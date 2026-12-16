# NAMED archive — s347 P3-ANS rotation

Settled NAMED blocks rotated VERBATIM at the P3-ANS (s347-b43) close because
NAMED.md headroom was 2,776 B (< 3 KB). B50 is lane B43's own s346 block.
~~~B50
## B50 (s346-b43, 7/7, 8 mutants) — support + morale (`sim/support.py`). `python3 -u -m sim.support` -> **`PASS B50: 7/7`** `digest a030db9cfbe73b9b` (`evidence/b50_support.txt:10`), x2 identical (`:8-9`); 8/8 NO-OP MU8 (`evidence/b50_mutate.txt:9`).
| claim | evidence | conf |
|---|---|---|
| #SOCSUPPORT 8 rows -4..3; #RULES row 10 only | `evidence/b50_support.txt:2` | V MU2 G1 |
| #SOCMORALE 9 rows -4..4 mods; #MORALE 7 levels | `evidence/b50_support.txt:3` | V MU3 G2 |
| #UNITS 14 rows id=index; q50=2 = Scout Patrol (measured :388/:312) | `evidence/b50_support.txt:4` | V MU4 G3 |
| charge sweep, rating3 base-size, home split, morale | `evidence/b50_support.txt:5` | V MU5 MU3 G4 |
| idle rounds: model charge 17 minerals, recorded energy flat 19 | `evidence/b50_support.txt:6` | V MU6 G5 |
| m46e recorded energy 19,19; model 4 minerals/round (garrison=nmine ASSUMED) | `evidence/b50_support.txt:7` | V MU6 MU7 G6 |
| sha pins + two-decode digest `2804e61b635aa40d` | `evidence/b50_support.txt:1` | V MU1 G0 |
| OPEN: disband, SE rating, promotions, defense, ledger; mineral charge model-only, home=nmine ASSUMED | `evidence/b50_support.txt:10` | OPEN |

~~~B50

# NAMED.md `## B113` - ROTATED VERBATIM (byte-exact) by scripts/b118_named_rotate.py (s358 lane b42, B118 headroom rotation)

~~~B113
## B113 (s357-p0, P70, 7/7, 8mut NO-OP MU8) — `python3 -u -m sim.calendar` -> `PASS B113: 7/7 gates` `88f4713ae2b865af` (`evidence/b113_calendar.txt:27`); `RUN PASS 8 mutants, NO-OP MU8` (`evidence/b113_mutate.txt:10`).
|claim|ev|conf|
|---|---|---|
|G0 pins 3 sha16; 30y, 574 sum, 153 rows, 212 ev|`evidence/b113_calendar.txt:2`|V MU1|
|G1 counts 18..22; trans 2163:1 2166:-1 2167/2170/2176/2180:1; drop (16,4,5); 4 transfers|`:5`|V MU2|
|G2 212 ev, item0 21/switch 14, item2 17, footer 216=212+4, 59 cont|`:8`|V MU3|
|G3 founders 62,66,69,75,79 res 18,18,19,20,21; destroy r65 live15|`:11`|V MU4 MU9|
|G4 dg 51d086960e067434; series dg d301c514c4a1ab59|`:14,16`|V MU5|
|G5 trace 28/30; t14/t28 early (2165,2179)|`:20-21`|V MU6|
|G6 x2 88f4713ae2b865af 3323B|`:24`|V MU7|
rotated B110+B100+B77 VERBATIM (evidence/b113_named_rotate.txt:4)

~~~B113

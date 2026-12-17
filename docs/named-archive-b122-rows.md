# NAMED.md `## B101`/`## B113`/`## B112` - ROTATED VERBATIM (byte-exact) by scripts/b122_named_rotate.py (s358 lane b46, B122 headroom rotation)

~~~B101
## B101 (s355-b43, P59, 6/6, 8mut NO-OP MU10) — `sim.drawcalls`: LCG draw-call attribution on box. `python3 -u -m sim.drawcalls` -> **`PASS B101: 6/6 gates  digest c57ca2bad13f76be`** (`evidence/b101_drawcalls.txt:51`; mut `evidence/b101_mutate.txt:10`).
| claim | ev | conf |
|---|---|---|
| G0 hook 4a3d7aecc1492fac 12 bps ecx guard; logs/traces pins; 13 bounds | `:45` | V MU1 MU2 |
| G1 129 events + 9 seeds + bounds equal A==B; probes | `:46` | V MU3 |
| G2 per-turn [9,6,12,11,7,11,5,14,7,5,16,4] == B95 lcg 107 | `:47` | V MU4 |
| G3 6 sites 4 fns call+5 in census `:42`; site sha 110ab5cf hist 3ceab871; wrapper probe | `:15-37,40,48` | V MU4 MU5 MU9 |
| G4 chain 12/12 one step each, walked 107+7 | `:41,49` | V MU6 |
| G5 digest x2, blob 51017 B | `:50` | V MU7 |
| UNMODELED: pre/post draws 18/4, CRT, 2-level stack | `:11` | OPEN |
~~~B101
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
~~~B112
## B112 (s357-b44, P69, BLOCKED 8/8, 10mut NO-OP MU10) — `sim.govchoice` (`evidence/b112_govchoice.txt:25`; `evidence/b112_mutate.txt:12`) `PASS B112: 8/8 gates  digest 84cba8762bdc1283`.
|claim|ev|conf|
|---|---|---|
|G0 pins+7 calls; G1 216 QUEUE item0 21/switch 14 base 121/216|`evidence/b112_govchoice.txt:3,7`|V MU1 MU2 MU9|
|G2 entry; G3 enc [-38,99999] fac -1..-71|`:10`,`:12`|V MU3 MU4|
|G4 formula 0x400/8/8; G5 0 RNG|`:14`,`:16`|V MU5 MU6|
|G6 16 missing, 0/216 evaluable -> BLOCKED; G7 216 rows digest x2 84cba8762bdc1283|`:19`,`:23`|V MU7 MU8 MU11|
|OPEN missing inputs|§B112|OPEN|
~~~B112

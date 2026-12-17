# NAMED.md blocks B113, B115, B111 - ROTATED VERBATIM (byte-exact) by scripts/b120_named_rotate.py (s358 B120 merge headroom)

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
~~~B115
## B115 (s357-b46, P72, 6/6, 7mut NO-OP MU8) — `sim.screens` walk ONE shared World base(B93)->report(B105)->map(B110), enter/back; `python3 -u -m sim.screens` -> **`PASS B115: 6/6 gates  digest 524938965f524c18`** (`evidence/b115_screens.txt:29`; `evidence/b115_mutate.txt:9`; strip `:20,:22`).
- G0 pins + B93/105/110 pins [V MU1]; G1 1 live_state call shared world rebuild== [V MU2]
- G2 walk base>report>map>refused [V MU3]; G3 back==first visit png root refused [V MU4]
- G4 frames fa069aac/54c9e898/ae6fa2ce walk dbe547525197dde4 strip c01ebe0470e0bbc7 76047B cols== x2 [V MU3 MU5 MU6]
- G5 fresh equal sha 524938965f524c18 smac-screenwalk/1 [V MU7]; OPEN transitions/anim, B93/105/110 inherited

~~~B115
~~~B111
## B111 (s357-b42, P58->DONE) — `sim.foundtime` founding TIMING law: `PASS B111: 7/7  digest 123bf955e3225459` (`evidence/b111_foundtime.txt:28`); mut 8 MU8 (`evidence/b111_mutate.txt:10`); rot B67+B52+P29+B106 (`evidence/b111_named_rotate.txt:9`).
|claim|ev|conf|
|---|---|---|
|G0 pins p58_prod 9e0f1a60694070c7; 574 snaps 30b; QUEUE 216 item0 21|`evidence/b111_foundtime.txt:5`|V MU1|
|G1 law bytes 0056cdf0->0055f650->004cca50 plan8 zero RNG|`evidence/b111_foundtime.txt:8`|V MU2|
|G3 law founders 12,16,19,25,29 + destroy 15; series 30 turns|`evidence/b111_foundtime.txt:16`|V MU4|
|G4 trace live map 14->15, 28->29; 0 missing/extra|`evidence/b111_foundtime.txt:19`|V MU5|
|G5 anti-copy state only; G6 digest 123bf955e3225459 1805 B|`evidence/b111_foundtime.txt:22`,`evidence/b111_foundtime.txt:25`|V MU6 MU7|

~~~B111

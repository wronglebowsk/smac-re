# NAMED.md `## M376` - ROTATED VERBATIM (byte-exact) by scripts/b45_named_rotate3.py (s346, B45)

~~~M376
## M376 (s339-c2, STATIC 29/29) — `0x92babc` = alpha `#SOCIO` 4x4x11 SE-effect matrix; bit-24's "12 slots" = 11 effect columns + a 12-dword used-pair registry. ACCEPT `scripts/m376_socio_grid.py` -> **`PASS M376: 29/29`** `f22d2b46cc7e9507` (`evidence/m376_socio_grid.txt:115`, x2 sha1 `ac23fc9540f7715`); harness **33/33** (`evidence/m376_mutate.txt:36`). `:N` = acceptance line.
| GEOMETRY (emu of 0x5a11ca..f3): `0x92babc + 0xd4*a + 0x2c*b`; cell = 11 dwords (@0x52b822/0x5a1203/0x57ab94); rows `0x350/0xd4`=4, cells `0xb0/0x2c`=4 (exact `add esi,0x..` shape + divisibility); header `lea-0x92ba98`=0x24 | `:14-33` | V MU1-MU9 MU30 MU31 |
| SOURCE FUN_0057a070 = alpha `#SOCIO`: 11 keywords into 0x9270c0 (capacity `(0x927538-0x9270c0)/0x68` from the compare/stride insns), 4 categories, 16 choices; col i = `strcmp(token,0x9270c0+i*0x68)`, +/- count ADDED (@0x57abd2/d6, 0x57abf8). Grid is **BSS**: 0x92babc is past .data's file-backed end 0x6a9000 => parser-built | `:29,79` | V MU10-MU12 MU32 MU26 |
| COMPUTED: 4 EMPTY cells = choice 0 (Frontier/Simple/Survival/None); the other 12 each have a first POSITIVE column (Police State -> SUPPORT) | `:38-41` | V MU11 MU12 ALGO1 |
| CONSUMER bit24: registry idx `3a+b` (12 dwords), a=`rand%3`, b=`rand%3+1` from **rand 0x64c6f0** (both cdq/idiv legs), first `>0`; 8 rec x 0x59c (base derived `0x927b2c-0x59c`=0x927590, walk end 0x92a270); +0x584 cat / +0x58c choice / +0x594 first-positive | `:42-57` | V MU13-MU20 MU27 MU28 |
| READER 0x4a66d9: cat -> `[0x92ba98+d*0xd4]` NAME, choice -> `[0x92baac+d*0xd4+e*4]` NAME (row+0x14); both via formatter 0x4237c0 = `push 0x997120` (@0x4237cd), category call 0x4a66e6 before choice 0x4a6707 | `:74-75` | V MU22-MU24 MU29 MU33 |
| RIVALS FAIL: 11 columns != 7 #FACTIONS `:81`; cell stride 0x2c = 11 dwords, not 12 `:82`; row 3 (Future Society) never sampled `:83` | `:81-83` | V MU7 MU13 MU25 |
| OPEN: rows 0..2 only (INF: agendas are Politics/Economics/Values); 8th write 0x92a7fc is 0x58c past block end 0x92a270; +0x594 consumption | `:60-61` | OPEN |
~~~M376

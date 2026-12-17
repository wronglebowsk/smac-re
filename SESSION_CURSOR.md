B106 | `python3 -u -m sim.lcguse` -> `PASS B106: 5/5 gates  digest 6be3af3f2bdf58cb` (`evidence/b106_lcguse.txt:47`); 7mut NO-OP MU8 (`evidence/b106_mutate.txt:9`) | byte-decode 6 LCG draw sites (args/def-chain/loop/consumer); interval table == B101 hist 3ceab8711f8105d7
B108 | `python3 -u -m sim.rngledger` -> `PASS B108: 5/5 gates  digest e7b72ac44cf32bde` (`evidence/b108_rngledger.txt:123`); 7mut NO-OP MU8 | forced-seed ledger 107 events; R-ORD1 reconstruction order
B109 | sim.diplo2 PASS 8/8 5243883b33d00232 (evidence/b109_diplo2.txt:70); 9mut MU10 (evidence/b109_mutate.txt:12) | P67 DONE

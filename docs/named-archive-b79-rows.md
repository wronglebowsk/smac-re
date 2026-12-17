# NAMED.md block B53 - ROTATED VERBATIM (byte-exact) by scripts/b79_named_rotate.py (s351-b44, B79 headroom)

~~~B53
## B53 (s347, P12, 8/8 10mut NO-OP MU9) — pipeline terrain+growth+support/research+AI (`sim/pipeline.py`); re-measured at B58 over the 18-base turn-0 state (`PASS B53: 8/8` `digest 1bc8ac41eb2bdf7c`, `evidence/b53_pipeline.txt:77`).
| claim | evidence | conf |
|---|---|---|
| G0-G3 pins/start/50-turn e/p/t/b/u; start 18 bases; yields==sim.terrain 5 recycling; 66 grows 10/9 pop 49->120 | `evidence/b53_pipeline.txt:5`, `:58`, `:61`, `:64` | V MU1 MU2 MU3 MU4 MU10 |
| G4-G7 6 discovers/6 factions; 350 rows 794 chg 2446/61 deb; score 3==base rival 4; digest 1bc8ac41eb2bdf7c x2 | `evidence/b53_pipeline.txt:67`, `:70`, `:73`, `:76` | V MU5 MU6 MU7 MU8 |
| OPEN: base-tile only, special=0, home +0x2e assumed, SE 0, no RNG | `evidence/b53_pipeline.txt:77` | OPEN |
| ACCEPT 8/8, 10/10 NO-OP MU9 | `evidence/b53_mutate.txt:11` | V MU1-MU8 MU10 |

~~~B53
~~~M297
## M297 (s249) - LIVE-MAP flag-matched census: residue CLOSED, no-go INERT live, u=45 DEST-MOVED; strict row law 2102/2321 = the finding
| claim | evidence | conf |
|---|---|---|
| one read-only /proc pass over the 8482-cell pool (NO gdb, M293 D1b; TracerPid 0->0; yama 0 recorded unchanged; yr 2212 cnt 30 pinned before AND after; base=dword[0x92ae14]=0x40a5cd0, 44Bx2048 recs, mult 32=W/2, bounds 64/64, identity 2100/2321): tie 7518 / lt 287 / live-static-fail 677 / no-go 0 / UNEXPLAINED 0; the 2434 = tie 2146 + lt 35 + fail 253 - residue CLOSED; END-WINDOW (addendum A5): closed up to post-grading drift only - a live tie now != a tie at the skip | scripts/s249_livecensus.py S4 + evidence/s249_live_census.txt, evidence/s249_live_map.bin, addendum A3/A5 | V |
| no-go R4 (M295 rule, live t7/flagwords 0x94d448/mask 0x8/vis 0x0, nonzero words 36/64) rejects 0/8482 pool AND 0/2321 recorded - INERT on live flags, 0 of the residue; rivals refuted live: R1 1538, R2 42, R3 42 recorded collisions; ge-argmax 7518 ties printed no row; all on the LAST-TURN flags (A5); P6 PARTIAL-MISS: R2/R3 42 fell under the predicted >=50 floors (save-side 124/119; live mask 0x8 shrinks mask-gated collisions) | evidence/s249_live_census.txt S6/S7, addendum A1-P6 | V |
| u=45 value-leg CLOSED (dest-moved): live unit-45 order+17=0x00 dest(+20/+28)=(9,47) owner 6 vs save 0x18/(19,6); live (19,6) byte2=0x5 byte9=0x10; machine init 5 stays a DECLARED input | evidence/s249_live_census.txt S5, addendum A1-P5 | V |
| S3 finding (documented FAIL, floor unweakened): strict live law 2102/2321 exact, lazy 0, misses 219 = bit4-flips 134 (117 flip-attested) + nibble 85 (84 change-attested), 201 machine-attested / 18 not; end-window snapshots grade only the last turn; bit4 flips are val-INVISIBLE (M296 S3b under-attests); s250 instrument fix: attestation = a grading event LATER on the same tile (drift_taxonomy), A0 shipped-verify 25/25, A6 amends the S8 starttime token | evidence/s249_live_census.txt S3, addendum A2/A0/A6 | V |

~~~M297

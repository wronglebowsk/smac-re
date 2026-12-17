# NAMED.md `## B36` - ROTATED VERBATIM (byte-exact) by scripts/b88_named_rotate.py (s353 lane b43, B88 headroom rotation)

~~~B36
## B36 (s337-chain1, BUILD 10/10, zero box; 14 mutants, review #402 hardened) — the relations STATE MACHINE: FUN_00551a20 extracted and RUN. ACCEPT `python3 -u -m sim.relations` -> `PASS B36: 10/10` `b20f5818dee2d861` x2 (`evidence/b36_relations.txt:82`); harness 14/14 NO-OP `[]` (`evidence/b36_mutate.txt:16`).
| WRITER: SIX blocks — predicates 0x7/1/0x10/0x17/0x1f on the CURRENT ebx then an UNCONDITIONAL tail @0x551bc7; the flat op list equals the pinned 10-entry address table; 8 stores == the 8 stored ops (one per direction), 161 insns | `evidence/b36_relations.txt:14,28` | V MU1,2,10,11,12 |
| TRANSITIONS: pact=0x3; truce-after-war=0x8000010c (0x8/0x100 survive); war on a pre-state carrying 0x7|commlink=0x80000118; combined 0x11=0x8000011b (the tail OR re-adds the mask) — each equals BOTH the dump program and its literal | `evidence/b36_relations.txt:40` | V MU4,11 |
| PARITY: setter == dump program on 40,960 (state,mask) pairs, 0 dis; a FLAT address-ordered executor (no block grouping) agrees on 8,192 more | `evidence/b36_relations.txt:29-31` | V MU2,3,5,6,12 |
| 40,976 transitions: pact=>treaty keyed on the WRITE, all 2,563 war-only writes (0x10, no ladder bit) leave the ladder empty, symmetry + idempotence | `evidence/b36_relations.txt:59-60` | V MU3,5,6 |
| TRANSCRIPT 16/16 (`ac8c2caad0d71d55`); classifier chain @0x507975..0x5079a7 (16 insns) == sim.classify on 65,536 pairs; pact+treaty does NOT satisfy a want of treaty | `evidence/b36_relations.txt:58,61-68` | V MU3,7,13 |
| ACTION LAYER (4,0x691144)=(ENEMYTRUCE), (2,0x691150)=(ENEMYTREATY), (1,none) — the BYTES read through the PE table at image base 0x400000; 5 rivals differ, min 2,424 | `evidence/b36_relations.txt:69-78` | V MU8,9 |
| UNMODELED: the nouns of 0x800000 / 0x40 / 0x8000 / 0x10000 / 0x100000; which site fires each transition in a live game | - | lead |

~~~B36

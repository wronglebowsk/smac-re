B86 | `python3 -u -m sim.pathfind` -> `PASS B86: 7/7 gates  digest a5b065dbbf679437` (`evidence/b86_pathfind.txt:18`); `scripts/b86_mutate.py` 9/9 NO-OP MU9 | FUN_0058b1b0 pathfinder | next queue
B87 | `python3 -u -m sim.metaflow` -> `PASS B87: 6/6 gates  digest 04caca13fdfbe27c` (`evidence/b87_metaflow.txt:13`); `scripts/b87_mutate.py` 14/14 NO-OP MU8 (`evidence/b87_mutate.txt:9`) | meta-dialog state machine: 15 kinds routed, 5-turn 2101-2106, unknown rejected | next: see queue
B86-QFIX | SLICE_QUEUE:75 newline restored, stale B86 READY dup removed | docs only | next: queue

#!/usr/bin/env python3
"""review_lint harness entry for P3-ANS (hyphen id).

The named-mutant harness for the attack-law gates is
`scripts/p3_attack_law_mutate.py`; this thin entry declares the same six
named mutants and runs it.  `python3 -u scripts/p3-ans_mutate.py` ->
`RUN PASS 6 mutants, NO-OP NOOP`.
"""
import os
import sys

MUTANTS = ("MU1", "MU2", "MU3", "MU4", "MU5", "MU6", "MU7", "MU8", "MU9", "NOOP")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import p3_attack_law_mutate as M  # noqa: E402

assert MUTANTS == tuple(m[0] for m in M.MUTANTS) + ("NOOP",), "wrapper/harness MU list drift"

if __name__ == "__main__":
    sys.exit(M.main())

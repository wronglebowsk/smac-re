"""sim.bandwork - rung B84 (slice P42): divergence classification over the B79 same-start band.

Recomputes the B79 goldenband artifact blob (sim.goldenband), verifies its digest against the
pin 858fc50b0870dd2b, then classifies every sim-vs-golden cell (both sim.play modes `new` and
`sav`, 50 turns x 4 fields) using ONLY the blob's [lo,hi,n] band cells and the sim observable:

  agreement         lo == hi == v
  in-band divergence lo <= v <= hi and lo < hi   (RNG-plausible: inside the recorded spread)
  out-of-band       v < lo or v > hi             (model gap; direction + gap size)

Also emits the per-field determinism map (from the blob's `determinism`: deterministic iff
identical across all banded runs on every n>=2 turn) and the ranked out-of-band worklist.

  python3 -u -m sim.bandwork  ->  PASS B84: <n>/<n> gates  digest <hex16>
  writes evidence/b84_bandwork.txt.  Zero box, zero /proc, zero gdb, zero game-binary load.
"""
import argparse
import hashlib
import json
import os
import sys

from . import goldenband as bg
from . import play as sop

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b84_bandwork.txt")
SCHEMA = "smac-bandwork/1"
FIELDS = sop.FIELDS
N_TURNS = 50
B79_SCHEMA = "smac-goldenband/1"
B79_DIGEST_PIN = "858fc50b0870dd2b"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.bandwork")
    ap.add_argument("--out", default=EVID)
    ap.parse_args(argv)
    print("TODO B84")
    return 1


if __name__ == "__main__":
    sys.exit(main())

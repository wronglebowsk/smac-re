#!/usr/bin/env python3
"""B75 mutant harness (Tier A: every gate in NAMED ## B75 names its mutant).

Re-creates each defect by replacing ONE anchor in sim/checkpoint.py or sim/play.py,
running `python3 -u -m sim.checkpoint --out <tmp>` against the pinned inputs, and
restoring the file byte-for-byte afterwards.  A mutant must redden EXACTLY its declared
gate set; the NO-OP mutant must redden nothing.  An anchor that does not occur exactly
once is a harness error.

  python3 -u scripts/b75_mutate.py             # full run
  python3 -u scripts/b75_mutate.py --selftest  # anchors only

Zero box, zero /proc, zero gdb.
"""
import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CP = os.path.join(ROOT, "sim", "checkpoint.py")
PLAY = os.path.join(ROOT, "sim", "play.py")
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)

MUTANTS = [
    ("MU1", CP, 'PINS = {"golden": "0af0c4bdce180038", "log": "c92c5073f1ba9275",',
     'PINS = {"golden": "0af0c4bdce180037", "log": "c92c5073f1ba9275",', ["G0"],
     "the golden sha pin is broken: G0's pins check reddens"),
    ("MU2", CP,
     '"counts": {str(f): dict(counts[f]) for f in range(len(counts))},',
     '"counts": {str(f): dict(counts[f], found=counts[f].get("found", 0) + 1) '
     'for f in range(len(counts))},', ["G1", "G6"],
     "the live action counts gain a phantom found: G1's counts == event-kind tallies check "
     "reddens and the mutated payload also breaks G6's pinned checkpoint sha (resume ignores "
     "counts, so the trace still matches)"),
    ("MU3", CP,
     "        setattr(w, name, list(cp[name]))",
     "        setattr(w, name, [0] * 8 if name == \"energy\" else list(cp[name]))",
     ["G2", "G4", "G5", "G6"],
     "restore_run zeroes the faction energy block: the resumed trace diverges from the "
     "uninterrupted run at the splice, reddening G2/G4/G5/G6 (G3's score fields exclude energy)"),
    ("MU4", CP,
     '             "units_ours": s["factions"][str(s.get("human", 3))]["units"]}',
     '             "units_ours": 0}',
     ["G3"],
     "the resumed-trace observable reader reports units_ours 0: the Tier-A golden parity "
     "gate G3 reddens (score stops at turn 1)"),
    ("MU5", CP,
     '        "at": at, "next_round": at, "sav_sha16": sav_sha,',
     '        "at": at, "next_round": at + (1 if at == 45 else 0), "sav_sha16": sav_sha,',
     ["G4"],
     "a checkpoint at N=45 records next_round 46: resume skips round 45, G4's alt-N "
     "splice reddens (N=20 and N=1 unchanged)"),
    ("MU6", CP,
     "def load_checkpoint(path):\n    with open(path, encoding=\"utf-8\") as fh:\n"
     "        return json.load(fh)",
     "def load_checkpoint(path):\n    with open(path, encoding=\"utf-8\") as fh:\n"
     "        d = json.load(fh)\n    d[\"schema\"] = SCHEMA\n    return d",
     ["G5"],
     "the loader silently repairs an unknown schema: the malformed-schema tamper control "
     "no longer rejects, G5 reddens"),
    ("MU7", CP,
     "def write_checkpoint(path, payload):\n"
     "    blob = json.dumps(_jsonable(payload), sort_keys=True, separators=(\",\", \":\"))",
     "def write_checkpoint(path, payload):\n"
     "    payload = dict(payload, nonce=id(payload))\n"
     "    blob = json.dumps(_jsonable(payload), sort_keys=True, separators=(\",\", \":\"))",
     ["G6"],
     "the checkpoint payload carries a per-process nonce: two independent writes differ, "
     "G6's payload sha equality reddens (resume ignores the extra key)"),
    ("MU8", CP,
     '\"\"\"sim.checkpoint - rung B75', '\"\"\"sim.checkpoint -  rung B75', [],
     "NO-OP: a docstring space changes nothing, so every gate must stay green"),
]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--out", default=os.path.join(ROOT, "evidence", "b75_mutate.txt"))
    args = ap.parse_args(argv)
    srcs = {p: open(p, encoding="utf-8").read() for p in (CP, PLAY)}
    for mid, path, anchor, _repl, _want, _why in MUTANTS:
        n = srcs[path].count(anchor)
        if n != 1:
            print("HARNESS ERROR %s anchor occurs %d times in %s"
                  % (mid, n, os.path.basename(path)))
            return 2
        if args.selftest:
            print("%s anchor ok" % mid)
    if args.selftest:
        print("RUN PASS %d anchors unique" % len(MUTANTS))
        return 0
    fails, noop, lines = [], None, []
    for mid, path, anchor, repl, want, why in MUTANTS:
        orig = open(path, "rb").read()
        sha = hashlib.sha256(orig).hexdigest()
        fd, outp = tempfile.mkstemp(prefix="b75mut_", suffix=".txt")
        os.close(fd)
        try:
            open(path, "w", encoding="utf-8").write(
                srcs[path].replace(anchor, repl, 1))
            shutil.rmtree(os.path.join(ROOT, "sim", "__pycache__"), ignore_errors=True)
            res = subprocess.run([sys.executable, "-u", "-m", "sim.checkpoint",
                                  "--out", outp],
                                 cwd=ROOT, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, timeout=900)
        finally:
            open(path, "wb").write(orig)
            shutil.rmtree(os.path.join(ROOT, "sim", "__pycache__"), ignore_errors=True)
        if hashlib.sha256(open(path, "rb").read()).hexdigest() != sha:
            print("HARNESS ERROR %s failed to restore %s" % (mid, path))
            return 2
        if os.path.exists(outp):
            os.unlink(outp)
        out = res.stdout.decode("utf-8", "replace")
        red = sorted(set(m for s, m in GATE_RE.findall(out) if s == "BAD"))
        if "Traceback" in out:
            fails.append(mid)
            lines.append("BAD  %s crashed (traceback) - a crash is not a red gate" % mid)
            continue
        if not want:
            if res.returncode == 0 and "PASS B75" in out and red == []:
                noop = mid
                lines.append("ok   %s NO-OP   %s" % (mid, why))
            else:
                fails.append(mid)
                lines.append("BAD  %s NO-OP expected rc=0 + PASS B75 + no red, got rc=%d "
                             "red=%s" % (mid, res.returncode, red))
            continue
        if res.returncode == 1 and "PASS B75" not in out and red == sorted(want):
            lines.append("ok   %s reddens %s   %s" % (mid, red, why))
        else:
            fails.append(mid)
            lines.append("BAD  %s expected %s got %s (rc=%d)"
                         % (mid, sorted(want), red, res.returncode))
    for ln in lines:
        print(ln)
    if fails or noop is None:
        print("RUN FAIL %d/%d mutants misbehaved: %s (noop=%s)"
              % (len(fails), len(MUTANTS), fails, noop))
        return 1
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write("B75 mutant harness: %d mutants, NO-OP %s\n" % (len(MUTANTS), noop))
            for ln in lines:
                fh.write(ln + "\n")
            fh.write("RUN PASS %d mutants, NO-OP %s\n" % (len(MUTANTS), noop))
    print("RUN PASS %d mutants, NO-OP %s" % (len(MUTANTS), noop))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""B80 mutant harness (Tier A: every gate in NAMED ## B80 names its mutant).

Re-creates each defect by replacing ONE anchor in sim/savemid.py or
sim/savemidcore.py, running `python3 -u -m sim.savemid --out <tmp>` against the
pinned inputs, and restoring the file byte-for-byte afterwards.  A mutant must
redden EXACTLY its declared gate set; the NO-OP mutant must redden nothing.

  python3 -u scripts/b80_mutate.py             # full run
  python3 -u scripts/b80_mutate.py --selftest  # anchors only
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
SM = os.path.join(ROOT, "sim", "savemid.py")
SC = os.path.join(ROOT, "sim", "savemidcore.py")
GATE_RE = re.compile(r"^\s*(ok|BAD)\s+(G\d+)\b", re.M)
SRC_SHA16 = {SM: "4649beaee6aa821e", SC: "96d758833289eff9"}

MUTANTS = [
    ("MU1", SM, "PINS = dict(soplay.PINS)",
     'PINS = dict(soplay.PINS); PINS["golden"] = "0" * 16', ["G0"],
     "the golden sha pin is broken: G0's pins check reddens"),
    ("MU2", SM, '        cap["engine"] = core.eng_dict(eng)',
     '        cap["engine"] = dict(core.eng_dict(eng), year=eng.year + 1)',
     ["G1", "G2", "G3"],
     "the captured boundary engine year is +1: G1's live-state literal, G2's year "
     "and engine comparisons and G3's reload-engine equality redden"),
    ("MU3", SC, "    return sow.build_image(sv0, year=int(eng.year), cur=int(eng.cur), "
     "tf=int(eng.tf),",
     "    return sow.build_image(sv0, year=int(eng.year) + 1, cur=int(eng.cur), "
     "tf=int(eng.tf),",
     ["G2", "G3", "G4", "G6", "G7"],
     "the written header year is +1: G2/G3 re-parse and reload comparisons redden, the "
     "continued run ends a year late (G4), the mid sha pin moves (G6) and the golden "
     "years no longer match (G7)"),
    ("MU4", SC, "        for f in range(8):\n"
     "            block_writes.append((soai.BLK_STRIDE * f + off, int(arr[f])))",
     "        for f in range(8):\n"
     "            block_writes.append((soai.BLK_STRIDE * f + off, "
     "0 if name == \"tech\" else int(arr[f])))",
     ["G2", "G3", "G4", "G6"],
     "the block-A tech index is not written: G2's array compare, G3's reloaded tech/"
     "techs, G4's observables and the G6 sha pin redden"),
    ("MU5", SC, '              "queue": {"st": int(b["storage"]), "pen": int(q.pending),',
     '              "queue": {"st": 0, "pen": int(q.pending),',
     ["G2", "G3", "G4", "G6", "G7"],
     "base mineral storage is written 0: G2 parsed storage, G3 reloaded bases, G4 "
     "build timing, the G6 sha pin and G7's units_ours score redden"),
    ("MU6", SC, '    rec[14] = int(u["owner"]) % 256',
     '    rec[14] = (int(u["owner"]) % 256) if "off" in u else 0',
     ["G2", "G3", "G4", "G6"],
     "grown unit records carry owner 0: G2 unit owner compare, G3 reloaded units, G4 "
     "faction unit counts and the G6 sha pin redden"),
    ("MU7", SC, "    w.techs = [w.tech[f] - t0[f] for f in range(8)]",
     "    w.techs = [0] * 8",
     ["G3", "G4", "G6"],
     "the reload derives no discovery counts: G3's techs compare, G4's continued "
     "observables and G6's second-continue equality redden"),
    ("MU8", SC, '    st = sohp.save_state(mid_path)',
     '    st = sohp.save_state(mid_path)\n'
     '    for _b in st["bases"]:\n        _b["storage"] = 0',
     ["G3", "G4", "G5", "G6", "G7"],
     "the rebuilt human slot starts with storage 0: G3 slot.storage, G4's continued "
     "run, G5's human-base tamper (the reload ignores the image storage), G6's second "
     "continue and G7's score redden"),
    ("MU9", SC, '    """Apply one declared byte tamper to a copy of the mid image."""',
     '    """Apply one declared byte tamper to a copy of the mid image."""\n'
     '    return bytes(image)',
     ["G5"],
     "the tamper helper is a no-op: G5's year/energy/storage controls no longer change "
     "the continued digest"),
    ("MU10", SC, "    return sow.build_image(sv0, year=int(eng.year), cur=int(eng.cur), "
     "tf=int(eng.tf),\n"
     "                           block_writes=block_writes, bases_override=overrides,\n"
     "                           base_writes=bws, unit_records=unit_records)",
     "    _img = bytearray(sow.build_image(sv0, year=int(eng.year), cur=int(eng.cur), "
     "tf=int(eng.tf),\n"
     "                           block_writes=block_writes, bases_override=overrides,\n"
     "                           base_writes=bws, unit_records=unit_records))\n"
     "    compose_mid._n = getattr(compose_mid, \"_n\", 0) + 1\n"
     "    _img[sv0.bases_off + 0x10] ^= (compose_mid._n & 0x7F) | 1\n"
     "    return bytes(_img)",
     ["G6"],
     "each compose writes a per-call pass-through byte: two independent runs no longer "
     "produce byte-identical mid images, G6 reddens"),
    ("MU11", SC,
     '             "units_ours": s["factions"][str(human)]["units"]} for s in snaps]',
     '             "units_ours": 0} for s in snaps]',
     ["G7"],
     "the observable reader reports units_ours 0: the Tier-A golden score gate reddens"),
    ("MU12", SM,
     '"""sim.savemid - rung B80 (slice P39): mid-run SAV save/reload roundtrip.',
     '"""sim.savemid -  rung B80 (slice P39): mid-run SAV save/reload roundtrip.',
     [], "NO-OP: a docstring space changes nothing, so every gate must stay green"),
]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--out", default=os.path.join(ROOT, "evidence", "b80_mutate.txt"))
    args = ap.parse_args(argv)
    for p, want in SRC_SHA16.items():
        got = hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
        if got != want:
            print("HARNESS ERROR %s sha256[:16] %s != pinned %s (dirty tree?)"
                  % (os.path.basename(p), got, want))
            return 2
    srcs = {p: open(p, encoding="utf-8").read() for p in (SM, SC)}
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
        fd, outp = tempfile.mkstemp(prefix="b80mut_", suffix=".txt")
        os.close(fd)
        try:
            open(path, "w", encoding="utf-8").write(
                srcs[path].replace(anchor, repl, 1))
            shutil.rmtree(os.path.join(ROOT, "sim", "__pycache__"), ignore_errors=True)
            res = subprocess.run([sys.executable, "-u", "-m", "sim.savemid",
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
            if res.returncode == 0 and "PASS B80" in out and red == []:
                noop = mid
                lines.append("ok   %s NO-OP   %s" % (mid, why))
            else:
                fails.append(mid)
                lines.append("BAD  %s NO-OP expected rc=0 + PASS B80 + no red, got rc=%d "
                             "red=%s" % (mid, res.returncode, red))
            continue
        if res.returncode == 1 and "PASS B80" not in out and red == sorted(want):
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
            fh.write("B80 mutant harness: %d mutants, NO-OP %s\n" % (len(MUTANTS), noop))
            for ln in lines:
                fh.write(ln + "\n")
            fh.write("RUN PASS %d mutants, NO-OP %s\n" % (len(MUTANTS), noop))
    print("RUN PASS %d mutants, NO-OP %s" % (len(MUTANTS), noop))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

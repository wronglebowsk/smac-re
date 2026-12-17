#!/usr/bin/env python3
"""B101 mutant harness (Tier A: every V row in NAMED ## B101 names its mutant).

Each mutant applies ONE defect in-process to sim/drawcalls.py or sim/drawcallscore.py
and runs the same gates via sim.drawcalls.evaluate(); a mutant must redden EXACTLY its
declared gate set and the NO-OP control must redden nothing.  All patched names are
restored between mutants.  Writes only evidence/b101_mutate.txt.  Zero box, zero /proc.

  python3 -u scripts/b101_mutate.py
"""
import contextlib
import copy
import hashlib
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import drawcalls as b  # noqa: E402
from sim import drawcallscore as c  # noqa: E402

NAMES = ("FORCED_CLOCK", "FORCED_HEX", "SHA_HOOK", "SHA_GDB_A", "SHA_GDB_B", "SHA_TRACE_A",
         "SHA_TRACE_B", "SITE_FN_SHA16", "HIST_SHA16", "CALLSITES_SHA16", "CALLSITES_EVID", "DIGEST_PIN", "BLOB_BYTES_PIN", "HOOK_BPS",
         "HOOK_GDB", "HOOK_MEM_READS", "SITES", "BOUNDARIES", "TURNS", "YEAR0", "YEAR_STORE",
         "BOUNDARY_BP", "GAME_LCG", "WRAP_DRAW_RET", "WRAP_STEP_RET", "ECX_GUARD", "GDB_A",
         "GDB_B", "TRACE_A", "TRACE_B", "SCHEMA", "B95_LCG_PIN", "B95_LCG_TOTAL",
         "parse_log", "hist_rows", "per_turn_counts", "chain_check", "site_fn_sha16",
         "static_census", "map_fn", "func_ranges", "b95_rows", "digest_of", "blob_of",
         "site_fn_rows")
BASE = {n: (copy.deepcopy(getattr(c, n)) if isinstance(getattr(c, n), (dict, list))
            else getattr(c, n)) for n in NAMES}


def reset():
    for n in NAMES:
        v = BASE[n]
        cur = getattr(c, n)
        if isinstance(v, dict):
            cur.clear()
            cur.update(copy.deepcopy(v))
        elif isinstance(v, list):
            cur[:] = copy.deepcopy(v)
        else:
            setattr(c, n, v)


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        _t, _d, R, _s = b.evaluate()
    return {name.split()[0]: ok for name, ok in R.gates}


def m1():
    """Hook pin tamper: hook sha16 pin zeroed."""
    c.SHA_HOOK = "0" * 16


def m2():
    """Hook capture defect: parse_log drops one breakpoint line (hook bp not bound)."""
    base = BASE["parse_log"]

    def fake(path):
        g = base(path)
        if g["bps"]:
            g["bps"] = g["bps"][:-1]
        return g
    c.parse_log = fake


def m3():
    """Run-equality defect: run B's first turn-3 draw lo arg perturbed."""
    base = BASE["parse_log"]

    def fake(path):
        g = base(path)
        if path.endswith("b.log"):
            for e in g["events"]:
                if e["turn"] == 3:
                    e["lo"] = (e["lo"] or 0) ^ 1
                    break
        return g
    c.parse_log = fake


def m4():
    """Dropped call-site row: parse_log drops the first turn-5 draw in both runs."""
    base = BASE["parse_log"]

    def fake(path):
        g = base(path)
        for i, e in enumerate(g["events"]):
            if e["turn"] == 5:
                del g["events"][i]
                g["stream"] = [x for x in g["stream"] if x is not e]
                break
        return g
    c.parse_log = fake


def m5():
    """Misattributed call-site: pull the turn-10 draw at 0x588577 onto 0x5aa212."""
    base = BASE["parse_log"]

    def fake(path):
        g = base(path)
        for e in g["events"]:
            if e["turn"] == 10 and e["site"] == 0x588577:
                e["site"] = 0x5aa212
                break
        return g
    c.parse_log = fake


def m6():
    """Chain check blinded: chain_check always reports ok with no bad rows."""
    c.chain_check = lambda log: ([], [True] * c.TURNS)


def m7():
    """Artifact/determinism defect: digest salted with id(art)."""
    c.digest_of = lambda art: hashlib.sha256(
        (c.blob_of(art) + "|" + str(id(art) // 3)).encode()).hexdigest()[:16]


def m9():
    """Site off the static call-site census: turn-10 0x588577 -> 0x588578 (not call+5)."""
    base = BASE["parse_log"]

    def fake(path):
        g = base(path)
        for e in g["events"]:
            if e["turn"] == 10 and e["site"] == 0x588577:
                e["site"] = 0x588578
                break
        return g
    c.parse_log = fake


def m8():
    pass


MUTANTS = [
    ("MU1", m1, ["G0"], "SHA_HOOK zeroed: hook sha16 != pin -> G0"),
    ("MU2", m2, ["G0"], "parse_log drops one bp line: hook breakpoint set incomplete -> G0"),
    ("MU3", m3, ["G1", "G5"], "run B turn-3 lo arg flipped: A != B events -> G1; artifact "
                              "run-b events move -> G5"),
    ("MU4", m4, ["G2", "G3", "G4", "G5"], "turn-5 call dropped from both runs: per-turn count 10 != "
                                    "B95 11 -> G2; histogram pin red -> G3; chain skips a state "
                                    "-> G4; artifact moves -> G5"),
    ("MU5", m5, ["G3", "G5"], "turn-10 site 0x588577 misattributed to 0x5aa212: site->fn "
                              "mapping + histogram pin red -> G3; artifact moves -> G5"),
    ("MU6", m6, ["G4"], "chain_check blinded: drop/dup/flip probes no longer flagged -> G4"),
    ("MU7", m7, ["G5"], "digest salted with id(art): build digest != sha256(blob), builds "
                        "disagree -> G5"),
    ("MU9", m9, ["G3", "G5"], "turn-10 site 0x588577 -> 0x588578 (inside the fn but not a "
                              "call+5 in the objdump census): callsite + hist pin red -> G3; "
                              "artifact moves -> G5"),
    ("MU10", m8, [], "NO-OP: no defect applied, every gate must stay green"),
]


def main():
    rows, bad = [], 0
    for mid, fn, want, why in MUTANTS:
        reset()
        fn()
        try:
            g = gates()
            red = [k for k in sorted(g) if not g[k]]
        except Exception as e:
            reset()
            bad += 1
            rows.append("BAD  %s crashed (%r) want %r" % (mid, e, want))
            print(rows[-1])
            continue
        reset()
        ok = red == want
        if not ok:
            bad += 1
        if mid == "MU10":
            rows.append("ok   NO-OP %s" % why if ok
                        else "BAD  %s reddens %r want []  %s" % (mid, red, why))
        else:
            rows.append("ok   %s reddens %r   %s" % (mid, want, why) if ok
                        else "BAD  %s reddens %r want %r  %s" % (mid, red, want, why))
        print(rows[-1])
    if bad:
        rows.append("RUN FAIL %d mutants off their declared gate set" % bad)
        print(rows[-1])
    else:
        rows.append("RUN PASS %d mutants, NO-OP MU10" % (len(MUTANTS) - 1))
        print(rows[-1])
    with open(os.path.join(ROOT, "evidence", "b101_mutate.txt"), "w") as f:
        f.write("\n".join(rows) + "\n")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())

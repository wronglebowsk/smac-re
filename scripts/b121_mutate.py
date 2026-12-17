#!/usr/bin/env python3
"""B121 mutant harness (Tier A: every V row in NAMED ## B121 names its mutant).

Each mutant applies ONE defect in-process to sim/pacts.py / sim/pactscore.py /
sim/diplo.py / sim/diplo2.py, then runs the same G0-G7 gates via sim.pacts.measure();
a mutant must redden its declared gate set and the NO-OP control must redden nothing.
Writes evidence/b121_mutate.txt only.  Zero box, zero /proc, zero gdb.

  python3 -u scripts/b121_mutate.py
"""
import contextlib
import copy
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import diplo as D  # noqa: E402
from sim import diplo2 as B109  # noqa: E402
from sim import pacts as B  # noqa: E402
from sim import pactscore as P  # noqa: E402

EVID = os.path.join(ROOT, "evidence", "b121_mutate.txt")
BASE = {
    "PINS": copy.deepcopy(B.PINS),
    "ANCHORS": copy.deepcopy(B.ANCHORS),
    "WINDOW_PIN": B.WINDOW_PIN,
    "TABLE_PIN": B.TABLE_PIN,
    "MATRIX_PIN": B.MATRIX_PIN,
    "STREAM_PIN": B.STREAM_PIN,
    "SNAP_PIN": B.SNAP_PIN,
    "SCHEMA": B.SCHEMA,
    "DECLARED": B.DECLARED,
    "table": B109._table,
    "effect_tags": P.effect_tags,
    "plan_for": P.plan_for,
    "faction_state": P.faction_state,
    "founding_contact_law": P.founding_contact_law,
    "SLOT_SEED": P.SLOT_SEED,
    "LEASE_MASK": P.LEASE_MASK,
    "LEASE_TICKS": P.LEASE_TICKS,
    "LEASE_IMM": D.LEASE_IMM,
    "init": P.PacWorld.__init__,
    "digest": B._digest,
}


def reset():
    B.PINS.clear()
    B.PINS.update(copy.deepcopy(BASE["PINS"]))
    B.ANCHORS = copy.deepcopy(BASE["ANCHORS"])
    B.WINDOW_PIN = BASE["WINDOW_PIN"]
    B.TABLE_PIN = BASE["TABLE_PIN"]
    B.MATRIX_PIN = BASE["MATRIX_PIN"]
    B.STREAM_PIN = BASE["STREAM_PIN"]
    B.SNAP_PIN = BASE["SNAP_PIN"]
    B.SCHEMA = BASE["SCHEMA"]
    B.DECLARED = BASE["DECLARED"]
    B109._table = BASE["table"]
    P.effect_tags = BASE["effect_tags"]
    P.plan_for = BASE["plan_for"]
    P.faction_state = BASE["faction_state"]
    P.founding_contact_law = BASE["founding_contact_law"]
    P.SLOT_SEED = BASE["SLOT_SEED"]
    P.LEASE_MASK = BASE["LEASE_MASK"]
    P.LEASE_TICKS = BASE["LEASE_TICKS"]
    D.LEASE_IMM = BASE["LEASE_IMM"]
    P.PacWorld.__init__ = BASE["init"]
    B._digest = BASE["digest"]


def gates():
    with contextlib.redirect_stdout(io.StringIO()):
        g, _rows = B.measure()
    d = {n: bool(ok) for n, ok in g}
    if set(d) != set(B.GATES):
        return {"PASS": False}
    old = os.environ.get("B121_NOEVID")
    os.environ["B121_NOEVID"] = "1"
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            rc = B.main()
    finally:
        if old is None:
            os.environ.pop("B121_NOEVID", None)
        else:
            os.environ["B121_NOEVID"] = old
    m = re.search(r"^(PASS|FAIL) B121: (\d+)/(\d+) gates  digest ([0-9a-f]{16})$",
                  buf.getvalue(), re.M)
    if not m:
        d["PASS"] = False
    else:
        kind, okc, tot, _dg = m.groups()
        d["PASS"] = (int(tot) == len(B.GATES)
                     and ((kind == "PASS") == (int(okc) == int(tot)))
                     and ((kind == "PASS") == all(v for k, v in d.items()
                                                  if k != "PASS"))
                     and ((rc == 0) == (kind == "PASS")))
    return d


def wrap_effects(fn):
    orig = BASE["effect_tags"]

    def bad(pre, post, slot_before=0, slot_after=0):
        return fn(orig(pre, post, slot_before, slot_after))
    P.effect_tags = bad


def mu1():
    B.PINS["shard_sha"] = "0" * 16


def mu2():
    B.WINDOW_PIN = "0" * 16


def mu3():
    orig = BASE["table"]

    def bad():
        rows = orig()
        r = list(rows[0])
        r[4] = r[4] ^ 1
        return [tuple(r)] + rows[1:]
    B109._table = bad


def mu4():
    wrap_effects(lambda t: [x for x in t if x != "declares_war"])


def mu5():
    wrap_effects(lambda t: [x for x in t if x != "ladder_cleared"])


def mu6():
    orig = BASE["plan_for"]

    def bad(rnd, f, actors, partner_of, allowed):
        return [(("treaty" if k == "contact" else k), p)
                for (k, p) in orig(rnd, f, actors, partner_of, allowed)]
    P.plan_for = bad


def mu7():
    orig = BASE["plan_for"]

    def bad(rnd, f, actors, partner_of, allowed):
        out = [(k, p) for (k, p) in orig(rnd, f, actors, partner_of, allowed)
               if not (k == "lease" and rnd == 0)]
        if rnd == 1 and f in partner_of:
            out.insert(0, ("lease", partner_of[f]))
        return out
    P.plan_for = bad


def mu8():
    orig = BASE["init"]

    def bad(self, actors=P.ACTORS, human=P.HUMAN, turns=P.TURNS, slot_seed=1):
        return orig(self, actors, human, turns, slot_seed=0)
    P.PacWorld.__init__ = bad


def mu9():
    orig = BASE["faction_state"]

    def bad(d, f, actors):
        s = orig(d, f, actors)
        s["partners"]["pact"] = s["partners"]["pact"][:-1]
        return s
    P.faction_state = bad


def mu10():
    orig = BASE["faction_state"]

    def bad(d, f, actors):
        s = orig(d, f, actors)
        s["words"] = [w & 0x1F for w in s["words"]]
        return s
    P.faction_state = bad


def mu11():
    D.LEASE_IMM = 0x31


def mu12():
    P.LEASE_MASK = 0x20


def mu13():
    orig = BASE["founding_contact_law"]

    def bad(word, human_mask, founder, rival, founder_contact=True):
        return orig(word & ~0x1, human_mask, founder, rival, founder_contact)
    P.founding_contact_law = bad


def mu14():
    orig = BASE["founding_contact_law"]

    def bad(word, human_mask, founder, rival, founder_contact=True):
        r = orig(word, human_mask, founder, rival, founder_contact)
        return "vendetta" if r == "query:no-vendetta" else r
    P.founding_contact_law = bad


def mu15():
    orig = BASE["founding_contact_law"]

    def bad(word, human_mask, founder, rival, founder_contact=True):
        r = orig(word, human_mask, founder, rival, founder_contact)
        return "vendetta" if r == "skipped:no-human" else r
    P.founding_contact_law = bad


def mu16():
    orig = BASE["founding_contact_law"]

    def bad(word, human_mask, founder, rival, founder_contact=True):
        r = orig(word, human_mask, founder, rival, founder_contact)
        return "vendetta" if r == "skipped:self" else r
    P.founding_contact_law = bad


def mu17():
    B.ANCHORS = [(ln, tok + " ") for ln, tok in BASE["ANCHORS"]]
    B.ANCHORS = [(ln, "BOGUS") for ln, tok in B.ANCHORS[:1]] + B.ANCHORS[1:]


def mu18():
    B.PINS["b57_run"] = "0" * 16


def mu19():
    wrap_effects(lambda t: t + ["bogus_tag"])


def mu20():
    B.DECLARED = BASE["DECLARED"] + " "


def mu21():
    B._digest = lambda rows: "zz"


MUTANTS = [
    ("MU1", mu1, ["G0"], "G0 shard sha16 pin zeroed"),
    ("MU2", mu2, ["G0"], "G0 byte-window digest pin zeroed"),
    ("MU3", mu3, ["G1"], "G1 table row post word flipped"),
    ("MU4", mu4, ["G1", "G3", "G4"], "G1/G3/G4 declares_war tag dropped"),
    ("MU5", mu5, ["G1", "G3", "G4"], "G1/G3/G4 ladder_cleared tag dropped"),
    ("MU6", mu6, ["G2", "G4"], "G2/G4 schedule contact -> treaty"),
    ("MU7", mu7, ["G2", "G4", "G5"], "G2/G4/G5 lease moved to turn 1"),
    ("MU8", mu8, ["G3", "G4"], "G3/G4 slot seed dropped"),
    ("MU9", mu9, ["G4"], "G4 pact partner set truncated"),
    ("MU10", mu10, ["G4", "G5"], "G4/G5 snapshot words masked to 0x1f"),
    ("MU11", mu11, ["G3", "G4", "G5", "G7"], "G3/G4/G5/G7 lease cell 49 instead of 50"),
    ("MU12", mu12, ["G3", "G4", "G5"], "G3/G4/G5 lease mask 0x20 instead of 0x40"),
    ("MU13", mu13, ["G6"], "G6 founding law ignores PACT bit (0x11->0x10)"),
    ("MU14", mu14, ["G6"], "G6 founding law drops treaty guard"),
    ("MU15", mu15, ["G6"], "G6 founding law drops human-mask guard"),
    ("MU16", mu16, ["G6"], "G6 founding law drops self guard"),
    ("MU17", mu17, ["G0"], "G0 shard anchor token expectation altered"),
    ("MU18", mu18, ["G7"], "G7 B57 regress digest pin zeroed"),
    ("MU19", mu19, ["G1", "G3", "G4"], "G1/G3/G4 bogus effect tag added"),
    ("MU20", mu20, [], "NO-OP declared string space"),
    ("MU21", mu21, ["PASS"], "PASS-line/digest contract broken (non-hex digest)"),
]


def main():
    lines = []
    ok_all = True
    for name, fn, want, desc in MUTANTS:
        reset()
        fn()
        g = gates()
        bad = sorted(n for n, ok in g.items() if not ok)
        good = (bad == want)
        ok_all = ok_all and good
        lines.append("%s %-4s reddens %s%s   %s: %s" % (
            "ok " if good else "BAD", name, want,
            "" if good else " (got %s)" % bad,
            "NO-OP" if not want else name, desc))
    reset()
    g = gates()
    lines.append("%s NO-OP control all gates green %s" % (
        "ok " if all(g.values()) else "BAD", all(g.values())))
    ok_all = ok_all and all(g.values())
    nop = [m for m in MUTANTS if not m[2]]
    pass_m = [m for m in MUTANTS if m[2]]
    nop_ok = (len(nop) == 1 and nop[0][0] == "MU20")
    ok_all = ok_all and nop_ok
    lines.append(("RUN PASS %d mutants, NO-OP %s" if ok_all else
                  "RUN FAIL %d mutants, NO-OP %s") % (len(pass_m), nop[0][0]))
    os.makedirs(os.path.dirname(EVID), exist_ok=True)
    with open(EVID, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())

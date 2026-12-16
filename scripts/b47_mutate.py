#!/usr/bin/env python3
"""B47 Tier-A mutant harness: named mutants per gate assertion, a NO-OP control
(no-op wrapper + fresh-process digest), and the whole suite measured twice.

G0 MU1 work vector altered.  G1 MU2 template road bit flipped; MU2b CLR overlap row
added consistently in model+oracle; MU2c stale oracle digest; MU2d named road bit
changed consistently in model+oracle.  G2 MU3 issue remap disabled; MU3b recorded
STORE order byte altered; MU3c formula loses the +4.  G3 MU4 threshold loses x2.
G4 MU5 threshold loses adjustments; MU5b one recorded pair dropped; MU5c sampling
masks emptied; MU5d per-file count altered.  G5 MU6 road SET bit dropped; MU6b one
recorded event dropped; MU6c recorded accum_new altered.  G6 MU7 borehole nutrient
row changed.  G7 MU8 improved-sea nutrient changed; MU8b bonus row gains off-diagonal.
G8 MU9 core digest differs from pin.
Run: python3 -u scripts/b47_mutate.py -> prints PASS/FAIL + digest; writes
evidence/b47_mutate.txt.
"""
import copy
import hashlib
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import terrain

GATE_FUNCS = [("G0", terrain.gate_g0), ("G1", terrain.gate_g1), ("G2", terrain.gate_g2),
              ("G3", terrain.gate_g3), ("G4", terrain.gate_g4), ("G5", terrain.gate_g5),
              ("G6", terrain.gate_g6), ("G7", terrain.gate_g7), ("G8", terrain.gate_g8)]
MUTANT_ORDER = ["MU1", "MU2", "MU2b", "MU2c", "MU2d", "MU3", "MU3b", "MU3c",
                "MU4", "MU5", "MU5b", "MU5c", "MU5d", "MU6", "MU6b", "MU6c",
                "MU7", "MU8", "MU8b", "MU9"]


def baseline():
    return [fn() for _, fn in GATE_FUNCS]


def flat(rows_list):
    out = []
    for ok, rows in rows_list:
        out.append(str(ok))
        out.extend(rows)
    return out


def tampered_table(idx, s=None, c=None, digest=None):
    """Return evidence/b47_table.txt text with row idx altered (digest recomputed)."""
    text = open(os.path.join(ROOT, "evidence", "b47_table.txt")).read()
    rows, head = [], []
    for line in text.splitlines():
        m = terrain._TABLE_ROW_RE.match(line)
        if m:
            k = int(m.group(1))
            if k == idx:
                ns = s if s is not None else int(m.group(3), 16)
                nc = c if c is not None else int(m.group(4), 16)
                rows.append("%2d %-18s SET=0x%08x CLR=0x%08x" % (k, m.group(2).strip(), ns, nc))
            else:
                rows.append(line)
        elif not line.startswith("rows="):
            head.append(line)
    dig = hashlib.sha256("\n".join(rows).encode()).hexdigest()[:16] if digest is None else digest
    return "\n".join(head + rows + ["rows=20 digest=%s" % dig]) + "\n"


def run_mutants():
    res = {}
    res["MU1"] = terrain.gate_g0(work=[5] + terrain.WORK[1:])[0]
    ms = list(terrain.MASK_SET)
    ms[5] = 0x8
    res["MU2"] = terrain.gate_g1(mask_set=ms)[0]
    mc = list(terrain.MASK_CLR)
    mc[0] = 0x8000
    res["MU2b"] = terrain.gate_g1(mask_clr=mc, table_text=tampered_table(0, c=0x8000))[0]
    res["MU2c"] = terrain.gate_g1(table_text=tampered_table(5, digest="0" * 16))[0]
    ms2 = list(terrain.MASK_SET)
    ms2[5] = 0x2
    res["MU2d"] = terrain.gate_g1(mask_set=ms2, table_text=tampered_table(5, s=0x2))[0]
    old = terrain.remap_issue
    terrain.remap_issue = lambda mode, tile, techs=("Magnets", "EcoEng2"): mode
    try:
        res["MU3"] = terrain.gate_g2()[0]
    finally:
        terrain.remap_issue = old
    ro = dict(terrain._recorded_order_bytes())
    ro[5] = 0x8
    res["MU3b"] = terrain.gate_g2(rec_orders=ro)[0]
    oldso = terrain._stored_order
    terrain._stored_order = lambda mode: mode
    try:
        res["MU3c"] = terrain.gate_g2()[0]
    finally:
        terrain._stored_order = oldso
    res["MU4"] = terrain.gate_g3(th=lambda m, t: terrain.work_units(m, t))[0]
    res["MU5"] = terrain.gate_g4(th=lambda m, t, **kw: 2 * terrain.WORK[m])[0]
    pairs, counts = terrain._recorded_checks()
    p2 = set(pairs) - {(5, 2)}
    c2 = dict(counts); c2["evidence/m39a_gdb.log"] = counts["evidence/m39a_gdb.log"] - 1
    res["MU5b"] = terrain.gate_g4(pairs=p2, counts=c2)[0]
    res["MU5c"] = terrain.gate_g4(masks=())[0]
    c3 = dict(counts); c3["evidence/m37a_gdb.log"] = counts["evidence/m37a_gdb.log"] - 1
    res["MU5d"] = terrain.gate_g4(counts=c3)[0]
    old_set = terrain.MASK_SET[5]
    terrain.MASK_SET[5] = 0
    try:
        res["MU6"] = terrain.gate_g5()[0]
    finally:
        terrain.MASK_SET[5] = old_set
    lad = {fn: terrain._parse_ladders(fn) for fn in terrain._LADDER_FILES}
    lad2 = copy.deepcopy(lad)
    lad2["evidence/m39a_gdb.log"][(5, 45, 7)] = \
        lad2["evidence/m39a_gdb.log"][(5, 45, 7)][:-1]
    res["MU6b"] = terrain.gate_g5(ladders=lad2)[0]
    lad3 = copy.deepcopy(lad)
    lad3["evidence/m38run2_exec41.json"][(16, 45, 7)][0]["new"] = 8
    res["MU6c"] = terrain.gate_g5(ladders=lad3)[0]
    old8 = terrain.RI[8]
    terrain.RI[8] = (2,) + old8[1:]
    try:
        res["MU7"] = terrain.gate_g6()[0]
    finally:
        terrain.RI[8] = old8
    old6 = terrain.RI[6]
    terrain.RI[6] = (1,) + old6[1:]
    try:
        res["MU8"] = terrain.gate_g7()[0]
    finally:
        terrain.RI[6] = old6
    old2 = terrain.RI[2]
    terrain.RI[2] = (2, 1, 1) + old2[3:]
    try:
        res["MU8b"] = terrain.gate_g7()[0]
    finally:
        terrain.RI[2] = old2
    res["MU9"] = terrain.gate_g8(core=lambda: "a" * 16)[0]
    return res


def suite_digest(rows):
    return hashlib.sha256("\n".join(rows).encode()).hexdigest()[:16]


def main():
    rows = []
    pre = terrain.suite_digest()
    b = baseline()
    ok = all(o for o, _ in b)
    rows.append("baseline %s" % ["%s=%s" % (g, o) for g, (o, _) in zip(
        [g for g, _ in GATE_FUNCS], b)])
    orig = terrain.remap_issue
    terrain.remap_issue = lambda mode, tile, techs=("Magnets", "EcoEng2"): orig(mode, tile, techs)
    try:
        noop_rows = baseline()
    finally:
        terrain.remap_issue = orig
    noop_ok = flat(noop_rows) == flat(b)
    rows.append("NO-OP MU10 baseline_repeat_identical=%s all_pass=%s"
                % (noop_ok, all(o for o, _ in noop_rows)))
    ok = ok and noop_ok
    m1 = run_mutants()
    m2 = run_mutants()
    ok = ok and m1 == m2
    for k in MUTANT_ORDER:
        rows.append("%s target_gate=%s" % (k, m1[k]))
        ok = ok and m1[k] is False
    inproc = terrain.suite_digest()
    sub = subprocess.run([sys.executable, "-u", "-c",
                          "import sys; sys.path.insert(0, %r); from sim import terrain; "
                          "print(terrain.suite_digest())" % ROOT],
                         capture_output=True, text=True)
    ext = sub.stdout.strip()
    restored = (terrain.MASK_SET[5] == 0x4 and terrain.RI[8][0] == 0 and
                terrain.RI[6][0] == 2 and terrain.RI[2][:3] == (2, 2, 2) and
                terrain.remap_issue is orig and terrain._stored_order(5) == 9)
    noop2 = (ext == inproc == pre and restored)
    rows.append("NO-OP MU11 fresh_process_digest=%s in_process_after_mutants=%s "
                "baseline_digest=%s equal=%s globals_restored=%s"
                % (ext, inproc, pre, noop2, restored))
    ok = ok and noop2
    dig = suite_digest(rows)
    runline = ((("RUN PASS %d mutants, NO-OP MU10 MU11" if ok else "RUN FAIL")
                % len(MUTANT_ORDER)) + "  digest %s" % dig)
    out = rows + ["digest %s" % dig, runline]
    with open(os.path.join(ROOT, "evidence", "b47_mutate.txt"), "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

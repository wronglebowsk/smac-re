#!/usr/bin/env python3
"""B46 discriminating-assertion harness (Tier B: no V claims, so no NAMED
mutant is required; this proves the one negative assertion in G6 bites).
  MU1: swap SCENARIO's target to rival MAPMENU -> gate_g6 must fail.
  NO-OP: unmodified router -> gate_g6 stays PASS.
Run: python3 scripts/b46_mutate.py  -> prints PASS / FAIL + digest.
"""
import hashlib, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from sim import ui


def run(route):
    panes = ui.load_panes()
    byid = {p["id"]: p for p in panes}
    old = ui.MENU_TARGETS["SCENARIO"]
    ui.MENU_TARGETS["SCENARIO"] = route
    try:
        ok, rows = ui.gate_g6(byid)
    finally:
        ui.MENU_TARGETS["SCENARIO"] = old
    return ok, rows


def main():
    rows = []
    base_ok, base_rows = run("SCENARIOMENU")
    noop_ok, noop_rows = run("SCENARIOMENU")
    mu_ok, mu_rows = run("MAPMENU")
    m1 = base_ok is True and mu_ok is False
    m2 = noop_rows == base_rows and noop_ok == base_ok
    rows.append("baseline ok=%s" % base_ok)
    rows.append("NO-OP equal=%s ok=%s" % (m2, noop_ok))
    rows.append("MU1 SCENARIO->MAPMENU ok=%s (gate must fail)" % mu_ok)
    rows.append("MU1 row: %s" % mu_rows[-1])
    digest = hashlib.sha256("\n".join(rows).encode()).hexdigest()[:16]
    ok = m1 and m2 and base_ok is True
    with open(os.path.join(ROOT, "evidence", "b46_mutate.txt"), "w") as f:
        f.write("\n".join(rows) + "\ndigest %s\n" % digest)
    print("\n".join(rows))
    print(("PASS B46-mutate" if ok else "FAIL B46-mutate") +
          "  2/2 gates  digest %s" % digest)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

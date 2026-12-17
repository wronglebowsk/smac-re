"""B109 diplomacy state machine - executable contact/war/peace/pact transition table
from the diplo law bytes (FUN_00551a20) plus the B57 AI diplomatic choice.

Gates read the law-byte dump, recorded evidence vectors and the B57 run; no box,
no /proc, no gdb, no game-binary load.

  python3 -u -m sim.diplo2  -> PASS B109: <n>/<n> gates  digest <hex16>
"""
import contextlib
import hashlib
import io
import os
import re

from sim import aidiplo as AD
from sim import diplo as D
from sim import diplo2core as X
from sim import expelhost as EH
from sim import relations as R
from sim import treaty as T

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence")
OUT = os.path.join(EVID, "b109_diplo2.txt")

WINDOW_DIGEST = "b20f5818dee2d861"
TABLE_DIGEST = "dfa17ce451cf8b29"
HIST_PIN = "NONE=40 TRUCE=12 WAR=12"
B57_DIGEST = "e309f628c0c0e92a"
B44_DIGEST = "4c5edb1a92011258"
REGRESS = {"b36": "b20f5818dee2d861", "b51": "5ead80dcdc5f76f7",
           "b57": "e309f628c0c0e92a"}
STATES_PIN = ("NONE", "CONTACT", "TRUCE", "TREATY", "PACT", "WAR")
ACTIONS_PIN = ("contact", "truce", "treaty", "pact", "vendetta")
REPS_PIN = {"NONE": 0x0, "CONTACT": 0x8, "TRUCE": 0x4, "TREATY": 0x2,
            "PACT": 0x3, "WAR": 0x80000118}

_CACHE = {}


def _line(ok, gid, text):
    return "%s %s %s" % ("ok  " if ok else "BAD ", gid, text)


def _prog():
    if "prog" not in _CACHE:
        ins = R.load()
        win = R.window(ins, R.FN_START, R.FN_END)
        prog, stores = R.extract_program(win)
        _CACHE["prog"] = (ins, win, prog, stores)
    return _CACHE["prog"]


def table_exec_byte(pre, mask):
    _ins, _win, prog, _st = _prog()
    ab, ba, _eff = R.run_program(prog, pre, pre, mask)
    return ab, ba


def table_exec_model(pre, mask):
    s = R.Relations(human=-1)
    s.w[(0, 1)] = s.w[(1, 0)] = pre
    ab = s.set(0, 1, mask)
    return ab, s.get(1, 0)


def mask_of(action):
    return R.ACTIONS[action]


def _table():
    return X.build_table(table_exec_byte, table_exec_model, mask_of)


def _capture(fn):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = fn()
    return rc, buf.getvalue()


def _pass_digest(txt, tag):
    m = re.search(r"PASS %s: \d+/\d+ gates\s+digest ([0-9a-f]{16})" % tag, txt)
    return m.group(1) if m else None


def gate_g0():
    ins, win, prog, stores = _prog()
    wd = R.sha16(win)
    wd2 = R.sha16(R.window(R.load(), R.FN_START, R.FN_END))
    preds = [b["pred"] for b in prog]
    ops = [(a, k, i) for a, _p, k, i in R.flatten(prog)]
    pins = (wd == WINDOW_DIGEST and wd == wd2 and len(win) == 161 and stores == 8
            and preds == [0x7, 0x1, 0x10, 0x17, 0x1F, None]
            and ops == R.OPS_PINNED and len(ops) == 10
            and D.A_OFF == 0x94D448 and D.B_OFF == 0x94D468
            and D.CELL_OFF == 0x94D4C8 and D.ACTIONS == R.ACTIONS
            and R.WAR_SET == 0x80000108 and R.UPGRADE == 0x2
            and T.ARM_CELL_VALUE == 0x32
            and X.STATES == STATES_PIN and X.ACTIONS == ACTIONS_PIN
            and X.REPS == REPS_PIN)
    return pins, [
        "    window FUN_00551a20 %d insns stores %d digest %s (2nd %s) preds %s "
        "ops %d" % (len(win), stores, wd, wd2, preds, len(ops)),
        _line(pins, "G0", "pins: law-byte window 161 insns / 8 stores / digest "
              "%s / blocks 0x7,1,0x10,0x17,0x1f,ANY / 10-op table == OPS_PINNED; "
              "A/B/cell offsets, ACTIONS, WAR_SET 0x80000108, UPGRADE 2, lease cell "
              "0x32; 6 states / 5 actions / representative words pinned"
              % WINDOW_DIGEST),
    ]


def gate_g1():
    rows = _table()
    tlines = X.table_lines(rows)
    td = hashlib.sha256("\n".join(tlines).encode()).hexdigest()[:16]
    disagree = sum(1 for r in rows if not (r[4] == r[6] and r[5] == r[7]))
    sym = sum(1 for r in rows if r[4] == r[5] and r[6] == r[7])
    laws = True
    for r in rows:
        st, act, pre, m, wb, wba, wm, wma, nst = r
        if m != R.ACTIONS[act]:
            laws = False
        for w in (wb, wba, wm, wma):
            if (w & R.AT_WAR) and (w & R.WAR_SET) != R.WAR_SET:
                laws = False
            if act in X.PEACE and (w & R.AT_WAR):
                laws = False
        for w in (wb, wba):
            if X.state_of(w) == "PACT" and not (w & R.TREATY):
                laws = False
        for w in (wm, wma):
            if X.state_of(w) == "PACT" and not (w & R.TREATY):
                laws = False
        if (wb & 0x1F) != (wba & 0x1F):
            laws = False
    rec = D.parse_b36()
    okrec = 0
    for (i, a, b, name, pre, mask, post, ladder) in rec:
        wb, wba = table_exec_byte(pre, mask)
        wm, wma = table_exec_model(pre, mask)
        if wb == post == wm and wb == wba:
            okrec += 1
    ok = (len(rows) == 30 and disagree == 0 and sym == 30 and laws
          and len(rec) == 16 and okrec == 16 and td == TABLE_DIGEST)
    out = ["    transition table (6 states x 5 actions):"] + ["    " + l for l in tlines]
    out += ["    table digest %s pinned %s; disagreements %d; recorded 16-event "
            "re-execution %d/16" % (td, TABLE_DIGEST, disagree, okrec),
            _line(ok, "G1", "30/30 table rows agree between the dump-extracted writer "
                  "program and Relations.set (symmetric both ways), digest %s; every "
                  "row obeys ACTIONS / WAR_SET / pact=>treaty / peace clears AT_WAR; "
                  "all 16 recorded B36 transcript events re-execute to the recorded "
                  "post word" % TABLE_DIGEST)]
    return ok, out


def gate_g2():
    highs = [0x0, 0x8, 0x100, 0x8000, 0x10000, 0x100000, 0x800000, 0x4000000,
             0x80000000, 0x80000108]
    n = bad = 0
    for hi in highs:
        for low in range(256):
            w = hi | low
            st = X.state_of(w)
            if w & R.AT_WAR:
                want = "WAR"
            else:
                ld = R.Relations.ladder(w)
                want = ({R.PACT: "PACT", R.TREATY: "TREATY",
                         R.TRUCE: "TRUCE"}.get(ld)
                        or ("CONTACT" if w & R.COMMLINK else "NONE"))
            n += 1
            if st != want:
                bad += 1
    cb = cls_bad = 0
    for cur in range(256):
        ld = R.Relations.ladder(cur)
        for want in (R.PACT, R.TREATY, R.TRUCE):
            cb += 1
            exp = True if ld is None else bool(ld & want)
            if R.Relations.classify(cur, want) != exp:
                cls_bad += 1
    cb2 = dir_bad = 0
    for cur in range(256):
        st = X.state_of(cur)
        if st in ("PACT", "TREATY", "TRUCE"):
            bit = {"PACT": R.PACT, "TREATY": R.TREATY, "TRUCE": R.TRUCE}[st]
            for want in (R.PACT, R.TREATY, R.TRUCE):
                cb2 += 1
                if R.Relations.classify(cur, want) != (want == bit):
                    dir_bad += 1
        elif st in ("NONE", "CONTACT"):
            for want in (R.PACT, R.TREATY, R.TRUCE):
                cb2 += 1
                if R.Relations.classify(cur, want) is not True:
                    dir_bad += 1
    rows = _table()
    keys = [(r[0], r[1]) for r in rows]
    total = (len(keys) == 30 and len(set(keys)) == 30
             and set(k[0] for k in keys) == set(X.STATES)
             and set(k[1] for k in keys) == set(X.ACTIONS))
    pact_bad = sum(1 for r in rows if r[8] == "PACT" and not (r[4] & R.TREATY))
    peace_war = sum(1 for r in rows if r[1] in X.PEACE and r[8] == "WAR")
    det = all(X.build_table(table_exec_byte, table_exec_model, mask_of)[i][8]
              == rows[i][8] for i in range(30))
    ok = (bad == 0 and cls_bad == 0 and dir_bad == 0 and cb2 > 0 and total
          and pact_bad == 0 and peace_war == 0 and det and n == 2560 and cb == 768)
    return ok, [
        "    classifier %d words 0 mismatches=%s; classify %d (cur,want) pairs "
        "0 disagreements=%s; table keys total %s; PACT-without-treaty rows %d; "
        "peace-action rows ending WAR %d; deterministic %s"
        % (n, bad == 0, cb, cls_bad == 0, total, pact_bad, peace_war, det),
        _line(ok, "G2", "state_of agrees with B36's ordered classifier (WAR > PACT > "
              "TREATY > TRUCE > CONTACT > NONE) on 2560 words and 768 classify pairs; "
              "table is total/deterministic; PACT rows always carry the treaty bit; "
              "no peace action ever ends in WAR"),
    ]


def gate_g3():
    d = D.Diplomacy(human=3)
    m = X.Diplomacy2(d)
    rec = D.parse_b36()
    tbl = {(r[0], r[1]): r[8] for r in _table()}
    ok = 0
    rows = []
    for (i, a, b, name, pre, mask, post, ladder) in rec:
        before = d.A[a][b]
        st_pre, st_post = m.apply(a, b, name)
        got = d.A[a][b]
        mirror = d.A[b][a]
        good = (before == pre and got == post and mirror == post
                and st_pre == X.state_of(pre) and st_post == X.state_of(post)
                and st_post == tbl.get((st_pre, name)))
        sym = (got & 0x1F) == (mirror & 0x1F)
        full_sym = got == mirror
        ok += 1 if (good and sym and full_sym) else 0
        rows.append((i, a, b, name, st_pre, st_post, got))
    untouched = all(M[a][b] == 0 for M in (d.A, d.B, d.C)
                    for (a, b) in ((5, 6), (6, 5)))
    okg = (ok == 16 and len(rec) == 16 and untouched)
    out = ["    B36 transcript through Diplomacy2:"] + [
        "    %2d (%d,%d) %-8s %s -> %s word 0x%x" % r for r in rows]
    out += [_line(okg, "G3", "all 16 recorded B36 events replay through "
                 "Diplomacy2.apply: recorded pre word, recorded post word both "
                 "directions, (pre_state, post_state) equals the table row, low "
                 "status bits symmetric every step, untouched pair (5,6) zero")]
    return okg, out


def gate_g4():
    d = D.Diplomacy(human=3)
    m = X.Diplomacy2(d)
    m.apply(1, 2, "pact")
    w, c, st = X.lease_transition(d, 1, 2)
    lease_mid = all(w[i] == 0x43 and c[i] == 50 - i and (w[i] & 0x40)
                    for i in range(50))
    lease_ok = (len(w) == 51 and lease_mid and w[0] == 0x43 and c[0] == 50
                and st[0] == "PACT" and w[49] == 0x43 and c[49] == 1
                and w[50] == 0x3 and c[50] == 0
                and all(s == "PACT" for s in st))
    w50 = w[50] if len(w) > 50 else -1
    c50 = c[50] if len(c) > 50 else -1
    st50 = st[50] if len(st) > 50 else "?"
    p39 = D.parse_b39()
    x = D.Diplomacy()
    x.peace_host(0, 1, 0x1)
    h1 = (x.B[0][1], x.B[1][0], x.A[0][1], x.A[1][0])
    x = D.Diplomacy()
    x.peace_host(1, 1, 0x1)
    h2 = (x.B[1][1], x.A[1][1])
    x = D.Diplomacy()
    x.peace_host(0, 1, 0x0)
    h3 = (x.B[0][1], x.B[1][0])
    x = D.Diplomacy()
    r4 = x.peace_host(0, 1, 0x2000001)
    h4 = (x.B[0][1], x.B[1][0])
    x = D.Diplomacy()
    x.peace_host(0, 1, 0x2000000)
    h5 = (x.B[0][1], x.B[1][0])
    x = D.Diplomacy()
    x.b_sym(0, 1, 0x2000)
    v1 = (x.B[0][1], x.B[1][0])
    x = D.Diplomacy()
    x.B[2][3] = x.B[3][2] = 0x2050
    x.b_sym(2, 3, 0x2020)
    v2 = (x.B[2][3], x.B[3][2])
    x = D.Diplomacy()
    x.arm_lease(0, 1, 0x40)
    v3 = (x.A[0][1], x.C[0][1], x.A[1][0], x.B[0][1])
    x = D.Diplomacy()
    x.api_b(4, 5, 0x2, 1)
    x.api_b(4, 5, 0x2, 0)
    v4 = (x.B[4][5], x.B[5][4])
    host_ok = (p39["v1"] is not None and p39["v2"] is not None
               and p39["v3"] is not None and p39["v4"] is not None
               and p39["host"] is not None and p39["h5"] is not None
               and v1 == p39["v1"] and v2 == (p39["v2"], p39["v2"])
               and v3 == (p39["v3"][0], p39["v3"][1], 0, 0)
               and v4 == (p39["v4"], p39["v4"])
               and h1[0:2] == p39["host"][0:2]
               and h1[2:4] == ((R.ACTIONS["pact"] | R.UPGRADE),) * 2
               and h2 == p39["host"][2:4] and h3 == p39["host"][4:6]
               and r4.startswith(p39["skip"] or "@") and h4 == (0, 0)
               and h5 == p39["h5"])
    tiles = {(10, 10): EH.LAND(1)}
    for k in range(8):
        tiles[(10 + EH.RING_DX[k], 10 + EH.RING_DY[k])] = EH.LAND(1)
    tiles[(11, 10)] = EH.LAND(2)
    W = EH._world([EH._unit(10, 10, 2)], tiles, ac860={0: 1})
    dd = D.Diplomacy(human=3)
    mm = X.Diplomacy2(dd)
    n = dd.expel(1, 2, W)
    u = W.units[0]
    got = ("S1", n, u["x"], u["y"], dd.B[2][1], dd.A[2][1], dd.C[2][1])
    rec40 = D.parse_b40()
    exp_ok = len(rec40) == 11 and got == rec40[0]
    est = X.state_of(dd.A[2][1])
    ok = lease_ok and host_ok and exp_ok
    return ok, [
        "    lease: arm word 0x%x cell %d state %s; t49 word 0x%x cell %d; t50 "
        "word 0x%x cell %d state %s" % (w[0], c[0], st[0], w[49], c[49], w50,
                                        c50, st50),
        "    peace host: pair B=%#x/%#x A=%#x/%#x | self %s | no-bit0 B=%#x | "
        "0x2000001 B=%#x | host_ok=%s" % (h1[0], h1[1], h1[2], h1[3], h2, h3[0],
                                          h4[0], host_ok),
        "    expel S1: got %s recorded %s state(2,1)=%s ok=%s" % (got, rec40[0]
                                                                  if rec40 else None,
                                                                  est, exp_ok),
        _line(ok, "G4", "pact+lease: 0x40 arm -> cell 50 word 0x43 state PACT, 49 "
              "ticks keep 0x40, tick 50 clears it to word 0x3 cell 0 (state PACT); "
              "peace-host pair/self/no-bit0/0x2000001/0x2000000 equals the B39 "
              "recorded vectors; B40 expel S1 equals the recorded line, A[2][1] "
              "state %s" % est),
    ]


def gate_g5():
    dr, res = AD.run()
    dig, _blob, base = AD.run_digest(dr, res)
    actors, pof, alw = dr.actors, dr.partner_of, dr.allowed
    call_order = [f for f in AD.phase_order(dr.human) if f != dr.human]
    exp = []
    for rnd in range(AD.TURNS):
        for f in call_order:
            if f not in actors:
                continue
            for (k, p) in X.ai_rows(rnd, f, actors, pof, alw):
                exp.append((rnd, f, k, p))
    trace_ok = (exp == dr.trace and len(exp) == 270)
    d2 = D.Diplomacy(human=dr.human)
    m2 = X.Diplomacy2(d2)
    idx = 0
    for rnd in range(AD.TURNS):
        while idx < len(dr.trace) and dr.trace[idx][0] == rnd:
            _r, f, kind, p = dr.trace[idx]
            idx += 1
            if kind == "lease":
                d2.arm_lease(f, p, 0x40)
            elif kind == "expel":
                d2.expel(f, p, AD.expel_fixture(f, p))
            else:
                m2.apply(f, p, kind)
        d2.tick()
    replay_eq = (idx == len(dr.trace) and d2.A == dr.d.A and d2.B == dr.d.B
                 and d2.C == dr.d.C)
    hist = {}
    for f in range(8):
        for p in range(8):
            s = X.state_of(dr.d.A[f][p])
            hist[s] = hist.get(s, 0) + 1
    hstr = " ".join("%s=%d" % (k, hist[k]) for k in X.STATES if hist.get(k))
    expc = AD.expected_counts()
    cnt_ok = all(dict(dr.counts[f]) == expc for f in actors)
    ok = (dig == B57_DIGEST == AD.ANCHOR and base == B44_DIGEST and trace_ok
          and replay_eq and hstr == HIST_PIN and cnt_ok)
    return ok, [
        "    B57 reused run: digest %s (pin %s) base %s; trace rows %d match "
        "ai_rows formula=%s; Diplomacy2 replay matrices equal=%s"
        % (dig, B57_DIGEST, base, len(exp), trace_ok, replay_eq),
        "    final state histogram: %s (pinned %s); per-actor counts equal "
        "expected=%s" % (hstr, HIST_PIN, cnt_ok),
        _line(ok, "G5", "reused B57 AI choice: run digest %s and base digest %s "
              "pinned; ai_rows re-derives all 270 trace rows; replaying the trace "
              "from a fresh Diplomacy2 with per-round ticks reproduces the B57 final "
              "A/B/C matrices; final state histogram %s; action counts equal"
              % (B57_DIGEST, B44_DIGEST, HIST_PIN)),
    ]


def gate_g6(base):
    g1, r1 = _measure_raw(base)
    g2, r2 = _measure_raw(base)
    ok = g1 == g2 and r1 == r2 and _digest(r1) == _digest(r2)
    return ok, [
        "    determinism: two in-process measurements rows equal=%s digest %s == %s"
        % (r1 == r2, _digest(r1), _digest(r2)),
        _line(ok, "G6", "determinism: two in-process runs equal rows and digest"),
    ]


def gate_g7():
    rc36, txt36 = _capture(lambda: R.accept())
    d36 = _pass_digest(txt36, "B36")
    old = os.environ.get("B51_NOEVID")
    os.environ["B51_NOEVID"] = "1"
    try:
        rc51, txt51 = _capture(lambda: D.accept())
    finally:
        if old is None:
            os.environ.pop("B51_NOEVID", None)
        else:
            os.environ["B51_NOEVID"] = old
    d51 = _pass_digest(txt51, "B51")
    dr, res = AD.run()
    d57, _b, _base = AD.run_digest(dr, res)
    ok = (rc36 == 0 and rc51 == 0 and d36 == REGRESS["b36"]
          and d51 == REGRESS["b51"] and d57 == REGRESS["b57"])
    return ok, [
        "    regress: B36 %s B51 %s B57 %s" % (d36, d51, d57),
        _line(ok, "G7", "B36/B51/B57 live re-measure unchanged after the state "
              "machine layer (%s / %s / %s)" % (REGRESS["b36"], REGRESS["b51"],
                                                REGRESS["b57"])),
    ]


HEAD = ["B109  diplomacy state machine - executable transition table from the "
        "diplo law bytes + B57 AI choice"]
DECLARED = ("DECLARED UNMODELED: the live AI attitude/choice is B57's declared "
            "policy fixture; word-B bit semantics beyond the B39 API vectors; the "
            "B36 ladder body beyond the byte program; which live event fires an "
            "expel; save/UI persistence of A/B/cell; B36's CRC/redraw globals; no "
            "box, /proc, gdb, game-binary load")


def _measure_raw(gates=None):
    if gates is None:
        base = [(n, fn) for n, fn in (("G0", gate_g0), ("G1", gate_g1),
                                     ("G2", gate_g2), ("G3", gate_g3),
                                     ("G4", gate_g4), ("G5", gate_g5),
                                     ("G7", gate_g7))]
        gates = base
    gout, rows = [], []
    for name, fn in gates:
        if name == "G6":
            ok, r = fn(base)
        else:
            ok, r = fn()
        gout.append((name, ok))
        rows.extend(r)
    return gout, rows


def measure():
    base = [("G0", gate_g0), ("G1", gate_g1), ("G2", gate_g2), ("G3", gate_g3),
            ("G4", gate_g4), ("G5", gate_g5), ("G7", gate_g7)]
    g1, r1 = _measure_raw(base)
    g6ok, g6rows = gate_g6(base)
    return g1 + [("G6", g6ok)], r1 + g6rows


def _digest(rows):
    return hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest()[:16]


GATES = ("G0", "G1", "G2", "G3", "G4", "G5", "G6", "G7")


def main(argv=None):
    g1, rows1 = measure()
    d1 = _digest(rows1)
    g2, rows2 = measure()
    d2 = _digest(rows2)
    same = (g1 == g2 and rows1 == rows2 and d1 == d2)
    gmap = dict(g1)
    n_ok = sum(1 for g in GATES if gmap.get(g))
    n_all = len(GATES)
    pass_ok = same and n_ok == n_all
    out = list(HEAD) + rows1 + [
        "DIGEST %s" % d1,
        "SECOND PASS DIGEST %s" % d2,
        ("PASS B109: %d/%d gates  digest %s" if pass_ok else
         "FAIL B109: %d/%d gates  digest %s") % (n_ok if same else 0, n_all, d1),
        DECLARED,
    ]
    if not os.environ.get("B109_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(OUT, "w") as fh:
            fh.write("\n".join(out) + "\n")
    print("\n".join(out))
    return 0 if pass_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

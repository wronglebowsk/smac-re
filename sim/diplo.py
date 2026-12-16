"""sim.diplo - rung B51: the DIPLOMACY ACTION LAYER over one stateful faction-pair model.

B36 decoded word A's status writer (FUN_00551a20); B37 the 50-tick treaty lease at 0x94d4c8;
B39 the second word B (0x94d468) and the four API entry points (0x551a20/0x551c40/0x551cf0/
0x551d70) plus the peace host guard chain; B40 the expel host FUN_0053f9f0 that writes both
words.  This rung puts those four laws in ONE `Diplomacy` object per faction pair (A, B, cell)
and exposes the action layer: status/action masks on A, symmetric 0x551c40 and one-direction
0x551d70 writes on B, lease arm through 0x551cf0 (0x40 -> cell 0x32) with the B37 tick, the
B39 peace host guard, and the B40 expel host over the shared words.

No new law is invented: constants come from sim.relations / sim.treaty / sim.relapi and each
verb delegates to its decoded law.  The accept (python3 -u -m sim.diplo) is a PARITY ORACLE
against the recorded vectors in evidence/b36_relations.txt, b37_treaty.txt, b39_relapi.txt and
b40_expelhost.txt, read at run time.  Zero box, zero /proc, zero gdb.
"""
import hashlib
import os
import re
import sys

from sim import expelhost as EH
from sim import relations as R
from sim import relapi as RA
from sim import treaty as T

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence")

A_OFF, B_OFF, CELL_OFF = 0x94D448, 0x94D468, 0x94D4C8
N = 8
ACTIONS = dict(R.ACTIONS)
LEASE_IMM = 0x32

LINES = []
FAIL = []


def gate(gid, cond, msg):
    ok = bool(cond)
    line = "%s %s %s" % ("ok  " if ok else "BAD ", gid, msg)
    LINES.append(line)
    print(line)
    if not ok:
        FAIL.append(gid)
    return ok


def say(msg=""):
    LINES.append(msg)
    print(msg)


def sha16(rows):
    h = hashlib.sha256()
    for r in rows:
        h.update(repr(r).encode("utf-8"))
    return h.hexdigest()[:16]


class Diplomacy(object):
    """One stateful faction-pair model: A[f][p] (0x94d448), B[f][p] (0x94d468), cell[f][p]
    (0x94d4c8).  Each verb calls the decoded rung's own law; the matrices are shared with the
    B40 expel host so every subsystem sees the same state."""

    def __init__(self, n=N, human=0):
        self.n = n
        self.human = human
        self.A = RA.blank(n)
        self.B = RA.blank(n)
        self.C = RA.blank(n)
        self.rel = R.Relations(n=n, human=human)

    def status(self, a, b, mask):
        """0x551a20 on pair (a,b): the B36 writer via Relations, synced to the A matrix."""
        r = self.rel
        r.w[(a, b)] = self.A[a][b]
        r.w[(b, a)] = self.A[b][a]
        w = r.set(a, b, mask)
        self.A[a][b] = w
        self.A[b][a] = r.w[(b, a)]
        return w

    def act(self, a, b, name):
        return self.status(a, b, ACTIONS[name])

    def b_sym(self, f, p, mask):
        """0x551c40: symmetric write on B; a mask carrying 0x20 clears 0x40 instead."""
        RA.api_551c40(self.B, f, p, mask)

    def api_b(self, f, p, mask, mode=1):
        """0x551d70: mode!=0 ORs the mask into B[f][p]; mode==0 ANDs its complement."""
        RA.api_551d70(self.B, f, p, mask, mode)

    def arm_lease(self, f, p, mask=0x40, mode=1):
        """0x551cf0: ORs the mask into A[f][p]; a 0x40 mask arms cell[f][p] to LEASE_IMM."""
        RA.api_551cf0(self.A, self.C, f, p, mask, mode, lease_imm=LEASE_IMM)

    def peace_host(self, f, p, arow=0x1):
        """0x523f23's guarded block: bit0 set + 0x2000000 set skips everything; a self-pair
        skips both writes; otherwise 0x551a20(f,p,0x1) and 0x551c40(f,p,0x2000)."""
        if (arow & 0x1) and (arow & 0x2000000):
            return "skipped: A-row bit0 set and 0x2000000 set"
        if f != p:
            self.status(f, p, 0x1)
            RA.api_551c40(self.B, f, p, 0x2000)
        return "ok"

    def tick(self):
        """One B37 upkeep pass over every ordered pair: each cell decrements through Lifecycle
        and clears 0x40 in A[f][p] on the tick that reaches zero.  Returns expired pairs."""
        expired = []
        for f in range(self.n):
            for p in range(self.n):
                lc = T.Lifecycle(self.A[f][p], self.C[f][p])
                prev = lc.cell
                lc.tick()
                self.A[f][p] = lc.word
                self.C[f][p] = lc.cell
                if prev == 1 and lc.cell == 0:
                    expired.append((f, p))
        return expired

    def expel(self, host, guest, W):
        """B40 host FUN_0053f9f0 over the shared A/B/cell matrices (host=arg1, guest=arg2)."""
        n, self.A, self.B, self.C = EH.expel_host(W, host, guest, A=self.A, B=self.B,
                                                  cell=self.C)
        return n

    def snap(self):
        return (tuple(tuple(r) for r in self.A), tuple(tuple(r) for r in self.B),
                tuple(tuple(r) for r in self.C))


# --------------------------------------------------------------------------- recorded-vector readers

def parse_b36():
    txt = open(os.path.join(EVID, "b36_relations.txt")).read()
    rx = re.compile(r"^\s*(\d+)\s+\((\d+),(\d+)\)\s+(\w+)\s+0x([0-9a-f]+)\s+"
                    r"--0x([0-9a-f]+)-->\s+0x([0-9a-f]+)\s+ladder=(\S+)", re.M)
    return [(int(m.group(1)), int(m.group(2)), int(m.group(3)), m.group(4),
             int(m.group(5), 16), int(m.group(6), 16), int(m.group(7), 16), m.group(8))
            for m in rx.finditer(txt)]


def parse_b37():
    txt = open(os.path.join(EVID, "b37_treaty.txt")).read()
    rx = re.compile(r"^\s*t(\d+)\s+(\S+)\s+word 0x([0-9a-f]+) cell (\d+)", re.M)
    return [(int(m.group(1)), m.group(2), int(m.group(3), 16), int(m.group(4)))
            for m in rx.finditer(txt)]


def parse_b39():
    """The B39 recorded vectors read out of evidence/b39_relapi.txt (G4 line and G5c line)."""
    t = open(os.path.join(EVID, "b39_relapi.txt")).read()
    out = {}
    m = re.search(r"551c40\(0x2000\) B\[0\]\[1\]=0x([0-9a-f]+) B\[1\]\[0\]=0x([0-9a-f]+)", t)
    out["v1"] = (int(m.group(1), 16), int(m.group(2), 16)) if m else None
    m = re.search(r"551c40\(0x2020\) on seeded 0x2050 -> B\[2\]\[3\]=0x([0-9a-f]+)", t)
    out["v2"] = int(m.group(1), 16) if m else None
    m = re.search(r"551cf0\(0x40\) A\[0\]\[1\]=0x([0-9a-f]+) cell=0x([0-9a-f]+)", t)
    out["v3"] = (int(m.group(1), 16), int(m.group(2), 16)) if m else None
    m = re.search(r"551d70 set-then-clear B\[4\]\[5\]=0x([0-9a-f]+)", t)
    out["v4"] = int(m.group(1), 16) if m else None
    m = re.search(r"pair B=0x([0-9a-f]+)/0x([0-9a-f]+) \| self-pair B=0x([0-9a-f]+)/0x([0-9a-f]+) "
                  r"\| bit0 clear B=0x([0-9a-f]+)/0x([0-9a-f]+)", t)
    out["host"] = tuple(int(m.group(k), 16) for k in range(1, 7)) if m else None
    m = re.search(r"bit0\+0x2000000 -> (\w+)", t)
    out["skip"] = m.group(1) if m else None
    m = re.search(r"0x2000000 WITHOUT bit0 B=0x([0-9a-f]+)/0x([0-9a-f]+)", t)
    out["h5"] = (int(m.group(1), 16), int(m.group(2), 16)) if m else None
    return out


def parse_b40():
    txt = open(os.path.join(EVID, "b40_expelhost.txt")).read()
    rx = re.compile(r"^\s+(S\d+\w*)\s+(\S+)\s+count=(\d+)\s+unit=\((-?\d+),(-?\d+)\)\s+"
                    r"B\[2\]\[1\]=0x([0-9a-f]+)\s+A\[2\]\[1\]=0x([0-9a-f]+)\s+cell=0x([0-9a-f]+)",
                    re.M)
    return [(m.group(1), int(m.group(3)), int(m.group(4)), int(m.group(5)),
             int(m.group(6), 16), int(m.group(7), 16), int(m.group(8), 16))
            for m in rx.finditer(txt)]


def lease_trace():
    d = Diplomacy()
    d.A[1][2] = d.A[2][1] = 0x80000108
    d.arm_lease(1, 2, 0x40)
    tr = [(0, "arm", d.A[1][2], d.C[1][2])]
    expired = []
    for t in range(1, 121):
        ev = "tick"
        if t == 30:
            d.arm_lease(1, 2, 0x40)
            ev = "arm"
        elif t == 40:
            d.status(1, 2, 0x2)
            ev = "treaty-status"
        prev = d.C[1][2]
        d.tick()
        if prev == 1 and d.C[1][2] == 0:
            expired.append(t)
        tr.append((t, ev, d.A[1][2], d.C[1][2]))
    return tr, expired


def b36_replay():
    d = Diplomacy()
    rows = []
    for (i, a, b, name, pre, mask, post, ladder) in parse_b36():
        before = d.A[a][b]
        pre_sym = before == d.A[b][a]
        got = d.act(a, b, name)
        lad = R.NAMES.get(R.Relations.ladder(got), "-")
        rows.append((i, a, b, name, pre, mask, post, got, lad,
                     d.A[a][b] == d.A[b][a], mask == ACTIONS[name],
                     before == pre, pre_sym))
    return rows


def _scn(name, W, seed=None):
    d = Diplomacy()
    if seed:
        d.A[2][1], d.B[2][1] = seed
    n = d.expel(1, 2, W)
    u = W.units[0] if W.units else None
    return (name, n, u["x"] if u else -1, u["y"] if u else -1,
            d.B[2][1], d.A[2][1], d.C[2][1])


def expel_scenarios():
    RING = list(zip(EH.RING_DX, EH.RING_DY))
    tiles = {(10, 10): EH.LAND(1)}
    for k in range(8):
        tiles[(10 + EH.RING_DX[k], 10 + EH.RING_DY[k])] = EH.LAND(1)
    tiles[(11, 10)] = EH.LAND(2)
    out = []
    out.append(_scn("S1", EH._world([EH._unit(10, 10, 2)], tiles, ac860={0: 1})))
    out.append(_scn("S2", EH._world([EH._unit(10, 10, 2)], {(10, 10): EH.LAND(1)},
                                    bases=[(40, 10, 2), (20, 10, 2)], ac860={0: 0})))
    out.append(_scn("S2b", EH._world([EH._unit(10, 10, 2)], tiles,
                                     bases=[(20, 10, 2)], ac860={0: 1})))
    out.append(_scn("S3", EH._world([EH._unit(10, 10, 2)], {(10, 10): EH.LAND(2)},
                                    bases=[(20, 10, 2)], ac860={0: 1})))
    out.append(_scn("S4", EH._world([], {})))
    out.append(_scn("S5", EH._world([EH._unit(10, 10, 2, typ=2)], {(10, 10): EH.LAND(1)},
                                    bases=[(20, 10, 2)], ac860={0: 0})))
    t6 = {(10, 10): EH.LAND(1)}
    for k in range(8):
        t6[(10 + EH.RING_DX[k], 10 + EH.RING_DY[k])] = EH.LAND(1)
    t6[(11, 10)] = EH.LAND(2, b2=3, b8=1)
    t6[(11, 11)] = EH.LAND(2)
    out.append(_scn("S6", EH._world([EH._unit(10, 10, 2)], t6, ac860={0: 1})))
    t7 = {(10, 10): EH.LAND(1)}
    for k in range(8):
        t7[(10 + EH.RING_DX[k], 10 + EH.RING_DY[k])] = EH.SEA
    t7[(11, 10)] = EH.SEA
    out.append(_scn("S7", EH._world([EH._unit(10, 10, 2)], t7, ac860={0: 1},
                                    stack={(11, 10): 1})))
    t8 = {(10, 10): EH.LAND(1)}
    for k in range(8):
        t8[(10 + EH.RING_DX[k], 10 + EH.RING_DY[k])] = EH.LAND(1)
    t8[(11, 10)] = EH.LAND(2)
    t8[(11, 11)] = EH.LAND(2)
    out.append(_scn("S8", EH._world([EH._unit(10, 10, 2)], t8, ac860={0: 1})))
    out.append(_scn("S9", EH._world([EH._unit(10, 10, 2)], {(10, 10): EH.LAND(1)},
                                    bases=[(20, 10, 2)], ac860={0: 0}), seed=(0x10, 0x40)))
    out.append(_scn("S10", EH._world([EH._unit(10, 10, 2)], {(10, 10): EH.LAND(0, b2=1)},
                                     ac860={0: 0})))
    return out


def integrated():
    d = Diplomacy()
    out = {}
    out["contact"] = d.act(1, 2, "contact")
    out["truce"] = d.act(1, 2, "truce")
    out["treaty"] = d.act(1, 2, "treaty")
    out["pact"] = d.act(1, 2, "pact")
    d.arm_lease(1, 2, 0x40)
    out["armed"] = (d.A[1][2], d.A[2][1], d.C[1][2])
    for _ in range(10):
        d.tick()
    out["t10"] = (d.A[1][2], d.C[1][2])
    r = d.peace_host(1, 2, 0x1)
    out["host"] = (r, d.A[1][2], d.A[2][1], d.B[1][2], d.B[2][1], d.C[1][2])
    tiles = {(10, 10): EH.LAND(1)}
    for k in range(8):
        tiles[(10 + EH.RING_DX[k], 10 + EH.RING_DY[k])] = EH.LAND(1)
    tiles[(11, 10)] = EH.LAND(2)
    W = EH._world([EH._unit(10, 10, 2)], tiles, ac860={0: 1})
    n = d.expel(1, 2, W)
    u = W.units[0]
    out["expel"] = (n, u["x"], u["y"], d.A[1][2], d.A[2][1], d.B[1][2], d.B[2][1],
                    d.C[1][2], d.C[2][1])
    for _ in range(40):
        d.tick()
    out["expired"] = (d.A[1][2], d.A[2][1], d.B[1][2], d.B[2][1], d.C[1][2], d.C[2][1])
    d.arm_lease(2, 3, 0x40)
    out["pair23_armed"] = (d.A[2][3], d.A[3][2], d.C[2][3])
    for _ in range(50):
        d.tick()
    out["pair23_expired"] = (d.A[2][3], d.A[3][2], d.C[2][3])
    out["final12"] = (d.A[1][2], d.A[2][1], d.B[1][2], d.B[2][1], d.C[1][2], d.C[2][1])
    out["untouched"] = (d.A[1][3], d.A[3][1], d.B[1][3], d.B[3][1], d.C[1][3], d.C[3][1])
    return out


ANCHOR = "a166da49b8da057e"


def anchors():
    return [[str(r) for r in b36_replay()],
            [str(r) for r in lease_trace()[0]],
            [str(r) for r in expel_scenarios()],
            [str((k, v)) for k, v in sorted(integrated().items())]]


def accept():
    LINES[:] = []
    FAIL[:] = []
    say("B51  diplomacy action layer - one stateful faction-pair model (A, B, lease)")

    # ---- G0 wiring pins + pair independence
    pins = (A_OFF == RA.WORD_A == 0x94D448 and B_OFF == RA.WORD_B == 0x94D468
            and CELL_OFF == RA.LEASE == 0x94D4C8 and B_OFF - A_OFF == 0x20
            and LEASE_IMM == T.ARM_CELL_VALUE == 0x32
            and ACTIONS == {"contact": 0x8, "truce": 0x4, "treaty": 0x2, "pact": 0x1,
                            "vendetta": 0x10}
            and R.PEACE_CLEAR == 0xFFEE7FAF and R.WAR_CLEAR == 0xFAEEF378
            and R.UNLOCK_CLEAR == 0xFF7FFFFF and R.UPGRADE == 0x2 and R.WAR_SET == 0x80000108
            and T.ARM_CELL_VALUE == 0x32 and T.SET_TREATY == 0x40 and T.TREATY_ON == 0x800000)
    d = Diplomacy()
    d.act(1, 2, "pact")
    d.b_sym(1, 2, 0x2)
    d.arm_lease(1, 2, 0x40)
    indep = (d.A[1][2] == 0x43 and d.B[1][2] == 0x2 and d.C[1][2] == 0x32
             and d.A[1][3] == 0 and d.B[1][3] == 0 and d.C[1][3] == 0
             and d.A[3][1] == 0 and d.B[3][1] == 0 and d.C[3][1] == 0)
    say("G0  A=0x%x B=0x%x (+0x%x) cell=0x%x actions=%s pair=(1,2) A=%#x B=%#x C=%#x"
        % (A_OFF, B_OFF, B_OFF - A_OFF, CELL_OFF,
           {k: hex(v) for k, v in sorted(ACTIONS.items())},
           d.A[1][2], d.B[1][2], d.C[1][2]))
    gate("G0", pins and indep,
         "offsets A 0x94d448 / B 0x94d468 (+0x20) / cell 0x94d4c8 and every mask constant equal "
         "the decoded modules; a write on pair (1,2) leaves (1,3)/(3,1) untouched")

    # ---- G1 B36 recorded transcript replay on A
    rec36 = parse_b36()
    rows = b36_replay()
    ok36 = 0
    for r in rows:
        good = (r[6] == r[7] == rec36[r[0]][6] and r[8] == rec36[r[0]][7]
                and r[9] and r[10] and r[11] and r[12])
        ok36 += good
    order_ok = [r[0] for r in rows] == list(range(16))
    say("G1  B36 transcript rows=%d matched=%d order=%s last=(%d,%d) %s pre 0x%x -> 0x%x "
        "ladder=%s" % (len(rows), ok36, order_ok, rows[-1][1], rows[-1][2], rows[-1][3],
                       rows[-1][4], rows[-1][7], rows[-1][8]))
    gate("G1", len(rec36) == 16 and len(rows) == 16 and ok36 == 16 and order_ok,
         "all 16 recorded B36 transcript events replayed in order through Diplomacy.act: the "
         "pre-state equals the recorded pre, post word/mask/ladder equal the recorded line and "
         "A[a][b]==A[b][a] at every step")

    # ---- G2 B39 API family + peace-host vectors (values parsed from the recorded line)
    p39 = parse_b39()
    x = Diplomacy()
    x.b_sym(0, 1, 0x2000)
    v1 = (x.B[0][1], x.B[1][0])
    x = Diplomacy()
    x.B[2][3] = x.B[3][2] = 0x2050
    x.b_sym(2, 3, 0x2020)
    v2 = (x.B[2][3], x.B[3][2])
    x = Diplomacy()
    x.arm_lease(0, 1, 0x40)
    v3 = (x.A[0][1], x.C[0][1], x.A[1][0], x.B[0][1])
    x = Diplomacy()
    x.api_b(4, 5, 0x2, 1)
    x.api_b(4, 5, 0x2, 0)
    v4 = (x.B[4][5], x.B[5][4])
    x = Diplomacy()
    r1 = x.peace_host(0, 1, 0x1)
    h1 = (x.B[0][1], x.B[1][0], x.A[0][1], x.A[1][0])
    x = Diplomacy()
    r2 = x.peace_host(1, 1, 0x1)
    h2 = (x.B[1][1], x.A[1][1])
    x = Diplomacy()
    r3 = x.peace_host(0, 1, 0x0)
    h3 = (x.B[0][1], x.B[1][0])
    x = Diplomacy()
    r4 = x.peace_host(0, 1, 0x2000001)
    h4 = (x.B[0][1], x.B[1][0])
    x = Diplomacy()
    r5 = x.peace_host(0, 1, 0x2000000)
    h5 = (x.B[0][1], x.B[1][0])
    say("G2  recorded=%s" % (p39,))
    say("G2  551c40 0x2000 -> %s | seeded 0x2050+0x2020 -> %s | 551cf0 -> A=%#x cell=%#x "
        "mirrorA=%#x B=%#x | 551d70 -> %s" % (v1, v2, v3[0], v3[1], v3[2], v3[3], v4))
    say("    host pair B=%#x/%#x A=%#x/%#x | self %s | bit0-clear B=%#x/%#x | "
        "skip(0x2000001) %s B=%#x | no-bit0 0x2000000 B=%#x"
        % (h1[0], h1[1], h1[2], h1[3], h2, h3[0], h3[1], r4, h4[0], h5[0]))
    g2 = (p39["v1"] is not None and p39["v2"] is not None and p39["v3"] is not None
          and p39["v4"] is not None and p39["host"] is not None and p39["h5"] is not None
          and v1 == p39["v1"] and v2 == (p39["v2"], p39["v2"])
          and v3 == (p39["v3"][0], p39["v3"][1], 0, 0) and v4 == (p39["v4"], p39["v4"])
          and r1 == "ok" and h1[0:2] == p39["host"][0:2] and h1[2:4] == (0x3, 0x3)
          and r2 == "ok" and h2 == p39["host"][2:4]
          and r3 == "ok" and h3 == p39["host"][4:6]
          and r4.startswith(p39["skip"] or "@") and h4 == (0, 0)
          and r5 == "ok" and h5 == p39["h5"])
    gate("G2", g2,
         "B39 recorded vectors parsed at run time and matched: 551c40 symmetric 0x2000; 0x2020 "
         "on seeded 0x2050 -> 0x2010 both ways; 551cf0(0x40) A=0x40 cell=0x32 one direction, no "
         "B; 551d70 set then mode-0 clear -> 0; peace host pair/self/bit0-clear/skip/0x2000000-"
         "without-bit0 equal the recorded table")

    # ---- G3 B37 lease lifecycle replay + recorded trace
    tr, expired = lease_trace()
    td = T.sha16(tr)
    rec37 = parse_b37()
    ok37 = sum(1 for (t, ev, wd, cell) in rec37
               if tr[t] == (t, ev, wd, cell))
    ev37 = open(os.path.join(EVID, "b37_treaty.txt")).read()
    marks37 = "a068538690fbe406" in ev37 and "expired the lease: [79]" in ev37
    say("G3  integrated lease trace rows=%d recorded=%d matched=%d expiry=%s digest=%s "
        "t29=%s t40=%s t79=%s"
        % (len(tr), len(rec37), ok37, expired, td, tr[29][2:], tr[40][2:], tr[79][2:]))
    gate("G3", len(rec37) == 6 and ok37 == 6 and expired == [79]
         and td == "a068538690fbe406" and marks37 and tr[40][3] == 39
         and not (tr[40][2] & T.SET_TREATY) and tr[29][3] == 21 and tr[30][3] == 49,
         "B37 recorded trace replayed through Diplomacy (arm t0, rearm t30, status t40): "
         "t29 cell 21, t30 49, t40 39 + 0x40 cleared, expiry [79], trace digest a068538690fbe406")

    # ---- G4 B40 expel-host scenarios over the shared words
    rec40 = parse_b40()
    mine40 = expel_scenarios()
    ok40 = sum(1 for got, want in zip(mine40, rec40)
               if (got[0] == want[0] and got[1:] == want[1:]))
    say("G4  B40 expel scenarios rows=%d recorded=%d matched=%d S1=%s S9=%s S10=%s"
        % (len(mine40), len(rec40), ok40, mine40[0], mine40[9], mine40[10]))
    gate("G4", len(rec40) == 11 and len(mine40) == 11 and ok40 == 11,
         "all 11 recorded B40 expel scenarios reproduce through Diplomacy.expel (counts, unit "
         "positions, B[2][1], A[2][1], cell[2][1]): S9 seeds 0x40/0x10 -> 0x42/0x100010, cell 0")

    # ---- G5 integrated cross-law sequence on one stateful model
    it = integrated()
    want = {
        "contact": 0x8, "truce": 0xC, "treaty": 0xE, "pact": 0xF,
        "armed": (0x4F, 0xF, 50),
        "t10": (0x4F, 40),
        "host": ("ok", 0xF, 0xF, 0x2000, 0x2000, 40),
        "expel": (1, 11, 10, 0xF, 0x10000F, 0x2000, 0x2002, 40, 0),
        "expired": (0xF, 0x10000F, 0x2000, 0x2002, 0, 0),
        "pair23_armed": (0x40, 0, 50),
        "pair23_expired": (0, 0, 0),
        "final12": (0xF, 0x10000F, 0x2000, 0x2002, 0, 0),
        "untouched": (0, 0, 0, 0, 0, 0),
    }
    bad5 = [k for k in want if it.get(k) != want[k]]
    say("G5  integrated: ladder 0x%x/0x%x/0x%x/0x%x armed %s t10 %s host %s"
        % (it["contact"], it["truce"], it["treaty"], it["pact"], it["armed"], it["t10"],
           it["host"]))
    say("    expel=%s expired=%s pair23=%s->%s final12=%s untouched=%s bad=%s"
        % (it["expel"], it["expired"], it["pair23_armed"], it["pair23_expired"],
           it["final12"], it["untouched"], bad5))
    gate("G5", not bad5,
         "one stateful model: ladder 0x8->0xc->0xe->0xf, lease arm 50 + 10 ticks (cell 40), peace "
         "host clears 0x40 keeps cell+sets B 0x2000, expel ORs B 0x2002 / A 0x100000, 40 more "
         "ticks expire cell, second pair lease expires to 0, pair (1,3) untouched")

    # ---- G6 anchors twice + evidence text markers
    a1 = anchors()
    a2 = anchors()
    da, db = sha16(a1), sha16(a2)
    markers = (len(rec36) == 16 and len(rec37) == 6 and len(rec40) == 11
               and all(p39[k] is not None for k in ("v1", "v2", "v3", "v4", "host", "h5"))
               and marks37
               and "transcript: 16 events" in open(os.path.join(EVID, "b36_relations.txt")).read()
               and "S10 owner-nibble" in open(os.path.join(EVID, "b40_expelhost.txt")).read())
    say("G6  anchors digest %s / %s pinned=%s markers=%s" % (da, db, ANCHOR, markers))
    gate("G6", da == db and da == ANCHOR and markers,
         "replay anchors digest %s reproduced on a second fresh replay (pinned %s) and every "
         "compared vector is present in its recorded evidence file" % (da, ANCHOR))

    dig = hashlib.sha256("\n".join(LINES).encode("utf-8")).hexdigest()[:16]
    gate_lines = [l for l in LINES if l.startswith(("ok  ", "BAD "))]
    n_all = len(gate_lines)
    n_ok = sum(1 for l in gate_lines if l.startswith("ok  "))
    if FAIL:
        code = "FAIL B51: %d/%d gates  red=%s  digest %s" % (n_ok, n_all,
                                                             sorted(set(FAIL)), dig)
        LINES.append(code)
        print(code)
        return 1
    code = "PASS B51: %d/%d gates  digest %s" % (n_ok, n_all, dig)
    LINES.append(code)
    print(code)
    out = os.path.join(EVID, "b51_diplo.txt")
    if not os.environ.get("B51_NOEVID"):
        open(out, "w").write("\n".join(LINES) + "\n")
    return 0


def main(argv=None):
    return accept()


if __name__ == "__main__":
    sys.exit(main())

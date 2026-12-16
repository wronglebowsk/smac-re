#!/usr/bin/env python3
"""B42 research slice. Laws (ghidra_out/shard_015.c): FUN_005a6cd0 known-gate :20154-20171,
FUN_005a6d40 depth :20174-20192, FUN_005a6d90 4 rate ints :20194, FUN_005aa030 chooser
:22025 (loop < 0x59 at :22045), FUN_005aa260 rate-4 accessor :22117, FUN_005aaa20 completion
consumer :22415.  Parity oracle: evidence/m90tech1.gdblog + m90tech2.gdblog (M90, Session 141).
Table map: live index = alpha TECHNOLOGY index - 1 (row 0 Biogenetics dropped; session-141
live-name anchors).  See BUILD_SPINE.md section B42 for the UNMODELED list.

  python3 -u -m sim.research      # writes evidence/b42_research.txt, prints PASS B42: 7/7

Zero box, zero /proc, zero gdb.  One named mutant per gate in scripts/b42_mutate.py.
"""
import hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence")
LOOP_HI, CAND_HI = 0x59, 0x58            # chooser loop bound / known-gate range bound
SHA_ALPHA, SHA_T1, SHA_T2 = ("bac04f33eb692085", "01dd50ac3d05d9d1", "8474e93889a532ac")
LIVE_NAMES = {10: "Alloys", 13: "Surface", 25: "SingMec", 26: "ConSing", 36: "Integ", 45: "IndAuto"}
PICKS = [(74, 4, 22), (74, 5, 22), (77, 5, 36), (77, 7, 32), (79, 2, 32), (79, 6, 13)]
CONS = [(74, 4, 5), (77, 7, 48), (79, 2, 36), (79, 6, 32)]   # (round, faction, completed index)
OK, FAIL, LINES = [], [], []

def resolve(nm, alpha):                    # prereq name -> live index ('None'->-1, 'Disable'->-2)
    if nm == "None": return -1
    if nm == "Disable": return -2
    for i, f in enumerate(alpha):
        if f[1] == nm: return i - 1
    raise ValueError("unresolved prereq " + nm)

def load_rows():
    alpha = [e["fields"] for e in json.load(open(os.path.join(ROOT, "data", "alpha.json")))["TECHNOLOGY"]]
    rows = [{"live": i - 1, "name": f[0], "pfx": f[1], "rates": [int(x) for x in f[2:6]],
             "p1": resolve(f[6], alpha), "p2": resolve(f[7], alpha), "bits": f[8]}
            for i, f in enumerate(alpha) if i >= 1]
    return alpha, rows

def known(rows, mask, t, fac):             # FUN_005a6cd0 verbatim
    if fac <= 0: return False
    if t == -1: return True
    if -1 < t < CAND_HI and t < len(rows):
        if rows[t]["p1"] > -2 and (rows[t]["p2"] > -2 or rows[t]["p1"] == -1):
            return bool((mask.get(t, 0) >> (fac & 31)) & 1)
    return False

def elig(rows, mask, i, fac):              # chooser candidate gate (shard_015.c:22045-22082)
    if fac <= 0 or not (0 <= i < min(LOOP_HI, len(rows))): return False
    p1, p2 = rows[i]["p1"], rows[i]["p2"]
    if not (p1 > -2 and p2 > -2): return False
    if p1 != -1:
        if not (-1 < p1 < CAND_HI): return False
        if not (rows[p1]["p1"] > -2 and (rows[p1]["p2"] > -2 or rows[p1]["p1"] == -1)): return False
        if not ((mask.get(p1, 0) >> (fac & 31)) & 1): return False
    return known(rows, mask, p2, fac)

def depth(rows, t, d):                     # FUN_005a6d40 verbatim
    if -1 < t < LOOP_HI and t < len(rows):
        return max(depth(rows, rows[t]["p1"], d + 1), depth(rows, rows[t]["p2"], d + 1))
    return d

def rescale(s, d):                         # chooser 0x200-bit rescale: score = (score<<8)/d
    return (s << 8) // d

def choose(rows, fac, mask, score, rnd, flag200=0, human_mask=0, labs=0, current=-1, human=None):
    best, bi = -999, -1
    for i in range(min(LOOP_HI, len(rows))):
        if not elig(rows, mask, i, fac): continue
        s = score(i, fac)
        if flag200 & 0x200:
            if (human_mask >> fac & 1) and labs and i == current: return i
            d = max(depth(rows, rows[i]["p1"], 1), depth(rows, rows[i]["p2"], 1))
            s = rescale(s, d) if d else s
        if (human_mask >> fac) & 1:            # DAT_00985b10 bit: FUN_00625af1 leg (UNMODELED)
            if human is None:
                raise ValueError("human chooser leg FUN_00625af1 UNMODELED (fac %d)" % fac)
            roll = human(s + 1)
        else:
            roll = (rnd() % (s + 1)) if s >= 1 else 0
        if roll > best: best, bi = roll, i
    return bi

def discover_round(start, cum0, rate, income):   # first round whose cumulative labs >= rate
    need = rate - cum0
    if need <= 0: return start
    if income <= 0: return None
    return start + (need - 1) // income

def ledger(start, cum0, rate, income):           # iterative round-by-round oracle
    if rate - cum0 <= 0: return start
    if income <= 0: return None
    r, cum = start, cum0
    while True:
        cum += income
        if cum >= rate: return r
        r += 1

def parse(path):
    out = []
    for ln, line in enumerate(open(path), 1):
        m = re.match(r"(ENT|A030|TECH|CHR|ST|RB|CONS|CTRL) n=(\d+)\s(.*)", line)
        if m: out.append((m.group(1), int(m.group(2)), dict(re.findall(r"(\w+)=(-?\w+)", m.group(3))), ln))
    return out

def closure(rows, i, acc=None):                  # transitive prereqs of live tech i
    acc = set() if acc is None else acc
    for p in (rows[i]["p1"], rows[i]["p2"]):
        if p >= 0 and p not in acc:
            acc.add(p); closure(rows, p, acc)
    return acc

def sha16(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]

def gate(gid, ok, msg):
    line = "%s %s %s" % ("ok  " if ok else "BAD ", gid, msg)
    LINES.append(line)
    (OK if ok else FAIL).append(gid)

def run_gate(gid, fn):
    try:
        gate(gid, True, fn())
    except AssertionError as e:
        gate(gid, False, "assert: %s" % e)
    except Exception as e:
        gate(gid, False, "%s: %s" % (type(e).__name__, e))

# --- gates ---
def g0():
    alpha, rows = load_rows()
    assert len(alpha) == 89 and len(rows) == 88 and LOOP_HI == 0x59 and CAND_HI == 0x58, "row/bounds"
    a = sha16(os.path.join(ROOT, "data/alpha.json"))
    t1 = sha16(os.path.join(EVID, "m90tech1.gdblog"))
    t2 = sha16(os.path.join(EVID, "m90tech2.gdblog"))
    assert (a, t1, t2) == (SHA_ALPHA, SHA_T1, SHA_T2), "pins %s %s %s" % (a, t1, t2)
    rows2 = load_rows()[1]
    d1 = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()[:16]
    d2 = hashlib.sha256(json.dumps(rows2, sort_keys=True).encode()).hexdigest()[:16]
    assert d1 == d2, "second decode digest %s != %s" % (d1, d2)
    return "89 alpha rows / 88 live (alpha-1); sha alpha %s traces %s/%s; two decodes digest %s" % (a, t1, t2, d1)

def g1():
    alpha, rows = load_rows()
    for live, pfx in sorted(LIVE_NAMES.items()):
        assert alpha[live + 1][1] == pfx, "live %d name" % live
    dis = sum(1 for f in alpha[1:] if f[6] == "Disable" or f[7] == "Disable")
    assert dis == 12, "Disable rows %d" % dis
    al = [r for r in rows if r["pfx"] == "Alloys"][0]
    assert al["live"] == 10 and al["p1"] == 11 and al["p2"] == 45, "Alloys prereqs"
    assert alpha[11][6] == "Subat" and alpha[11][7] == "IndAuto"
    return "6/6 live names = alpha-1 (10 Alloys..45 IndAuto); 12 Disable rows; live 10 Alloys p=(Subat 11, IndAuto 45)"

def g2():
    alpha, rows = load_rows()
    for rnd, fac, pick in PICKS:
        kn = closure(rows, pick) | {k for (r, f, k) in CONS if f == fac}
        m = {t: 1 << fac for t in kn}
        assert elig(rows, m, pick, fac), "recorded pick (%d,%d) ineligible" % (fac, pick)
        if rows[pick]["p1"] >= 0:
            m2 = dict(m); m2[rows[pick]["p1"]] = 0
            assert not elig(rows, m2, pick, fac), "p1-drop still eligible"
        if rows[pick]["p2"] >= 0:
            m3 = dict(m); m3[rows[pick]["p2"]] = 0
            assert not elig(rows, m3, pick, fac), "p2-drop still eligible"
        assert not elig(rows, {t: 1 for t in kn}, pick, 0), "fac 0 eligible"
    leaf = [r for r in rows if r["p1"] == -1 and r["p2"] == -1]
    eln = [r["live"] for r in rows if elig(rows, {}, r["live"], 1)]
    assert leaf and eln == [0, 1, 2, 3, 4, 5], "empty-mask eligibles %s (leaves %d)" % (eln, len(leaf))
    assert not elig(rows, {t: 1 for t in range(0x57)}, CAND_HI, 1), "slot 0x58"
    assert not elig(rows, {}, -1, 1) and not elig(rows, {}, 0x59, 1), "index range"
    return "6 recorded picks eligible under recorded known-facts; p1/p2 bit-drop, fac0 and out-of-range red; %d leaves always-known" % len(leaf)

def g3():
    alpha, rows = load_rows()
    leaf = [r for r in rows if r["p1"] == -1 and r["p2"] == -1][0]
    assert depth(rows, leaf["live"], 1) == 2 and depth(rows, -1, 1) == 1, "depth"
    grav = [r for r in rows if r["pfx"] == "AGrav"][0]
    d3 = max(depth(rows, grav["p1"], 1), depth(rows, grav["p2"], 1))
    assert d3 == 14 and rescale(255, d3) == 4662, "AGrav d=%d rescale=%d" % (d3, rescale(255, d3))
    mini = [{"live": 0, "p1": 1, "p2": 1, "rates": [0, 0, 0, 0]},
            {"live": 1, "p1": -1, "p2": -1, "rates": [0, 0, 0, 0]},
            {"live": 2, "p1": -1, "p2": -1, "rates": [0, 0, 0, 0]}]
    mask = {0: 2, 1: 2, 2: 2}
    assert rescale(255, 2) == 32640 and rescale(255, 1) == 65280 and rescale(7, 3) == 597, "rescale shape"
    assert depth(mini, mini[0]["p1"], 1) == 2 and depth(mini, mini[1]["p1"], 1) == 1, "mini depths"
    vals = iter([100, 40000, 0])
    got200 = choose(mini, 1, mask, lambda i, f: 255, lambda: next(vals), flag200=0x200)
    vals = iter([100, 40000, 0])
    got0 = choose(mini, 1, mask, lambda i, f: 255, lambda: next(vals))
    assert got0 == 0 and got200 == 1, "rescale choose unscaled=%s rescaled=%s" % (got0, got200)
    return "depth leaf=2 AGrav d=14 rescale(255,14)=4662; shape (255,2)=32640 (255,1)=65280 (7,3)=597 floor; mini depths 2/1; unscaled->0 rescaled->1"

def g4():
    alpha, rows = load_rows()
    allmask = {t: 2 for t in range(0x57)}
    two = [r["live"] for r in rows if elig(rows, {t: 2 for t in closure(rows, r["live"])}, r["live"], 1)][:2]
    assert choose(rows, 1, allmask, lambda i, f: 1, lambda: 0) == two[0] == 0, "first-max"
    assert choose(rows, 0, allmask, lambda i, f: 1, lambda: 0) == -1, "fac0 -1"
    assert choose(rows, 1, allmask, lambda i, f: 5, lambda: 0, flag200=0x200,
                  human_mask=2, labs=3, current=two[1], human=lambda n: 0) == two[1], "0x200 continuation"
    try:
        choose(rows, 1, allmask, lambda i, f: 1, lambda: 0, human_mask=2)
        raise AssertionError("human faction fell through to the _rand leg")
    except ValueError:
        pass
    assert choose(rows, 1, allmask, lambda i, f: 1, lambda: 0, human_mask=2, human=lambda n: 1) == 0
    return "ties keep first index %d; fac 0 -> -1; 0x200 human+labs short-circuit %d; human leg refused without callback (FUN_00625af1 UNMODELED)" % (two[0], two[1])

def g5():
    n = 0
    for rate in range(1, 10):
        for inc in range(0, 4):
            for cum0 in range(0, 10):
                got, exp = discover_round(10, cum0, rate, inc), ledger(10, cum0, rate, inc)
                assert got == exp, "(%d,%d,%d) %s != %s" % (rate, inc, cum0, got, exp)
                n += 1
    assert discover_round(10, 0, 6, 2) == 12 and discover_round(10, 0, 5, 2) == 12
    assert discover_round(10, 5, 5, 2) == 10 and discover_round(10, 0, 5, 0) is None
    return "%d (rate,income,cum0) combos formula==round-ledger oracle; 6@2->12 5@2->12 need0->10 income0->None" % n

def g6():
    alpha, rows = load_rows()
    ev1 = parse(os.path.join(EVID, "m90tech1.gdblog"))
    ev2 = parse(os.path.join(EVID, "m90tech2.gdblog"))
    per, seen = {}, []
    for tag, evs in (("t1", ev1), ("t2", ev2)):
        for kind, n, kv, ln in evs:
            per.setdefault((tag, n), {})[kind] = kv
    for (tag, n), d in sorted(per.items()):
        if "TECH" not in d: continue
        idxs = {d["TECH"]["idx"], d["CHR"]["eax"], d["CHR"]["idx_from_5aa030"], d["ST"]["val"],
                d["ST"]["chr"], d["ST"]["idx"], d["RB"]["mem"]}
        facs = {d["ENT"]["fac"], d["CHR"]["fac"], d["ST"]["fac"], d["A030"]["arg1"]}
        assert len(idxs) == 1 and len(facs) == 1, "pick %s disagreement %s/%s" % (n, idxs, facs)
        rr = {d["ENT"]["round"], d["TECH"]["round"], d["ST"]["round"]}
        assert len(rr) == 1, "pick %s round %s" % (n, rr)
        seen.append((int(d["ENT"]["round"]), int(d["ENT"]["fac"]), int(d["TECH"]["idx"])))
    assert len(seen) == 6 and set(seen) == set(PICKS), "picks %s" % sorted(seen)
    t2ev = ev2 + ev1
    cmap = {(r, f): k for (r, f, k) in CONS}
    pairs = 0
    for i, (kind, n, kv, ln) in enumerate(t2ev):
        if kind == "CONS":
            nxt = [e for e in t2ev[i + 1:] if e[0] == "ENT"][0]
            assert nxt[2]["fac"] == kv["band"] and nxt[2]["round"] == kv["round"], "same-round law line %d" % ln
            key = (int(kv["round"]), int(kv["band"]))
            assert cmap.get(key) == int(kv["kind"]), "CONS %s kind" % (key,)
            pairs += 1
    assert pairs == 4, "CONS pairs %d" % pairs
    ent_r = {int(kv["round"]) for k, n, kv, ln in t2ev if k == "ENT"}
    pick_r = {r for r, f, i in seen}
    assert pick_r == {74, 77, 79}, "pick rounds %s" % sorted(pick_r)
    ctrl_r = {int(kv["round"]) for k, n, kv, ln in t2ev if k == "CTRL"}
    assert ctrl_r - ent_r == {75, 76, 78}, "ctrl-only %s" % (ctrl_r - ent_r)
    addrs = {kv["addr"] for k, n, kv, ln in t2ev if k == "ST" and kv.get("fac") == "5"}
    assert addrs == {"0x957ba8"}, "fac5 slot addrs %s" % addrs
    names = {rows[p]["pfx"] for (_, _, p) in PICKS}
    assert names == {"AGrav", "Integ", "DigSent", "Surface"}, names
    return "6x7-way idx/fac/round agreement == recorded picks; 4 completion->pick same-round pairs; pick rounds %s only, ENT rounds %s; fac5 slot 0x957ba8; names %s" % (sorted(pick_r), sorted(ent_r), sorted(names))

def main():
    for gid, fn in (("G0", g0), ("G1", g1), ("G2", g2), ("G3", g3), ("G4", g4), ("G5", g5), ("G6", g6)):
        run_gate(gid, fn)
    dig = hashlib.sha256("\n".join(LINES).encode()).hexdigest()[:16]
    out = os.path.join(EVID, "b42_research.txt")
    prev = None
    if os.path.exists(out):
        for line in open(out):
            if line.startswith("DIGEST "):
                prev = line.split()[1]; break
    body = list(LINES) + ["DIGEST %s" % dig]
    if prev: body.append("PREVIOUS DIGEST %s" % prev)
    ok = not FAIL
    body.append("%s B42: %d/%d gates  digest %s" % ("PASS" if ok else "FAIL", len(OK), len(OK) + len(FAIL), dig))
    txt = "\n".join(body) + "\n"
    if not os.environ.get("B42_NOEVID"):
        open(out, "w").write(txt)
    sys.stdout.write(txt)
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())

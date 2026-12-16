#!/usr/bin/env python3
"""B49 population-growth slice (BUILD_SPINE.md section B49; s346 lane b42).

Laws, all from the recorded disassembly / live logs (no box, no /proc, no gdb):
  * alpha RULES rows 1/5/12/13 = nutrient intake 2, nutrient cost multiplier 10,
    pop limit 7 w/o Hab Complex, 14 w/o Hab Dome; SOCGROWTH 10 rows; DIFF 6 names.
  * factor = FUN_004e40a0(owner, 0, base): human rate 10, AI rate 9 (the recorded AI growths
    fit; the 0x68cbb8 difficulty table is UNMODELED), rescaled by the difficulty scalars
    0x92a290 and 0x92ada8 (1 -> *9/10, 0 -> *8/10), then
    score = clamp(SE_GROWTH + 2*(base+0x30 byte0 & 4) + 2*(arg2 && facility), -2, 5)
    (the W3C log field `fac17` is `*(int*)(0x94d694 + owner*0x20bc)` = the faction's SE growth
    rating, printed by scripts/m51a_drive.py:323 - it IS the growth_se argument, not a facility);
    factor = (rate * (10 - score) + 9) // 10.
  * threshold T = factor * (pop + 1); FUN_004ee410 per round:
      box (base+0x3c) < 0  -> starve: pop -= 1 (pop <= 1 -> base destroyed), box := cc
      box < T              -> box += cc                       (store 0x4ee8c7, cc = base+0xcc)
      box >= T, allowed    -> box := 0; pop += 1; recompute; box += cc_new (0x4ee869/0x4ee87a)
      box >= T, at cap     -> box := trunc(T/2) + cc           (store 0x4ee82f, POPULATIONLIMIT)
    allowed(pop, fac) = (pop < 7 or 24 in fac) and (pop < 14 or 25 in fac)  (items 0x18/0x19).
  * base byte +7 is the capture/assimilation countdown, NOT the box: capture sets it 0x32 when
    the previous owner (+5) differs from the new owner (+4) (0x4f3a72-0x4f3a8e); the 0x4f5a70
    tail ticks it (0x4f5f1b-0x4f5f59): if g7: g7 -= 1; if owner == prev and g7: g7 -= 1;
    if g7 == 0: prev = owner.

  python3 -u -m sim.growth      # writes evidence/b49_growth.txt, prints PASS B49: 7/7
"""
import hashlib, json, os, re, struct, sys

from . import save as sosave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence")
SAVES = os.path.join(ROOT, "programs", "saves")
AUTO = os.path.join(SAVES, "auto")

# alpha.json #RULES rows (index -> value) the model consumes (G0 pins them against the file)
INTAKE, MULT, CAP_COMPLEX, CAP_DOME = 2, 10, 7, 14
CAPTURE_TICKS = 0x32            # 0x4f3a89 `and $0x32,%ecx`, evidence/b49_disasm.txt:12
CHAIN = (5, 4, 3, 2, 1)         # autosave slots, mtime order = years 2208..2212
HUMAN_OWNER = 3                 # own_player of the recorded saves
AI_RATE = 9                     # recorded AI factor (UNMODELED table 0x68cbb8)
BASE_LEN = 304

OK, FAIL, LINES = [], [], []


# --------------------------------------------------------------------------- the laws
def growth_factor(growth_se=0, f30_byte0=0, facility_bonus=False, human=False,
                  ai_rate=AI_RATE, difficulty_scale=10, difficulty_level=2):
    """FUN_004e40a0(param_1=owner, 0, base_idx): the growth-rate factor."""
    rate = 10 if human else ai_rate
    if difficulty_scale != 10:
        rate = (rate * difficulty_scale) // 10
    if difficulty_level == 1:
        rate = (rate * 9) // 10
    elif difficulty_level == 0:
        rate = (rate * 8) // 10
    score = growth_se + (2 if (f30_byte0 & 4) else 0) + (2 if facility_bonus else 0)
    if score < -2:
        score = -2
    elif score > 5:
        score = 5
    return (rate * (10 - score) + 9) // 10


def threshold(pop, factor):
    """ebx = factor * (pop + 1) (0x4ee5aa)."""
    return factor * (pop + 1)


def trunc_div2(v):
    """cdq; sub edx,eax; sar eax,1 (0x4ee82a-0x4ee82d): signed truncation toward zero."""
    return v // 2 if v >= 0 else -((-v) // 2)


def allowed(pop, facilities, cap1=CAP_COMPLEX, cap2=CAP_DOME):
    """The pop-cap pair at 0x4ee65d..0x4ee6b3: 7 w/o Hab Complex (item 24), 14 w/o Hab Dome (25)."""
    return (pop < cap1 or 24 in facilities) and (pop < cap2 or 25 in facilities)


def step(pop, box, cc, factor, facilities=()):
    """One FUN_004ee410 visit -> (kind, pop, box)."""
    if box < 0:
        pop -= 1
        if pop <= 0:
            return ("destroy", 0, 0)
        return ("starve", pop, cc)
    T = threshold(pop, factor)
    if box >= T:
        if allowed(pop, facilities):
            return ("grow", pop + 1, cc)
        return ("cap", pop, trunc_div2(T) + cc)
    return ("accrue", pop, box + cc)


def tick(g7, owner, prev):
    """0x4f5f1b-0x4f5f59 growth/capture countdown tick -> (g7, prev)."""
    if g7 != 0:
        g7 -= 1
        if prev == owner and g7 != 0:
            g7 -= 1
        if g7 == 0:
            prev = owner
    return g7, prev


def capture(prev_owner, new_owner, g7_old=0):
    """0x4f3a72-0x4f3a8e: owner := new; g7 := 0x32 if prev != new else 0."""
    g7 = CAPTURE_TICKS if prev_owner != new_owner else 0
    return g7, new_owner


# --------------------------------------------------------------------------- fixtures
def load_alpha():
    return json.load(open(os.path.join(ROOT, "data", "alpha.json")))


def base_record(blob, off):
    r = blob[off:off + BASE_LEN]
    return {"name": r[19:40].split(b"\0")[0].decode("latin-1"),
            "owner": r[4], "prev": r[5], "pop": r[6], "g7": r[7],
            "box": struct.unpack_from("<i", r, 0x3C)[0],
            "cc": struct.unpack_from("<i", r, 0xCC)[0],
            "storage": struct.unpack_from("<i", r, 0x40)[0],
            "fac": [k for k in range(32) if r[0x8C + k // 8] >> (k % 8) & 1]}


def bases_of(path):
    sv = sosave.parse(path)
    return {d["name"]: d for d in
            (base_record(sv.data, sv.bases_off + BASE_LEN * i) for i in range(sv.n_bases))}


def auto(n):
    return bases_of(os.path.join(AUTO, "Alpha Centauri Autosave %d.SAV" % n))


def w3c(kind):
    """Parsed W3C lines of the recorded live logs (evidence/m52a_watch.log, m51f_watch.log)."""
    out = []
    for fn in ("m51f_watch.log", "m52a_watch.log"):
        for line in open(os.path.join(EVID, fn)):
            if ("%s " % kind) not in line:
                continue
            kv = dict(re.findall(r"(\w+)=(-?\d+)", line))
            out.append((fn, kv))
    return out


def disasm():
    return open(os.path.join(EVID, "b49_disasm.txt")).read()


# --------------------------------------------------------------------------- gates
def g0():
    a = load_alpha()
    R = a["RULES"]
    rows = {1: "2", 5: "10", 12: "7", 13: "14"}
    for i, want in rows.items():
        assert R[i]["fields"][0] == want, "RULES[%d]=%s want %s" % (i, R[i]["fields"][0], want)
    assert "Nutrient intake" in R[1]["names"][0] and "Nutrient cost multiplier" in R[5]["names"][0]
    assert "hab complex" in R[12]["names"][0] and "hab dome" in R[13]["names"][0]
    assert (INTAKE, MULT, CAP_COMPLEX, CAP_DOME) == (2, 10, 7, 14), "model constants drifted"
    assert len(a["SOCGROWTH"]) == 10 and len(a["DIFF"]) == 45, "SOCGROWTH/DIFF row counts"
    assert [r["fields"][0] for r in a["DIFF"][:6]] == ["Citizen", "Specialist", "Talent",
                                                       "Librarian", "Thinker", "Transcend"]
    assert "POPULATION BOOM" in a["SOCGROWTH"][9]["fields"][1]
    return ("RULES rows 1/5/12/13 = 2/10/7/14 (intake, cost multiplier, hab-complex limit, "
            "hab-dome limit); SOCGROWTH 10 rows (row 9 POPULATION BOOM); DIFF 6 difficulty names")


def g1():
    live = [(fn, kv) for fn, kv in w3c("W3C_E410D")]
    assert live, "no recorded W3C_E410D store line"
    n = 0
    for fn, kv in live:
        pop, new = int(kv["pop"]), int(kv["new"])
        fac = growth_factor(growth_se=int(kv.get("fac17", 0)), f30_byte0=int(kv.get("f30b", 0)), human=True,
                            difficulty_level=int(kv.get("ada8", 2)))
        if "scale" in kv:
            assert fac == int(kv["scale"]), "factor %d != recorded scale %s (%s)" % (
                fac, kv["scale"], fn)
        assert trunc_div2(threshold(pop, fac)) == new, "half-threshold %d != recorded %d" % (
            trunc_div2(threshold(pop, fac)), new)
        n += 1
    for p in range(0, 15):
        for f in (4, 5, 7, 9, 10, 11, 12):
            assert threshold(p, f) == f * (p + 1), "threshold shape (%d,%d)" % (p, f)
    assert growth_factor(growth_se=6, human=True) == 5, "score clamp +6 -> 5"
    assert growth_factor(growth_se=-3, human=True) == 12, "score clamp -3 -> -2"
    assert growth_factor(growth_se=-2, human=True) == 12 and growth_factor(growth_se=5, human=True) == 5
    assert growth_factor(f30_byte0=4, human=True) == 8, "f30 bit 4 -> +2 score"
    assert growth_factor(human=False) == 9 and growth_factor(human=True) == 10
    assert growth_factor(facility_bonus=True, human=True) == 8, "facility +2 score"
    assert growth_factor(human=True, difficulty_level=1) == 9, "ada8==1 -> *9/10"
    assert growth_factor(human=True, difficulty_level=0) == 8, "ada8==0 -> *8/10"
    assert growth_factor(human=True, difficulty_scale=5) == 5, "0x92a290 scale *5/10"
    assert growth_factor(human=True, difficulty_scale=12) == 12, "0x92a290 scale *12/10"
    return ("recorded W3C_E410D x%d (pop 7 -> new 40, scale 10, ada8 2, fac17 0, f30b 0): factor == "
            "scale, trunc(T/2) == new; threshold == factor*(pop+1) over 15x7 shapes; score clamps "
            "-2..5; f30 bit4/facility +2; human 10 vs AI 9; difficulty 1->9 0->8 scale 5->5 12->12"
            % n)


def g2():
    series = []
    for fn in ("m51f_watch.log", "m52a_watch.log"):
        pts = []
        for line in open(os.path.join(EVID, fn)):
            if "W3C_E410ACCR " in line:
                kv = dict(re.findall(r"(\w+)=(-?\d+)", line))
                pts.append((int(kv["old"]), int(kv["new"]), int(kv["cc"])))
        series.append((fn, pts))
    fn, pts = max(series, key=lambda t: len(t[1]))
    assert len(pts) >= 3, "accrual points %d" % len(pts)
    box = pts[0][0]
    for old, new, cc in pts:
        assert old == box, "series not contiguous %d != %d" % (old, box)
        kind, pop, box2 = step(7, box, cc, 10)
        assert kind == "accrue" and box2 == new, "accrual %d+%d -> %d not %d" % (box, cc, box2, new)
        box = new
    assert pts[0][0] == 40 and pts[-1][1] == 31 and {p[2] for p in pts} == {-3}, "recorded shape"
    chain = {n: auto(n) for n in CHAIN}
    nongrow = acc = 0
    for a, b in zip(CHAIN, CHAIN[1:]):
        A, B = chain[a], chain[b]
        for nm, ra in A.items():
            rb = B.get(nm)
            if not rb or ra["owner"] != rb["owner"] or ra["pop"] != rb["pop"]:
                continue
            T = threshold(ra["pop"], AI_RATE if ra["owner"] != HUMAN_OWNER else 10)
            if ra["box"] >= T or ra["pop"] >= 7:
                continue
            nongrow += 1
            if rb["box"] == ra["box"] + rb["cc"]:
                acc += 1
    assert nongrow >= 100 and acc >= 90, "recorded non-growth accrual %d/%d" % (acc, nongrow)
    series = [pts[0][0]] + [p[1] for p in pts]
    return ("live box += cc series %s (cc -3, pop 7 below T 80); recorded autosave 5->1 "
            "non-growth pairs box' == box + cc' on %d/%d" % (series, acc, nongrow))


def g3():
    chain = {n: auto(n) for n in CHAIN}
    pairs = grow = boxreset = bad = 0
    names = []
    for a, b in zip(CHAIN, CHAIN[1:]):
        A, B = chain[a], chain[b]
        for nm, ra in A.items():
            rb = B.get(nm)
            if not rb or ra["owner"] != rb["owner"]:
                continue
            pairs += 1
            fac = AI_RATE if ra["owner"] != HUMAN_OWNER else 10
            kind, pop, box = step(ra["pop"], ra["box"], rb["cc"], fac, ra["fac"])
            if kind == "grow":
                grow += 1
                names.append((nm, ra["pop"], rb["pop"], ra["box"], threshold(ra["pop"], fac)))
                assert rb["pop"] == pop and rb["box"] == box, "grow %s pred (%d,%d) obs (%d,%d)" % (
                    nm, pop, box, rb["pop"], rb["box"])
                assert rb["box"] == rb["cc"], "grow %s box %d != cc %d" % (nm, rb["box"], rb["cc"])
                boxreset += 1
            elif rb["pop"] != ra["pop"]:
                if nm == "Morgan Industries" and a == 5 and rb["pop"] == ra["pop"] + 2:
                    continue                    # the recorded pop-boom pair (UNMODELED)
                if nm == "U.N. Criminal Tribuna" and rb["pop"] == ra["pop"] - 1:
                    continue                    # the recorded pop-2 starvation shrink (UNMODELED)
                bad += 1
    assert pairs == 116 and grow == 6 and boxreset == 6 and bad == 0, "chain %d/%d/%d/%d" % (
        pairs, grow, boxreset, bad)
    names.sort()
    assert [n[0] for n in names] == ["Fallow Time", "House of Martyrs", "Terrible Swift Sword",
                                     "The Lord's Gift", "The Lord's Truth", "Valley of the Faithfu"]
    rows = ", ".join("%s %d->%d box %d/T %d" % (n[:18], p0, p1, b, T) for n, p0, p1, b, T in names)
    return ("recorded chain 5->4->3->2->1: %d same-owner pairs; 6 growths predicted box>=9*(pop+1) "
            "-> pop+1 and box_new == cc_new [%s]; 0 false/missed among the 114 modeled pairs; 2 "
            "declared UNMODELED (Morgan Industries pop-boom 4->6, U.N. Criminal Tribunal shrink "
            "2->1)" % (pairs, rows))


def g4():
    chain = {n: auto(n) for n in CHAIN}
    watched = {"U.N. Court of Justice": [16, 15, 14, 13, 12],
               "Morgan Processing": [39, 38, 37, 36, 35],
               "Virgin Soil": [3, 2, 1, 0, 0]}
    for nm, seq in watched.items():
        obs = [chain[n][nm]["g7"] for n in CHAIN]
        assert obs == seq, "%s g7 %s != %s" % (nm, obs, seq)
        g7, prev = chain[CHAIN[0]][nm]["g7"], chain[CHAIN[0]][nm]["prev"]
        owner = chain[CHAIN[0]][nm]["owner"]
        for yes in seq[1:]:
            g7, prev = tick(g7, owner, prev)
            assert g7 == yes, "%s tick -> %d want %d" % (nm, g7, yes)
        if nm == "Virgin Soil":            # the g7=0 tick sets prev := owner (tick 3 -> 0)
            assert prev == owner, "Virgin Soil prev not assimilated"
    assert chain[2]["Virgin Soil"]["prev"] == chain[2]["Virgin Soil"]["owner"]   # 2211: assimilated
    assert chain[3]["Virgin Soil"]["prev"] != chain[3]["Virgin Soil"]["owner"]   # 2210: still captured
    old, new = bases_of(os.path.join(SAVES, "m54b_clean.SAV")), bases_of(
        os.path.join(SAVES, "m112auto1.SAV"))
    for nm, delta in (("Gaia's Landing", 10), ("U.N. Headquarters", 10)):
        g7, prev = old[nm]["g7"], old[nm]["prev"]
        owner = old[nm]["owner"]
        for _ in range(delta):
            g7, prev = tick(g7, owner, prev)
        assert g7 == new[nm]["g7"], "%s ten-year tick %d != %d" % (nm, g7, new[nm]["g7"])
    inv = 0
    for path in [os.path.join(AUTO, "Alpha Centauri Autosave %d.SAV" % n) for n in CHAIN] + [
            os.path.join(SAVES, "m54b_clean.SAV"), os.path.join(SAVES, "m112auto1.SAV")]:
        for d in bases_of(path).values():
            if d["g7"] > 0:
                inv += 1
                assert d["prev"] != d["owner"], "g7=%d with prev==owner in %s" % (d["g7"], path)
    return ("countdown series recorded+ticked (all recorded positive g7 are prev!=owner, single "
            "decrement; the prev==owner double-decrement is asserted in G5): U.N. Court 16..12, "
            "Morgan Processing 39..35, Virgin Soil 3,2,1,0 then prev:=owner; 10-year 2150->2160 "
            "Gaia 11->1, U.N. HQ 48->38; g7>0 => prev != owner on %d bases across 7 saves" % inv)


def g5():
    txt = disasm()
    m = re.search(r"4f3a89:\s+[0-9a-f ]+\tand\s+\$(0x[0-9a-f]+),%ecx", txt)
    assert m, "capture `and $0x32` line missing from evidence/b49_disasm.txt"
    assert int(m.group(1), 16) == CAPTURE_TICKS == 0x32, "capture ticks %s" % m.group(1)
    assert re.search(r"4f5f24:\s+[0-9a-f ]+\tmov\s+%cl,0x7\(%eax\)", txt), "countdown dec store missing"
    assert re.search(r"4f5f2c:\s+[0-9a-f ]+\tmov\s+0x5\(%eax\),%dl", txt), "prev-owner load missing"
    assert re.search(r"4f5f32:\s+[0-9a-f ]+\tcmp\s+%cl,%dl", txt), "prev==owner compare missing"
    # control flow of the tick parsed from the excerpt: the five branches and their targets
    flows = [r"4f5f20:\s+[0-9a-f ]+\tje\s+0x4f5f59",      # g7 == 0: skip the whole tick
             r"4f5f34:\s+[0-9a-f ]+\tjne\s+0x4f5f47",     # prev != owner: skip the 2nd dec
             r"4f5f3b:\s+[0-9a-f ]+\tje\s+0x4f5f47",      # g7 == 0: skip the 2nd dec
             r"4f5f3d:\s+[0-9a-f ]+\tdec\s+%cl",         # the prev==owner double decrement
             r"4f5f4c:\s+[0-9a-f ]+\tjne\s+0x4f5f59",     # g7 != 0: skip prev := owner
             r"4f5f51:\s+[0-9a-f ]+\tmov\s+%cl,0x5\(%eax\)"]  # prev := owner at 0
    for rx in flows:
        assert re.search(rx, txt), "tick control flow missing: %s" % rx
    addrs = {int(m, 16) for m in re.findall(r"^\s+([0-9a-f]{6}):", txt, re.M)}
    for tgt in (0x4f5f47, 0x4f5f59):                  # the two branch targets exist in the window
        assert tgt in addrs, "branch target 0x%x outside excerpt" % tgt
    assert {0x4f5f20, 0x4f5f34, 0x4f5f3b, 0x4f5f4c} <= addrs, "branch sites"
    assert capture(1, 2)[0] == 0x32 and capture(2, 2)[0] == 0
    assert capture(1, 2) == (50, 2) and capture(7, 2) == (50, 2)
    assert tick(20, 3, 3) == (18, 3), "prev==owner double decrement"
    assert tick(20, 3, 1) == (19, 1), "prev!=owner single decrement"
    assert tick(1, 3, 3) == (0, 3), "clamped to 0 and prev:=owner"
    assert tick(0, 3, 1) == (0, 1), "zero stays zero, prev untouched"
    return ("evidence/b49_disasm.txt 4f3a89 `and $0x32` == model CAPTURE_TICKS; tick control flow "
            "parsed: 4f5f20 je 4f5f59, 4f5f34 jne 4f5f47, 4f5f3b je 4f5f47, 4f5f3d dec, 4f5f4c jne "
            "4f5f59, 4f5f51 mov 5(+4); capture 1->2 = 50, 2->2 = 0; tick prev==owner 20->18, "
            "prev!=owner 20->19, 1->0 sets prev; 0 untouched")


def g6():
    a = load_alpha()
    assert a["RULES"][12]["fields"][0] == str(CAP_COMPLEX) and a["RULES"][13]["fields"][0] == str(CAP_DOME)
    assert allowed(6, [6]) and not allowed(7, [6]), "cap 7 at People's Endeavor"
    assert allowed(7, [24]) and not allowed(14, [24]), "Hab Complex raises to 14, not past"
    assert allowed(14, [24, 25]) and not allowed(14, [25]), "Hab Dome needs the Complex"
    assert allowed(13, [24, 25])
    paths = [os.path.join(AUTO, "Alpha Centauri Autosave %d.SAV" % n) for n in CHAIN] + [
        os.path.join(SAVES, "m54b_clean.SAV"), os.path.join(SAVES, "m112auto1.SAV")]
    seen7 = 0
    for path in paths:
        for d in bases_of(path).values():
            if d["pop"] > 7:
                assert 24 in d["fac"], "pop %d without Hab Complex in %s" % (d["pop"], path)
            assert d["pop"] <= 14, "pop %d over 14 in %s" % (d["pop"], path)
            if d["pop"] == 7:
                seen7 += 1
                assert 24 not in d["fac"] and 25 not in d["fac"]
                assert not allowed(7, d["fac"])
    assert seen7 >= 5, "recorded pop-7 witnesses %d" % seen7
    chain = {n: auto(n) for n in CHAIN}
    for a_, b_ in zip(CHAIN, CHAIN[1:]):
        nm = "People's Endeavor"
        ra, rb = chain[a_][nm], chain[b_][nm]
        kind, pop, _ = step(ra["pop"], ra["box"], rb["cc"], AI_RATE, ra["fac"])
        assert kind == "accrue" and pop == 7 and rb["pop"] == 7, "cap refusal %s %s" % (a_, b_)
    # the liverecorded W3C_E410D store at pop 7 (0x4ee82f, new=40) is the CAP branch:
    # step(pop=7, box=500, cc=-3, factor=10, fac=[]) -> box = trunc(T/2) + cc = 40 - 3 = 37,
    # and the next recorded W3C_E410ACCR line is old=40 new=37
    assert step(7, 500, -3, 10, []) == ("cap", 7, 37), "cap branch trunc(T/2)+cc"
    assert step(7, 80, -3, 10, []) == ("cap", 7, 37), "cap fires at box == T"
    assert step(7, 79, -3, 10, []) == ("accrue", 7, 76), "below T accrues"
    return ("RULES 7/14 == model caps; allowed(6,[6]) but not (7,[6]); Hab Complex 24 -> 14, Hab Dome "
            "25 needs it; %d recorded pop-7 bases have neither facility; People's Endeavor refuses "
            "growth across the 4 transitions and its box accrues; recorded pop-7 cap store: "
            "step(7,500,-3,10,[]) -> cap box 37 == recorded 40 -> 37" % seen7)


GATES = (("G0", g0), ("G1", g1), ("G2", g2), ("G3", g3), ("G4", g4), ("G5", g5), ("G6", g6))


def run_gate(gid, fn):
    try:
        detail = fn()
    except AssertionError as exc:
        FAIL.append(gid)
        LINES.append("BAD  %s %s" % (gid, exc))
    except Exception as exc:                       # noqa: BLE001 - printed, and fails the gate
        FAIL.append(gid)
        LINES.append("BAD  %s %s: %s" % (gid, type(exc).__name__, exc))
    else:
        OK.append(gid)
        LINES.append("ok   %s %s" % (gid, detail))


def run_all():
    """One full gate pass -> (digest, lines, n_ok, n_fail)."""
    del OK[:], FAIL[:], LINES[:]
    for gid, fn in GATES:
        run_gate(gid, fn)
    return hashlib.sha256("\n".join(LINES).encode()).hexdigest()[:16], list(LINES), len(OK), len(FAIL)


def main():
    d1, lines1, nok, nfail = run_all()
    d2, _l2, _ok2, _fail2 = run_all()          # digest-twice: the same gate pass run again
    same = (d1 == d2)
    out = os.path.join(EVID, "b49_growth.txt")
    prev = None
    if os.path.exists(out):
        for line in open(out):
            if line.startswith("DIGEST "):
                prev = line.split()[1]
                break
    body = list(lines1) + ["DIGEST %s" % d1, "RERUN DIGEST %s same=%s" % (d2, same)]
    if prev:
        body.append("PREVIOUS DIGEST %s" % prev)
    if not same:
        nfail += 1
        body.append("BAD  G_RERUN digest %s != %s" % (d1, d2))
    ok = nfail == 0
    body.append("%s B49: %d/%d gates  digest %s" % ("PASS" if ok else "FAIL", nok, nok + nfail, d1))
    txt = "\n".join(body) + "\n"
    if not os.environ.get("B49_NOEVID"):
        open(out, "w").write(txt)
    sys.stdout.write(txt)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

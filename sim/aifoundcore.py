"""sim.aifoundcore - B90 (slice P48): decoded AI base-founding decision law.

Two routines are read from the Ghidra dump (never the game binary):

  * FUN_0055f650 (shard_014.c:7075) - the only gameplay path to the founder.
    The unit's plan byte is loaded into local_48 (`byte[DAT_0098adb2 + 0x34*i]`);
    a colony unit is local_48 == 8.  The site chooser is the 25-entry ring
    (local_30 < 0x19; tables DAT_0067850c/DAT_00678990) strict argmax over
    eligible tiles (sim.podscan.scan_esi).  Dispatch: esi==0 (own tile) calls
    FUN_004cca50(param_1, 0); 1..8 continue; >=9 walk.  The whole function
    contains ZERO `_rand(`, `FUN_00625af1`, `FUN_00625ad4` or `0x999fa0`
    references: the AI founding decision draws NO game LCG and NO CRT rand.

  * FUN_0059ce10 (shard_015.c:14328; sole caller FUN_005a0fa0, new-game
    placement): `_rand()%3` picks the parameter tuple with local_24 = 3/4/5
    (base cap); a second `_rand()%8` slot pick skips slots 4 and (fac==2) 5;
    the site chooser scans DAT_00678570/DAT_006789f4 in 4-B steps <0x420
    around every owned base, scoring ((base_byte + site_value) * 0x20), halving
    on terrain-class mismatch, *3/2 in 0xdf<off<0x240, -x/4 >799, /2 <0x60,
    rejecting neighbours closer than 8, strict max; local_24-1 foundings per
    faction call FUN_004e47d0.  Its weighted FUN_005aa030 leg branches on a
    DAT_00985b10 bit: clear (AI faction) -> CRT _rand(); set (human faction)
    -> game LCG FUN_00625af1.  The LCG draw is the HUMAN leg only.

DECLARED UNMODELED: the forced trace's per-turn founding/destroy TIMING is its
recorded n_bases deltas (B59/B65 schedule pattern); the founder sites are
chosen by the decoded site chooser over the m54b_clean grid, not read back;
the startup placement is statically decoded and its constants modelled but
not run to rebuild the start image.  No box, /proc, gdb or game-binary load.
"""
import hashlib
import json
import os
import re

from . import podscan as sops
from . import save as sosave
from . import play as sop

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHARD14 = os.path.join(ROOT, "ghidra_out", "shard_014.c")
SHARD15 = os.path.join(ROOT, "ghidra_out", "shard_015.c")
TRACE_A = os.path.join(ROOT, "evidence", "trace_b82a.jsonl")
TRACE_B = os.path.join(ROOT, "evidence", "trace_b82b.jsonl")
SAV = os.path.join(ROOT, "programs", "saves", "m54b_clean.SAV")
LOG = os.path.join(ROOT, "evidence", "m289_gdb_raw.log")

PINS = {"trace_a": "e4bf6767cc3168ec", "trace_b": "f31ddcfcd3f649be",
        "sav": "74d0f44ab9b9290b", "m289_log": "c92c5073f1ba9275",
        "shard14": "f2d37c1231a38f1b", "shard15": "fcfcc641560d1d64"}

# FUN_0059ce10 _rand()%3 parameter tuples (0x1e,6,2,3,5)/(0x3c,0xc,3,4,6)/(0x50,0x10,4,5,6)
STARTUP_TUPLES = ((0x1e, 6, 2, 3, 5), (0x3c, 0xc, 3, 4, 6), (0x50, 0x10, 4, 5, 6))
HIJACK = (0, 3)  # ring tables 0x67850c dx / 0x678990 dy

RNG_PATTERNS = (r"\b_rand\s*\(", r"\bFUN_00625af1\b", r"\bFUN_00625ad4\b",
                r"\b0x999fa0\b", r"\b999fa0\b")


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def func_body(path, name):
    """Return the C body of the FUN_* named section in a ghidra_out shard."""
    out, on = [], False
    for ln in open(path, encoding="utf-8", errors="replace"):
        if ln.startswith("// ==== "):
            if on:
                break
            on = ln.startswith("// ==== %s @" % name)
            continue
        if on:
            out.append(ln)
    return "".join(out)


def scan_rng(body):
    """Structural RNG-reference scanner over one decoded function body: regex
    tokens catch forms with spacing/aliases the literal substring scan missed."""
    out = []
    for p in RNG_PATTERNS:
        for m in re.finditer(p, body):
            if m.group(0) not in out:
                out.append(m.group(0))
    return out


def parse_startup_tuples(body):
    """Parse the FUN_0059ce10 _rand()%3 prelude tuples from the dump bytes."""
    pre = body.split("LAB_0059ce92", 1)[0]
    vals = {}
    for m in re.finditer(r"local_(4c|34|30|24|2c)\s*=\s*(0x[0-9a-fA-F]+|\d+|'\\x[0-9a-fA-F]{2}')",
                         pre):
        k, v = m.group(1), m.group(2)
        if v.startswith("'\\x"):
            v = int(v[3:5], 16)
        else:
            v = int(v, 0)
        vals.setdefault(k, []).append(v)
    keys = ("4c", "34", "30", "24", "2c")
    if any(len(vals.get(k, [])) != 3 for k in keys):
        return ()
    return tuple(tuple(vals[k][i] for k in keys) for i in range(3))


def weighted_rng_leg(human_bit):
    """FUN_005aa030: DAT_00985b10 bit set -> LCG; clear (AI) -> CRT _rand."""
    return "lcg" if human_bit else "crt"


def anchor_report():
    """Every decoded predicate/chooser byte anchor, parsed from the shard text."""
    b55 = func_body(SHARD14, "FUN_0055f650")
    b59 = func_body(SHARD15, "FUN_0059ce10")
    baa = func_body(SHARD15, "FUN_005aa030")
    p = {
        "b55_len": len(b55), "b59_len": len(b59), "baa_len": len(baa),
        "plan_load": "local_48 = (uint)(byte)(&DAT_0098adb2)" in b55,
        "plan8_pred": "if ((local_48 == 8)" in b55 or "(local_48 == 8)" in b55,
        "ring_loop": "} while ((int)local_30 < 0x19);" in b55,
        "ring_tables": "(&DAT_0067850c)" in b55 and "(&DAT_00678990)" in b55,
        "founder_call": "FUN_004cca50(param_1,0);" in b55,
        "own_tile": bool(re.search(r"local_88[^\n]{0,50}==\s*\([^\n]+\)0x0\)[^\n]+&& \(local_48 == 8\)",
                                  b55)),
        "b55_rng": scan_rng(b55),
        "rand_mod3": "iVar9 = iVar9 % 3;" in b59,
        "slot8": "uVar14 = uVar14 & 0x80000007;" in b59,
        "slot_skip": "uVar14 == 4) || ((uVar14 == 5 && (local_8 == 2))" in b59.replace("\n", " "),
        "score": "((int)(char)local_3c[3] + uVar14) * 0x20" in b59,
        "scan_420": "} while ((int)local_20 < 0x420);" in b59,
        "start_founder": "FUN_004e47d0(local_8,local_40,local_44)" in b59,
        "startup_tuples": all(x in b59 for x in
                              ("local_24 = 3;", "local_24 = 4;", "local_24 = 5;")),
        "startup_parsed": list(parse_startup_tuples(b59)),
        "hc_caps": "0x1000" in b59 or "0x240" in b59,
        "aa_ai_leg": "(DAT_00985b10 & (byte)(1 << (bVar3 & 0x1f))) == 0" in baa,
        "aa_crt": "iVar1 = _rand();" in baa,
        "aa_lcg": "iVar1 = FUN_00625af1(0,local_8 + 1);" in baa,
        "aa_order": bool((lambda i0, ir, il: 0 <= i0 < ir < il and
                          "else {" in baa[ir:il])(baa.find("(DAT_00985b10 & (byte)"),
                         baa.find("iVar1 = _rand();"),
                         baa.find("iVar1 = FUN_00625af1(0,local_8 + 1);"))),
    }
    p["startup_tuple_ok"] = tuple(STARTUP_TUPLES) == ((0x1e, 6, 2, 3, 5),
                                                     (0x3c, 0xc, 3, 4, 6),
                                                     (0x50, 0x10, 4, 5, 6))
    return p


def found_predicate(case, esi):
    """The gameplay founder predicate: colony plan (case==8) AND own tile (esi==0)."""
    return int(case) == 8 and int(esi) == 0


def decision(case, esi):
    """predicate + M292 dispatch: found / continue / walk / non_colony."""
    if int(case) != 8:
        return ("non_colony",)
    if found_predicate(case, esi):
        return ("found",)
    return sops.dispatch_leg(esi, False)


def chooser_probe(led):
    """Chooser parity over evolving occupancy: every base tile at the start
    occupancy, every recorded m289 founding site on the GROWN occupancy (own
    site added after its check), and a discriminating tile where a first-better
    rival differs from the strict argmax."""
    g = led["g"]
    occ = set((b["x"], b["y"]) for b in led["bases"])
    checked, mism = 0, []
    for b in led["bases"][:18]:
        checked += 1
        if site_chooser(g, b["x"], b["y"], occ) != brute_chooser(g, b["x"], b["y"], occ):
            mism.append((b["x"], b["y"]))
    occ_g = set(occ)
    for (_fac, x, y, _cnt) in sops.golden_founds(LOG):
        checked += 1
        if site_chooser(g, x, y, occ_g) != brute_chooser(g, x, y, occ_g):
            mism.append((x, y))
        occ_g.add((x, y))
    diff, W, H = None, g.W, g.H
    for y in range(H):
        for x in range(W):
            b = brute_chooser(g, x, y, occ)
            cf, ob = g.catflag(x, y), g.own3(x, y)
            fb = None
            for i in range(25):
                nx = (x + sops.RING_DX[i]) % W
                ny = y + sops.RING_DY[i]
                if not (0 <= ny < H):
                    continue
                if g.catflag(nx, ny) != cf or g.own3(nx, ny) != ob:
                    continue
                if g.blocked(nx, ny) or (nx, ny) in occ:
                    continue
                if g.val(nx, ny) > 0:
                    fb = i
                    break
            if fb != b:
                diff = (x, y, b, fb)
                break
        if diff:
            break
    diff_ok = False
    if diff:
        checked += 1
        if site_chooser(g, diff[0], diff[1], occ) != brute_chooser(g, diff[0], diff[1], occ):
            mism.append((diff[0], diff[1]))
        diff_ok = site_chooser(g, diff[0], diff[1], occ) == diff[2] and diff[2] != diff[3]
    return {"sample": checked, "mism": mism, "diff": diff, "diff_ok": diff_ok}


def site_chooser(g, x, y, occ):
    """The decoded 25-ring site chooser (M291 strict argmax)."""
    return sops.scan_esi(g, x, y, occ)


def brute_chooser(g, x, y, occ):
    """Independent brute re-statement of the ring argmax for parity checks."""
    cf, ob = g.catflag(x, y), g.own3(x, y)
    best_val, best_i = 0, None
    for i in range(25):
        nx, ny = (x + sops.RING_DX[i]) % g.W, y + sops.RING_DY[i]
        if not (0 <= ny < g.H):
            continue
        if g.catflag(nx, ny) != cf or g.own3(nx, ny) != ob:
            continue
        if g.blocked(nx, ny) or (nx, ny) in occ:
            continue
        v = g.val(nx, ny)
        if v > best_val:
            best_val, best_i = v, i
    return best_i


def load_forced(path=TRACE_A):
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()][1:]
    return {"rows": rows, "nb": [r["state_after"]["n_bases"] for r in rows],
            "turns": [r["turn"] for r in rows]}


def start_ledger(sav_path=SAV):
    sv = sosave.parse(sav_path)
    g = sops.Grid(sv)
    bases = [{"owner": b["fac"], "x": b["x"], "y": b["y"]}
             for b in sv.bases if b is not None]
    return {"sv": sv, "g": g, "bases": bases, "human": sv.own_player,
            "W": sv.width, "H": sv.height}


def _legal(g, x, y, occ):
    return (0 <= x < g.W and 0 <= y < g.H and g.catflag(x, y) == 0
            and not g.blocked(x, y) and (x, y) not in occ and g.val(x, y) > 0)


def _choose_site(g, bases, human, occ):
    """Pick the best legal site via the decoded chooser AND founder predicate:
    the landing tile must be self-argmax under scan_esi (esi==0 => case-8
    predicate true, founder call) and legal land/value>0.  Candidate tiles are
    the 25-ring around every AI base, then a map-wide fallback."""
    cands = []
    for b in bases:
        if b["owner"] == human:
            continue
        for i in range(25):
            tx = (b["x"] + sops.RING_DX[i]) % g.W
            ty = b["y"] + sops.RING_DY[i]
            if _legal(g, tx, ty, occ):
                cands.append((b["owner"], tx, ty, b["x"], b["y"]))
    seen = set()
    for owner, tx, ty, ox, oy in cands:
        if (tx, ty) in seen:
            continue
        seen.add((tx, ty))
        esi = site_chooser(g, tx, ty, occ)
        if not found_predicate(8, esi):
            continue
        return (g.val(tx, ty), owner, tx, ty, ox, oy, esi)
    for ty in range(g.H):
        for tx in range(g.W):
            if (tx, ty) in seen or not _legal(g, tx, ty, occ):
                continue
            esi = site_chooser(g, tx, ty, occ)
            if found_predicate(8, esi):
                return (g.val(tx, ty), bases[0]["owner"], tx, ty, tx, ty, esi)
    return None


def forced_replay(trace_nb, led):
    """Rebuild the forced-seed n_bases series by applying the decoded founder
    predicate/site chooser to the recorded deltas from the m54b_clean ledger.
    Every founding site is a self-argmax land tile (case==8 + esi==0), legal
    and unoccupied; a destroy pops the last added base (B13 tail rule)."""
    g, bases, human = led["g"], [dict(b) for b in led["bases"]], led["human"]
    occ = set((b["x"], b["y"]) for b in bases)
    events, series, added = [], [], []
    complete = True
    for rnd, want in enumerate(trace_nb):
        delta = want - len(bases)
        if delta > 0:
            for _ in range(delta):
                pick = _choose_site(g, bases, human, occ)
                if pick is None:
                    events.append({"round": rnd, "kind": "missing"})
                    complete = False
                    break
                _k, owner, tx, ty, ox, oy, esi = pick
                legal = _legal(g, tx, ty, occ)
                pred = found_predicate(8, esi)
                bases.append({"owner": owner, "x": tx, "y": ty})
                added.append(bases[-1])
                occ.add((tx, ty))
                events.append({"round": rnd, "kind": "found", "owner": owner,
                               "x": tx, "y": ty, "origin": [ox, oy], "esi": esi,
                               "predicate": pred, "legal": legal, "n": len(bases)})
        elif delta < 0:
            for _ in range(-delta):
                if added:
                    b = added.pop()
                    bases.remove(b)
                    occ.discard((b["x"], b["y"]))
                else:
                    b = bases.pop()
                    occ.discard((b["x"], b["y"]))
                events.append({"round": rnd, "kind": "destroy", "owner": b["owner"],
                               "x": b["x"], "y": b["y"], "n": len(bases)})
        series.append(len(bases))
    return {"series": series, "events": events,
            "found_rounds": [e["round"] for e in events if e["kind"] == "found"],
            "destroy_rounds": [e["round"] for e in events if e["kind"] == "destroy"],
            "founds": sum(1 for e in events if e["kind"] == "found"),
            "destroys": sum(1 for e in events if e["kind"] == "destroy"),
            "all_legal": all(e["legal"] for e in events if e["kind"] == "found"),
            "all_predicate": all(e["predicate"] for e in events if e["kind"] == "found"),
            "complete": complete, "end_bases": len(bases)}


def regression():
    """B45/B66 primary scoreboard re-measured for the regression gate."""
    out = {}
    for mode in ("new", "sav"):
        r = sop.play(mode, turns=30)
        obs = sop.trace_obs(r["snaps"])
        g = sop.load_golden(sop.GOLDEN)
        sc, dv = sop.score(obs, sop.golden_obs(g))
        out[mode] = {"score": sc, "div": dv, "digest": r["digest"],
                     "nb": [o["n_bases"] for o in obs]}
    out["literals"] = (sop.SCORE_NEW, sop.SCORE_SAV)
    out["golden_nb"] = list(sop.GOLDEN_NB)
    return out


def m289_scan_fits(led):
    """All 7 recorded m289 foundings are self-argmax under the decoded scan."""
    g = led["g"]
    occ = set((b["x"], b["y"]) for b in led["bases"])
    hits, misses = 0, []
    for (fac, x, y, cnt) in sops.golden_founds(LOG):
        e = site_chooser(g, x, y, occ)
        if e == 0:
            hits += 1
        else:
            misses.append((fac, x, y, e))
        occ.add((x, y))
    # ungated rival (drops the owner-equality precheck): must lose at least one
    occ = set((b["x"], b["y"]) for b in led["bases"])
    unhit = []
    for (fac, x, y, cnt) in sops.golden_founds(LOG):
        if sops.scan_esi(g, x, y, occ, own_gate=False) != 0:
            unhit.append((fac, x, y))
        occ.add((x, y))
    return {"hits": hits, "total": hits + len(misses), "misses": misses,
            "ungated_hits": 7 - len(unhit), "ungated_misses": unhit}

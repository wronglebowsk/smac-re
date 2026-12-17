"""sim.destroycore - B114 (slice P71): destroy + owner-transfer law.

Decoded from ghidra_out bodies and replayed over the captured P58 corpus
(evidence/p58_gdb_a.log, 574 BASESNAP rows / 30 boundaries, pin
fcbec079caa07052; oracle evidence/p58_prod.txt pin 9e0f1a60694070c7).

Branches (bytes):
  FUN_00507ef0 "Capture_Base" (shard_012.c:34389):
    guard :34692-34697 -> pop-- ; pop==0 -> FUN_004e4e10(base) [:34698]
    else (capture/blocked :34702-34718) owner := new_owner; :34712 rec+0x18 = 0;
          :34713-34718 prev := old_owner, g7 := 0x32  (recapture: g7 := 0, prev kept)
    the destroy arm (:34698) does NOT reach the :34712 store.
  FUN_004e4e10 destroy core (shard_012.c:14334):
    :14396 owner sentinel 0xff; :14453-14455 shift-left memmove
    FUN_0064bf70(&rec[k], &rec[k+1], (count-k-1)*0x130); :14461 count -= 1
  FUN_005437d0 cede path (shard_013.c:30298): owner := param_2 (:30410),
    no pop change; call site FUN_00530bd0 CEDE_BASE (:20839).
  FUN_004ee410 starvation arm (shard_012.c:19989-19994), visit arm
    FUN_004ef6d0 (:20989-20995), worm arm FUN_00585720 (:2598-2612):
    pop-- then pop<1 -> FUN_004e4e10.
"""
import glob
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GHIDRA = os.path.join(ROOT, "ghidra_out")
SAV_REL = os.path.join("programs", "saves", "m54b_clean.SAV")

PINS = {
    "shard_012.c": "d24d8a7353bbfb21",
    "shard_013.c": "96c24279b0fe7a31",
    "shard_015.c": "fcfcc641560d1d64",
    "p58_gdb_a.log": "fcbec079caa07052",
    "p58_prod.txt": "9e0f1a60694070c7",
    "trace_p58a.jsonl": "53d98f53832f6b44",
}
HUMAN_MASK = 0x08                 # low byte of trace player_mask 65288 (0xFF08)
BOUNDS = (2151, 2180)
EXPECT_ROWS = 574
GUARD_SPAN = (34692, 34698)       # FUN_00507ef0 guard .. destroy call (1-based)
GUARD_TERMS = (
    "param_3 == 0", "local_2c == 0", "& 0x40000", "FUN_0059a3e0(param_1)",
    r"'\x01' < (char)(&DAT_0095da16)", "(DAT_00985b10 & (&DAT_0095da1a)",
    "DAT_00920434 != 0", "(&DAT_0095da16)[iVar14] + -1",
    "(&DAT_0095da16)[iVar14] = cVar3", r"cVar3 == '\0'",
    "FUN_004e4e10(param_1)",
)
EXPECT_ARMS = {
    "capture_destroy": ("shard_012.c", 34698, "FUN_00507ef0"),
    "starve_growth": ("shard_012.c", 19994, "FUN_004ee410"),
    "starve_visit": ("shard_012.c", 20995, "FUN_004ef6d0"),
    "worm_attack": ("shard_015.c", 2612, "FUN_00585720"),
}

ANCHORS = (
    ("cap_head", "shard_012.c", "FUN_00507ef0", 34393,
     "void FUN_00507ef0(int param_1,uint param_2,uint param_3)"),
    ("cap_entry", "shard_012.c", "FUN_00507ef0", 34444,
     "FUN_00627307(s_Capture_Base_0068d6b8,&DAT_0095da23 + iVar14,param_1,param_2,0);"),
    ("cap_oldowner", "shard_012.c", "FUN_00507ef0", 34445,
     "local_8 = (uint)(byte)(&DAT_0095da14)[iVar14];"),
    ("cap_recapture", "shard_012.c", "FUN_00507ef0", 34447,
     "local_2c = (uint)((byte)(&DAT_0095da15)[iVar14] == uVar13);"),
    ("cap_cond_p3", "shard_012.c", "FUN_00507ef0", 34692,
     "if (((((param_3 == 0) && (local_2c == 0)) &&"),
    ("cap_cond_flag", "shard_012.c", "FUN_00507ef0", 34693,
     "(((*(uint *)((int)&DAT_0095da40 + iVar14) & 0x40000) == 0 &&"),
    ("cap_cond_prot", "shard_012.c", "FUN_00507ef0", 34694,
     "(iVar7 = FUN_0059a3e0(param_1), iVar7 == 0)))) &&"),
    ("cap_cond_pop", "shard_012.c", "FUN_00507ef0", 34695,
     r"((('\x01' < (char)(&DAT_0095da16)[iVar14] || ((DAT_00985b10 & (&DAT_0095da1a)[iVar14]) != 0))"),
    ("cap_cond_net", "shard_012.c", "FUN_00507ef0", 34696,
     "|| (DAT_00920434 != 0)))) &&"),
    ("cap_cond_dec", "shard_012.c", "FUN_00507ef0", 34697,
     r"(cVar3 = (&DAT_0095da16)[iVar14] + -1, (&DAT_0095da16)[iVar14] = cVar3, cVar3 == '\0')) {"),
    ("cap_destroy", "shard_012.c", "FUN_00507ef0", 34698, "FUN_004e4e10(param_1);"),
    ("cap_owner", "shard_012.c", "FUN_00507ef0", 34704, "(&DAT_0095da14)[iVar14] = bVar10;"),
    ("cap_g18", "shard_012.c", "FUN_00507ef0", 34712, "(&DAT_0095da18)[iVar14] = 0;"),
    ("cap_g7_zero", "shard_012.c", "FUN_00507ef0", 34714, "(&DAT_0095da17)[iVar14] = 0;"),
    ("cap_prev", "shard_012.c", "FUN_00507ef0", 34717, "(&DAT_0095da15)[iVar14] = (char)local_8;"),
    ("cap_g7_50", "shard_012.c", "FUN_00507ef0", 34718, "(&DAT_0095da17)[iVar14] = 0x32;"),
    ("des_head", "shard_012.c", "FUN_004e4e10", 14336, "void FUN_004e4e10(int param_1)"),
    ("des_notify", "shard_012.c", "FUN_004e4e10", 14384,
     "FUN_0059c150(2,local_10,local_c,uVar8);"),
    ("des_sentinel", "shard_012.c", "FUN_004e4e10", 14396, "(&DAT_0095da14)[iVar10] = 0xff;"),
    ("des_move_guard", "shard_012.c", "FUN_004e4e10", 14453,
     "if (param_1 < DAT_00985af4 + -1) {"),
    ("des_move_call", "shard_012.c", "FUN_004e4e10", 14454,
     "FUN_0064bf70(&DAT_0095da10 + param_1 * 0x98,&DAT_0095db40 + param_1 * 0x98,"),
    ("des_move_len", "shard_012.c", "FUN_004e4e10", 14455,
     "DAT_00985af4 * 0x130 + (param_1 * 0x13 + 0x13) * -0x10);"),
    ("des_count_dec", "shard_012.c", "FUN_004e4e10", 14461, "DAT_00985af4 = iVar10;"),
    ("cede_head", "shard_013.c", "FUN_005437d0", 30298,
     "// ==== FUN_005437d0 @ 0x5437d0 size=1141"),
    ("cede_oldowner", "shard_013.c", "FUN_005437d0", 30324, "bVar2 = (&DAT_0095da14)[iVar11];"),
    ("cede_owner", "shard_013.c", "FUN_005437d0", 30410, "(&DAT_0095da14)[iVar11] = bVar10;"),
    ("cede_notify", "shard_013.c", "FUN_005437d0", 30428, "FUN_0059c150(1,iVar12,iVar6,uVar4);"),
    ("cede_g7_50", "shard_013.c", "FUN_005437d0", 30438, "(&DAT_0095da17)[iVar11] = 0x32;"),
    ("cede_prev", "shard_013.c", "FUN_005437d0", 30445, "(&DAT_0095da15)[iVar11] = bVar10;"),
    ("call_airdrop", "shard_012.c", "FUN_004cf4c0", 2181, "FUN_00507ef0(iVar8,uVar14,0);"),
    ("call_combat_a", "shard_015.c", "FUN_00585720", 2723, "FUN_00507ef0();"),
    ("call_combat_b", "shard_015.c", "FUN_0058fa40", 8597, "FUN_00507ef0();"),
    ("call_cede", "shard_013.c", "FUN_00530bd0", 20839, "FUN_005437d0(param_1,param_2);"),
    ("starve_msg", "shard_012.c", "FUN_004ee410", 19989,
     "FUN_0048f100(s_STARVE_0068ccf0,0x4000,0xe,s_starv_sm_pcx_0068cce0,0);"),
    ("starve_prot", "shard_012.c", "FUN_004ee410", 19991,
     r"if (((iVar4 == 0) || ('\x01' < (char)DAT_008f0d60[3])) &&"),
    ("starve_dec", "shard_012.c", "FUN_004ee410", 19992,
     r"(*(char *)(DAT_008f0d60 + 3) = (char)DAT_008f0d60[3] + -1, (char)DAT_008f0d60[3] < '\x01'))"),
    ("starve_destroy", "shard_012.c", "FUN_004ee410", 19994, "FUN_004e4e10(DAT_0068cbb0);"),
    ("visit_dec", "shard_012.c", "FUN_004ef6d0", 20991,
     "*(char *)(DAT_008f0d60 + 3) = (char)DAT_008f0d60[3] + -1;"),
    ("visit_destroy", "shard_012.c", "FUN_004ef6d0", 20995, "FUN_004e4e10();"),
    ("worm_round", "shard_015.c", "FUN_00585720", 2598, "if (9 < DAT_00985afc) {"),
    ("worm_dec", "shard_015.c", "FUN_00585720", 2600,
     "*pcVar24 = (&DAT_0095da16)[(int)local_28 * 0x130] + -1;"),
    ("worm_destroy", "shard_015.c", "FUN_00585720", 2612, "FUN_004e4e10();"),
    ("prot_head", "shard_015.c", "FUN_0059a3e0", 12529,
     "// ==== FUN_0059a3e0 @ 0x59a3e0 size=168"),
    ("prot_scen", "shard_015.c", "FUN_0059a3e0", 12538, "if ((DAT_00985ac4 & 0x20000000) != 0) {"),
    ("prot_flag", "shard_015.c", "FUN_0059a3e0", 12542,
     "if (((&DAT_0095da44)[param_1 * 0x4c] & 0x8000) != 0) {"),
)

EXPECT_CENSUS = [
    ("shard_001.c", 11843, "FUN_0041d480"),
    ("shard_012.c", 2387, "FUN_004d0370"),
    ("shard_012.c", 4165, "FUN_004d3ea0"),
    ("shard_012.c", 11293, "FUN_004e0720"),
    ("shard_012.c", 19994, "FUN_004ee410"),
    ("shard_012.c", 20995, "FUN_004ef6d0"),
    ("shard_012.c", 29426, "FUN_004fddc0"),
    ("shard_012.c", 33705, "FUN_00502cd0"),
    ("shard_012.c", 33744, "FUN_00502cd0"),
    ("shard_012.c", 34698, "FUN_00507ef0"),
    ("shard_013.c", 8816, "FUN_00519b00"),
    ("shard_013.c", 8916, "FUN_00519b00"),
    ("shard_014.c", 27558, "FUN_005823c0"),
    ("shard_015.c", 2612, "FUN_00585720"),
    ("shard_015.c", 15497, "FUN_0059ec90"),
]

_HDR = {}
_LINES = {}


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def shard_list():
    return sorted(os.path.basename(p) for p in
                  glob.glob(os.path.join(GHIDRA, "shard_*.c")))


def pins():
    return {k: sha16(os.path.join(GHIDRA if k.startswith("shard_") else
                                  os.path.join(ROOT, "evidence"), k))
            for k in PINS}


def _load(rel):
    if rel not in _HDR:
        path = os.path.join(GHIDRA, rel)
        lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
        hdrs = []
        for i, ln in enumerate(lines, 1):
            if ln.startswith("// ==== "):
                m = re.match(r"// ==== (\S+) @ 0x[0-9a-f]+ size=(\d+)", ln)
                if m:
                    hdrs.append((i, m.group(1), int(m.group(2))))
        _HDR[rel], _LINES[rel] = hdrs, lines
    return _HDR[rel], _LINES[rel]


def enclosing(rel, line):
    hdrs, _ = _load(rel)
    cur = None
    for i, name, _s in hdrs:
        if i <= line:
            cur = name
        else:
            break
    return cur


def anchor_report():
    out = {}
    for name, rel, fn, line, tok in ANCHORS:
        _, lines = _load(rel)
        ok = (1 <= line <= len(lines) and lines[line - 1].strip() == tok
              and enclosing(rel, line) == fn)
        out[name] = {"ok": ok, "line": line, "fn": enclosing(rel, line)}
    return out


def guard_text():
    _, lines = _load("shard_012.c")
    a, b = GUARD_SPAN
    return "\n".join(lines[a - 1:b])


def guard_terms():
    txt = guard_text()
    return {t: (t in txt) for t in GUARD_TERMS}


def destroy_census():
    sites = []
    for p in sorted(glob.glob(os.path.join(GHIDRA, "shard_*.c"))):
        rel = os.path.basename(p)
        lines = open(p, encoding="utf-8", errors="replace").read().splitlines()
        for i, ln in enumerate(lines, 1):
            if ("FUN_004e4e10(" in ln and not ln.startswith("//")
                    and "void FUN_004e4e10" not in ln):
                sites.append((rel, i, enclosing(rel, i)))
    return sites


def census_lines_ok():
    """Re-read every EXPECT_CENSUS line from its shard: it must be a live
    FUN_004e4e10( call inside the named function (no pinned line number is
    taken on trust)."""
    for rel, line, fn in EXPECT_CENSUS:
        _h, lines = _load(rel)
        if not (1 <= line <= len(lines)
                and "FUN_004e4e10(" in lines[line - 1]
                and not lines[line - 1].lstrip().startswith("//")
                and enclosing(rel, line) == fn):
            return False
    return True


def cede_no_pop():
    """FUN_005437d0 body (header .. next header): count references to the pop
    array DAT_0095da16; the cede path must contain none (no pop change)."""
    hdrs, lines = _load("shard_013.c")
    start = next((i for i, n, _s in hdrs if n == "FUN_005437d0"), None)
    end = next((i for i, _n, _s in hdrs if start and i > start), len(lines) + 1)
    refs = [i for i in range(start or 0, end) if "DAT_0095da16" in lines[i - 1]]
    return {"span": [start, end - 1], "pop_refs": refs, "ok": start is not None and not refs}


def cede_record(rec, new_owner):
    """FUN_005437d0 :30410 owner := param_2, prev := old, g7 := 0x32, pop kept."""
    new = dict(rec)
    new["prev"] = rec["owner"]
    new["owner"] = new_owner
    new["g7"] = 0x32
    return new


# --- the decoded law -------------------------------------------------------
def capture_law(pop, prev_owner, new_owner, flag_40000=False, protected=False,
                human_seen=False, net=False, param_3=0, recapture=None):
    """FUN_00507ef0 :34692-34718 -> (outcome, pop_after)."""
    if recapture is None:
        recapture = (prev_owner == new_owner)
    pre = ((param_3 == 0) and (not recapture) and (not flag_40000)
           and (not protected))
    if pre and ((pop > 1) or human_seen or net):
        pop = pop - 1
        if pop == 0:
            return "destroy", 0
        return "capture", pop
    return "capture", pop


def capture_record(rec, new_owner, human_seen=False, net=False, **kw):
    out, pop = capture_law(rec["pop"], rec["prev"], new_owner,
                           human_seen=human_seen, net=net, **kw)
    if out == "destroy":
        return "destroy", None
    new = dict(rec)
    new["owner"] = new_owner
    new["pop"] = pop
    new["g18"] = 0
    if rec["prev"] == new_owner:
        new["g7"] = 0
    else:
        new["prev"] = rec["owner"]
        new["g7"] = 0x32
    return "capture", new


def starve_law(pop, protected=False):
    """FUN_004ee410 :19991-19997 -> (outcome, pop_after)."""
    if (not protected) or (pop > 1):
        pop = pop - 1
        if pop < 1:
            return "destroy", 0
        return "starve", pop
    return "nostarve", pop


def destroy_len(count, k):
    """FUN_004e4e10 :14455 length token: count*0x130 + (k*0x13+0x13)*-0x10."""
    return count * 0x130 + (k * 0x13 + 0x13) * -0x10


def destroy_array(recs, k):
    """FUN_004e4e10 :14453-14461: memmove rec[k+1..] down one slot, count-1."""
    return recs[:k] + recs[k + 1:]


def destroy_last_array(recs, k):
    """The REFUTED B10/basefound reading: last record into the freed slot."""
    r = list(recs)
    r[k] = r[-1]
    r.pop()
    return r


# --- corpus ----------------------------------------------------------------
def parse_snapshots(path):
    snap = {}
    rows = 0
    for ln in open(path, encoding="utf-8"):
        t = ln.split()
        if not t or t[0] != "BASESNAP":
            continue
        d = dict(kv.split("=", 1) for kv in t[1:] if "=" in kv)
        e = {"i": int(d["i"]), "y": int(d["y"]), "owner": int(d["owner"]),
             "pop": int(d["pop"]), "x": int(d["x"]), "y2": int(d["y2"]),
             "head": int(d["head"]), "min": int(d["min"])}
        snap.setdefault(e["y"], []).append(e)
        rows += 1
    for y in snap:
        snap[y].sort(key=lambda e: e["i"])
    return snap, rows


def queue_rows(path):
    q = {}
    for ln in open(path, encoding="utf-8"):
        t = ln.split()
        if not t or t[0] != "QUEUE":
            continue
        d = dict(kv.split("=", 1) for kv in t[1:] if "=" in kv)
        q.setdefault(int(d["y"]), []).append(
            {"base": int(d["base"]), "owner": int(d["owner"]),
             "x": int(d["bx"]), "y2": int(d["by"])})
    return q


def corpus_events(snap):
    ys = sorted(snap)
    adds, destroys, transfers = [], [], []
    for a, b in zip(ys, ys[1:]):
        A, B = snap[a], snap[b]
        ta = [(e["x"], e["y2"]) for e in A]
        tb = [(e["x"], e["y2"]) for e in B]
        map_a = {(e["x"], e["y2"]): (i, e) for i, e in enumerate(A)}
        map_b = {(e["x"], e["y2"]): (i, e) for i, e in enumerate(B)}
        new_tiles = [t for t in tb if t not in map_a]
        gone = [t for t in ta if t not in map_b]
        for t in new_tiles:
            i, e = map_b[t]
            adds.append((b, e["x"], e["y2"], e["owner"], i))
        if new_tiles:
            if len(new_tiles) != 1 or [(e["x"], e["y2"]) for e in B[:-1]] != ta:
                destroys.append({"y": b, "k": -1, "tile": None, "owner": None,
                                 "pop": None, "shiftleft": False,
                                 "bad_add": True})
            else:
                adds[-1] = adds[-1][:4]
        for t in gone:
            k, e = map_a[t]
            destroys.append({
                "y": b, "k": k, "tile": t, "owner": e["owner"], "pop": e["pop"],
                "shiftleft": tb == ta[:k] + ta[k + 1:],
                "movelast": (len(ta) >= 2 and
                             tb == ta[:k] + [ta[-1]] + ta[k + 1:-1])})
        for t in ta:
            if t in map_b:
                i, ea = map_a[t]
                j, eb = map_b[t]
                if ea["owner"] != eb["owner"]:
                    transfers.append({
                        "y": b, "x": eb["x"], "y2": eb["y2"], "i": j,
                        "old": ea["owner"], "new": eb["owner"],
                        "pop_before": ea["pop"], "pop_after": eb["pop"],
                        "delta": eb["pop"] - ea["pop"]})
    return adds, destroys, transfers


def prod_transitions_line():
    for ln in open(os.path.join(ROOT, "evidence", "p58_prod.txt"), encoding="utf-8"):
        if ln.startswith("SNAPSHOT TRANSITIONS:"):
            return ln.strip()
    return ""


def save_inputs(tiles):
    """m54b_clean.SAV: tile +4 seen byte per event tile and human unit tiles."""
    from . import save as sosave
    sv = sosave.parse(os.path.join(ROOT, SAV_REL))
    g = sv.grid_off

    def tile4(x, y):
        rec = (sv.width // 2) * y + (x >> 1)
        return sv.data[g + rec * 44 + 4]

    units = sorted((u["x"], u["y"]) for u in sv.units if u["owner"] == 3)
    return {"width": sv.width, "height": sv.height,
            "tile4": {"%d,%d" % (x, y): tile4(x, y) for (x, y) in tiles},
            "human_units": units}


def trace_state():
    with open(os.path.join(ROOT, "evidence", "trace_p58a.jsonl"), encoding="utf-8") as fh:
        rows = [json.loads(l) for l in fh if l.strip()]
    st = rows[0]["state"]
    moves = sum(len(r.get("moves", [])) for r in rows[1:])
    return {"player": st["player"], "player_mask": st["player_mask"],
            "human_mask": st["player_mask"] & 0xff, "moves": moves,
            "rows": len(rows) - 1, "orders_per_turn": rows[0].get("orders_per_turn")}


def manhattan(a, b, w=64):
    dx = abs(a[0] - b[0])
    dx = min(dx, w - dx)
    return dx + abs(a[1] - b[1])

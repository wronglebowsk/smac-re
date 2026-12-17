"""sim.govchoicecore - B112 (slice P69): governor item-choice law decode + 216-event corpus.

Pure text reads: evidence/p58_prod.txt (oracle, pin sha16 9e0f1a60694070c7),
evidence/p58_gdb_a.log (216 QUEUE + 574 BASESNAP lines), ghidra_out/shard_012.c
(FUN_004f6030 body 24338-29064), ghidra_out/index.csv, sim/ai.py POLICY_ITEMS.
No box, no /proc, no gdb, no game-binary load.
"""
import hashlib
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD = os.path.join(ROOT, "evidence", "p58_prod.txt")
GDB = os.path.join(ROOT, "evidence", "p58_gdb_a.log")
SHARD = os.path.join(ROOT, "ghidra_out", "shard_012.c")
INDEX = os.path.join(ROOT, "ghidra_out", "index.csv")
AI = os.path.join(ROOT, "sim", "ai.py")

PINS = {"p58_prod.txt": "9e0f1a60694070c7",
        "p58_gdb_a.log": "fcbec079caa07052",
        "shard_012.c": "d24d8a7353bbfb21"}
FUNC = {"addr": "0x004f6030", "size": 30475, "header_line": 24338,
        "end_line": 29065, "body": (24342, 29064), "e5ae0": (14812, 14898),
        "calls": [14831, 14849, 14872, 14874, 14880, 14884, 14892],
        "head_store": 14650, "ret_line": 29061}
FAC1_BOUND = 0x27
FAC2_OFF = 0x27
FAC2_BOUND = 0x21
DESIGN_STRIDE = 0x34
FORMULA = ("0x400", "0x400", 8, 8)
ADVISOR_PENALTY = 100000
SLOT_VALUES = (-38, 99999, 99999)
CAPTURED_ADDRS = {0x95da10: "x", 0x95da12: "y", 0x95da14: "owner",
                  0x95da16: "pop", 0x95da50: "min", 0x95da60: "head"}
MISSING_REQUIRED = [0x95da9c, 0x94e7a8, 0x927a68, 0x94d828, 0x94d650,
                    0x94d434, 0x94d448, 0x94eda8, 0x94e5a8, 0x984d4c,
                    0x984d44, 0x98adb2, 0x933282, 0x8f0d60, 0x94de84, 0x95daa4]
SNAP_KEYS = ("y", "r", "i", "owner", "pop", "x", "y2", "head", "min")
QUEUE_KEYS = ("y", "r", "base", "owner", "item", "head_before", "min", "bx", "by")
DIGEST_PIN = "84cba8762bdc1283"
P58_PASS_PIN = "5eca84b5e553b6ee"

QUESTION = ("the governor's score reads per-base buildings (0x95da9c), faction "
            "tech/strategy/energy tables (0x94e7a8/0x927a68/0x94d828) and player "
            "state DAT_008f0d60 that the P58 capture does not record (owner/pop/x/y/"
            "head/min only) - will a capture that snapshots base buildings + faction "
            "tech/energy at each visit be provided?")

# (line, exact substring) anchors read out of shard_012.c; a name-only grep does not pass.
ANCHORS = {
    "G2": [
        (24526, "if ((int)param_1 < 0) {"),
        (24528, "local_c8 = (int *)0x1;"),
        (24530, "iVar7 = -1 - (int)param_1;"),
        (24543, "local_9c = (uint)(short)(&DAT_0095da12)[iVar7 * 0x98];"),
        (24544, "local_84 = (byte *)(int)(short)(&DAT_0095da10)[iVar7 * 0x98];"),
        (24545, "bVar15 = (&DAT_0095da14)[iVar7 * 0x130];"),
        (24548, "local_2c = (byte *)(uint)((*(byte *)(DAT_0092ae14 + iVar7 * 0x2c) & 0xe0) < 0x60);"),
        (24551, "bVar1 = (&DAT_0094eda8)[uVar22 + iVar7];"),
        (24619, r"if ((&DAT_0094e5a8)[iVar9 + iVar7] != '\0') {"),
    ],
    "G3": [
        (25668, "local_124[2] = (byte *)0xf423f;"),
        (25672, "(&local_108)[iVar9] = (byte *)((-(uint)(iVar9 != 0) & 0x186c5) - 0x26);"),
        (25674, "} while (iVar9 < 3);"),
        (25675, "if ((int)(&DAT_0094e484)[(int)pbVar19 * 0x82f] < 0x200) {"),
        (25686, "local_34 = (int)local_18 * 0x34;"),
        (25687, "bVar15 = (&DAT_0098adb2)[local_34];"),
        (25696, "pbVar20 = (byte *)(((byte)(&DAT_0098adb1)[local_34] + 2) * 0x100);"),
        (27467, "local_108 = local_18;"),
        (27483, "(&local_108)[iVar9] = local_18;"),
        (28574, "(&local_108)[iVar16] = (byte *)-(int)pbVar10;"),
        (28581, "} while ((int)local_1c < 0x27);"),
        (28613, "local_20 = (byte *)((int)param_1 + 0x27);"),
        (28954, "*(int *)((int)&local_108 + iVar9) = -local_d4;"),
        (28990, "*(int *)((int)&local_108 + iVar9) = iVar16;"),
        (29010, "} while ((int)param_1 < 0x21);"),
    ],
    "G4": [
        (24978, "if (iVar16 < -0x26) {"),
        (24979, "puVar12 = (uint *)((int)local_5c0 - (iVar16 * 4 + 0x9c));"),
        (24980, "*puVar12 = *puVar12 | (uint)local_28;"),
        (25700, "if ((((local_1c == (byte *)0x8) && (bVar1 == 8)) &&"),
        (25701, "((*(uint *)(DAT_008f0d60 + 0x18) & 0x2000000) == 0)) && (2 < DAT_00985aec)) {"),
        (27379, "pbVar20 = (byte *)(((iVar9 + iVar16 * iVar21) * (int)pbVar20) / (iVar16 * iVar21));"),
        (27408, "uVar22 = 0x200;"),
        (27421, "uVar22 = 0x400000;"),
        (27435, "uVar22 = 0x800000;"),
        (27447, "uVar22 = uVar22 | 0x80000;"),
        (27449, "if ((*(uint *)(DAT_008f0d60 + 0x1c) & uVar22) != uVar22) goto LAB_004fb542;"),
        (27460, "pbVar10 = pbVar10 + 100000;"),
        (27462, "if ((int)pbVar10 <= (int)local_124[0]) {"),
        (27464, "(((-1 < (int)local_108 || (2 < (int)local_24)) && ((int)pbVar20 < (int)local_e4)))) {"),
        (27480, "iVar9 = (local_88 != 0) + 1;"),
        (27481, "if ((int)local_30 <= (int)local_124[iVar9]) {"),
        (28623, "local_6c = local_5c0[(int)param_1] & (uint)local_28;"),
        (28626, "iVar16 = 0x100;"),
        (28633, "(int)(char)DAT_008f0d60[3]) - DAT_00985afc / 0x32) + local_bc + local_94 +"),
        (28700, "iVar16 = (int)(iVar16 * 7 + (iVar16 * 7 >> 0x1f & 7U)) >> 3;"),
        (28726, "if (((local_b4 == 0) && ((int)param_1 < 0x1f)) &&"),
        (28730, "iVar16 = iVar16 * 2;"),
        (28765, "local_ac = (byte *)((int)local_30 * iVar16 * 0x20);"),
        (28766, "local_58 = -((int)param_1 + 0x27);"),
        (28780, "iVar16 = ((iVar21 + iVar25 * (&DAT_00984d44)[iVar9 * 0xc]) * iVar16) /"),
        (28784, "iVar16 = ((*(int *)(&DAT_0094d828 + iVar7) + 8) * (int)local_30 * iVar16 * 0x20) /"),
        (28785, "(int)(((local_64 - (int)local_68) + 3) * (int)(local_cc + 8));"),
        (28799, "iVar21 = 2;"),
        (28807, "pbVar10 = (byte *)((((iVar21 * iVar16 * 0x400) / (iVar25 + 0x400)) * 8) / (iVar18 + 8));"),
        (28815, "pbVar10 = (byte *)((int)((int)pbVar10 * 3 + ((int)pbVar10 * 3 >> 0x1f & 3U)) >> 2);"),
        (28842, "pbVar10 = (byte *)((int)pbVar10 * 2);"),
        (28951, "pbVar20 = pbVar10 + 100000;"),
    ],
    "G5": [
        (29012, "pbVar10 = local_108;"),
        (29016, "*param_2 = local_104;"),
        (29023, "*param_3 = local_100;"),
        (29027, "if (((int)pbVar10 < 0) ||"),
        (29028, r"((&DAT_0092b950)[(uint)(byte)(&DAT_0098adad)[(int)pbVar10 * 0x34] * 0x10] == '\0')) {"),
        (29036, "uVar22 = 99999;"),
        (29044, "iVar7 = FUN_005a73f0();"),
        (29046, r"(((cVar2 = *pcVar23, cVar2 == '\x02' || (cVar2 == '\x03')) || (cVar2 == '\x01')))) &&"),
        (29047, "(((pcVar23[6] & 4U) != 0 && ((byte)pcVar23[-1] < uVar22)))) {"),
        (29059, "*param_4 = local_124[0];"),
        (29061, "return pbVar10;"),
    ],
}

YEAR_RE = re.compile(r"\s+y=(\d+) bases=(\d+) queue_events=(\d+)")
CAL_RE = re.compile(r"\s+b(\d+) tile=\((\d+),(\d+)\) owner=(\d+)\s+(.*)$")
SNAP_RE = re.compile(r"BASESNAP y=(\d+) r=(\d+) i=(\d+) owner=(\d+) pop=(-?\d+) x=(-?\d+) y2=(-?\d+) head=(-?\d+) min=(-?\d+)")
Q_RE = re.compile(r"QUEUE y=(\d+) r=(\d+) base=(\d+) owner=(\d+) item=(-?\d+) head_before=(-?\d+) min=(-?\d+) bx=(-?\d+) by=(-?\d+)")
SUMMARY_RE = re.compile(r"QUEUE SUMMARY item counts: (.*)$")
ITEM0_RE = re.compile(r"ITEM0 Colony Pod choices \(y base owner tile hb\): (.*)$")
TUP_RE = re.compile(r"\((\d+) b(\d+) o(\d+) \((\d+),(\d+)\) hb(-?\d+)\)")


def sha16(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def parse_prod():
    text = open(PROD, encoding="utf-8").read()
    lines = text.splitlines()
    year_rows, cal, cur = [], [], None
    for ln in lines:
        m = YEAR_RE.match(ln)
        if m:
            cur = {"y": int(m.group(1)), "bases": int(m.group(2)),
                   "qe": int(m.group(3)), "arrows": 0}
            year_rows.append(cur)
            continue
        m = CAL_RE.match(ln)
        if m and cur is not None:
            b, x, y, o, chain = m.groups()
            vals = [int(re.match(r"(-?\d+)", p).group(1)) for p in chain.strip().split("->")]
            for i in range(len(vals) - 1):
                cal.append({"y": cur["y"], "b": int(b), "x": int(x), "y2": int(y),
                            "owner": int(o), "hb": vals[i], "item": vals[i + 1]})
            cur["arrows"] += len(vals) - 1
    summary = {}
    for ln in lines:
        m = SUMMARY_RE.search(ln)
        if m:
            for k, v in re.findall(r"(-?\d+):(\d+)", m.group(1)):
                summary[int(k)] = int(v)
    item0, item0_raw = None, None
    for ln in lines:
        m = ITEM0_RE.search(ln)
        if m:
            item0_raw = m.group(1)
            item0 = [tuple(int(x) for x in t) for t in TUP_RE.findall(m.group(1))]
    heads = None
    for ln in lines:
        m = re.search(r"run changed (\d+) unchanged (\d+) \(all (\d+) changed/(\d+) unchanged\)", ln)
        if m:
            heads = tuple(int(x) for x in m.groups())
    pass_line, pass_gates = None, None
    for ln in lines:
        m = re.match(r"^PASS P58-ANS: (\d+)/(\d+) gates  digest ([0-9a-f]{16})$", ln)
        if m:
            pass_line = ln
            pass_gates = (int(m.group(1)), int(m.group(2)), m.group(3))
    return {"lines": lines, "years": year_rows, "cal": cal, "summary": summary,
            "item0": item0, "item0_raw": item0_raw, "heads": heads,
            "pass_line": pass_line, "pass_gates": pass_gates,
            "pin_head": "evidence/p58_gdb_a.log sha16 fcbec079caa07052" in text}


def parse_gdb():
    snaps, qs = [], []
    for ln in open(GDB, encoding="utf-8"):
        m = SNAP_RE.match(ln)
        if m:
            y, r, i, o, pop, x, y2, head, mn = (int(v) for v in m.groups())
            snaps.append({"y": y, "r": r, "i": i, "owner": o, "pop": pop,
                          "x": x, "y2": y2, "head": head, "min": mn})
            continue
        m = Q_RE.match(ln)
        if m:
            y, r, b, o, item, hb, mn, bx, by = (int(v) for v in m.groups())
            qs.append({"y": y, "r": r, "base": b, "owner": o, "item": item,
                       "head_before": hb, "min": mn, "bx": bx, "by": by})
    return snaps, qs


def derive_keys():
    snap_k = queue_k = None
    for ln in open(GDB, encoding="utf-8"):
        if snap_k is None and ln.startswith("BASESNAP "):
            snap_k = tuple(re.findall(r"(\w+)=", ln))
        if queue_k is None and ln.startswith("QUEUE "):
            queue_k = tuple(re.findall(r"(\w+)=", ln))
        if snap_k and queue_k:
            break
    return snap_k, queue_k


def corpus():
    prod = parse_prod()
    snaps, qlog = parse_gdb()
    y2150 = [q for q in qlog if q["y"] == 2150]
    rest = [q for q in qlog if q["y"] != 2150]
    snap_by = {(s["y"], s["x"], s["y2"]): s for s in snaps}
    snap_k, queue_k = derive_keys()
    events = []
    for q in qlog:
        s = snap_by.get((q["y"], q["bx"], q["by"])) if q["y"] != 2150 else None
        events.append({"y": q["y"], "r": q["r"], "base": q["base"], "owner": q["owner"],
                       "x": q["bx"], "y2": q["by"], "hb": q["head_before"],
                       "item": q["item"], "min": q["min"],
                       "pop": s["pop"] if s else None, "has_snap": s is not None})
    hist = {}
    for e in events:
        hist[e["item"]] = hist.get(e["item"], 0) + 1
    item0 = [e for e in events if e["item"] == 0]
    switches = [e for e in item0 if e["hb"] != 0]
    cal_key = sorted((e["y"], e["owner"], e["x"], e["y2"], e["hb"], e["item"]) for e in prod["cal"])
    rest_key = sorted((q["y"], q["owner"], q["bx"], q["by"], q["head_before"], q["item"]) for q in rest)
    derived_item0 = sorted((e["y"], e["b"], e["owner"], e["x"], e["y2"], e["hb"])
                           for e in prod["cal"] if e["item"] == 0)
    ev_item0 = sorted((e["y"], e["owner"], e["x"], e["y2"], e["hb"])
                      for e in events if e["item"] == 0)
    cal_item0 = sorted((e["y"], e["owner"], e["x"], e["y2"], e["hb"])
                       for e in prod["cal"] if e["item"] == 0)
    return {
        "prod": prod, "snaps": snaps, "qlog": qlog, "y2150": y2150, "rest": rest,
        "events": events, "hist": hist, "snap_keys": snap_k, "queue_keys": queue_k,
        "cal_eq": len(cal_key) == len(rest_key) and cal_key == rest_key,
        "cal_years_ok": [yr["y"] for yr in prod["years"]] == list(range(2151, 2181)),
        "arrows_eq": all(yr["arrows"] == yr["qe"] for yr in prod["years"]),
        "n_cal": len(prod["cal"]), "n_y2150": len(y2150), "n": len(events),
        "hist_eq": hist == prod["summary"] and sum(prod["summary"].values()) == 216,
        "n_item0": len(item0), "n_switch": len(switches),
        "switches": switches,
        "item0_derived": derived_item0,
        "events_item0_ok": (ev_item0 == cal_item0 and len(ev_item0) == len(item0)),
        "item0_line": sorted(tuple(t) for t in (prod["item0"] or [])),
        "baseline_stay": sum(1 for e in events if e["item"] == e["hb"]),
        "core_baseline": sum(1 for e in item0 if e["item"] == e["hb"]),
        "joins": sum(1 for e in events if e["has_snap"]),
        "keys_ok": snap_k == SNAP_KEYS and queue_k == QUEUE_KEYS,
    }


def decode():
    lines = open(SHARD, encoding="utf-8", errors="replace").read().splitlines()
    a, b = FUNC["body"]
    body = "\n".join(lines[a - 1:b])
    out = {"fails": {}, "n_anchors": 0}
    for g in ("G2", "G3", "G4", "G5"):
        out["fails"][g] = [(ln, sub) for (ln, sub) in ANCHORS[g] if sub not in lines[ln - 1]]
        out["n_anchors"] += len(ANCHORS[g])
    out["neg_param_count"] = body.count("-1 - (int)param_1")
    out["header_ok"] = lines[FUNC["header_line"] - 1] == "// ==== FUN_004f6030 @ 0x4f6030 size=30475"
    out["end_ok"] = "// ==== FUN_004fd860 @ 0x4fd860 size=78" in lines[FUNC["end_line"] - 1]
    out["calls"] = [i + 1 for i, l in enumerate(lines)
                    if "FUN_004f6030(" in l and i + 1 != 24342]
    out["calls_ok"] = (out["calls"] == FUNC["calls"] and
                       all(FUNC["e5ae0"][0] <= c <= FUNC["e5ae0"][1] for c in out["calls"]))
    out["head_store_ok"] = "(&DAT_0095da60)[param_1 * 0x4c] = param_2;" in lines[FUNC["head_store"] - 1]
    out["index_ok"] = "0x004f6030,FUN_004f6030,30475," in open(INDEX, encoding="utf-8").read()
    # parsed decode terms
    m = re.search(r"\(&local_108\)\[iVar9\] = \(byte \*\)\(\(-\(uint\)\(iVar9 != 0\) & (0x[0-9a-f]+)\) - (0x[0-9a-f]+)\);", lines[25672 - 1])
    if m:
        c1, c2 = int(m.group(1), 16), int(m.group(2), 16)
        out["slot_values"] = tuple((-(0 if i == 0 else 1) & c1) - c2 for i in range(3))
    out["fac1"] = int(re.search(r"while \(\(int\)local_1c < (0x[0-9a-f]+)\);", lines[28581 - 1]).group(1), 16)
    out["fac2_off"] = int(re.search(r"\(\(int\)param_1 \+ (0x[0-9a-f]+)\);", lines[28613 - 1]).group(1), 16)
    out["fac2_bound"] = int(re.search(r"while \(\(int\)param_1 < (0x[0-9a-f]+)\);", lines[29010 - 1]).group(1), 16)
    out["stride"] = int(re.search(r"local_34 = \(int\)local_18 \* (0x[0-9a-f]+);", lines[25686 - 1]).group(1), 16)
    m = re.search(r"\* (0x[0-9a-f]+)\) / \(iVar25 \+ (0x[0-9a-f]+)\)\) \* (\d+)\) / \(iVar18 \+ (\d+)\)",
                  lines[28807 - 1])
    out["formula"] = (m.group(1), m.group(2), int(m.group(3)), int(m.group(4))) if m else None
    out["advisor_ok"] = ("+ 100000" in lines[27460 - 1] and "+ 100000" in lines[28951 - 1]
                         and ADVISOR_PENALTY == 100000)
    out["dup_ok"] = (re.search(r"iVar16 \* 4 \+ (0x[0-9a-f]+)\)", lines[24979 - 1]).group(1) == "0x9c"
                     and 0x9c // 4 == 0x27)
    addrs = {}
    for mm in re.finditer(r"DAT_([0-9a-f]{8})", body):
        k = int(mm.group(1), 16)
        addrs[k] = addrs.get(k, 0) + 1
    out["globals_count"] = len(addrs)
    out["captured_present"] = sorted(a0 for a0 in CAPTURED_ADDRS if addrs.get(a0, 0) > 0)
    out["missing_present"] = sorted(a0 for a0 in MISSING_REQUIRED if addrs.get(a0, 0) > 0)
    out["missing_absent"] = sorted(a0 for a0 in MISSING_REQUIRED if addrs.get(a0, 0) == 0)
    out["missing_refs"] = {hex(a0): addrs.get(a0, 0) for a0 in MISSING_REQUIRED}
    out["rng_count"] = len(re.findall(r"_rand|FUN_00625|999fa0", body))
    out["anchor_digest"] = hashlib.sha256(
        "|".join("%s:%d:%s" % (g, ln, sub) for g in sorted(ANCHORS)
                 for (ln, sub) in ANCHORS[g]).encode()).hexdigest()[:16]
    return out


def build():
    c = corpus()
    d = decode()
    pol_ok = 'POLICY_ITEMS = {0: "Colony Pod", 2: "Scout Patrol"}' in open(AI, encoding="utf-8").read()
    c["policy_items_ok"] = pol_ok
    rows = []
    for e in c["events"]:
        rows.append([e["y"], e["base"], e["owner"], e["x"], e["y2"], e["pop"],
                     e["min"], e["hb"], e["item"], None, e["hb"],
                     int(e["item"] == e["hb"])])
    cap_keys = set(SNAP_KEYS) | set(QUEUE_KEYS)
    missing_fields = [hex(a0) for a0 in MISSING_REQUIRED if hex(a0) not in cap_keys]
    # evaluable = every required scoring input is recorded by the capture schema;
    # with any required input missing no event can be scored.
    evaluable = len(c["events"]) if not missing_fields else 0
    blocked = bool(d["missing_present"] and not d["missing_absent"]
                   and len(d["captured_present"]) == len(CAPTURED_ADDRS)
                   and c["keys_ok"] and evaluable == 0)
    art = {
        "schema": "smac-govchoice/1",
        "verdict": "BLOCKED" if blocked else "UNMODELED",
        "question": QUESTION,
        "pins": dict(PINS, func_size=FUNC["size"], header_line=FUNC["header_line"],
                     index_ok=d["index_ok"]),
        "anchors": {"n": d["n_anchors"], "digest": d["anchor_digest"],
                    "fails": {g: len(v) for g, v in d["fails"].items()}},
        "law": {"item_encoding": {"unit": "design id 0..511", "facility": "-(record 1..71)"},
                "slot_values": list(d.get("slot_values") or []),
                "fac1_bound": d["fac1"], "fac2_off": d["fac2_off"],
                "fac2_bound": d["fac2_bound"], "design_stride": d["stride"],
                "formula": list(d["formula"] or []),
                "advisor_penalty": ADVISOR_PENALTY,
                "globals_count": d["globals_count"],
                "missing_refs": d["missing_refs"],
                "captured_addrs": [hex(a0) for a0 in CAPTURED_ADDRS],
                "rng_count": d["rng_count"]},
        "corpus": {"n": c["n"], "calendar": c["n_cal"], "y2150": c["n_y2150"],
                   "item0": c["n_item0"], "switches": c["n_switch"],
                   "baseline_stay": c["baseline_stay"],
                   "core_baseline": c["core_baseline"],
                   "joins": c["joins"]},
        "rates": {"law_match": None, "law_denominator": c["n"],
                  "law_evaluable": evaluable, "missing_fields": missing_fields,
                  "baseline_stay": c["baseline_stay"], "baseline_denominator": c["n"],
                  "core_item0": c["n_item0"], "core_switch": c["n_switch"],
                  "core_baseline": c["core_baseline"]},
        "events": rows,
    }
    blob = __import__("json").dumps(art, sort_keys=True, separators=(",", ":")).encode()
    dg = hashlib.sha256(blob).hexdigest()[:16]
    return art, blob, dg, c, d

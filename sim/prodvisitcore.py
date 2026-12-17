"""sim.prodvisitcore - B107 (slice P65): statically decoded production-visit parts.

Reads ONLY the Ghidra dump text (ghidra_out/shard_*.c).  Models the
B100-decoded pieces of the production-visit phase:

  * within-turn order FUN_005208f0: FUN_00520540 (production visit) ->
    FUN_00556690 (AI strategy) -> FUN_005a1ad0 (unit order); FUN_00520540
    loops the faction's bases and calls FUN_004f5a70(i), which calls the
    visit FUN_004ef6d0();
  * the visit's prelude: income add (+0x20 += +0x68, shard_012.c:20695),
    the governor gate (:20700-20706) -> FUN_004e5ae0() (:20707) ->
    FUN_004f6030 (:14831) then FUN_004e5560 (:14832, head store :14650),
    the pay loop while head != -0x26 (:20711) with price
    FUN_004e40a0() * FUN_005ac950() (:20715,:20720) and the storage gate
    storage < price (:20722), and the colony-pod branch predicate
    (plan==8 && world_byte==1 && capacity>1, :20737-20738);
  * founder plan caps 3/4/5 from the FUN_0059ce10 _rand()%3 prelude;
  * the two FUN_0055f650 callers (shard_013.c:2170 FUN_0050d140,
    shard_014.c:13716 FUN_0056cdf0).

OUT OF SCOPE (never modeled here): which item the governor FUN_004f6030
chooses (choice is None / UNMODELED) and the founder-call capture
(FUN_0055f650 execution); those belong to P58-ANS/B111.
"""
import glob
import hashlib
import os
import re
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GHIDRA = os.path.join(ROOT, "ghidra_out")
SHA_TOKENS = ("shard_012.c", "shard_013.c", "shard_014.c", "shard_015.c")
PINS = {"shard_012.c": "d24d8a7353bbfb21", "shard_013.c": "96c24279b0fe7a31",
        "shard_014.c": "f2d37c1231a38f1b", "shard_015.c": "fcfcc641560d1d64"}
PAY_SENTINEL = -0x26
GOVERNOR_GATE_TOKENS = (
    "uVar12 = 1 << (bVar8 & 0x1f);",
    "uVar10 = _DAT_00985b10 & 0xff & uVar12;",
    "((*(uint *)(psVar22 + 0x1c) & 1) != 0",
    "((*(uint *)(psVar22 + 0x1c) & 0x80000000) != 0)",
    "((*(uint *)(psVar22 + 0x18) & 0x80000000) == 0)",
    "((*(byte *)(psVar22 + 0x18) & 8) != 0",
    "(*(byte *)(iVar3 + 8) & 2) == 0 || (7 < (*(byte *)(iVar3 + 2) & 0xf))",
    "(uVar10 == 0)",
)

ANCHORS = (
    ("income_add", "shard_012.c", "FUN_004ef6d0",
     "*(int *)(psVar22 + 0x20) = *(int *)(psVar22 + 0x20) + *(int *)(psVar22 + 0x68);", 20695),
    ("governor_call", "shard_012.c", "FUN_004ef6d0", "FUN_004e5ae0();", 20707),
    ("pay_loop", "shard_012.c", "FUN_004ef6d0", "while (iVar3 != -0x26) {", 20711),
    ("price_a", "shard_012.c", "FUN_004ef6d0", "iVar3 = FUN_004e40a0();", 20715),
    ("price_b", "shard_012.c", "FUN_004ef6d0", "iVar4 = FUN_005ac950();", 20720),
    ("storage_gate", "shard_012.c", "FUN_004ef6d0",
     "if (*(int *)(DAT_008f0d60 + 0x20) < iVar3 * iVar4) {", 20722),
    ("gov_call_site", "shard_012.c", "FUN_004e5ae0",
     "uVar3 = FUN_004f6030(param_1,0,0,0);", 14831),
    ("head_store_call", "shard_012.c", "FUN_004e5ae0",
     "FUN_004e5560(param_1,uVar3);", 14832),
    ("head_store", "shard_012.c", "FUN_004e5560",
     "(&DAT_0095da60)[param_1 * 0x4c] = param_2;", 14650),
    ("order_visit", "shard_013.c", "FUN_005208f0", "FUN_00520540(param_1);", 11659),
    ("order_strategy", "shard_013.c", "FUN_005208f0", "FUN_00556690(param_1);", 11666),
    ("order_unit", "shard_013.c", "FUN_005208f0", "FUN_005a1ad0(param_1,", 11668),
    ("loop_visit", "shard_013.c", "FUN_00520540", "iVar2 = FUN_004f5a70(iVar1);", 11570),
    ("visit_call", "shard_012.c", "FUN_004f5a70", "FUN_004ef6d0();", 24182),
    ("ai_turn_order", "shard_014.c", "FUN_0056d0c0", "iVar3 = FUN_0056cdf0(iVar4);", 13811),
    ("active_order", "shard_013.c", "FUN_0050ef60", "FUN_0050d140();", 2663),
    ("unit_order", "shard_013.c", "FUN_0050ef60", "iVar6 = FUN_0056cdf0(*piVar1);", 2734),
)
EXPECT_CALLS_55 = [("shard_013.c", 2170, "FUN_0050d140"),
                   ("shard_014.c", 13716, "FUN_0056cdf0")]
EXPECT_PHASES = ["FUN_00520540", "FUN_00556690", "FUN_005a1ad0"]
EXPECT_TUPLES = ((0x1e, 6, 2, 3, 5), (0x3c, 0xc, 3, 4, 6), (0x50, 0x10, 4, 5, 6))
EXPECT_CAPS = (3, 4, 5)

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


def func_span(rel, name):
    hdrs, lines = _load(rel)
    for i, n, _s in hdrs:
        if n == name:
            nxt = [h[0] for h in hdrs if h[0] > i]
            return i, (nxt[0] - 1 if nxt else len(lines))
    return None


def body_of(rel, name):
    sp = func_span(rel, name)
    if not sp:
        return ""
    _h, lines = _load(rel)
    return "\n".join(lines[sp[0] - 1:sp[1]])


def enclosing(rel, line):
    hdrs, _ = _load(rel)
    cur = None
    for i, n, _s in hdrs:
        if i <= line:
            cur = n
        else:
            break
    return cur


def anchor_report():
    out = {}
    for key, rel, fn, tok, want in ANCHORS:
        sp = func_span(rel, fn)
        got = None
        if sp:
            _h, lines = _load(rel)
            for i in range(sp[0], sp[1] + 1):
                if tok in lines[i - 1]:
                    got = i
                    break
        out[key] = {"rel": rel, "fn": fn, "line": got, "want": want,
                    "ok": got == want}
    return out


def order_facts():
    """Order checks computed from the decoded bodies (index order of calls)."""
    b8f0 = body_of("shard_013.c", "FUN_005208f0")
    b540 = body_of("shard_013.c", "FUN_00520540")
    b5a70 = body_of("shard_012.c", "FUN_004f5a70")
    b0c10 = body_of("shard_013.c", "FUN_00520c10")
    b21070 = body_of("shard_013.c", "FUN_00521070")
    b6d0c0 = body_of("shard_014.c", "FUN_0056d0c0")
    b0ef60 = body_of("shard_013.c", "FUN_0050ef60")
    o1, o2, o3 = ("FUN_00520540(param_1);", "FUN_00556690(param_1);",
                  "FUN_005a1ad0(param_1,")
    a = b8f0.find(o1)
    b = b8f0.find(o2)
    c = b8f0.find(o3)
    counts_ok = (b8f0.count(o1) == 1 and b8f0.count(o2) == 1
                 and b8f0.count(o3) == 1 and b540.count("FUN_004f5a70(iVar1);") == 1
                 and b0c10.count("FUN_005208f0(uVar6);") == 1
                 and b0c10.count("FUN_0056d0c0(uVar6);") == 1
                 and b21070.count("FUN_005208f0(uVar7);") == 1
                 and b21070.count("FUN_0056d0c0(iVar9);") == 1
                 and b0ef60.count("FUN_0050d140();") == 1
                 and b0ef60.count("FUN_0056cdf0(*piVar1)") == 1)
    phases = []
    for pos, name in sorted((p, n) for p, n in ((a, "FUN_00520540"),
                                                (b, "FUN_00556690"),
                                                (c, "FUN_005a1ad0")) if p >= 0):
        phases.append(name)
    vis_loop = ("if (*pbVar8 == param_1)" in b540
                and "FUN_004f5a70(iVar1);" in b540
                and "do {" in b540)
    visit_call = "FUN_004ef6d0();" in b5a70
    d1, d2 = b0c10.find("FUN_005208f0(uVar6);"), b0c10.find("FUN_0056d0c0(uVar6);")
    e1, e2 = b21070.find("FUN_005208f0(uVar7);"), b21070.find("FUN_0056d0c0(iVar9);")
    g1, g2 = b0ef60.find("FUN_0050d140();"), b0ef60.find("FUN_0056cdf0(*piVar1)")
    return {
        "phase_order": phases,
        "visit_before_strategy": counts_ok and 0 <= a < b < c,
        "strategy_before_unit": 0 <= b < c,
        "production_loop_calls_visit": vis_loop,
        "visit_fn_calls_4ef6d0": visit_call,
        "c10_per_player_before_ai_turn": 0 <= d1 < d2,
        "stage_per_player_before_ai_turn": 0 <= e1 < e2,
        "ai_turn_calls_unit_order": b6d0c0.find("FUN_0056cdf0(iVar4)") >= 0,
        "unit_loop_active_before_order": 0 <= g1 < g2,
    }


def chain_facts():
    """Visit call-chain shape anchors from the decoded bytes."""
    vis = body_of("shard_012.c", "FUN_004ef6d0")
    g5 = body_of("shard_012.c", "FUN_004e5ae0")
    g56 = body_of("shard_012.c", "FUN_004e5560")
    i1 = g5.find("uVar3 = FUN_004f6030(param_1,0,0,0);")
    i2 = g5.find("FUN_004e5560(param_1,uVar3);")
    return {
        "income_add": ("*(int *)(psVar22 + 0x20) = *(int *)(psVar22 + 0x20) + *(int *)(psVar22 + 0x68);" in vis),
        "income_guards": ("(-1 < *(int *)(psVar22 + 0x68))" in vis
                          and "(*(int *)(psVar22 + 0x28) != -0x26)" in vis
                          and "((*(byte *)(psVar22 + 0x18) & 2) == 0)" in vis),
        "governor_gate": ("_DAT_00985b10 & 0xff & uVar12" in vis
                          and "(*(byte *)(psVar22 + 0x18) & 8) != 0" in vis),
        "governor_gate_full": all(t in vis for t in GOVERNOR_GATE_TOKENS),
        "governor_call": "FUN_004e5ae0();" in vis,
        "pay_loop": "while (iVar3 != -0x26) {" in vis,
        "price_calls": "iVar3 = FUN_004e40a0();" in vis and "iVar4 = FUN_005ac950();" in vis,
        "storage_gate": "if (*(int *)(DAT_008f0d60 + 0x20) < iVar3 * iVar4) {" in vis,
        "colony_branch": ("(&DAT_0098adb2)[iVar24] == '\\b'" in vis
                          and "(char)DAT_008f0d60[3] == '\\x01'" in vis
                          and "1 < *(int *)((int)&DAT_0094d438 + uVar12)" in vis),
        "5ae0_governor_then_store": 0 <= i1 < i2,
        "5ae0_calls_4f6030": i1 >= 0,
        "5ae0_calls_4e5560": i2 >= 0,
        "head_store": "(&DAT_0095da60)[param_1 * 0x4c] = param_2;" in g56,
    }


def parse_startup_tuples():
    b = body_of("shard_015.c", "FUN_0059ce10")
    pre = b.split("LAB_0059ce92", 1)[0]
    vals = {}
    for m in re.finditer(r"local_(4c|34|30|24|2c)\s*=\s*(0x[0-9a-fA-F]+|\d+|'\\x[0-9a-fA-F]{2}')", pre):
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


def startup_prelude_ok():
    b = body_of("shard_015.c", "FUN_0059ce10")
    return "_rand()" in b and "iVar9 = iVar9 % 3;" in b


def startup_caps():
    t = parse_startup_tuples()
    return tuple(x[3] for x in t) if t else ()


def startup_cap(draw):
    caps = startup_caps()
    if not caps:
        raise ValueError("no startup caps")
    return caps[int(draw) % len(caps)]


def find_calls(name):
    """Every direct call site of `name` across the shard dumps, excluding its own body."""
    rx = re.compile(r"\b" + re.escape(name) + r"\s*\(")
    out = []
    for rel in shard_list():
        _h, lines = _load(rel)
        for i, ln in enumerate(lines, 1):
            if ln.startswith("// ====") or not rx.search(ln):
                continue
            if enclosing(rel, i) == name:
                continue
            out.append((rel, i, enclosing(rel, i)))
    return out


def colony_plan8_anchored():
    b = body_of("shard_014.c", "FUN_0055f650")
    return ("local_48 = (uint)(byte)(&DAT_0098adb2)" in b
            and "(local_48 == 8)" in b
            and "FUN_004cca50(param_1,0);" in b)


def _peripherals():
    return None


SYNTH_BASES = [
    {"id": "colony_affordable", "owner": 1, "storage": 40, "income": 7, "head": 8,
     "plans": {8: 8}, "price_a": 1, "price_b": 25, "flags18": 0, "flags1c": 0,
     "human_mask": 0, "terrain_ok": True, "world_byte": 1, "capacity": 3},
    {"id": "facility_unaffordable", "owner": 1, "storage": 10, "income": 3, "head": 70,
     "plans": {70: 2}, "price_a": 3, "price_b": 8, "flags18": 0, "flags1c": 0,
     "human_mask": 0, "terrain_ok": True, "world_byte": 1, "capacity": 3},
    {"id": "idle_no_queue", "owner": 1, "storage": 5, "income": 7, "head": PAY_SENTINEL,
     "plans": {}, "price_a": 1, "price_b": 10, "flags18": 0, "flags1c": 0,
     "human_mask": 0, "terrain_ok": True, "world_byte": 1, "capacity": 3},
    {"id": "human_gate_closed", "owner": 2, "storage": 20, "income": 4, "head": 70,
     "plans": {70: 2}, "price_a": 1, "price_b": 24, "flags18": 0, "flags1c": 0,
     "human_mask": 1 << 2, "terrain_ok": True, "world_byte": 1, "capacity": 3},
    {"id": "income_flag_skip", "owner": 1, "storage": 30, "income": 9, "head": 70,
     "plans": {70: 2}, "price_a": 1, "price_b": 20, "flags18": 2, "flags1c": 0,
     "human_mask": 0, "terrain_ok": True, "world_byte": 1, "capacity": 3},
]


def colony_branch_for(plan, world_byte, capacity):
    """Decoded colony-pod branch predicate, shard_012.c:20737-20738."""
    return bool(plan == 8 and world_byte == 1 and capacity > 1)


def visit_base(base):
    """Execute the statically decoded parts of FUN_004ef6d0 for one synthetic base."""
    owner = base["owner"]
    storage = base["storage"]
    income = base["income"]
    head = base["head"]
    flags18 = base.get("flags18", 0)
    flags1c = base.get("flags1c", 0)
    human_mask = base.get("human_mask", 0)
    uVar10 = 1 if ((human_mask >> owner) & 1) else 0
    steps = []
    # 20693-20695: income add prelude
    inc = (income >= 0 and head != PAY_SENTINEL and (flags18 & 2) == 0)
    before = storage
    if inc:
        storage += income
    steps.append({"op": "income_add", "site": "shard_012.c:20695",
                  "applied": bool(inc), "before": before, "after": storage})
    # 20700-20707: governor gate (decoded boolean)
    A = (uVar10 == 0) or (((flags1c & 1) != 0 and (flags1c & 0x80000000) != 0)
                          and (flags18 & 0x80000000) == 0)
    B = ((flags18 & 8) != 0) or (bool(base.get("terrain_ok", True)) and uVar10 == 0)
    gov_called = bool(A and B)
    steps.append({"op": "governor_gate", "site": "shard_012.c:20700",
                  "uVar10": uVar10, "A": bool(A), "B": bool(B), "called": gov_called})
    if gov_called:
        steps.append({"op": "governor_call", "site": "shard_012.c:20707",
                      "callee": "FUN_004e5ae0", "choice_fun": "FUN_004f6030",
                      "choice_site": "shard_012.c:14831", "choice": None,
                      "status": "UNMODELED"})
        steps.append({"op": "head_store", "site": "shard_012.c:14650",
                      "callee": "FUN_004e5560", "head": head,
                      "source": "synthetic-input"})
    # 20711-20722: pay loop (head sentinel -0x26; price is synthetic factor pair)
    pay = []
    iters = 0
    outcome = "empty_queue"
    colony_branch = False
    while head != PAY_SENTINEL and iters < 8:
        iters += 1
        if head < 0:
            steps.append({"op": "skip_negative_head", "site": "shard_012.c:20712",
                          "item": head})
            outcome = "negative_head_unmodeled"
            break
        price = base["price_a"] * base["price_b"]
        if storage < price:
            pay.append({"item": head, "price": price, "storage_before": storage,
                        "storage_after": storage, "affordable": False,
                        "colony_branch": False})
            steps.append({"op": "pay_gate", "site": "shard_012.c:20722",
                          "item": head, "price": price, "storage": storage,
                          "affordable": False, "outcome": "abort_storage"})
            outcome = "abort_storage"
            break
        sb = storage
        storage -= price
        plan = base.get("plans", {}).get(head, 0)
        colony_branch = colony_branch_for(plan, base.get("world_byte"),
                                          base.get("capacity", 0))
        pay.append({"item": head, "price": price, "storage_before": sb,
                    "storage_after": storage, "affordable": True,
                    "colony_branch": colony_branch})
        steps.append({"op": "pay", "item": head, "price": price,
                      "storage_before": sb, "storage_after": storage,
                      "colony_branch": colony_branch})
        if colony_branch:
            steps.append({"op": "colony_pod_branch", "site": "shard_012.c:20737",
                          "plan": plan, "world_byte": base.get("world_byte"),
                          "capacity": base.get("capacity")})
            outcome = "complete_colony"
        else:
            outcome = "complete"
        head = PAY_SENTINEL  # synthetic single-row queue: POP ends the loop
    return {"id": base["id"], "owner": owner, "is_human": bool(uVar10),
            "income_before": before, "income_after": before + (income if inc else 0),
            "income_applied": bool(inc),
            "gov_uVar10": uVar10, "gov_A": bool(A), "gov_B": bool(B),
            "gov_called": gov_called,
            "gov_choice": None, "gov_status": "UNMODELED",
            "head_in": base["head"], "head_source": "synthetic-input",
            "pay": pay, "colony_branch": colony_branch,
            "outcome": outcome, "loop_iters": iters, "steps": steps}


def visit_trace(bases=None):
    bases = SYNTH_BASES if bases is None else bases
    order = order_facts()
    return {"schema": "smac-prodvisit-trace/1",
            "phase_order": list(order["phase_order"]),
            "executed_phase": "FUN_00520540",
            "cases": [visit_base(dict(b)) for b in bases]}


def build_artifact():
    pins = {k: sha16(os.path.join(GHIDRA, k)) for k in SHA_TOKENS}
    calls55 = [tuple(x) for x in find_calls("FUN_0055f650")]
    return {
        "schema": "smac-prodvisit/1",
        "pins": pins,
        "pins_declared": dict(PINS),
        "shard_count": len(shard_list()),
        "anchors": {k: v["line"] for k, v in anchor_report().items()},
        "order": order_facts(),
        "chain": chain_facts(),
        "founder": {
            "caps": list(startup_caps()),
            "tuples": [list(t) for t in parse_startup_tuples()],
            "prelude_ok": startup_prelude_ok(),
            "cap_by_draw": [startup_cap(i) for i in range(4)],
            "callers_55f650": [list(x) for x in calls55],
            "plan8_anchored": colony_plan8_anchored(),
        },
        "trace": visit_trace(),
        "scope": {"governor_choice": "UNMODELED",
                  "founder_call_capture": "UNMODELED",
                  "p58_dependency": False},
    }

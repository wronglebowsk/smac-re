"""sim.lcgusecore - B106 byte-read decode of the six live LCG draw sites.

Reads evidence/b106_sites.txt (objdump raw machine bytes captured once from
programs/terran.exe by scripts/b106_capture_sites.py), decodes the x86 opcodes
themselves (call rel32, push imm/reg, mov/cmp/lea SIB/shl, jcc rel) and the
ghidra_out decompiled function bodies, and joins the result to the B101
call-site histogram (sim.drawcallscore) and the B102 replay pins.  Pure text
reads; no /proc, no gdb, no game-binary load.
"""
import hashlib
import json
import os
import re

from . import drawcallscore as DC
from . import rngcore as rc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITES_EVID = "evidence/b106_sites.txt"
B102_EVID = "evidence/b102_rngreplay.txt"
SCHEMA = "smac-lcguse/1"
SITE_ORDER = (0x588577, 0x5EBB62, 0x519D54, 0x519DBE, 0x51A6FC, 0x5AA212)
CALL_OF = {s: s - 5 for s in SITE_ORDER}
FN_OF = {0x588577: "FUN_00585720", 0x5EBB62: "FUN_005ebb36",
         0x519D54: "FUN_00519b00", 0x519DBE: "FUN_00519b00",
         0x51A6FC: "FUN_00519b00", 0x5AA212: "FUN_005aa030"}
WRAPPER = 0x625AF1
CRT_RAND = 0x64C6F0
B102_DIGEST_PIN = "9a6a9efdeb249dbd"
B101_DIGEST_PIN = "c57ca2bad13f76be"
B101_HIST_PIN = "3ceab8711f8105d7"
DIGEST_PIN = "0" * 16          # filled from the committed build
BLOB_BYTES_PIN = 0

ANCHORS = (
    ("ghidra_out/shard_015.c", 1989, "local_54 = (byte *******)FUN_00584640();"),
    ("ghidra_out/shard_015.c", 2002, "if ((iVar8 < (int)local_54) && (local_50 == (byte *******)0x0)) {"),
    ("ghidra_out/shard_015.c", 2026, "if (DAT_0091c62c == 0) {"),
    ("ghidra_out/shard_015.c", 2029, "iVar8 = FUN_00625af1();"),
    ("ghidra_out/shard_015.c", 2035, "iVar8 = _rand();"),
    ("ghidra_out/shard_015.c", 2036, "iVar8 = iVar8 % (int)local_54;"),
    ("ghidra_out/shard_015.c", 2051, "(uint)DAT_0092a278) + iVar9) <= iVar8) {"),
    ("ghidra_out/shard_018.c", 4879, "*(undefined4 *)(in_ECX + 0x400) = 0;"),
    ("ghidra_out/shard_018.c", 4880, "while (*(int *)(in_ECX + 0x400) == 0) {"),
    ("ghidra_out/shard_018.c", 4881, "uVar1 = FUN_00625af1(0,0xffff);"),
    ("ghidra_out/shard_018.c", 4882, "*(undefined4 *)(in_ECX + 0x400) = uVar1;"),
    ("ghidra_out/shard_013.c", 8181, "iVar18 = DAT_00985af4;"),
    ("ghidra_out/shard_013.c", 8182, "if (DAT_00985af4 < 0x65) {"),
    ("ghidra_out/shard_013.c", 8183, "iVar18 = 100;"),
    ("ghidra_out/shard_013.c", 8185, "iVar18 = FUN_00625af1(0,iVar18);"),
    ("ghidra_out/shard_013.c", 8186, "if (((iVar18 < DAT_00985af4) &&"),
    ("ghidra_out/shard_013.c", 8192, "uVar6 = FUN_00625af1(0,0x16);"),
    ("ghidra_out/shard_013.c", 8204, "switch(uVar6) {"),
    ("ghidra_out/shard_013.c", 8419, "iVar18 = FUN_00625af1(0,0x14);"),
    ("ghidra_out/shard_013.c", 8420, "local_24 = (undefined *)(iVar18 + 1);"),
    ("ghidra_out/shard_013.c", 8450, "puVar8 = local_24;"),
    ("ghidra_out/shard_013.c", 8451, "} while ((int)param_1 < 9);"),
    ("ghidra_out/shard_013.c", 8452, "iVar17 = (&DAT_0067850c)[(int)puVar8] + (int)*(short *)((int)&DAT_0095da10 + local_c);"),
    ("ghidra_out/shard_015.c", 22039, "local_10 = -1;"),
    ("ghidra_out/shard_015.c", 22040, "iVar4 = 0;"),
    ("ghidra_out/shard_015.c", 22041, "do {"),
    ("ghidra_out/shard_015.c", 22052, "local_8 = FUN_005a90a0(iVar4,param_1,0);"),
    ("ghidra_out/shard_015.c", 22070, "local_8 = (local_8 << 8) / iVar1;"),
    ("ghidra_out/shard_015.c", 22077, "iVar1 = _rand();"),
    ("ghidra_out/shard_015.c", 22082, "iVar1 = FUN_00625af1(0,local_8 + 1);"),
    ("ghidra_out/shard_015.c", 22084, "if (local_c < iVar1) {"),
    ("ghidra_out/shard_015.c", 22085, "local_10 = iVar4;"),
    ("ghidra_out/shard_015.c", 22086, "local_c = iVar1;"),
    ("ghidra_out/shard_015.c", 22109, "iVar4 = iVar4 + 1;"),
    ("ghidra_out/shard_015.c", 22110, "if (0x58 < iVar4) {"),
    ("ghidra_out/shard_015.c", 22111, "return local_10;"),
)


def rd(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace") as fh:
        return fh.read()


def sha16(text):
    return rc.sha16(text)


def sha16_file(rel):
    return sha16(rd(rel))


def se8(v):
    return v - 256 if v >= 128 else v


def se32(bs, off=0):
    v = sum(bs[off + i] << (8 * i) for i in range(4))
    return v - (1 << 32) if v >= 1 << 31 else v


INS_RX = re.compile(r"^\s*([0-9a-f]+):\s+((?:[0-9a-f]{2}\s)+)\s*(.*)$")
WIN_RX = re.compile(r"^window (\S+) 0x([0-9a-f]+)-0x([0-9a-f]+) FN=(\S+)$")


def parse_windows(text):
    out, cur = {}, None
    for ln in text.splitlines():
        m = WIN_RX.match(ln)
        if m:
            cur = m.group(1)
            out[cur] = {"tag": cur, "lo": int(m.group(2), 16), "hi": int(m.group(3), 16),
                        "fn": m.group(4), "ins": []}
            continue
        if ln == "END":
            cur = None
            continue
        if cur:
            m = INS_RX.match(ln)
            if m:
                out[cur]["ins"].append({"a": int(m.group(1), 16),
                                        "b": [int(x, 16) for x in m.group(2).split()],
                                        "t": m.group(3).strip()})
    return out


def call_target(ins):
    if ins["b"][0] == 0xE8 and len(ins["b"]) >= 5:
        return (ins["a"] + 5 + se32(ins["b"], 1)) & 0xFFFFFFFF
    return None


def jcc_target(ins):
    b = ins["b"]
    if b[0] in (0x74, 0x75, 0x7C, 0x7D, 0x7E, 0x7F) and len(b) >= 2:
        return (ins["a"] + 2 + se8(b[1])) & 0xFFFFFFFF
    if b[0] == 0x0F and len(b) >= 6 and 0x80 <= b[1] <= 0x8F:
        return (ins["a"] + 6 + se32(b, 2)) & 0xFFFFFFFF
    return None


def _reg_write_back(insns, idx, reg):
    """Latest write to 32-bit reg before insns[idx] in this window (byte decode)."""
    for j in range(idx, -1, -1):
        b = insns[j]["b"]
        op = b[0]
        if 0x40 <= op <= 0x47 and op - 0x40 == reg:
            return ("inc", _reg_write_back(insns, j - 1, reg))
        if op == 0x33 and len(b) >= 2 and b[1] == (0xC0 | (reg << 3) | reg):
            return ("imm", 0)
        if 0xB8 <= op <= 0xBF and op - 0xB8 == reg and len(b) >= 5:
            return ("imm", se32(b, 1))
        if op == 0xA1 and reg == 0 and len(b) >= 5:
            return ("abs", se32(b, 1))
        if op == 0x8B and len(b) >= 3:
            modrm, src = b[1], (b[1] >> 3) & 7
            mod, rm = modrm >> 6, modrm & 7
            if src == reg and mod == 1 and rm == 5:
                return ("slot", se8(b[2]))
            if src == reg and mod == 3 and rm == 0:
                return ("reg", 0)
    return ("unknown", reg)


def push_desc(insns, idx):
    ins = insns[idx]
    b = ins["b"]
    if b[0] == 0x6A and len(b) >= 2:
        return ("imm", se8(b[1]))
    if b[0] == 0x68 and len(b) >= 5:
        return ("imm", se32(b, 1))
    if 0x50 <= b[0] <= 0x57:
        return _reg_write_back(insns, idx - 1, b[0] - 0x50)
    return ("unknown", tuple(b))


def decode_args(win, call_addr):
    """Decode the two pushes immediately before the e8 call (bytes only)."""
    ins = win["ins"]
    idx = next((i for i, x in enumerate(ins) if x["a"] == call_addr), None)
    if idx is None or idx < 2:
        return None
    callee = call_target(ins[idx])
    hi = push_desc(ins, idx - 2)
    lo = push_desc(ins, idx - 1)
    post = []
    for x in ins[idx + 1:idx + 5]:
        if x["b"][0] == 0x83 and len(x["b"]) >= 3 and x["b"][1] == 0xC4:
            post.append("add_esp")
        elif x["b"][0] == 0x8B and len(x["b"]) >= 2 and (x["b"][1] >> 6) == 3:
            post.append("mov_r" + str((x["b"][1] >> 3) & 7) + "_r" + str(x["b"][1] & 7))
    return {"call_addr": call_addr, "callee": callee, "lo": lo, "hi": hi, "post": post}


def find_seq(insns, seq, start=0):
    n = len(seq)
    for i, ins in enumerate(insns):
        if ins["a"] < start:
            continue
        if ins["b"][:n] == seq:
            return i
    return None


def find_call(insns, target):
    for i, ins in enumerate(insns):
        if call_target(ins) == target:
            return i
    return None


def lea_sib_step(ins, coeffs):
    b = ins["b"]
    if b[0] == 0x8D and len(b) >= 3 and (b[1] >> 6) == 0 and (b[1] & 7) == 4:
        reg = (b[1] >> 3) & 7
        sib = b[2]
        scale, idx, base = 1 << (sib >> 6), (sib >> 3) & 7, sib & 7
        coeffs[reg] = coeffs[base] + coeffs[idx] * scale
    elif b[0] == 0xC1 and len(b) >= 3:
        reg = b[1] & 7
        coeffs[reg] = coeffs[reg] * (1 << b[2])
    return coeffs


def _ctxi(insns, call_addr):
    return next(i for i, x in enumerate(insns) if x["a"] == call_addr)


def _slot_name(site, slot):
    return {-0x50: "local_54", -0x4: "local_8", -0x8: "local_c", -0xC: "local_10"}.get(slot, "ebp%+d" % slot)


def decode_feature(site, wins):
    """Byte-decode arg-range provenance, loop context and return consumer."""
    if site == 0x588577:
        w1a, w1b = wins["W1a"]["ins"], wins["W1b"]["ins"]
        idp = find_call(w1a, 0x584640)
        prod = [x for x in w1a[idp + 1:idp + 5] if x["b"][:3] == [0x89, 0x45, 0xB0]]
        ig = find_seq(w1b, [0xA1, 0x2C, 0xC6, 0x91, 0x00])
        guard = {"global": se32(w1b[ig]["b"], 1),
                 "je_to_call": jcc_target(w1b[ig + 2]) == 0x58856C,
                 "crt_call": call_target(w1b[find_call(w1b, CRT_RAND)]),
                 "crt_mod_slot": se8(w1b[find_seq(w1b, [0xF7, 0x7D, 0xB0])]["b"][2])}
        i = _ctxi(w1b, 0x588572)
        cmp_i = next(j for j in range(i, len(w1b)) if w1b[j]["b"][:2] == [0x3B, 0xF2])
        return {
            "bound_producer": {"call": call_target(w1a[idp]), "slot": -0x50,
                               "slot_store": bool(prod)},
            "guard_flag": guard["global"], "lcg_guard_je_to_call": guard["je_to_call"],
            "crt_call": guard["crt_call"], "crt_mod_slot": guard["crt_mod_slot"],
            "post_call": decode_args(wins["W1b"], 0x588572)["post"],
            "consumer_cmp": "cmp esi,edx", "consumer_jl": jcc_target(w1b[cmp_i + 1]),
            "loop": "none (conditional branch; bulk per-turn unit calls)",
        }
    if site == 0x5EBB62:
        w = wins["W2"]["ins"]
        init = next(x for x in w if x["b"][:2] == [0xC7, 0x80])
        cmp_i = next(i for i, x in enumerate(w) if x["b"][:2] == [0x83, 0xB9])
        cmp = w[cmp_i]
        jne = w[cmp_i + 1]
        store = next(x for x in w if x["b"][:2] == [0x89, 0x82])
        jmp = next(x for x in w if x["b"][0] == 0xEB)
        return {
            "init_off": se32(init["b"], 2), "cmp_off": se32(cmp["b"], 2),
            "cmp_imm": cmp["b"][6], "jne_target": jcc_target(jne),
            "store_off": se32(store["b"], 2), "store_reg": "eax",
            "jmp_back_target": (jmp["a"] + 2 + se8(jmp["b"][1])) & 0xFFFFFFFF,
            "loop": "while ([obj+0x400] == 0) reject-zero draw loop",
        }
    if site == 0x519D54:
        w = wins["W3a"]["ins"]
        i0 = find_seq(w, [0xA1, 0xF4, 0x5A, 0x98, 0x00])
        i1 = find_seq(w, [0x83, 0xF8, 0x64])
        i3 = find_seq(w, [0xB8, 0x64, 0x00, 0x00, 0x00])
        ic = _ctxi(w, 0x519D4F)
        c = [1, 0, 0, 0, 0, 0, 0, 0]
        j = next(k for k, x in enumerate(w) if x["a"] >= 0x519D68)
        while j < len(w) and w[j]["a"] in (0x519D68, 0x519D6B, 0x519D6E):
            c = lea_sib_step(w[j], c)
            j += 1
        cmp_c = w[ic + 3]
        jge_i = next(k for k in range(ic, len(w)) if w[k]["b"][:2] == [0x0F, 0x8D])
        return {
            "bound_global": se32(w[i0]["b"], 1), "bound_floor": w[i3]["b"][1],
            "bound_max_jg": (w[i1 + 1]["a"] + 2 + se8(w[i1 + 1]["b"][1])) & 0xFFFFFFFF,
            "bound_is_max": i0 is not None and i1 == i0 + 1 and i3 == i1 + 2,
            "skip_cmp_global": se32(next(x for x in w if x["b"][:2] == [0x8B, 0x0D])["b"], 2),
            "skip_cmp_op": cmp_c["b"][:2] == [0x3B, 0xC1],
            "skip_jge_target": jcc_target(w[jge_i]),
            "index_stride": c[7],
            "loop": "none (event-queue pick; skips when draw >= DAT_00985af4)",
        }
    if site == 0x519DBE:
        w = wins["W3b"]["ins"]
        i = _ctxi(w, 0x519DB9)
        mov_esi = next(k for k in range(i, len(w)) if w[k]["b"][:2] == [0x8B, 0xF0])
        return {
            "post_call": decode_args(wins["W3b"], 0x519DB9)["post"],
            "mov_esi_eax": w[mov_esi]["a"] == 0x519DC5,
            "switch_var": "esi", "loop": "none (event-type arm selector)",
        }
    if site == 0x51A6FC:
        wc, wd = wins["W3c"]["ins"], wins["W3d"]["ins"]
        jc = _ctxi(wc, 0x51A6F7)
        inc_eax = next(x for x in wc[jc:] if x["b"][0] == 0x40)
        store = next(x for x in wc[jc:] if x["b"][:3] == [0x89, 0x45, 0xE0])
        cmp9 = next(k for k, x in enumerate(wd) if x["b"][:3] == [0x83, 0xF8, 0x09])
        jl = next(x for x in wd[cmp9:] if x["b"][:2] == [0x0F, 0x8C])
        mov_fb = next(x for x in wd if x["b"][:3] == [0x8B, 0x45, 0xE0])
        tbl = next(x for x in wd if x["b"][0] == 0x8B and len(x["b"]) >= 7 and x["b"][2] == 0x85)
        return {
            "post_inc_eax": inc_eax["b"][0] == 0x40,
            "post_store_slot": se8(store["b"][2]),
            "ring_loop_bound": wd[cmp9]["b"][2],
            "ring_loop_target": jcc_target(jl),
            "fallback_slot": se8(mov_fb["b"][2]),
            "fallback_table": se32(tbl["b"], 3),
            "loop": "after 9-ring scan (param_1 < 9): draw+1 is the fallback ring index into 0x67850c",
        }
    if site == 0x5AA212:
        w = wins["W4"]["ins"]
        i = _ctxi(w, 0x5AA20D)
        idp = find_call(w, 0x5A90A0)
        store_b = [x for x in w[idp + 1:idp + 5] if x["b"][:3] == [0x89, 0x45, 0xFC]]
        guard_i = max(k for k, x in enumerate(w) if x["b"][:6] == [0x8A, 0x0D, 0x10, 0x5B, 0x98, 0x00])
        guard = w[guard_i]
        je = w[guard_i + 2]
        crt_i = find_call(w, CRT_RAND)
        cmp_i = next(k for k in range(i, len(w)) if w[k]["b"][:3] == [0x3B, 0x45, 0xF8])
        loop_i = max(k for k, x in enumerate(w) if x["b"][:3] == [0x83, 0xFE, 0x59])
        return {
            "bound_producer": call_target(w[idp]), "bound_slot": -4,
            "bound_slot_store": bool(store_b),
            "bound_scale_global": se32(w[find_seq(w, [0xA1, 0xC4, 0x5A, 0x98, 0x00])]["b"], 1),
            "human_bits_global": se32(guard["b"], 2),
            "human_je_target": jcc_target(je), "crt_call": call_target(w[crt_i]),
            "argmax_cmp_slot": se8(w[cmp_i]["b"][2]),
            "argmax_store_max": w[cmp_i + 2]["b"][:3] == [0x89, 0x45, 0xF8] if cmp_i + 2 < len(w) else False,
            "argmax_store_idx": any(x["b"][:3] == [0x89, 0x75, 0xF4] for x in w[cmp_i:cmp_i + 5]),
            "cand_loop_bound": w[loop_i]["b"][2],
            "cand_loop_target": jcc_target(w[loop_i + 1]),
            "return_idx_load": any(x["b"][:3] == [0x8B, 0x45, 0xF4] for x in w[loop_i:loop_i + 4]),
            "loop": "do { candidate iVar4 } while (iVar4 <= 0x58): 89 candidates 0..88; argmax keeps best draw",
        }
    return {}


def resolve_hi(site, wins):
    """Derive the range bound from the pushed register/slot AND its byte def-chain.

    Returns (raw_hi, hi, link_ok): raw_hi is the push decode; hi is the resolved
    range descriptor linked to the producer call/global found in the bytes.
    """
    win_of = {0x588577: "W1b", 0x5EBB62: "W2", 0x519D54: "W3a",
              0x519DBE: "W3b", 0x51A6FC: "W3c", 0x5AA212: "W4"}
    raw = decode_args(wins[win_of[site]], CALL_OF[site])["hi"]
    if site == 0x588577:
        w = wins["W1a"]["ins"]
        idp = find_call(w, 0x584640)
        if idp is None or raw[0] != "slot":
            return raw, ("unresolved", raw), False
        prod = next((x for x in w[idp + 1:idp + 6]
                     if x["b"][:1] == [0x89] and (x["b"][1] >> 6) == 1
                     and (x["b"][1] & 7) == 5), None)
        ok = (prod is not None and call_target(w[idp]) == 0x584640
              and (prod["b"][1] >> 3) & 7 == 0 and se8(prod["b"][2]) == raw[1])
        return raw, (("call_slot", 0x584640, raw[1]) if ok else ("unresolved", raw)), ok
    if site == 0x519D54:
        w = wins["W3a"]["ins"]
        i0 = next((i for i, x in enumerate(w) if x["b"][0] == 0xA1), None)
        if i0 is None or i0 + 3 >= len(w):
            return raw, ("unresolved", raw), False
        glob = se32(w[i0]["b"], 1)
        cmp_i, jg, mov_i = w[i0 + 1], w[i0 + 2], w[i0 + 3]
        ok = (cmp_i["b"][:2] == [0x83, 0xF8] and mov_i["b"][0] == 0xB8
              and jg["b"][0] in (0x7F, 0x7E)
              and jcc_target(jg) == mov_i["a"] + len(mov_i["b"])
              and raw == ("imm", mov_i["b"][1]))
        return raw, (("max", ("abs", glob), mov_i["b"][1]) if ok else ("unresolved", raw)), ok
    if site == 0x5AA212:
        w = wins["W4"]["ins"]
        idp = find_call(w, 0x5A90A0)
        if idp is None or raw[0] != "inc" or raw[1][0] != "slot":
            return raw, ("unresolved", raw), False
        slot = raw[1][1]
        prod = next((x for x in w[idp + 1:idp + 6]
                     if x["b"][:1] == [0x89] and (x["b"][1] >> 6) == 1
                     and (x["b"][1] & 7) == 5), None)
        ok = (prod is not None and call_target(w[idp]) == 0x5A90A0
              and (prod["b"][1] >> 3) & 7 == 0 and se8(prod["b"][2]) == slot)
        return raw, (("inc_call", 0x5A90A0, slot) if ok else ("unresolved", raw)), ok
    return raw, raw, True


def body_features():
    """Decode ghidra_out function-body facts (switch arms etc.)."""
    ls = rd("ghidra_out/shard_013.c").splitlines()
    cases = []
    for i in range(8204, min(9353, len(ls))):
        m = re.match(r"\s*case (0x[0-9a-f]+|\d+):", ls[i])
        if m:
            cases.append(m.group(1))
    cache = {}

    def line_of(f):
        if f not in cache:
            cache[f] = rd(f).splitlines()
        return cache[f]

    anchors_ok = all(line_of(f)[ln - 1].strip() == sub.strip() for f, ln, sub in ANCHORS)
    return {"switch_cases": len(set(cases)), "switch_case_lo": 0,
            "anchors_checked": len(ANCHORS), "anchors_ok": anchors_ok}


def b101_hist_parse():
    """Parse the G3 histogram rows straight from evidence/b101_drawcalls.txt."""
    rows = []
    for ln in rd("evidence/b101_drawcalls.txt").splitlines():
        m = re.match(r"^\s*(\d+)\s+0x([0-9a-f]+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\d+)\s*$", ln)
        if m and m.group(1).isdigit():
            rows.append(((int(m.group(1)), int(m.group(2), 16), m.group(3),
                          m.group(4), m.group(5)), int(m.group(6))))
    return sorted(rows)


def hist_and_table():
    la, lb = DC.parse_log(DC.GDB_A), DC.parse_log(DC.GDB_B)
    ranges = DC.func_ranges()
    ha, hb = DC.hist_rows(la, ranges), DC.hist_rows(lb, ranges)
    b101 = b101_hist_parse()
    cnt = {}
    for (turn, site, _via, _kind, _fn), n in b101:
        cnt[(turn, site)] = n
    table = []
    for k in range(DC.TURNS):
        row = {"turn": k, "year": la["boundaries"][k + 1]["year"],
               "counts": [cnt.get((k, s), 0) for s in SITE_ORDER]}
        row["total"] = sum(row["counts"])
        table.append(row)
    return {"la": la, "lb": lb, "ranges": ranges, "ha": ha, "hb": hb,
            "b101_rows": b101, "b101_rows_sha16": DC.hist_sha16(b101),
            "hist_sha16": DC.hist_sha16(ha), "hist_equal": ha == hb,
            "b101_equal": b101 == ha,
            "table": table,
            "site_totals": [sum(r["counts"][j] for r in table) for j in range(len(SITE_ORDER))],
            "turn_totals": [r["total"] for r in table],
            "rows": DC.site_fn_rows(ranges, [la, lb])}


def b102_counts():
    out = []
    for ln in rd(B102_EVID).splitlines():
        m = re.match(r"^\s*(\d+)\s+(\d{4})\s+\S+\s+(\d+)\s+", ln)
        if m and len(out) < DC.TURNS:
            out.append(int(m.group(3)))
    return out


def build():
    text = rd(SITES_EVID)
    wins = parse_windows(text)
    win_of = {0x588577: "W1b", 0x5EBB62: "W2", 0x519D54: "W3a",
              0x519DBE: "W3b", 0x51A6FC: "W3c", 0x5AA212: "W4"}
    sites = []
    for s in SITE_ORDER:
        a = decode_args(wins[win_of[s]], CALL_OF[s])
        feat = decode_feature(s, wins)
        raw_hi, hi, link_ok = resolve_hi(s, wins)
        sites.append({"site": s, "call": CALL_OF[s], "fn": FN_OF[s],
                      "callee": a["callee"], "lo": a["lo"], "raw_hi": raw_hi,
                      "hi": hi, "bound_link": link_ok,
                      "post": a["post"], "decode": feat})
    h = hist_and_table()
    bf = body_features()
    art = {
        "schema": SCHEMA,
        "sites_evidence": SITES_EVID,
        "sites_sha16": sha16(text),
        "sites": sites,
        "body": bf,
        "per_interval": h["table"],
        "site_totals": h["site_totals"],
        "turn_totals": h["turn_totals"],
        "reused": {"b101_hist_sha16": DC.HIST_SHA16,
                   "b101_site_fn_sha16": DC.SITE_FN_SHA16,
                   "b101_callsites_sha16": DC.CALLSITES_SHA16,
                   "b95_lcg_pin": list(DC.B95_LCG_PIN),
                   "b102_digest": B102_DIGEST_PIN,
                   "b102_counts": b102_counts()},
    }
    blob = json.dumps(art, sort_keys=True, separators=(",", ":"))
    return {"wins": wins, "sites": sites, "hist": h, "body": bf, "art": art,
            "blob": blob, "digest": sha16(blob)}

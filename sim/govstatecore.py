"""sim.govstatecore - B119 (slice P75): governor-input structure map.

Decodes, from the shard bytes, the layout/accessors (base address, stride,
offset, element type, ref count) of the five inputs FUN_004f6030's score reads
that the P58 capture lacks: per-base buildings (0x95da9c), faction
tech/attitude words (0x94e7a8), faction strategy (0x927a68), faction-record
field (0x94d828), player state DAT_008f0d60.  Emits the extended-capture
spec `smac-govstate-capture/1` and a strict parser/validator for it.

Pure text reads: ghidra_out/shard_012.c (FUN_004f6030 :24338-29064, resolver
FUN_00507410 :34022), evidence/p58_prod.txt, evidence/p58_gdb_a.log.
No box, no /proc, no gdb, no game-binary load.
"""
import collections
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHARD = os.path.join(ROOT, "ghidra_out", "shard_012.c")
PROD = os.path.join(ROOT, "evidence", "p58_prod.txt")
GDB = os.path.join(ROOT, "evidence", "p58_gdb_a.log")
INDEX = os.path.join(ROOT, "ghidra_out", "index.csv")

PINS = {"shard_012.c": "d24d8a7353bbfb21",
        "p58_prod.txt": "9e0f1a60694070c7",
        "p58_gdb_a.log": "fcbec079caa07052"}
FUNC = {"addr": "0x004f6030", "size": 30475, "header": 24338, "body": (24342, 29064),
        "end_line": 29065, "end_marker": "// ==== FUN_004fd860 @ 0x4fd860 size=78",
        "index_row": "0x004f6030,FUN_004f6030,30475,"}
RESOLVER = {"addr": "0x00507410", "size": 39, "header": 34022, "end_line": 34033,
            "end_marker": "// ==== FUN_00507440 @ 0x507440 size=30",
            "index_row": "0x00507410,FUN_00507410,39,17,203,0,0,1,172,012",
            "body": ((34027, "*param_2 = (int)(param_1 + (param_1 >> 0x1f & 7U)) >> 3;"),
                     (34028, "*param_3 = 1 << ((byte)param_1 & 7);"))}
BASE_ORIGIN = 0x95da10
BASE_STRIDE = 0x130
BLD_GLOBAL = 0x95da9c
CNT_GLOBAL = 0x95daa4
CAPTURED = {"x": 0x95da10, "y": 0x95da12, "owner": 0x95da14, "pop": 0x95da16,
            "min": 0x95da50, "head": 0x95da60}
# layout table pinned rows: (name, addr, off, type, width, ref_line, exact substring)
BASE_ROWS = [
    ("x", 0x95da10, 0x00, "int16", 2, 24544, "(short)(&DAT_0095da10)[iVar7 * 0x98]"),
    ("y", 0x95da12, 0x02, "int16", 2, 24543, "(short)(&DAT_0095da12)[iVar7 * 0x98]"),
    ("owner", 0x95da14, 0x04, "uint8", 1, 24545, "bVar15 = (&DAT_0095da14)[iVar7 * 0x130];"),
    ("pop", 0x95da16, 0x06, "int8", 1, 24954, "local_164 = (int)(char)(&DAT_0095da16)[iVar9];"),
    ("flags", 0x95da40, 0x30, "int32", 4, 24950, "(&DAT_0095da40)[(int)param_1 * 0x4c] & 0x100000"),
    ("min", 0x95da50, 0x40, "int32", 4, 24971, "(&DAT_0095da50)[(int)param_1 * 0x4c]"),
    ("head", 0x95da60, 0x50, "int32", 4, 24946, "(&DAT_0095da60)[(int)param_1 * 0x4c] == -1"),
    ("bld", 0x95da9c, 0x8c, "uint8[8]", 1, 24690,
     "(&DAT_0095da9c)[local_18c + (int)pbVar10 * 0x130] & local_1a0[0]"),
    ("cnt", 0x95daa4, 0x94, "int32", 4, 24960, "*(int *)(&DAT_0095daa4 + iVar9)"),
]
ANCHORS = [
    (24543, "local_9c = (uint)(short)(&DAT_0095da12)[iVar7 * 0x98];"),
    (24544, "local_84 = (byte *)(int)(short)(&DAT_0095da10)[iVar7 * 0x98];"),
    (24545, "bVar15 = (&DAT_0095da14)[iVar7 * 0x130];"),
    (24550, "iVar7 = (int)pbVar19 * 0x20bc;"),
    (24875, "iVar9 = (int)param_1 * 0x130;"),
    (24854, "(byte)(&DAT_0095da14)[(int)pbVar10 * 0x130] == pbVar19)"),
    (24946, "(&DAT_0095da60)[(int)param_1 * 0x4c] == -1"),
    (24950, "(&DAT_0095da40)[(int)param_1 * 0x4c] & 0x100000"),
    (24953, "if (local_164 < (char)(&DAT_0095da16)[iVar9]) {"),
    (24954, "local_164 = (int)(char)(&DAT_0095da16)[iVar9];"),
    (24972, "*(int *)(&DAT_0095daa4 + iVar9) <"),
    (24960, "if (0 < *(int *)(&DAT_0095daa4 + iVar9)) {"),
    (24971, "(&DAT_0095da50)[(int)param_1 * 0x4c]"),
    (14650, "(&DAT_0095da60)[param_1 * 0x4c] = param_2;"),
    (24690, "(&DAT_0095da9c)[local_18c + (int)pbVar10 * 0x130] & local_1a0[0]"),
    (26637, "uVar6 = (&DAT_0094e7a8)[(int)(local_14 + (int)pbVar19 * 0x105e)];"),
    (25721, "*(byte *)((int)&DAT_0094e7a8 + (int)(local_14 + (int)pbVar19 * 0x105e) * 2 + 1) &"),
    (25736, "* 2 + 1) & 4) !="),
    (28040, "* 2 + 1) & 0x40)"),
    (26505, "(((&DAT_0094e7a8)[(int)pbVar10] & 0x401) == 0 || (bVar1 == 7)))) {"),
    (27081, "(&DAT_0094e7a8)[(int)(local_14 + (int)pbVar19 * 0x105e)] & 0x4200"),
    (27085, "(&DAT_0094e7a8)[(int)(local_14 + (int)pbVar19 * 0x105e)] & 0x4000"),
    (26925, "*(byte *)(&DAT_0094e7a8 + (int)(local_14 + (int)pbVar19 * 0x105e)) & 0x20"),
    (28682, "if (((&DAT_0094e7a8)[(int)local_14 + (int)pbVar19 * 0x105e] & 0x40) == 0) {"),
    (27770, "if ((*(int *)(&DAT_00927a68 + (int)pbVar19 * 0x59c) + *(int *)(&DAT_0094d68c + iVar7) < 0) &&"),
    (28661, "iVar16 = (*(int *)(&DAT_00927a68 + (int)pbVar19 * 0x59c) + 8 +"),
    (26523, "if ((2 < iVar9) && (local_cc == *(byte **)(&DAT_0094d828 + iVar7))) {"),
    (28784, "iVar16 = ((*(int *)(&DAT_0094d828 + iVar7) + 8) * (int)local_30 * iVar16 * 0x20) /"),
]
PS_DEFAULTS = {"n_fields": 25, "typed_refs": 156, "base_refs": 11, "word_view_line": 28469,
               "dat_lines": 160}
PS_FIELDS_PIN = "PLACEHOLDER"

# extended capture spec: name -> (width bytes for hex fields | int range tag)
EXT_FIELDS = [
    ("bld", "hex", 8, "0x95da9c", "base+0x8c 8-byte facility bitmap (byte=fac>>3, bit=1<<(fac&7))"),
    ("cnt", "int32", 4, "0x95daa4", "base+0x94 int32"),
    ("tech", "hex", 0x105e, "0x94e7a8", "0x105e-byte faction tech/attitude row = 0x82f uint16 words"),
    ("strat", "int32", 4, "0x927a68", "int32 at 0x927a68 + faction*0x59c"),
    ("energy", "int32", 4, "0x94d828", "int32 at 0x94d828 + faction*0x20bc"),
    ("ps", "hex", 0x90, "0x8f0d60", "0x90-byte player-state block at 0x8f0d60 (offsets 0x00..0x8f)"),
]
EXT_KEYS = [f[0] for f in EXT_FIELDS]
BASE_KEYS = ["y", "r", "b", "o", "x", "y2", "p", "h", "m"]
INT_FIELDS = {"y", "r", "b", "o", "x", "y2", "p", "h", "m", "cnt", "strat", "energy"}
I32 = (-(1 << 31), (1 << 31) - 1)
PS_BLOCK_BYTES = 0x90
SCHEMA = "smac-govstate/1"
CAP_SCHEMA = "smac-govstate-capture/1"


def sha16(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def _lines():
    return open(SHARD, encoding="utf-8", errors="replace").read().splitlines()


def _addr_of(line):
    return int(re.search(r"DAT_([0-9a-f]{8})", line).group(1), 16)


def _ps_fields(bt):
    fields = collections.defaultdict(
        lambda: {"widths": collections.Counter(), "types": collections.Counter(), "refs": 0})
    for m in re.finditer(r"\*\((\w+) \*\)(?:\(\(int\)DAT_008f0d60 \+ |\(DAT_008f0d60 \+ )(0x[0-9a-f]+|\d+)\)", bt):
        t, off = m.group(1), int(m.group(2), 0)
        w = {"byte": 1, "char": 1, "short": 2, "ushort": 2, "int": 4, "uint": 4,
             "undefined4": 4, "byte *": 4}.get(t, 0)
        fields[off]["widths"][w] += 1
        fields[off]["types"][t] += 1
        fields[off]["refs"] += 1
    for m in re.finditer(r"(?:char\)|int\)|byte\))?DAT_008f0d60\[(\d+)\]", bt):
        off = int(m.group(1))
        fields[off]["widths"][1] += 1
        fields[off]["types"]["byteidx"] += 1
        fields[off]["refs"] += 1
    return fields


def decode():
    lines = _lines()
    a, b = FUNC["body"]
    bt = "\n".join(lines[a - 1:b])
    out = {}

    # ---- pins + function identity -------------------------------------
    out["fails"] = [(ln, sub) for (ln, sub) in ANCHORS if sub not in lines[ln - 1]]
    out["header_ok"] = lines[FUNC["header"] - 1] == "// ==== FUN_004f6030 @ 0x4f6030 size=30475"
    out["end_ok"] = FUNC["end_marker"] in lines[FUNC["end_line"] - 1]
    out["res_header_ok"] = lines[RESOLVER["header"] - 1] == "// ==== FUN_00507410 @ 0x507410 size=39"
    out["res_end_ok"] = RESOLVER["end_marker"] in lines[RESOLVER["end_line"] - 1]
    out["res_body_ok"] = all(sub in lines[ln - 1] for ln, sub in RESOLVER["body"])
    idx_txt = open(INDEX, encoding="utf-8").read()
    out["index_ok"] = FUNC["index_row"] in idx_txt and RESOLVER["index_row"] in idx_txt
    m = re.search(r"\(param_1 >> 0x1f & (\d+)U\)\) >> (\d+)", lines[RESOLVER["body"][0][0] - 1])
    m2 = re.search(r"<< \(\(byte\)param_1 & (\d+)\)", lines[RESOLVER["body"][1][0] - 1])
    out["resolver_bits"] = (int(m.group(1)), int(m.group(2)), int(m2.group(1)))

    # ---- G1 per-base record layout ------------------------------------
    s_short = int(re.search(r"\(&DAT_0095da12\)\[iVar7 \* (0x[0-9a-f]+)\]", lines[24543 - 1]).group(1), 16) * 2
    s_byte = int(re.search(r"\(&DAT_0095da14\)\[iVar7 \* (0x[0-9a-f]+)\]", lines[24545 - 1]).group(1), 16)
    s_int = int(re.search(r"\(&DAT_0095da60\)\[param_1 \* (0x[0-9a-f]+)\]", lines[14650 - 1]).group(1), 16) * 4
    s_ivar9 = int(re.search(r"iVar9 = \(int\)param_1 \* (0x[0-9a-f]+);", lines[24875 - 1]).group(1), 16)
    out["strides"] = {"short": s_short, "byte": s_byte, "int": s_int, "ivar9": s_ivar9}
    rows, row_fails = [], []
    for name, addr, off, typ, width, ref_line, sub in BASE_ROWS:
        ln = lines[ref_line - 1]
        got_addr = _addr_of(sub)
        got_off = got_addr - BASE_ORIGIN
        ok = (sub in ln and got_addr == addr and got_off == off)
        if name == "owner":
            ok = ok and "(byte)(&DAT_0095da14)" in lines[24854 - 1]
        if not ok:
            row_fails.append(name)
        rows.append({"name": name, "addr": hex(addr), "off": hex(off), "type": typ,
                     "width": width, "ref_line": ref_line})
    out["base_rows"] = rows
    out["base_row_fails"] = row_fails
    out["captured_addrs"] = [hex(CAPTURED[k]) for k in ("x", "y", "owner", "pop", "min", "head")]

    # ---- G2 buildings bitmap ------------------------------------------
    bref_lines = [i + 1 for i in range(a - 1, b) if "DAT_0095da9c" in lines[i]]
    bmatches = re.findall(r"\(&DAT_0095da9c\)\[([^\]]+)\]\s*&\s*([^\s)]+(?:\[0\])?)", bt)
    bidx = [m[0].replace("\n", " ") for m in bmatches]
    bmask = [m[1] for m in bmatches]
    bshape_ok = (len(bref_lines) == 21 and len(bmatches) == 21 and
                 all(("*0x130" in x.replace(" ", "")) or x.startswith("iVar9 + ") for x in bidx) and
                 all(re.match(r"^local_\w+\[0\]$", x) for x in bmask))
    bnames = set(x[:-3] for x in bmask if x.endswith("[0]"))
    out["buildings"] = {
        "ref_lines": len(bref_lines), "matches": len(bmatches), "shape_ok": bshape_ok,
        "direct_stride": sum(1 for x in bidx if "0x130" in x),
        "ivar9_form": sum(1 for x in bidx if x.startswith("iVar9 + ")),
        "distinct_masks": len(set(bmask)),
        "offset": hex(BLD_GLOBAL - BASE_ORIGIN),
        "extent": CNT_GLOBAL - BLD_GLOBAL,
        "byte_decl": "byte local_1a0 [4];" in "\n".join(lines),
        "mask_decls_ok": bool(bnames) and all(("byte %s [4];" % x) in bt for x in bnames),
        "mask_decls_n": sum(1 for x in bnames if ("byte %s [4];" % x) in bt),
        "mask_vals": len(bnames),
        "first_line": bref_lines[0] if bref_lines else None,
        "last_line": bref_lines[-1] if bref_lines else None,
    }
    # resolver arithmetic: fac 0x21 -> byte 4 mask 2
    sign, sh, maskbits = out["resolver_bits"]
    fac = 0x21
    out["resolver_check"] = {"fac": fac, "byte": ((fac + ((fac >> 31) & sign)) >> sh),
                             "mask": 1 << (fac & maskbits)}

    # ---- G3 faction tech/attitude table -------------------------------
    tlines = [i + 1 for i in range(a - 1, b) if "DAT_0094e7a8" in lines[i]]
    hb = 0
    for n in tlines:
        t = lines[n - 1] + " " + (lines[n] if n < len(lines) else "")
        if "2 + 1" in t:
            hb += 1
    stride_t = int(re.search(r"\(int\)\(local_14 \+ \(int\)pbVar19 \* (0x[0-9a-f]+)\)\]",
                             lines[26637 - 1]).group(1), 16)
    out["tech"] = {"ref_lines": len(tlines), "high_byte_refs": hb, "word_refs": len(tlines) - hb,
                   "stride": stride_t, "entries": stride_t // 2, "elem": "uint16",
                   "width": 2, "first_line": tlines[0], "last_line": tlines[-1],
                   "entries_ok": stride_t == 2 * 0x82f}

    # ---- G4 faction tables -------------------------------------------
    slines = [i + 1 for i in range(a - 1, b) if "DAT_00927a68" in lines[i]]
    stride_s = int(re.search(r"&DAT_00927a68 \+ \(int\)pbVar19 \* (0x[0-9a-f]+)\)",
                             lines[27770 - 1]).group(1), 16)
    elines = [i + 1 for i in range(a - 1, b) if "DAT_0094d828" in lines[i]]
    m = re.search(r"iVar7 = \(int\)pbVar19 \* (0x[0-9a-f]+);", lines[24550 - 1])
    stride_e = int(m.group(1), 16) if m else 0
    ivar7 = [(i + 1, lines[i].strip()) for i in range(a - 1, b) if re.match(r"\s*iVar7 = ", lines[i])]
    between = [ln for ln, _t in ivar7 if 24550 < ln <= 28784]
    cnt_lines = [i + 1 for i in range(a - 1, b) if "DAT_0095daa4" in lines[i]]
    out["cnt_refs"] = cnt_lines
    out["cnt_cast_ok"] = (len(cnt_lines) == 3 and
                          all("*(int *)(&DAT_0095daa4 + iVar9)" in lines[n - 1] for n in cnt_lines))
    out["faction"] = {
        "strategy": {"global": "0x927a68", "stride": stride_s, "elem": "int32", "refs": len(slines)},
        "energy": {"global": "0x94d828", "stride": stride_e, "elem": "int32", "refs": len(elines),
                   "all_ivar7": all("&DAT_0094d828 + iVar7" in lines[n - 1] for n in elines),
                   "pointer_views": sum(1 for n in elines if "byte **" in lines[n - 1]),
                   "ivar7_assigns": [ln for ln, _t in ivar7],
                   "ivar7_between": between},
    }

    # ---- G5 player state ---------------------------------------------
    pf = _ps_fields(bt)
    base_refs = len(re.findall(r"\*DAT_008f0d60\b(?!\s*[\[+])", bt))
    rows_ps = []
    for off in sorted(pf):
        f = pf[off]
        w = max(f["widths"])
        typ = ("uint32" if f["types"].get("uint", 0) >= f["types"].get("int", 0) else "int32") if w == 4 else "uint8"
        rows_ps.append({"off": hex(off), "width": w, "type": typ, "refs": f["refs"],
                        "byte_views": f["widths"].get(1, 0) if w > 1 else 0})
    blob = json.dumps(rows_ps, sort_keys=True).encode()
    out["player_state"] = {
        "global": "0x8f0d60", "n_fields": len(rows_ps), "typed_refs": sum(f["refs"] for f in pf.values()),
        "base_refs": base_refs, "base_view": {"off": "0x0", "width": 4, "type": "int32"},
        "word_view": {"line": 28469, "offset": "0x6", "type": "short low byte"},
        "dat_lines": sum(1 for n in range(a, b + 1) if "DAT_008f0d60" in lines[n - 1]),
        "max_read_end": hex(max(int(r["off"], 16) + r["width"] for r in rows_ps)),
        "fields": rows_ps, "table_digest": hashlib.sha256(blob).hexdigest()[:16],
    }
    return out


# ---- extended capture spec + validator ---------------------------------
def capture_spec():
    flds = []
    for k in BASE_KEYS:
        flds.append({"name": k, "kind": "int", "required": True, "source": "P58 capture (existing)"})
    for name, kind, n, glob, why in EXT_FIELDS:
        flds.append({"name": name, "kind": kind, "width": n, "required": True,
                     "global": glob, "source": why})
    return {"schema": CAP_SCHEMA, "line_prefix": "GV", "fields": flds,
            "extended_required": list(EXT_KEYS),
            "ext_globals": {f[0]: f[3] for f in EXT_FIELDS},
            "ps_block_bytes": PS_BLOCK_BYTES}


def _hexbytes(n, tag):
    out, i = b"", 0
    while len(out) < n:
        out += hashlib.sha256((tag + ":" + str(i)).encode()).digest()
        i += 1
    return out[:n]


def synthetic_record():
    return {"y": 2162, "r": 62, "b": 16, "o": 5, "x": 16, "y2": 4, "p": 3, "h": 0, "m": 55,
            "bld": _hexbytes(8, "bld").hex(), "cnt": 7,
            "tech": _hexbytes(0x105e, "tech").hex(), "strat": -3, "energy": 12,
            "ps": _hexbytes(PS_BLOCK_BYTES, "ps").hex()}


def format_record(rec):
    return "GV " + " ".join("%s=%s" % (k, rec[k]) for k in BASE_KEYS + EXT_KEYS if k in rec)


def validate_line(line):
    """Parse + validate one GV record against the layout-derived widths.
    Returns (errors, rec_or_None)."""
    errs = []
    parts = line.strip().split()
    if not parts or parts[0] != "GV":
        return ["missing prefix GV"], None
    kv = {}
    for tok in parts[1:]:
        if "=" not in tok:
            errs.append("bad token %r" % tok)
            continue
        k, v = tok.split("=", 1)
        kv[k] = v
    for k in BASE_KEYS + EXT_KEYS:
        if k not in kv:
            errs.append("missing field %s" % k)
    for k in kv:
        if k not in BASE_KEYS + EXT_KEYS:
            errs.append("unknown field %s" % k)
    # int fields
    for k in INT_FIELDS:
        if k in kv:
            try:
                n = int(kv[k], 10)
            except ValueError:
                errs.append("field %s not int" % k)
                continue
            if k in ("cnt", "strat", "energy") and not (I32[0] <= n <= I32[1]):
                errs.append("field %s out of int32 range" % k)
    # hex fields: exact width in bytes from the layout table
    spec = {f[0]: f for f in EXT_FIELDS}
    for name in EXT_KEYS:
        if name not in kv:
            continue
        kind, n = spec[name][1], spec[name][2]
        v = kv[name]
        if kind == "hex":
            if len(v) != 2 * n:
                errs.append("field %s width %d hex != %d" % (name, len(v), 2 * n))
            elif not re.fullmatch(r"[0-9a-f]+", v):
                errs.append("field %s not lowercase hex" % name)
    if errs:
        return errs, None
    rec = {}
    for k in BASE_KEYS:
        rec[k] = int(kv[k], 10)
    for k in ("cnt", "strat", "energy"):
        rec[k] = int(kv[k], 10)
    rec["bld"] = bytes.fromhex(kv["bld"])
    rec["tech"] = bytes.fromhex(kv["tech"])
    rec["tech_words"] = [int.from_bytes(rec["tech"][2 * i:2 * i + 2], "little") for i in range(0x82f)]
    rec["ps"] = bytes.fromhex(kv["ps"])
    return [], rec


def missing_for_keys(keys):
    return sorted(k for k in EXT_KEYS if k not in keys)


def p58_capture_keys():
    snap_k = queue_k = None
    for ln in open(GDB, encoding="utf-8"):
        if snap_k is None and ln.startswith("BASESNAP "):
            snap_k = tuple(re.findall(r"(\w+)=", ln))
        if queue_k is None and ln.startswith("QUEUE "):
            queue_k = tuple(re.findall(r"(\w+)=", ln))
        if snap_k and queue_k:
            break
    return snap_k, queue_k


def build_artifact():
    d = decode()
    spec = capture_spec()
    art = {
        "schema": SCHEMA,
        "pins": dict(PINS),
        "base": {"origin": hex(BASE_ORIGIN), "stride": hex(BASE_STRIDE),
                 "strides": {k: hex(v) for k, v in d["strides"].items()},
                 "fields": d["base_rows"], "captured_addrs": d["captured_addrs"]},
        "buildings": d["buildings"],
        "tech": d["tech"],
        "faction": d["faction"],
        "player_state": d["player_state"],
        "capture_spec": spec,
    }
    blob = json.dumps(art, sort_keys=True, separators=(",", ":")).encode()
    dg = hashlib.sha256(blob).hexdigest()[:16]
    return art, blob, dg, d

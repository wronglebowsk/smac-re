"""sim.govstate - rung B119 (slice P75): governor-input structure map.

Decodes the layout of the five FUN_004f6030 inputs the P58 capture lacks
(per-base buildings 0x95da9c, faction tech/attitude words 0x94e7a8, faction
strategy 0x927a68, faction-record field 0x94d828, player state DAT_008f0d60)
with stride/offset/type per field from shard_012.c bytes, and emits/validates
the extended-capture spec smac-govstate-capture/1.

  python3 -u -m sim.govstate  ->  PASS B119: <n>/<n> gates  digest <hex16>
  writes evidence/b119_govstate.txt.  Zero box, /proc, gdb, binary load.
"""
import hashlib
import os
import sys

from . import govstatecore as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b119_govstate.txt")

DIGEST_PIN = "a23b95e994b1434f"
PS_TABLE_PIN = "5e6156a6aac32550"
MISSING_GLOBALS = {"0x95da9c", "0x95daa4", "0x94d828", "0x8f0d60", "0x927a68", "0x94e7a8"}


class R:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say("%s %s  %s" % ("ok  " if ok else "FAIL", name, detail))


def _pins():
    paths = {"shard_012.c": C.SHARD, "p58_prod.txt": C.PROD, "p58_gdb_a.log": C.GDB}
    return {k: C.sha16(paths[k]) == C.PINS[k] for k in paths}


def _field(ps, off):
    for f in ps["fields"]:
        if f["off"] == off:
            return f
    return {}


def evaluate(write=True):
    Rr = R()
    art1, blob1, dg1, d = C.build_artifact()
    art2, blob2, dg2, _d2 = C.build_artifact()
    pins = _pins()

    # ---- G0 pins + function identity -----------------------------------
    g0 = (all(pins.values()) and d["header_ok"] and d["end_ok"] and d["res_header_ok"]
          and d["res_end_ok"] and d["res_body_ok"] and d["index_ok"] and not d["fails"])
    Rr.say("B119 sim.govstate: governor-input structure map (FUN_004f6030 missing inputs)")
    Rr.say("pins %s | func header/end %s/%s resolver header/end/body %s/%s/%s index %s anchors %d fails %d"
           % (pins, d["header_ok"], d["end_ok"], d["res_header_ok"], d["res_end_ok"],
              d["res_body_ok"], d["index_ok"], len(C.ANCHORS), len(d["fails"])))
    Rr.gate("G0 pins + function identity", g0,
            "sha16 pins %s; FUN_004f6030 @0x4f6030 size=30475 header :24338 end marker :29065; "
            "resolver FUN_00507410 @0x507410 size=39 header :34022 end marker :34033 body :34027-:34028; "
            "index rows both; %d anchors at cited shard lines all present (fails %r)"
            % (pins, len(C.ANCHORS), d["fails"]))
    Rr.say()

    # ---- G1 per-base record layout ------------------------------------
    st = d["strides"]
    offs = {r["name"]: r["off"] for r in d["base_rows"]}
    keys = set(C.p58_capture_keys()[0]) | set(C.p58_capture_keys()[1])
    captured_named = all(n in keys or n == "y2" for n in
                         ("y", "r", "x", "owner", "pop", "head", "min"))
    g1 = (st["short"] == st["byte"] == st["int"] == st["ivar9"] == 0x130
          and art1["base"]["stride"] == "0x130" and art1["base"]["origin"] == "0x95da10"
          and d["cnt_cast_ok"] and d["cnt_refs"] == [24960, 24965, 24972]
          and not d["base_row_fails"] and len(d["base_rows"]) == 9
          and offs == {"x": "0x0", "y": "0x2", "owner": "0x4", "pop": "0x6", "flags": "0x30",
                       "min": "0x40", "head": "0x50", "bld": "0x8c", "cnt": "0x94"}
          and captured_named
          and d["captured_addrs"] == ["0x95da10", "0x95da12", "0x95da14", "0x95da16",
                                      "0x95da50", "0x95da60"])
    Rr.say("base: origin %s stride %s (short 0x%x byte 0x%x int 0x%x ivar9 0x%x)"
           % (hex(C.BASE_ORIGIN), hex(C.BASE_STRIDE), st["short"], st["byte"], st["int"], st["ivar9"]))
    Rr.gate("G1 per-base record layout", g1,
            "origin 0x95da10 stride 0x130 derived three ways (short 0x98*2 == byte 0x130 == int 0x4c*4 "
            "== iVar9 :24875) = 0x130; 9 field rows offsets %s all parse from their cited shard lines "
            "(row fails %r; pop load :24954, cnt int32 cast at 3 refs %r); captured addrs %s all "
            "named in the BASESNAP/QUEUE keys %s"
            % (offs, d["base_row_fails"], d["cnt_refs"], d["captured_addrs"], sorted(keys)))
    Rr.say("  base fields: " + "  ".join("%s@%s:%s(%s)" % (r["name"], r["off"], r["addr"], r["type"])
                                         for r in d["base_rows"]))
    Rr.say()

    # ---- G2 buildings bitmap ------------------------------------------
    b = d["buildings"]
    rc = d["resolver_check"]
    g2 = (b["ref_lines"] == 21 and b["matches"] == 21 and b["shape_ok"]
          and b["direct_stride"] == 9 and b["ivar9_form"] == 12
          and b["offset"] == "0x8c" and b["extent"] == 8 and b["byte_decl"]
          and b["mask_decls_ok"] and b["mask_decls_n"] == b["mask_vals"] == 21
          and rc == {"fac": 0x21, "byte": 4, "mask": 2}
          and d["resolver_bits"] == (7, 3, 7))
    Rr.gate("G2 per-base buildings bitmap 0x95da9c", g2,
            "21 refs :%d..:%d all (&DAT_0095da9c)[<byteoff> + <base>*0x130] & <byte mask> "
            "(9 direct *0x130, 12 iVar9=base*0x130 form :24875), all 21 mask vars declared byte "
            "inside the body (mask_decls %d/%d); offset +0x8c, 8-byte extent to cnt int at +0x94; resolver "
            "FUN_00507410 fac>>3 (:34027) & 1<<(fac&7) (:34028) -> fac 0x21 => byte %d mask %d"
            % (b["first_line"], b["last_line"], b["mask_decls_n"], b["mask_vals"],
               rc["byte"], rc["mask"]))
    Rr.say()

    # ---- G3 faction tech/attitude table 0x94e7a8 ----------------------
    t = d["tech"]
    g3 = (t["ref_lines"] == 21 and t["high_byte_refs"] == 13 and t["word_refs"] == 8
          and t["stride"] == 0x105e and t["entries"] == 0x82f and t["entries_ok"]
          and t["width"] == 2 and t["elem"] == "uint16")
    Rr.gate("G3 faction tech/attitude words 0x94e7a8", g3,
            "21 refs :%d..:%d (13 high-byte *2+1 views, 8 word views); stride 0x%x bytes/faction "
            "parsed from :26637 (local_14 + pbVar19*0x105e)*2; 0x%x == 2*0x%x uint16 entries per "
            "faction; masks high-byte 0x04/0x20/0x40, word 0x20/0x401/0x4000/0x4200 (anchors)"
            % (t["first_line"], t["last_line"], t["stride"], t["stride"], t["entries"]))
    Rr.say()

    # ---- G4 faction strategy + energy records -------------------------
    fs, fe = d["faction"]["strategy"], d["faction"]["energy"]
    g4 = (fs["refs"] == 2 and fs["stride"] == 0x59c and fs["elem"] == "int32"
          and fe["refs"] == 9 and fe["stride"] == 0x20bc and fe["elem"] == "int32"
          and fe["all_ivar7"] and fe["pointer_views"] == 1 and not fe["ivar7_between"]
          and 24550 in fe["ivar7_assigns"]
          and fe["ivar7_assigns"] == [24527, 24530, 24535, 24547, 24550, 29032, 29044])
    Rr.gate("G4 faction strategy 0x927a68 + faction-record field 0x94d828", g4,
            "strategy: 2 refs :27770/:28661 int32 at 0x927a68 + pbVar19*0x%x; energy: 9 refs "
            ":26523/:27622/:27624/:27695/:27698/:28064/:28598/:28757/:28784 int32 at 0x94d828 + iVar7, "
            "iVar7 = (int)pbVar19 * 0x%x at :24550 with no reassignment before :28784 (assigns %r), "
            "1 pointer-size view :26523"
            % (fs["stride"], fe["stride"], fe["ivar7_assigns"]))
    Rr.say()

    # ---- G5 player state DAT_008f0d60 ---------------------------------
    ps = d["player_state"]
    want = {"0x3": (1, 25), "0x18": (4, 26), "0x1c": (4, 18), "0x20": (4, 6), "0x24": (4, 6),
            "0x28": (4, 6), "0x62": (4, 12), "0x66": (4, 8), "0x68": (4, 4), "0x8a": (4, 4),
            "0x8c": (4, 4)}
    rows_ok = all(_field(ps, o).get("width") == w and _field(ps, o).get("refs") == n
                  for o, (w, n) in want.items())
    g5 = (ps["n_fields"] == 25 and ps["typed_refs"] == 156 and ps["base_refs"] == 11
          and ps["dat_lines"] == 160 and ps["max_read_end"] == "0x90"
          and ps["word_view"]["line"] == 28469 and ps["base_view"]["width"] == 4
          and ps["table_digest"] == PS_TABLE_PIN and rows_ok)
    Rr.gate("G5 player state DAT_008f0d60 layout", g5,
            "25 scalar field offsets (0x01..0x8c), 156 typed refs + 11 base-int *DAT_008f0d60 refs "
            "(offset 0x00 int32) + 1 short view :28469 (offset 0x06 low byte) = 168 refs on 160 lines; "
            "max read end 0x90; named rows %s; table digest %s == pin %s"
            % (sorted(want), ps["table_digest"], PS_TABLE_PIN))
    Rr.say("  player_state fields: " + " ".join("%s:w%d/%s x%d" % (f["off"], f["width"], f["type"],
                                                                 f["refs"]) for f in ps["fields"]))
    Rr.say()

    # ---- G6 extended-capture spec + validator -------------------------
    rec = C.synthetic_record()
    line = C.format_record(rec)
    errs, parsed = C.validate_line(line)
    rt_ok = (errs == [] and parsed is not None
             and parsed["bld"] == bytes.fromhex(rec["bld"])
             and parsed["tech"] == bytes.fromhex(rec["tech"])
             and parsed["ps"] == bytes.fromhex(rec["ps"])
             and len(parsed["tech_words"]) == 0x82f
             and parsed["tech_words"][0] == int.from_bytes(bytes.fromhex(rec["tech"])[:2], "little")
             and C.format_record({**rec}) == line)
    neg_ok, neg_detail = True, []
    for k in C.EXT_KEYS:
        bad = dict(rec)
        bad.pop(k)
        e, _r = C.validate_line(C.format_record(bad))
        hit = any(("missing field " + k) in x for x in e)
        neg_ok = neg_ok and hit
        neg_detail.append("%s:%s" % (k, "ok" if hit else "MISS"))
    badw = dict(rec)
    badw["bld"] = rec["bld"][:14]
    e1, _ = C.validate_line(C.format_record(badw))
    badw2 = dict(rec)
    badw2["cnt"] = "x"
    e2, _ = C.validate_line(C.format_record(badw2))
    width_ok = any("field bld width" in x for x in e1) and any("field cnt not int" in x for x in e2)
    snapk, qkey = C.p58_capture_keys()
    keys_all = set(snapk) | set(qkey)
    missing = C.missing_for_keys(keys_all)
    spec = C.capture_spec()
    gl = [spec["ext_globals"][m] for m in missing]
    miss_ok = (missing == ["bld", "cnt", "energy", "ps", "strat", "tech"]
               and set(gl) == MISSING_GLOBALS and all(g in gl for g in MISSING_GLOBALS))
    g6 = rt_ok and neg_ok and width_ok and miss_ok
    Rr.gate("G6 extended-capture spec + validator", g6,
            "spec %s: %s + 6 required extended fields %s with widths derived from the layout "
            "(bld 16 hex = 8 B +0x8c; cnt int32 +0x94; tech 8380 hex = 0x105e B row; strat int32; "
            "energy int32; ps 288 hex = 0x90 B block); synthetic record round-trips (%s, tech words "
            "0x82f); each required-field omission rejected naming the field %s; bad width/type "
            "rejected (bld width %s, cnt int %s); current P58 capture keys %s -> missing %s mapping "
            "to globals %s (6 of B112's 16 missing required inputs)"
            % (C.CAP_SCHEMA, C.BASE_KEYS, C.EXT_KEYS, rt_ok, neg_detail, bool(e1), bool(e2),
               sorted(keys_all), missing, sorted(gl)))
    Rr.say()

    # ---- G7 layout artifact + digest ----------------------------------
    same = blob1 == blob2 and dg1 == dg2
    g7 = (same and dg1 == DIGEST_PIN and len(blob1) == 5483
          and art1["schema"] == "smac-govstate/1"
          and len(art1["base"]["fields"]) == 9 and art1["player_state"]["n_fields"] == 25
          and len(art1["capture_spec"]["extended_required"]) == 6
          and hashlib.sha256(blob1).hexdigest()[:16] == dg1)
    Rr.gate("G7 layout table + digest", g7,
            "two builds identical blob len %d digest %s == sha256(blob)[:16] == pin %s; schema "
            "smac-govstate/1 rows: base 9, player_state 25, capture_spec extended 6"
            % (len(blob1), dg1, DIGEST_PIN))
    Rr.say()

    ng = sum(1 for _n, ok in Rr.gates if ok)
    nt = len(Rr.gates)
    Rr.say("%s B119: %d/%d gates  digest %s" % ("PASS" if ng == nt else "FAIL", ng, nt, dg1))
    Rr.say("LAYOUT TABLE: smac-govstate/1 digest %s" % dg1)
    Rr.say("  base record 0x95da10 stride 0x130: " + " ".join(
        "%s=+0x%x:%s" % (r["name"], int(r["off"], 16), r["type"]) for r in art1["base"]["fields"]))
    Rr.say("  buildings 0x95da9c: stride 0x130 (in base), offset +0x8c, uint8 bitmap x8, "
           "fac>>3 / 1<<(fac&7), 21 refs")
    Rr.say("  tech 0x94e7a8: stride 0x105e/faction, 0x82f x uint16, 21 refs")
    Rr.say("  strategy 0x927a68: stride 0x59c/faction, int32, 2 refs")
    Rr.say("  energy 0x94d828: stride 0x20bc/faction, int32, 9 refs")
    Rr.say("  player_state 0x8f0d60: singleton, 25 fields 0x01..0x8c, 168 refs, table %s"
           % ps["table_digest"])
    Rr.say("  capture spec %s: GV y= r= b= o= x= y2= p= h= m= bld=<16hex> cnt=<i32> tech=<8380hex> "
           "strat=<i32> energy=<i32> ps=<288hex>" % C.CAP_SCHEMA)
    Rr.say("digest %s" % dg1)

    if write:
        with open(EVID, "w") as fh:
            fh.write("\n".join(Rr.lines) + "\n")
    return Rr, art1, dg1


def main():
    Rr, _art, _dg = evaluate(write=True)
    return 0 if all(g for _n, g in Rr.gates) else 1


if __name__ == "__main__":
    sys.exit(main())

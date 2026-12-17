"""sim.lcguse - rung B106 (slice P64): what the six live LCG draw sites feed.

Byte-read decode of the six B101 live draw sites (0x588577/0x5ebb62/0x519d54/
0x519dbe/0x51a6fc/0x5aa212 -> FUN_00625af1): call arguments / range constants or
computed bounds, loop context, and the returned value's consumer, decoded from
the raw x86 bytes in evidence/b106_sites.txt and the ghidra_out function bodies.
Emits the per-interval per-site draw-count table (interval k = trace turn k =
boundary state k -> k+1) joined to the B101 histogram pin 3ceab8711f8105d7 and
the B102 replay pins.

  python3 -u -m sim.lcguse  ->  PASS B106: <n>/<n> gates  digest <hex16>
  writes evidence/b106_lcguse.txt.  Pure text reads; no /proc, no gdb, no
  game-binary load.
"""
import argparse
import copy
import hashlib
import json
import os
import sys

from . import lcgusecore as C
from . import drawcallscore as DC

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b106_lcguse.txt")
SCHEMA = C.SCHEMA

# Commit-time pins (measured from the committed capture/evidence files).
SITES_SHA16 = "dcce6143a65b5280"
SHARD_PINS = {"ghidra_out/shard_013.c": "96c24279b0fe7a31",
              "ghidra_out/shard_015.c": "fcfcc641560d1d64",
              "ghidra_out/shard_018.c": "ededf59a98833db6"}
B101_EVID_SHA16 = "d78c1b9123a57462"
B102_EVID_SHA16 = "a4de34a99e711108"
B95_EVID_SHA16 = "32e1a29713db9966"
B101_HIST_PIN = "3ceab8711f8105d7"
B102_DIGEST_PIN = "9a6a9efdeb249dbd"
B101_DIGEST_PIN = "c57ca2bad13f76be"
SITE_FN_SHA_PIN = "110ab5cfdb97733a"
CALLSITES_SHA_PIN = "b26089e9ec5534f9"
TABLE_SHA16 = "b077ad705c71e392"
DIGEST_PIN = "6be3af3f2bdf58cb"
BLOB_BYTES_PIN = 3762
SITE_TOTALS = (85, 6, 7, 1, 1, 7)
TURN_TOTALS = (9, 6, 12, 11, 7, 11, 5, 14, 7, 5, 16, 4)

ARG_EXPECT = {
    0x588577: {"lo": ("imm", 0), "raw_hi": ("slot", -0x50),
               "hi": ("call_slot", 0x584640, -0x50), "post": ["add_esp", "mov_r6_r0"]},
    0x5EBB62: {"lo": ("imm", 0), "raw_hi": ("imm", 0xFFFF), "hi": ("imm", 0xFFFF),
               "post": ["add_esp"]},
    0x519D54: {"lo": ("imm", 0), "raw_hi": ("imm", 100),
               "hi": ("max", ("abs", 0x985AF4), 100), "post": ["add_esp"]},
    0x519DBE: {"lo": ("imm", 0), "raw_hi": ("imm", 0x16), "hi": ("imm", 0x16),
               "post": ["mov_r6_r0"]},
    0x51A6FC: {"lo": ("imm", 0), "raw_hi": ("imm", 0x14), "hi": ("imm", 0x14),
               "post": ["add_esp"]},
    0x5AA212: {"lo": ("imm", 0), "raw_hi": ("inc", ("slot", -4)),
               "hi": ("inc_call", 0x5A90A0, -4), "post": ["add_esp"]},
}
DECODE_EXPECT = {
    0x588577: {"bound_producer": {"call": 0x584640, "slot": -0x50, "slot_store": True},
               "consumer_cmp": "cmp esi,edx", "consumer_jl": 0x5888A4,
               "crt_call": 0x64C6F0, "crt_mod_slot": -0x50, "guard_flag": 0x91C62C,
               "lcg_guard_je_to_call": True, "loop": "none (conditional branch; bulk per-turn unit calls)",
               "post_call": ["add_esp", "mov_r6_r0"]},
    0x5EBB62: {"cmp_imm": 0, "cmp_off": 0x400, "init_off": 0x400,
               "jmp_back_target": 0x5EBB4A, "jne_target": 0x5EBB70,
               "loop": "while ([obj+0x400] == 0) reject-zero draw loop",
               "store_off": 0x400, "store_reg": "eax"},
    0x519D54: {"bound_floor": 100, "bound_global": 0x985AF4, "bound_is_max": True,
               "bound_max_jg": 0x519D4C, "index_stride": 0x130,
               "loop": "none (event-queue pick; skips when draw >= DAT_00985af4)",
               "skip_cmp_global": 0x985AF4, "skip_cmp_op": True,
               "skip_jge_target": 0x51C6EA},
    0x519DBE: {"loop": "none (event-type arm selector)", "mov_esi_eax": True,
               "post_call": ["mov_r6_r0"], "switch_var": "esi"},
    0x51A6FC: {"fallback_slot": -0x20, "fallback_table": 0x67850C,
               "loop": "after 9-ring scan (param_1 < 9): draw+1 is the fallback ring index into 0x67850c",
               "post_inc_eax": True, "post_store_slot": -0x20,
               "ring_loop_bound": 9, "ring_loop_target": 0x51A70F},
    0x5AA212: {"argmax_cmp_slot": -8, "argmax_store_idx": True, "argmax_store_max": True,
               "bound_producer": 0x5A90A0, "bound_scale_global": 0x985AC4,
               "bound_slot": -4, "bound_slot_store": True,
               "cand_loop_bound": 0x59, "cand_loop_target": 0x5AA04A,
               "crt_call": 0x64C6F0, "human_bits_global": 0x985B10,
               "human_je_target": 0x5AA217,
               "loop": "do { candidate iVar4 } while (iVar4 <= 0x58): 89 candidates 0..88; argmax keeps best draw",
               "return_idx_load": True},
}
HI_LABEL = {0x588577: "local_54 = FUN_00584640()",
            0x5EBB62: "0xffff literal",
            0x519D54: "max(DAT_00985af4, 100)",
            0x519DBE: "0x16 literal (22 event arms)",
            0x51A6FC: "0x14 literal (20)",
            0x5AA212: "local_8 + 1 (local_8 = FUN_005a90a0 ..)"}


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def table_sha(table):
    return C.sha16("\n".join("%d|%d|%s|%d" % (r["turn"], r["year"], ",".join(map(str, r["counts"])), r["total"])
                             for r in table))


def gate_g0(st):
    shard_ok = all(C.sha16_file(f) == p for f, p in SHARD_PINS.items())
    b101 = C.rd(C.B101_EVID) if hasattr(C, "B101_EVID") else C.rd(DC.B101_EVID if hasattr(DC, "B101_EVID") else "evidence/b101_drawcalls.txt")
    b102 = C.rd(C.B102_EVID)
    ev_ok = (C.sha16_file(C.SITES_EVID) == SITES_SHA16
             and C.sha16_file("evidence/b101_drawcalls.txt") == B101_EVID_SHA16
             and C.sha16_file(C.B102_EVID) == B102_EVID_SHA16
             and C.sha16_file(DC.B95_EVID) == B95_EVID_SHA16
             and C.sha16_file(DC.CALLSITES_EVID) == CALLSITES_SHA_PIN
             and ("PASS B101: 6/6 gates  digest %s" % B101_DIGEST_PIN) in b101
             and ("hist rows 23 sha16 %s pin %s" % (B101_HIST_PIN, B101_HIST_PIN)) in b101
             and ("PASS B102: 5/5 gates  digest %s" % B102_DIGEST_PIN) in b102
             and shard_ok)
    cs = DC.load_callsites()
    ranges = st["hist"]["ranges"]
    rows, unmapped = st["hist"]["rows"]
    site_fn = {s: fn for s, fn, _f, _l in rows}
    maps = {r["site"]: r for r in st["sites"]}
    census_bad = []
    for s in C.SITE_ORDER:
        c = cs.get(s)
        r = maps[s]
        m = DC.map_fn(ranges, s)
        if (c is None or c[0] != s - 5 or c[1] != 0x625AF1 or r["callee"] != 0x625AF1
                or r["call"] != s - 5 or m is None or m["fn"] != C.FN_OF[s]
                or site_fn.get(s) != C.FN_OF[s]):
            census_bad.append((hex(s), c, hex(r["callee"]) if r["callee"] else None,
                               m["fn"] if m else None))
    pins_ok = (DC.HIST_SHA16 == B101_HIST_PIN and DC.SITE_FN_SHA16 == SITE_FN_SHA_PIN
               and DC.CALLSITES_SHA16 == CALLSITES_SHA_PIN
               and C.DC.B95_LCG_PIN == TURN_TOTALS
               and C.B102_DIGEST_PIN == B102_DIGEST_PIN
               and C.sha16_file(C.SITES_EVID) == st["art"]["sites_sha16"])
    ok = ev_ok and pins_ok and not unmapped and not census_bad and len(rows) >= 4
    detail = ("sites bytes sha16 %s pin %s; shards 3/3 %s; B101 evidence %s pin %s; "
              "B102 evidence %s pin %s; B95 %s; live sites 6/6 call+5 -> 0x625af1 "
              "(decoded rel32); site->fn sha16 %s pin %s; census %s pin %s; bad %d %s; "
              "unmapped %d"
              % (C.sha16_file(C.SITES_EVID), SITES_SHA16, shard_ok,
                 C.sha16_file("evidence/b101_drawcalls.txt"), B101_EVID_SHA16,
                 C.sha16_file(C.B102_EVID), B102_EVID_SHA16,
                 C.sha16_file(DC.B95_EVID), DC.site_fn_sha16(rows), SITE_FN_SHA_PIN,
                 DC.CALLSITES_SHA16, CALLSITES_SHA_PIN, len(census_bad), census_bad,
                 len(unmapped)))
    return ok, detail


def gate_g1(st):
    maps = {r["site"]: r for r in st["sites"]}
    bad = []
    for s in C.SITE_ORDER:
        r, e = maps[s], ARG_EXPECT[s]
        if ((r["lo"], r["raw_hi"], r["hi"], r["post"], r["bound_link"])
                != (e["lo"], e["raw_hi"], e["hi"], e["post"], True)):
            bad.append((hex(s), r["lo"], r["raw_hi"], r["hi"], r["post"], r["bound_link"]))
    dec = {s: maps[s]["decode"] for s in C.SITE_ORDER}
    d1, d2, d3 = dec[0x588577], dec[0x519D54], dec[0x5AA212]
    link_ok = (
        (maps[0x588577]["raw_hi"] == ("slot", d1["bound_producer"]["slot"])
         and maps[0x588577]["hi"] == ("call_slot", d1["bound_producer"]["call"],
                                      d1["bound_producer"]["slot"])
         and d1["bound_producer"]["slot_store"] is True)
        and (maps[0x519D54]["raw_hi"] == ("imm", d2["bound_floor"])
             and maps[0x519D54]["hi"] == ("max", ("abs", d2["bound_global"]), d2["bound_floor"])
             and d2["bound_is_max"] is True)
        and (maps[0x5AA212]["raw_hi"] == ("inc", ("slot", d3["bound_slot"]))
             and maps[0x5AA212]["hi"] == ("inc_call", d3["bound_producer"], d3["bound_slot"])
             and d3["bound_slot_store"] is True))
    prog_ok = (link_ok and d1["crt_mod_slot"] == -0x50
               and d2["index_stride"] == 0x130
               and dec[0x51A6FC]["fallback_table"] == 0x67850C)
    # anti-name-anchor probes: decode ignores objdump text; a flipped push byte changes hi;
    # a flipped e8 rel32 byte changes the callee.
    wins = C.parse_windows(C.rd(C.SITES_EVID))
    stripped = {}
    for tag, w in wins.items():
        w2 = copy.deepcopy(w)
        for ins in w2["ins"]:
            ins["t"] = ""
        stripped[tag] = w2
    win_of = {0x588577: "W1b", 0x5EBB62: "W2", 0x519D54: "W3a",
              0x519DBE: "W3b", 0x51A6FC: "W3c", 0x5AA212: "W4"}
    strip_ok = all(C.decode_args(stripped[win_of[s]], C.CALL_OF[s])
                   == C.decode_args(wins[win_of[s]], C.CALL_OF[s]) for s in C.SITE_ORDER)
    w3 = copy.deepcopy(wins["W3c"])
    pi = next(i for i, x in enumerate(w3["ins"]) if x["b"][:2] == [0x6A, 0x14])
    w3["ins"][pi]["b"][1] = 0x0A
    a3 = C.decode_args(w3, 0x51A6F7)
    flip_ok = a3["hi"] == ("imm", 10) and a3["hi"] != ARG_EXPECT[0x51A6FC]["raw_hi"]
    w2 = copy.deepcopy(wins["W2"])
    ci = next(i for i, x in enumerate(w2["ins"]) if C.call_target(x) == 0x625AF1)
    w2["ins"][ci]["b"][1] ^= 1
    a2 = C.decode_args(w2, 0x5EBB5D)
    callee_probe = a2["callee"] != 0x625AF1
    ok = not bad and prog_ok and strip_ok and flip_ok and callee_probe
    detail = ("sites 6/6 args/range decoded from bytes; bad %d %s; raw push + def-chain links: "
              "0x588577 slot -0x50 <- call 0x584640 -> [ebp-0x50]; 0x519d54 imm 100 <- max global "
              "0x985af4, cmp/jg/mov pattern, stride *0x130; 0x5aa212 inc slot -4 <- call 0x5a90a0 -> "
              "[ebp-4]; literal 0xffff/0x16/0x14; link_ok %s; probes text-strip %s push-byte-flip %s "
              "-> hi=10 call-rel32-flip %s"
              % (len(bad), bad, link_ok, strip_ok, flip_ok, callee_probe))
    return ok, detail


def gate_g2(st):
    maps = {r["site"]: r for r in st["sites"]}
    bad = [hex(s) for s in C.SITE_ORDER if maps[s]["decode"] != DECODE_EXPECT[s]]
    bf = st["body"]
    body_ok = (bf["anchors_ok"] and bf["anchors_checked"] == 36 and bf["switch_cases"] == 22
               and bf["switch_case_lo"] == 0
               and maps[0x519DBE]["hi"] == ("imm", 0x16)
               and maps[0x5AA212]["decode"]["cand_loop_bound"] == 0x59)
    ok = not bad and body_ok
    detail = ("feature dicts 6/6 exact; bad %s; ghidra_out body anchors %d checked ok %s; "
              "FUN_00519b00 switch(uVar6) cases %d (0..0x15) == 0x16 range; "
              "0x51a6fc ring loop bound 9 -> fallback draw+1 idx into 0x67850c; "
              "0x5aa212 candidate loop cmp esi,0x59 (89 candidates 0..88) argmax "
              "cmp eax,[ebp-8] / mov [ebp-8],eax / mov [ebp-0xc],esi / return [ebp-0xc]"
              % (bad, bf["anchors_checked"], bf["anchors_ok"], bf["switch_cases"]))
    return ok, detail


def gate_g3(st):
    h = st["hist"]
    b102 = C.b102_counts()
    b95_pin = list(DC.B95_LCG_PIN)
    ev_ok = (h["b101_equal"] is True and h["b101_rows_sha16"] == B101_HIST_PIN
             and len(h["b101_rows"]) == 23)
    pin_ok = (ev_ok and h["hist_sha16"] == B101_HIST_PIN and h["hist_equal"] is True
              and len(h["ha"]) == 23 and h["site_totals"] == list(SITE_TOTALS)
              and h["turn_totals"] == list(TURN_TOTALS)
              and b102 == list(TURN_TOTALS) and h["turn_totals"] == b95_pin
              and sum(h["site_totals"]) == 107 == sum(h["turn_totals"])
              and table_sha(h["table"]) == TABLE_SHA16
              and [r["total"] for r in h["table"]] == [sum(r["counts"]) for r in h["table"]]
              and all(len(r["counts"]) == 6 for r in h["table"]))
    ok = pin_ok
    detail = ("B101 evidence G3 parsed rows %d sha16 %s pin %s == log hist %s; hist rows %d sha16 "
              "%s pin %s equal A==B %s; per-interval per-site counts 12x6 totals %s == B95 pin %s "
              "== B102 counts %s; site totals %s sum %d; table sha16 %s pin %s"
              % (len(h["b101_rows"]), h["b101_rows_sha16"], B101_HIST_PIN, h["b101_equal"],
                 len(h["ha"]), h["hist_sha16"], B101_HIST_PIN, h["hist_equal"],
                 h["turn_totals"], b95_pin, b102, h["site_totals"], sum(h["site_totals"]),
                 table_sha(h["table"]), TABLE_SHA16))
    return ok, detail


def gate_g4(st, st2):
    blob, digest, art = st["blob"], st["digest"], st["art"]
    dec = hashlib.sha256(blob.encode()).hexdigest()[:16]
    sha_ok = (digest == dec == DIGEST_PIN and len(blob) == BLOB_BYTES_PIN)
    det_ok = (st2["blob"] == blob and st2["digest"] == digest)
    rt = json.loads(blob)
    shape_ok = (rt.get("schema") == SCHEMA
                and rt.get("sites_sha16") == SITES_SHA16
                and [r["site"] for r in rt.get("sites", [])] == list(C.SITE_ORDER)
                and all(set(r) >= {"site", "call", "fn", "callee", "lo", "raw_hi", "hi",
                                   "bound_link", "post", "decode"}
                        for r in rt.get("sites", []))
                and len(rt.get("per_interval", [])) == 12
                and all(len(r["counts"]) == 6 for r in rt.get("per_interval", []))
                and rt.get("site_totals") == list(SITE_TOTALS)
                and rt.get("turn_totals") == list(TURN_TOTALS)
                and rt.get("body", {}).get("anchors_ok") is True
                and rt.get("reused", {}).get("b101_hist_sha16") == B101_HIST_PIN
                and rt.get("reused", {}).get("b95_lcg_pin") == list(TURN_TOTALS)
                and rt.get("reused", {}).get("b102_digest") == B102_DIGEST_PIN
                and rt.get("reused", {}).get("b102_counts") == list(TURN_TOTALS))
    ok = sha_ok and det_ok and shape_ok
    detail = ("build1 %s build2 %s blob equal %s | sha256(blob)[:16] %s pin %s | %d B "
              "(pin %d) | shape %s"
              % (digest, st2["digest"], st2["blob"] == blob, dec, DIGEST_PIN,
                 len(blob), BLOB_BYTES_PIN, shape_ok))
    return ok, detail


def site_lines(st):
    out = ["G1  decoded draw sites from raw bytes (evidence/b106_sites.txt):",
           "site     fn              call     callee   lo  hi-range                    consumer / loop"]
    loop_tag = {0x588577: "bulk: guard DAT_0091c62c==0; cmp esi,edx jl 0x5888a4",
                0x5EBB62: "turn0: while([obj+0x400]==0); st [obj+0x400]=draw",
                0x519D54: "event pick: skip if draw>=DAT_00985af4; idx*0x130",
                0x519DBE: "event type: switch(draw) 22 arms 0..0x15",
                0x51A6FC: "event arm 7/8: draw+1 fallback ring idx after 9-ring scan",
                0x5AA212: "candidate loop 0..0x58: argmax (cmp eax,[ebp-8]; store best)"}
    for r in st["sites"]:
        out.append("0x%06x %-14s 0x%06x 0x%06x %-3d %-27s %s"
                   % (r["site"], r["fn"], r["call"], r["callee"], r["lo"][1],
                      HI_LABEL[r["site"]], loop_tag[r["site"]]))
    return out


def interval_lines(st):
    h = st["hist"]
    out = ["",
           "G3  per-interval per-site draw counts (interval k = turn k = boundary k -> k+1;",
           "    B101 histogram sha16 %s pin, 107 draws over 12 intervals):" % B101_HIST_PIN,
           "turn year  0x588577 0x5ebb62 0x519d54 0x519dbe 0x51a6fc 0x5aa212  total"]
    for r in h["table"]:
        out.append("%4d %4d  %8s %8s %8s %8s %8s %8s %5d"
                   % (r["turn"], r["year"], *[str(x) for x in r["counts"]], r["total"]))
    out.append("%-9s %8d %8d %8d %8d %8d %8d %5d"
               % ("totals", *h["site_totals"], sum(h["site_totals"])))
    out.append("table sha16 %s pin %s; B95/B102 per-interval totals %s"
               % (table_sha(h["table"]), TABLE_SHA16, h["turn_totals"]))
    return out


def evaluate():
    R = Report()
    R.say("B106  sim.lcguse: decode the six live LCG draw call sites from the function bytes")
    R.say("      (evidence/b106_sites.txt: objdump raw bytes; ghidra_out function bodies) -")
    R.say("      call arguments/ranges, loop context, returned-value consumer; per-interval")
    R.say("      per-site draw-count table == B101 histogram pin 3ceab8711f8105d7.")
    R.say("UNMODELED: static decode only (no re-run of the box); the semantic label of each")
    R.say("      function's game role beyond the decoded draw use; CRT _rand branch values;")
    R.say("      computed bound values at runtime (local_54/local_8 are per-call state);")
    R.say("      non-live call sites in the same functions; no box, /proc, gdb or binary load.")
    st = C.build()
    for ln in site_lines(st):
        R.say(ln)
    for ln in interval_lines(st):
        R.say(ln)
    R.say("")
    st2 = C.build()
    checks = [("G0 pins + census + body anchors", gate_g0(st)),
              ("G1 decoded draw args/ranges (bytes)", gate_g1(st)),
              ("G2 decoded loop context + consumer", gate_g2(st)),
              ("G3 per-interval per-site counts == B101 pin", gate_g3(st)),
              ("G4 determinism + artifact", gate_g4(st, st2))]
    for name, (ok, detail) in checks:
        R.gate(name, ok, detail)
    return st["art"], st["digest"], R, st


def accept(out_path=EVID):
    art, digest, R, st = evaluate()
    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        R.say("FAIL B106: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc_ = 1
    else:
        R.say("PASS B106: %d/%d gates  digest %s" % (n_ok, n_all, digest))
        rc_ = 0
    header = ["B106  draw-use decode (lcguse) - evidence",
              "accept: python3 -u -m sim.lcguse",
              "bytes: evidence/b106_sites.txt sha16 %s (capture scripts/b106_capture_sites.py; "
              "local programs/terran.exe objdump, NOT run by the accept)" % SITES_SHA16,
              "ghidra bodies: %s" % " ".join("%s %s" % (f, p) for f, p in SHARD_PINS.items()),
              "intervals: B95/B101/B102 convention interval k = trace turn k = boundary k -> k+1; "
              "B101 hist pin %s; B102 digest %s" % (B101_HIST_PIN, B102_DIGEST_PIN)]
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(header + [""] + R.lines) + "\n")
    return rc_


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.lcguse")
    ap.add_argument("--out", default=EVID)
    a = ap.parse_args(argv)
    return accept(out_path=a.out)


if __name__ == "__main__":
    sys.exit(main())

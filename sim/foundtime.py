"""sim.foundtime - rung B100 (slice P58): founding TIMING law probe (BLOCKED).

B90 decoded WHERE the AI founds (FUN_0055f650 predicate/chooser) and replayed
the forced-seed 30-turn trace with its TIMING read from the trace's recorded
n_bases deltas (founds rounds 12,16,19,25,28; destroy 14).  B100 asks what
gates the founder call in time: the callers of FUN_0055f650 / FUN_005aa030,
the pod/build trigger (Colony Pod production completion, plan byte, startup
count caps 3/4/5) and the ordering within a turn.

Decoded statically from the ghidra_out dump (no box, /proc, gdb or game-binary
load):
  * FUN_0055f650 is called from exactly two sites: FUN_0050d140 (active-unit
    action, shard_013.c:2170) and FUN_0056cdf0 (AI unit order, shard_014.c:13716).
    FUN_0056cdf0 is called from FUN_0056d0c0 (AI faction turn, shard_014.c:13811)
    and FUN_0050ef60 (unit order loop, shard_013.c:2734); the AI faction turn
    FUN_0056d0c0 is called in the per-faction loop of FUN_00520c10 (:11795) and
    in stage 5 of FUN_00521070 (:12130) AFTER FUN_005208f0 (the per-player
    start sequence) in the same iteration.
  * FUN_005208f0 runs, in order, FUN_00520540 (base production visit) ->
    FUN_00556690 (AI strategy pass) -> FUN_005a1ad0; so a Colony Pod completed
    by the visit can be processed by that faction's unit orders the same turn.
  * FUN_005aa030 (weighted CRT/LCG pick) is called from exactly three sites:
    FUN_0048b9a0 (:9362, the tech-pick chain FUN_005ab000 -> FUN_0048b9a0),
    FUN_0059ce10 (:14436, startup placement, caps 3/4/5) and FUN_0059ec90
    (:16401, new-game faction init).  None is the production trigger.
  * The production visit FUN_004ef6d0 adds income, calls the governor
    FUN_004e5ae0 (-> FUN_004f6030 30,475 B -> FUN_004e5560, which writes the
    queue head at base+0x50), then loops while head != -0x26 and pays only when
    storage >= FUN_004e40a0 * FUN_005ac950.  Those four production functions
    have ZERO CRT/LCG references.

BLOCKED: the forced-seed traces record only aggregate state (no per-base
queue/storage, no unit positions) and the save's 18 queues are empty
(pending==0, stale heads), so the rounds at which Colony Pods complete depend
on the undecoded per-round governor choice FUN_004f6030 (30,475 B) plus the
RNG-driven state it reads.  The probe gates every decoded fact and the honest
blocked determination; it does not fabricate a founding-round prediction.

  python3 -u -m sim.foundtime  ->  PASS B100-PROBE: <n>/<n> gates  digest <hex16>
  writes evidence/b100_foundtime.txt.  Zero box, /proc, gdb or game-binary load.
"""
import glob
import hashlib
import json
import os
import re
import struct
import sys

from . import aifoundcore as afc
from . import queue as soq

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRACE_A = os.path.join(ROOT, "evidence", "trace_b82a.jsonl")
TRACE_B = os.path.join(ROOT, "evidence", "trace_b82b.jsonl")
SAV = os.path.join(ROOT, "programs", "saves", "m54b_clean.SAV")
EVID = os.path.join(ROOT, "evidence", "b100_foundtime.txt")

PIN_PATHS = {
    "trace_a": TRACE_A, "trace_b": TRACE_B, "sav": SAV,
    "shard_009.c": os.path.join(ROOT, "ghidra_out", "shard_009.c"),
    "shard_012.c": os.path.join(ROOT, "ghidra_out", "shard_012.c"),
    "shard_013.c": os.path.join(ROOT, "ghidra_out", "shard_013.c"),
    "shard_014.c": os.path.join(ROOT, "ghidra_out", "shard_014.c"),
    "shard_015.c": os.path.join(ROOT, "ghidra_out", "shard_015.c"),
}
PINS = {
    "trace_a": "e4bf6767cc3168ec", "trace_b": "f31ddcfcd3f649be",
    "sav": "74d0f44ab9b9290b", "shard_009.c": "b8ea4f73bc59a976",
    "shard_012.c": "d24d8a7353bbfb21", "shard_013.c": "96c24279b0fe7a31",
    "shard_014.c": "f2d37c1231a38f1b", "shard_015.c": "fcfcc641560d1d64",
}
AGG_KEYS = {"year", "turn_no", "player", "cur_player", "turn_flags", "mode_flags",
            "n_bases", "bases_ours", "units_ours"}
EXPECT_CALLS_55 = [("shard_013.c", 2170, "FUN_0050d140"),
                   ("shard_014.c", 13716, "FUN_0056cdf0")]
EXPECT_CALLS_AA = [("shard_009.c", 9362, "FUN_0048b9a0"),
                   ("shard_015.c", 14436, "FUN_0059ce10"),
                   ("shard_015.c", 16401, "FUN_0059ec90")]
EXPECT_FOUNDS = [12, 16, 19, 25, 28]
EXPECT_DESTROYS = [14]
GOVERNOR_SIZE = 30475
QUESTION = ("What is the per-turn production state of the forced-seed run - which item each "
            "AI base queues (the FUN_004e5ae0 -> FUN_004f6030 governor choice) and its "
            "storage/visit outcome each round, or a box capture of the "
            "FUN_0056cdf0 -> FUN_0055f650 founder calls by turn - so the founding rounds can "
            "be computed from the law instead of read from the trace's n_bases deltas?")
DIGEST_PIN = "6ceb163b990935f0"
BLOB_BYTES_PIN = 2578

HDR_CACHE = {}


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def shard_list():
    base = os.path.join(ROOT, "ghidra_out")
    return sorted(os.path.basename(p) for p in glob.glob(os.path.join(base, "shard_*.c")))


def hdrs(rel):
    if rel not in HDR_CACHE:
        out = []
        path = os.path.join(ROOT, "ghidra_out", rel)
        for i, ln in enumerate(open(path, encoding="utf-8", errors="replace"), 1):
            if ln.startswith("// ==== "):
                m = re.match(r"// ==== (\S+) @ 0x[0-9a-f]+ size=(\d+)", ln)
                if m:
                    out.append((i, m.group(1), int(m.group(2))))
        HDR_CACHE[rel] = out
    return HDR_CACHE[rel]


def enclosing(rel, line):
    cur = None
    for i, n, _s in hdrs(rel):
        if i <= line:
            cur = n
        else:
            break
    return cur


def header_size(name):
    for rel in shard_list():
        for _i, n, s in hdrs(rel):
            if n == name:
                return s
    return None


def body_of(name):
    for rel in shard_list():
        for i, n, _s in hdrs(rel):
            if n == name:
                return afc.func_body(os.path.join(ROOT, "ghidra_out", rel), name)
    return ""


def rng_sites_in(name, rel="shard_012.c"):
    """(line, token) of every CRT _rand / LCG reference inside `name`'s body lines."""
    path = os.path.join(ROOT, "ghidra_out", rel)
    lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
    hs = hdrs(rel)
    start = [i for i, n, _s in hs if n == name][0]
    nxt = [h[0] for h in hs if h[0] > start]
    end = (nxt[0] - 1) if nxt else len(lines)
    out = []
    for i in range(start, end + 1):
        ln = lines[i - 1]
        for tok in ("_rand(", "FUN_00625af1", "FUN_00625ad4", "0x999fa0"):
            if tok in ln:
                out.append((i, tok))
    return out


def find_calls(name):
    """Every direct call site of `name` across the 42 shard dumps, excluding its own definition."""
    rx = re.compile(r"\b" + re.escape(name) + r"\s*\(")
    out = []
    for rel in shard_list():
        path = os.path.join(ROOT, "ghidra_out", rel)
        for i, ln in enumerate(open(path, encoding="utf-8", errors="replace"), 1):
            if ln.startswith("// ====") or not rx.search(ln):
                continue
            if enclosing(rel, i) == name:
                continue
            out.append((rel, i, enclosing(rel, i)))
    return out


def load_trace(path):
    raw = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    return raw[0], raw[1:]


def target_rounds(rows, start):
    prev, founds, destroys = start, [], []
    for r in rows:
        nb = r["state_after"]["n_bases"]
        if nb > prev:
            founds.append(r["turn"])
        elif nb < prev:
            destroys.append(r["turn"])
        prev = nb
    return founds, destroys


def save_queue_state():
    sv = afc.start_ledger(SAV)["sv"]
    pend, heads = [], []
    for i in range(sv.n_bases):
        off = sv.bases_off + 304 * i
        pend.append(struct.unpack_from("<i", sv.data, off + soq.PENDING_OFF)[0])
        heads.append(struct.unpack_from("<i", sv.data, off + soq.HEAD_OFF)[0])
    return pend, heads


def blocked_result(info):
    """Derive the blocked verdict from measured inputs: if the traces carried
    per-base/per-unit state or the save carried a live queue, the trigger would
    be observable (source state-present); with only the 9 aggregate fields and
    18 empty queues no production schedule is in the committed state."""
    has_per_base = any(k not in AGG_KEYS for k in info.get("agg_all_keys", []))
    live = any(p != 0 for p in info.get("pend", []))
    if has_per_base or live:
        return {"predicted": None, "source": "state-present", "question": QUESTION}
    return {"predicted": None, "source": "unavailable", "question": QUESTION}


def order_checks():
    """Within-turn ordering from the decoded bodies (index order of the calls)."""
    def first(body, tok):
        return body.find(tok)

    b8f0 = body_of("FUN_005208f0")
    b0c10 = body_of("FUN_00520c10")
    b21070 = body_of("FUN_00521070")
    b6d0c0 = body_of("FUN_0056d0c0")
    b0ef60 = body_of("FUN_0050ef60")
    a, b, c = (first(b8f0, "FUN_00520540(param_1);"),
               first(b8f0, "FUN_00556690(param_1);"),
               first(b8f0, "FUN_005a1ad0(param_1,"))
    d1, d2 = first(b0c10, "FUN_005208f0(uVar6);"), first(b0c10, "FUN_0056d0c0(uVar6);")
    e1, e2 = first(b21070, "FUN_005208f0(uVar7);"), first(b21070, "FUN_0056d0c0(iVar9);")
    f = first(b6d0c0, "FUN_0056cdf0(iVar4)")
    g1, g2 = first(b0ef60, "FUN_0050d140();"), first(b0ef60, "FUN_0056cdf0(*piVar1)")
    return {
        "visit_before_strategy": 0 <= a < b < c,
        "c10_per_player_before_ai_turn": 0 <= d1 < d2,
        "stage_per_player_before_ai_turn": 0 <= e1 < e2,
        "ai_turn_calls_unit_order": f >= 0,
        "unit_loop_active_before_order": 0 <= g1 < g2,
    }


VISIT_TOKENS = (
    "*(int *)(psVar22 + 0x20) = *(int *)(psVar22 + 0x20) + *(int *)(psVar22 + 0x68);",
    "FUN_004e5ae0();",
    "while (iVar3 != -0x26) {",
    "iVar3 = FUN_004e40a0();",
    "iVar4 = FUN_005ac950();",
    "if (*(int *)(DAT_008f0d60 + 0x20) < iVar3 * iVar4) {",
)
GOV_TOKENS = ("(&DAT_0095da60)[param_1 * 0x4c] = param_2;",)
RNG_FREE = ("FUN_004e5ae0", "FUN_004f6030", "FUN_004e5560")


def build_all():
    pins = {k: sha16(p) for k, p in PIN_PATHS.items()}
    hdr_a, rows_a = load_trace(TRACE_A)
    hdr_b, rows_b = load_trace(TRACE_B)
    start_a = hdr_a["state"]["n_bases"]
    nb_a = [r["state_after"]["n_bases"] for r in rows_a]
    nb_b = [r["state_after"]["n_bases"] for r in rows_b]
    founds, destroys = target_rounds(rows_a, start_a)
    agg_all = set()
    for r in rows_a + rows_b:
        agg_all |= set(r["state_after"].keys())
    agg_ok = agg_all == AGG_KEYS
    tb_ok = (len(rows_b) == 30 and [r["turn"] for r in rows_b] == list(range(30))
             and [r["year_after"] for r in rows_b] == list(range(2151, 2181))
             and hdr_b["state"]["n_bases"] == 18)
    shard_count = len(shard_list())
    calls55 = find_calls("FUN_0055f650")
    callsaa = find_calls("FUN_005aa030")
    anchors = afc.anchor_report()
    order = order_checks()
    visit = body_of("FUN_004ef6d0")
    gov = body_of("FUN_004e5560")
    visit_ok = {t: (t in visit) for t in VISIT_TOKENS}
    gov_ok = {t: (t in gov) for t in GOV_TOKENS}
    chain = {"5ae0_calls_4f6030": "FUN_004f6030(param_1,0,0,0)" in body_of("FUN_004e5ae0"),
             "5ae0_calls_4e5560": "FUN_004e5560(param_1,uVar3)" in body_of("FUN_004e5ae0")}
    visit_rng = rng_sites_in("FUN_004ef6d0")
    rng_refs = {n: afc.scan_rng(body_of(n)) for n in RNG_FREE}
    gsize = header_size("FUN_004f6030")
    pend, heads = save_queue_state()
    binfo = {"agg_all_keys": sorted(agg_all), "pend": pend, "agg_ok": agg_ok}
    blocked = blocked_result(binfo)
    blocked_probe = blocked_result({"agg_all_keys": ["n_bases", "base_queues"],
                                    "pend": [1], "agg_ok": False})
    art = {
        "schema": "smac-foundtime/1",
        "pins": pins,
        "pins_declared": dict(PINS),
        "start": start_a,
        "shard_count": shard_count,
        "trace_b_ok": tb_ok,
        "rows": len(rows_a),
        "years": [rows_a[0]["year_after"], rows_a[-1]["year_after"]],
        "nb_equal": nb_a == nb_b,
        "agg_keys": sorted(AGG_KEYS),
        "agg_ok": agg_ok,
        "target_founds": founds,
        "target_destroys": destroys,
        "calls_55": [list(x) for x in calls55],
        "calls_aa": [list(x) for x in callsaa],
        "anchors": {k: anchors.get(k) for k in
                    ("plan_load", "plan8_pred", "ring_loop", "ring_tables",
                     "founder_call", "own_tile", "b55_rng", "aa_ai_leg", "aa_crt",
                     "aa_lcg", "aa_order", "startup_parsed")},
        "order": order,
        "visit": visit_ok,
        "gov": gov_ok,
        "chain": chain,
        "visit_rng": [list(x) for x in visit_rng],
        "rng": rng_refs,
        "governor_size": gsize,
        "save_pending": pend,
        "save_heads_stale": sum(1 for h in heads if h != soq.SENTINEL),
        "head_distinct": len(set(heads)),
        "blocked": blocked,
        "blocked_probe_source": blocked_probe["source"],
    }
    return {"pins": pins, "rows_a": rows_a, "rows_b": rows_b, "start": start_a,
            "nb_a": nb_a, "nb_b": nb_b, "founds": founds, "destroys": destroys,
            "agg_ok": agg_ok, "agg_all": sorted(agg_all), "tb_ok": tb_ok,
            "shard_count": shard_count, "calls55": calls55, "callsaa": callsaa,
            "anchors": anchors, "order": order, "visit_ok": visit_ok, "gov_ok": gov_ok,
            "chain": chain, "visit_rng": visit_rng, "rng_refs": rng_refs, "gsize": gsize,
            "pend": pend, "heads": heads, "blocked": blocked,
            "blocked_probe": blocked_probe, "art": art}


def digest_of(table):
    blob = json.dumps(table, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(blob.encode()).hexdigest()[:16], len(blob)


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def evaluate(out_path=EVID, write=True):
    R = Report()
    R.say("B100 sim.foundtime: founding TIMING law probe - callers, production trigger, turn"
          " ordering; forced-seed trace target evidence/trace_b82a.jsonl 30 turns")
    R.say("OUTCOME: BLOCKED - the per-round AI production choice (governor FUN_004f6030) is"
          " not decoded and the traces carry no per-base state")
    st = build_all()
    bad = [k for k in PINS if st["pins"].get(k) != PINS[k]]
    rows_a, rows_b = st["rows_a"], st["rows_b"]
    g0_ok = (not bad and len(rows_a) == 30 and len(rows_b) == 30
             and [r["turn"] for r in rows_a] == list(range(30))
             and [r["year_after"] for r in rows_a] == list(range(2151, 2181))
             and st["start"] == 18 and st["nb_a"] == st["nb_b"]
             and st["tb_ok"]
             and st["founds"] == EXPECT_FOUNDS and st["destroys"] == EXPECT_DESTROYS
             and st["agg_ok"])
    R.say("")
    R.say("G0  pins_bad %s | trace_a %s trace_b %s sav %s | rows %d years %d..%d start %d"
          % (bad, st["pins"]["trace_a"], st["pins"]["trace_b"], st["pins"]["sav"],
             len(rows_a), rows_a[0]["year_after"], rows_a[-1]["year_after"], st["start"]))
    R.say("    trace oracle (NOT a prediction): founds %s destroys %s | state_after keys %s"
          % (st["founds"], st["destroys"], sorted(AGG_KEYS)))
    R.gate("G0 pins + trace oracle (aggregate-only state)", g0_ok,
           "8 input sha16 pins; trace A/B 30 rows years 2151..2180 start 18 A==B n_bases;"
           " trace B rows/turns/years/start checked too; trace-derived target founds [12,16,19,25,28] destroys [14]; every state_after key"
           " set == the 9 aggregate fields (no per-base/per-unit state)")

    c55 = [tuple(x) for x in st["calls55"]]
    a = st["anchors"]
    g1_ok = (c55 == EXPECT_CALLS_55 and st["shard_count"] == 42
             and all(a.get(k) for k in ("plan_load", "plan8_pred", "ring_loop",
                                        "ring_tables", "founder_call", "own_tile"))
             and a.get("b55_rng") == []
             and afc.found_predicate(8, 0) and not afc.found_predicate(8, 9)
             and not afc.found_predicate(2, 0))
    R.say("")
    R.say("G1  FUN_0055f650 call sites %s | plan8 %s founder_call %s own_tile %s rng %s"
          % (c55, a.get("plan8_pred"), a.get("founder_call"), a.get("own_tile"),
             a.get("b55_rng")))
    R.gate("G1 founder callers", g1_ok,
           "all 42 shards scanned; exactly two direct call sites of FUN_0055f650: shard_013.c:2170 (FUN_0050d140) and"
           " shard_014.c:13716 (FUN_0056cdf0); plan-load/plan-8/ring-loop/tables/own-tile"
           " anchors true; b55_rng []; predicate rejects case 2 and esi 9")

    caa = [tuple(x) for x in st["callsaa"]]
    caps = tuple(t[3] for t in a.get("startup_parsed", []))
    g2_ok = (caa == EXPECT_CALLS_AA and a.get("aa_ai_leg") and a.get("aa_crt")
             and a.get("aa_lcg") and a.get("aa_order") and caps == (3, 4, 5))
    R.say("")
    R.say("G2  FUN_005aa030 call sites %s | ai_leg %s ai_crt %s human_lcg %s order %s |"
          " startup caps %s"
          % (caa, a.get("aa_ai_leg"), a.get("aa_crt"), a.get("aa_lcg"),
             a.get("aa_order"), caps))
    R.gate("G2 FUN_005aa030 callers + caps", g2_ok,
           "exactly three direct call sites: shard_009.c:9362 (FUN_0048b9a0),"
           " shard_015.c:14436 (FUN_0059ce10), shard_015.c:16401 (FUN_0059ec90); AI leg CRT"
           " before human leg LCG; startup tuples caps 3/4/5")

    o = st["order"]
    g3_ok = all(o.values())
    R.say("")
    R.say("G3  within-turn ordering %s" % o)
    R.gate("G3 within-turn ordering", g3_ok,
           "FUN_005208f0: FUN_00520540 (production visit) before FUN_00556690 (AI strategy)"
           " before FUN_005a1ad0 (shard_013.c:11659,11666,11668); FUN_00520c10 per-faction loop:"
           " FUN_005208f0 before FUN_0056d0c0 (shard_013.c:11787,11795); FUN_00521070:"
           " FUN_005208f0 before FUN_0056d0c0 (shard_013.c:11984,12130); FUN_0056d0c0 calls"
           " FUN_0056cdf0(iVar4) (shard_014.c:13811); FUN_0050ef60 FUN_0050d140 before"
           " FUN_0056cdf0 (shard_013.c:2663,2734)")

    v_ok = all(st["visit_ok"].values()) and all(st["gov_ok"].values())
    chain_ok = all(st["chain"].values())
    rng_ok = all(st["rng_refs"][n] == [] for n in RNG_FREE)
    vrng_ok = (len(st["visit_rng"]) >= 1
               and all(ln > 20722 for ln, _t in st["visit_rng"]))
    save_ok = (len(st["pend"]) == 18 and all(p == 0 for p in st["pend"])
               and len(st["heads"]) == 18 and all(h != soq.SENTINEL for h in st["heads"])
               and len(set(st["heads"])) >= 5 and st["heads"][0] == 2)
    g4_ok = (v_ok and chain_ok and rng_ok and vrng_ok and save_ok
             and st["gsize"] == GOVERNOR_SIZE)
    R.say("")
    R.say("G4  visit tokens %d/%d gov tokens %d/%d chain %s | rng_refs %s | visit_rng"
          " sites %s | governor FUN_004f6030 size %s | save pending %s heads stale %d/18"
          " distinct %d"
          % (sum(st["visit_ok"].values()), len(VISIT_TOKENS),
             sum(st["gov_ok"].values()), len(GOV_TOKENS), st["chain"], st["rng_refs"],
             st["visit_rng"], st["gsize"], sorted(set(st["pend"])),
             sum(1 for h in st["heads"] if h != soq.SENTINEL), len(set(st["heads"]))))
    R.gate("G4 production trigger + governor (no live queues in the save)", g4_ok,
           "FUN_004ef6d0 has the income add (shard_012.c:20695), governor call FUN_004e5ae0"
           " (:20707), while head != -0x26 pay loop (:20711), FUN_004e40a0/FUN_005ac950 price"
           " (:20715,:20720) and storage gate (:20722); FUN_004e5560 writes the head"
           " (shard_012.c:14650); FUN_004e5ae0 calls FUN_004f6030 and FUN_004e5560; zero CRT/LCG"
           " refs in FUN_004e5ae0/FUN_004f6030/FUN_004e5560 and the visit body's own _rand"
           " sites (shard_012.c:21785,21873,21882) all sit after the queue prelude gate at"
           " :20722; FUN_004f6030 header size 30475; m54b_clean 18/18 bases pending==0 with"
           " non-sentinel stale heads (12 distinct, base0 head 2)")

    b = st["blocked"]
    prem_ok = (st["agg_all"] == sorted(AGG_KEYS) and st["pend"] == [0] * 18)
    probe_ok = (st["blocked_probe"]["source"] != "unavailable"
                and st["blocked_probe"]["predicted"] is None)
    g5_ok = (b.get("predicted") is None and b.get("source") == "unavailable"
             and prem_ok and probe_ok
             and isinstance(b.get("question"), str) and "FUN_004f6030" in b["question"]
             and len(b["question"]) > 20)
    R.say("")
    R.say("G5  blocked predicted %r source %r | premise agg_all==9 %s pending==0 %s |"
          " probe source %r question_len %d"
          % (b.get("predicted"), b.get("source"), st["agg_all"] == sorted(AGG_KEYS),
             st["pend"] == [0] * 18, st["blocked_probe"]["source"],
             len(b.get("question") or "")))
    R.gate("G5 BLOCKED determination / anti-copy", g5_ok,
           "blocked verdict is derived from measured premises (trace key set == 9 aggregate"
           " fields, 18/18 save queues pending 0): source == unavailable and predicted None"
           " (a trace-sourced or non-None prediction FAILS); the derivation reacts to"
           " synthetic per-base/live-queue inputs (probe source state-present); the question"
           " is non-empty and names FUN_004f6030")

    st2 = build_all()
    table = st["art"]
    blob = json.dumps(table, sort_keys=True, separators=(",", ":"), default=str)
    dg = hashlib.sha256(blob.encode()).hexdigest()[:16]
    g6_ok = (st["pins"] == st2["pins"]
             and digest_of(table) == digest_of(st2["art"])
             and dg == digest_of(table)[0] and dg == DIGEST_PIN
             and len(blob) == BLOB_BYTES_PIN)
    R.say("")
    R.say("G6  determinism x2 digest %s == sha256 %s | len %d pin %s/%d"
          % (dg, digest_of(table)[0], len(blob), DIGEST_PIN, BLOB_BYTES_PIN))
    R.gate("G6 determinism + smac-foundtime/1 digest", g6_ok,
           "two independent builds give the same canonical smac-foundtime/1 blob digest %s == "
           "sha256(blob)[:16] == pin, %d B == pin" % (dg, len(blob)))

    ng = sum(1 for _n, ok in R.gates if ok)
    nt = len(R.gates)
    R.say("")
    R.say("%s B100-PROBE: %d/%d gates  digest %s"
          % ("PASS" if ng == nt else "FAIL", ng, nt, dg))
    R.say("BLOCKED B100: %s" % QUESTION)
    if write:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return R, st


def main(argv=None):
    R, _st = evaluate()
    return 0 if all(g for _n, g in R.gates) else 1


if __name__ == "__main__":
    sys.exit(main())

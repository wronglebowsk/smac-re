"""B121 pact execution - B109 30-row table + B57 AI choice over a synthetic
3-faction world, with per-turn effects on faction state as a structured stream.

  python3 -u -m sim.pacts  -> PASS B121: <n>/<n> gates  digest <hex16>
Zero box, /proc, gdb or game-binary load; pure text reads of committed evidence + shard.
"""
import hashlib
import json
import os
import re

from sim import aidiplo as AD
from sim import diplo as D
from sim import diplo2 as B109
from sim import diplo2core as X
from sim import pactscore as P
from sim import relations as R
from sim import treaty as T

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence")
OUT = os.path.join(EVID, "b121_pacts.txt")
SHARD = os.path.join(ROOT, "ghidra_out", "shard_012.c")

PINS = {
    "b109_sha": "81773826ace4b5e4",
    "b57_sha": "384e6dcd187e5f76",
    "b40_sha": "a779d734271852a8",
    "shard_sha": "d24d8a7353bbfb21",
    "b109_digest": "5243883b33d00232",
    "b57_digest": "53c80686f54baf50",
    "b57_run": "e309f628c0c0e92a",
    "b44_base": "4c5edb1a92011258",
}
WINDOW_PIN = "b20f5818dee2d861"
TABLE_PIN = "dfa17ce451cf8b29"
MATRIX_PIN = "3ea13cfcaeb15089"
STREAM_PIN = "02654765573e6134"
SNAP_PIN = "eec617e3b827daf6"
SCHEMA = "smac-pacts/1"
GATES = ("G0", "G1", "G2", "G3", "G4", "G5", "G6", "G7")
STATES_PIN = ("NONE", "CONTACT", "TRUCE", "TREATY", "PACT", "WAR")
ACTIONS_PIN = ("contact", "truce", "treaty", "pact", "vendetta")
REPS_PIN = {"NONE": 0x0, "CONTACT": 0x8, "TRUCE": 0x4, "TREATY": 0x2,
            "PACT": 0x3, "WAR": 0x80000118}

ANCHORS = [
    (562, "FUN_004cca50 @ 0x4cca50 size=715"),
    (595, "FUN_004e3b50(uVar5,iVar8,iVar2,0,0)"),
    (596, "DAT_0094e488"),
    (597, "& 0x11) == 0"),
    (598, "DAT_00985b10"),
    (600, "& 2) == 0"),
    (601, "FUN_00551a20(uVar5,uVar3,0x10)"),
    (604, "FUN_005076d0(uVar5,uVar3,0xffffffff)"),
]

# Expected effect-tag matrix for the 30-row table (slot dwords seeded nonzero).
EXPECT_TAGS = {
    "NONE contact": ["commlink_added"],
    "NONE truce": ["truce_added"],
    "NONE treaty": ["treaty_added"],
    "NONE pact": ["pact_added", "treaty_added", "pact_implies_treaty"],
    "NONE vendetta": ["declares_war", "commlink_added"],
    "CONTACT contact": [],
    "CONTACT truce": ["truce_added"],
    "CONTACT treaty": ["treaty_added"],
    "CONTACT pact": ["pact_added", "treaty_added", "pact_implies_treaty"],
    "CONTACT vendetta": ["declares_war"],
    "TRUCE contact": ["commlink_added"],
    "TRUCE truce": [],
    "TRUCE treaty": ["treaty_added"],
    "TRUCE pact": ["pact_added", "treaty_added", "pact_implies_treaty"],
    "TRUCE vendetta": ["declares_war", "ladder_cleared", "commlink_added", "slot_zeroed"],
    "TREATY contact": ["commlink_added"],
    "TREATY truce": ["truce_added"],
    "TREATY treaty": [],
    "TREATY pact": ["pact_added", "pact_implies_treaty"],
    "TREATY vendetta": ["declares_war", "ladder_cleared", "commlink_added", "slot_zeroed"],
    "PACT contact": ["commlink_added", "pact_implies_treaty"],
    "PACT truce": ["truce_added", "pact_implies_treaty"],
    "PACT treaty": ["pact_implies_treaty"],
    "PACT pact": ["pact_implies_treaty"],
    "PACT vendetta": ["declares_war", "ladder_cleared", "commlink_added", "slot_zeroed"],
    "WAR contact": [],
    "WAR truce": ["ends_war", "truce_added"],
    "WAR treaty": ["ends_war", "treaty_added"],
    "WAR pact": ["ends_war", "pact_added", "treaty_added", "pact_implies_treaty"],
    "WAR vendetta": [],
}

ACT_TOTAL = {"contact": 39, "truce": 21, "treaty": 18, "pact": 18,
             "vendetta": 18, "expel": 18, "lease": 2}
ACT_ACTOR = {"0": 45, "1": 45, "2": 44}
STATE_TOTAL = {"NONE": 250, "CONTACT": 4, "TRUCE": 28, "TREATY": 24,
               "PACT": 24, "WAR": 120}
HUMAN_PIN = {
    "after_contact": [0, 0, 1, 0],
    "after_pact": [0, 0, 4, 0],
    "after_war": [1, 1, 5, 1, 0],
    "after_peace": [1, 1, 6, 0],
    "nonhuman_war": [0, 0, 0, 0],
}
LAW_CASES = [
    (0x0, 0b001, 0, 1, True, "vendetta"),
    (0x8, 0b001, 0, 1, True, "vendetta"),
    (0x8, 0b010, 0, 1, True, "vendetta"),
    (0x2, 0b001, 0, 1, True, "query:no-vendetta"),
    (0x6, 0b001, 0, 1, True, "query:no-vendetta"),
    (0x3, 0b001, 0, 2, True, "skipped:pact-or-war"),
    (0x10, 0b001, 0, 2, True, "skipped:pact-or-war"),
    (0x12, 0b001, 0, 2, True, "skipped:pact-or-war"),
    (0x0, 0b100, 0, 1, True, "skipped:no-human"),
    (0x0, 0b001, 0, -1, True, "skipped:no-rival"),
    (0x0, 0b001, 0, 0, True, "skipped:self"),
    (0x0, 0b001, 0, 1, False, "skipped:no-contact"),
]


def _line(ok, gid, text):
    return "%s %s %s" % ("ok  " if ok else "BAD ", gid, text)


def sha16_file(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


def _pass_digest(txt, tag):
    m = re.search(r"PASS %s: \d+/\d+ gates\s+digest ([0-9a-f]{16})" % tag, txt)
    return m.group(1) if m else None


def gate_g0():
    b109 = open(os.path.join(EVID, "b109_diplo2.txt")).read()
    b57 = open(os.path.join(EVID, "b57_aidiplo.txt")).read()
    b40 = open(os.path.join(EVID, "b40_expelhost.txt")).read()
    shard = open(SHARD, errors="replace").read()
    lines = shard.splitlines()
    sha = (sha16_file(os.path.join(EVID, "b109_diplo2.txt")),
           sha16_file(os.path.join(EVID, "b57_aidiplo.txt")),
           sha16_file(os.path.join(EVID, "b40_expelhost.txt")),
           sha16_file(SHARD))
    sha_ok = (sha[0] == PINS["b109_sha"] and sha[1] == PINS["b57_sha"]
              and sha[2] == PINS["b40_sha"] and sha[3] == PINS["shard_sha"])
    d109 = _pass_digest(b109, "B109")
    d57 = _pass_digest(b57, "B57")
    d40 = _pass_digest(b40, "B40")
    pass_ok = (d109 == PINS["b109_digest"] and d57 == PINS["b57_digest"]
               and d40 == "0e18b5762f3e6980")
    ins, win, prog, stores = B109._prog()
    wd = R.sha16(win)
    preds = [b["pred"] for b in prog]
    ops = [(a, k, i) for a, _p, k, i in R.flatten(prog)]
    win_ok = (wd == WINDOW_PIN and len(win) == 161 and stores == 8
              and preds == [0x7, 0x1, 0x10, 0x17, 0x1F, None]
              and ops == R.OPS_PINNED and len(ops) == 10
              and B109.TABLE_DIGEST == TABLE_PIN)
    anch_ok = len(lines) > 610
    bad_anch = []
    for ln, tok in ANCHORS:
        if ln > len(lines) or tok not in lines[ln - 1]:
            bad_anch.append(ln)
            anch_ok = False
    const_ok = (X.STATES == STATES_PIN and X.ACTIONS == ACTIONS_PIN
                and X.REPS == REPS_PIN and tuple(R.ACTIONS) == ACTIONS_PIN
                and R.WAR_SET == 0x80000108 and R.UPGRADE == 0x2
                and X.LEASE_MASK == 0x40 and X.LEASE_TICKS == 50
                and T.ARM_CELL_VALUE == 0x32)
    ok = sha_ok and pass_ok and win_ok and anch_ok and const_ok
    return ok, [
        "    pins: b109 %s b57 %s b40 %s shard012 %s; PASS digests %s / %s / %s; "
        "window %d insns %d stores digest %s; anchors %d/%d (bad %s)"
        % (sha[0], sha[1], sha[2], sha[3], d109, d57, d40, len(win), stores, wd,
           len(ANCHORS) - len(bad_anch), len(ANCHORS), bad_anch),
        _line(ok, "G0", "pins: B109/B57/B40 evidence sha16 + PASS digests, shard_012 "
              "sha16 %s, B109 byte window 161 insns / 8 stores / digest %s, 30-row "
              "table digest %s, FUN_004cca50 anchors re-read lines 595-605, 6 states / "
              "5 actions / reps, lease mask 0x40 / 50 ticks"
              % (PINS["shard_sha"], WINDOW_PIN, TABLE_PIN)),
    ]


def gate_g1():
    rows = B109._table()
    tlines = X.table_lines(rows)
    td = hashlib.sha256("\n".join(tlines).encode()).hexdigest()[:16]
    disagree = sum(1 for r in rows if not (r[4] == r[6] and r[5] == r[7]))
    sym = sum(1 for r in rows if r[4] == r[5] and r[6] == r[7])
    laws = True
    for r in rows:
        st, act, pre, m, wb, wba, wm, wma, nst = r
        if m != R.ACTIONS[act]:
            laws = False
        for w in (wb, wba, wm, wma):
            if (w & R.AT_WAR) and (w & R.WAR_SET) != R.WAR_SET:
                laws = False
            if act in X.PEACE and (w & R.AT_WAR):
                laws = False
            if (w & R.PACT) and not (w & R.TREATY):
                laws = False
        if act == "pact" and not (wb & R.PACT and wb & R.TREATY):
            laws = False
        if act == "contact" and ((wb & ~pre) & ~R.COMMLINK) != 0:
            laws = False
    mat, mm, explicit_ok = [], 0, True
    for r in rows:
        st, act, pre, mask, wb, wba, wm, wma, nst = r
        d = D.Diplomacy(n=2, human=-1)
        d.rel.slot[(0, 1)] = d.rel.slot[(1, 0)] = 1
        d.A[0][1] = d.A[1][0] = pre
        d.act(0, 1, act)
        post = d.A[0][1]
        slot_after = d.rel.slot.get((0, 1), 0) + d.rel.slot.get((1, 0), 0)
        tags = P.effect_tags(pre, post, 2, slot_after)
        want = EXPECT_TAGS["%s %s" % (st, act)]
        if post != wb or post != wm or post != wba or tags != want:
            mm += 1
        if act == "vendetta":
            if not (pre & R.AT_WAR) and "declares_war" not in tags:
                explicit_ok = False
            if (pre & R.AT_WAR) and "declares_war" in tags:
                explicit_ok = False
            if (pre & R.LADDER_MASK) and "ladder_cleared" not in tags:
                explicit_ok = False
            if (pre & R.LADDER_MASK) and "slot_zeroed" not in tags:
                explicit_ok = False
            if not (pre & R.LADDER_MASK) and "slot_zeroed" in tags:
                explicit_ok = False
        mat.append("%s %s 0x%x %s" % (st, act, post, ",".join(tags)))
    md = hashlib.sha256("\n".join(mat).encode()).hexdigest()[:16]
    ok = (len(rows) == 30 and td == TABLE_PIN and disagree == 0 and sym == 30
          and laws and mm == 0 and md == MATRIX_PIN and explicit_ok)
    return ok, ["    effect matrix (state action post tags):"] + [
        "    " + l for l in mat] + [
        "    table digest %s pinned %s disagreements %d; effect matrix digest %s "
        "pinned %s mismatches %d" % (td, TABLE_PIN, disagree, md, MATRIX_PIN, mm),
        _line(ok, "G1", "30-row table re-executed through the world model: byte/model "
              "disagreements 0, every post equals Relations.set, effect-tag matrix "
              "digest %s, war rows declare war/clear ladder/zero slot iff ladder held, "
              "peace rows never end WAR, contact adds only 0x8, pact carries "
              "PACT|TREATY" % MATRIX_PIN),
    ]


def gate_g2(w):
    exp = []
    for rnd in range(P.TURNS):
        for f in w.actors:
            if rnd == 0 and f in w.partner_of:
                exp.append((rnd, f, "lease", w.partner_of[f]))
            kind = AD.SCHEDULE[rnd % 8]
            if kind:
                others = w.allowed.get(f) or []
                if others:
                    p = others[((rnd // 8) + w.actors.index(f)) % len(others)]
                    exp.append((rnd, f, kind, p))
    trace_ok = (w.trace == exp and len(exp) == 134)
    ai_same = ai_bad = 0
    for rnd in range(P.TURNS):
        for f in w.actors:
            if f in w.partner_of:
                ai_same += 1
                if X.ai_rows(rnd, f, w.actors, w.partner_of, w.allowed) != \
                        P.plan_for(rnd, f, w.actors, w.partner_of, w.allowed):
                    ai_bad += 1
    plan_ok = ([(rnd, f, k, p) for rnd in range(P.TURNS) for f in w.actors
                for k, p in P.plan_for(rnd, f, w.actors, w.partner_of, w.allowed)]
               == exp)
    try:
        X.ai_rows(0, 2, w.actors, w.partner_of, w.allowed)
        raise_ok = False
    except KeyError:
        raise_ok = True
    at = {}
    for e in w.events:
        at[e["action"]] = at.get(e["action"], 0) + 1
    aa = {}
    for e in w.events:
        aa[str(e["actor"])] = aa.get(str(e["actor"]), 0) + 1
    ok = (trace_ok and plan_ok and ai_bad == 0 and ai_same == 100 and raise_ok
          and at == ACT_TOTAL and aa == ACT_ACTOR and w.match == [(0, 1)]
          and w.allowed == {0: [2], 1: [2], 2: [0, 1]})
    return ok, [
        "    world actors %s match %s partner_of %s allowed %s; trace %d rows == "
        "formula %s; ai_rows==plan_for %d/%d matched (bad %d); ai_rows KeyError for "
        "unmatched actor2=%s" % (w.actors, w.match, w.partner_of, w.allowed,
                                 len(w.trace), trace_ok, ai_same - ai_bad, ai_same,
                                 ai_bad, raise_ok),
        "    action totals %s; per-actor %s" % (at, aa),
        _line(ok, "G2", "B57 AI choice over the 3-actor world: 50 turns, 134 events "
              "== formula (contact 39, truce 21, treaty 18, pact 18, vendetta 18, "
              "expel 18, lease 2; per actor 45/45/44); plan_for == ai_rows on all 100 "
              "matched rows; ai_rows raises KeyError for unmatched actor 2 (declared "
              "adaptation)"),
    ]


def gate_g3(w):
    ins, win, prog, stores = B109._prog()
    bad = []
    sched = [e for e in w.events if e["action"] in R.ACTIONS]
    for e in sched:
        ea, eb, _eff = R.run_program(prog, e["pre_word"], e["mirror_pre"],
                                     R.ACTIONS[e["action"]])
        if (ea, eb) != (e["post_word"], e["mirror_post"]):
            bad.append(("byteprog", e["turn"], e["actor"], e["action"], e["target"]))
    for e in w.events:
        if (e["post_word"] & 0x1F) != (e["mirror_post"] & 0x1F):
            bad.append(("asym", e["turn"], e["actor"], e["target"]))
        for word in (e["post_word"], e["mirror_post"]):
            if (word & R.PACT) and (word & R.AT_WAR):
                bad.append(("pact+war", e["turn"], e["actor"], e["target"]))
            if (word & R.AT_WAR) and (word & R.WAR_SET) != R.WAR_SET:
                bad.append(("warword", e["turn"], e["actor"], e["target"]))
            if (word & R.PACT) and not (word & R.TREATY):
                bad.append(("pacttre", e["turn"], e["actor"], e["target"]))
        if e["action"] == "contact":
            if ((e["post_word"] & ~e["pre_word"]) & ~R.COMMLINK) != 0:
                bad.append(("contact+", e["turn"], e["actor"], e["target"]))
            if (e["pre_word"] & ~e["post_word"]) != 0:
                bad.append(("contact-", e["turn"], e["actor"], e["target"]))
        if e["action"] == "expel":
            if e["b_post"][1] != (e["b_pre"][1] | 2):
                bad.append(("expelB", e["turn"], e["actor"], e["target"]))
            if e["mirror_post"] != (e["mirror_pre"] | 0x100000):
                bad.append(("expelA", e["turn"], e["actor"], e["target"]))
    vend = [e for e in w.events if e["action"] == "vendetta"]
    vend_ok = all(e["post_word"] == 0x80000118 for e in vend)
    vend_new = [e for e in vend if not (e["pre_word"] & R.AT_WAR)]
    vend_new_ok = all("declares_war" in e["effects"] for e in vend_new)
    lad = [e for e in vend if e["pre_word"] & R.LADDER_MASK]
    lad_ok = all("ladder_cleared" in e["effects"] for e in lad)
    zero = [e for e in vend if "slot_zeroed" in e["effects"]]
    zero_ok = all((e["pre_word"] & R.LADDER_MASK) and e["slot_pre"] != 0
                  and e["slot_post"] == 0 for e in zero)
    nolad = [e for e in vend if not (e["pre_word"] & R.LADDER_MASK)]
    nolad_ok = all("slot_zeroed" not in e["effects"] and e["slot_pre"] == 0
                   for e in nolad)
    ends = [e for e in w.events if "ends_war" in e["effects"]]
    ends_ok = all(e["action"] in X.PEACE and (e["pre_word"] & R.AT_WAR) for e in ends)
    clean = D.Diplomacy(n=2, human=-1)
    n = clean.expel(0, 1, AD.expel_fixture(0, 1))
    rec = D.parse_b40()[0]
    clean_ok = (len(rec) == 7 and (n, clean.B[1][0], clean.A[1][0], clean.C[1][0])
                == (rec[1], rec[4], rec[5], rec[6]))
    ok = (not bad and len(sched) == 114 and vend_ok and vend_new_ok and lad_ok
          and zero_ok and nolad_ok and ends_ok and len(vend) == 18
          and len(vend_new) == 12 and len(lad) == 12 and len(zero) == 2
          and len(nolad) == 6 and len(ends) == 12 and clean_ok)
    return ok, [
        "    scheduled actions %d replayed through the dump-extracted byte program "
        "(run_program) bad %s; events bad %s" % (len(sched), bad[:4], bad[:4]),
        "    vendetta %d (new %d declares_war, pre-ladder %d ladder_cleared, "
        "slot_zeroed %d all pre-ladder+slot>0, no-ladder %d none) ends_war %d "
        "(all peace-after-war); clean expel (n,B,A,C)=(%d,%d,0x%x,%d) recorded "
        "S1=%s" % (len(vend), len(vend_new), len(lad), len(zero), len(nolad),
                   len(ends), n, clean.B[1][0], clean.A[1][0], clean.C[1][0],
                   (rec[1], rec[4], rec[5], rec[6])),
        _line(ok, "G3", "per-event effects: all 114 scheduled actions equal the "
              "dump-extracted byte program executed on the actual pre words; low 0x1f "
              "symmetric; no PACT+WAR; AT_WAR carries WAR_SET; PACT carries TREATY; "
              "18 vendettes end 0x80000118, 12 new ones declare war, 12 pre-ladder "
              "clear the ladder, 2 first-war slot zeroings; 12 ends_war only on "
              "peace-after-war; contact adds only 0x8; expel clean pair == B40 S1"),
    ]


def stream_lines(w):
    out = []
    for row in w.turn_log:
        ev = " ".join("%d:%s>%d" % (e["actor"], e["action"], e["target"])
                      for e in row["events"])
        fs = " ".join("f%d%s" % (f, "/".join(str(x) for x in
                                             row["factions"][str(f)]["words"]))
                      for f in w.actors)
        ex = (" exp " + ",".join("%d>%d" % (f, p) for f, p in row["expired"])
              if row["expired"] else "")
        out.append("    t%02d %s | %s%s" % (row["turn"], fs, ev, ex))
    return out


def gate_g4(w):
    tally = {}
    bad = []
    for row in w.turn_log:
        for f in w.actors:
            s = row["factions"][str(f)]
            for p in w.actors:
                st = s["states"][p]
                tally[st] = tally.get(st, 0) + 1
            if s["words"][f] != 0:
                bad.append(("diag", row["turn"], f))
            for name, bit in P.STATE_BITS:
                want = [p for p in w.actors if s["words"][p] & bit]
                if s["partners"][name] != want:
                    bad.append(("partner", row["turn"], f, name))
            want_war = [p for p in w.actors if s["words"][p] & R.AT_WAR]
            if s["at_war"] != want_war:
                bad.append(("atwar", row["turn"], f))
        A = [[row["factions"][str(f)]["words"][p] for p in w.actors]
             for f in w.actors]
        for f in w.actors:
            for p in w.actors:
                a = A[f][p]
                if (a & 0x1F) != (A[p][f] & 0x1F):
                    bad.append(("asym", row["turn"], f, p))
                if (a & R.PACT) and (a & R.AT_WAR):
                    bad.append(("pact+war", row["turn"], f, p))
                if (a & R.AT_WAR) and (a & R.WAR_SET) != R.WAR_SET:
                    bad.append(("warword", row["turn"], f, p))
                if (a & R.PACT) and (a & R.TREATY) != R.TREATY:
                    bad.append(("pacttre", row["turn"], f, p))
    sd, blob = P.sha16(w.turn_log)
    fd = P.sha16(w.turn_log[-1]["factions"])[0]
    ok = (not bad and tally == STATE_TOTAL and sd == STREAM_PIN and fd == SNAP_PIN
          and len(w.turn_log) == 50 and len(blob) > 0 and len(w.actors) == 3)
    return ok, stream_lines(w) + [
        "    snapshots 50 turns x 3 factions = 150, states %s; stream json %d B "
        "digest %s pinned %s; final snapshot digest %s pinned %s; invariants bad %s"
        % (tally, len(blob), sd, STREAM_PIN, fd, SNAP_PIN, bad[:4]),
        _line(ok, "G4", "faction-state snapshots + structured per-turn stream: 50 turns "
              "x 3 factions (150), words/states/partner sets/cells all re-derived, "
              "invariants hold at every snapshot, state tally %s, stream digest %s "
              "and final snapshot digest %s pinned" % (STATE_TOTAL, STREAM_PIN,
                                                       SNAP_PIN)),
    ]


def gate_g5(w):
    c01 = [row["factions"]["0"]["cells"][1] for row in w.turn_log]
    c10 = [row["factions"]["1"]["cells"][0] for row in w.turn_log]
    w01 = [row["factions"]["0"]["words"][1] for row in w.turn_log]
    w10 = [row["factions"]["1"]["words"][0] for row in w.turn_log]
    exp = [49 - t for t in range(50)]
    nz = 0
    total = 0
    for row in w.turn_log:
        for f in w.actors:
            for p in w.actors:
                total += 1
                if row["factions"][str(f)]["cells"][p]:
                    nz += 1
    ok = (c01 == exp and c10 == exp and w01 == [0x40] * 49 + [0]
          and w10 == [0x40] * 49 + [0]
          and w.arms == [(0, 0, 1), (0, 1, 0)]
          and w.expired == [(49, 0, 1), (49, 1, 0)]
          and nz == 98 and total == 450)
    return ok, [
        "    lease pair (0,1): cell t0..t3 %s ... t48 %d t49 %d; word t0 0x%x t48 "
        "0x%x t49 0x%x; pair (1,0) same=%s; arms %s; expired %s; nonzero cell "
        "snapshots %d/%d" % (c01[:4], c01[48], c01[49], w01[0], w01[48], w01[49],
                             c10 == exp, w.arms, w.expired, nz, total),
        _line(ok, "G5", "lease lifecycle on the world: 2 directed leases (0<->1) armed "
              "cell 50 at turn 0, snapshot cells 49..0 over 50 ticks, expire at turn "
              "49, 0x40 present while cell >0 and cleared with the expiry, only the "
              "lease pair cells nonzero (98/450 snapshots, none after turn 49)"),
    ]


def gate_g6():
    bad = []
    for (word, hmask, founder, rival, contact, want) in LAW_CASES:
        got = P.founding_contact_law(word, hmask, founder, rival, contact)
        if got != want:
            bad.append((hex(word), hmask, founder, rival, contact, got, want))
    d = D.Diplomacy(n=2, human=-1)
    d.act(0, 1, "vendetta")
    war_post = d.A[0][1]
    d2 = D.Diplomacy(n=2, human=-1)
    d2.A[0][1] = d2.A[1][0] = 0x8
    d2.act(0, 1, "vendetta")
    war_post8 = d2.A[0][1]
    d3 = D.Diplomacy(n=2, human=-1)
    d3.A[0][1] = d3.A[1][0] = 0x2
    d3.act(0, 1, "treaty")
    tr_post = d3.A[0][1]
    hg = {k: list(v) for k, v in P.human_global_check().items()}
    apply_ok = (war_post == 0x80000118 and war_post8 == 0x80000118
                and P.founding_contact_law(0x2, 0b001, 0, 1) == "query:no-vendetta"
                and tr_post == 0x2 and hg == HUMAN_PIN)
    ok = (not bad and apply_ok and len(LAW_CASES) == 12)
    return ok, [
        "    founding-contact law cases %d bad %s; applied vendetta post 0x%x / 0x%x; "
        "treaty word held at 0x%x; human-global %s" % (len(LAW_CASES), bad[:4],
                                                       war_post, war_post8, tr_post,
                                                       hg),
        _line(ok, "G6", "FUN_004cca50 founding-contact law: 12/12 truth-table cases "
              "(NONE/contact + human -> vendetta -> post 0x80000118; treaty -> "
              "FUN_005076d0 query, word unchanged; pact / at-war / no-human / "
              "no-rival / self / no-contact -> skipped); 2-faction human-global "
              "writer check war_flag/cc/refresh/war-visible == %s" % HUMAN_PIN),
    ]


def gate_g7(w):
    w2 = P.PacWorld().run()
    b1 = P.sha16(w.turn_log)
    b2 = P.sha16(w2.turn_log)
    det = (b1[0] == b2[0] and b1[1] == b2[1]
           and w.turn_log == w2.turn_log and w.events == w2.events
           and w.expired == w2.expired and w.trace == w2.trace)
    dr, res = AD.run()
    dig, _blob, base = AD.run_digest(dr, res)
    reg_ok = (dig == PINS["b57_run"] == AD.ANCHOR and base == PINS["b44_base"]
              and B109.TABLE_DIGEST == TABLE_PIN and SCHEMA == "smac-pacts/1")
    ok = det and reg_ok
    return ok, [
        "    fresh-world determinism equal=%s digest %s == %s; B57 live run %s "
        "(pin %s) base %s (pin %s) table %s; schema %s"
        % (det, b1[0], b2[0], dig, PINS["b57_run"], base, PINS["b44_base"],
           B109.TABLE_DIGEST, SCHEMA),
        _line(ok, "G7", "determinism x2: a second fresh PacWorld build equals the "
              "first on events, stream, expired, trace and digest %s; B57 live "
              "re-measure %s and B44 base %s unchanged; schema %s"
              % (b1[0], PINS["b57_run"], PINS["b44_base"], SCHEMA)),
    ]


HEAD = ["B121  pact execution - B109 30-row table + B57 AI choice over a synthetic "
        "3-faction world, per-turn effects on faction state"]
DECLARED = ("DECLARED UNMODELED: live AI attitude/choice beyond B57's declared policy "
            "fixture; slot dword content at 0x94d5dc (seeded 1 to observe the war-zero "
            "branch); no bases/units/pop/energy in the synthetic world; B39/B40 word-B "
            "beyond recorded vectors; FUN_005076d0 query branch named not executed; "
            "M382 accord-reader action nouns; no box, /proc, gdb, game-binary load")


def measure():
    w = P.PacWorld().run()
    gates = [("G0", gate_g0), ("G1", gate_g1), ("G2", lambda: gate_g2(w)),
             ("G3", lambda: gate_g3(w)), ("G4", lambda: gate_g4(w)),
             ("G5", lambda: gate_g5(w)), ("G6", gate_g6),
             ("G7", lambda: gate_g7(w))]
    gout, rows = [], []
    for name, fn in gates:
        if name in ("G2", "G4", "G5", "G7"):
            ok, r = fn()
        else:
            ok, r = fn()
        gout.append((name, ok))
        rows.extend(r)
    return gout, rows


def _digest(rows):
    return hashlib.sha256("\n".join(rows).encode("utf-8")).hexdigest()[:16]


def main(argv=None):
    g1, rows1 = measure()
    d1 = _digest(rows1)
    g2, rows2 = measure()
    d2 = _digest(rows2)
    same = (g1 == g2 and rows1 == rows2 and d1 == d2)
    gmap = dict(g1)
    n_ok = sum(1 for g in GATES if gmap.get(g))
    n_all = len(GATES)
    pass_ok = same and n_ok == n_all
    out = list(HEAD) + rows1 + [
        "    schema %s" % SCHEMA,
        "DIGEST %s" % d1,
        "SECOND PASS DIGEST %s" % d2,
        ("PASS B121: %d/%d gates  digest %s" if pass_ok else
         "FAIL B121: %d/%d gates  digest %s") % (n_ok if same else 0, n_all, d1),
        DECLARED,
    ]
    if not os.environ.get("B121_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(OUT, "w") as fh:
            fh.write("\n".join(out) + "\n")
    print("\n".join(out))
    return 0 if pass_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

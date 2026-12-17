"""B104 combat batch 6 - air-drop direction encoding and combat message layer.

Gates read ghidra_out/shard_*.c bytes, data/alpha-free script_parsed.json
captions, and live evidence windows; no box, no /proc, no gdb, no binary load.

  python3 -u -m sim.combat6   -> PASS B104: <n>/<n> gates  digest <hex16>
"""
import hashlib
import os
import re

from sim import combat as C
from sim import combat2 as B2
from sim import combat3 as C3
from sim import combat4 as C4
from sim import combat5 as C5
from sim import combat6core as X
from sim import combatrecord as R

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence")
OUT = os.path.join(EVID, "b104_combat6.txt")

REGRESS = {"b52": "2269ba678d88a622", "b69": "5867277359c94474",
           "b76": "e7b2e22816a2750a", "b85": "6bf7ba511743b5ee",
           "b92": "ca850e1e579de04b", "b98": "2f7904f935ffe721"}

SPANS = [(12, 0x4cf4c0, (1879, 2200)), (12, 0x502cd0, (31732, 34019)),
         (12, 0x5024a0, (31442, 31493)), (12, 0x4feb90, (29751, 29769)),
         (13, 0x550350, (36332, 36855)), (9, 0x483470, (4643, 4763)),
         (9, 0x48ee00, (10849, 10905)), (9, 0x48eef0, (10908, 10915)),
         (1, 0x407600, (258, 266)), (1, 0x4265f0, (16382, 16389)),
         (1, 0x4075d0, (248, 255)), (18, 0x5f0583, (7122, 7450)),
         (21, 0x626581, (340, 355)), (21, 0x6265a2, (358, 391)),
         (21, 0x626634, (394, 426)), (14, 0x570ac0, (15869, 15924))]

ANCHORS = {
    12: ["FUN_00550350(param_1,iVar8,iVar16 + param_3,uVar9 ^ 4,0);",
         "FUN_00483470(s_DROPRANGE_0068bc48,0xffffec78,0,s_airdp_sm_pcx_0068bc38);",
         "FUN_00483470(s_DROPSEA_0068bc64,0xffffec78,0,s_airdp_sm_pcx_0068bc54);",
         "FUN_00483470(s_DROPUNIT_0068bc7c,0xffffec78,0,s_airdp_sm_pcx_0068bc6c);",
         "FUN_00483470(s_NONCOMDROP_0068bc98,0xffffec78,0,s_airdp_sm_pcx_0068bc88);",
         "FUN_00483470(s_NONCOMDROP_0068bcb4,0xffffec78,0,s_airdp_sm_pcx_0068bca4);",
         "FUN_00483470(s_AIRDEFENSES_0068bccc,0xffffec78,0,s_air_sm_pcx_0068bcc0);",
         "FUN_0048ee00(PTR_s_SCRIPT_00693b68,pcVar13,0,s_airdp_sm_pcx_0068bce8,0);",
         "pcVar13 = s_MADEORBITAL_0068bcf8;",
         "pcVar13 = s_MADEAIRDROP_0068bd04;",
         "if (iVar8 <= DAT_0092a280)",
         "FUN_00483470(s_COMBATSURVIVE_0068d570,5000,0,0);",
         "FUN_00483470(s_COMBATWIN_0068d5ac,5000,0,0);",
         "FUN_00483470(s_COMBATLOSS_0068d5a0,5000,0,0);",
         "FUN_00483470(s_COMBATRETREATED_0068d590,5000,0,0);",
         "FUN_00483470(s_MORALE_0068d478,0xffffec78,0,s_batwon_sm_pcx_0068d468);",
         "FUN_00483470(s_MORALE2_0068d490,0xffffec78,0,s_batwon_sm_pcx_0068d480);",
         "FUN_00483470(s_SURPRISE_0068d4c0,0xffffec78,0,0);",
         "FUN_00483470(s_AIRSCRAMBLE_0068d498,5000,0,0);",
         "FUN_00483470(s_HUSKS_0068d5b8,5000,0,0);",
         "FUN_00626581(0,DAT_0092a280);",
         "FUN_00626634(0,&DAT_0095da23 + iVar8 * 0x130,0xffffffff,0xffffffff);",
         "FUN_00626634(1,&DAT_00927874 + uVar14 * 0x59c,0xffffffff,0xffffffff);",
         "DAT_0099aa1c = (&DAT_0092788c)[uVar14 * 0x167];",
         "DAT_0099aa20 = (&DAT_00927890)[uVar14 * 0x167];",
         "FUN_00626634(0,&DAT_0098ad88 + iVar18,0xffffffff,0xffffffff);",
         "FUN_00570ac0(&DAT_00997120,local_1c);",
         "FUN_00626634(5,&DAT_0095da23 + iVar5 * 0x130,0xffffffff,0xffffffff);",
         "FUN_00626634(0,&DAT_009275dc + iVar6,0xffffffff,0xffffffff);",
         "FUN_00626634(1,&DAT_009275c4 + iVar6,0xffffffff,0xffffffff);",
         "FUN_00626634(2,&DAT_00927874 + iVar6,0xffffffff,0xffffffff);",
         "FUN_00626634(0,&DAT_00927894 + param_1 * 0x59c,0xffffffff,0xffffffff);",
         "FUN_00626634(1,&DAT_0095da23 + iVar2 * 0x130,0xffffffff,0xffffffff);",
         "FUN_00626581(0,local_50);",
         "FUN_006265a2(0,(&DAT_00932d84)[iVar1 * 2]);",
         "FUN_006265a2(0,(&DAT_00932d80)[iVar1 * 2]);",
         "FUN_00626634(1,&DAT_0098ad88 + (short)(&DAT_00933282)[param_1 * 0x1a] * 0x34,0xffffffff,",
         "FUN_00550350(param_1,uVar11,iVar5,param_2,1);",
         "(&DAT_008f7944)[param_1] = iVar2 + 1;"],
    13: ["param_4 = param_4 & 0x80000007;",
         "iVar4 = (&DAT_006784a0)[param_4] + param_2;",
         "(&DAT_009332a1)[param_1 * 0x34] = (undefined1)param_4;"],
    9: ["FUN_004075d0();", "iVar1 = FUN_004265f0();", "FUN_0048eef0();",
        "DAT_0099aa3c = FUN_0048ef20();"],
    1: ["FUN_005f0583(param_1,param_2,param_3,param_4,param_5,0);",
        "FUN_0048ee00(PTR_s_SCRIPT_00693b68,param_1,0,param_2,param_3);"],
}

# posting call sites -> parsed into (sink, duration, pcx)
CALLS = [
    ("COMBATSURVIVE", "FUN_00483470(s_COMBATSURVIVE_0068d570,5000,0,0);"),
    ("COMBATWIN", "FUN_00483470(s_COMBATWIN_0068d5ac,5000,0,0);"),
    ("COMBATLOSS", "FUN_00483470(s_COMBATLOSS_0068d5a0,5000,0,0);"),
    ("COMBATRETREATED", "FUN_00483470(s_COMBATRETREATED_0068d590,5000,0,0);"),
    ("DROPRANGE", "FUN_00483470(s_DROPRANGE_0068bc48,0xffffec78,0,s_airdp_sm_pcx_0068bc38);"),
    ("DROPSEA", "FUN_00483470(s_DROPSEA_0068bc64,0xffffec78,0,s_airdp_sm_pcx_0068bc54);"),
    ("DROPUNIT", "FUN_00483470(s_DROPUNIT_0068bc7c,0xffffec78,0,s_airdp_sm_pcx_0068bc6c);"),
    ("NONCOMDROP", "FUN_00483470(s_NONCOMDROP_0068bc98,0xffffec78,0,s_airdp_sm_pcx_0068bc88);"),
    ("NONCOMDROP", "FUN_00483470(s_NONCOMDROP_0068bcb4,0xffffec78,0,s_airdp_sm_pcx_0068bca4);"),
    ("AIRDEFENSES", "FUN_00483470(s_AIRDEFENSES_0068bccc,0xffffec78,0,s_air_sm_pcx_0068bcc0);"),
    ("MADEAIRDROP", "FUN_0048ee00(PTR_s_SCRIPT_00693b68,pcVar13,0,s_airdp_sm_pcx_0068bce8,0);"),
    ("MADEORBITAL", "FUN_0048ee00(PTR_s_SCRIPT_00693b68,pcVar13,0,s_airdp_sm_pcx_0068bce8,0);"),
    ("MORALE", "FUN_00483470(s_MORALE_0068d478,0xffffec78,0,s_batwon_sm_pcx_0068d468);"),
    ("MORALE2", "FUN_00483470(s_MORALE2_0068d490,0xffffec78,0,s_batwon_sm_pcx_0068d480);"),
    ("SURPRISE", "FUN_00483470(s_SURPRISE_0068d4c0,0xffffec78,0,0);"),
    ("AIRSCRAMBLE", "FUN_00483470(s_AIRSCRAMBLE_0068d498,5000,0,0);"),
    ("HUSKS", "FUN_00483470(s_HUSKS_0068d5b8,5000,0,0);"),
]

SIX = ["UNITTYPE0", "STATS1", "FACTIONADJ2", "UNITTYPE3", "STATS4",
       "BASENAME5"]
CAP_EXPECT = {
    "COMBATSURVIVE": [set(SIX), set(SIX)], "COMBATWIN": [set(SIX)],
    "COMBATLOSS": [set(SIX)], "COMBATRETREATED": [],
    "DROPRANGE": [{"NUM0"}], "DROPSEA": [set()], "DROPUNIT": [set()],
    "NONCOMDROP": [set()], "AIRDEFENSES": [{"BASENAME0"}],
    "MADEAIRDROP": [{"FACTION1", "BASENAME0"}],
    "MADEORBITAL": [{"FACTION1", "BASENAME0"}],
    "MORALE": [{"MORALE0", "TYPENAME1"}],
    "MORALE2": [{"LIFECYCLE0", "TYPENAME1"}],
    "SURPRISE": [{"TITLE0", "NAME1", "FACTION2"}],
    "AIRSCRAMBLE": [{"FACTIONADJ0", "BASENAME1"}], "HUSKS": [{"NUM0"}],
}


def _shard(n):
    with open(os.path.join(ROOT, "ghidra_out", "shard_%03d.c" % n),
              encoding="utf-8", errors="replace") as fh:
        return fh.read()


def _lines(src, a, b):
    return "\n".join(src.splitlines()[a - 1:b])


class World6(C5.World5):
    """B98 world + the two supplied flags the message layer reads."""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.flag_920434 = 0    # DAT_00920434 (solo live value 0)
        # world own_player IS DAT_0091b5b4 (combat5.World5 line 38); no
        # separate human slot is modelled.


def _w6(rng_drop=20, thr=3, own=1, **kw):
    w = World6(**kw)
    w.drop_range = {1: rng_drop, 2: rng_drop, own: rng_drop}
    w.threshold = thr
    w.own_player = own
    w.map_w = 16
    w.map_h = 16
    return w


def _u6(owner=1, weapon=1, reactor=1, damage=0, tid=0x40, chassis=0,
        cls=0, abilities=()):
    return C5._u(owner=owner, weapon=weapon, reactor=reactor, damage=damage,
                 tid=tid, chassis=chassis, cls=cls, abilities=abilities)


def _line(ok, g, text):
    return "%s   %s %s" % ("ok" if ok else "BAD", g, text)


def _digest(rows):
    h = hashlib.sha256()
    for r in rows:
        h.update(r.encode("utf-8"))
        h.update(b"\n")
    return h.hexdigest()[:16]


def _pcx_name(tok):
    if tok in ("0", None, ""):
        return None
    m = re.match(r"s_(.+)_pcx_[0-9a-f]+$", tok)
    return (m.group(1) + ".pcx") if m else tok


def _dur(v):
    return -5000 if v == "0xffffec78" else int(v)


def gate_g0():
    src = {n: _shard(n) for n in (1, 9, 12, 13, 18, 21, 14)}
    spans_ok = all(C4._fn_span(src[n], a) == want for n, a, want in SPANS)
    anchors_ok = all(all(t in src[n] for t in ts) for n, ts in ANCHORS.items())
    miss = [(n, t) for n, ts in ANCHORS.items() for t in ts if t not in src[n]]
    ev = os.path.join(ROOT, "evidence")
    m40 = open(os.path.join(ev, "m40a_gdb.log"), errors="replace").read()
    m77 = open(os.path.join(ev, "m77gate1.gdblog"), errors="replace").read()
    m79 = open(os.path.join(ev, "m79net5.gdblog"), errors="replace").read()
    live_ok = ("ADVISOR #1 id=HASROAD" in m40 and "PANE #1 id=HASROAD" in m40
               and "g20434=0" in m77 and "POKE pre=0" in m79
               and "POKEPOST post=1" in m79)
    ok = spans_ok and anchors_ok and live_ok
    return ok, [
        "    spans %d/%d anchors %d/%d miss %s live %s" % (
            sum(C4._fn_span(src[n], a) == want for n, a, want in SPANS),
            len(SPANS), sum(t in src[n] for n, ts in ANCHORS.items()
                            for t in ts), sum(len(ts) for ts in ANCHORS.values()),
            miss[:2], live_ok),
        _line(ok, "G0", "pins: 16 function spans + 48 source anchors for the "
              "direction law (uVar9 ^ 4; param_4 & 0x80000007; DIR[param_4]"
              "+param_2; both 0x9332a1 facing stores) and all 17 posting call "
              "sites (token/duration/icon) + sink chains 483470->4265f0, "
              "48ee00->48eef0->407600->5f0583, 429b10->48ee00; live m40a "
              "ADVISOR/PANE id=HASROAD, m77 g20434=0 solo, m79 POKE pre=0 "
              "post=1"),
    ]


def gate_g1():
    r = []
    r.append(all((i ^ 4) == ((i + 4) & 7) for i in range(8)))
    r.append(all(X.RING_DX[i ^ 4] == -X.RING_DX[i]
                 and X.RING_DY[i ^ 4] == -X.RING_DY[i] for i in range(8)))
    r.append(all(X.airdrop_dir(i) == (i ^ 4) for i in range(8)))
    r.append(all(X.airdrop_dir(i) == X.airdrop_dir(i + 8) for i in range(8)))
    r.append(all(X.anim_path(i, 5, 7)[0] == (5 + X.RING_DX[i], 7 + X.RING_DY[i])
                 for i in range(8)))
    r.append(all(X.anim_path(i, 5, 7)[2] == (5, 7) for i in range(8)))
    # a dir without the ^4 would put the animation end one extra step out
    r.append(all((5 + 2 * X.RING_DX[i], 7 + 2 * X.RING_DY[i]) != (5, 7)
                 for i in range(8)))
    # human dropper: anim = local_8 & local_14; ring index 0 -> dir 4
    wh = _w6(tiles={})
    uh = _u6(owner=1, weapon=14)
    rh = X.airdrop6(uh, 8, 8, wh, rng=[0] * 8)
    r.append(rh["ring_index"] == 0 and rh["dir"] == 4
             and rh["anim_from"] == (9, 7) and rh["anim_to"] == (8, 8)
             and rh["anim"] is True and rh["facing"] is None)
    wh.flag_920434 = 1
    uh2 = _u6(owner=1, weapon=14)
    rh2 = X.airdrop6(uh2, 8, 8, wh, rng=[0] * 8)
    r.append(rh2["facing"] == 4)
    # rng sequence picks ring index 6 -> dir 2: arrival (7,7), end (8,8)
    r6 = X.airdrop6(_u6(owner=1, weapon=14), 8, 8, _w6(tiles={}),
                    rng=[9, 9, 9, 9, 9, 9, 0, 0])
    r.append(r6["ring_index"] == 6 and r6["dir"] == 2
             and r6["anim_from"] == (7, 7) and r6["anim_to"] == (8, 8))
    # AI dropper with own base on target: local_8=1, local_14=0 -> no anim
    wa = _w6(own=0, tiles={(8, 8): C5._tile(0x80, flags=1, b2=0)})
    ra = X.airdrop6(_u6(owner=1, weapon=1), 8, 8, wa, rng=[0] * 8)
    r.append(ra["ring_index"] == 0 and ra["dir"] == 4
             and ra["local_8"] == 1 and ra["local_14"] == 0
             and ra["anim"] is False and ra["facing"] is None)
    # AI dropper, no own tile: local_8=0 -> no anim, ring still chosen
    wn = _w6(own=0, tiles={})
    rn = X.airdrop6(_u6(owner=1, weapon=1), 8, 8, wn, rng=[0] * 8)
    r.append(rn["ring_index"] == 0 and rn["local_8"] == 0
             and rn["anim"] is False)
    ok = all(r)
    return ok, [
        "    law %s human idx0 dir %s from %s to %s facing %s/%s seq6 dir %s "
        "AI tile anim %s/%s none anim %s" % (
            "".join("1" if x else "0" for x in r[:7]), rh["dir"],
            rh["anim_from"], rh["anim_to"], rh["facing"], rh2["facing"],
            r6["dir"], ra["anim"], ra["facing"], rn["anim"]),
        _line(ok, "G1", "direction encoding: i^4 == (i+4)&7 and DIR[i^4] == "
              "-DIR[i] (ring opposites); airdrop_dir(i) = i^4 (mask &7); "
              "anim_path arrival -> target for all 8 ring indices (the "
              "un-XORed dir lands 2*DIR off target); airdrop6 ring 0 -> dir 4 "
              "arrival (9,7) target (8,8), ring 6 -> dir 2; facing byte only "
              "when anim && flag_920434; animation only when local_8 && "
              "local_14"),
    ]


def gate_g2():
    src12 = _shard(12)
    bad = []
    seen = {}
    for tok, line in CALLS:
        if line not in src12:
            bad.append((tok, "absent"))
            continue
        if line.startswith("FUN_00483470("):
            args = line[len("FUN_00483470("):].rstrip(");").split(",")
            sink, dur, pcx = X.SINK_ADVISOR, _dur(args[1]), _pcx_name(args[3])
        else:
            args = line[len("FUN_0048ee00("):].rstrip(");").split(",")
            sink, dur, pcx = X.SINK_SCRIPT, None, _pcx_name(args[3])
        m = X.MSG[tok]
        seen.setdefault(tok, []).append((sink, dur, pcx))
        if (sink, dur, pcx) != (m["sink"], m["dur"], m["pcx"]):
            bad.append((tok, (sink, dur, pcx), (m["sink"], m["dur"], m["pcx"])))
    caps = X.script_captions()
    cap_rows = []
    for tok, exp in CAP_EXPECT.items():
        got = [X.placeholders(c) for c in caps.get(tok, [])]
        cap_rows.append((tok, len(got), len(exp),
                         [set(g) for g in got] == exp))
        if [set(g) for g in got] != exp or len(got) != len(exp):
            bad.append((tok, "captions", got, exp))
    # the model's declared slots must equal the script placeholders (set)
    for tok, m in X.MSG.items():
        exp = CAP_EXPECT[tok]
        if exp and set(m["slots"]) != exp[0]:
            bad.append((tok, "slots", m["slots"], exp[0]))
    # MADEAIRDROP / MADEORBITAL call site uses the pcVar13 selector: the
    # contiguous source block binds default MADEORBITAL, then branch-ordered
    # `if (iVar8 <= DAT_0092a280) -> MADEAIRDROP` (a branch swap would redden).
    sel_block = ("      pcVar13 = s_MADEORBITAL_0068bcf8;\n"
                 "      if (iVar8 <= DAT_0092a280) {\n"
                 "        pcVar13 = s_MADEAIRDROP_0068bd04;\n"
                 "      }\n")
    sel_ok = (sel_block in src12
              and len(CALLS) == 17
              and [t for t, line in CALLS
                   if line.startswith("FUN_0048ee00(")] ==
              ["MADEAIRDROP", "MADEORBITAL"])
    # duplicate COMBATSURVIVE captions; COMBATRETREATED absent in script_parsed
    dup_ok = (len(caps.get("COMBATSURVIVE", [])) == 2
              and len(caps.get("COMBATRETREATED", [])) == 0)
    ok = (not bad and sel_ok and dup_ok and len(X.MSG) == 16
          and len(seen) == 16 and seen.get("NONCOMDROP", []) ==
          [(X.SINK_ADVISOR, -5000, "airdp_sm.pcx")] * 2)
    return ok, [
        "    tokens %d calls %d caps ok %d/%d bad %s selector %s dup %s" % (
            len(X.MSG), len(CALLS),
            sum(1 for x in cap_rows if x[1] == x[2] and x[3]),
            len(cap_rows), bad[:3], sel_ok, dup_ok),
        _line(ok, "G2", "message table: 16 tokens, 17 call sites parsed from "
              "the bytes into (sink, duration_ms, pcx) == MSG (4 COMBAT*=5000 "
              "no icon; 5 air-drop refusals=-5000 + air_dp_sm/air_sm; "
              "MADEAIRDROP/MADEORBITAL=script pane airdp_sm; MORALE/MORALE2="
              "-5000 batwon_sm; SURPRISE=-5000; AIRSCRAMBLE/HUSKS=5000); "
              "script_parsed.json captions: 15/16 tokens with the exact "
              "$placeholder sets (COMBAT* six-slot; MADEAIRDROP FACTION1+"
              "BASENAME0; DROPRANGE/HUSKS NUM0; MORALE MORALE0/TYPENAME1; "
              "MORALE2 LIFECYCLE0/TYPENAME1; SURPRISE TITLE0/NAME1/FACTION2; "
              "AIRSCRAMBLE FACTIONADJ0/BASENAME1); COMBATSURVIVE duplicated "
              "(2 captions), COMBATRETREATED has no caption in script_parsed"),
    ]


SIX_ARGS = ["FUN_00626634(0,&DAT_0098ad88", "FUN_00626634(1,&DAT_00997120",
            "FUN_00626634(2,&DAT_00927894 +", "FUN_00626634(3,&DAT_0098ad88",
            "FUN_00626634(4,&DAT_00997120", "FUN_00626634(5,&DAT_0095da23 +",
            "FUN_00570ac0(&DAT_00997120,",
            "FUN_004e37f0(param_3,param_4,0xffffffff,0xffffffff,0xffffffff,"
            "DAT_0091b5b4)"]
BLOCKS = [(33272, 33287, "COMBATSURVIVE"), (33441, 33458, "COMBATWIN"),
          (33495, 33513, "COMBATLOSS"), (33781, 33798, "COMBATRETREATED")]


def gate_g3():
    src12 = _shard(12)
    bok = []
    for a, b, tok in BLOCKS:
        blk = _lines(src12, a, b)
        order = [int(m) for m in re.findall(r"FUN_00626634\((\d),", blk)]
        bok.append(tok in blk and tok not in ("", None)
                   and order == [0, 1, 2, 3, 4, 5]
                   and all(p in blk for p in SIX_ARGS)
                   and blk.count("FUN_00570ac0(&DAT_00997120,") == 2)
    m = X.combat_result_post
    r = {}
    r["surv"] = m(both_alive=True, defender_owner=3, human=3, flag_920434=1)
    r["retr"] = m(retreated=True, defender_owner=3, human=3, flag_920434=1)
    r["win"] = m(attacker_wins=False, defender_owner=3, human=3, flag_920434=1)
    r["loss"] = m(attacker_wins=True, defender_owner=3, human=3,
                  flag_920434=1)
    n1 = m(attacker_wins=False, defender_owner=3, human=3, flag_920434=0)
    n2 = m(attacker_wins=False, defender_owner=2, human=3, flag_920434=1)
    n3 = m(attacker_wins=False, defender_owner=3, human=3, flag_920434=1,
           both_alive=True, retreated=True)
    # cross-check the B85 model's own gating/token map agrees
    xs = [C3.messages(both_alive=True, defender_owner=3, human=3)[0],
          C3.messages(retreated=True, defender_owner=3, human=3)[0],
          C3.messages(attacker_wins=False, defender_owner=3, human=3)[0],
          C3.messages(attacker_wins=True, defender_owner=3, human=3)[0],
          C3.messages(attacker_wins=False, defender_owner=3, human=3,
                      human_present=False)[0]]
    tok_ok = ([r["surv"]["token"], r["retr"]["token"], r["win"]["token"],
               r["loss"]["token"]] == ["COMBATSURVIVE", "COMBATRETREATED",
                                       "COMBATWIN", "COMBATLOSS"]
              and xs == [r["surv"]["token"], r["retr"]["token"],
                         r["win"]["token"], r["loss"]["token"], None])
    rec_ok = all(x["sink"] == X.SINK_ADVISOR and x["dur_ms"] == 5000
                 and x["pcx"] is None and set(x["slots"]) == set(SIX)
                 for x in r.values())
    gate_ok = (n1 is None and n2 is None and r["surv"] is not None
               and n3["token"] == "COMBATSURVIVE")
    ok = all(bok) and tok_ok and rec_ok and gate_ok
    return ok, [
        "    blocks %s outcomes %s gate none=%s/%s rec %s" % (
            "".join("1" if x else "0" for x in bok),
            "/".join(r[k]["token"] for k in ("surv", "retr", "win", "loss")),
            n1 is None, n2 is None, rec_ok),
        _line(ok, "G3", "combat-result posts: the 4 FUN_00502cd0 blocks "
              "(33272/33441/33495/33781) each bind FUN_00626634 args 0..5 in "
              "order (0/3 design names at 0x98ad88, 1/4 STATS via FUN_00570ac0, "
              "2 faction name 0x927894, 5 base name 0x95da23 gated on "
              "FUN_004e37f0>=0) then post COMBATSURVIVE/COMBATLOSS/COMBATWIN/"
              "COMBATRETREATED via FUN_00483470(token,5000,0,0) to the advisor "
              "pane; gated flag_920434!=0 && defender==human (B85 model agrees); "
              "six-slot $ placeholders == model slots"),
    ]


def _refusals():
    """Six refusal vectors -> (name, airdrop6 result, expected token, pcx)."""
    out = []
    # (1) DROPRANGE: target 6 Chebyshev (dx+dy>>1 = 6) > drop range 3
    w = _w6(rng_drop=3, thr=3, own=1)
    out.append(("DROPRANGE", X.airdrop6(_u6(owner=1, weapon=14), 14, 14, w,
                                        rng=[0] * 8), "DROPRANGE",
                "airdp_sm.pcx"))
    # (2) DROPSEA
    w = _w6(own=1, tiles={(9, 9): C5._tile(0x40)})
    out.append(("DROPSEA", X.airdrop6(_u6(owner=1, weapon=14), 9, 9, w,
                                      rng=[0] * 8), "DROPSEA", "airdp_sm.pcx"))
    # (3) DROPUNIT: enemy unit on the target tile (flags&2, owner 2)
    w = _w6(own=1, tiles={(9, 9): C5._tile(0x80, flags=2, b2=2)})
    out.append(("DROPUNIT", X.airdrop6(_u6(owner=1, weapon=14), 9, 9, w,
                                       rng=[0] * 8), "DROPUNIT", "airdp_sm.pcx"))
    # (4) NONCOMDROP site 1: non-combat weapon + noncombat_block predicate
    w = _w6(own=1)
    w.noncombat_block = lambda x, y: True
    out.append(("N1", X.airdrop6(_u6(owner=1, weapon=14), 9, 9, w,
                                 rng=[0] * 8), "NONCOMDROP", "airdp_sm.pcx"))
    # (5) NONCOMDROP site 2: enemy base tile + non-combat weapon
    w = _w6(own=1, tiles={(9, 9): C5._tile(0x80, flags=1, b2=2)})
    out.append(("N2", X.airdrop6(_u6(owner=1, weapon=14), 9, 9, w,
                                 rng=[0] * 8), "NONCOMDROP", "airdp_sm.pcx"))
    # (6) AIRDEFENSES
    w = _w6(own=1)
    w.air_def = lambda owner, x, y: True
    out.append(("AIR", X.airdrop6(_u6(owner=1, weapon=14), 9, 9, w,
                                  rng=[0] * 8), "AIRDEFENSES", "air_sm.pcx"))
    return out


def gate_g4():
    rows = _refusals()
    good = []
    for name, res, tok, pcx in rows:
        p = res["posts"]
        good.append(len(p) == 1 and p[0]["token"] == tok
                    and p[0]["posted"] is True
                    and p[0]["sink"] == X.SINK_ADVISOR
                    and p[0]["dur_ms"] == -5000 and p[0]["pcx"] == pcx
                    and res["msg"] == tok)
    # DROPRANGE sets NUM0 = DAT_0092a280 (the drop range threshold)
    num0 = rows[0][1]["posts"][0]["vals"].get("NUM0") == 3
    # marks bit 0 clear (marks=2): refusal not posted (DROPSEA vector)
    w = _w6(own=1, tiles={(9, 9): C5._tile(0x40)})
    um = X.airdrop6(_u6(owner=1, weapon=14), 9, 9, w, rng=[0] * 8, marks=2)
    mks = (um["msg"] == "DROPSEA" and len(um["posts"]) == 1
           and um["posts"][0]["posted"] is False)
    # AI dropper refusal: not posted (owner != human)
    w = _w6(own=1, tiles={(9, 9): C5._tile(0x40)})
    ua = X.airdrop6(_u6(owner=2, weapon=14), 9, 9, w, rng=[0] * 8, marks=3)
    aip = (ua["msg"] == "DROPSEA" and ua["posts"][0]["posted"] is False)
    # AI success with local_8=1: script-pane post, MADEAIRDROP (3 <= 3)
    w = _w6(own=0, rng_drop=3, thr=3, tiles={(9, 9): C5._tile(0x80, flags=1,
                                                             b2=0)})
    rs = X.airdrop6(_u6(owner=1, weapon=1), 9, 9, w, rng=[0] * 8)
    sp = (rs["msg"] == "MADEAIRDROP" and len(rs["posts"]) == 1
          and rs["posts"][0]["posted"] is True
          and rs["posts"][0]["sink"] == X.SINK_SCRIPT
          and rs["posts"][0]["dur_ms"] is None
          and rs["posts"][0]["pcx"] == "airdp_sm.pcx"
          and set(rs["posts"][0]["slots"]) == {"FACTION1", "BASENAME0"})
    # threshold selector: drop range 4 > threshold 3 -> MADEORBITAL
    w = _w6(own=0, rng_drop=4, thr=3, tiles={(9, 9): C5._tile(0x80, flags=1,
                                                             b2=0)})
    ro = X.airdrop6(_u6(owner=1, weapon=1), 9, 9, w, rng=[0] * 8)
    sel = (ro["msg"] == "MADEORBITAL" and ro["posts"][0]["posted"] is True
           and ro["posts"][0]["token"] == "MADEORBITAL")
    # AI with local_8=0: no post
    w = _w6(own=0, tiles={})
    rn = X.airdrop6(_u6(owner=1, weapon=1), 8, 8, w, rng=[0] * 8)
    n0 = (rn["msg"] is None and rn["posts"] == [])
    # human dropper success: no script-pane post (owner == human)
    w = _w6(own=1, tiles={})
    rh = X.airdrop6(_u6(owner=1, weapon=1), 8, 8, w, rng=[0] * 8)
    hn = (rh["msg"] is None and rh["posts"] == [])
    # B98 airdrop5 lacks the enemy-base non-combat arm: same vector drops in
    # combat5 but is refused NONCOMDROP by the B104 true-body wrapper
    w98 = _w6(own=0, tiles={(9, 9): C5._tile(0x80, flags=1, b2=0)})
    w104 = _w6(own=0, tiles={(9, 9): C5._tile(0x80, flags=1, b2=0)})
    b98 = C5.airdrop5(_u6(owner=1, weapon=14), 9, 9, w98, rng=[0] * 8)
    b104 = X.airdrop6(_u6(owner=1, weapon=14), 9, 9, w104, rng=[0] * 8)
    corr = (b98["ok"] and b98["msg"] in ("MADEAIRDROP", "MADEORBITAL")
            and b104["msg"] == "NONCOMDROP" and not b104["ok"])
    src12 = _shard(12)
    srcok = ("FUN_00626581(0,DAT_0092a280);" in src12
             and "iVar8 = FUN_004fd8b0(uVar14);" in src12
             and "((DAT_0091f6dc & 1) != 0) && (uVar14 == DAT_0091b5b4)"
             in src12)
    ok = (all(good) and num0 and mks and aip and sp and sel and n0 and hn
          and corr and srcok)
    return ok, [
        "    refusals %s num0 %s marks1 %s ai %s succ %s/%s sel %s none %s "
        "human %s corr %s src %s" % (
            "".join("1" if x else "0" for x in good), num0, mks, aip, sp, sel,
            ro["msg"], n0, hn, corr, srcok),
        _line(ok, "G4", "air-drop posts: 6 refusal vectors (DROPRANGE, DROPSEA, "
              "DROPUNIT, NONCOMDROP site 1 non-combat predicate, NONCOMDROP "
              "site 2 enemy-base tile, AIRDEFENSES) post to the advisor pane "
              "-5000 ms with icon (airdp_sm except air_sm for AIRDEFENSES) iff "
              "marks&1 && owner==human; DROPRANGE binds NUM0=threshold "
              "(0x92a280); marks bit0 clear or AI dropper -> not posted; AI "
              "success local_8=1 posts MADEAIRDROP (3<=3) / MADEORBITAL (4>3) "
              "on the script pane with FACTION1/BASENAME0 slots; local_8=0 AI "
              "and human droppers post nothing to the script pane; B98 "
              "airdrop5 lacks the enemy-base non-combat refusal arm so the "
              "same vector drops there and is refused NONCOMDROP in B104"),
    ]


def gate_g5():
    p = X.promotion_post
    m1 = p(owner=3, human=3, human_bit=1 << 3, eff_before=2, eff_after=3)
    m2 = p(owner=3, human=3, human_bit=1 << 3, eff_before=2, eff_after=3,
           tid=0x3f, psi_weapon=True)
    m3 = p(owner=3, human=3, human_bit=1 << 3, eff_before=2, eff_after=3,
           tid=0x3f, psi_weapon=False)
    m4 = p(owner=3, human=3, human_bit=1 << 3, eff_before=2, eff_after=3,
           tid=0x40, psi_weapon=True)
    n1 = p(owner=3, human=3, human_bit=0, eff_before=2, eff_after=3)
    n2 = p(owner=3, human=3, human_bit=1 << 3, eff_before=3, eff_after=3)
    n3 = p(owner=2, human=3, human_bit=1 << 2, eff_before=2, eff_after=3)
    prom = (m1["token"] == "MORALE" and m1["sink"] == X.SINK_ADVISOR
            and m1["dur_ms"] == -5000 and m1["pcx"] == "batwon_sm.pcx"
            and m1["slots"][1] == "design_name@0x98ad88+tid*0x34"
            and "0x932d80" in m1["slots"][0]
            and m2["token"] == "MORALE2" and m2["pcx"] == "batwon_sm.pcx"
            and "0x932d84" in m2["slots"][0]
            and m3["token"] == "MORALE" and m4["token"] == "MORALE"
            and n1 is None and n2 is None and n3 is None)
    s1 = X.surprise_post(3, 3)
    s2 = X.surprise_post(2, 3)
    surp = (s1["token"] == "SURPRISE" and s1["sink"] == X.SINK_ADVISOR
            and s1["dur_ms"] == -5000 and s1["pcx"] is None
            and len(s1["slots"]) == 3 and s2 is None)
    a1 = X.airscramble_post(3, 4, 3)
    a2 = X.airscramble_post(4, 3, 3)
    a3 = X.airscramble_post(4, 5, 3)
    scr = (a1["token"] == "AIRSCRAMBLE" and a1["sink"] == X.SINK_ADVISOR
           and a1["dur_ms"] == 5000 and a1["pcx"] is None
           and len(a1["slots"]) == 2 and a2["token"] == "AIRSCRAMBLE"
           and a3 is None)
    h1 = X.husks_post(1, 50, 3, 3)
    h2 = X.husks_post(0, 50, 3, 3)
    h3 = X.husks_post(1, 0, 3, 3)
    h4 = X.husks_post(1, 50, 2, 3)
    husk = (h1["token"] == "HUSKS" and h1["sink"] == X.SINK_ADVISOR
            and h1["dur_ms"] == 5000 and h1["pcx"] is None
            and h1["vals"].get("NUM0") == 50
            and h2 is None and h3 is None and h4 is None)
    src12 = _shard(12)
    srcok = (_lines(src12, 31478, 31490).count("FUN_006265a2(0,") == 2
             and "FUN_00483470(s_MORALE2_0068d490,0xffffec78,0,"
                  "s_batwon_sm_pcx_0068d480);" in src12
             and "FUN_00483470(s_MORALE_0068d478,0xffffec78,0,"
                  "s_batwon_sm_pcx_0068d468);" in src12)
    ok = prom and surp and scr and husk and srcok
    return ok, [
        "    promo %s/%s/%s/%s none %s/%s/%s surprise %s/%s scram %s/%s "
        "husks %s/%s" % (
            m1["token"], m2["token"], m3["token"], m4["token"],
            n1 is None, n2 is None, n3 is None, s1["token"], s2 is None,
            a1["token"], a3 is None, h1["vals"].get("NUM0"), h2 is None),
        _line(ok, "G5", "promotion + other combat posts: MORALE vs MORALE2 "
              "chosen by native psi (tid<0x40 && weapon byte<0), both "
              "FUN_00483470(-5000, batwon_sm.pcx), gated owner==human && "
              "human bit && effective morale changed, arg0 level-name table "
              "0x932d80/0x932d84 via FUN_006265a2; SURPRISE (-5000, gate "
              "surprised==human, args TITLE0/NAME1/FACTION2 same faction "
              "record); AIRSCRAMBLE (5000, gate att or def human, 2 args); "
              "HUSKS (5000, gate param_2!=0 && local_50!=0 && local_c==human, "
              "NUM0=local_50)"),
    ]


def gate_g6():
    # G7 is its own pinned live re-measure; determinism covers the model rows
    base = [(n, fn) for n, fn in GATES if n not in ("G6", "G7")]
    g1, r1 = _measure_raw(base)
    g2, r2 = _measure_raw(base)
    ok = (g1 == g2 and r1 == r2 and _digest(r1) == _digest(r2))
    return ok, [
        "    determinism: two in-process measurements rows equal=%s digest "
        "%s == %s" % (r1 == r2, _digest(r1), _digest(r2)),
        _line(ok, "G6", "determinism: two in-process runs equal rows and digest"),
    ]


def gate_g7():
    g52, r52 = C.measure()
    g69, r69 = R.measure()
    g76, r76 = B2.measure()
    g85, r85 = C3.measure()
    g92, r92 = C4.measure()
    g98, r98 = C5.measure()
    d52, d69 = C._digest(r52), R._digest(r69)
    d76, d85 = B2._digest(r76), C3._digest(r85)
    d92, d98 = C4._digest(r92), C5._digest(r98)
    ok = (d52 == REGRESS["b52"] and d69 == REGRESS["b69"]
          and d76 == REGRESS["b76"] and d85 == REGRESS["b85"]
          and d92 == REGRESS["b92"] and d98 == REGRESS["b98"]
          and all(o for _, o in g52) and all(o for _, o in g69)
          and all(o for _, o in g76) and all(o for _, o in g85)
          and all(o for _, o in g92) and all(o for _, o in g98))
    return ok, [
        "    regress: B52 %s B69 %s B76 %s B85 %s B92 %s B98 %s (all "
        "%d/%d %d/%d %d/%d %d/%d %d/%d %d/%d)" % (
            d52, d69, d76, d85, d92, d98, sum(o for _, o in g52), len(g52),
            sum(o for _, o in g69), len(g69), sum(o for _, o in g76),
            len(g76), sum(o for _, o in g85), len(g85),
            sum(o for _, o in g92), len(g92), sum(o for _, o in g98),
            len(g98)),
        _line(ok, "G7", "B52/B69/B76/B85/B92/B98 live re-measure unchanged "
              "after the B104 direction + message layer"),
    ]


GATES = [("G0", gate_g0), ("G1", gate_g1), ("G2", gate_g2), ("G3", gate_g3),
         ("G4", gate_g4), ("G5", gate_g5), ("G6", gate_g6), ("G7", gate_g7)]

HEAD = ["B104  combat batch 6 - air-drop direction encoding (local_c ^ 4) + "
        "combat message/dialog layer"]
DECLARED = ("DECLARED UNMODELED: the semantic label of the DAT_00920434 operand "
            "is OPEN (B85 labeled it human-present; FUN_0057ecf0 sets it 1 on "
            "menu entry, the other stores 0; live solo reads 0 at "
            "m77gate1.gdblog:56,67,76; M738 names 0x920434 a netgame/menu "
            "flag) - modeled as the literal flag flag_920434; runtime $ "
            "placeholder formatting and the string tables behind 0x932d80/"
            "0x932d84, 0x9275c4..0x927874/0x927894, 0x95da23+0x130*i, "
            "0x98ad88+0x34*tid; the combat-display modifier message lists "
            "0x8f7944/48/4c/50 and FUN_004feb90/FUN_0061482f string ids (only "
            "the count and the 0x8f7944 increment are anchored); which of the "
            "two duplicate COMBATSURVIVE captions renders and COMBATRETREATED's "
            "missing script caption; the advisor-pane timer/modal guards "
            "(FUN_005d8123, FUN_0061426d, FUN_004836a0); FUN_00550350 drawing "
            "internals and the second (param_5&0x4000) facing branch; "
            "FUN_004737e0/FUN_005ab240/FUN_005a2d60 UI calls; the CRT _rand "
            "stream (B83 owns the law); PRNG seed; no box, /proc, gdb, "
            "game-binary load")


def _measure_raw(gates=None):
    gl = GATES if gates is None else gates
    gates_out, all_rows = [], []
    for name, fn in gl:
        ok, rows = fn()
        gates_out.append((name, ok))
        all_rows.extend(rows)
    return gates_out, all_rows


def measure():
    return _measure_raw()


def main(argv=None):
    g1, rows1 = measure()
    d1 = _digest(rows1)
    g2, rows2 = measure()
    d2 = _digest(rows2)
    same = (g1 == g2 and rows1 == rows2 and d1 == d2)
    n_ok = sum(1 for _, o in g1 if o)
    n_all = len(GATES)
    pass_ok = same and n_ok == n_all
    out = list(HEAD) + rows1 + [
        "DIGEST %s" % d1,
        "SECOND PASS DIGEST %s" % d2,
        ("PASS B104: %d/%d gates  digest %s" if pass_ok else
         "FAIL B104: %d/%d gates  digest %s") % (n_ok if same else 0, n_all, d1),
        DECLARED,
    ]
    if not os.environ.get("B104_NOEVID"):
        os.makedirs(EVID, exist_ok=True)
        with open(OUT, "w") as fh:
            fh.write("\n".join(out) + "\n")
    print("\n".join(out))
    return 0 if pass_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())



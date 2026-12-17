"""B104 combat batch 6 core - air-drop direction encoding and the combat
message/dialog model (which script token is posted, to which sink).

Ports FUN_004cf4c0 (shard_012.c:1879-2202), FUN_00550350 direction arg
(shard_013.c:36405,36412,36447,36808), FUN_00502cd0 message blocks
(33287,33458,33513,33798,31484/31489,32127,31640,33882), script_parsed.json.
No box, no /proc, no gdb, no game-binary load.
"""
import json
import os
import re

from sim import combat4 as C4
from sim import combat5 as C5

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT_JSON = os.path.join(ROOT, "script_parsed.json")

RING_DX = C5.RING_DX
RING_DY = C5.RING_DY
DIR_OPPOSITE = tuple(i ^ 4 for i in range(8))

SINK_ADVISOR = "advisor-pane:483470"
SINK_SCRIPT = "script-pane:48ee00"

# token -> posting site (5 shard facts: function, sink, duration, icon, slots)
MSG = {
    "COMBATSURVIVE": {"fn": "502cd0", "sink": SINK_ADVISOR, "dur": 5000,
                      "pcx": None, "gate": "flag_920434&def==human",
                      "slots": ["UNITTYPE0", "STATS1", "FACTIONADJ2",
                                "UNITTYPE3", "STATS4", "BASENAME5"]},
    "COMBATWIN": {"fn": "502cd0", "sink": SINK_ADVISOR, "dur": 5000,
                  "pcx": None, "gate": "flag_920434&def==human",
                  "slots": ["UNITTYPE0", "STATS1", "FACTIONADJ2",
                            "UNITTYPE3", "STATS4", "BASENAME5"]},
    "COMBATLOSS": {"fn": "502cd0", "sink": SINK_ADVISOR, "dur": 5000,
                   "pcx": None, "gate": "flag_920434&def==human",
                   "slots": ["UNITTYPE0", "STATS1", "FACTIONADJ2",
                             "UNITTYPE3", "STATS4", "BASENAME5"]},
    "COMBATRETREATED": {"fn": "502cd0", "sink": SINK_ADVISOR, "dur": 5000,
                        "pcx": None, "gate": "flag_920434&def==human",
                        "slots": ["UNITTYPE0", "STATS1", "FACTIONADJ2",
                                  "UNITTYPE3", "STATS4", "BASENAME5"]},
    "DROPRANGE": {"fn": "4cf4c0", "sink": SINK_ADVISOR, "dur": -5000,
                  "pcx": "airdp_sm.pcx", "gate": "marks&1&owner==human",
                  "slots": ["NUM0"]},
    "DROPSEA": {"fn": "4cf4c0", "sink": SINK_ADVISOR, "dur": -5000,
                "pcx": "airdp_sm.pcx", "gate": "marks&1&owner==human",
                "slots": []},
    "DROPUNIT": {"fn": "4cf4c0", "sink": SINK_ADVISOR, "dur": -5000,
                 "pcx": "airdp_sm.pcx", "gate": "marks&1&owner==human",
                 "slots": []},
    "NONCOMDROP": {"fn": "4cf4c0", "sink": SINK_ADVISOR, "dur": -5000,
                   "pcx": "airdp_sm.pcx", "gate": "marks&1&owner==human",
                   "slots": [], "sites": 2},
    "AIRDEFENSES": {"fn": "4cf4c0", "sink": SINK_ADVISOR, "dur": -5000,
                    "pcx": "air_sm.pcx", "gate": "marks&1&owner==human",
                    "slots": ["BASENAME0"]},
    "MADEAIRDROP": {"fn": "4cf4c0", "sink": SINK_SCRIPT, "dur": None,
                    "pcx": "airdp_sm.pcx", "gate": "local_8&owner!=human",
                    "slots": ["FACTION1", "BASENAME0"]},
    "MADEORBITAL": {"fn": "4cf4c0", "sink": SINK_SCRIPT, "dur": None,
                    "pcx": "airdp_sm.pcx", "gate": "local_8&owner!=human",
                    "slots": ["FACTION1", "BASENAME0"]},
    "MORALE": {"fn": "5024a0", "sink": SINK_ADVISOR, "dur": -5000,
               "pcx": "batwon_sm.pcx", "gate": "owner==human&human_bit&chg",
               "slots": ["MORALE0", "TYPENAME1"]},
    "MORALE2": {"fn": "5024a0", "sink": SINK_ADVISOR, "dur": -5000,
                "pcx": "batwon_sm.pcx", "gate": "owner==human&human_bit&chg",
                "slots": ["LIFECYCLE0", "TYPENAME1"]},
    "SURPRISE": {"fn": "502cd0", "sink": SINK_ADVISOR, "dur": -5000,
                 "pcx": None, "gate": "local_8==human",
                 "slots": ["TITLE0", "NAME1", "FACTION2"]},
    "AIRSCRAMBLE": {"fn": "502cd0", "sink": SINK_ADVISOR, "dur": 5000,
                    "pcx": None, "gate": "att==human|def==human",
                    "slots": ["FACTIONADJ0", "BASENAME1"]},
    "HUSKS": {"fn": "502cd0", "sink": SINK_ADVISOR, "dur": 5000,
              "pcx": None, "gate": "p2&num0&local_c==human",
              "slots": ["NUM0"]},
}
REFUSALS = ("DROPRANGE", "DROPSEA", "DROPUNIT", "NONCOMDROP", "AIRDEFENSES")


def script_captions():
    """id -> list of caption texts from script_parsed.json."""
    with open(SCRIPT_JSON, encoding="utf-8") as fh:
        data = json.load(fh)
    out = {}
    for e in data:
        texts = []
        for w in e.get("widgets", []):
            if w.get("kind") == "caption":
                texts.append(w.get("text", ""))
        for t in e.get("text_lines", []) or []:
            texts.append(t)
        if texts:
            out.setdefault(e["id"], []).extend(texts)
    return out


def placeholders(text):
    """$NAME0 placeholder ords in caption order (dedup, first-seen order)."""
    seen, out = set(), []
    for m in re.finditer(r"\$([A-Z]+?)(\d)", text):
        p = m.group(1) + m.group(2)
        if p not in seen:
            seen.add(p)
            out.append(p)
    return out


def post_record(token, slots=None, vals=None):
    s = MSG[token]
    return {"token": token, "sink": s["sink"], "dur_ms": s["dur"],
            "pcx": s["pcx"], "slots": list(slots if slots is not None
                                          else s["slots"]),
            "vals": dict(vals or {}), "posted": True}


def airdrop_dir(local_c):
    """FUN_004cf4c0:2137 direction arg = ring index ^ 4."""
    return (local_c & 7) ^ 4


def anim_path(local_c, tx, ty):
    """(arrival tile, dir, animation destination) for ring index local_c."""
    ax, ay = tx + RING_DX[local_c], ty + RING_DY[local_c]
    d = airdrop_dir(local_c)
    return (ax, ay), d, (ax + RING_DX[d], ay + RING_DY[d])


def facing_armed(w):
    """FUN_00550350:36447 stores the facing byte only when DAT_00920434 != 0."""
    return getattr(w, "flag_920434", 0) != 0


def _early_refusal(u, tx, ty, w):
    """FUN_004cf4c0 checks 1921-1945 in order: range, sea, unit, noncombat."""
    dr = w.drop_range.get(u["owner"], 0)
    dx, dy = abs(u["x"] - tx), abs(u["y"] - ty)
    if w.wrap:
        if dx > w.wrap // 2:
            dx = w.wrap - dx
        if dy > w.wrap // 2:
            dy = w.wrap - dy
    if dr < ((dx + dy) >> 1):
        return "DROPRANGE"
    t = w.tile(tx, ty)
    if (t["b0"] & 0xe0) < 0x60:
        return "DROPSEA"
    if (t["flags"] & 2) and (t["b2"] & 0xf) < 8 \
            and (t["b2"] & 0xf) != u["owner"] \
            and not w.allied(u["owner"], t["b2"] & 0xf):
        return "DROPUNIT"
    if C4.wstr(u) == 0 and w.noncombat_block and w.noncombat_block(tx, ty):
        return "NONCOMDROP"
    return None


def airdrop6(u, tx, ty, w, rng=None, marks=3):
    """combat5.airdrop5 + the second NONCOMDROP site + direction + posts."""
    out = {"ok": False, "msg": None, "flags": u["uflags"], "mp": 0,
           "damage": u["damage"], "x": u["x"], "y": u["y"],
           "ring_index": None, "ring_scores": [], "captured": None,
           "drew": 0, "local_8": None, "local_14": None,
           "dir": None, "anim": False, "anim_from": None, "anim_to": None,
           "facing": None, "posts": []}
    t = w.tile(tx, ty)
    ob = t["b2"] & 0xf
    eb = bool((t["flags"] & 1) and ob < 8 and ob != u["owner"]
              and not w.allied(u["owner"], ob))
    if _early_refusal(u, tx, ty, w) is None and eb and C4.wstr(u) == 0:
        # FUN_004cf4c0:1950-1957: enemy base/zone + non-combat -> NONCOMDROP
        out["msg"] = "NONCOMDROP"
        rec = post_record("NONCOMDROP")
        rec["posted"] = bool((marks & 1) and u["owner"] == w.own_player)
        out["posts"].append(rec)
        return out
    out.update(C5.airdrop5(u, tx, ty, w, rng=rng, marks=marks))
    ri = out.get("ring_index")
    if ri is not None:
        (ax, ay), d, end = anim_path(ri, tx, ty)
        out["dir"], out["anim_from"], out["anim_to"] = d, (ax, ay), end
        out["anim"] = bool(out["local_8"] and out["local_14"])
        if out["anim"] and facing_armed(w):
            out["facing"] = d
    tok, own = out.get("msg"), w.own_player
    if tok in REFUSALS:
        rec = post_record(tok, vals=({"NUM0": w.threshold}
                                     if tok == "DROPRANGE" else None))
        rec["posted"] = bool((marks & 1) and u["owner"] == own)
        out["posts"].append(rec)
    elif tok in ("MADEAIRDROP", "MADEORBITAL"):
        rec = post_record(tok)
        rec["posted"] = bool(out["local_8"] and u["owner"] != own)
        out["posts"].append(rec)
    return out


def combat_result_post(both_alive=False, retreated=False, attacker_wins=None,
                       defender_owner=0, human=0, flag_920434=0):
    """FUN_00502cd0 four report blocks -> FUN_00483470(token,5000,0,0)."""
    if not (flag_920434 != 0 and defender_owner == human):
        return None
    if both_alive:
        tok = "COMBATSURVIVE"
    elif retreated:
        tok = "COMBATRETREATED"
    elif attacker_wins is None:
        return None
    else:
        tok = "COMBATLOSS" if attacker_wins else "COMBATWIN"
    return post_record(tok)


def promotion_post(owner, human, human_bit, eff_before, eff_after,
                   tid=0x40, psi_weapon=False):
    """FUN_005024a0 MORALE/MORALE2 (FUN_00483470(token,-5000,0,batwon_sm))."""
    tok = "MORALE2" if (tid < 0x40 and psi_weapon) else "MORALE"
    if not (owner == human and ((1 << (owner & 0x1f)) & human_bit) != 0
            and eff_before != eff_after):
        return None
    table = 0x932d84 if tok == "MORALE2" else 0x932d80
    return post_record(tok, slots=["level_name@0x%x[2*eff]" % table,
                                   "design_name@0x98ad88+tid*0x34"])


def surprise_post(surprised_owner, human):
    """FUN_00502cd0:32117 SURPRISE (-5000) when local_8 == human."""
    if surprised_owner != human:
        return None
    return post_record("SURPRISE", slots=["TITLE0@0x9275dc+r*0x59c",
                                          "NAME1@0x9275c4+r*0x59c",
                                          "FACTION2@0x927874+r*0x59c"])


def airscramble_post(att_owner, def_owner, human):
    """FUN_00502cd0:31612 AIRSCRAMBLE (5000) when att or def is human."""
    if not (att_owner == human or def_owner == human):
        return None
    return post_record("AIRSCRAMBLE", slots=["FACTIONADJ0@0x927894+a*0x59c",
                                             "BASENAME1@0x95da23+b*0x130"])


def husks_post(param_2, local_50, local_c, human):
    """FUN_00502cd0:33875 HUSKS (5000) when p2!=0 && local_50!=0 && lc==human."""
    if not (param_2 != 0 and local_50 != 0 and local_c == human):
        return None
    return post_record("HUSKS", vals={"NUM0": local_50})

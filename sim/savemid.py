"""sim.savemid - rung B80 (slice P39): mid-run SAV save/reload roundtrip.

Plays N=20 turns, writes a .SAV from the live World state with the B8 writer
(savewriter.build_image + the B80 unit_records whole-array hook), re-parses it
field-for-field with sim.save, reloads World/Engine/HumanSlot from the parsed
container alone and continues to turn 50; the reload-continue body must equal the
uninterrupted run.  `python3 -u -m sim.savemid` prints PASS B80 and writes
evidence/b80_savemid.txt.  NO /proc, NO gdb, NO Wine.
"""
import argparse
import json
import os
import struct
import sys
import tempfile
from collections import Counter

from . import ai as soai
from . import base as sobase
from . import checkpoint as socp
from . import foundparity as sofp
from . import humanparity as sohp
from . import newgame as sonew
from . import play as soplay
from . import save as sosave
from . import savemidcore as core

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b80_savemid.txt")
MAP = soplay.DEFAULT_MAP
RULES = soplay.DEFAULT_RULES
SEED = 137844099
TURNS = 50
N_AT = 20
MODES = ("sav", "new")
PINS = dict(soplay.PINS)
BODY_PIN = "33e0d9c0c51a0d90"
MID_SHA_PIN = "54620cfe5c38e7a0"
BLK_NAMES = [n for n, _o in core.BLK_ATTRS]
SLOT_SCALARS = ("storage", "pop", "box", "cc", "c0", "e0", "head", "bname", "bx",
                "by", "attr", "produced_homed", "price", "free", "human", "disband",
                "production")


def _i32(b, o):
    return struct.unpack_from("<i", b, o)[0]


def cap_obs(cap):
    W = cap["world"]
    human = cap["engine"]["human"]
    return {"year": cap["engine"]["year"], "n_bases": len(W["bases"]),
            "n_units": len(W["units"]),
            "bases_ours": sum(1 for b in W["bases"] if b["owner"] == human),
            "units_ours": sum(1 for u in W["units"] if u["owner"] == human)}


def run_mode(mode, tmpd):
    """Uninterrupted 50-turn run + boundary capture + mid image + reload-continue."""
    if mode == "new":
        start_path = os.path.join(tmpd, "start_new.SAV")
        with open(start_path, "wb") as fh:
            fh.write(sonew.start_image(sonew.DEFAULTS))
    else:
        start_path = soplay.DEFAULT_SAV
    sv0 = sosave.parse(start_path)
    tech0 = core.block_arrays(sv0.data)["tech"]
    snaps = []
    cap = {}
    exp = sofp.recorded_expansion(start_path)
    slot = sohp.human_model(start_path)

    def on_round(w, eng, rnd, counts, events, econ_log, research_log, expansion, slot_hook):
        if rnd + 1 != N_AT:
            return
        img = core.compose_mid(start_path, w, eng)
        cap["world"] = socp.capture_world(w)
        cap["engine"] = core.eng_dict(eng)
        cap["counts"] = [dict(counts[f]) for f in range(8)]
        cap["events"] = [dict(e) for e in events]
        cap["econ"] = [dict(e) for e in econ_log]
        cap["research"] = [dict(e) for e in research_log]
        cap["snaps"] = [dict(s) for s in snaps]
        _cs = socp.capture_slot(slot_hook)
        cap["slot"] = {k: (list(v) if isinstance(v, list) else v)
                       for k, v in _cs.items()}
        cap["mid_image"] = img
        cap["mid_sha"] = core.sha16_bytes(img)

    res = soai.simulate(start_path, MAP, RULES, TURNS, snapshots=snaps,
                        expansion=exp, slot_hook=slot, on_round=on_round)
    body = core.body_of(snaps, res)
    dig, blob = core.body_digest(body)
    mid_path = os.path.join(tmpd, "mid_%s.SAV" % mode)
    with open(mid_path, "wb") as fh:
        fh.write(cap["mid_image"])
    mid = core.read_mid(mid_path)
    cont = core.continue_from_mid(mid_path, start_path, mode, SEED, TURNS, N_AT,
                                  MAP, RULES, exp, cap)
    cbody = core.body_of(cont["snaps"], cont["res"])
    cdig, cblob = core.body_digest(cbody)
    return {"mode": mode, "start_path": start_path, "sv0": sv0, "tech0": tech0,
            "snaps": snaps,
            "res": res, "body": body, "dig": dig, "blob": blob, "cap": cap,
            "mid_path": mid_path, "mid": mid, "mid_sha": cap["mid_sha"],
            "mid_image": cap["mid_image"], "cont": cont, "cbody": cbody,
            "cdig": cdig, "cblob": cblob, "exp": exp}


def compare_parsed(r, bad):
    """G2: parsed mid image == live boundary model, field-for-field."""
    cap, mid = r["cap"], r["mid"]
    W, eng = cap["world"], cap["engine"]
    sv = mid["sv"]
    if sv.year != eng["year"]:
        bad.append("year %d!=%d" % (sv.year, eng["year"]))
    if sv.n_units != len(W["units"]):
        bad.append("n_units %d!=%d" % (sv.n_units, len(W["units"])))
    if sv.n_bases != len(W["bases"]):
        bad.append("n_bases %d!=%d" % (sv.n_bases, len(W["bases"])))
    if sv.own_player != eng["human"]:
        bad.append("own_player")
    if (sv.width, sv.height) != (64, 64):
        bad.append("dims %dx%d" % (sv.width, sv.height))
    if not sv.closes:
        bad.append("closes")
    if core.eng_dict(mid["eng"]) != eng:
        bad.append("engine %r!=%r" % (core.eng_dict(mid["eng"]), eng))
    for name in BLK_NAMES:
        if mid["arr"][name] != list(W[name]):
            bad.append("blockA.%s" % name)
    t0 = r["tech0"]
    techs = [mid["arr"]["tech"][f] - t0[f] for f in range(8)]
    if techs != list(W["techs"]):
        bad.append("techs %r!=%r" % (techs, W["techs"]))
    sv0 = r["sv0"]
    pt_nz = {k: 0 for k in ("c4", "d4", "e4", "f4", "b100", "b108")}
    for i, (pb, lb) in enumerate(zip(mid["bases"], W["bases"])):
        dec = pb["dec"]
        lq = W["queues"][i]
        exp = {"owner": lb["owner"], "pop": lb["pop"], "growth": lb.get("growth", 0),
               "name": lb["name"], "storage": lb["storage"], "queue": lq["slots"][0],
               "facilities": sorted(lb["facilities"]),
               "gross": lb.get("gross", 0), "b104": lb.get("b104", 0)}
        for k, v in exp.items():
            if dec[k] != v:
                bad.append("base%d.%s %r!=%r" % (i, k, dec[k], v))
        orig = lb.get("off", -1) >= 0
        sdec = sobase.decode(sv0.data, sv0.bases_off + sosave.BASE_LEN * i, i) if orig else None
        for k in pt_nz:
            if orig:
                want = sdec[k]
                if want:
                    pt_nz[k] += 1
            else:
                want = 0
            if dec[k] != want:
                bad.append("base%d.pt.%s %r!=%r" % (i, k, dec[k], want))
        if pb["q"].slots != lq["slots"] or pb["q"].pending != lq["pending"]:
            bad.append("base%d.queue" % i)
        if pb["d0"] != lb["d0"]:
            bad.append("base%d.d0" % i)
        if (pb["x"], pb["y"]) != (lb["x"], lb["y"]):
            bad.append("base%d.xy" % i)
        if pb["own4"] != lb["owner"] or pb["fac"] != lb.get("fac", lb["owner"]):
            bad.append("base%d.ownfac" % i)
    for k, (pu, lu) in enumerate(zip(mid["units"], W["units"])):
        if (pu["x"], pu["y"], pu["flag"], pu["type"], pu["owner"]) != \
                (lu["x"], lu["y"], lu["flag"], lu["type"], lu["owner"]):
            bad.append("unit%d" % k)
        if "off" in lu:
            want_home = struct.unpack_from("<h", sv0.data, lu["off"] + core.HOME_OFF)[0]
        else:
            want_home = lu.get("home", -1)
        if pu["home"] != want_home:
            bad.append("unit%d.home %r!=%r" % (k, pu["home"], want_home))
    human = eng["human"]
    cs = cap["slot"]
    hb = next(i for i, b in enumerate(W["bases"]) if b["owner"] == human)
    ph = [(u["x"], u["y"], u["type"], u["owner"]) for u in mid["units"]
          if u["owner"] == human and u["home"] == hb]
    pu_ = [(u["x"], u["y"], u["type"], u["owner"]) for u in mid["units"]
           if u["owner"] == human and u["home"] != hb]
    lh = core.unit_desc(W["units"], cs["homed_ids"], human)
    lu_ = core.unit_desc(W["units"], cs["unhomed_ids"], human)
    if ph != lh:
        bad.append("home.homed %r!=%r" % (ph, lh))
    if pu_ != lu_:
        bad.append("home.unhomed %r!=%r" % (pu_, lu_))
    if pt_nz != {"c4": 18, "d4": 18, "e4": 7, "f4": 0, "b100": 3, "b108": 17}:
        bad.append("pass-through nonzero counts %r" % (pt_nz,))
    n_orig = sum(1 for u in W["units"] if "off" in u)
    n_grow = len(W["units"]) - n_orig
    exp_size = (sv0.size + 52 * (len(W["units"]) - sv0.n_units)
                + 304 * (len(W["bases"]) - sv0.n_bases))
    if n_orig != 64 or n_grow != 52:
        bad.append("array orig %d grown %d" % (n_orig, n_grow))
    if len(r["mid_image"]) != exp_size:
        bad.append("size %d!=%d" % (len(r["mid_image"]), exp_size))


def compare_reload(r, w_r, eng_r, slot_r, bad):
    """G3: state decoded from the mid container alone == live boundary state."""
    cap = r["cap"]
    W, eng = cap["world"], cap["engine"]
    human = eng["human"]
    if core.eng_dict(eng_r) != eng:
        bad.append("engine %r!=%r" % (core.eng_dict(eng_r), eng))
    for name in ("energy", "acc", "thr", "rem", "mult", "tech", "techs"):
        if list(getattr(w_r, name)) != list(W[name]):
            bad.append("arr.%s" % name)
    if len(w_r.bases) != len(W["bases"]):
        bad.append("bases %d!=%d" % (len(w_r.bases), len(W["bases"])))
    if len(w_r.units) != len(W["units"]):
        bad.append("units %d!=%d" % (len(w_r.units), len(W["units"])))
    sv0 = r["sv0"]
    pt_nz = {k: 0 for k in ("c4", "d4", "e4", "f4", "b100", "b108")}
    for i, (rb, lb) in enumerate(zip(w_r.bases, W["bases"])):
        lq = W["queues"][i]
        for k in ("owner", "pop", "growth", "name", "storage", "gross", "b104"):
            lv = lb.get(k, 0) if k not in ("owner", "pop", "name", "storage") else lb[k]
            if rb.get(k, 0) != lv:
                bad.append("base%d.%s %r!=%r" % (i, k, rb.get(k), lv))
        orig = lb.get("off", -1) >= 0
        sdec = sobase.decode(sv0.data, sv0.bases_off + sosave.BASE_LEN * i, i) if orig else None
        for k in pt_nz:
            if orig:
                want = sdec[k]
                if want:
                    pt_nz[k] += 1
            else:
                want = 0
            if rb.get(k, 0) != want:
                bad.append("base%d.pt.%s %r!=%r" % (i, k, rb.get(k), want))
        if sorted(rb["facilities"]) != sorted(lb["facilities"]):
            bad.append("base%d.facilities" % i)
        if rb["queue"] != lq["slots"][0]:
            bad.append("base%d.queue" % i)
        if rb["q"].slots != lq["slots"] or rb["q"].pending != lq["pending"]:
            bad.append("base%d.q" % i)
        if rb["d0"] != lb["d0"]:
            bad.append("base%d.d0" % i)
        if (rb["x"], rb["y"]) != (lb["x"], lb["y"]):
            bad.append("base%d.xy" % i)
        if rb.get("fac", rb["owner"]) != lb.get("fac", lb["owner"]):
            bad.append("base%d.fac" % i)
    if pt_nz != {"c4": 18, "d4": 18, "e4": 7, "f4": 0, "b100": 3, "b108": 17}:
        bad.append("pass-through nonzero counts %r" % (pt_nz,))
    for k, (ru, lu) in enumerate(zip(w_r.units, W["units"])):
        if (ru["x"], ru["y"], ru["flag"], ru["type"], ru["owner"]) != \
                (lu["x"], lu["y"], lu["flag"], lu["type"], lu["owner"]):
            bad.append("unit%d" % k)
    cs = cap["slot"]
    for k in SLOT_SCALARS:
        if getattr(slot_r, k) != cs[k]:
            bad.append("slot.%s %r!=%r" % (k, getattr(slot_r, k), cs[k]))
    if sorted(slot_r.losses) != cs["losses"]:
        bad.append("slot.losses")
    if list(slot_r.facs) != cs["facs"]:
        bad.append("slot.facs")
    if slot_r.base_i != cs["base_i"]:
        bad.append("slot.base_i")
    if core.unit_desc(w_r.units, slot_r.homed_ids, human) != \
            core.unit_desc(W["units"], cs["homed_ids"], human):
        bad.append("slot.homed_desc")
    if core.unit_desc(w_r.units, slot_r.unhomed_ids, human) != \
            core.unit_desc(W["units"], cs["unhomed_ids"], human):
        bad.append("slot.unhomed_desc")


def accept(out_path=EVID):
    lines, gates = [], []

    def say(s=""):
        lines.append(s)
        print(s)

    def gate(name, ok, detail):
        gates.append((name, bool(ok)))
        say(("ok   " if ok else "BAD  ") + name + "  " + detail)

    paths = {"golden": soplay.GOLDEN, "log": soplay.GOLDEN_LOG,
             "census": soplay.CENSUS, "sav": soplay.DEFAULT_SAV,
             "map": MAP, "rules": RULES}
    bad_pins = [k for k in PINS if core.sha16_file(paths[k]) != PINS[k]]
    say("B80  sim.savemid: mid-run SAV save/reload roundtrip (B8 writer -> sim.save -> reload)")
    say("G0  pins bad: %s | N=%d turns=%d modes=%s seed=%d | mid sha pin %s body pin %s"
        % (bad_pins, N_AT, TURNS, list(MODES), SEED, MID_SHA_PIN, BODY_PIN))
    gate("G0 pins + config",
         not bad_pins and N_AT == 20 and TURNS == 50 and MODES == ("sav", "new")
         and SEED == 137844099 and BODY_PIN != "MEASURE_BODY"
         and MID_SHA_PIN != "MEASURE_MID",
         "6 B45 inputs sha256[:16]-pinned; N=%d of %d turns, modes new/sav, seed %d"
         % (N_AT, TURNS, SEED))
    say("UNMODELED: container carries loop-read fields only; expansion stream re-installed; "
        "trace history re-attached; techs = tech - tech0; unit ids renumbered; no RNG.")

    with tempfile.TemporaryDirectory(prefix="b80_") as tmpd:
        runs = {m: run_mode(m, tmpd) for m in MODES}

        # ---------------- G1: boundary live state at N ----------------
        g1_ok, g1_d = True, []
        for m in MODES:
            r = runs[m]
            cap = r["cap"]
            o = cap_obs(cap)
            row = r["snaps"][N_AT - 1]
            tfacs = row["factions"]
            row_ok = (row["year"] == o["year"] == 2170
                      and sum(tfacs[str(f)]["bases"] for f in range(8)) == o["n_bases"] == 22
                      and tfacs["3"]["bases"] == o["bases_ours"] == 1
                      and tfacs["3"]["units"] == o["units_ours"] == 3)
            cnt_exp = {str(f): dict(Counter(e["kind"] for e in cap["events"]
                                            if e["faction"] == f)) for f in range(8)}
            cnt_ok = all({str(k): v for k, v in cap["counts"][f].items() if v}
                         == cnt_exp[str(f)] for f in range(8))
            slot = cap["slot"]
            sn = len(slot["homed_ids"]) + len(slot["unhomed_ids"])
            ok = (o == {"year": 2170, "n_bases": 22, "n_units": 116,
                        "bases_ours": 1, "units_ours": 3}
                  and cap["engine"] == {"year": 2170, "cur": 3, "tf": 0, "human": 3}
                  and len(cap["snaps"]) == N_AT and row_ok and cnt_ok
                  and len(cap["events"]) == 140 and len(cap["econ"]) == 8 * N_AT
                  and sn == 3 and len(slot["homed_ids"]) == 3 and slot["unhomed_ids"] == []
                  and len(r["mid_image"]) == len(r["cap"]["mid_image"])
                  and r["mid_sha"] != core.sha16_file(r["start_path"])
                  and r["mid"]["sv"].n_bases == 22 and r["mid"]["sv"].n_units == 116
                  and r["mid"]["sv"].closes and len(r["snaps"]) == TURNS)
            g1_ok = g1_ok and ok
            g1_d.append("%s: year %d nb %d nu %d uo %d events %d slot %d mid %s"
                        % (m, o["year"], o["n_bases"], o["n_units"], o["units_ours"],
                           len(cap["events"]), sn, r["mid_sha"]))
        say("")
        say("G1  boundary @N: %s" % "; ".join(g1_d))
        gate("G1 boundary live state at N", g1_ok,
             "both modes: live World at end of round %d has year 2170 cur 3 tf 0, nb 22, "
             "units 116, uo 3, events 140, econ rows 160, human slot homed 3/unhomed 0, "
             "20 prefix snaps == uninterrupted rows; counts == event-kind tallies; mid "
             "image written (22 bases / 116 units, closes, sha != start); %s"
             % (N_AT - 1, "; ".join(g1_d)))

        # ---------------- G2: sim.save re-parses the image field-for-field ----
        g2_ok, g2_d = True, []
        for m in MODES:
            r = runs[m]
            bad = []
            compare_parsed(r, bad)
            ok = not bad and r["mid"]["sv"].n_bases == 22 and r["mid"]["sv"].n_units == 116
            g2_ok = g2_ok and ok
            g2_d.append("%s: %d mismatches%s" % (m, len(bad), (" " + str(bad[:3])) if bad else ""))
        say("")
        say("G2  re-parse field-for-field: %s" % "; ".join(g2_d))
        gate("G2 sim.save re-parses field-for-field", g2_ok,
             "both modes: header year/counts/own/dims + engine from header bytes, six "
             "block-A arrays and derived techs = tech - tech0, 22 base records (modeled "
             "owner/pop/growth/name/storage/queue/facilities/gross/b104 + queue slots/"
             "pending + d0 + x/y/fac; pass-through c4/d4/e4/f4/b100/b108 lifted from the "
             "start record for originals, zero for grown; nonzero original counts "
             "18/18/7/0/3/17 pinned), 116 unit records (64 lifted originals incl. 3 lost "
             "+ 52 grown; x/y/flag/type/owner + home +0x2e equal the live/start home "
             "index and reconstruct the slot's homed/unhomed ordered descriptors), image "
             "size 246303 == start + 52*49 + 304*4, closes; %s" % "; ".join(g2_d))

        # ---------------- G3: reload from the container alone == live ----------
        g3_ok, g3_d = True, []
        for m in MODES:
            r = runs[m]
            w_r, eng_r, slot_r = core.reload_from_mid(r["mid_path"], r["start_path"],
                                                      MAP, RULES)
            bad = []
            compare_reload(r, w_r, eng_r, slot_r, bad)
            ok = not bad
            g3_ok = g3_ok and ok
            g3_d.append("%s: %d mismatches%s" % (m, len(bad), (" " + str(bad[:3])) if bad else ""))
        say("")
        say("G3  reload == live boundary: %s" % "; ".join(g3_d))
        gate("G3 reload decoded from mid container", g3_ok,
             "both modes: World(mid) bases/queues/arrays/techs, Engine from header bytes, "
             "and HumanSlot rebuilt via humanparity.save_state(mid) equal the live boundary "
             "state field-for-field (modeled owner/pop/growth/name/storage/gross/b104 + "
             "pass-through c4/d4/e4/f4/b100/b108 non-vacuous on 18 originals; storage/pop/"
             "box/cc/c0/e0/head/facs, homed/unhomed unit descriptors in order); %s"
             % "; ".join(g3_d))

        # ---------------- G4: reload-continue == uninterrupted ----------------
        g4_ok, g4_d = True, []
        for m in MODES:
            r = runs[m]
            body, cbody = r["body"], r["cbody"]
            obs_u = core.obs_of(r["snaps"])
            obs_c = core.obs_of(r["cont"]["snaps"])
            ev_u, ev_c = r["res"]["events"], r["cont"]["res"]["events"]
            suf_ok = (obs_c[N_AT:] == obs_u[N_AT:]
                      and r["cont"]["snaps"][N_AT - 1] == r["snaps"][N_AT - 1])
            ev_suf_ok = ([e for e in ev_c if e["turn"] >= N_AT]
                         == [e for e in ev_u if e["turn"] >= N_AT])
            disc49 = any(e["kind"] == "discover" and e["turn"] == 49
                         and e["faction"] == 7 for e in ev_c)
            h = r["cap"]["engine"]["human"]
            comp = [e["turn"] for e in ev_c if e["kind"] == "complete" and e["faction"] == h]
            loss = [e["turn"] for e in ev_c if e["kind"] == "loss" and e["faction"] == h]
            ok = (cbody == body and r["cdig"] == r["dig"] == BODY_PIN
                  and r["cblob"] == r["blob"]
                  and len(r["cont"]["snaps"]) == TURNS and len(ev_c) == len(ev_u)
                  and suf_ok and ev_suf_ok and disc49
                  and comp == [23, 28, 32, 37, 41, 46] and loss == [17, 18, 19]
                  and r["cbody"]["final"]["year"] == 2200
                  and r["cbody"]["final"]["n_bases"] == 23
                  and r["cbody"]["final"]["n_units"] == 122)
            g4_ok = g4_ok and ok
            g4_d.append("%s u %s c %s blob %d suff-eq %s ev %d disc49 %s"
                        % (m, r["dig"], r["cdig"], len(r["cblob"]), suf_ok,
                           len(ev_c), disc49))
        say("")
        say("G4  reload-continue == uninterrupted: %s" % "; ".join(g4_d))
        gate("G4 reload-continue digest equal", g4_ok,
             "both modes: reload-continue body (50 observables, all events, final) == the "
             "uninterrupted run's body, digest pinned %s, suffix rounds >= %d equal, "
             "boundary row equal, final year 2200 nb 23 units 122, round-49 faction-7 "
             "discover present in both, human completes [23,28,32,37,41,46] losses "
             "[17,18,19]; %s"
             % (BODY_PIN, N_AT, "; ".join(g4_d)))

        # ---------------- G5: tamper controls on the mid image ----------------
        r = runs["sav"]
        mid, img, cap = r["mid"], r["mid_image"], r["cap"]

        def _cont_with(name, bytes_):
            p = os.path.join(tmpd, "t_%s.SAV" % name)
            with open(p, "wb") as fh:
                fh.write(bytes_)
            c = core.continue_from_mid(p, r["start_path"], "sav", SEED, TURNS, N_AT,
                                       MAP, RULES, r["exp"], cap)
            b = core.body_of(c["snaps"], c["res"])
            d, _bl = core.body_digest(b)
            return p, c, d

        noop_p, _c, noop_dig = _cont_with("noop", img)
        yr_p, yr_c, yr_dig = _cont_with("year", core.tamper(mid, img, "year"))
        en_p, _c, en_dig = _cont_with("energy", core.tamper(mid, img, "energy"))
        ai_i = next(i for i, b in enumerate(cap["world"]["bases"])
                    if b["owner"] != cap["engine"]["human"])
        hu_i = next(i for i, b in enumerate(cap["world"]["bases"])
                    if b["owner"] == cap["engine"]["human"])
        ai_p, _c, ai_dig = _cont_with("ai_st", core.tamper(mid, img, "storage", ai_i))
        hu_p, _c, hu_dig = _cont_with("hu_st", core.tamper(mid, img, "storage", hu_i))
        g5_ok = (noop_dig == r["cdig"] and core.sha16_file(noop_p) == r["mid_sha"]
                 and yr_c["eng"].year == r["mid"]["eng"].year + 1
                 and yr_dig != r["cdig"]
                 and en_dig != r["cdig"] and ai_dig != r["cdig"]
                 and hu_dig != r["cdig"])
        say("")
        say("G5  tamper controls: noop %s == %s | year+1 %s (year %d) != %s | energy+1 %s "
            "| AI base storage+100 %s | human base storage+100 %s"
            % (noop_dig, r["cdig"], yr_dig, yr_c["eng"].year, r["cdig"], en_dig, ai_dig,
               hu_dig))
        gate("G5 tamper controls", g5_ok,
             "mid image rewritten unchanged (no-op) continues to the same digest %s with "
             "the same file sha; year+1 reloads engine year %d and continues to %s != %s; "
             "block-A energy+1 -> %s; AI base %d storage+100 -> %s; human base %d storage+100 "
             "-> %s - each tamper changes the continued digest, so the continuation reads "
             "the reloaded container and rebuilt slot, not live objects"
             % (r["cdig"], yr_c["eng"].year, yr_dig, r["cdig"], en_dig, ai_i, ai_dig,
                hu_i, hu_dig))

        # ---------------- G6: determinism ----------------
        d2 = os.path.join(tmpd, "d2")
        os.makedirs(d2)
        r2 = run_mode("sav", d2)
        r1 = runs["sav"]
        cont3 = core.continue_from_mid(r1["mid_path"], r1["start_path"], "sav", SEED,
                                       TURNS, N_AT, MAP, RULES, r1["exp"], r1["cap"])
        b3 = core.body_of(cont3["snaps"], cont3["res"])
        d3, _bl3 = core.body_digest(b3)
        g6_ok = (r2["dig"] == r1["dig"] == BODY_PIN
                 and r2["mid_sha"] == r1["mid_sha"] == MID_SHA_PIN
                 and runs["new"]["mid_sha"] == MID_SHA_PIN
                 and r1["mid_image"] == r2["mid_image"]
                 and r2["cdig"] == BODY_PIN and d3 == BODY_PIN)
        say("")
        say("G6  determinism: body digests %s/%s/%s == %s | mid sha %s == %s == %s | "
            "second continue %s"
            % (r1["dig"], r2["dig"], runs["new"]["dig"], BODY_PIN, r1["mid_sha"],
               r2["mid_sha"], MID_SHA_PIN, d3))
        gate("G6 determinism", g6_ok,
             "two independent uninterrupted runs give identical body digest %s and "
             "byte-identical mid image sha %s (both modes); a second independent "
             "reload-continue from the same mid gives %s" % (BODY_PIN, MID_SHA_PIN, d3))

        # ---------------- G7: TIER A on the reload-continue observables ---------
        gobs = soplay.golden_obs(soplay.load_golden(soplay.GOLDEN))
        g7_ok, g7_d = True, []
        for m in MODES:
            r = runs[m]
            obs = core.obs_of(r["cont"]["snaps"])
            sc, div = soplay.score(obs, gobs)
            lead = all(obs[i][f] == gobs[i][f] for i in range(30) for f in soplay.FIELDS)
            nb = [o["n_bases"] for o in obs[:30]]
            uo = [o["units_ours"] for o in obs[:30]]
            yrs = [o["year"] for o in obs[:30]]
            pin = soplay.SCORE_SAV if m == "sav" else soplay.SCORE_NEW
            ok = (sc == pin == 30 and div is None and lead and nb == soplay.GOLDEN_NB
                  and uo == soplay.GOLDEN_UO and yrs == list(range(2151, 2181))
                  and len(obs) == TURNS and r["cbody"]["final"]["year"] == 2200)
            g7_ok = g7_ok and ok
            g7_d.append("%s score %d div %s nb/uo 30/30 yrs 2151..2180" % (m, sc, div))
        say("")
        say("G7  TIER A reload-continue observables: %s" % "; ".join(g7_d))
        gate("G7 Tier A golden score", g7_ok,
             "both modes: the reload-continue 50-turn observables score SLICE SCORE 30 == "
             "sim.play SCORE_SAV/SCORE_NEW, div None, all 30 recorded turns equal on all "
             "four fields, n_bases == GOLDEN_NB and units_ours == GOLDEN_UO 30/30, years "
             "2151..2180, final year 2200; %s" % "; ".join(g7_d))
        digest_meas = runs["sav"]["cdig"]

    n_ok = sum(1 for _n, ok in gates if ok)
    n_all = len(gates)
    if n_ok != n_all:
        bad = [n for n, ok in gates if not ok]
        say("FAIL B80: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc = 1
    else:
        say("PASS B80: %d/%d gates  digest %s" % (n_ok, n_all, digest_meas))
        rc = 0
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
    return rc


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.savemid")
    ap.add_argument("--out", default=EVID)
    args = ap.parse_args(argv)
    return accept(out_path=args.out)


if __name__ == "__main__":
    sys.exit(main())
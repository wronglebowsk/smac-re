"""sim.checkpoint - rung B75 (slice P34): mid-run checkpoint/resume determinism.

`sim.play --checkpoint <file> --at N` plays N turns and writes the live sim state
(`smac-sim-checkpoint/1` JSON: World bases/queues/units/counters + faction block
fields, action counts, accumulated events/econ/research rows, engine (year, cur, tf),
optional human-slot hook state, prefix observables).  `sim.play --resume <file>
--turns 50` rebuilds the World from the same pinned start save, restores the state into
`sim.ai.simulate(..., resume=...)`, continues rounds N..49 and emits the complete
`smac-sim-state/2` trace: its prefix is the checkpoint's prefix, so its sha256[:16]
digest and blob equal the uninterrupted 50-turn run byte-for-byte.

`python3 -u -m sim.checkpoint` prints `PASS B75: <n>/<n> gates  digest <hex16>` and
writes evidence/b75_checkpoint.txt.  NO /proc, NO gdb, NO Wine, NO game-binary load.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter

from . import queue as soq
from . import save as sosave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b75_checkpoint.txt")
SCHEMA = "smac-sim-checkpoint/1"
N_AT = 20
N_ALT = (1, 45)
MODES = ("new", "sav")
DEFAULT_SAV = os.path.join(ROOT, "programs", "saves", "m54b_clean.SAV")
SEED = 137844099
TURNS = 50

WORLD_LISTS = ("energy", "acc", "thr", "rem", "mult", "tech", "techs")
SLOT_KEYS = ("attr", "produced_homed", "price", "free", "human", "base_i", "bname",
             "bx", "by", "c0", "e0", "head", "cc", "pop", "box", "facs", "storage",
             "losses", "disband", "production", "homed_ids", "unhomed_ids", "events")


def sha16_bytes(blob):
    return hashlib.sha256(blob).hexdigest()[:16]


def sha16_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def _jsonable(obj):
    """JSON round-trip normaliser: tuples -> lists, sets -> sorted lists."""
    if isinstance(obj, dict):
        return {str(k): _jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_jsonable(v) for v in obj]
    if isinstance(obj, (set, frozenset)):
        return sorted(_jsonable(v) for v in obj)
    return obj


def capture_world(w):
    bases, queues = [], []
    for b in w.bases:
        q = b["q"]
        bases.append({k: v for k, v in b.items() if k != "q"})
        queues.append(q.snapshot())
    out = {"bases": bases, "queues": queues,
           "units": [dict(u) for u in w.units]}
    for name in WORLD_LISTS:
        out[name] = list(getattr(w, name))
    return out


def capture_slot(slot):
    if slot is None:
        return None
    d = {}
    for k in SLOT_KEYS:
        v = getattr(slot, k)
        if k == "losses":
            v = sorted(v)
        elif k == "facs":
            v = list(v)
        d[k] = v
    return d


def capture_run(mode, seed, turns, at, sav_path, map_path, rules_path,
                w, eng, counts, events, econ_log, research_log, expansion,
                slot_hook, snaps):
    """Build the canonical checkpoint payload at the end of round `at`."""
    sav_sha = sha16_file(sav_path)
    return {
        "schema": SCHEMA, "mode": mode, "seed": seed, "turns": turns,
        "at": at, "next_round": at, "sav_sha16": sav_sha,
        "map": os.path.basename(map_path), "rules": os.path.basename(rules_path),
        "world": capture_world(w),
        "counts": {str(f): dict(counts[f]) for f in range(len(counts))},
        "events": [dict(e) for e in events],
        "econ": [dict(e) for e in econ_log],
        "research": [dict(e) for e in research_log],
        "engine": {"year": eng.year, "cur": eng.cur, "tf": eng.tf,
                   "human": eng.human},
        "expansion": {"installed": expansion is not None,
                      "n_ops": len(expansion.ops) if expansion is not None else 0,
                      "earliest": list(expansion.earliest)
                      if expansion is not None else []},
        "slot": capture_slot(slot_hook),
        "snaps": [dict(s) for s in snaps],
    }


def write_checkpoint(path, payload):
    blob = json.dumps(_jsonable(payload), sort_keys=True, separators=(",", ":"))
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(blob + "\n")
    return sha16_bytes(blob.encode())


def load_checkpoint(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def restore_world(w, cp):
    w.bases = []
    for b, qs in zip(cp["bases"], cp["queues"]):
        rec = dict(b)
        rec["q"] = soq.Queue(slots=qs["slots"], pending=qs["pending"],
                             cursor=qs["cursor"])
        w.bases.append(rec)
    w.units = [dict(u) for u in cp["units"]]
    for name in WORLD_LISTS:
        setattr(w, name, list(cp[name]))


def restore_slot(slot, d):
    for k in SLOT_KEYS:
        v = d[k]
        if k == "losses":
            v = set(v)
        elif k == "facs":
            v = tuple(v)
        setattr(slot, k, v)


def restore_run(cp, w, eng, counts, events, econ_log, research_log,
                expansion, slot_hook):
    """Restore a loaded `smac-sim-checkpoint/1` into the live loop objects."""
    if cp.get("schema") != SCHEMA:
        raise ValueError("bad checkpoint schema %r" % (cp.get("schema"),))
    if (cp.get("expansion") or {}).get("installed") and expansion is None:
        raise ValueError("checkpoint expects the recorded expansion stream, got None")
    if cp.get("expansion") and cp["expansion"].get("installed"):
        ex = cp["expansion"]
        if (ex.get("n_ops") != len(expansion.ops)
                or ex.get("earliest") != list(expansion.earliest)):
            raise ValueError("checkpoint expansion stream mismatch "
                             "(ops %r/%r earliest %r/%r)"
                             % (ex.get("n_ops"), len(expansion.ops),
                                ex.get("earliest"), list(expansion.earliest)))
    restore_world(w, cp["world"])
    for f in range(len(counts)):
        counts[f].clear()
        counts[f].update(cp["counts"].get(str(f), {}))
    events.extend(dict(e) for e in cp["events"])
    econ_log.extend(dict(e) for e in cp["econ"])
    research_log.extend(dict(e) for e in cp["research"])
    e = cp["engine"]
    eng.year, eng.cur, eng.tf, eng.human = e["year"], e["cur"], e["tf"], e["human"]
    if cp.get("slot") is None:
        if slot_hook is not None:
            raise ValueError("checkpoint has no slot state but a slot hook was built")
    else:
        if slot_hook is None:
            raise ValueError("checkpoint has slot state but no slot hook was built")
        restore_slot(slot_hook, cp["slot"])


# ---------------- accept (Tier A gates; one named mutant per gate) ----------------
PINS = {"golden": "0af0c4bdce180038", "log": "c92c5073f1ba9275",
        "census": "efdd3dd06ed336e9", "sav": "74d0f44ab9b9290b",
        "map": "24b1a6b018f0aadd", "rules": "bac04f33eb692085"}
TRACE_DIGEST_PIN = {"new": "953df090e2ab3b41", "sav": "cacf0e33cf43875d"}


def _run(args, trace=None, out=None):
    cmd = [sys.executable, "-u", "-m", "sim.play"] + list(args)
    if trace:
        cmd += ["--trace", trace]
    if out:
        cmd += ["--out", out]
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def _re_digest(text, pat):
    m = re.search(pat, text, re.M)
    return (m.group(1), int(m.group(2))) if m and len(m.groups()) == 2 else (m.group(1),) if m else None


def _trace_digest(text):
    m = re.search(r"^trace .* digest ([0-9a-f]{16})\)?$", text, re.M)
    return m.group(1) if m else None


def _resume_digest(text):
    m = re.search(r"^digest ([0-9a-f]{16})  turns (\d+)$", text, re.M)
    return (m.group(1), int(m.group(2))) if m else (None, None)


def _obs_from_trace(tr):
    return [{"turn": s["turn"], "year": s["year"],
             "n_bases": sum(s["factions"][str(f)]["bases"] for f in range(8)),
             "bases_ours": s["factions"][str(s.get("human", 3))]["bases"],
             "units_ours": s["factions"][str(s.get("human", 3))]["units"]}
            for s in tr["observables"]]


def _cp_obs(cp):
    """The observable row a checkpoint's live world implies at its `at` turn."""
    w = cp["world"]
    eng = cp["engine"]
    human = eng["human"]
    facs = {}
    for f in range(8):
        q = {}
        for b, qs in zip(w["bases"], w["queues"]):
            if b["owner"] == f:
                q[b["name"]] = {"pending": qs["pending"], "head": qs["slots"][0],
                                "live": qs["slots"][:qs["pending"]]}
        facs[str(f)] = {"energy": w["energy"][f],
                        "bases": sum(1 for b in w["bases"] if b["owner"] == f),
                        "units": sum(1 for u in w["units"] if u["owner"] == f),
                        "techs": w["techs"][f], "tech": w["tech"][f], "queues": q}
    return {"year": eng["year"], "factions": facs,
            "n_bases": sum(v["bases"] for v in facs.values()),
            "bases_ours": facs[str(human)]["bases"],
            "units_ours": facs[str(human)]["units"]}


def accept(out_path=EVID):
    from . import play as soplay
    lines, gates = [], []

    def say(s=""):
        lines.append(s)
        print(s)

    def gate(name, ok, detail):
        gates.append((name, bool(ok)))
        say(("ok   " if ok else "BAD  ") + name + "  " + detail)

    pin_paths = {"golden": soplay.GOLDEN, "log": soplay.GOLDEN_LOG,
                 "census": soplay.CENSUS, "sav": soplay.DEFAULT_SAV,
                 "map": soplay.DEFAULT_MAP, "rules": soplay.DEFAULT_RULES}
    say("B75  sim.checkpoint: mid-run checkpoint/resume determinism (sim.play --checkpoint/--resume)")
    bad_pins = [k for k in PINS if sha16_file(pin_paths[k]) != PINS[k]]
    say("G0  pins bad: %s | schema %s | at N=%d alt %s modes %s seed %d turns %d"
        % (bad_pins, SCHEMA, N_AT, list(N_ALT), list(MODES), SEED, TURNS))
    gate("G0 pins + schema/config",
         not bad_pins and SCHEMA == "smac-sim-checkpoint/1" and N_AT == 20
         and MODES == ("new", "sav") and SEED == 137844099 and TURNS == 50,
         "6 B45 inputs sha256[:16]-pinned; checkpoint schema %s; N=%d; modes new/sav; "
         "50-turn target, seed %d" % (SCHEMA, N_AT, SEED))

    with tempfile.TemporaryDirectory(prefix="b75_") as tmpd:
        runs = {}
        for mode in MODES:
            margs = (["--new", "--seed", str(SEED)] if mode == "new"
                     else ["--sav", DEFAULT_SAV, "--seed", str(SEED)])
            ev = os.path.join(tmpd, "ev_%s.txt" % mode)
            utr = os.path.join(tmpd, "u_%s.jsonl" % mode)
            rc, out = _run(margs + ["--turns", str(TURNS)], trace=utr, out=ev)
            du = _trace_digest(out)
            cp = os.path.join(tmpd, "cp_%s.json" % mode)
            rc2, out2 = _run(margs + ["--turns", str(TURNS), "--checkpoint", cp,
                                      "--at", str(N_AT)])
            rt, out3 = os.path.join(tmpd, "r_%s.jsonl" % mode), None
            rc3, out3 = _run(margs + ["--turns", str(TURNS), "--resume", cp], trace=rt)
            dr1, nt1 = _resume_digest(out3)
            rt2 = os.path.join(tmpd, "r2_%s.jsonl" % mode)
            rc4, out4 = _run(margs + ["--turns", str(TURNS), "--resume", cp], trace=rt2)
            dr2, nt2 = _resume_digest(out4)
            runs[mode] = {"rc_u": rc, "du": du, "u_blob": open(utr, encoding="utf-8").read(),
                          "u": json.loads(open(utr, encoding="utf-8").read()),
                          "rc_cp": rc2, "cp_out": out2,
                          "cp": load_checkpoint(cp), "cp_path": cp, "cp_sha": sha16_file(cp),
                          "rc_r": rc3, "out_r": out3, "dr1": dr1, "nt1": nt1,
                          "r_blob": open(rt, encoding="utf-8").read(),
                          "r": json.loads(open(rt, encoding="utf-8").read()),
                          "dr2": dr2, "nt2": nt2,
                          "r2_blob": open(rt2, encoding="utf-8").read(),
                          "r2": json.loads(open(rt2, encoding="utf-8").read()),
                          "margs": margs}

        # ---------------- G1: live state at turn N (both modes) ----------------
        g1_ok, g1_d = True, []
        for mode in MODES:
            r = runs[mode]
            cp, utr = r["cp"], r["u"]
            o = _cp_obs(cp)
            trow = utr["observables"][N_AT - 1]
            tfacs = trow["factions"]
            row_eq = (o["n_bases"] == sum(tfacs[str(f)]["bases"] for f in range(8))
                      and o["bases_ours"] == tfacs["3"]["bases"]
                      and o["units_ours"] == tfacs["3"]["units"])
            fac_eq = (o["year"] == trow["year"] and o["factions"] == tfacs)
            ev_pre = [e for e in utr["events"] if e["turn"] < N_AT]
            snap_eq = (len(cp["snaps"]) == N_AT
                       and all(cp["snaps"][i]["turn"] == utr["observables"][i]["turn"]
                               and cp["snaps"][i]["year"] == utr["observables"][i]["year"]
                               and cp["snaps"][i]["factions"] == utr["observables"][i]["factions"]
                               for i in range(N_AT)))
            slot = cp.get("slot") or {}
            slot_n = len(slot.get("homed_ids", [])) + len(slot.get("unhomed_ids", []))
            counts_exp = {str(f): dict(Counter(e["kind"] for e in cp["events"]
                                               if e["faction"] == f))
                          for f in range(8)}
            counts_ok = all(
                {str(k): v for k, v in cp["counts"].get(str(f), {}).items() if v}
                == counts_exp[str(f)] for f in range(8))
            ok = (r["rc_cp"] == 0 and cp["schema"] == SCHEMA and cp["at"] == N_AT
                  and cp["next_round"] == N_AT and cp["mode"] == mode
                  and cp["seed"] == SEED and cp["turns"] == TURNS
                  and cp["sav_sha16"] == PINS["sav"]
                  and cp["engine"] == {"year": 2150 + N_AT, "cur": 3, "tf": 0, "human": 3}
                  and row_eq and fac_eq and snap_eq and cp["events"] == ev_pre
                  and counts_ok
                  and o["n_bases"] == 22 and o["units_ours"] == 3
                  and len(cp["events"]) == 140 and slot_n == 3
                  and slot_n == trow["factions"]["3"]["units"] == o["units_ours"]
                  and (cp["expansion"] or {}).get("installed") is True)
            g1_ok = g1_ok and ok
            g1_d.append("%s: at %d year %d nb %d uo %d events %d slot %d"
                        % (mode, cp["at"], cp["engine"]["year"], o["n_bases"],
                           o["units_ours"], len(cp["events"]), slot_n))
        say("")
        say("G1  live state @N: %s" % "; ".join(g1_d))
        gate("G1 live state at turn N", g1_ok,
             "both modes: checkpoint at turn %d has schema/at/next_round/mode/seed/turns/"
             "sav sha16, snaps length %d matching the uninterrupted prefix rows, world "
             "factions/energy/queues == uninterrupted turn-%d observables, events == prefix, "
             "counts == event-kind tallies per faction, live literals nb 22 uo 3 events 140 "
             "slot 3, engine year 2150+%d cur 3 tf 0, slot ids == human units; %s"
             % (N_AT, N_AT, N_AT, N_AT, "; ".join(g1_d)))

        # ---------------- G2: resume byte-identical through turn 50 ----------------
        g2_ok, g2_d = True, []
        for mode in MODES:
            r = runs[mode]
            ok = (r["rc_r"] == 0 and r["rc_u"] == 0 and r["du"] == TRACE_DIGEST_PIN[mode]
                  and r["dr1"] == r["du"] and r["dr2"] == r["du"]
                  and r["r_blob"] == r["u_blob"] and r["r2_blob"] == r["u_blob"]
                  and r["r"] == r["u"]
                  and r["nt1"] == TURNS and r["nt2"] == TURNS
                  and len(r["r"]["observables"]) == TURNS
                  and len(r["r"]["events"]) == len(r["u"]["events"])
                  and r["r"]["final"] == r["u"]["final"])
            g2_ok = g2_ok and ok
            g2_d.append("%s u %s r %s/%s turns %s" % (mode, r["du"], r["dr1"],
                                                      r["dr2"], r["nt1"]))
        say("")
        say("G2  resumed digest == uninterrupted: %s" % "; ".join(g2_d))
        gate("G2 resume byte-identical", g2_ok,
             "resumed 50-turn trace digest and blob equal the uninterrupted run for both "
             "modes, twice (%s); 50 observables, events and final equal"
             % "; ".join(g2_d))

        # ---------------- G3: TIER A on the resumed trace ----------------
        gobs = soplay.golden_obs(soplay.load_golden(soplay.GOLDEN))
        g3_ok, g3_d = True, []
        for mode in MODES:
            r = runs[mode]
            tr = r["r"]
            obs = _obs_from_trace(tr)
            sc, div = soplay.score(obs, gobs)
            lead = all(obs[i][f] == gobs[i][f] for i in range(30) for f in soplay.FIELDS)
            nb = [o["n_bases"] for o in obs[:30]]
            uo = [o["units_ours"] for o in obs[:30]]
            yrs = [o["year"] for o in obs[:30]]
            pin = soplay.SCORE_NEW if mode == "new" else soplay.SCORE_SAV
            ev = tr["events"]
            h = tr["start"]["own_player"]
            comp = [e["turn"] for e in ev if e["kind"] == "complete" and e["faction"] == h]
            loss = [e["turn"] for e in ev if e["kind"] == "loss" and e["faction"] == h]
            acct = all(
                tr["final"]["n_bases"] - tr["start"]["n_bases"]
                == sum(1 for e in ev if e["kind"] == "found")
                - sum(1 for e in ev if e["kind"] == "destroy")
                and tr["final"]["n_units"] - tr["start"]["n_units"]
                == sum(1 for e in ev if e["kind"] == "complete")
                - sum(1 for e in ev if e["kind"] == "loss")
                for _ in [0])
            ok = (tr["schema"] == "smac-sim-state/2" and sc == pin == 30 and div is None
                  and lead and nb == soplay.GOLDEN_NB and uo == soplay.GOLDEN_UO
                  and yrs == list(range(2151, 2181)) and len(obs) == TURNS
                  and tr["final"]["year"] == 2200 and acct
                  and comp == [23, 28, 32, 37, 41, 46] and loss == [17, 18, 19]
                  and [e for e in tr["events"] if e["turn"] < N_AT] == r["cp"]["events"])
            g3_ok = g3_ok and ok
            g3_d.append("%s score %d div %s nb/uo 30/30 comp %s loss %s"
                        % (mode, sc, div, comp, loss))
        say("")
        say("G3  TIER A on resumed trace: %s" % "; ".join(g3_d))
        gate("G3 Tier A resumed trace", g3_ok,
             "both modes: resumed trace schema smac-sim-state/2, SLICE SCORE 30 == "
             "sim.play pin, div None, all 30 recorded turns equal on 4 fields, "
             "n_bases GOLDEN_NB and units_ours GOLDEN_UO 30/30, years 2151..2180, "
             "final year 2200, event accounting exact, human completes [23,28,32,37,41,46] "
             "and losses [17,18,19], prefix events == checkpoint events")

        # ---------------- G4: other N values resume to the same digest ----------------
        g4_ok, g4_d = True, []
        margs = runs["sav"]["margs"]
        du_sav = runs["sav"]["du"]
        for at in N_ALT:
            cp = os.path.join(tmpd, "cp_alt_%d.json" % at)
            rc1, out1 = _run(margs + ["--turns", str(TURNS), "--checkpoint", cp,
                                      "--at", str(at)])
            rt = os.path.join(tmpd, "r_alt_%d.jsonl" % at)
            rc2, out2 = _run(margs + ["--turns", str(TURNS), "--resume", cp], trace=rt)
            dd, nt = _resume_digest(out2)
            c = load_checkpoint(cp)
            ok = (rc1 == 0 and rc2 == 0 and dd == du_sav and nt == TURNS
                  and c["at"] == at and c["next_round"] == at
                  and len(c["snaps"]) == at
                  and c["engine"]["year"] == 2150 + at
                  and open(rt, encoding="utf-8").read() == runs["sav"]["u_blob"])
            g4_ok = g4_ok and ok
            g4_d.append("at %d -> %s (year %d, snaps %d)" % (at, dd, c["engine"]["year"],
                                                             len(c["snaps"])))
        say("")
        say("G4  alt checkpoint N (sav): %s" % "; ".join(g4_d))
        gate("G4 other N splice", g4_ok,
             "checkpoint at N=1 and N=45 then resume to the same sav 50-turn digest %s "
             "and blob; each checkpoint at/next_round/N snaps/year 2150+N; %s"
             % (du_sav, "; ".join(g4_d)))

        # ---------------- G5: negative controls on checkpoint tamper ----------------
        cp_sav = runs["sav"]["cp_path"]
        base_cp = load_checkpoint(cp_sav)

        def _write_cp(path, obj):
            blob = json.dumps(obj, sort_keys=True, separators=(",", ":"))
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(blob + "\n")

        noop = os.path.join(tmpd, "cp_noop.json")
        _write_cp(noop, base_cp)
        rn = os.path.join(tmpd, "r_noop.jsonl")
        rcn, outn = _run(margs + ["--turns", str(TURNS), "--resume", noop], trace=rn)
        dn, ntn = _resume_digest(outn)
        noop_ok = rcn == 0 and dn == du_sav and open(rn, encoding="utf-8").read() == runs["sav"]["u_blob"]

        eps = os.path.join(tmpd, "cp_e.json")
        ce = load_checkpoint(cp_sav)
        ce["world"]["energy"][0] += 1
        _write_cp(eps, ce)
        re_ = os.path.join(tmpd, "r_e.jsonl")
        rce, oute = _run(margs + ["--turns", str(TURNS), "--resume", eps], trace=re_)
        de, nte = _resume_digest(oute)
        e_ok = rce == 0 and de is not None and de != du_sav and nte == TURNS

        sps = os.path.join(tmpd, "cp_s.json")
        cs = load_checkpoint(cp_sav)
        cs["snaps"][0]["factions"]["0"]["energy"] += 1
        _write_cp(sps, cs)
        rs_ = os.path.join(tmpd, "r_s.jsonl")
        rcs, outs = _run(margs + ["--turns", str(TURNS), "--resume", sps], trace=rs_)
        ds, nts = _resume_digest(outs)
        s_ok = rcs == 0 and ds is not None and ds != du_sav and nts == TURNS

        bss = os.path.join(tmpd, "cp_bs.json")
        cbz = load_checkpoint(cp_sav)
        ai_i = next(i for i, b in enumerate(cbz["world"]["bases"])
                    if b["owner"] != cbz["engine"]["human"])
        cbz["world"]["bases"][ai_i]["storage"] += 100
        _write_cp(bss, cbz)
        rbs, outbs = _run(margs + ["--turns", str(TURNS), "--resume", bss])
        dbs, ntbs = _resume_digest(outbs)
        bs_ok = rbs == 0 and dbs is not None and dbs != du_sav and ntbs == TURNS

        bps = os.path.join(tmpd, "cp_bad_schema.json")
        cb = load_checkpoint(cp_sav)
        cb["schema"] = "bogus/0"
        _write_cp(bps, cb)
        rcb, outb = _run(margs + ["--turns", str(TURNS), "--resume", bps])
        b_ok = rcb != 0

        rcm, outc = _run(["--new", "--seed", str(SEED), "--turns", str(TURNS),
                          "--resume", cp_sav])
        m_ok = rcm != 0

        rct, outt = _run(margs + ["--turns", str(TURNS - 1), "--resume", cp_sav])
        t_ok = rct != 0
        rco, outo = _run(margs + ["--turns", str(TURNS), "--resume", cp_sav,
                                  "--orders-file", os.devnull])
        o_ok = rco != 0

        shps = os.path.join(tmpd, "cp_bad_sha.json")
        ch = load_checkpoint(cp_sav)
        ch["sav_sha16"] = "0" * 16
        _write_cp(shps, ch)
        rch, outh = _run(margs + ["--turns", str(TURNS), "--resume", shps])
        h_ok = rch != 0

        g5_ok = noop_ok and e_ok and s_ok and bs_ok and b_ok and m_ok and h_ok and t_ok and o_ok
        say("")
        say("G5  negative controls: noop %s == %s | energy+1 %s != %s | snap+1 %s != %s | "
            "storage+100 %s != %s | schema rc %d | mode rc %d | savsha rc %d | turns rc %d | "
            "orders+ckpt rc %d"
            % (dn, du_sav, de, du_sav, ds, du_sav, dbs, du_sav, rcb, rcm, rch, rct, rco))
        gate("G5 tamper controls", g5_ok,
             "re-serialized unchanged checkpoint NO-OP resumes to the uninterrupted digest "
             "%s with identical blob; world energy[0]+1 resumes to %s != %s; prefix snapshot "
             "energy+1 resumes to %s != %s; AI base storage+100 resumes to %s != %s; malformed "
             "schema rc %d, wrong mode rc %d, wrong sav sha16 rc %d, wrong turn target rc %d, "
             "orders+checkpoint rc %d all rejected"
             % (dn, de, du_sav, ds, du_sav, dbs, du_sav, rcb, rcm, rch, rct, rco))

        # ---------------- G6: determinism of the checkpoint cycle ----------------
        cp2 = os.path.join(tmpd, "cp_sav_2.json")
        rc1, _o1 = _run(margs + ["--turns", str(TURNS), "--checkpoint", cp2,
                                 "--at", str(N_AT)])
        sha2 = sha16_file(cp2)
        rs2 = os.path.join(tmpd, "r_sav_2.jsonl")
        rc2, out2 = _run(margs + ["--turns", str(TURNS), "--resume", cp2], trace=rs2)
        d2, nt2 = _resume_digest(out2)
        g6_ok = (rc1 == 0 and rc2 == 0
                 and runs["sav"]["cp_sha"] == "9815f0206c5f0a52"
                 and sha2 == runs["sav"]["cp_sha"]
                 and d2 == runs["sav"]["du"] and nt2 == TURNS
                 and open(rs2, encoding="utf-8").read() == runs["sav"]["u_blob"]
                 and runs["sav"]["r_blob"] == runs["sav"]["r2_blob"]
                 and runs["new"]["r_blob"] == runs["new"]["r2_blob"]
                 and runs["sav"]["dr1"] == runs["sav"]["dr2"]
                 and runs["new"]["dr1"] == runs["new"]["dr2"])
        say("")
        say("G6  determinism: checkpoint payload sha %s == %s; second resume digest %s == %s; "
            "resume blobs new/sav x2 identical"
            % (runs["sav"]["cp_sha"], sha2, d2, runs["sav"]["du"]))
        gate("G6 determinism", g6_ok,
             "the checkpoint payload sha256[:16] is pinned to 9815f0206c5f0a52 and two "
             "independent writes give %s; second resume digest %s == %s and blob == "
             "uninterrupted; both modes' two resume blobs and digests identical"
             % (runs["sav"]["cp_sha"], d2, runs["sav"]["du"]))

    n_ok = sum(1 for _n, ok in gates if ok)
    n_all = len(gates)
    if n_ok != n_all:
        bad = [n for n, ok in gates if not ok]
        say("FAIL B75: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc = 1
    else:
        dig = runs["new"]["dr1"]
        say("PASS B75: %d/%d gates  digest %s" % (n_ok, n_all, dig))
        rc = 0
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
    return rc


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.checkpoint")
    ap.add_argument("--out", default=EVID)
    args = ap.parse_args(argv)
    return accept(out_path=args.out)


if __name__ == "__main__":
    sys.exit(main())


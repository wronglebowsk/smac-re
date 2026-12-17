"""sim.playlawcore - rung B118 (slice P74): honest-score re-measure with the B111 timing law.

The schedule is derived from the P58 captured production state two independent ways:
  * schedule_from_prod(text)  - parse evidence/p58_prod.txt (pin 9e0f1a60694070c7) through
    the B113 calendar model (sim.calendarcore.parse_prod + events + owner-transfer tuples);
  * schedule_from_snaps(text) - an INDEPENDENT second implementation: parse the raw 574
    BASESNAP rows of evidence/p58_gdb_a.log and diff consecutive boundary years.
PlayLawExpansion(schedule) is a drop-in sim.ai.simulate expansion that applies the derived
founders / destroys / owner transfers to the live loop and records the per-round base count.
Zero box, /proc, gdb or game-binary load: pure text reads + the existing sim loop.
"""
import hashlib
import json
import os
import re
import tempfile
from collections import Counter

from . import ai as soai
from . import calendarcore as cc
from . import humanparity as sohp
from . import newgame as sonew
from . import play as sop

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD = os.path.join(ROOT, "evidence", "p58_prod.txt")
GDB_A = os.path.join(ROOT, "evidence", "p58_gdb_a.log")
GDB_B = os.path.join(ROOT, "evidence", "p58_gdb_b.log")
FORCED30 = os.path.join(ROOT, "evidence", "trace_b82a.jsonl")
FORCED30B = os.path.join(ROOT, "evidence", "trace_b82b.jsonl")
FORCED50 = os.path.join(ROOT, "evidence", "trace_b88a.jsonl")
FORCED50B = os.path.join(ROOT, "evidence", "trace_b88b.jsonl")
GOLDEN = sop.GOLDEN
SAV = sop.DEFAULT_SAV
SCHEMA = "smac-playlaw/1"
MODES = ("new", "sav")
TURNS30, TURNS50 = 30, 50

PINS = {
    "p58_prod": "9e0f1a60694070c7", "gdb_a": "fcbec079caa07052",
    "gdb_b": "be82c7d23cdbb472", "forced30": "e4bf6767cc3168ec",
    "forced30b": "f31ddcfcd3f649be", "forced50": "53605b446190f342",
    "forced50b": "812c486a6280db34", "m289": "0af0c4bdce180038",
    "sav": "74d0f44ab9b9290b",
}
TRACE_PATHS = {"p58_prod": PROD, "gdb_a": GDB_A, "gdb_b": GDB_B,
               "forced30": FORCED30, "forced30b": FORCED30B,
               "forced50": FORCED50, "forced50b": FORCED50B,
               "m289": GOLDEN, "sav": SAV}
PRIMARY_DIGESTS = {"new": "60350ca38ad13e3d", "sav": "dc80dd91bdec42ad"}
SCORE_LITERALS = (30, 30)
B94_SCORES = {"forced30": 3, "forced50": 3}
SCORE_FORCED30 = 9
SCORE_FORCED50 = 9
FIRST_DIV = {"turn": 10, "field": "units_ours", "sim": 6, "golden": 7}
DELTA_VS_B94 = {"forced30": 6, "forced50": 6}
NB_DIV_TURN = {"turn": 15, "sim": 19, "golden": 18}
EXPECTED_SCHED = {
    "founders": [[12, 6, 20, 48, 18], [16, 1, 48, 26, 18], [19, 1, 43, 25, 19],
                 [25, 5, 27, 25, 20], [29, 1, 46, 30, 21]],
    "destroys": [[15, 5, 16, 4]],
    "transfers": [[5, 1, 2, 15, 11], [13, 1, 2, 20, 10], [16, 5, 2, 12, 6],
                  [23, 5, 2, 4, 4]],
}
SCHED_DIGEST = "0089f51b505692a3"
DIGEST_PIN = "cf5dea41c46b64a5"
BLOB_PIN = 2427
START_ROSTER_PIN = "860fb632e50c1386"
SNAP_RE = re.compile(
    r"^BASESNAP y=(\d+) r=(-?\d+) i=(\d+) owner=(\d+) pop=(\d+) x=(\d+) "
    r"y2=(\d+) head=(-?\d+) min=(-?\d+)$")


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str)


def digest16(obj):
    return sha16_text(canon(obj))


def sha16_text(data):
    return hashlib.sha256(data.encode()).hexdigest()[:16]


def parse_snaps(text):
    """Independent BASESNAP reader: year -> {tile: (snapshot index, owner)}."""
    snap = {}
    for ln in text.splitlines():
        m = SNAP_RE.match(ln.strip())
        if not m:
            continue
        y = int(m.group(1))
        tile = (int(m.group(6)), int(m.group(7)))
        if tile in snap.setdefault(y, {}):
            raise ValueError("duplicate BASESNAP tile %s at year %d" % (tile, y))
        snap[y][tile] = (int(m.group(3)), int(m.group(4)))
    return snap


def schedule_from_snaps(text):
    """INDEPENDENT second implementation: diff consecutive boundary snapshots."""
    snaps = parse_snaps(text)
    years = sorted(snaps)
    founders, destroys, transfers = [], [], []
    for y0, y1 in zip(years, years[1:]):
        prev, cur = snaps[y0], snaps[y1]
        live = y1 - 2151
        for t in sorted(cur):
            idx, owner = cur[t]
            if t not in prev:
                founders.append([live, owner, t[0], t[1], idx])
            elif prev[t][1] != owner:
                if prev[t][0] == idx:
                    transfers.append([live, prev[t][1], owner, t[0], t[1]])
                else:
                    destroys.append([live, prev[t][1], t[0], t[1]])
                    founders.append([live, owner, t[0], t[1], idx])
        for t in sorted(prev):
            if t not in cur:
                destroys.append([live, prev[t][1], t[0], t[1]])
    return {"founders": sorted(founders), "destroys": sorted(destroys),
            "transfers": sorted(transfers)}


def schedule_from_prod(text):
    """Primary path: the B113 calendar model over the pinned P58 text."""
    parsed = cc.parse_prod(text)
    ev = cc.events(parsed)
    founders = [[f["live_turn"], f["owner"], f["tile"][0], f["tile"][1], f["result"]]
                for f in ev["founders"]]
    destroys = []
    if ev["destroy"] is not None:
        d = ev["destroy"]
        destroys.append([d["live_turn"], d["owner"], d["tile"][0], d["tile"][1]])
    transfers = [[yr - 2151, src, dst, x, y]
                 for yr, x, y, src, dst in parsed["footer"].get("owner_transfers", [])]
    return {"founders": sorted(founders), "destroys": sorted(destroys),
            "transfers": sorted(transfers)}


def sched_digest(sched):
    return digest16(sched)


def trace_delta_turns(path):
    """Raw change turns of a recorded trace's n_bases column (anti-copy reference)."""
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    inc, dec = [], []
    for r in rows[1:]:
        a = r["state_before"]["n_bases"]
        b = r["state_after"]["n_bases"]
        if b > a:
            inc.append(int(r["turn"]))
        elif b < a:
            dec.append(int(r["turn"]))
    return {"founders": inc, "destroys": dec}


def sched_turns(sched):
    return {"founders": sorted(int(f[0]) for f in sched["founders"]),
            "destroys": sorted(int(d[0]) for d in sched["destroys"])}


def roster_events(before, after):
    """Independent event derivation from live world base rosters (before -> after)."""
    b = {(x, y): o for x, y, o in before}
    a = {(x, y): o for x, y, o in after}
    out = []
    for t in sorted(a):
        if t not in b:
            out.append(("found", a[t], t[0], t[1], None))
        elif b[t] != a[t]:
            out.append(("transfer", a[t], t[0], t[1], b[t]))
    for t in sorted(b):
        if t not in a:
            out.append(("destroy", b[t], t[0], t[1], None))
    return sorted(out)


class PlayLawExpansion:
    """Apply the derived founders / destroys / owner transfers to the live loop."""

    def __init__(self, sched):
        self.founders = [tuple(f) for f in sched["founders"]]
        self.destroys = [tuple(d) for d in sched["destroys"]]
        self.transfers = [tuple(t) for t in sched["transfers"]]
        self.series = []
        self.events = []
        self.calls = Counter()

    def apply_round(self, w, rnd, events, counts):
        occ = w.occupants()
        for live, owner, x, y, result in self.founders:
            if live != rnd:
                continue
            legal = (0 <= x < w.W and 0 <= y < w.H and (x, y) not in occ)
            ev = {"turn": rnd, "faction": owner, "kind": "found", "x": x, "y": y,
                  "esi": result, "source": "p58_snapshot", "legal": bool(legal),
                  "count_before": len(w.bases)}
            events.append(ev)
            self.events.append(ev)
            w.bases.append(w.new_base(owner, x, y))
            occ.add((x, y))
            counts[owner]["found"] += 1
            self.calls["found"] += 1
        for live, src, dst, x, y in self.transfers:
            if live != rnd:
                continue
            for b in w.bases:
                if b["x"] == x and b["y"] == y and b["owner"] == src:
                    b["owner"] = dst
                    ev = {"turn": rnd, "faction": dst, "kind": "transfer", "x": x,
                          "y": y, "from": src, "source": "p58_snapshot"}
                    events.append(ev)
                    self.events.append(ev)
                    counts[dst]["transfer"] += 1
                    self.calls["transfer"] += 1
        for live, owner, x, y in self.destroys:
            if live != rnd:
                continue
            hit = [b for b in w.bases if b["x"] == x and b["y"] == y
                   and b["owner"] == owner]
            for b in hit:
                w.bases.remove(b)
                occ.discard((x, y))
            if hit:
                ev = {"turn": rnd, "faction": owner, "kind": "destroy", "x": x,
                      "y": y, "source": "p58_snapshot", "n_removed": len(hit)}
                events.append(ev)
                self.events.append(ev)
                counts[owner]["destroy"] += len(hit)
                self.calls["destroy"] += len(hit)
        self.series.append(len(w.bases))


def load_forced(path):
    """Recorded forced-seed trace -> rows + B45 comparator observables."""
    raw = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    if not raw or raw[0].get("type") != "start":
        raise ValueError("not a recorded start trace: %s" % path)
    obs = []
    for r in raw[1:]:
        sa = r["state_after"]
        obs.append({"turn": r["turn"], "year": r["year_after"],
                    "n_bases": sa["n_bases"], "bases_ours": sa["bases_ours"],
                    "units_ours": sa["units_ours"]})
    return {"hdr": raw[0], "rows": raw[1:], "obs": obs,
            "nb": [o["n_bases"] for o in obs]}


def run_mode(mode, turns, sched):
    """Play the loop in one mode with the law schedule applied.

    Independent observers: hooks.round_start snapshots the live world base roster BEFORE
    the expansion each round; on_round snapshots it AFTER the round.  Their diff is a
    second, expansion-independent record of which bases were added/removed/re-owned.
    """
    exp = PlayLawExpansion(sched)
    snaps = []
    before, after = [], []
    hooks = {"round_start": lambda w, rnd, events, counts: before.append(
        sorted((b["x"], b["y"], b["owner"]) for b in w.bases))}

    def on_round(w, eng, rnd, counts, events, econ_log, research_log,
                 expansion, slot_hook):
        after.append(sorted((b["x"], b["y"], b["owner"]) for b in w.bases))

    if mode == "new":
        img = sonew.start_image(sonew.DEFAULTS)
        img_sha = hashlib.sha256(img).hexdigest()[:16]
        with tempfile.TemporaryDirectory(prefix="b118_") as tmpd:
            p = os.path.join(tmpd, "b118_newgame.SAV")
            with open(p, "wb") as fh:
                fh.write(img)
            slot = sohp.human_model(p)
            res = soai.simulate(p, sop.DEFAULT_MAP, sop.DEFAULT_RULES, turns,
                                snapshots=snaps, expansion=exp, hooks=hooks,
                                slot_hook=slot, on_round=on_round)
    else:
        img_sha = None
        slot = sohp.human_model(SAV)
        res = soai.simulate(SAV, sop.DEFAULT_MAP, sop.DEFAULT_RULES, turns,
                            snapshots=snaps, expansion=exp, hooks=hooks,
                            slot_hook=slot, on_round=on_round)
    w = res["world"]
    for s in snaps:
        s["human"] = w.sv.own_player
    obs = sop.trace_obs(snaps)
    start_sha = digest16(before[0]) if before else None
    trace = {"schema": sop.SCHEMA, "mode": mode, "turns": turns,
             "expansion": "p58-timing-law", "observables": snaps,
             "events": res["events"],
             "start": {"year": w.sv.year, "n_bases": w.sv.n_bases,
                       "own_player": w.sv.own_player}}
    blob = canon(trace)
    return {"mode": mode, "turns": turns, "snaps": snaps, "obs": obs, "exp": exp,
            "series": list(exp.series), "events": list(exp.events),
            "calls": dict(exp.calls), "img_sha": img_sha,
            "rosters_before": before, "rosters_after": after,
            "start_roster_sha": start_sha,
            "start_year": w.sv.year, "start_nb": w.sv.n_bases,
            "start_own": w.sv.own_player, "digest": sha16_text(blob)}


def score_obs(sim_obs, gold_obs):
    """Direct B45 comparator call (binding for the G4 score mutant)."""
    return sop.score(sim_obs, gold_obs, fields=sop.FIELDS)


def snap_nb(snaps):
    return [sum(s["factions"][str(f)]["bases"] for f in range(8)) for s in snaps]


def first_nb_div(series, gold_nb):
    for i in range(min(len(series), len(gold_nb))):
        if series[i] != gold_nb[i]:
            return {"turn": i + 1, "sim": series[i], "golden": gold_nb[i]}
    return None


def regression():
    """B45/B66 m289 primary scoreboard re-measured in both modes."""
    out = {}
    for mode in MODES:
        r = sop.play(mode, turns=TURNS30)
        obs = sop.trace_obs(r["snaps"])
        g = sop.load_golden(sop.GOLDEN)
        sc, dv = sop.score(obs, sop.golden_obs(g))
        out[mode] = {"score": sc, "div": dv, "digest": r["digest"],
                     "nb": [o["n_bases"] for o in obs]}
    out["literals"] = (sop.SCORE_NEW, sop.SCORE_SAV)
    out["golden_nb"] = list(sop.GOLDEN_NB)
    return out


def write_primary_scores(src_paths=None):
    """Static guard: the B118 modules never assign the primary scoreboard pins."""
    import re as _re
    here = os.path.dirname(os.path.abspath(__file__))
    paths = src_paths or [os.path.join(here, "playlaw.py"),
                          os.path.join(here, "playlawcore.py")]
    hits = 0
    for p in paths:
        src = open(p, encoding="utf-8").read()
        hits += len(_re.findall(r"\bSCORE_(?:NEW|SAV)\s*=(?!=)", src))
    return hits


def digest_of(table):
    blob = canon(table)
    return sha16_text(blob), len(blob)


def build_all():
    """One independent build: pins, both schedule derivations, runs, scores, regression."""
    pins = {k: sha16(TRACE_PATHS[k]) for k in PINS}
    prod_text = open(PROD, encoding="utf-8").read()
    snap_text = open(GDB_A, encoding="utf-8").read()
    sched_prod = schedule_from_prod(prod_text)
    sched_snaps = schedule_from_snaps(snap_text)
    f30, f30b = load_forced(FORCED30), load_forced(FORCED30B)
    f50, f50b = load_forced(FORCED50), load_forced(FORCED50B)
    runs = {}
    for mode in MODES:
        runs[mode] = {"r30": run_mode(mode, TURNS30, sched_prod),
                      "r50": run_mode(mode, TURNS50, sched_prod)}
    scores = {}
    for mode in MODES:
        r30, r50 = runs[mode]["r30"], runs[mode]["r50"]
        s30, d30 = score_obs(r30["obs"], f30["obs"])
        s50, d50 = score_obs(r50["obs"], f50["obs"])
        scores[mode] = {"forced30": {"score": s30, "div": d30},
                        "forced50": {"score": s50, "div": d50}}
    reg = regression()
    table = {
        "schema": SCHEMA,
        "pins": pins,
        "schedule": sched_prod,
        "schedule_digest": sched_digest(sched_prod),
        "runs": {m: {"series30": runs[m]["r30"]["series"],
                     "series50": runs[m]["r50"]["series"],
                     "events30": [[e["turn"], e["faction"], e["kind"], e["x"], e["y"],
                                   e.get("esi"), e.get("from")]
                                  for e in runs[m]["r30"]["events"]],
                     "digest30": runs[m]["r30"]["digest"],
                     "digest50": runs[m]["r50"]["digest"],
                     "img_sha": runs[m]["r30"]["img_sha"],
                     "start_roster_sha": runs[m]["r30"]["start_roster_sha"]} for m in MODES},
        "scores": scores,
        "regression": {"new": {"score": reg["new"]["score"],
                               "digest": reg["new"]["digest"]},
                       "sav": {"score": reg["sav"]["score"],
                               "digest": reg["sav"]["digest"]},
                       "literals": list(reg["literals"])},
    }
    dg, nb = digest_of(table)
    return {"pins": pins, "sched_prod": sched_prod, "sched_snaps": sched_snaps,
            "prod_text": prod_text, "snap_text": snap_text,
            "f30": f30, "f30b": f30b, "f50": f50, "f50b": f50b,
            "runs": runs, "scores": scores, "reg": reg, "table": table,
            "digest": dg, "nbytes": nb}

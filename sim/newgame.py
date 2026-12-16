"""sim.newgame - rung B41 (slice P1): new game from scratch, composed law.

map + start pods -> the founder law for the whole game -> state WRITTEN,
RE-PARSED and PLAYED.  Every leg exists as its own rung; B41 composes them:
B14 scan (sim.podscan.scan_esi) -> B13 dispatch (sim.hubfound.dispatch) ->
B10 founder ledger (sim.basefound.Ledger) -> B8 writer (sim.savewriter
.build_image bases_override) -> B2 re-parse (sim.save.parse) -> B6 play
(sim.headless.simulate).

SCENARIO INPUTS vs LAWS: this repo carries NO recorded brand-new-game trace,
so the start state is the m289 golden's own start (m54b_clean.SAV: 64x64
embedded grid, 18 seed bases over the 7 factions in play, human 3) and the
pods are ONE synthesized 52-B start pod per recorded founder event
(evidence/m289_gdb_raw.log: 7 FOUND ret=0x4ccbe2 + 2 DESTROY, log order).
What this rung MEASURES is the law chain and the composition: the scan argmax
on real grid bytes (own-tile site value > 0 for all 7), the dispatch legality
both ways (own-tile founds; a distant target never founds), strict per-op
accounting (every op's pre-count equals the recorded cnt), which bases the
LIFO compaction kills, the writer/re-parse identity, the m289 post-founding
parity, and headless play of the re-parsed image.

DECLARED UNMODELED (BUILD_SPINE.md B41): procedural planet generation and pod
placement (setup FUN_0059ce10); pods are scenario markers, NOT appended to the
written image's unit array; the 30-turn clock to golden POST year 2180 belongs
to B21; founded-base unit/queue interiors pass through unchanged.
No /proc, no gdb, no Wine, no game binary.  Deterministic: two builds give an
identical report sha and identical written-image sha.
"""
import hashlib
import json
import os
import re
import sys
import tempfile

from . import basefound as sobf
from . import headless as sohead
from . import hubfound as soh
from . import podscan as sops
from . import save as sosave
from . import savewriter as sow

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULTS = {
    "sav": os.path.join(ROOT, "programs", "saves", "m54b_clean.SAV"),
    "log": os.path.join(ROOT, "evidence", "m289_gdb_raw.log"),
    "census": os.path.join(ROOT, "evidence", "m289_founder_vector.txt"),
    "trace": os.path.join(ROOT, "evidence", "trace_m289_20261110_071759.jsonl"),
    "map": os.path.join(ROOT, "programs", "maps", "planet.MP"),
    "rules": os.path.join(ROOT, "data", "alpha.json"),
}
OUT = os.environ.get("B41_OUT") or os.path.join(ROOT, "evidence", "b41_newgame.txt")
TURNS = 5
PINS = {  # sha256[:16] of the recorded inputs (pinned, never assumed)
    "sav": "74d0f44ab9b9290b", "log": "c92c5073f1ba9275",
    "census": "efdd3dd06ed336e9", "trace": "0af0c4bdce180038",
    "rules": "bac04f33eb692085", "map": "24b1a6b018f0aadd",
}


def sha16(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


def census_lines(path):
    txt = open(path).read()
    pre = re.search(r"^PRE : count=(\d+) year=(\d+) cur=(\d+)", txt, re.M)
    post = re.search(r"^POST: count=(\d+)", txt, re.M)
    return ([int(v) for v in pre.groups()] if pre else None,
            int(post.group(1)) if post else None)


def trace_start(path):
    for line in open(path):
        r = json.loads(line)
        if r.get("type") == "start":
            return r["state"]
    raise SystemExit("B41: trace carries no start row")


def start_image(paths):
    """The m289 turn-0 image (B58): the recorded start inputs composed through the B8 writer
    with NO founder ledger applied.  B41's build() composes the POST 23-base end-of-window
    image (the 7 FOUND + 2 DESTROY stream); the trace header state (2150, 18 bases, 1 ours,
    6 units, player 3) is census PRE and the seed save's own parse, so the writer round-trips
    it (identity, sha 74d0f44ab9b9290b)."""
    sv = sosave.parse(paths["sav"])
    return sow.build_image(sv)


def surviving_and_destroyed(events):
    """Walk the recorded op stream with the LIFO compaction law: which
    foundings remain and which the destroys killed (derived, never hardcoded)."""
    stack, gone = [], []
    for e in events:
        if e[0] == "found":
            stack.append((e[2], e[3], e[4]))
        elif stack:
            gone.append(stack.pop())
    return stack, gone


def build(paths):
    out = []
    W = out.append
    sv = sosave.parse(paths["sav"])
    events = soh.events_from_log(paths["log"])
    golden = sops.golden_founds(paths["log"])
    pre_c, post_c = census_lines(paths["census"])
    start = trace_start(paths["trace"])

    W("B41 newgame  sav=%s log=%s census=%s trace=%s map=%s rules=%s"
      % tuple(os.path.basename(paths[k]) for k in
              ("sav", "log", "census", "trace", "map", "rules")))
    W("seed: year %d n_bases %d n_units %d own_player %d size %d B map %dx%d"
      % (sv.year, sv.n_bases, sv.n_units, sv.own_player, sv.size,
         sv.width, sv.height))
    W("census PRE %s POST count %s | trace start year %s n_bases %s cur %s"
      % (pre_c, post_c, start["year"], start["n_bases"], start["cur_player"]))

    # ---- pods: one synthesized 52-B start pod per recorded founder event ----
    pods = [(fac, x, y, cnt, soh.pod_record(fac, x, y))
            for (fac, x, y, cnt) in golden]
    ev_founds = [(e[2], e[3], e[4]) for e in events if e[0] == "found"]
    ev_tie = ev_founds == [(gf, gx, gy) for (gf, gx, gy, _gc) in golden]
    rt = sum(1 for (fac, x, y, cnt, rec) in pods
             if len(rec) == 52 and soh.pod_fields(rec)
             == {"x": x, "y": y, "owner": fac})

    # ---- B14 scan law on the REAL grid bytes (grown occupancy) ----
    g = sops.Grid(sv)
    seed_tiles = {(b["x"], b["y"]) for b in sv.bases}
    occ, scan_ok, vals, scan_res = set(seed_tiles), 0, [], []
    for (fac, x, y, cnt, rec) in pods:
        esi = sops.scan_esi(g, x, y, occ, own_gate=True)
        scan_res.append(esi)
        if esi == 0 and g.val(x, y) > 0:
            scan_ok += 1
        vals.append(g.val(x, y))
        occ.add((x, y))
    occ, ung_lose = set(seed_tiles), []
    for (fac, x, y, cnt, rec) in pods:
        if sops.scan_esi(g, x, y, occ, own_gate=False) != 0:
            ung_lose.append("fac%d(%d,%d)" % (fac, x, y))
        occ.add((x, y))

    # ---- B13 dispatch law, both directions ----
    disp_ok, dist_never, ung_founds_elsewhere = 0, 0, 0
    for (fac, x, y, cnt, rec) in pods:
        if soh.dispatch(rec, None) == ("found", fac, x, y):
            disp_ok += 1
        if (x, y) != soh.FAR_TARGET and \
                soh.dispatch(rec, soh.FAR_TARGET) == ("distant",):
            dist_never += 1
        u = soh.dispatch_ungated(rec, soh.FAR_TARGET)
        if u[:2] == ("found", fac) and tuple(u[2:]) == soh.FAR_TARGET \
                and tuple(u[2:]) != (x, y):
            ung_founds_elsewhere += 1

    # ---- B10 ledger: drive the recorded op stream, strict accounting ----
    led = sobf.from_save(sv)
    rows, peak, all_landed = [], len(led), True
    for e in events:
        pre = len(led)
        if e[0] == "found":
            landed, rec_pre = led.found(e[2], e[3], e[4]), e[5]
        else:
            landed, rec_pre = led.destroy(len(led) - 1) is not None, e[1]
        rows.append((e[0], rec_pre, pre, landed, len(led)))
        all_landed = all_landed and landed
        peak = max(peak, len(led))
    acct = sum(1 for (_k, rp, p, _l, _n) in rows if rp == p)

    # ---- B8 write + B2 re-parse + B6 play (7 founders' factions, TURNS) ----
    img = sow.build_image(sv, bases_override=led.records)
    with tempfile.TemporaryDirectory(prefix="b41_") as tmpd:
        p_img = os.path.join(tmpd, "b41_newgame.SAV")
        with open(p_img, "wb") as fh:
            fh.write(img)
        sv2, eng2, state, _blob = sohead.simulate(p_img, paths["map"],
                                                  paths["rules"], TURNS)
        vgates = sohead.validate(sv2, eng2, state, TURNS)
    led2 = sobf.from_save(sv2)
    grown2 = [(r["fac"], r["x"], r["y"]) for r in led2.records[sv.n_bases:]]
    surv, gone = surviving_and_destroyed(events)
    present = {(r["x"], r["y"]) for r in led2.records}
    present3 = {(r["fac"], r["x"], r["y"]) for r in led2.records}
    owners2 = sorted({r["fac"] for r in led2.records})
    owners_seed = sorted({b["fac"] for b in sv.bases})
    reload_eq = [dict(r) for r in led2.records] == [dict(r) for r in led.records]
    grew = len(img) - sv.size == (len(led) - sv.n_bases) * sosave.BASE_LEN
    tail_ok = img[sv.bases_off + sosave.BASE_LEN * len(led):] == \
        sv.data[sv.bases_off + sosave.BASE_LEN * sv.n_bases:]

    W("")
    W("== pods -> scan (B14) -> dispatch (B13): pod fields/scan/dispatch per pod ==")
    W("  fac   x   y  rec_len  fields_back  esi  val  dispatch      distant")
    for i, (fac, x, y, cnt, rec) in enumerate(pods):
        f = soh.pod_fields(rec)
        W("%4d %3d %3d %8d %12s %4s %4d  %-12s  %s"
          % (fac, x, y, len(rec),
             f == {"x": x, "y": y, "owner": fac},
             scan_res[i], g.val(x, y),
             soh.dispatch(rec, None)[0],
             soh.dispatch(rec, soh.FAR_TARGET)[0]))
    W("round-trip %d/7 | self-argmax+val>0 %d/7 (site vals %s) | "
      "ungated-scan rival loses %s" % (rt, scan_ok, vals, ung_lose))
    W("gated founds own tile %d/7 | distant never founds %d/7 | "
      "ungated rival would found AT TARGET (not own tile) %d/7"
      % (disp_ok, dist_never, ung_founds_elsewhere))
    W("")
    W("== B10 ledger over the recorded op stream (log order) ==")
    W("  i kind     rec_pre  model_pre  post  landed")
    for i, (k, rp, p, l, n) in enumerate(rows):
        W("%3d %-8s %8d %10d %5d %7s" % (i, k, rp, p, n, l))
    W("pre-count rows match record %d/%d | every op landed: %s | peak %d "
      "end %d" % (acct, len(rows), all_landed, peak, len(led)))
    W("surviving recorded foundings %d: %s" % (len(surv), surv))
    W("destroyed by LIFO compaction %d: %s" % (len(gone), gone))
    W("")
    W("== B8 write -> B2 re-parse -> B6 play ==")
    W("written %d B (grew exactly %d records x %d B: %s; tail identical: %s)"
      % (len(img), len(led) - sv.n_bases, sosave.BASE_LEN, grew, tail_ok))
    W("re-parsed: year %d n_bases %d; records identical: %s"
      % (sv2.year, sv2.n_bases, reload_eq))
    W("grown slots after re-parse %s == recorded survivors: %s"
      % (grown2, sorted(grown2) == sorted(surv)))
    W("destroyed tiles still present? %s | owners after founding %s (%d factions"
      ", seed owners %s: %s)" % ([(_fc, _x, _y) and (_x, _y) in present
                                  for (_fc, _x, _y) in gone],
                                 owners2, len(owners2), owners_seed,
                                 owners2 == owners_seed))
    W("headless %d turns: year %d -> %d; B6 validate %s"
      % (TURNS, sv2.year, eng2.year,
         [(n, o) for (n, o, _d) in vgates]))
    table = "\n".join(out) + "\n"
    digest = hashlib.sha256(table.encode()).hexdigest()
    return {"sv": sv, "sv2": sv2, "eng2": eng2, "led": led, "led2": led2,
            "img": img, "state": state, "vgates": vgates, "start": start,
            "pre_c": pre_c, "post_c": post_c, "events": events, "golden": golden,
            "rt": rt, "scan_ok": scan_ok, "ung_lose": ung_lose, "disp_ok": disp_ok,
            "dist_never": dist_never, "ung_founds_elsewhere": ung_founds_elsewhere,
            "acct": acct, "n_ops": len(rows), "all_landed": all_landed,
            "peak": peak, "surv": surv, "gone": gone, "grown2": grown2,
            "present": present, "present3": present3, "ev_tie": ev_tie,
            "owners2": owners2, "owners_seed": owners_seed,
            "reload_eq": reload_eq, "grew": grew, "tail_ok": tail_ok,
            "table": table, "digest": digest,
            "img_sha": hashlib.sha256(img).hexdigest()}


def acceptance(paths, results):
    f = build(paths)
    a = results.append
    pins_bad = [k for k in PINS if sha16(paths[k]) != PINS[k]]
    a(("G0 pins: all %d recorded inputs sha256[:16]-pinned (mismatches %s)"
       % (len(PINS), pins_bad), not pins_bad))
    a(("G1 seed == the golden's start: save (count,year,cur)=(%d,%d,%d) == census "
       "PRE %s; trace start year %d n_bases %d"
       % (f["sv"].n_bases, f["sv"].year, f["sv"].own_player,
          f["pre_c"], f["start"]["year"], f["start"]["n_bases"]),
       [f["sv"].n_bases, f["sv"].year, f["sv"].own_player] == f["pre_c"]
       and [f["sv"].year, f["sv"].n_bases] ==
       [f["start"]["year"], f["start"]["n_bases"]]))
    a(("G2 pod round-trip: 52-B records, x/y/owner read back FROM THE RECORD "
       "%d/7; events' FOUND rows == golden tuples: %s" % (f["rt"], f["ev_tie"]),
       f["rt"] == 7 and f["ev_tie"]))
    a(("G3 scan law (B14) on real grid bytes: self-argmax esi==0 with own site "
       "value > 0 %d/7; ungated rival loses %s" % (f["scan_ok"], f["ung_lose"]),
       f["scan_ok"] == 7 and f["ung_lose"] == ["fac1(27,29)"]))
    a(("G4 dispatch law (B13) both ways: gated founds own tile %d/7 == golden "
       "tuples, distant rival never founds %d/7, ungated would found AT TARGET "
       "%d/7" % (f["disp_ok"], f["dist_never"], f["ung_founds_elsewhere"]),
       f["disp_ok"] == 7 and f["dist_never"] == 7 and f["ung_founds_elsewhere"] == 7))
    a(("G5 strict accounting: every op's pre-count equals the recorded cnt "
       "%d/%d, every op landed: %s, peak %d, end %d == census POST %s"
       % (f["acct"], f["n_ops"], f["all_landed"], f["peak"],
          len(f["led"]), f["post_c"]),
       f["acct"] == f["n_ops"] == 9 and f["all_landed"] and f["peak"] == 24
       and len(f["led"]) == f["post_c"] == 23))
    a(("G6 write -> re-parse identity: image grew exactly 5 x 304 B (%s), tail "
       "identical (%s), re-parses n_bases %d, records equal %d/%d"
       % (f["grew"], f["tail_ok"], f["sv2"].n_bases, len(f["led2"]),
          len(f["led"])),
       f["grew"] and f["tail_ok"] and f["sv2"].n_bases == len(f["led"]) == 23
       and f["reload_eq"]))
    a(("G7 m289 post-founding parity: re-parsed count == census POST %d; grown "
       "slots == the %d surviving foundings; the %d LIFO-destroyed tiles absent "
       "%s; owners %s == the %d factions in play"
       % (f["post_c"], len(f["surv"]), len(f["gone"]),
          [not any((x, y) in f["present"] for (_fc, x, y) in [t])
           for t in f["gone"]], f["owners2"], len(f["owners2"])),
       f["sv2"].n_bases == f["post_c"] == 23
       and sorted(f["grown2"]) == sorted(f["surv"]) and len(f["surv"]) == 5
       and len(f["gone"]) == 2
       and all(t not in f["present3"] for t in f["gone"])
       and f["owners2"] == f["owners_seed"] and len(f["owners2"]) == 7))
    vg = {n: o for (n, o, _d) in f["vgates"]}
    a(("G8 B6 plays the re-parsed image: %d turns year %d -> %d, validate %s, "
       "economy %d factions x %d rounds"
       % (TURNS, f["sv2"].year, f["eng2"].year, sorted(vg.values()),
          len(f["owners2"]), TURNS),
       TURNS == 5 and all(vg.values()) and len(vg) == 4
       and f["eng2"].year - f["sv2"].year == TURNS
       and len(f["state"]["history"]) == TURNS
       and all(len(econ) == 7 for econ in
               ({e["faction"] for e in h["economy"]}
                for h in f["state"]["history"]))))
    g = build(paths)
    a(("G9 determinism: two builds, report digest %s == %s and written-image sha "
       "%s == %s" % (f["digest"][:16], g["digest"][:16],
                     f["img_sha"][:16], g["img_sha"][:16]),
       g["digest"] == f["digest"] and g["img_sha"] == f["img_sha"]))
    f["digest2"], f["img_sha2"] = g["digest"], g["img_sha"]
    return f


def main(argv=None):
    results = []
    f = acceptance(DEFAULTS, results)
    print(f["table"], end="")
    for name, ok in results:
        print(("  ok   " if ok else "  BAD  ") + name)
    bad = [n for n, ok in results if not ok]
    if bad:
        print("FAIL B41: %d/%d gates failed: %s"
              % (len(bad), len(results), "; ".join(bad)))
        return 1
    line = "PASS B41: %d/%d gates  digest %s" % (len(results), len(results),
                                                 f["digest"][:16])
    print(line)
    with open(OUT, "w") as fh:
        fh.write(f["table"])
        for name, ok in results:
            fh.write("  ok   " + name + "\n")
        fh.write("digest %s / %s (two in-process builds; image sha %s / %s)\n"
                 % (f["digest"][:16], f["digest2"][:16],
                    f["img_sha"][:16], f["img_sha2"][:16]))
        fh.write(line + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

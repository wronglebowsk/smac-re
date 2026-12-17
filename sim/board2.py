"""sim.board2 - rung B91 (slice P49): campaign board v2 (BUILD_SPINE.md B91).

One command prints every pinned golden side-by-side - m289 30t, trace_b70_50t 50t, the two
B82 forced-seed 30t traces - with sim's exact score per mode and first divergence from the
B45 comparator (sim.play.score), plus the B84 band-classification summary recomputed live.
Writes evidence/b91_board2.txt.

  python3 -u -m sim.board2  ->  PASS B91: <n>/<n> gates  digest <hex16>
Zero box, zero /proc, zero gdb, zero game-binary load.
"""
import argparse
import hashlib
import os
import re
import sys

from . import board2core as bc
from . import goldenband as bg
from . import golden50core as g50
from . import play as sop
from . import seedpin as sp
from .seedpincore import SHA_A, SHA_B
from .golden50core import M289, SIM50
from .seedpin import SIM_FORCED

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(ROOT, "evidence", "b91_board2.txt")
MODES = bc.MODES
FIELDS = bc.FIELDS
GOLDENS = bc.GOLDENS


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def _box(d):
    if d is None:
        return "none"
    return "%d [%d,%d] n=%d" % (d["value"], d["lo"], d["hi"], d["n"])


def fmt_lines(board):
    out = []
    b = board["band"]
    out.append("BAND B84  B79 blob %s (%s)  %d turns x %d fields = %d cells"
               % (b["b79_digest"], b["b79_schema"], b["n_turns"], len(b["fields"]), b["cells"]))
    for m in MODES:
        c = b["modes"][m]["counts"]
        out.append("  BAND %-3s agreement %d  in-band divergence %d  out-of-band %d  "
                   "leading_in_band %d" % (m, c["agreement"], c["in_band"],
                                           c["out_of_band"],
                                           b["modes"][m]["leading_in_band_turns"]))
    n = b["modes"]["new"]
    f, l = n["first_out"], n["last_out"]
    out.append("  BAND first out-of-band t%d %s %d vs %s %s gap %d; last t%d %s %d vs %s "
               "%s gap %d" % (f["turn"], f["field"], f["value"], _box(f), f["direction"],
                              f["gap"], l["turn"], l["field"], l["value"], _box(l),
                              l["direction"], l["gap"]))
    out.append("  BAND worklist " + "; ".join(
        "#%d %s t%d..%d cells %d %s total_gap %d max_gap %d"
        % (g["rank"], g["field"], g["first_turn"], g["last_turn"], g["cells"],
           g["direction"], g["total_gap"], g["max_gap"]) for g in b["worklist"]))
    for e in board["goldens"]:
        tag = "ratchet" if e["ratchet"] else "reported"
        out.append("GOLDEN %-8s %-22s [%s, %s] sha16 %s tag %s seed %d rows %d  %s"
                   % (e["id"], e["label"], e["role"], tag, e["sha16"], e["tag"],
                      e["seed"], e["turns"], e["path"]))
        for m in MODES:
            s = e["scores"][m]
            out.append("  MODE %-3s SCORE %d/%d  first divergence: %s"
                       % (m, s["score"], e["turns"], s["div_str"]))
    return out


def _static_score_writes():
    here = os.path.dirname(os.path.abspath(__file__))
    hits = 0
    for name in ("board2.py", "board2core.py"):
        src = open(os.path.join(here, name), encoding="utf-8").read()
        hits += len(re.findall(r"\bSCORE_(?:NEW|SAV)\s*=(?!=)", src))
    return hits


def _expect_policy():
    return {"primary": "m289", "primary_score_new": 30, "primary_score_sav": 30,
            "ratchet": ["m289"], "reported": ["b70_50t", "b82a", "b82b"],
            "reported_not_ratcheted": True,
            "goldens_sha": {g["id"]: g["sha16"] for g in GOLDENS}}


def evaluate():
    R = Report()
    R.say("B91  sim.board2: campaign board v2 - every pinned golden side-by-side, exact "
          "score per mode + first divergence + B84 band summary")
    R.say("     comparator = sim.play.score (B45) over %s; sim runs %d turns once per mode"
          % (list(FIELDS), bc.TURNS))
    board = bc.build_board()
    body = fmt_lines(board)
    blob = bc.blob_of(board)
    digest = bc.text_digest(body)
    for ln in body:
        R.say(ln)
    tr = bc.load_traces()

    # ---------------- G0: golden pins + trace structure ----------------
    pins_ok, detail = True, []
    for g, t in zip(GOLDENS, tr):
        ok = (t["sha16"] == g["sha16"] and t["tag"] == g["tag"] and t["seed"] == g["seed"]
              and t["turns"] == g["turns"] and t["rows"] == g["turns"]
              and t["load"] is None and t["start"] == bc.START
              and not t["violations"] and len(t["obs"]) == g["turns"]
              and [o["turn"] for o in t["obs"]] == list(range(g["turns"]))
              and t["years"] == list(range(2151, 2151 + g["turns"])))
        pins_ok = pins_ok and ok
        detail.append("%s sha %s %s" % (g["id"], t["sha16"], "ok" if ok else "BAD"))
    bgpins = {r["tag"]: r["sha16"] for r in bg.RUNS}
    modpins = (bgpins["m289"] == GOLDENS[0]["sha16"] and bgpins["b70"] == GOLDENS[1]["sha16"]
               and SHA_A == GOLDENS[2]["sha16"] and SHA_B == GOLDENS[3]["sha16"])
    R.say("")
    R.say("G0  golden pins: %s | module pins goldenband/b82 %s" % ("; ".join(detail), modpins))
    R.gate("G0 golden pins + trace structure", pins_ok and modpins,
           "four trace files sha256[:16] == pins (m289 %s, b70_50t %s, b82a %s, b82b %s); "
           "header tag/seed/turns match (m289 30/137844099, b70 50/1610377107, b82a "
           "30/1018183755, b82b 30/327814152); load None; row counts == turns; start "
           "2150/18/pl3/1/6; years 2151..; 0 structure violations; cross-pinned against "
           "sim.goldenband.RUNS and sim.seedpincore SHA_A/SHA_B"
           % tuple(g["sha16"] for g in GOLDENS))

    # ---------------- G1: side-by-side board recomputed ----------------
    sims = bc.model_obs()
    bad, lines = [], []
    for g, e, t in zip(GOLDENS, board["goldens"], tr):
        for m in MODES:
            sc, div = bc.measure(sims[m]["obs"], t["obs"])
            exp = bc.EXPECT[g["id"]][m]
            cell = e["scores"][m]
            ok = (cell["score"] == sc == exp["score"] and cell["div"] == div == exp["div"]
                  and cell["div_str"] == bc.div_str(exp["div"]))
            if not ok:
                bad.append("%s/%s" % (g["id"], m))
            if sc < g["turns"]:
                ok2 = div is not None and div["turn"] == sc + 1
            else:
                ok2 = div is None
            if not ok2:
                bad.append("%s/%s-divrule" % (g["id"], m))
        if e["scores"]["new"]["score"] != e["scores"]["sav"]["score"]:
            bad.append("%s pair" % g["id"])
        lines.append("%s %d" % (g["id"], e["scores"]["new"]["score"]))
    sim_equal = sims["new"]["obs"] == sims["sav"]["obs"]
    dig_ok = all(sims[m]["digest"] == board["sim_digests"][m] for m in MODES)
    cross = (SIM50 == bc.EXPECT["b70_50t"] and SIM_FORCED == bc.EXPECT["b82a"]
             and SIM_FORCED == bc.EXPECT["b82b"] and M289["score_new"] == 30
             and M289["score_sav"] == 30 and M289["sha16"] == GOLDENS[0]["sha16"]
             and M289["turns"] == 30 and g50.TURNS50 == 50)
    R.say("")
    R.say("G1  board scores: %s | bad %s | new==sav obs %s digests %s | pins SIM50/SIM_FORCED/"
          "M289 %s" % ("; ".join(lines), bad, sim_equal, dig_ok, cross))
    R.gate("G1 side-by-side board recomputed", not bad and sim_equal and dig_ok and cross,
           "every golden x mode score/div recomputed from fresh sim runs through "
           "sim.play.score == pinned measured values (m289 30/30 None; b70_50t 5 both div "
           "turn 6 n_bases 18 vs 19; b82a/b82b 6 both div turn 7 n_bases 19 vs 18); score < "
           "turns => divergence turn == score+1 else None; new/sav observables equal and "
           "trace digests equal board (%s/%s); board entries equal fresh comparator; "
           "cross-pins B81 SIM50, B82 SIM_FORCED, B81 M289 (sha16/turns/scores)"
           % (board["sim_digests"]["new"], board["sim_digests"]["sav"]))

    # ---------------- G2: comparator identity + rejection ----------------
    real = tr[1]["obs"]
    n = len(real)
    obs = [dict(o) for o in real]
    for i, o in enumerate(obs):          # synthetic varying bases_ours (1,2,3 cycle)
        o["bases_ours"] = 1 + (i % 3)
    sc0, div0 = bc.measure(obs, obs)
    self_ok = sc0 == n and div0 is None
    pert_ok = True
    plines = []
    for field, idx in (("year", 12), ("n_bases", 25), ("bases_ours", 33), ("units_ours", 40)):
        badobs = [dict(o) for o in obs]
        badobs[idx][field] = badobs[idx][field] + 1
        sc, div = bc.measure(badobs, obs)
        want = {"turn": idx + 1, "field": field, "sim": obs[idx][field] + 1,
                "golden": obs[idx][field]}
        ok = sc == idx and div == want
        pert_ok = pert_ok and ok
        plines.append("%s@%d->%d%s" % (field, idx + 1, sc, "" if ok else "*"))
    drop = bc.measure(obs[1:], obs)
    drop_ok = drop[0] == 0 and drop[1] == {"turn": 1, "field": "turn", "sim": 1, "golden": 0}
    extra = bc.measure(obs + [dict(obs[-1], turn=n, year=2201)], obs)
    extra_ok = extra[0] == n and extra[1] is None
    R.say("")
    R.say("G2  comparator: self %d/%s | %s | drop row0 -> %d %s | extra row -> %d/%s"
          % (sc0, div0, " ".join(plines), drop[0], drop[1], extra[0], extra[1]))
    R.gate("G2 comparator identity + rejection", self_ok and pert_ok and drop_ok and extra_ok,
           "score(50t,50t)==50 None on a 50-turn board whose bases_ours varies (1,2,3 cycle); "
           "one-cell +1 at year/n_bases/bases_ours/units_ours each stops the score at that "
           "turn and names the field (%s); dropping row 0 is a turn-1 turn-field divergence; "
           "an extra trailing row cannot raise the score past 50" % ", ".join(plines))

    # ---------------- G3: B84 band summary recomputed live ----------------
    bs = bc.band_summary()
    b_ok = (bs["b79_digest"] == bc.BAND_DIGEST and bs["b79_schema"] == "smac-goldenband/1"
            and bs["n_turns"] == 50 and bs["cells"] == 200 and bs["fields"] == list(FIELDS))
    for m in MODES:
        c = bs["modes"][m]
        b_ok = b_ok and (c["counts"] == bc.BAND_PIN["counts"]
                         and c["leading_in_band_turns"] == bc.BAND_PIN["leading_in_band_turns"]
                         and c["out_turns"] == bc.BAND_PIN["out_turns"]
                         and c["first_out"] == bc.BAND_PIN["first_out"]
                         and c["last_out"] == bc.BAND_PIN["last_out"])
    b_ok = b_ok and bs["modes"]["new"]["counts"] == bs["modes"]["sav"]["counts"]
    b_ok = b_ok and bs["modes"]["new"]["first_out"] == bs["modes"]["sav"]["first_out"]
    b_ok = b_ok and bs["modes"]["new"]["last_out"] == bs["modes"]["sav"]["last_out"]
    b_ok = b_ok and bs["worklist"] == bc.WORK_PIN and board["band"] == bs
    R.say("")
    R.say("G3  B84 band: blob %s counts new %s sav %s worklist %s board==fresh %s"
          % (bs["b79_digest"], bs["modes"]["new"]["counts"], bs["modes"]["sav"]["counts"],
             [(g["rank"], g["field"], g["total_gap"]) for g in bs["worklist"]],
             board["band"] == bs))
    R.gate("G3 B84 band summary recomputed", b_ok,
           "sim.bandwork recomputed live: B79 blob digest 858fc50b0870dd2b schema "
           "smac-goldenband/1 50 turns x 4 = 200 cells; both modes identical counts "
           "agreement 129 / in-band 31 / out-of-band 40, leading 30, out turns 31..50, "
           "first out t31 n_bases 23 vs [24,24] below gap 1, last out t50 units_ours 9 vs "
           "[5,5] above gap 4; worklist #1 n_bases t31..50 cells 20 total_gap 79 max_gap 9, "
           "#2 units_ours t31..50 cells 20 total_gap 57 max_gap 4; board band == fresh "
           "summary")

    # ---------------- G4: scoreboard policy ----------------
    before = (sop.SCORE_NEW, sop.SCORE_SAV)
    pol_want = _expect_policy()
    static_hits = _static_score_writes()
    m289_ok = (board["goldens"][0]["id"] == "m289"
               and board["goldens"][0]["scores"]["new"]["score"] == sop.SCORE_NEW == 30
               and board["goldens"][0]["scores"]["sav"]["score"] == sop.SCORE_SAV == 30
               and board["goldens"][0]["scores"]["new"]["div"] is None
               and board["goldens"][0]["scores"]["sav"]["div"] is None)
    rep_ok = all(e["ratchet"] is False and e["role"] != "primary"
                 for e in board["goldens"][1:])
    pol_ok = (board["policy"] == pol_want == bc.policy_of()
              and pol_want["ratchet"] == ["m289"]
              and pol_want["reported_not_ratcheted"] is True)
    after = (sop.SCORE_NEW, sop.SCORE_SAV)
    R.say("")
    R.say("G4  policy: SCORE pins %s -> %s | static SCORE_ writes %d | m289 30/30 %s | "
          "reported %s | policy %s"
          % (before, after, static_hits, m289_ok, rep_ok, board["policy"] == pol_want))
    R.gate("G4 scoreboard policy", m289_ok and rep_ok and pol_ok and before == after == (30, 30)
           and static_hits == 0,
           "primary m289 stays 30/30 both modes with div None; SCORE_NEW/SCORE_SAV == 30 "
           "before and after; B91 modules contain 0 SCORE_ pin assignments (static guard); "
           "policy primary m289 ratchet == [m289], reported == [b70_50t, b82a, b82b] with "
           "reported_not_ratcheted True and ratchet False on each reported golden")

    # ---------------- G5: determinism + rendered shape + artifact ----------------
    board2 = bc.build_board()
    blob2 = bc.blob_of(board2)
    body2 = fmt_lines(board2)
    digest2 = bc.text_digest(body2)
    txt = "\n".join(body)
    gold_l = [ln for ln in txt.split("\n") if ln.startswith("GOLDEN ")]
    mode_l = [ln for ln in txt.split("\n") if ln.startswith("  MODE ")]
    band_l = [ln for ln in txt.split("\n") if ln.startswith("BAND ")]
    bmode_l = [ln for ln in txt.split("\n") if ln.startswith("  BAND ")]
    ids_ok = all(g["id"] in txt and g["label"] in txt for g in GOLDENS)
    n_bmode = len(MODES) + 2                  # per-mode count lines + first/last-out + worklist
    shape = (len(gold_l) == len(GOLDENS) and len(mode_l) == len(GOLDENS) * len(MODES)
             and txt.count("first divergence:") == len(GOLDENS) * len(MODES)
             and len(band_l) == 1 and len(bmode_l) == n_bmode and ids_ok)
    dec = bc.text_digest(body)
    det = (blob2 == blob and body2 == body and digest2 == digest == dec == bc.DIGEST_PIN
           and bool(re.fullmatch(r"[0-9a-f]{16}", digest)) and shape)
    R.say("")
    R.say("G5  determinism: second build identical %s digest %s / %s pin %s (block %d lines, "
          "blob %d B) | txt GOLDEN %d MODE %d BAND %d/%d shape %s"
          % (blob2 == blob, digest, digest2, bc.DIGEST_PIN, len(body), len(blob),
             len(gold_l), len(mode_l), len(band_l), len(bmode_l), shape))
    R.gate("G5 determinism + rendered shape", det,
           "two independent builds give the identical smac-board2/1 board (blob %d B) and "
           "pinned digest %s == sha256(rendered board block)[:16]; rendered board has %d "
           "GOLDEN lines, %d MODE score lines each naming first divergence, 1 BAND header + "
           "%d BAND summary lines (derived len(MODES)+2); every golden id+label present; "
           "accept writes the txt then re-reads it, re-hashes the persisted block and "
           "fails on mismatch"
           % (len(blob), bc.DIGEST_PIN, len(gold_l), len(mode_l), len(bmode_l)))
    return board, digest, R


def _body_from_file(text):
    """Extract the rendered board block from an evidence file (BAND header .. before G0)."""
    lines = text.split("\n")
    try:
        i = next(k for k, l in enumerate(lines) if l.startswith("BAND "))
        j = next(k for k, l in enumerate(lines) if l.startswith("G0  "))
    except StopIteration:
        return None
    return [l for l in lines[i:j] if l.strip()]


def accept(out_path=EVID):
    board, digest, R = evaluate()
    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        final = "FAIL B91: %d/%d gates  red: %s" % (n_ok, n_all, bad)
        rc = 1
    else:
        final = "PASS B91: %d/%d gates  digest %s" % (n_ok, n_all, digest)
        rc = 0
    if out_path:
        text = "\n".join(R.lines + [final]) + "\n"
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(text)
        with open(out_path, encoding="utf-8") as fh:
            disk = fh.read()
        body_rb = _body_from_file(disk)
        rb_ok = (disk == text and body_rb == fmt_lines(board)
                 and body_rb is not None and bc.text_digest(body_rb) == digest)
        if not rb_ok:
            final = "FAIL B91: evidence readback mismatch on %s" % out_path
            rc = 1
            with open(out_path, "w", encoding="utf-8") as fh:
                fh.write("\n".join(R.lines + [final]) + "\n")
    print(final)
    return rc


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.board2")
    ap.add_argument("--out", default=EVID)
    a = ap.parse_args(argv)
    return accept(out_path=a.out)


if __name__ == "__main__":
    sys.exit(main())

"""sim.startparity - rung B58 (slice P17): golden start-state parity for `--new`.

The m289 recording starts at the turn-0 state in its trace header:
year 2150, n_bases 18, bases_ours 1, units_ours 6, player 3, and its turn-1 `state_after`
row is (2151, 18, 1, 6).  B41's new-game composition (`sim.newgame.build`) applied the 7
recorded FOUND + 2 DESTROY events up front, producing a 23-base POST image.  That image is
the END-of-window state (census PRE 18 -> POST 23; gdb FOUND cnt 18..23); m54b_clean.SAV
itself parses to 18 bases / 1 human base / 6 human units / player 3 == the trace header.
This rung reconciles the two: the recorded founding stream is the in-run ledger, not
pre-game state.  `sim.newgame.start_image` composes the turn-0 image through the B8 writer
with NO founder override (identity to the seed, sha 74d0f44ab9b9290b) and `sim.play --new`
plays from it.

`python3 -u -m sim.startparity` prints `PASS B58: <n>/<n> gates  digest <hex16>` and writes
evidence/b58_startparity.txt.  NO /proc, NO gdb, NO Wine, NO game-binary load.
"""
import argparse
import hashlib
import os
import re
import sys
import tempfile

from . import ai as soai
from . import newgame as sonew
from . import play as soplay
from . import podscan as sops
from . import save as sosave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOLDEN = os.path.join(ROOT, "evidence", "trace_m289_20261110_071759.jsonl")
LOG = os.path.join(ROOT, "evidence", "m289_gdb_raw.log")
CENSUS = os.path.join(ROOT, "evidence", "m289_founder_vector.txt")
SAV = os.path.join(ROOT, "programs", "saves", "m54b_clean.SAV")
MAP = os.path.join(ROOT, "programs", "maps", "planet.MP")
RULES = os.path.join(ROOT, "data", "alpha.json")
OUT = os.environ.get("B58_OUT") or os.path.join(ROOT, "evidence", "b58_startparity.txt")
PINS = {"golden": "0af0c4bdce180038", "log": "c92c5073f1ba9275",
        "census": "efdd3dd06ed336e9", "sav": "74d0f44ab9b9290b",
        "map": "24b1a6b018f0aadd", "rules": "bac04f33eb692085"}
# the m289 recorded literals (trace_m289:1 header state, trace_m289:2 turn-1 state_after)
START = {"year": 2150, "n_bases": 18, "player": 3, "bases_ours": 1, "units_ours": 6}
TURN1 = {"year": 2151, "n_bases": 18, "bases_ours": 1, "units_ours": 6}
GOLDEN_CNT = [18, 19, 20, 20, 21, 22, 23]
B41_DIGEST = "77d48caeb9fe3213"     # sim.newgame.build table digest
B41_IMAGE = "1be1d97caa11e29d"      # sim.newgame.build POST image sha16
START_IMAGE = "74d0f44ab9b9290b"    # start_image sha16 == seed sav pin (writer identity)
SCORE_NEW = soplay.SCORE_NEW        # the ratcheted pin (17)
TURNS = soplay.TURNS               # the shipped sim.play --new window (50 turns)
FIELDS = ("year", "n_bases", "bases_ours", "units_ours")


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def parse_image(img):
    """Parse a composed image through sim.save (re-parse leg) and return its observables."""
    with tempfile.TemporaryDirectory(prefix="b58_") as tmpd:
        p = os.path.join(tmpd, "b58.SAV")
        with open(p, "wb") as fh:
            fh.write(img)
        sv = sosave.parse(p)
    bb = {f: sum(1 for b in sv.bases if b["fac"] == f) for f in range(8)}
    ub = {f: sum(1 for u in sv.units if u["owner"] == f) for f in range(8)}
    return {"year": sv.year, "n_bases": sv.n_bases, "n_units": sv.n_units,
            "player": sv.own_player, "bases_ours": bb[sv.own_player],
            "units_ours": ub[sv.own_player]}


def run_image(img, turns=TURNS):
    """Play an image with the B44 loop (no hooks) and return its per-turn observables."""
    snaps = []
    with tempfile.TemporaryDirectory(prefix="b58r_") as tmpd:
        p = os.path.join(tmpd, "b58r.SAV")
        with open(p, "wb") as fh:
            fh.write(img)
        res = soai.simulate(p, MAP, RULES, turns, snapshots=snaps)
    human = res["world"].sv.own_player
    for s in snaps:
        s["human"] = human
    return soplay.trace_obs(snaps)


class Report:
    def __init__(self):
        self.lines, self.gates = [], []

    def say(self, s=""):
        self.lines.append(s)
        print(s)

    def gate(self, name, ok, detail):
        self.gates.append((name, bool(ok)))
        self.say(("ok   " if ok else "BAD  ") + name + "  " + detail)


def accept(out_path=OUT, turns=TURNS):
    R = Report()
    R.say("B58  sim.startparity: golden start-state parity for --new (m289 turn-0 state)")
    R.say("     python3 -u -m sim.startparity")
    paths = {"golden": GOLDEN, "log": LOG, "census": CENSUS, "sav": SAV,
             "map": MAP, "rules": RULES}
    g = soplay.load_golden(GOLDEN)
    st = g["start"]
    gobs = soplay.golden_obs(g)
    row1 = g["rows"][0]
    gf = sops.golden_founds(LOG)
    cnts = [x[3] for x in gf]
    destroys = sum(1 for ln in open(LOG, encoding="utf-8")
                   if ln.split()[:1] == ["DESTROY"])
    pre_c, post_c = sonew.census_lines(CENSUS)

    # ---------------- G0: pins + recorded evidence parse ----------------
    bad_pins = [k for k in PINS if sha16(paths[k]) != PINS[k]]
    R.say("")
    R.say("G0  pins bad %s | golden seed %d turns %d rows %d | gdb founds %d cnt %s "
          "destroys %d | census PRE %s POST %s"
          % (bad_pins, g["seed"], g["turns"], len(g["rows"]), len(gf), cnts,
             destroys, pre_c, post_c))
    R.gate("G0 pins + evidence parse",
           not bad_pins and g["seed"] == 137844099 and g["turns"] == 30
           and len(g["rows"]) == 30 and len(gf) == 7 and destroys == 2
           and pre_c is not None and post_c is not None,
           "all %d recorded inputs sha256[:16]-pinned; golden header seed %d turns %d rows %d; "
           "log %d FOUND + %d DESTROY; census PRE %s POST %s"
           % (len(PINS), g["seed"], g["turns"], len(g["rows"]), len(gf), destroys,
              pre_c, post_c))

    # ---------------- G1: golden literals (trace_m289:1-2) ----------------
    st_ok = all(st.get(k) == v for k, v in START.items())
    r1_ok = (row1["turn"] == 0 and row1["year_before"] == START["year"]
             and row1["year_after"] == TURN1["year"]
             and all(row1.get(k) == TURN1[k]
                     for k in ("n_bases", "bases_ours", "units_ours")))
    R.say("")
    R.say("G1  trace header state %s | turn-1 state_after year %s nb %s bo %s uo %s"
          % ({k: st.get(k) for k in START}, row1["year_after"], row1["n_bases"],
             row1["bases_ours"], row1["units_ours"]))
    R.gate("G1 golden turn-0/turn-1 literals", st_ok and r1_ok,
           "header state == year 2150 / n_bases 18 / player 3 / bases_ours 1 / units_ours 6; "
           "turn-1 row == year 2151 / n_bases 18 / bases_ours 1 / units_ours 6")

    # ---------------- G2: seed parse == trace start == census PRE ----------------
    sv = sosave.parse(SAV)
    bases_by = {f: sum(1 for b in sv.bases if b["fac"] == f) for f in range(8)}
    units_by = {f: sum(1 for u in sv.units if u["owner"] == f) for f in range(8)}
    seed_state = [sv.year, sv.n_bases, sv.own_player, bases_by[sv.own_player],
                  units_by[sv.own_player]]
    want_state = [st["year"], st["n_bases"], st["player"], st["bases_ours"],
                  st["units_ours"]]
    R.say("")
    R.say("G2  seed parse year %d nb %d player %d bases_ours %d units_ours %d | census PRE %s"
          % (sv.year, sv.n_bases, sv.own_player, bases_by[sv.own_player],
             units_by[sv.own_player], pre_c))
    R.gate("G2 seed == trace start == census PRE",
           seed_state == want_state == [2150, 18, 3, 1, 6]
           and [sv.n_bases, sv.year, sv.own_player] == pre_c,
           "m54b_clean.SAV parses to %s == trace header %s == census PRE %s"
           % (seed_state, want_state, pre_c))

    # ---------------- G3: B41 POST reconciliation ----------------
    ng = sonew.build(sonew.DEFAULTS)
    post = parse_image(ng["img"])
    net = len(gf) - destroys
    grown2 = ng["grown2"]
    R.say("")
    R.say("G3  B41 POST image re-parses year %d nb %d (census POST %s) | PRE %d + %d founds "
          "- %d destroys = %d | survivors %d grown slots %d"
          % (post["year"], post["n_bases"], post_c, pre_c[0], len(gf), destroys,
             pre_c[0] + net, len(ng["surv"]), len(grown2)))
    R.gate("G3 B41 POST is the end-of-window state",
           post["year"] == 2150 and post["n_bases"] == post_c == 23
           and pre_c[0] + net == post_c and net == 5
           and len(ng["surv"]) == 5 and len(ng["gone"]) == 2
           and cnts == GOLDEN_CNT and cnts[0] == pre_c[0] == 18 and cnts[-1] == post_c == 23
           and all(pre_c[0] <= c <= post_c for c in cnts)
           and sorted(grown2) == sorted(ng["surv"])
           and ng["digest"][:16] == B41_DIGEST and ng["img_sha"][:16] == B41_IMAGE,
           "POST 23 == PRE 18 + 7 FOUND - 2 DESTROY; founder cnt %s starts at PRE 18 and ends "
           "at POST 23; 5 survivors == 5 grown slots; B41 digest %s / POST image %s"
           % (cnts, B41_DIGEST, B41_IMAGE))

    # ---------------- G4: the --new start image (writer identity, 18 bases) ----------------
    pre_img = sonew.start_image(sonew.DEFAULTS)
    pre = parse_image(pre_img)
    pre_sha = hashlib.sha256(pre_img).hexdigest()[:16]
    R.say("")
    R.say("G4  start image sha %s, %d B (POST %d B; diff %d B = %d base records) | re-parses "
          "year %d nb %d player %d bases_ours %d units_ours %d"
          % (pre_sha, len(pre_img), len(ng["img"]), len(ng["img"]) - len(pre_img),
             (len(ng["img"]) - len(pre_img)) // sosave.BASE_LEN, pre["year"], pre["n_bases"],
             pre["player"], pre["bases_ours"], pre["units_ours"]))
    R.gate("G4 --new start image == m289 turn-0 state",
           pre_sha == PINS["sav"] == START_IMAGE
           and pre_img == sv.data
           and len(ng["img"]) - len(pre_img) == 5 * sosave.BASE_LEN
           and pre["year"] == 2150 and pre["n_bases"] == 18 and pre["player"] == 3
           and pre["bases_ours"] == 1 and pre["units_ours"] == 6,
           "start_image is byte-equal to the m54b_clean.SAV seed bytes (sha %s == sav pin; "
           "writer identity); 18 bases / 1 ours / 6 units / player 3 == trace header; differs "
           "from the B41 POST image by exactly 5 x %d B base records"
           % (pre_sha, sosave.BASE_LEN))

    # ---------------- G5: --new holds golden turn-1 row + ratcheted score ----------------
    run30 = soplay.play("new", turns=TURNS, golden=g)
    tr = run30["trace"]
    obs_new = soplay.trace_obs(run30["snaps"])
    sc_new, div_new = soplay.score(obs_new, gobs)
    start_ok = (tr["start"]["year"] == st["year"] == 2150
                and tr["start"]["n_bases"] == st["n_bases"] == 18
                and tr["start"]["own_player"] == st["player"] == 3
                and tr["start"]["bases_by"]["3"] == st["bases_ours"] == 1
                and tr["start"]["units_by"]["3"] == st["units_ours"] == 6)
    turn1_ok = all(obs_new[0][f] == gobs[0][f] for f in FIELDS)
    obs_rival = run_image(ng["img"], TURNS)
    sc_r, div_r = soplay.score(obs_rival, gobs)
    R.say("")
    R.say("G5  --new (%d turns, shipped window) start == header state %s, turn-1 obs %s == "
          "golden %s, SLICE SCORE %d (pinned %d), divergence %s | POST-image start rival "
          "score %d (div %s)"
          % (TURNS, start_ok, {f: obs_new[0][f] for f in FIELDS},
             {f: gobs[0][f] for f in FIELDS}, sc_new, SCORE_NEW,
             soplay.div_str(div_new), sc_r, soplay.div_str(div_r)))
    R.gate("G5 --new golden turn-1 row + score pin",
           start_ok and turn1_ok and tr["turns"] == soplay.TURNS == 50
           and sc_new == SCORE_NEW == 17
           and div_new == {"turn": 18, "field": "units_ours", "sim": 6, "golden": 5}
           and sc_r == 0 and div_r == {"turn": 1, "field": "n_bases", "sim": 23,
                                       "golden": 18},
           "--new (50-turn sim.play window) begins at the turn-0 state and holds the golden "
           "turn-1 row (18/1/6); score %d == pin %d (turn 18: units_ours 6 != 5 - P25/B66's "
           "field; n_bases 30/30 via the B65 recorded expansion); the old POST-image start "
           "scores %d (turn 1: 23 != 18)"
           % (sc_new, SCORE_NEW, sc_r))

    # ---------------- G6: determinism ----------------
    det = soplay.play("new", turns=TURNS, seed=soplay.SEED, golden=g)
    pre_b = sonew.start_image(sonew.DEFAULTS)
    pre_b_sha = hashlib.sha256(pre_b).hexdigest()[:16]
    R.say("")
    R.say("digest %s / %s  (%d-turn --new trace sha256[:16], two builds; start image sha %s)"
          % (run30["digest"], det["digest"], TURNS, pre_b_sha))
    R.gate("G6 determinism",
           det["digest"] == run30["digest"] and det["blob"] == run30["blob"]
           and pre_b_sha == START_IMAGE
           and det["trace"]["inputs"]["newgame_image_sha"] == START_IMAGE,
           "two in-process %d-turn --new runs give identical trace blob and digest %s; two "
           "start-image builds are byte-identical (sha %s)"
           % (TURNS, run30["digest"], pre_b_sha))

    R.say("")
    R.say("OPEN: B41 POST stays the B41 end-state; in-run founder replay is B59 (P18); seed "
          "137844099 is header-only (no RNG modeled, B45)")
    n_ok = sum(1 for _n, ok in R.gates if ok)
    n_all = len(R.gates)
    if n_ok != n_all:
        bad = [n for n, ok in R.gates if not ok]
        R.say("FAIL B58: %d/%d gates  red: %s" % (n_ok, n_all, bad))
        rc = 1
    else:
        R.say("PASS B58: %d/%d gates  digest %s" % (n_ok, n_all, run30["digest"]))
        rc = 0
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R.lines) + "\n")
    return rc


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sim.startparity")
    ap.add_argument("--out", default=None if os.environ.get("B58_NOEVID")
                    else OUT)
    args = ap.parse_args(argv)
    return accept(out_path=args.out)


if __name__ == "__main__":
    sys.exit(main())

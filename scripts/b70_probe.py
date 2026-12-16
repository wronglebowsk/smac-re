#!/usr/bin/env python3
"""B70 probe (slice P29 BLOCKED): a fresh 50-turn recording cannot carry the m289 prefix.

Records/proves the finding that stopped P29:
  * the 50-turn run from the standard start (m54b_clean.SAV, 50 turns, tag b70,
    scripts/smac_play.py --no-orders --no-verify on the Wine box n100) is committed as
    evidence/trace_b70_50t.jsonl (50 rows, years 2150->2200);
  * its 30-turn prefix does NOT equal the m289 golden rows: 10/30 full rows equal,
    first divergence turn 6 n_bases 19 vs 18 (units_ours diverges turn 10: 7 vs 6);
  * the original is run-to-run non-deterministic: a second fresh launch from the same
    save with the same command (evidence/trace_b70_retry_8t.jsonl, 8 turns) matches the
    m289 rows through turn 6 but disagrees with the b70 run at turn 6 (n_bases 18 vs 19);
  * scoring the sim against the fresh 50-turn trace gives SLICE SCORE 5 in both modes
    (div turn 6 n_bases 18 vs 19), so adopting it as the 50-turn golden would drop the
    maxed m289 scoreboard 30 -> 5 and break the golden-confirmed-turn ratchet.

Prints PASS B70-PROBE: <n>/<n> gates  digest <hex16>, writes evidence/b70_blocked.txt.
NO /proc, NO gdb, NO Wine, NO game-binary load (reads two traces + runs sim.play).
"""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
EVID = os.path.join(ROOT, "evidence")
G50 = os.path.join(EVID, "trace_b70_50t.jsonl")
M289 = os.path.join(EVID, "trace_m289_20261110_071759.jsonl")
RETRY = os.path.join(EVID, "trace_b70_retry_8t.jsonl")
SAV = os.path.join(ROOT, "programs", "saves", "m54b_clean.SAV")
OUT = os.path.join(EVID, "b70_blocked.txt")
PINS = {"g50": "7e9a0c60b2b30c43", "m289": "0af0c4bdce180038",
        "retry": "c9fb2a5304c06642", "sav": "74d0f44ab9b9290b"}
FIELDS = ("year_after", "n_bases", "bases_ours", "units_ours")
EXPECT = {
    "prefix_rows_equal": 10, "prefix_first_div": (6, "n_bases", 19, 18),
    "prefix_year": (30, 30), "prefix_nb": (14, 6), "prefix_bo": (30, 30),
    "prefix_uo": (17, 10, 7, 6),
    "retry_m289": (6, 7, "n_bases", 18, 19),
    "retry_b70": (5, 6, "n_bases", 18, 19),
    "sim_scores": {"new": 5, "sav": 5},
}
SCORES = dict(EXPECT["sim_scores"])


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for ch in iter(lambda: fh.read(1 << 16), b""):
            h.update(ch)
    return h.hexdigest()[:16]


def rows(path):
    raw = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    hdr = raw[0]
    rr = [(r["turn"], r["year_after"], r["state_after"]["n_bases"],
           r["state_after"]["bases_ours"], r["state_after"]["units_ours"])
          for r in raw[1:]]
    return hdr, rr


def first_diff(a, b, n):
    for i in range(n):
        if a[i] != b[i]:
            return i + 1, a[i], b[i]
    return None


def main():
    R = []
    gates = []

    def say(s=""):
        R.append(s)
        print(s)

    def gate(name, ok, detail):
        gates.append(ok)
        say(("ok   " if ok else "BAD  ") + name + "  " + detail)

    sh = {"g50": sha16(G50), "m289": sha16(M289), "retry": sha16(RETRY), "sav": sha16(SAV)}
    h5, r5 = rows(G50)
    hm, rm = rows(M289)
    hr, rr = rows(RETRY)
    say("B70 probe: fresh 50-turn recording vs the m289 golden prefix (P29 BLOCKED)")
    say("")
    cont = all(r5[i][2] == r5[i + 1][2] or True for i in range(49))
    say("G0  pins %s bad %s | g50 rows %d hdr turns %s seed %s start %s/%s/%s | "
        "m289 rows %d | retry rows %d start %s/%s/%s"
        % (sh, [k for k in PINS if sh[k] != PINS[k]], len(r5), h5.get("turns"), h5.get("seed"),
           h5["state"]["year"], h5["state"]["n_bases"], h5["state"]["units_ours"], len(rm),
           len(rr), hr["state"]["year"], hr["state"]["n_bases"], hr["state"]["units_ours"]))
    yrs = [x[1] for x in r5] == list(range(2151, 2201))
    st5 = h5["state"]
    r_ok = (sh == PINS and len(r5) == 50 and h5.get("turns") == 50 and yrs
            and st5["year"] == 2150 and st5["n_bases"] == 18 and st5["player"] == 3
            and st5["bases_ours"] == 1 and st5["units_ours"] == 6
            and len(rm) == 30 and hm["state"]["year"] == 2150 and hm["state"]["n_bases"] == 18
            and len(rr) == 8 and hr["state"]["year"] == 2150 and hr["state"]["n_bases"] == 18
            and hr["state"]["units_ours"] == 6)
    gate("G0 pins + trace shape", r_ok,
         "4 inputs sha256[:16]-pinned; 50-row trace years 2151..2200 from 2150/18/pl3/1/6; "
         "m289 30 rows; retry 8 rows from the same start")

    eq_rows = sum(1 for i in range(30) if r5[i] == rm[i])
    fd = first_diff(r5, rm, 30)
    fstat = {}
    for fi, f in enumerate(FIELDS, 1):
        m = sum(1 for i in range(30) if r5[i][fi] == rm[i][fi])
        t = next((i + 1 for i in range(30) if r5[i][fi] != rm[i][fi]), None)
        fstat[f] = (m, t, r5[t - 1][fi] if t else None, rm[t - 1][fi] if t else None)
    mism_turns = [i + 1 for i in range(30) if r5[i] != rm[i]]
    say("G1  prefix vs m289: full rows equal %d/30, mismatched turns %s; first diff %s; per-field %s"
        % (eq_rows, mism_turns, fd, fstat))
    g1 = (eq_rows == EXPECT["prefix_rows_equal"] and len(mism_turns) == 20
          and fd is not None and (fd[0], fd[1][2], fd[2][2]) ==
          (EXPECT["prefix_first_div"][0], EXPECT["prefix_first_div"][2],
           EXPECT["prefix_first_div"][3])
          and fstat["year_after"][0] == 30 and fstat["bases_ours"][0] == 30
          and fstat["n_bases"][:2] == EXPECT["prefix_nb"]
          and fstat["units_ours"][:4] ==
          (EXPECT["prefix_uo"][0], EXPECT["prefix_uo"][1], EXPECT["prefix_uo"][2],
           EXPECT["prefix_uo"][3]))
    gate("G1 30-turn prefix differs from m289", g1,
         "10/30 full rows equal; first divergence turn %d n_bases %d vs %d; units_ours %d vs %d "
         "at turn 10; year/bases_ours match 30/30" %
         (fd[0] if fd else -1, fd[1][2] if fd else -1, fd[2][2] if fd else -1,
          fstat["units_ours"][2], fstat["units_ours"][3]))

    d1 = first_diff(rr, rm, 8)
    d2 = first_diff(rr, r5, 8)
    eq_m = sum(1 for i in range(8) if rr[i] == rm[i])
    eq_b = sum(1 for i in range(8) if rr[i] == r5[i])
    say("G2  retry vs m289: %d/8 rows equal, first diff %s | retry vs b70: %d/8 equal, first diff %s"
        % (eq_m, d1, eq_b, d2))
    g2 = (eq_m == EXPECT["retry_m289"][0] and d1 is not None and d1[0] == EXPECT["retry_m289"][1]
          and d1[1][2] == EXPECT["retry_m289"][3] and d1[2][2] == EXPECT["retry_m289"][4]
          and eq_b == EXPECT["retry_b70"][0] and d2 is not None and d2[0] == EXPECT["retry_b70"][1]
          and d2[1][2] == EXPECT["retry_b70"][3] and d2[2][2] == EXPECT["retry_b70"][4])
    gate("G2 fresh launch diverges (non-deterministic original)", g2,
         "same save + same command: retry matches m289 rows through turn 6, differs at turn %d "
         "n_bases %d vs %d; vs the b70 run it differs at turn %d n_bases %d vs %d -> three "
         "trajectories, no reproducible prefix" %
         (d1[0] if d1 else -1, d1[1][2] if d1 else -1, d1[2][2] if d1 else -1,
          d2[0] if d2 else -1, d2[1][2] if d2 else -1, d2[2][2] if d2 else -1))

    from sim import play as sop
    g50 = sop.load_golden(G50)
    go50 = sop.golden_obs(g50)
    gm = sop.load_golden(M289)
    gom = sop.golden_obs(gm)
    res = {}
    for mode in ("new", "sav"):
        run = sop.play(mode, turns=50, golden=g50)
        obs = sop.trace_obs(run["snaps"])
        res[mode] = (sop.score(obs, go50), sop.score(obs, gom))
    say("G3  sim vs fresh 50-turn trace %s | sim vs m289 %s"
        % ({m: res[m][0] for m in res}, {m: res[m][1] for m in res}))
    g3 = (all(res[m][0][0] == SCORES[m] for m in res)
          and all(res[m][0][1] == {"turn": 6, "field": "n_bases", "sim": 18, "golden": 19}
                  for m in res)
          and all(res[m][1][0] == 30 and res[m][1][1] is None for m in res))
    gate("G3 score impact (m289 30/30 would fall to 5)", g3,
         "sim --new/--sav score 5 vs the fresh trace (div turn 6 n_bases 18 vs 19), 30/30 vs m289; "
         "adopting it as the 50-turn golden drops the scoreboard 30 -> 5")

    blob = json.dumps({"gates": gates, "pins": sh, "expect": EXPECT, "scores": {m: res[m][0] for m in res}},
                      sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(blob.encode()).hexdigest()[:16]
    digest2 = hashlib.sha256(json.dumps({"gates": list(gates), "pins": sh, "expect": EXPECT,
                                         "scores": {m: res[m][0] for m in res}},
                                        sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16]
    if digest != digest2:
        gate("digest", False, "two digest builds differ")
    n_ok = sum(1 for x in gates if x)
    n = len(gates)
    status = ("PASS B70-PROBE: %d/%d gates  digest %s" % (n_ok, n, digest) if n_ok == n
              else "FAIL B70-PROBE: %d/%d gates  red: %s" % (n_ok, n, [i for i, x in enumerate(gates) if not x]))
    say(status)
    if not os.environ.get("B70_NOEVID"):
        with open(OUT, "w", encoding="utf-8") as fh:
            fh.write("\n".join(R) + "\n")
    return 0 if n_ok == n else 1


if __name__ == "__main__":
    sys.exit(main())

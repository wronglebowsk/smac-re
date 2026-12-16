#!/usr/bin/env python3
"""B70 probe (slice P29 BLOCKED): a fresh 50-turn recording cannot carry the m289 prefix.

Records/proves the finding that stopped P29.  Indexing convention used below: a trace row's
own `turn` field is 0-based; "k-th turn" = k = trace_turn + 1 (ascending year, 1-based) and
sim.play.score reports the same 1-based k as `div["turn"]`.  Every comparison names both
operands.  All measured facts:
  * the 50-turn run from the standard start (m54b_clean.SAV, 50 turns, tag b70, run seed
    1610377107, scripts/smac_play.py --no-orders --no-verify on the Wine box n100) is
    committed as evidence/trace_b70_50t.jsonl (50 rows, years 2150->2200);
  * its 30-turn prefix does NOT equal the m289 golden rows: 10/30 full rows equal; first
    mismatch 6th turn (year 2156, trace turn 5): b70 n_bases 19 vs m289 18; units_ours
    diverges at the 10th turn (year 2160): b70 7 vs m289 6;
  * the original is run-to-run non-deterministic: a second fresh launch from the same save
    (evidence/trace_b70_retry_8t.jsonl, 8 turns, run seed 310993344) matches the m289 rows
    through the 6th turn and first mismatches m289 at the 7th turn (year 2157, trace turn
    6): retry 18 vs m289 19; against the b70 run it first mismatches at the 6th turn (year
    2156, trace turn 5): retry 18 vs b70 19;
  * scoring the sim against the fresh 50-turn trace gives SLICE SCORE 5 in both modes
    (div turn 6 = 6th turn, year 2156, n_bases sim 18 vs golden 19), so adopting it as the
    50-turn golden would drop the maxed m289 scoreboard 30 -> 5.

Prints PASS B70-PROBE: <n>/<n> gates  digest <hex16>, writes evidence/b70_blocked.txt.
NO /proc, NO gdb, NO Wine, NO game-binary load (reads the three traces + runs sim.play).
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
SEEDS = {"m289": 137844099, "g50": 1610377107, "retry": 310993344}
FIELDS = ("year_after", "n_bases", "bases_ours", "units_ours")
EXPECT = {
    "prefix_rows_equal": 10, "prefix_year_matches": 30, "prefix_bo_matches": 30,
    "prefix_first": (6, 2156, 19, 18),      # k, year, b70 n_bases, m289 n_bases
    "prefix_nb": (14, 6, 2156, 19, 18),     # matches, first k, year, b70, m289
    "prefix_uo": (17, 10, 2160, 7, 6),      # matches, first k, year, b70, m289
    "retry_m289": (6, 7, 2157, 18, 19),     # rows equal, first k, year, retry, m289
    "retry_b70": (5, 6, 2156, 18, 19),      # rows equal, first k, year, retry, b70
    "sim_scores": {"new": 5, "sav": 5},
}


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
    """First mismatch: (k 1-based, trace_turn 0-based, year, a_vals, b_vals)."""
    for i in range(n):
        if a[i] != b[i]:
            return (i + 1, a[i][0], a[i][1], a[i], b[i])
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
    say("G0  pins %s bad %s | seeds g50 %s/%s retry %s/%s m289 %s/%s | g50 rows %d turns %s start %s/%s/%s | "
        "m289 rows %d | retry rows %d start %s/%s/%s"
        % (sh, [k for k in PINS if sh[k] != PINS[k]],
           h5.get("seed"), SEEDS["g50"], hr.get("seed"), SEEDS["retry"],
           hm.get("seed"), SEEDS["m289"], len(r5), h5.get("turns"),
           h5["state"]["year"], h5["state"]["n_bases"], h5["state"]["units_ours"], len(rm),
           len(rr), hr["state"]["year"], hr["state"]["n_bases"], hr["state"]["units_ours"]))
    yrs = [x[1] for x in r5] == list(range(2151, 2201))
    st5 = h5["state"]
    seeds_bad = [k for k in SEEDS if {"g50": h5, "retry": hr, "m289": hm}[k].get("seed") != SEEDS[k]]
    r_ok = (not seeds_bad and sh == PINS and len(r5) == 50 and h5.get("turns") == 50 and yrs
            and st5["year"] == 2150 and st5["n_bases"] == 18 and st5["player"] == 3
            and st5["bases_ours"] == 1 and st5["units_ours"] == 6
            and len(rm) == 30 and hm["state"]["year"] == 2150 and hm["state"]["n_bases"] == 18
            and len(rr) == 8 and hr["state"]["year"] == 2150 and hr["state"]["n_bases"] == 18
            and hr["state"]["units_ours"] == 6)
    gate("G0 pins + trace shape", r_ok,
         "4 inputs sha256[:16]-pinned (sav bytes gated); run seeds g50 %d / retry %d / m289 %d; "
         "50-row trace years 2151..2200 (6th turn = year 2156) from 2150/18/pl3/1/6; m289 30 rows; "
         "retry 8 rows from the same start" % (SEEDS["g50"], SEEDS["retry"], SEEDS["m289"]))

    eq_rows = sum(1 for i in range(30) if r5[i] == rm[i])
    fd = first_diff(r5, rm, 30)
    fstat = {}
    for fi, f in enumerate(FIELDS, 1):
        m = sum(1 for i in range(30) if r5[i][fi] == rm[i][fi])
        k = next((i + 1 for i in range(30) if r5[i][fi] != rm[i][fi]), None)
        fstat[f] = (m, k, r5[k - 1][1] if k else None, r5[k - 1][fi] if k else None,
                    rm[k - 1][fi] if k else None)
    mism_k = [i + 1 for i in range(30) if r5[i] != rm[i]]
    say("G1  prefix vs m289: full rows equal %d/30, mismatched k %s; first diff k=%d trace_turn=%d "
        "year=%d b70=%s m289=%s; per-field %s"
        % (eq_rows, mism_k, fd[0] if fd else -1, fd[1] if fd else -1, fd[2] if fd else -1,
           fd[3] if fd else None, fd[4] if fd else None, fstat))
    g1 = (eq_rows == EXPECT["prefix_rows_equal"] and len(mism_k) == 20
          and fd is not None and (fd[0], fd[2], fd[3][2], fd[4][2]) == EXPECT["prefix_first"]
          and fstat["year_after"][0] == EXPECT["prefix_year_matches"]
          and fstat["bases_ours"][0] == EXPECT["prefix_bo_matches"]
          and fstat["n_bases"][:5] == EXPECT["prefix_nb"]
          and fstat["units_ours"][:5] == EXPECT["prefix_uo"])
    gate("G1 30-turn prefix differs from m289", g1,
         "10/30 full rows equal; first mismatch 6th turn (year 2156, trace turn 5): b70 n_bases 19 "
         "vs m289 18; n_bases 14/30 equal; units_ours first mismatch 10th turn (year 2160): b70 7 vs "
         "m289 6 (17/30 equal); year 30/30, bases_ours 30/30")

    d1 = first_diff(rr, rm, 8)
    d2 = first_diff(rr, r5, 8)
    eq_m = sum(1 for i in range(8) if rr[i] == rm[i])
    eq_b = sum(1 for i in range(8) if rr[i] == r5[i])
    say("G2  retry vs m289: %d/8 rows equal, first diff k=%d trace_turn=%d year=%d retry=%s m289=%s | "
        "retry vs b70: %d/8 equal, first diff k=%d trace_turn=%d year=%d retry=%s b70=%s"
        % (eq_m, d1[0] if d1 else -1, d1[1] if d1 else -1, d1[2] if d1 else -1,
           d1[3] if d1 else None, d1[4] if d1 else None,
           eq_b, d2[0] if d2 else -1, d2[1] if d2 else -1, d2[2] if d2 else -1,
           d2[3] if d2 else None, d2[4] if d2 else None))
    g2 = (eq_m == EXPECT["retry_m289"][0] and d1 is not None
          and (d1[0], d1[2], d1[3][2], d1[4][2]) == EXPECT["retry_m289"][1:]
          and eq_b == EXPECT["retry_b70"][0] and d2 is not None
          and (d2[0], d2[2], d2[3][2], d2[4][2]) == EXPECT["retry_b70"][1:])
    gate("G2 fresh launch diverges (non-deterministic original)", g2,
         "same save + command: retry matches m289 rows through the 6th turn, first mismatch 7th turn "
         "(year 2157, trace turn 6): retry n_bases 18 vs m289 19; vs b70 first mismatch 6th turn "
         "(year 2156, trace turn 5): retry n_bases 18 vs b70 19 -> three trajectories")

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
    g3 = (all(res[m][0][0] == EXPECT["sim_scores"][m] for m in res)
          and all(res[m][0][1] == {"turn": 6, "field": "n_bases", "sim": 18, "golden": 19}
                  for m in res)
          and all(res[m][1][0] == 30 and res[m][1][1] is None for m in res))
    gate("G3 score impact (m289 30/30 would fall to 5)", g3,
         "sim --new/--sav score 5 vs fresh trace (div turn 6 = 6th turn, year 2156, n_bases sim 18 "
         "vs golden 19), 30/30 vs m289; adopting it as the 50-turn golden drops the scoreboard 30 -> 5")

    blob = json.dumps({"gates": gates, "pins": sh, "expect": EXPECT,
                       "scores": {m: res[m][0] for m in res}},
                      sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(blob.encode()).hexdigest()[:16]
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

"""sim.roundtrip - rung B48 (slice P8): save/load round-trip in sim.

DIRECT: `sim.headless.simulate` (B6) plays TOTAL=8 turns on the recorded save
m54b_clean.SAV.  ROUND-TRIP: the first SPLIT=3 turns run, the boundary state
(year, cur, tf) and the per-faction energy ledger are taken from that state,
an image is WRITTEN with `sim.savewriter.build_image` (B8), RELOADED with
`sim.save.parse` (B2), and the remaining 5 turns continue from the reloaded
image with the carried ledger (`sim.headless.simulate(..., energy0=)`).
The continuation must equal the direct run's tail exactly (canonical JSON
byte-identical) and the reloaded run must end on the same final state.
A second write/reload edge at round 5 checks that recomposing from a
RE-PARSED image is byte-identical to building from the original.

DECLARED UNMODELED (BUILD_SPINE.md B48): the per-faction energy ledger is a
side channel (`energy0=`) because the .SAV faction-energy field is not a
pinned save field (B6 ASSUMED); cur/tf round-trip only at the boundary state
the headless engine stops in; only fields savewriter already models are
exercised; no mid-round save.  No /proc, no gdb, no Wine, no game binary.
"""
import hashlib
import json
import os
import sys
import tempfile

from . import headless as sohead
from . import save as sosave
from . import savewriter as sow

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULTS = {
    "sav": os.path.join(ROOT, "programs", "saves", "m54b_clean.SAV"),
    "map": os.path.join(ROOT, "programs", "maps", "planet.MP"),
    "rules": os.path.join(ROOT, "data", "alpha.json"),
}
OUT = os.environ.get("B48_OUT") or os.path.join(ROOT, "evidence", "b48_roundtrip.txt")
TOTAL, SPLIT, MID = 8, 3, 5          # MID = SPLIT + 2 (second write/reload edge)
PINS = {"sav": "74d0f44ab9b9290b", "map": "24b1a6b018f0aadd",
        "rules": "bac04f33eb692085"}


def sha16(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def tail_norm(hist, offset):
    """Renumber a continuation's rounds onto the direct run's round axis."""
    out = []
    for h in hist:
        h2 = dict(h)
        h2["round"] = h["round"] + offset
        out.append(h2)
    return out


def energy_of(state):
    return {int(k): int(v) for k, v in state["final"]["energy"].items()}


def base_key(sv):
    return [(b["x"], b["y"], b["own4"], b["fac"], b["name"]) for b in sv.bases]


def unit_key(sv):
    return [(u["x"], u["y"], u["flag"], u["type"], u["owner"]) for u in sv.units]


def build(paths):
    out = []
    W = out.append
    sv0 = sosave.parse(paths["sav"])
    W("B48 roundtrip  sav=%s map=%s rules=%s"
      % tuple(os.path.basename(paths[k]) for k in ("sav", "map", "rules")))
    W("seed: year %d n_bases %d n_units %d own %d %dx%d %d B sha %s"
      % (sv0.year, sv0.n_bases, sv0.n_units, sv0.own_player, sv0.width,
         sv0.height, sv0.size, sha16(paths["sav"])))
    W("plan: total %d turns, split at %d, second edge at %d" % (TOTAL, SPLIT, MID))

    # ---- direct run: the oracle ----
    svd, engd, std, _bd = sohead.simulate(paths["sav"], paths["map"],
                                          paths["rules"], TOTAL)
    vg_d = sohead.validate(svd, engd, std, TOTAL)

    # ---- first leg + write + reload through sim.save ----
    svf, engf, stf, _bf = sohead.simulate(paths["sav"], paths["map"],
                                          paths["rules"], SPLIT)
    by, bc, bt = stf["final"]["year"], stf["final"]["cur"], stf["final"]["tf"]
    img1 = sow.build_image(sv0, year=by, cur=bc, tf=bt)
    diff1 = sorted(sow.diff_offsets(sv0.data, img1))
    modeled_bad = sow.modeled_diff_check(sv0.data, img1)
    tail1 = img1[sv0.tail_off:] == sv0.data[sv0.tail_off:]
    img1_sha = hashlib.sha256(img1).hexdigest()

    with tempfile.TemporaryDirectory(prefix="b48_") as tmpd:
        p1 = os.path.join(tmpd, "b48_reloaded.SAV")
        with open(p1, "wb") as fh:
            fh.write(img1)
        sv1 = sosave.parse(p1)
        cur1 = sosave._u32(sv1.data, sow.OFF_CUR)
        tf1 = sosave._u32(sv1.data, sow.OFF_TF) & sow.TF_MODEL_BIT
        lo, hi = sv0.units_off, sv0.bases_off + sosave.BASE_LEN * sv0.n_bases
        rec1 = (base_key(sv1) == base_key(sv0) and unit_key(sv1) == unit_key(sv0)
                and sv1.data[lo:hi] == sv0.data[lo:hi]
                and len(sv1.data[lo:hi]) == hi - lo)

        # ---- continuation with the carried ledger ----
        en_f = energy_of(stf)
        sv2, eng2, st2, _b2 = sohead.simulate(p1, paths["map"], paths["rules"],
                                              TOTAL - SPLIT, energy0=en_f)
        vg2 = sohead.validate(sv2, eng2, st2, TOTAL - SPLIT)
        cont_json = canon(tail_norm(st2["history"], SPLIT))
        dir_json = canon(std["history"][SPLIT:])
        cont_sha = hashlib.sha256(cont_json.encode()).hexdigest()[:16]
        dir_sha = hashlib.sha256(dir_json.encode()).hexdigest()[:16]

        # ---- rivals: no energy carry; continuation from the ORIGINAL image ----
        _svr, _engr, str_, _br = sohead.simulate(p1, paths["map"], paths["rules"],
                                                 TOTAL - SPLIT)
        rv = tail_norm(str_["history"], SPLIT)
        econ_diff, econ_only = 0, True
        for hr, hd in zip(rv, std["history"][SPLIT:]):
            if (hr["round"], hr["year"], hr["engine_states"]) != \
                    (hd["round"], hd["year"], hd["engine_states"]):
                econ_only = False
            for er, ed in zip(hr["economy"], hd["economy"]):
                if er != ed:
                    econ_diff += 1
                    if {k: v for k, v in er.items()
                            if k not in ("energy_before", "energy_after")} != \
                       {k: v for k, v in ed.items()
                            if k not in ("energy_before", "energy_after")}:
                        econ_only = False
        econ_only = econ_only and len(rv) == len(std["history"][SPLIT:])
        _svo, _engo, sto, _bo = sohead.simulate(paths["sav"], paths["map"],
                                                paths["rules"], TOTAL - SPLIT)

        # ---- second write/reload edge at round MID ----
        sv3, eng3, st3, _b3 = sohead.simulate(p1, paths["map"], paths["rules"],
                                              MID - SPLIT, energy0=en_f)
        m_y, m_c, m_t = st3["final"]["year"], st3["final"]["cur"], st3["final"]["tf"]
        img2 = sow.build_image(sv1, year=m_y, cur=m_c, tf=m_t)
        ref2 = sow.build_image(sv0, year=m_y, cur=m_c, tf=m_t)
        p2 = os.path.join(tmpd, "b48_reloaded2.SAV")
        with open(p2, "wb") as fh:
            fh.write(img2)
        sv4, eng4, st4, _b4 = sohead.simulate(p2, paths["map"], paths["rules"],
                                              TOTAL - MID, energy0=energy_of(st3))
        yr2 = sosave.parse(p2).year
        sv2_ok = yr2 == m_y

    cont1 = canon(tail_norm(st4["history"], MID)) == canon(std["history"][MID:])
    W("")
    W("== direct run vs round-tripped run ==")
    W("direct %d turns: year %d -> %d, validate %s, %d factions"
      % (TOTAL, svd.year, engd.year, sorted(o for _n, o, _d in vg_d),
         len(std["final"]["energy"])))
    W("leg1 %d turns: year %d, cur %d, tf %d, energy %s"
      % (SPLIT, by, bc, bt, {k: en_f[k] for k in sorted(en_f)}))
    W("image1 %d B sha %s | diff offsets %s | modeled-only %s | tail identical %s"
      % (len(img1), img1_sha[:16], diff1, not modeled_bad, tail1))
    W("reloaded: year %d cur %d tfbit %d n_bases %d n_units %d %dx%d tail_len %d records_equal %s"
      % (sv1.year, cur1, tf1, sv1.n_bases, sv1.n_units, sv1.width, sv1.height,
         sv1.tail_len, rec1))
    W("continuation %d turns: year %d -> %d, final == direct: %s, validate %s"
      % (TOTAL - SPLIT, sv2.year, eng2.year,
         st2["final"] == std["final"], sorted(o for _n, o, _d in vg2)))
    W("tail history canonical sha %s == direct %s (byte-identical %s)"
      % (cont_sha, dir_sha, cont_json == dir_json))
    W("rival no-energy-carry: differing economy rows %d | rival no-reload: final year %d (direct %d)"
      % (econ_diff, sto["final"]["year"], std["final"]["year"]))
    W("edge2 at round %d: image2 == build_image from original %s; reloaded year %d == %d (%s); "
      "continuation[t4] == direct[%d:] %s"
      % (MID, img2 == ref2, yr2, m_y, sv2_ok, MID, cont1))
    table = "\n".join(out) + "\n"
    digest = hashlib.sha256(table.encode()).hexdigest()
    return {"sv0": sv0, "sv1": sv1, "std": std, "stf": stf, "st2": st2, "st3": st3,
            "st4": st4, "sto": sto, "engd": engd, "eng2": eng2, "vg_d": vg_d,
            "vg2": vg2, "img1": img1, "img1_sha": img1_sha, "diff1": diff1,
            "modeled_bad": modeled_bad, "tail1": tail1, "cur1": cur1, "tf1": tf1,
            "rec1": rec1, "by": by, "bc": bc, "bt": bt, "en_f": en_f,
            "cont_json": cont_json, "dir_json": dir_json, "cont_sha": cont_sha,
            "dir_sha": dir_sha, "econ_diff": econ_diff, "econ_only": econ_only,
            "img2_eq": img2 == ref2,
            "cont1": cont1, "sv2_ok": sv2_ok, "yr2": yr2, "table": table, "digest": digest}


def acceptance(paths, results):
    f = build(paths)
    a = results.append
    bad = [k for k in PINS if sha16(paths[k]) != PINS[k]]
    a(("G0 pins: all %d recorded inputs sha256[:16]-pinned (mismatches %s)"
       % (len(PINS), bad), not bad))
    st = f["std"]
    VMAP = ["year-increments-per-B3", "ends-in-human-phase",
            "economy-every-round-per-faction", "energy-floor-zero"]
    vg_dn = [n for n, _o, _d in f["vg_d"]]
    vg_d = [o for _n, o, _d in f["vg_d"]]
    a(("G1 direct run: %d turns year %d -> %d, B6 validate %s by name %s, %d factions "
       "x %d rounds, history %d"
       % (TOTAL, f["sv0"].year, f["engd"].year, vg_d, vg_dn,
          len(st["final"]["energy"]), TOTAL, len(st["history"])),
       f["engd"].year - f["sv0"].year == TOTAL and vg_d == [True] * 4
       and vg_dn == VMAP and len(st["history"]) == TOTAL
       and all(len(h["economy"]) == 7 for h in st["history"])
       and len(st["final"]["energy"]) == 7))
    pre = canon(f["stf"]["history"]) == canon(st["history"][:SPLIT])
    # energy after SPLIT must equal the direct run's ledger after round SPLIT-1
    dir_e = {str(e["faction"]): e["energy_after"] for e in st["history"][SPLIT - 1]["economy"]}
    a(("G2 split prefix %d turns == direct history[0:%d] byte-identical (%s), ends "
       "year %d, energy ledger == direct round %d"
       % (SPLIT, SPLIT, pre, f["stf"]["final"]["year"], SPLIT - 1),
       pre and f["stf"]["final"]["year"] == f["sv0"].year + SPLIT
       and f["stf"]["final"]["energy"] == dir_e))
    want = [sow.OFF_YEAR + k for k in (0, 1)
            if ((f["by"] >> (8 * k)) & 0xFF)
            != ((f["sv0"].year >> (8 * k)) & 0xFF)]
    a(("G3 written image: %d B == seed size, diff offsets %s == literal [84] (year "
       "0x0866 -> 0x0869; expected %s, nonempty %s), all inside modeled spans %s, tail "
       "after bases identical %s, sha %s != seed"
       % (len(f["img1"]), f["diff1"], want, bool(want), not f["modeled_bad"],
          f["tail1"], f["img1_sha"][:16]),
       len(f["img1"]) == f["sv0"].size and f["diff1"] == want == [84] and bool(want)
       and f["sv0"].year == 2150 and f["by"] == 2153
       and (f["sv0"].data[84], f["img1"][84]) == (0x66, 0x69)
       and f["sv0"].data[85] == f["img1"][85] == 0x08
       and not f["modeled_bad"] and f["tail1"]
       and f["img1_sha"] != hashlib.sha256(f["sv0"].data).hexdigest()))
    a(("G4 reload through sim.save.parse: year %d == %d, cur %d == 3, tf bit %d == 0, "
       "bases %d, units %d, %dx%d, tail_len %d, full unit+base record bytes equal %s"
       % (f["sv1"].year, f["by"], f["cur1"], f["tf1"], f["sv1"].n_bases,
          f["sv1"].n_units, f["sv1"].width, f["sv1"].height, f["sv1"].tail_len,
          f["rec1"]),
       f["sv1"].year == f["by"] == f["sv0"].year + SPLIT == 2153
       and f["cur1"] == f["bc"] == 3 and f["tf1"] == f["bt"] == 0
       and f["sv1"].n_bases == f["sv0"].n_bases == 18
       and f["sv1"].n_units == f["sv0"].n_units == 67
       and (f["sv1"].width, f["sv1"].height) == (f["sv0"].width, f["sv0"].height) == (64, 64)
       and f["sv1"].tail_len == 10800 and f["rec1"]))
    vg2n = [n for n, _o, _d in f["vg2"]]
    vg2 = [o for _n, o, _d in f["vg2"]]
    a(("G5 continuation %d turns from the reloaded image: history == direct[%d:] "
       "byte-identical (%s == %s), final == direct %s, year %d == direct %d, validate %s"
       % (TOTAL - SPLIT, SPLIT, f["cont_sha"], f["dir_sha"],
          f["st2"]["final"] == st["final"], f["st2"]["final"]["year"],
          st["final"]["year"], vg2n),
       f["cont_json"] == f["dir_json"] and f["st2"]["final"] == st["final"]
       and f["st2"]["final"]["year"] == st["final"]["year"] == f["sv0"].year + TOTAL
       and vg2 == [True] * 4 and vg2n == VMAP
       and len(f["st2"]["history"]) == TOTAL - SPLIT))
    a(("G6 discriminating: continuation WITHOUT the carried ledger differs from the "
       "direct tail on %d (round,faction) economy rows (> 0), energy fields ONLY "
       "(clock/states/gross/upkeep/net equal: %s)" % (f["econ_diff"], f["econ_only"]),
       f["econ_diff"] > 0 and f["econ_only"]))
    a(("G7 discriminating: no-reload rival from the original save ends year %d != "
       "direct %d (the reloaded image's year %d drives the %d-turn continuation)"
       % (f["sto"]["final"]["year"], st["final"]["year"],
          f["sv1"].year, TOTAL - SPLIT),
       f["sto"]["final"]["year"] == f["sv0"].year + (TOTAL - SPLIT)
       and f["sto"]["final"]["year"] != st["final"]["year"]
       and f["sv1"].year == f["by"] == f["sv0"].year + SPLIT))
    a(("G8 second edge at round %d: image2 == build_image from the original %s, "
       "reloaded year %d == %d, continuation == direct[%d:] %s"
       % (MID, f["img2_eq"], f["yr2"], f["st3"]["final"]["year"], MID, f["cont1"]),
       f["img2_eq"] and f["sv2_ok"] and f["yr2"] == f["st3"]["final"]["year"]
       and f["cont1"]))
    g = build(paths)
    a(("G9 determinism: two builds, digest %s == %s, written-image sha %s == %s, "
       "image bytes equal %s, canonical continuation state equal %s"
       % (f["digest"][:16], g["digest"][:16], f["img1_sha"][:16],
          g["img1_sha"][:16], g["img1"] == f["img1"],
          g["cont_json"] == f["cont_json"]
          and g["st2"]["final"] == f["st2"]["final"]),
       g["digest"] == f["digest"] and g["img1_sha"] == f["img1_sha"]
       and g["img1"] == f["img1"] and g["cont_json"] == f["cont_json"]
       and g["st2"]["final"] == f["st2"]["final"]))
    f["digest2"], f["img_sha2"] = g["digest"], g["img1_sha"]
    return f


def main(argv=None):
    results = []
    f = acceptance(DEFAULTS, results)
    print(f["table"], end="")
    for name, ok in results:
        print(("  ok   " if ok else "  BAD  ") + name)
    bad = [n for n, ok in results if not ok]
    if bad:
        print("FAIL B48: %d/%d gates failed: %s"
              % (len(bad), len(results), "; ".join(bad)))
        return 1
    line = "PASS B48: %d/%d gates  digest %s" % (len(results), len(results),
                                                 f["digest"][:16])
    print(line)
    with open(OUT, "w") as fh:
        fh.write(f["table"])
        for name, ok in results:
            fh.write("  ok   " + name + "\n")
        fh.write("digest %s / %s (two in-process builds; image sha %s / %s)\n"
                 % (f["digest"][:16], f["digest2"][:16],
                    f["img1_sha"][:16], f["img_sha2"][:16]))
        fh.write(line + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

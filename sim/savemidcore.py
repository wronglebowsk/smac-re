"""sim.savemidcore - rung B80 (slice P39): mid-run .SAV compose / re-parse / reload.

Composes a .SAV image from the live B44 World state with the B8 writer (savewriter
build_image), re-parses it with sim.save, rebuilds World/Engine/HumanSlot from the
parsed container alone and continues the loop.  NO /proc, NO gdb, NO Wine.
"""
import hashlib
import json
import struct

from . import ai as soai
from . import base as sobase
from . import checkpoint as socp
from . import humanparity as sohp
from . import queue as soq
from . import save as sosave
from . import savewriter as sow
from . import turn as soturn

HOME_OFF = 0x2E
BLK_ATTRS = (("energy", 0x220), ("acc", 0x3C8), ("thr", 0x3D0), ("rem", 0x3D8),
             ("mult", 0x274), ("tech", 0x1AC))
BODY_KEYS = ("energy", "acc", "thr", "rem", "mult", "tech", "techs")


def sha16_bytes(blob):
    return hashlib.sha256(blob).hexdigest()[:16]


def sha16_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def _i32(b, o):
    return struct.unpack_from("<i", b, o)[0]


def _u32(b, o):
    return struct.unpack_from("<I", b, o)[0]


def block_arrays(data):
    return {name: [_i32(data, soai.BLOCK_A_OFF + soai.BLK_STRIDE * f + off)
                   for f in range(8)] for name, off in BLK_ATTRS}


def engine_from_save(sv):
    """Engine state read from the container's own header bytes."""
    d = sv.data
    return soturn.Engine(sv.year, human=sv.own_player, cur=_u32(d, sow.OFF_CUR),
                         tf=_u32(d, sow.OFF_TF) & sow.TF_MODEL_BIT)


def eng_dict(eng):
    return {"year": eng.year, "cur": eng.cur, "tf": eng.tf, "human": eng.human}


def _bitmap(facs):
    bm = [0, 0, 0, 0]
    for f in facs:
        f = int(f)
        if 0 <= f < 32:
            bm[f // 8] |= 1 << (f % 8)
    return bm


def _new_base_raw(b):
    """A grown base's complete 304-B record composed from the live model."""
    q = b["q"]
    raw = bytearray(sosave.BASE_LEN)
    own = int(b["owner"])
    fac = int(b.get("fac", own))
    struct.pack_into("<HH", raw, 0, int(b["x"]), int(b["y"]))
    raw[4], raw[5] = own % 256, fac % 256
    raw[6] = int(b["pop"]) % 256
    raw[7] = int(b.get("growth", 0)) % 256
    nm = b["name"].encode("latin-1")[:30]
    raw[19:19 + len(nm)] = nm
    raw[19 + len(nm)] = 0
    struct.pack_into("<i", raw, 0x40, int(b["storage"]))
    struct.pack_into("<i", raw, 0x4c, int(q.pending))
    for k, v in enumerate(q.slots):
        struct.pack_into("<i", raw, 0x50 + 4 * k, int(v))
    raw[0x8c:0x90] = bytes(_bitmap(b["facilities"]))
    struct.pack_into("<i", raw, 0xd0, int(b["d0"]))
    struct.pack_into("<i", raw, 0xfc, int(b.get("gross", 0)))
    struct.pack_into("<i", raw, 0x104, int(b.get("b104", 0)))
    return bytes(raw)


def _dword_writes(bi, roff, val):
    p = struct.pack("<i", int(val))
    return [(bi, roff + k, p[k]) for k in range(4)]


def _unit_record(sv0, u):
    """One 52-B unit record: surviving originals lifted + modeled fields patched;
    grown units composed (home -1 default, rest zero)."""
    if "off" in u:
        rec = bytearray(sv0.data[u["off"]:u["off"] + sosave.UNIT_LEN])
    else:
        rec = bytearray(sosave.UNIT_LEN)
        struct.pack_into("<h", rec, HOME_OFF, -1)
    struct.pack_into("<HH", rec, 0, int(u["x"]), int(u["y"]))
    struct.pack_into("<I", rec, 4, int(u.get("flag", 0)))
    struct.pack_into("<H", rec, 10, int(u["type"]))
    rec[14] = int(u["owner"]) % 256
    if "home" in u:
        struct.pack_into("<h", rec, HOME_OFF, int(u["home"]))
    return bytes(rec)


def compose_mid(start_path, w, eng):
    """Write the live World state at the boundary as a mid-run .SAV image."""
    sv0 = sosave.parse(start_path)
    overrides, bws = [], []
    for i, b in enumerate(w.bases):
        own = int(b["owner"])
        fac = int(b.get("fac", own))
        q = b["q"]
        off = b.get("off", -1)
        if off >= 0 and off != sv0.bases_off + sosave.BASE_LEN * i:
            raise ValueError("original base %d (off %d) is not start record %d"
                             % (i, off, i))
        ov = {"x": int(b["x"]), "y": int(b["y"]), "own4": own, "fac": fac,
              "queue": {"st": int(b["storage"]), "pen": int(q.pending),
                        "slots": [int(v) for v in q.slots], "d0": int(b["d0"])}}
        if off < 0:
            ov["raw"] = _new_base_raw(b)
        overrides.append(ov)
        bws.append((i, 6, int(b["pop"]) % 256))
        bws.extend(_dword_writes(i, 0xfc, b.get("gross", 0)))
        bws.extend(_dword_writes(i, 0x104, b.get("b104", 0)))
        bm = _bitmap(b["facilities"])
        for k in range(4):
            bws.append((i, 0x8c + k, bm[k]))
    block_writes = []
    for name, off in BLK_ATTRS:
        arr = getattr(w, name)
        for f in range(8):
            block_writes.append((soai.BLK_STRIDE * f + off, int(arr[f])))
    unit_records = [_unit_record(sv0, u) for u in w.units]
    return sow.build_image(sv0, year=int(eng.year), cur=int(eng.cur), tf=int(eng.tf),
                           block_writes=block_writes, bases_override=overrides,
                           base_writes=bws, unit_records=unit_records)


def read_mid(path):
    """Parse the mid image with sim.save and expose every modeled field."""
    sv = sosave.parse(path)
    d = sv.data
    arr = block_arrays(d)
    bases = []
    for i in range(sv.n_bases):
        off = sv.bases_off + sosave.BASE_LEN * i
        rec = d[off:off + sosave.BASE_LEN]
        ub = sv.base(i)
        dec = sobase.decode(d, off, i)
        q = soq.Queue(slots=list(struct.unpack_from("<10i", rec, soq.HEAD_OFF)),
                      pending=_i32(rec, soq.PENDING_OFF))
        bases.append({"dec": dec, "x": ub["x"], "y": ub["y"], "own4": ub["own4"],
                      "fac": ub["fac"], "q": q, "d0": _i32(rec, 0xd0)})
    units = []
    for u in sv.units:
        uu = dict(u)
        uu["home"] = struct.unpack_from("<h", d, u["off"] + HOME_OFF)[0]
        units.append(uu)
    return {"sv": sv, "eng": engine_from_save(sv), "arr": arr, "bases": bases,
            "units": units}


def build_reloaded_slot(mid_path):
    """The B66 human slot rebuilt from the mid image's own bytes."""
    st = sohp.save_state(mid_path)
    price = sohp.parse_price(sohp.M56)["price"]
    loss_rounds = sohp.recorded_loss_rounds(sohp.golden_series(sohp.load_rows(sohp.GOLDEN)))
    return sohp.HumanSlot(st, price, loss_rounds)


def reload_from_mid(mid_path, start_path, map_path, rules_path):
    """Rebuild World / Engine / HumanSlot from the parsed container alone."""
    sv = sosave.parse(mid_path)
    t0 = block_arrays(sosave.parse(start_path).data)["tech"]
    w = soai.World(mid_path, map_path, rules_path)
    w.techs = [w.tech[f] - t0[f] for f in range(8)]
    eng = engine_from_save(sv)
    slot = build_reloaded_slot(mid_path)
    return w, eng, slot


def continue_from_mid(mid_path, start_path, mode, seed, turns, n_at, map_path,
                      rules_path, exp, cap):
    """Continue rounds n_at..turns-1 from the reloaded container."""
    w, eng, slot = reload_from_mid(mid_path, start_path, map_path, rules_path)
    payload = socp.capture_run(mode, seed, turns, n_at, mid_path, map_path, rules_path,
                               w, eng, cap["counts"], cap["events"], cap["econ"],
                               cap["research"], exp, slot, cap["snaps"])
    snaps = [dict(s) for s in cap["snaps"]]
    res = soai.simulate(mid_path, map_path, rules_path, turns, snapshots=snaps,
                        expansion=exp, slot_hook=slot, resume=payload)
    return {"res": res, "snaps": snaps, "world": w, "eng": eng, "slot": slot,
            "payload": payload}


def body_of(snaps, res):
    w = res["world"]
    return {"observables": [dict(s) for s in snaps], "events": res["events"],
            "final": {"year": res["engine"].year, "cur": res["engine"].cur,
                      "tf": res["engine"].tf, "n_bases": len(w.bases),
                      "n_units": len(w.units), "energy": list(w.energy),
                      "techs": list(w.techs), "econ_rows": len(res["econ"]),
                      "research_rows": len(res["research"])}}


def body_digest(body):
    blob = json.dumps(body, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode()).hexdigest()[:16], blob


def obs_of(snaps, human=3):
    return [{"turn": s["turn"], "year": s["year"],
             "n_bases": sum(s["factions"][str(f)]["bases"] for f in range(8)),
             "bases_ours": s["factions"][str(human)]["bases"],
             "units_ours": s["factions"][str(human)]["units"]} for s in snaps]


def unit_desc(units, ids, human):
    """Ordered (x, y, type, owner) descriptors for a slot's live unit ids."""
    out = []
    for uid in ids:
        hits = [u for u in units if u.get("i") == uid and u["owner"] == human]
        if len(hits) != 1:
            raise ValueError("unit id %r matches %d units" % (uid, len(hits)))
        u = hits[0]
        out.append((u["x"], u["y"], u["type"], u["owner"]))
    return out


def tamper(mid, image, kind, base_i=None):
    """Apply one declared byte tamper to a copy of the mid image."""
    d = bytearray(image)
    sv = mid["sv"]
    if kind == "year":
        o = sow.OFF_YEAR
        struct.pack_into("<H", d, o, struct.unpack_from("<H", d, o)[0] + 1)
    elif kind == "energy":
        o = soai.BLOCK_A_OFF + soai.BLK_STRIDE * 3 + 0x220
        struct.pack_into("<i", d, o, _i32(d, o) + 1)
    elif kind == "storage":
        o = sv.bases_off + sosave.BASE_LEN * int(base_i) + 0x40
        struct.pack_into("<i", d, o, _i32(d, o) + 100)
    else:
        raise ValueError("unknown tamper %r" % (kind,))
    return bytes(d)

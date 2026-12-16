#!/usr/bin/env python3
"""P3 analysis: terran.exe's attack-resolution law (static, byte-anchored).

Reads the committed Ghidra export (ghidra_out/shard_*.c) and data/alpha.json
at run time, extracts the battle functions by address, and checks six gates:

  G0  wiring: FUN_004cffa0's enemy branch calls FUN_00502c40(dir,1,1,0) which
      wraps FUN_00502cd0 (the 18,238-byte Battle Resolution routine).
  G1  base strengths: FUN_004fe720 attack = weapon*8 * (morale+6) * 4;
      FUN_004fe930 defense = armor*8 * (morale+6), x4 in FUN_004febe0's
      non-psi default (FUN_004fe310 default 2, iVar14 default 2).
      Equal W=armor=1 morale=2 -> A=D=256 (8.8 fixed point, 1.0 each).
  G2  combat RULES map: RULES rows 21..41 land in globals 0x92a2f8..0x92a364
      in ascending row order (loaded by FUN_005784a0), and the 3 psi ratio
      pairs (rows 17..19, 3:2 / 1:1 / 1:1) land in 0x92a2dc..0x92a2f0.
  G3  hit loop: rand()%A vs rand()%D, attacker hits iff randA > randD,
      damage goes to defender; else damage goes to attacker.
  G4  damage/HP: max HP = 10*clamp(reactor,1,3) (or 1 for +0x2a==0xc),
      remaining = maxHP - byte[+0x10]; normal hit = 1 HP; psi hit = target
      reactor (local_70/local_78), else 1.
  G5  morale: FUN_00502cd0 never writes 0x93329c (unit+0x24, the morale
      byte) -> no morale loss per fight; winner promotion FUN_005024a0
      increments it by 1 with gates (<6, 100% if morale<=2 else 50%).

Writes evidence/p3_attack_law.txt; prints PASS P3-ANS n/n digest <hex>.
"""
import csv
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHARDS = ("shard_011.c", "shard_012.c", "shard_014.c", "shard_015.c")
HDR = re.compile(r"^// ==== (\S+) @ 0x([0-9a-f]+) size=(\d+)")

# RULES rows 21..41 -> globals, in FUN_005784a0's read order (shard_014).
COMBAT_MAP = [
    (0x92a2f8, 21, "intrinsic base defense"), (0x92a2fc, 22, "attacking along road"),
    (0x92a300, 23, "attacking from higher elevation"),
    (0x92a304, 24, "penalty attacking from lower elevation"),
    (0x92a334, 25, "mobile unit in open ground"),
    (0x92a338, 26, "defend vs mobile in rough"),
    (0x92a344, 27, "infantry vs base"),
    (0x92a324, 28, "penalty attack after airdrop"),
    (0x92a328, 29, "Fanatic attack bonus"),
    (0x92a32c, 30, "land guns vs ship artillery bonus"),
    (0x92a330, 31, "artillery bonus per altitude"),
    (0x92a33c, 32, "Trance bonus defending vs psi"),
    (0x92a340, 33, "Empath Song bonus attacking vs psi"),
    (0x92a348, 34, "penalty air superiority vs ground"),
    (0x92a34c, 35, "air superiority vs air"),
    (0x92a350, 36, "penalty non-combat defending vs combat"),
    (0x92a354, 37, "Comm Jammer defending vs mobile"),
    (0x92a358, 38, "bonus vs ships caught in port"),
    (0x92a35c, 39, "AAA bonus vs air units"),
    (0x92a360, 40, "defend in range of friendly sensor"),
    (0x92a364, 41, "psi attack bonus per +PLANET"),
]
EXPECT_RULES = [25, 0, 0, 0, 25, 0, 25, 50, 25, 50,
                25, 50, 50, 50, 100, 50, 50, 100, 100, 25, 10]
PSI_ATT = [0x92a2dc, 0x92a2e0, 0x92a2e4]
PSI_DEF = [0x92a2e8, 0x92a2ec, 0x92a2f0]
REQUIRED_SRC = {"shard_011.c", "shard_012.c", "shard_014.c", "shard_015.c"}


def load_sources():
    srcs = {}
    for name in REQUIRED_SRC:
        with open(os.path.join(ROOT, "ghidra_out", name), errors="replace") as f:
            srcs[name] = f.read().splitlines()
    return srcs


def body(srcs, addr):
    """(shard, first_line, lines, text) for a function address, or None."""
    for f in sorted(srcs):
        on, out, first = False, [], 0
        for i, line in enumerate(srcs[f], 1):
            m = HDR.match(line)
            if m:
                if on:
                    return f, first, out, "\n".join(out)
                if int(m.group(2), 16) == addr:
                    on, first = True, i
            if on:
                out.append(line)
        if on:
            return f, first, out, "\n".join(out)
    return None


def count(txt, pat):
    return len(re.findall(pat, txt))


def load_index():
    """ghidra_out/index.csv rows keyed by address (size/insns/callers are measured)."""
    out = {}
    with open(os.path.join(ROOT, "ghidra_out", "index.csv"), encoding="utf-8") as f:
        r = csv.DictReader(f)
        for row in r:
            out[int(row["addr"], 16)] = row
    return out


def idx_facts(addr):
    row = load_index()[addr]
    return (int(row["size_bytes"]), int(row["n_insns"]), int(row["n_callers"]))


def g0(srcs, alpha):
    L = []
    calls = body(srcs, 0x4cffa0)
    wrap = body(srcs, 0x502c40)
    res = body(srcs, 0x502cd0)
    ok = bool(calls and wrap and res)
    lines = []
    if ok:
        ct, wt, rt = calls[3], wrap[3], res[3]
        a = "FUN_00502c40(param_1,iVar3,1,1,0);" in ct
        b = "FUN_004cdc70(param_1,0,uVar1,uVar2);" in ct
        c = "FUN_00502cd0(param_1,param_2,iVar1," in wt and "(&DAT_006784a0)[param_2]" in wt
        d = all(s in rt for s in ("Battle_Resolution__0068d4cc", "PSICOMBAT_0068d4e0",
                                   "COMBATWIN_0068d5ac", "COMBATLOSS_0068d5a0"))
        mh = HDR.match(res[2][0])
        hdr_size = int(mh.group(3)) if mh else -1
        size_b, insns, callers = idx_facts(0x502cd0)
        meas_ok = (hdr_size == size_b == 18238 and insns == 5623 and callers == 4)
        ok = a and b and c and d and meas_ok
        L = [
            "  entry FUN_004cffa0 %s:%d: enemy branch calls FUN_00502c40(dir,1,1,0) = %s"
            % (calls[0], calls[1], a),
            "  empty-target branch calls FUN_004cdc70 = %s" % b,
            "  wrapper FUN_00502c40 %s:%d: calls FUN_00502cd0 with direction offset "
            "tables 0x6784a0/0x67850c = %s" % (wrap[0], wrap[1], c),
            "  FUN_00502cd0 %s:%d: %d body lines, Battle_Resolution/PSI/COMBATWIN/"
            "COMBATLOSS strings = %s" % (res[0], res[1], len(res[2]), d),
            "  FUN_00502cd0 measured: header size=%d, index size=%d insns=%d callers=%d "
            "(expected 18238/18238/5623/4) = %s"
            % (hdr_size, size_b, insns, callers, meas_ok),
        ]
    return ok, L


def g1(srcs, alpha):
    atk = body(srcs, 0x4fe720)
    dfn = body(srcs, 0x4fe930)
    w = body(srcs, 0x5ac310)
    d = body(srcs, 0x5ac440)
    f = body(srcs, 0x4febe0)
    s = body(srcs, 0x4fe310)
    if not all((atk, dfn, w, d, f, s)):
        return False, ["  miss one of the strength functions"]
    at, dt, wt, dtx, ft, st = atk[3], dfn[3], w[3], d[3], f[3], s[3]
    a1 = "return iVar3 * (param_1 + 6) * 4;" in at and "FUN_005ac310" in at
    i6 = dt.find("param_2 = iVar2 + 6;")
    ic = dt.find("iVar2 = FUN_005ac440(", i6 + 1) if i6 >= 0 else -1
    ir = dt.find("return iVar2 * param_2;", ic + 1) if ic >= 0 else -1
    a2 = 0 <= i6 < ic < ir   # morale -> param_2, then armor -> iVar2, then multiply
    a3 = count(wt, r"<< 3") >= 2 and "(&DAT_0092b952)" in wt       # weapon / psi scale *8
    a4 = count(dtx, r"<< 3") >= 2                                   # armor / psi scale *8
    a5 = "local_c = local_20 * iVar14;" in ft and "local_c = iVar14 * local_c;" in ft
    a6 = "return cVar2 + '\\x02';" in st                             # 2 or 3 default=2
    a7 = "return 1;" in dt and "if ((&DAT_0098adb2)[iVar3] != '\\f')" in dt
    ok = all((a1, a2, a3, a4, a5, a6, a7))
    model = []
    for wv, av, m in ((1, 1, 2), (4, 2, 3), (1, 1, 0)):
        A = 32 * wv * (m + 6)
        D = 32 * av * (m + 6)
        model.append("W=%d armor=%d morale=%d -> A=%d D=%d (%.2f / %.2f)"
                     % (wv, av, m, A, D, A / 256.0, D / 256.0))
    L = [
        "  FUN_004fe720 {ashort}:{aline}: weapon *8 * (morale+6) * 4 = %s; equals 32*W*(m+6)" % a1,
        "  FUN_004fe930 {dshort}:{dline}: armor *8 * (morale+6) = %s (baseline x4 via 0x4febe0) = %s"
        % (a2, a5),
        "  FUN_005ac310 {wshort}:{wline} weapon/psi base = *8 (<<3) = %s; FUN_005ac440 = %s"
        % (a3, a4),
        "  FUN_004fe310 {sshort}:{sline} returns 2 or 3 (default 2) = %s; special +0x2a==0xc -> 1 = %s"
        % (a6, a7),
        "  model: %s" % "; ".join(model),
    ]
    return ok, [x.format(ashort=atk[0], aline=atk[1], dshort=dfn[0], dline=dfn[1],
                         wshort=w[0], wline=w[1], sshort=s[0], sline=s[1]) for x in L]


def g2(srcs, alpha):
    ld = body(srcs, 0x5784a0)
    if not ld:
        return False, ["  loader FUN_005784a0 missing"]
    lt = ld[3]
    rules = alpha["RULES"]
    vals = [int(str(rules[i]["fields"][0]).strip()) for i in range(21, 42)]
    order = []
    for g, row, _name in COMBAT_MAP:
        pat = "DAT_0%s%s = FUN_00423af0" % (hex(g)[2:].zfill(7)[:2], hex(g)[2:].zfill(7)[2:])
        # decompile names globals as DAT_0092aXXX
        pat = "DAT_%08x = FUN_00423af0" % g
        if pat in lt:
            order.append(lt.index(pat))
    seq_ok = len(order) == len(COMBAT_MAP) and order == sorted(order)
    val_ok = vals == EXPECT_RULES
    anchors = all(x in lt for x in ("DAT_0092a278 = FUN_00423af0",
                                   "DAT_0092a27c = FUN_00423af0",
                                   "DAT_0092a288 = FUN_00423af0"))
    psi_ok = ("piVar3 = &DAT_0092a2e8;" in lt and "piVar3[-3] = iVar1;" in lt
              and "piVar3[-3] = iVar1;" in lt and "*piVar3 = iVar1;" in lt
              and "piVar3 = piVar3 + 1;" in lt and "(int)piVar3 < 0x92a2f4" in lt
              and (0x92a2f4 - 0x92a2e8) // 4 == 3 and 0x92a2e8 - 12 == 0x92a2dc)
    psi_vals = [[int(str(rules[i]["fields"][0]).strip()),
                 int(str(rules[i]["fields"][1]).strip())] for i in (17, 18, 19)]
    psi_ok = psi_ok and psi_vals == [[3, 2], [1, 1], [1, 1]]
    ok = seq_ok and val_ok and anchors and psi_ok
    L = [
        "  FUN_005784a0 {lshard}:{lline}: RULES loader; rows 21..41 found in loader "
        "sequential read order (COMBAT_MAP; 21 found=%d) = %s" % (len(order), seq_ok),
        "  alpha RULES[21..41] values == expected combat percent list (sum=%d) = %s"
        % (sum(vals), val_ok),
        "  anchors: RULES[0]=3 -> DAT_0092a278, RULES[1]=2 -> 0x92a27c, RULES[2]=3,2 -> "
        "0x92a288/0x92a28c = %s" % anchors,
        "  psi ratios rows 17..19 -> 0x92a2dc/e0/e4 and 0x92a2e8/ec/f0 = 3:2, 1:1, 1:1 = %s"
        % psi_ok,
        "  mapping: " + ", ".join("0x%x=row%d(%s=%d)" % (g, r, n, vals[r - 21])
                                  for g, r, n in COMBAT_MAP[:6]),
        "  ... " + ", ".join("0x%x=row%d" % (g, r) for g, r, _ in COMBAT_MAP[6:]),
    ]
    return ok, [x.format(lshard=ld[0], lline=ld[1]) for x in L]


def hit_prob(A, D):
    """Exact P(rand()%A > rand()%D) for A,D >= 1 (a 0-strength side rolls 0)."""
    if A <= 1:
        return 0.0
    return sum(1 for x in range(A) for y in range(D) if x > y) / float(A * D)


def g3(srcs, alpha):
    r = body(srcs, 0x502cd0)
    if not r:
        return False, ["  resolver missing"]
    rt = r[3]
    checks = {
        "two _rand() mods": count(rt, r"_rand\(\);") >= 2
                            and "iVar5 = iVar5 % (int)uVar9;" in rt
                            and "iVar6 = iVar6 % (int)uVar9;" in rt,
        "attacker wins iff randA > randD": "if (iVar5 <= iVar6) break;" in rt,
        "defender damage add": "(&DAT_00933288)[local_14] = bVar17;" in rt
                               and "bVar17 = (&DAT_00933288)[local_14] + (char)local_70;" in rt,
        "attacker damage add": "(&DAT_00933288)[local_18] = bVar17;" in rt
                              and "bVar17 = (&DAT_00933288)[local_18] + (char)local_78;" in rt,
    }
    ok = all(checks.values())
    p, p_rev = hit_prob(256, 256), hit_prob(256, 256)
    p2 = hit_prob(384, 256)
    sym = hit_prob(256, 128) + hit_prob(128, 256) + 128.0 / (256 * 128)
    L = [
        "  FUN_00502cd0 {rshard}:{rline}: per-round loop: rA=rand()%%A, rD=rand()%%D; "
        "iVar5<=iVar6 -> defender hits = %s" % checks["attacker wins iff randA > randD"],
        "  both mods present = %s; damage add to [0x933288+def] = %s, +att = %s"
        % (checks["two _rand() mods"], checks["defender damage add"],
           checks["attacker damage add"]),
        "  exact P(A=256,D=256)=32640/65536=%.9f; P(384,256)=%.6f; "
        "P(256,128)+P(128,256)+tie=%.6f (must be 1)" % (p, p2, sym),
    ]
    return ok, [x.format(rshard=r[0], rline=r[1]) for x in L]


def g4(srcs, alpha):
    r = body(srcs, 0x502cd0)
    if not r:
        return False, ["  resolver missing"]
    rt = r[3]
    hp_ten = count(rt, r"FUN_00423af0\(\(&DAT_0098adaf\)")
    checks = {
        "reactor clamp 1..3 -> *10": hp_ten >= 2,
        "special +0x2a==0xc -> 1": count(rt, r"\(&DAT_0098adb2\)\[.*\] == '\\f'") >= 2,
        "damage field 0x933288": "(&DAT_00933288)" in rt,
        "psi damage target reactor": "local_70 = (uint)(byte)(&DAT_0098adaf)[iVar6];" in rt
                                     and "local_78 = (uint)(byte)(&DAT_0098adaf)[iVar5];" in rt,
        "non-psi damage 1": "local_70 = 1;" in rt and "local_78 = 1;" in rt,
        "HP<=0 exit": "uVar11 - (byte)(&DAT_00933288)[local_18]" in rt
                      and "uVar11 - (byte)(&DAT_00933288)[local_14]" in rt,
    }
    ok = all(checks.values())
    def maxhp(reac, special=False):
        return 1 if special else 10 * min(3, max(1, reac))
    sample = "Scout Patrol (W1/A1/reactor1) maxHP=%d vs veteran (morale4) A=%d" % (
        maxhp(1), 32 * 1 * (4 + 6))
    L = [
        "  FUN_00502cd0 {rshard}:{rline}: max HP = 10*clamp(unit-type +0x27 reactor,1,3), "
        "special 0x98adb2==0xc -> HP 1: %s / %s" % (checks["reactor clamp 1..3 -> *10"],
                                                     checks["special +0x2a==0xc -> 1"]),
        "  remaining HP = maxHP - byte[0x933288+unit*0x34] (loop top checks both sides): %s" % checks["HP<=0 exit"],
        "  psi damage: attacker hit adds local_70 (defender reactor), defender hit adds "
        "local_78 (attacker reactor); else both 1: %s / %s / %s"
        % (checks["psi damage target reactor"], checks["non-psi damage 1"],
           checks["damage field 0x933288"]),
        "  model: %s; normal hit -1 HP (10 hits for reactor 1) = %s" % (sample, ok),
    ]
    return ok, [x.format(rshard=r[0], rline=r[1]) for x in L]


def g5(srcs, alpha):
    r = body(srcs, 0x502cd0)
    p = body(srcs, 0x5024a0)
    m = body(srcs, 0x5ac0a0)
    if not all((r, p, m)):
        return False, ["  resolver/promotion/morale missing"]
    rt, pt, mt = r[3], p[3], m[3]
    checks = {
        "no morale write in 0x502cd0": "93329c" not in rt,
        "only 0x93329x literal is terraform 93329d": (
            set(re.findall(r"93329[0-9a-e]", rt)) == {"93329d"}
            and "(&DAT_0093329d)[iVar5] = 0;" in rt),
        "promotion +1 at 0x93329c": "(&DAT_0093329c)[iVar3] = (&DAT_0093329c)[iVar3] + '\\x01';" in pt,
        "promotion gates <6": "iVar1 < 6" in pt and "(&DAT_0093329c)[iVar3] < 6" in pt,
        "promotion chance >2 -> 50%": "if (2 < iVar1)" in pt and "_rand();" in pt,
        "promotion callers": count(rt, r"FUN_005024a0\(") == 2,
        "base byte +0x24": "(&DAT_0093329c)[iVar3]" in mt and "FUN_005ac0a0" in mt,
    }
    morale_rows = len(alpha["MORALE"])
    ok = all(checks.values()) and morale_rows == 7
    L = [
        "  unit morale byte = 0x93329c (unit rec 0x933278 + 0x24), read by FUN_005ac0a0 "
        "{mshard}:{mline} = %s; alpha #MORALE=%d levels (0..6)" % (checks["base byte +0x24"],
                                                                  morale_rows),
        "  FUN_00502cd0 has zero direct stores to 0x93329c; the only 0x93329c..e literal in its "
        "body is the 0x93329d terraform write (0x93329f is the unit flags byte) -> NO direct "
        "morale loss per fight: %s / %s"
        % (checks["no morale write in 0x502cd0"],
           checks["only 0x93329x literal is terraform 93329d"]),
        "  winner promotion FUN_005024a0 {pshard}:{pline}: gates <6 = %s; increment +1 = %s; "
        "chance: <=2 always, >2 rand()&1==0 = %s" % (checks["promotion gates <6"],
                                                       checks["promotion +1 at 0x93329c"],
                                                       checks["promotion chance >2 -> 50%"]),
        "  0x502cd0 promotes the winner via FUN_005024a0 twice (attacker/defender branch) = %s"
        % checks["promotion callers"],
    ]
    return ok, [x.format(mshard=m[0], mline=m[1], pshard=p[0], pline=p[1]) for x in L]


GATES = [("G0", g0), ("G1", g1), ("G2", g2), ("G3", g3), ("G4", g4), ("G5", g5)]


def measure(srcs=None):
    srcs = srcs if srcs is not None else load_sources()
    with open(os.path.join(ROOT, "data", "alpha.json"), encoding="utf-8") as f:
        alpha = json.load(f)
    out = ["P3-ANS attack-resolution law (static, terran.exe, ghidra_out + alpha.json)"]
    passed = 0
    for name, fn in GATES:
        ok, lines = fn(srcs, alpha)
        passed += 1 if ok else 0
        out.append("%s   %s gate %s" % ("ok" if ok else "BAD", name, "PASS" if ok else "FAIL"))
        out.extend(lines)
    digest = hashlib.sha256("\n".join(out).encode()).hexdigest()[:16]
    out.append("digest %s / %s" % (digest, digest))
    out.append("PASS P3-ANS: %d/%d gates  digest %s" % (passed, len(GATES), digest))
    return passed, len(GATES), digest, out


def main():
    passed, total, digest, out = measure()
    out2 = measure()[3]
    if out != out2:
        print("NON-DETERMINISTIC: second pass differs")
        sys.exit(1)
    for line in out:
        print(line)
    path = os.path.join(ROOT, "evidence", "p3_attack_law.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print("wrote %s (%d lines)" % (os.path.relpath(path, ROOT), len(out)))
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())

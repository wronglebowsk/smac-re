#!/usr/bin/env python3
"""Named mutants for scripts/p3_attack_law.py (P3-ANS) + NO-OP control.

Each mutant perturbs one source artifact (ghidra_out shard text or the alpha
RULES table) so the named gate must go red while the others stay green.
  python3 -u scripts/p3_attack_law_mutate.py
"""
import copy
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import p3_attack_law as P  # noqa: E402

MUTANTS = [
    ("MU1", "G0", "shard_012.c",
     "FUN_00502c40(param_1,iVar3,1,1,0);", "FUN_004cdc70(param_1,iVar3,1,1,0);",
     "enemy branch calls the non-combat action instead of the attack wrapper"),
    ("MU2", "G1", "shard_012.c",
     "return iVar3 * (param_1 + 6) * 4;", "return iVar3 * (param_1 + 6) * 2;",
     "attack morale factor changed *4 -> *2 (breaks A=D parity)"),
    ("MU3", "G2", "alpha",
     "RULES[21] 25 -> 26", None,
     "intrinsic base defense constant changed 25 -> 26"),
    ("MU4", "G3", "shard_012.c",
     "if (iVar5 <= iVar6) break;", "if (iVar5 >= iVar6) break;",
     "hit comparison flipped: defender wins on attacker roll > defender roll"),
    ("MU5", "G4", "shard_012.c",
     "local_70 = 1;", "local_70 = 2;",
     "non-psi hit damage changed 1 -> 2"),
    ("MU6", "G5", "shard_012.c",
     "(&DAT_0093329c)[iVar3] = (&DAT_0093329c)[iVar3] + '\\x01';",
     "(&DAT_0093329c)[iVar3] = (&DAT_0093329c)[iVar3] - '\\x01';",
     "winner promotion increment flipped +1 -> -1 (would be a morale loss)"),
    ("MU7", "G0", "shard_012.c",
     "// ==== FUN_00502cd0 @ 0x502cd0 size=18238",
     "// ==== FUN_00502cd0 @ 0x502cd0 size=18237",
     "resolution size header changed 18238 -> 18237 (index.csv stays 18238)"),
    ("MU8", "G1", "shard_012.c",
     "return iVar2 * param_2;", "return iVar2 * (param_2 + 1);",
     "defense strength return changed (breaks D=32*armor*(m+6))"),
    ("MU9", "G5", "shard_012.c",
     "(&DAT_0093329d)[iVar5] = 0;", "(&DAT_0093329c)[iVar5] = 0;",
     "terraform byte write relabelled as a 0x93329c morale write"),
]


def run(srcs, alpha):
    res = {}
    for name, fn in P.GATES:
        ok, _ = fn(srcs, alpha)
        res[name] = ok
    return res


def main():
    base_srcs = P.load_sources()
    with open(os.path.join(ROOT, "data", "alpha.json"), encoding="utf-8") as f:
        base_alpha = json.load(f)
    lines, failures = [], []
    tested = 0
    for mu, want, which, old, new, why in MUTANTS:
        srcs = {k: list(v) for k, v in base_srcs.items()}
        alpha = copy.deepcopy(base_alpha)
        hit = True
        if which == "alpha":
            row = alpha["RULES"][21]
            hit = str(row["fields"][0]).strip() == "25"
            row["fields"][0] = "26"
        else:
            txt = "\n".join(srcs[which])
            hit = old in txt
            srcs[which] = txt.replace(old, new).split("\n")
        res = run(srcs, alpha)
        red = sorted(k for k, ok in res.items() if not ok)
        tested += 1
        ok = hit and red == [want]
        if not ok:
            failures.append(mu)
        lines.append("%s %s red=%s want=[%s] %s | %s"
                     % (mu, "ok" if ok else "BAD", red, want, "APPLIED" if hit else "NO-OP",
                        why))
    # NO-OP control: unmodified sources -> every gate stays green
    res = run({k: list(v) for k, v in base_srcs.items()}, copy.deepcopy(base_alpha))
    noop_green = all(res.values())
    if not noop_green:
        failures.append("NOOP")
    lines.append("%s %s all-green=%s | NO-OP control (identity mutation)"
                 % ("NOOP", "ok" if noop_green else "BAD", noop_green))
    out = ["P3-ANS attack-law mutants"] + lines + [
        "RUN %s %d mutants, NO-OP NOOP"
        % ("PASS" if not failures else "FAIL", tested)]
    print("\n".join(out))
    path = os.path.join(ROOT, "evidence", "p3_attack_law_mutate.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())

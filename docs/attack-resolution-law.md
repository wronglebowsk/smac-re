# Attack-resolution law — terran.exe combat (P3-ANS)

Slice P3 / rung B52. Static derivation from the committed Ghidra export
(`ghidra_out/shard_*.c`) + `data/alpha.json`; runnable gate
`python3 -u scripts/p3_attack_law.py` -> `PASS P3-ANS: 6/6 gates  digest
440291e9f8cff72e` (`evidence/p3_attack_law.txt:36`), mutants
`python3 -u scripts/p3_attack_law_mutate.py` -> `RUN PASS 9 mutants, NO-OP NOOP`
(`evidence/p3_attack_law_mutate.txt:12`). No game-binary load, no box.

## 1. Entry chain — which routine is the attack law

`FUN_004cffa0` @0x4cffa0 (`ghidra_out/shard_012.c:2203`) is the order/attack
issuer. On an empty target tile it calls `FUN_004cdc70(param_1,0,...)`
(`shard_012.c:2227`); on an enemy unit at a valid target it gets a direction
from `FUN_00596360` and calls `FUN_00502c40(param_1,iVar3,1,1,0)`
(`shard_012.c:2247`; evidence `:3`). `FUN_00502c40` @0x502c40
(`shard_012.c:31697`) is the direction wrapper: it adds the centre-first
offset `0x6784a0[dir]`/`0x6784c4[dir]` (or 0x67850c/0x678990 when its third
arg is 0) to the attacker's tile and calls `FUN_00502cd0`
(`shard_012.c:31726`; evidence `:5`).

`FUN_00502cd0` @0x502cd0 is the Battle Resolution routine: 18,238 B, 5,623
insns, 4 callers (the wrapper + 3 AI sites at `shard_014.c:5928,6301,6525`);
its strings include `Battle_Resolution`, `PSICOMBAT`, `COMBATSURVIVE`,
`COMBATWIN`, `COMBATLOSS`, `COMBATRETREATED` (`shard_012.c:32169,32184`,
`:33287,33458,33513,33798`; evidence `:6-7`). Everything below is in
`FUN_00502cd0` and its helpers.

## 2. Strength (the odds numerator / denominator)

Both strengths are 8.8 fixed point (`>> 8` + low byte *10 in the odds
display: `shard_012.c:32326,32333`; evidence `:9-13`).

* **Attacker A** = `32 * weapon * (morale + 6)` before modifiers.
  `FUN_004fe720` calls `FUN_005ac310(att_type,def_type,flag)` and returns
  `iVar3 * (param_1 + 6) * 4` (`shard_012.c:29660`); `FUN_005ac310`
  scales the weapon strength `<< 3` = ×8 (`shard_015.c:23476`). 8×4 = 32.
* **Defender D** = `32 * armor * (morale + 6)` before modifiers.
  `FUN_004fe930` returns `iVar2 * (iVar2+6)` (`shard_012.c:29735,29745`)
  with armor `<< 3` (`shard_015.c:23513`); `FUN_004febe0`'s non-psi default
  multiplies the defense side twice by 2: `local_c = local_20 * iVar14`
  (`shard_012.c:30114`) and `local_c = iVar14 * local_c` (`:30232`), where
  `local_20 = FUN_004fe310(...)` returns 2 (default) or 3 (`:29462` branch),
  and `iVar14` starts at 2. 8×2×2 = 32.
* Equal units: W=armor=1, morale=2 (Disciplined, alpha `#MORALE` index 2) ->
  A = D = 32·8 = 256 = 1.0 displayed (`evidence/p3_attack_law.txt:13`;
  `#MORALE` 7 levels `data/alpha.json:3096-3142`, 0=Very Green .. 6=Elite).
* **Morale level**: `FUN_005ac0a0` computes it from the unit's per-unit
  morale byte at `0x93329c` (unit rec `0x933278 + 0x24`) plus modifiers,
  clamped 0..6 (`shard_015.c:23371,23382,23428`; evidence `:31`); the human
  branch `FUN_004fe5b0` reads global `DAT_00985afc`. One SE modifier is the
  faction dword at `0x94d6b8 + owner*0x20bc`, clamped -4..4
  (`shard_011.c:2747`); another (`0x94d68c` in {2,3}) adds +1
  (`shard_012.c:29633`).
* **Special class**: if unit-type row `+0x2a == 0x0c` the defense side is
  forced to 1 and HP to 1 (`shard_012.c:29728-29732`, `:31890-31892`;
  evidence `:12,26`). This `+0x2a` field is the alpha `#PLANS` ordinal (row
  12 = Artifact); the same field being 5 is the Planet Buster rule recorded
  in M359.

### 2.1 Modifiers — the 21 combat RULES rows

`FUN_005784a0` (`shard_014.c:20222`) loads alpha `#RULES` sequentially:
row 0=3 -> `DAT_0092a278` (`:20240`), row 1=2 -> `0x92a27c`, row 2=3,2 ->
`0x92a288/0x92a28c`, rows 17..19 (psi ratios 3:2 / 1:1 / 1:1) ->
`0x92a2dc/e0/e4` (attack) and `0x92a2e8/ec/f0` (defense) via the loop
`piVar3 = &DAT_0092a2e8; ... piVar3[-3]` (`shard_014.c:20296-20311`), and
the 21 combat rows 21..41 -> 21 globals in the loader's sequential read
order (COMBAT_MAP; addresses are not contiguous: 0x92a334/338/344 then
0x92a324) (`shard_014.c:20317-20377`; gate evidence `:14-20`). Each is applied in
`FUN_004febe0` as `x = (x*(100+rule))/100` (penalties as `100-rule`).

| row | global | value | alpha name |
|---|---|---|---|
| 21 | 0x92a2f8 | 25 | intrinsic base defense |
| 22 | 0x92a2fc | 0 | attacking along road |
| 23 | 0x92a300 | 0 | attacking from higher elevation |
| 24 | 0x92a304 | 0 | penalty attacking from lower elevation |
| 25 | 0x92a334 | 25 | mobile unit in open ground |
| 26 | 0x92a338 | 0 | defend vs mobile in rough |
| 27 | 0x92a344 | 25 | infantry vs base |
| 28 | 0x92a324 | 50 | penalty attack after airdrop |
| 29 | 0x92a328 | 25 | Fanatic attack bonus |
| 30 | 0x92a32c | 50 | land guns vs ship artillery bonus |
| 31 | 0x92a330 | 25 | artillery bonus per level of altitude |
| 32 | 0x92a33c | 50 | Trance bonus defending vs psi |
| 33 | 0x92a340 | 50 | Empath Song bonus attacking vs psi |
| 34 | 0x92a348 | 50 | penalty air superiority vs ground |
| 35 | 0x92a34c | 100 | air superiority vs air |
| 36 | 0x92a350 | 50 | penalty non-combat defending vs combat |
| 37 | 0x92a354 | 50 | Comm Jammer defending vs mobile |
| 38 | 0x92a358 | 100 | bonus vs ships caught in port |
| 39 | 0x92a35c | 100 | AAA bonus vs air units |
| 40 | 0x92a360 | 25 | defend in range of friendly sensor |
| 41 | 0x92a364 | 10 | psi attack bonus per +PLANET |

Names/values `data/alpha.json:157-329` (RULES[21..41]); mapping gate
`evidence/p3_attack_law.txt:15-20`. The row-21 (+25%) is applied to defense
in the defender-on-site branch (`shard_012.c:30198`; evidence `:15`);
the code applies each rule only when its unit-ability / tile / chassis /
SE trigger holds (full trigger truth table is UNMODELED below). Rules
rows 17..19 are the Psi ratio constants: `3:2` when the defender is LAND,
`1:1` SEA, `1:1` AIR (`evidence/p3_attack_law.txt:17-18`).

## 3. Hit chance and round exchange

Inside the `do/while` of `FUN_00502cd0` (`shard_012.c:32770-32940`):

* `rA = rand() % A` (0 if A<=1) and `rD = rand() % D` (0 if D<=1)
  (`shard_012.c:32798,32806`; evidence `:22-24`).
* `if (rA <= rD) break;` — otherwise the attacker lands a hit
  (`shard_012.c:32809`). So **attacker hit chance per round =
  P(rand()%A > rand()%D)**; the continuous approximation is A/(A+D).
  Exact discrete values: P(256,256) = 32640/65536 = **0.498046875**;
  P(384,256) = 0.665365 (`evidence/p3_attack_law.txt:24`).
* When the attacker hits: defender damage byte `[0x933288+def*0x34] +=
  local_70` (`shard_012.c:32811`). When the defender wins the roll: attacker
  damage byte `+= local_78` (`shard_012.c:32936`). The loop repeats until one
  side's remaining HP is <= 0 (`shard_012.c:32772-32773,32790-32791`).

## 4. Damage, hit points, death

* **Max HP** = `10 * clamp(reactor,1,3)` where reactor is unit-type row
  `+0x27` (`(&DAT_0098adaf)[type*0x34]`, `FUN_00423af0(...,1,3)` then `* 10`;
  `shard_012.c:31894-31895,31909`; evidence `:26`). Special class `+0x2a==0x0c`
  gets max HP = 1 (`shard_012.c:31894-31895`). Remaining HP = maxHP - damage
  byte (`&DAT_00933288 + unit*0x34` = unit rec +0x10). So a reactor-1 unit
  has 10 HP; reactor 2 = 20; reactor 3 = 30 (alpha `#REACTORS` 4 rows; the
  runtime clamp is 1..3, M359).
* **Normal hit damage** = 1 HP: `local_70 = 1` / `local_78 = 1` unless psi
  applies (`shard_012.c:31928-31938`; evidence `:28`). Ten hits kill a
  reactor-1 unit.
* **Psi hit damage** = the struck unit's reactor level: attacker-hits adds
  `local_70 = reactor(defender)` (from `(&DAT_0098adaf)[def_type]`),
  defender-hits adds `local_78 = reactor(attacker)` (`shard_012.c:31928,
  31935`; evidence `:28`). Both sides therefore still need ~10 successful
  hits (HP 10·reactor / damage reactor).
* **Psi strengths**: if attacker weapon is Psi (weapon table byte < 0) or
  defender armor is Psi, `0x5ac310/0x5ac440` read the `3:2 / 1:1 / 1:1`
  ratios indexed by the defender's chassis mode (land/sea/air), ×8
  (`shard_015.c:23476,23513`; evidence `:11,17-18,28`); psi also uses the
  `+PLANET` rule row 41 (10% per +PLANET, `shard_012.c:29961-29972`).
* **Death**: at HP <= 0 the loser's unit is removed (`FUN_005a5cd0` /
  `FUN_005a62c0` cleanup, `shard_012.c:32611-32612,32648`); the winner's damage
  byte persists. `COMBATWIN` / `COMBATLOSS` / `COMBATRETREATED` /
  `COMBATSURVIVE` messages are posted on the respective outcome paths
  (`shard_012.c:33287,33458,33513,33798`).

## 5. Morale after the fight

* **No direct morale loss.** `FUN_00502cd0` contains **zero** direct stores to
  the morale byte `0x93329c`; the only `0x93329c..e` literal in its body is
  `0x93329d` (the terraform write; `0x93329f` is the unit flags byte; gate
  evidence `:32`). A loser is destroyed at 0 HP, not demoted; surviving units
  keep their morale byte. A transitive-callee morale write is not scanned here
  and stays OPEN (below).
* **Winner promotion** `FUN_005024a0(unit)` (`shard_012.c:31442`): allowed
  only when effective morale < 6 and raw byte `0x93329c < 6` and
  `(unit plan < 8 || armor byte > 1)` (`shard_012.c:31457`; evidence `:33`).
  It then increments `(&DAT_0093329c)[unit*0x34] += 1` (`shard_012.c:31472`).
  Chance: if effective morale <= 2 (Very Green / Green / Disciplined? levels
  0..2) promotion is automatic; if > 2 it is 50% (`if (2 < iVar1) {
  uVar2 = _rand() & 1; if (uVar2 != 0) return; }`, `shard_012.c:31459-31470`).
  The promotion popups are `s_MORALE` / `s_MORALE2` (`:31484-31489`).
* Caller: `FUN_00502cd0` invokes `FUN_005024a0` once for each winner branch
  (`FUN_005024a0(uVar20)` at `shard_012.c:33362` for defender-wins,
  `FUN_005024a0(uVar11)` at `:33424` for attacker-wins; evidence `:34`).
  Before the call it rescales strengths by remaining HP/10:
  `local_10 = reactor(att) * remHP(att) * A / maxHP(att)`
  (`shard_012.c:33324`), similarly `local_24` (`:33347,33410`), and (when
  the winner's morale >1) rolls `rand() % (local_10+local_24)` as an extra
  promotion gate (`shard_012.c:33351-33360`, `:33414-33424`).

## 6. What is DECLARED UNMODELED / OPEN

* Full trigger truth table of all 21 combat modifier rows (the code checks
  unit ability bits, tile flags/altitude, chassis mode, SE/facility values,
  air/sea/artillery/native domains, sensor and base-bit conditions; each
  row's numeric mapping is verified but not every boolean arm is decoded).
* Multi-defender stack loop (lines ~32400-33460: one attacker fights the
  linked list `0x9332a8/0x9332aa`), retreat (`COMBATRETREATED`, human
  defender branch `:33782-33798`), artillery/bombard and air-drop branches
  (`0x4cdc70`), and AI's odds-only return (`param_6 == 0` path
  `shard_012.c:31940-31970`).
* Alpha `#UNITS` row `+0x2a` is used as the plan/class ordinal (M359); which
  runtime unit carries 0x0c at any given save is not recorded here.
* Transitive callees of `FUN_00502cd0` are not scanned for a morale-byte write
  (G5 gates only the direct body of 0x502cd0; the promotion callee is +1).
* No live fight outcome is recorded in `evidence/` and `scripts/smac_play.py`
  has no attack-order support (B43 probe `evidence/b43_blocked.txt:11-13`);
  the law above is therefore static, with the arithmetic gates as its
  oracle. A Wine-recorded fight would be the next parity oracle for B52.

## 7. Runnable evidence

```
python3 -u scripts/p3_attack_law.py
  -> PASS P3-ANS: 6/6 gates  digest 440291e9f8cff72e
     evidence/p3_attack_law.txt:36 (36 lines, digest twice)
python3 -u scripts/p3_attack_law_mutate.py
  -> RUN PASS 9 mutants, NO-OP NOOP
     evidence/p3_attack_law_mutate.txt:12
```

# NAMED.md `## M348` - ROTATED VERBATIM (byte-exact) by scripts/b94_named_rotate.py (s354 lane b42, B94 merge headroom rotation)

~~~M348
## M348 (s326, ANALYSE, static; ACCEPT `scripts/m348_slot_template.py` -> **`PASS M348: 12/12`** `a3d46c017673526a` x2 (`evidence/m348_slot_template.txt:87`); harness 13/13 `[]` (`evidence/m348_mutate.txt:14`)) - slots 1/2 are consumed by a Script.txt record (`#PRODUCEXQ/G`), NOT an .rdata string; M346's `drainer` RETRACTED.

| claim | evidence | conf |
|---|---|---|
| the 10-slot bank (payload 0x999ff4, owner 0x999fcc, text 0x99a01c stride 0x100, numeric 0x999fa4, k<=9) is GENERAL: 63 sites in 30 fns, 7 sites build `k<<8+0x99a01c` (4 expander, 2 setters, 1 modal @0x5f12ee) | `:4-7`,`:59-63` | V MU1,MU11 |
| setter A FUN_006265a2(index, LABEL-ID) resolves via table 0x997b28 (`call 0x61482f`) then strcats; setter B FUN_00626634 copies a LITERAL; both clear the slot byte, return 3 above k=9 | `:10-19` | V MU2,MU3 |
| completion block: slot 1 = `[0x984d38+edi*48]` (item label id) @0x4f0f78; slot 2 = `0x927894+ebx*1436` (base name) @0x4f0f96 | `:21-27` | V MU4,MU5,MU6 |
| key = `PRODUCEX`(0x68cfc4)+`Q`/`G` into 0x997120 (fallback `PRODUCE` 0x68cfe8) -> FUN_0048f100 @0x4f122a, which sets slot 0 = `[0x8f0d60]+0x13` @0x48f20f | `:29-44` | V MU7,MU8 |
| consumer = Script.txt: `#PRODUCEXQ/XG` read slot 1 (`$ITEM1`, XQ also `$NUM1`), no slot-2; `#PRODUCE2/3` read `$<M1:$FACTIONADJ2>`; .rdata has 0 `$<` (only `$LINK<`) | `:46-55` | V MU9,MU10 |
| RETRACTION: FUN_00636b1e = multiplayer Create Session dialog (labels 0x6998b0/c0/d4, strlen(slot1)<=0x10, jmp 0x63724e); M346's 'drainer' withdrawn | `:63-69` | V MU12 |


# M350 (STUB — rows VERBATIM: `docs/named-archive-m352-rows.md`; `:N` = a line of `evidence/m350_pref_cowriters.txt:1-162`)
| FUN_0058e7f0 = the block's only profile-backed INITIALISER | `:3-16,162` | V MU1,2,14,15 |
| EXTENT | `:54-69,157` | V MU3-5 |
| 57 co-refs / 32 scalar co-stores in 14 scalar fns (10 store + 4 read-only) | `:70-95` | V MU8,11,12,13 |
| LAW | `:96-133,160` | V MU6,7,9,15 |
| publisher 0x58f3d0 | `:144-155` | V MU10 |
| ANSWERED (M352): `ds:0x6926ec` = literal "Prefs Format"; 8 `call edi` = WritePrivateProfileStringA | `evidence/m352_persist_writeback.txt:124-131` | V M352 MU10,MU2 |
~~~M348

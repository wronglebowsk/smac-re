# NAMED.md `## M346` - ROTATED VERBATIM (byte-exact) by scripts/b83_named_rotate2.py (s352 lane b44, B83 headroom rotation 2)

~~~M346
## M346 (s325, ANALYSE, static; M348 qualified the 'alert' framing: the bank is the general text-variable bank; ACCEPT `scripts/m346_alert_raiser.py` -> **`PASS M346: 18/18`** `ab4f0ca8123245bb` x2 (`evidence/m346_alert_raiser.txt:110`); harness 22/22 `[]` (`evidence/m346_mutate.txt:25`)) — the build-finished ALERT = 2 posts into a 10-slot `$`-token table; `0x985b10` is NOT its channel.

| claim | evidence | conf |
|---|---|---|
| 0x4f0f46 = `call 0x4ef5d0` (the queue pop) and between it and 0x4f0f9b the block posts exactly 2: 0x6265a2 kind 1 @0x4f0f78, 0x626634 kind 2 @0x4f0f96 (14 in FUN_004ef6d0); payloads `[edi*48+0x984d38]` / `0x927894+1436*idx` | `:5-17`,`:27-37` | V MU1,2,3,4,5 |
| table: payload 0x999ff4+4k, owner 0x999fcc+4k, text 0x99a01c+0x100k, `cmp k,0x9` + `jle` body = TEN slots | `:41-46` | V MU6,7,8,9 |
| expander FUN_00625b20: 4 reads 0x999fa4 + 4 `shl REG,8; add REG,0x99a01c` (same register); tokens 0x69911c `$`/`$NUMBER`/`$NUM`/`$HEX`/`$LINK<` | `:59-62` | V MU10,11,12,13,14 |
| RETRACTED by M348 (G12, MU12): FUN_00636b1e is the multiplayer CREATE SESSION dialog - it draws `Session Name:`/`Maximum Players:`/`Session Password (Optional):` (0x6998b0/c0/d4) and re-loops while strlen(slot1) > 0x10 (session-name bound), so the slot 0/1/2 first-byte clears @0x63730e,15,1c are that dialog's field init, NOT a drain | `evidence/m348_slot_template.txt:76-79` | V MU12 |
| RETRACTION: 0x985b10 = player mask (M96,M308), not the channel: 0 refs in the 5 alert fns and the post window, 0 stores in FUN_004ef6d0 | `:81-83` | V MU18,19 |
| no pop/consume: the only first-byte writers of the 10 text slots are the 2 publishers + the three field-init clears inside the Create Session dialog (0x63730e/15/1c) - M348 re-read | `:86-88` | V MU20 |
| OPEN (narrowed): the `inc/add` counter 0x999f90 family is NOT measured; the template consuming slots 1/2 was ANSWERED by M348 - a Script.txt record, not .rdata (`## M348`); the bank is a general 10-slot text-variable bank (63 refs / 30 fns), not an alert-private queue | - | INFERRED |


~~~M346

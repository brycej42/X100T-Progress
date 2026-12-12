# X100T M76: recipe management and reliability (Track E)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Emulator only.

**The Track E improvement is RENAME RECIPE** (X100T_M76_RECIPE_NAMING.md). It is delivered with these reliability rules, each exercised in an emulator run on the `rename.json` card:

| Rule | Run | Result |
|---|---|---|
| Only the name string changes; every other byte of the file is kept | street, edge, max | card diff shows only the name line (`reports/m76-prov/rename-card-diff.json`) |
| A file without a name gets one member inserted after `{` | noname | `{"name": "N1", ` inserted; the rest unchanged |
| A name outside the 39-character set is never opened for editing, so it cannot be truncated or overwritten | mixed, long | −63; file unchanged |
| Empty names, leading or trailing spaces and SET with no recipe are refused | mixed, long, edge, cancel | −61, −62, −60; nothing written |
| BACK abandons the edit | cancel | nothing written |
| The write uses the M64 UPDATE transaction (UPDATE.BAK written and verified first, read back after replacing) | all writes | no UPDATE.BAK left; SETTINGS.JSN unchanged |
| The list row and any C1–C7 label naming the file follow the new name | street | `STREET 800  C1` in the list and the favorite |
| The name cache follows library inserts and deletes | source (`rename_move`) | tested statically (tests/test_m76_text_entry_and_aspects.py) |

**Not changed:**
- UPDATE's replacement recovery statuses −47, −48 and −49 remain **NOT EXERCISED**. RENAME shares those paths, so they are not exercised for RENAME either.
- AUTO-UPDATE stays deferred.
- Recipe browsing filters stay host only.

Physical behavior is not verified (B-01).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

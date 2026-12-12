# X100T M62: recipe naming (RENAME RECIPE, naming at SAVE CURRENT SETTINGS, C1–C7 names)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-05. **Status: BLOCKED** on keyboard invocation (`X100T_M62_NATIVE_KEYBOARD.md`). Nothing was implemented.

- The designs in these reports stand unchanged:
  - `X100T_M61_RECIPE_NAMING.md`;
  - `X100T_M61_RECIPE_PERSISTENCE.md`;
  - `X100T_M61_CUSTOM_SETTING_NAMES.md`.
- No control was added. There are no unfinished visible rows.
- **RENAME RECIPE:** needs a text source and destination other than settings `0xb0`/`0xb1`. The only stock invocation writes there.
- **Naming at SAVE CURRENT SETTINGS:** same dependency. Saves keep their automatic names.
- **C1–C7 names:** same dependency. The storage decision from M61 holds: favorite slots show their recipe's name, other slots get a compact mod-owned record.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

# X100T M61: C1–C7 custom setting names

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

2026-12-05. **Status: BLOCKED** on the keyboard host (`X100T_M61_NATIVE_KEYBOARD.md` §4). The storage decision is recorded. Nothing was implemented.

## 1. Upstream

- Ties reports custom-setting naming with the stock keyboard on the X100T (a private upstream change).
- **Permission:** unknown. **Source:** not available locally.
- Not integrated (ledger M61-A-04).

## 2. Where a slot's identity and name live now

| Data | Where | Owner |
|---|---|---|
| Stock C1–C7 photographic values | stock custom-setting storage | stock. The mod never writes it (`X100T_M57_SETTINGS_MIGRATION.md`) |
| C1–C7 effect values | settings format 3, `struct fx_set` (52 bytes × 8) | mod |
| Favorite recipe of a slot | `fx_set.recipe[16]`, an 8.3 file name, mirrored in `SETTINGS.JSN` | mod |
| Spare space in format 3 | `reserved[60]` | mod |

## 3. Decision, from that evidence

- **No separate name for a slot holding a favorite recipe.** Its displayed name stays the recipe's name. Renaming it means renaming the recipe (`X100T_M61_RECIPE_NAMING.md`). Two names for one slot would make recall ambiguous.
- **A slot without a favorite** (saved through stock SAVE CUSTOM SETTING) needs new storage. The options, weighed:
  - **Stock metadata:** none was found on the X100T for slot names. Writing stock records is excluded.
  - **Format 3 `reserved[60]`:** too small. Seven names of even 8 characters plus terminators exceed it, and it is reserved for values.
  - **A new format:** this is a persistent redesign, which the brief excludes.
  - **Chosen:** a compact mod-owned record. Seven names keyed by slot, beside the favorites in `SETTINGS.JSN`, as a new versioned key ignored by builds that do not know it.
    - It consumes no photographic value slot.
    - It leaves stock records and format 3 untouched.
- **Display:** a slot's name appears only where the mod already labels C1–C7. Stock's own custom-setting screens are not changed.

## 4. Verification carried forward

- all seven slots;
- duplicate names;
- save and recall;
- hidden films;
- card films;
- combined effects;
- power-off;
- cold boot;
- reset;
- stock custom-setting behavior;
- favorite interaction.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

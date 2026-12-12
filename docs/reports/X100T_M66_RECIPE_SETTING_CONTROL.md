# X100T M66: recipe SETTING CONTROL (GLOBAL / FROM CUSTOM SETTING)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-06. Track C. **Status: implemented; approved-emulator verified (9 of 9 runs, host 2 of 2). Not camera verified.**

## 1. Behavior

FujiMod's manual (EDIT/SAVE CUSTOM SETTING > SETTING CONTROL, read only, `reports/m66-prov/fujimod-manual-notes.md`) gives each setting the mod adds one of two modes:
- **FROM CUSTOM SETTING**: each custom setting carries its own value, saved and recalled with it;
- **GLOBAL**: custom settings never change it.

The manual does not state the default. This build uses FROM CUSTOM SETTING, which is every earlier build's behavior.

| Group (manual order) | Effect values | Setting |
|---|---|---|
| GRAIN EFFECT | 0, 1 | 0x402 |
| COLOR CHROME | 4, 5 | 0x403 |
| HALATION | 2, 3, 6 | 0x404 |
| CLARITY | 7 | 0x405 |
| LIGHT LEAKS | 8, 9, 10 | 0x406 |
| FILM BORDERS | 11, 12 | 0x407 |
| NEGATIVE | 17 | 0x408 |
| DATE STAMP | 13–16 | 0x409 |

- The manual's D RANGE PRIORITY has no setting of the mod's on the X100T, so it is not listed.
- MONOCHROMATIC COLOR is not in the manual's list. It stays FROM CUSTOM SETTING.

**What GLOBAL changes:**

| Path | GLOBAL group |
|---|---|
| C1–C7 recall (`x100t_fx_profiles.c` `recall` → `publish_owned`) | live value kept |
| RECIPES apply (`fx_library_apply`) | live value kept |
| C1–C7 save, including EDIT/SAVE's staged save (`store_owned`) | the slot keeps its own stored value (Off when the slot never held one) |
| UPDATE RECIPE (`serialize_titled(update_name, own->values, global)`) | the recipe file keeps its own value. Update report word 52 (`MAN_GLOBAL_KEPT`) counts the values kept |
| SAVE CURRENT SETTINGS (a new recipe) | writes the live values (there is no recipe to keep from) |
| FILM EFFECTS RESET | resets the effect values only; the policies are not effect values |

## 2. Implementation

- **Menu:** CREATIVE EFFECTS > SETTING CONTROL, a nested page after MONOCHROMATIC COLOR.
  - Page group 0x2c is the first spare group of M65's census; page setting 0x401.
  - The 'recipes' icon is reused, so no new bitmap.
  - Eight value rows, settings 0x402–0x409, live values 24–31.
  - Default build only. The development-only capacity build keeps M65's exact layout.
- **Row value text:** the list shows FROM CUSTOM SETTING and GLOBAL.
  - The page row shows CUSTOM for FROM CUSTOM SETTING. Unshifted, the long text ran past the panel edge (run `m66-c-page-pass1`, drive-09). Right-aligned, it would have covered the labels.
  - CUSTOM and GLOBAL were then drawn unshifted and measured: right edges 630 and 628 (`fx_value_extents.json`).
  - `value_row` takes a third element, the row's label, only where the row text differs.
- **Store:** `struct fx_settings_file.policies` (bit g = group g GLOBAL) at byte 448.
  - It was the first word of format 3's reserved bytes, which every earlier build wrote as 0 and kept as found. Format 3 and its 512 bytes are unchanged.
  - Load copies the bits to `x100t_fx_values[24..31]`.
  - `fx_settings_changed(24 + g, v)` toggles the bit and requests a save. Values above 1 are refused.
  - `fx_global_values()` gives the effect-value mask.
- **Live block:** `x100t_fx_values` is now declared with the 32 words it always occupied (STATE + 0x2c00, 0x80 bytes). The host harnesses declare the same.
- **Entries:**
  - `fx_setting_index` returns effect and policy indexes.
  - The stock read, write and apply entries already handle any value index below 0xfd.

## 3. Evidence

**Approved emulator.** Build7 media, `--native`, every value by native keys; `reports/m66_tools/control_runs.py`, checks `reports/m66-prov/checks/control-a.json`:

| Run | Sequence | Result |
|---|---|---|
| m66-c-slot-global | grain STRONG LARGE saved to C1; WEAK SMALL live; GRAIN GLOBAL; C1 recalled | live grain stays 1, 0; C1 keeps 2, 1; policies 1 |
| m66-c-slot-from | the same, GLOBAL then FROM CUSTOM SETTING | C1 recalls 2, 1 (control) |
| m66-c-slot-save | C1 = STRONG LARGE; GLOBAL; WEAK SMALL + Color Chrome STRONG saved to C1 | C1 keeps grain 2, 1 and takes Color Chrome 2 |
| m66-c-persist / -b | GRAIN and DATE STAMP GLOBAL; card kept; cold boot | policies 0x81 before and after the cold boot |
| m66-c-page | page, COLOR CHROME list, GLOBAL taken, last row shown | policies 2; screens drive-07 to -17 |
| m66-c-recipe-apply | library card; grain WEAK SMALL; GLOBAL; Acros Grain (STRONG LARGE) applied | grain stays 1, 0 |
| m66-c-recipe-update | ETERNA, grain WEAK SMALL, Color Chrome WEAK, clarity −2; GLOBAL; UPDATE RECIPE on Acros Grain | file: Eterna, Color Chrome Weak, clarity −2, grain Strong Large kept; word 52 = 2 |
| m66-c-recipe-update-from | the same without GLOBAL | file takes grain Weak Small; word 52 = 0 |

All 9 pass.
- **Run boundary:** the card media (build7) carries earlier runs' C1 data, which the slot checks use as their starting state.
- **Build:** each run built the mod from the then-current sources. Runs after the RAW CONVERSION pass change include it; that change does not touch these paths.

**Host:** `tests/test_m66_setting_control.py` runs the real settings state machine (`tests/host/settings_host.c`, `policy` op, built only with `FX_HOST_POLICIES`):
- toggles, the save request, a refused value, reload after a power cycle, the CRC-valid record with policies at byte 448;
- plus source checks of the paths in §1.

## 4. Limits

- The manual's default mode is unstated; this build's default is FROM CUSTOM SETTING.
- D RANGE PRIORITY is not listed (no setting).
- No camera execution.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

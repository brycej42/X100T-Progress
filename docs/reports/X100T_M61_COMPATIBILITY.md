# X100T M61: compatibility, body-specific audit and menu organization

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

2026-12-05.

## 1. Body-specific audit (reported upstream values against our code)

Every value below is an upstream investigation reference (a private upstream change, a private upstream change, a private upstream change). Our code was searched for each one and for X70 assumptions. **No working code was changed.**

| Reported value | Our consumer | Result |
|---|---|---|
| Menu node 44 bytes (X70 36); children +0x20; records +0x24 | M59 node reads (`X100T_M59_FRAMING_FOUNDATIONS.md` §1); `src/x100t_dev/menu_abi.py` derives node spacing from X100T code | agrees |
| RAW CONVERSION picker step +0x11a | none (RAW CONVERSION additions not implemented) | not consumed; not verified |
| `ui_input_settings` +0x54 image resolution, +0x64 aspect, +0x48c NR, +0x6c SHARPNESS | none. Our code reads only +0x5c JPEG quality (setter `0x900cd8`) and +0x68 RAW mode (`0x900e98`), both found in X100T code (`mod/x100t_fx_settings.c:815`) | not consumed; no conflict. Our +0x68 is RAW mode, not the X70's aspect: the X70→X100T shift a private upstream change reports is real, and our offsets came from X100T setters |
| SHOOTING MENU FILM SIMULATION 0x15 | `0x15` in our code is a custom-setting page kind (`KIND_STAGE_CURRENT`, `mod/x100t_fx_profiles.c:24`), a different namespace | no conflict; different consumer |
| IMAGE QUALITY 0x41, IMAGE SIZE 0x3f, NOISE REDUCTION 0x1f | not used as menu ids. `0x1f` in our code is the menu state's tab byte offset (`TAB_MENU + 0x1f`) and the popup OK key code | no conflict; different consumers |
| RAW CONVERSION FILM SIMULATION 0x2, SHARPNESS 0x6 | none | not consumed |
| NR Q id 0x16e, ISO 0x1d0, DR 0x199 | profile keys: `high_iso_nr` 0x16e, `ISO_PROFILE_KEY` 0x1d0, `DR_SETTING` 0x199 (`mod/x100t_fx_recipes.c:455`, `mod/x100t_fx_settings.c:444`) | **agree** |

**X70 assumptions:**
- Our mod does not include the private upstream repository mod C. It links Taylor's adapted engines (local use) and our own files.
- `x70_grain_*` and `x70_record_memory_*` are names inherited from the adapted sources and the X100T symbol map; their addresses are X100T's (M51).
- No X70 bitmap identifiers, structure offsets or capture-state assumptions were found beyond those already reconciled in M46–M59.

## 2. Experimental mod qualification

- Not attempted: the experimental emulator still refuses every ADC key (`X100T_M61_INPUT_CALIBRATION.md`).
- The M60 classification stands:
  - **approved emulator:** default and qualified;
  - **experimental build 3:** stock boot, capture and persistence evidence only.

## 3. Native recipe menu organization

- No menu was changed. SHOOTING MENU 6 and FILM EFFECTS stay full at seven rows. No eighth row was added.
- Recorded for when RENAME exists:
  - DUPLICATE and DELETE are action rows that open a picker of library rows, then the stock confirmation.
  - RENAME fits the same pattern. A RECIPE MANAGEMENT subpage (SAVE CURRENT SETTINGS, DUPLICATE, DELETE, RENAME) would free two SHOOTING MENU 6 rows, at the cost of one extra level of navigation.
  - Its row capacity, scrolling and parent restoration must be verified before it replaces the current rows.

## 4. Preserved

- every M58 feature;
- settings format 3;
- the M58 RAW+JPEG single-execution behavior;
- M60 `--card-budget` and its 7 tests;
- spill off;
- the image (`X100T_M61_MEMORY_ACCOUNTING.md`).

Mod and `src/` sources match `records/m60-end` hash for hash (58 files).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

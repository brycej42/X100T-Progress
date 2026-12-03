# X100T M50 handoff: native recipe management, card film correctness and capture metadata (2026-12-01)

*Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

## Baseline

- **M49 record:** `records/m49-end`, 1,249 files verified. Identity `sha256(sources.sha256) = 81063168…5d87b`. Every older record is preserved.
- **Regression alone** (`reports/m50-prov/baseline/`): 2,535 passed, 0 failed, 0 skipped, 0 input mutations of 3,851; 78 handled Unicorn reports; 0 correction activations.
- **Identities** verified: firmware, emulator `bd5b709e…`, correction `1df1d8e8…`, both FujiMod trees, Taylor's sources.
- **Jake's checkout:** branch `main`, HEAD `<private rev>`, 20 modified tracked files, 0 untracked. `origin/main` is `<private rev>`, moved by its owner, read only.
- **Development identity:** the workspace is not a Git repository. Start `records/m49-end`; end `records/m50-end`.

## Results

| Priority | Area | State | Evidence |
|---|---|---|---|
| 1 | SAVE CURRENT SETTINGS | **Works (emulator).** Saves the live settings as `RECnnnnn.JSN` through stock's confirmation; never replaces a file; written, read back and verified, then listed at once; persists; defined outcomes for cancel, no card, full card, 32 recipes and power cuts | `X100T_M50_NATIVE_RECIPE_MANAGEMENT.md`, `reports/m50-prov/m50.json` |
| 2 | Favorites C1–C7 | **Works (emulator).** Assign, replace and remove through stock's confirmation, writing only SETTINGS.JSN's `recipes` member; recall verified, after a cold boot too; all seven slots | same |
| 3 | Card film 200 | **No defect.** The chart is written after film processing. On the camera-side scene, base-only card films 200, 201, 203 and 204 are pixel-identical to their bases | `X100T_M50_CARD_FILM_CORRECTNESS.md`, `reports/m50-prov/card-films.json` |
| 4 | Naming, editing | Default names (`RECnnnnn`); stock text entry not investigated; editing deferred. No unfinished row exposed | — |
| 5 | Capture EXIF | **Still BLOCKED.** Construction order found (`0x1caf794` → `0x1cb58b8`; header measured, then stream placed after it); APP1 fixed at 65,468; destination allocation not identified | `X100T_M50_CAPTURE_METADATA.md` |
| 6 | Upstream | 89 X100T-naming commits reconciled by theme; the same film compatibility tables; an upstream recipes mod and a BSS spill region (unverified here) | `X100T_M50_UPSTREAM_RECONCILIATION.md` |

**Evidence:** 57/57 checks (`reports/m50_tools/check.py`).

**Inventory:** 65 entries, classes unchanged: 8 EMULATOR VERIFIED, 7 EMULATOR PARTIAL, 3 HOST ONLY, 15 BLOCKED, 32 NOT IMPLEMENTED. Notes updated for the recipe library, card films and recipe EXIF.

**Regression:** 2,607 passed, 0 failed, 0 skipped; 0 input mutations of 3,951; 79 handled Unicorn reports at the three known sites (exr2.py:779, exr2.py:853, harness_board.py:108); 0 correction activations; integrity OK.

## What changed

- `mod/x100t_fx_recipes.c`: serializer, save (probe, write, read back, insert), favorites (SETTINGS.JSN rewrite, relabel), library publish before the first load.
- `mod/x100t_fx_settings.c` / `.h`: generalized action rows (RESET, SAVE, FAVORITE), the store state `SAVING_RECIPE`, row icons 7, `FX_FAVORITE_SETTING` 0x3e9.
- `mod/x100t_fx_directory.c`: the highest RECnnnnn number.
- `mod/x100t_still_entry.S`: 0x3e9 as 0x3e8.
- `src/x100t_dev/fx_menu.py`: the two rows and their texts.
- `src/x100t_dev/still_effects.py`: the 128-word actions table at STATE + 0x27c0, and the read-only power-cut key `RCUTn`.
- `src/x100t_dev/custom_run.py`: `SAVE_ROW`.
- Tests: `tests/test_m50_recipes.py`; `tests/host/parser_host.c` (new symbols and stubs); `tests/test_m38_gates.py` (M50 hunks).
- Every changed sealed M49 file's pre-change copy hashes to its sealed value (`reports/m50-prov/m49-record-check.txt`).

### Regression corrections

`test_m37_mod_unchanged_except_the_fix` adds `M50_RECIPE_HUNKS`: 7 exact (M50, M49) pairs generated from the sealed M49 file. Each must be present exactly once and is reverted. Reverting them reproduces the sealed M49 file byte for byte, and then the M49 and M47 hunks and the full M37 comparison run as before. The M49 pin was reviewed the same way, so the original comparison is still effective.

## Corrections and incidents

121. **The session restarted mid-stage.** The cut-restart runs were killed (exit 0x40010004). Every stage was rerun on the final build; the first pass is kept in `reports/m50-prov/attempts/`.
122. **With no card, the M49 RECIPES row was listed with an empty list.** The library is now published on the first settings tick (latent M49 defect).
123. **FAVORITE RECIPES first showed SAVE's choice.** Stock resolves a popup's records by (group, setting), so a second 0x56 clone in the SHOOTING group collided. It now has its own setting, 0x3e9.
124. **`recipe_saved` was defined above `x100t_fx_store`'s declaration** (build error); moved.
125. **The library full / no card frames.** The note shows in the dialog frame (drive-07); the later frame is the choice list after OK.
126. **Runtime-correction activations in emulator evidence runs:** one per run in 17 M50 runs, as in 48 of 57 M47 runs, 12 of 23 M48 runs and 5 of 25 M49 runs. A host-side memory commit, not a regression event; the regression itself had 0.

## Not done

- Native naming (stock text entry), editing, duplicate, delete, import and export.
- In-camera recipe EXIF (blocked).
- A power-cut test of the SETTINGS.JSN rewrite.
- Grain TEXTURE and smooth skin (blocked).
- Extended NR (blocked).
- Extended tone (not implemented).
- Modern film accuracy (partial).
- Burst, movie and Wi-Fi: not exercised.
- F14: unknown.
- Uncached bit: inferred.
- Hardware: nothing verified.
- **Memory:** the mod image is 322,436 bytes, ~5 KB below STATE. More features need space first.

## Next: M51 (not started)

1. Memory headroom: measure a second code or BSS region in our own evidence (upstream's `0x2488000` spill claim is a candidate to test, not adopt), before further features.
2. Native recipe view and edit page (stored fields only, live settings untouched).
3. Stock text entry for recipe names: investigate.
4. The capture JPEG destination's allocator and capacity.

No upstream contact. Publication of sealed M48–M50 is a separate approved step. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

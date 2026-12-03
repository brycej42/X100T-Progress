# X100T M56 handoff: native FILM BORDERS and creative effects (2026-12-02)

*Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

## Baseline

- **M55 record:** `records/m55-end`, all 1,726 files verified. Identity `52cb337b…e909a6`. Every older record is preserved.
- **Regression alone** (`reports/m56-prov/baseline/`):
  - 2,845 passed, 0 failed, 0 skipped;
  - 0 input mutations of 4,508;
  - 78 handled Unicorn reports at the known sites;
  - 0 correction activations.
- **Integrity:** firmware, emulator, correction, both FujiMod trees and Jake's checkout all OK. Taylor's 27 files unchanged.
- **Jake's checkout:** `<private rev>`, status identical to the seal; `origin/main` `<private rev>` (moved by its owner since `<private rev>`).

## Results (the 14 requested points)

1. **Implemented:** FILM BORDERS as a native camera feature (SHOOTING MENU 6 > CREATIVE EFFECTS > FILM BORDERS: BORDERS, STYLE with five styles). DATE STAMP is not started; its blocker is documented.
2. **Screenshots:** `reports/m56-prov/sheet-menu.png`.
3. **Settings:**
   - BORDERS OFF/ON, STYLE 35MM NEGATIVE, 35MM SLIDE, INSTANT, THIN BLACK, 35-TO-120;
   - defaults OFF and 35MM NEGATIVE;
   - FujiMod's recipe keys and enums.
4. **Processing order:** clarity → Color Chrome and grain → halation → leaks → borders → encode, drawn in the saved window before the encoder's crop and resize.
5. **Geometry:** FujiMod's proportions, exact on the plane and within 2 px in the JPEGs at every aspect (`X100T_M56_FILM_BORDERS.md`).
6. **DATE STAMP:** blocked by settings capacity (16 values per set; 13 used, 4 needed). Clock word and placement ready (`X100T_M56_DATE_STAMP.md`).
7. **Sheets:** `sheet-borders.png` (three aspects), `sheet-combined.png`.
8. **Recipes and persistence:**
   - a recipe = the same chosen by hand;
   - an invalid value is refused whole;
   - SAVE writes the keys;
   - C2–C7 verified (C1 in M55);
   - a cold boot keeps the frame;
   - FILM EFFECTS RESET covers borders, with OK, CANCEL and BACK verified.
9. **RAW and JPEG:** nine sizes; RAW+JPEG L 3:2 and S 1:1 with the CFA unchanged; OFF identical to M55.
10. **Memory and cost:**
    - +6,820 bytes (320,424; headroom 7,256);
    - frame pass 2–17 M board instructions by style; OFF free.
11. **Inventory:**
    - **FILM BORDERS NOT IMPLEMENTED → EMULATOR VERIFIED** (an original implementation of FujiMod's documented frames; NEGATIVE row not implemented; hardware not verified);
    - DATE STAMP stays NOT IMPLEMENTED;
    - totals **10 EMULATOR VERIFIED, 7 EMULATOR PARTIAL, 3 HOST ONLY, 15 BLOCKED, 30 NOT IMPLEMENTED.**
12. **Blockers:** unchanged (naming, editing, recipe EXIF, TEXTURE, smooth skin, extended NR, extended tone, RAW-card restart, F14, uncached bit, spill region, burst, movie, Wi-Fi), plus DATE STAMP's settings capacity.
13. **Regression:** 2,939 passed, 0 failed, 0 skipped (`reports/m56-prov/final/`); 0 input mutations of 4,675; 78 handled Unicorn reports at the baseline sites (no unexpected or fatal faults beyond them); 0 correction activations; integrity OK; Taylor's sources unchanged (27 files).
14. **Next:** a settings-file version 2 (more values per set, migrating version 1 and C1–C7), then DATE STAMP on the CREATIVE EFFECTS page.

**Evidence:**
- 41/41 checks (`reports/m56_tools/check.py`);
- `tests/test_m56_borders.py`: the engine at full plane size with sanitizers, the parser with every setting and invalid spellings, settings, menu, memory and evidence.

## What changed

- `mod/x100t_film_borders.c`, `.h` (new): engine and font.
- `mod/x100t_still_effects.c`: `saved_window` shared by leaks and borders; the border stage.
- `mod/x100t_fx_settings.h` / `.c`:
  - values 11–12;
  - limits;
  - six pages;
  - row icons 16.
- `mod/x100t_still_entry.S`: `0x3fb`–`0x3fc`; six pages.
- `mod/x100t_fx_recipes.c`: the keys; recipe 44 bytes; CREATIVE EFFECTS listed last.
- `src/x100t_dev/fx_menu.py`: `CREATIVE`, groups `0x1a` and `0x19`, settings `0x3f4` and `0x3f5`, the 6 + 6 page table.
- `src/x100t_dev/still_effects.py`:
  - the CREATIVE row in the manage plan;
  - recipe size;
  - 13 values;
  - the icon-table guard;
  - the engine in the build.
- `src/x100t_dev/memory_layout.py`, `custom_run.py` (`borders()`, `CREATIVE_ROW`), `recipe_editor.py`, `fx_value_extents.json`.
- `adapted/x100t/icons/film-borders.gvff`, `film_borders_icon.py`.
- `tests/test_m56_borders.py`, `tests/host/borders_host.c` (new); `tests/conftest.py`.
- `reports/m56_tools/*`.

### Regression corrections

- **The M37 pin:** `M56_RECIPE_HUNKS`, 7 exact (M56, M55) pairs from the sealed M55 file. Each is reverted first, then M55, M53, M50, M49 and M47 as before; reverting them reproduces the M55 file byte for byte.
- **Eight earlier pins updated for FILM BORDERS, each keeping its intent:**
  - `test_m46_menu_architecture.py`: six pages, effect range to `0x3fc`;
  - `test_m47_effects.py`: two keys appended after the eleven; recipe 44 bytes;
  - `test_m48_settings.py`: limits;
  - `test_m55_leaks.py`: its first four groups and settings, the recipe block, the limits string.
- Pre-change copies are in `reports/m56-prov/pre-change/`; `m55-record-check.txt` confirms every changed sealed file.

## Corrections and incidents

148. **The row-icon table was capped at 7 entries,** fewer than the rows with icons since M53 (DUPLICATE, DELETE and later titles drew none). Raised to 16 with an install guard.
149. **The C2–C7 comparison runs first chose PROVIA, then left effects off,** while the slots saved `build7`'s ASTIA and live effects. They were rerun with the saved state, and both earlier sets are kept in `attempts/`. The recall itself was correct throughout.
150. **The first thickness measurements sampled columns** where the chart's own black or white hides a black or white frame. They now take the largest run over four columns.
151. **35MM NEGATIVE's value edge was clipped unshifted;** it was estimated at 761, measured at 653 when shifted, and corrected to 763 (651 confirmed).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

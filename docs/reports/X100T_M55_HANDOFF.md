# X100T M55 handoff: native LIGHT LEAKS and creative effects integration (2026-12-02)

*Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

## Baseline

- **M54 record:** `records/m54-end`, all 1,558 files verified. Identity `42730c8c…72f5844`. Every older record is preserved.
- **Regression alone** (`reports/m55-prov/baseline/`):
  - 2,779 passed, 0 failed, 0 skipped;
  - 0 input mutations of 4,386;
  - 78 handled Unicorn reports at the known sites;
  - 0 correction activations.
- **Integrity:** firmware, emulator, correction, both FujiMod trees and Jake's checkout all OK. Taylor's 27 files unchanged.
- **Jake's checkout:** `<private rev>`, status identical to the seal; `origin/main` `<private rev>`.

## Results (the 16 requested points)

1. **Native LIGHT LEAKS:**
   - FILM EFFECTS > LIGHT LEAKS (LEAKS, COLOR, EXPIRED) drives the M54 engine in normal capture; no diagnostic flag needed.
   - Details: `X100T_M55_NATIVE_LIGHT_LEAKS.md`.
2. **Screenshots:** `reports/m55-prov/sheet-menu.png` (FILM EFFECTS with LIGHT LEAKS, its page, the three lists, values kept and right-aligned).
3. **Settings:** FujiMod's choices; defaults OFF, WARM, OFF; values 8–10, settings `0x3f8`–`0x3fa`.
4. **Compatibility:**
   - old EFFECTS.BIN, C1–C7 sets and recipes read OFF, WARM, OFF;
   - no identifier moved;
   - invalid values are refused whole.
   - Details: `X100T_M55_CREATIVE_SETTINGS.md`.
5. **Recipes:**
   - FujiMod's keys and enums, in the native parser and serializer and the host editor;
   - recipe application = the same chosen by hand;
   - SAVE writes the keys;
   - DUPLICATE copies bytes, as M53 established;
   - DELETE is unaffected.
6. **C1–C7 and favorites:**
   - C1 save and recall verified with leaks;
   - favorites are recipe references, so they carry the keys.
7. **Persistence and reset:**
   - cold boot after stock power-off keeps the values;
   - FILM EFFECTS RESET returns all eleven values to defaults;
   - CANCEL and BACK on the reset dialog: M48 behavior, the same code path, not re-run in M55;
   - stock SHOOTING MENU RESET untouched.
8. **Randomness:** as M54 (per-shot plan from the pass seed; about one in six without a leak; EXPIRED independent of leaks; monochrome brightness only, our interpretation).
9. **Comparisons:** `reports/m55-prov/sheet-leaks.png`.
10. **RAW and JPEG:** nine sizes; RAW+JPEG L 3:2 and S 1:1 with the CFA unchanged; OFF identical. RAW-card restart is still not claimed.
11. **Memory and cost:**
    - +544 bytes (image 313,604, headroom 14,076);
    - STRONG 394 M, EXPIRED 226 M, both 627 M; every effect plus leaks 1,770 M board instructions.
12. **FILM BORDERS:** deferred to M56 with its geometry and stage established (`X100T_M55_FILM_BORDERS.md`).
13. **DATE STAMP:** deferred.
14. **Inventory:**
    - **LIGHT LEAKS (incl. EXPIRED) NOT IMPLEMENTED → EMULATOR VERIFIED** (native control, settings, recipes, C1–C7, reset and restart verified in the emulator; algorithm an original approximation; hardware not verified).
    - Totals: **9 EMULATOR VERIFIED, 7 EMULATOR PARTIAL, 3 HOST ONLY, 15 BLOCKED, 31 NOT IMPLEMENTED.**
15. **Regression:** 2,845 passed, 0 failed, 0 skipped (`reports/m55-prov/final/`); 0 input mutations of 4,489; 79 handled Unicorn reports at the baseline sites (no unexpected or fatal faults beyond them); 0 correction activations; integrity OK; Taylor's sources unchanged (27 files).
16. **Blockers and next:**
    - Blockers unchanged: naming, editing, recipe EXIF, TEXTURE, smooth skin, extended NR, extended tone, RAW-card restart, F14, uncached bit, spill region, burst, movie, Wi-Fi.
    - Next: FILM BORDERS (its menu place, in-place drawing in the saved window, native settings and recipe keys).

**Evidence:**
- 33/33 checks (`reports/m55_tools/check.py`);
- `tests/test_m55_leaks.py`, the parser with sanitizers: all 18 combinations accepted, 8 invalid spellings refused.

## What changed

- `mod/x100t_fx_settings.h`:
  - values 8–10;
  - `FX_SETTING_COUNT` 11;
  - `fx_setting_index`.
- `mod/x100t_fx_settings.c`: limits, commit, page count.
- `mod/x100t_still_entry.S`: `0x3f8`–`0x3fa`; four pages.
- `mod/x100t_fx_recipes.c`: the three keys; recipe 42 bytes.
- `mod/x100t_still_effects.c`: native settings feed the pass; override bit.
- `src/x100t_dev/fx_menu.py`:
  - LIGHT LEAKS page;
  - group `0x28`, setting `0x3f3`;
  - `setting_of`;
  - the page table's 4 + 4 layout;
  - the refusal names the free groups.
- `src/x100t_dev/still_effects.py`: recipe size, 11 values, override bit.
- `src/x100t_dev/memory_layout.py`: two blocks grown in place.
- `src/x100t_dev/custom_run.py`: `effects()` with eleven values; `PAGE_RESET_ROW` 6.
- `src/x100t_dev/recipe_editor.py`: the keys.
- `src/x100t_dev/fx_value_extents.json`: SUBTLE, RAINBOW, ON measured.
- `adapted/x100t/icons/light-leaks.gvff`, `light_leaks_icon.py`: original icon.
- `tests/test_m55_leaks.py` (new), `tests/conftest.py`.
- `reports/m55_tools/*`.

### Regression corrections

`tests/test_m38_gates.py::test_m37_mod_unchanged_except_the_fix`: `M55_RECIPE_HUNKS`, 5 exact (M55, M54) pairs generated from the sealed M54 file. Each must be present exactly once and is reverted first. Reverting them reproduces the sealed M54 file byte for byte, then the M53, M50, M49 and M47 hunks and the M37 comparison run as before. Pre-change copies of every changed sealed file hash to their M54 values (`reports/m55-prov/m54-record-check.txt`).

**Seven older pins updated for LIGHT LEAKS, each keeping its intent** (pre-change copies in `reports/m55-prov/pre-change/`). The first full regression failed exactly these 7; it is kept in `reports/m55-prov/attempts/regress1`.

- `test_m46_menu_architecture.py`:
  - page settings stay outside the effect values, now two ranges, with four pages;
  - the FILM EFFECTS row list gains LIGHT LEAKS.
- `test_m47_effects.py`:
  - the original eight keys keep their order and limits, and three are appended (the enum is read without comments);
  - the recipe struct is 42 bytes;
  - the CLARITY row is found by its label and matches `CLARITY_ROW`.
- `test_m48_settings.py`:
  - seven page rows with RESET last;
  - limits with the eight originals unchanged.

## Corrections and incidents

146. **Page group `0x27` is occupied in stock.** The installer refused it, and its refusal now lists the free groups. The page uses `0x28`. Attempts are kept in `reports/m55-prov/attempts/`.
147. **The recipe struct's size is asserted at compile time** (read by the harness). It was raised 38 → 42 with the harness constant and the STATE block.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

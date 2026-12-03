# X100T M57 handoff: versioned settings, memory and native DATE STAMP (2026-12-03)

*Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

## Baseline

- **M56 record:** `records/m56-end`, all 1,951 files verified. Identity `c7b9b986…b35441`. Every older record is preserved.
- **Regression alone** (`reports/m57-prov/baseline/`):
  - 2,939 passed, 0 failed, 0 skipped;
  - 0 input mutations of 4,694.
- **Integrity:** firmware, emulator (`bd5b709e…`), both FujiMod trees and Jake's checkout all OK. Taylor's 27 files unchanged.
- **Jake's checkout:**
  - `<private rev>`, status identical to the seal;
  - `origin/main` `<private rev>` (moved by its owner since `<private rev>`);
  - fujimod `8ecd0309`.

## Results (the 15 requested points)

1. **Limitation:** the 16-value limit came from the mod's own file record and its in-memory layout, not from stock (`X100T_M57_SETTINGS_V2.md` §1–2). C1–C7 effect values were always in the mod's file, never in stock's storage.

2. **Representation:** "settings format version 2" is written as **format 3** in the file, because version 2 was already taken.
   - `FXSETS.BIN`/`.ALT`, magic `FXST`, 512 bytes;
   - eight sets of 32 values, with a value count;
   - CRC-32.
   - Option A (fixed capacity) was chosen over B (ID + length entries).
   - One setting table drives the C code and all four entry routines, and one limit table drives every bounds check.

3. **Migration:** format 2 and format 1 records are converted in RAM:
   - all 13 values, C1–C7 and their names are kept, along with the generation;
   - DATE STAMP takes its defaults;
   - the earlier files are never written again (`X100T_M57_SETTINGS_MIGRATION.md`);
   - films, hidden films, card films, favorites and recipes live in other files and are untouched.
   - Host state-machine tests: **43 passed** (empty, full, missing, malformed, truncated and future files; short writes; failed read-back; failed opens; power cuts at five points).
   - Emulator: every native run migrated from build7's format 2 files, and 8 dedicated card runs passed.

4. **Recovery and downgrade:**
   - a later format is refused (−4) and the card becomes read-only for this build (saves −5);
   - nothing is silently truncated;
   - M56 still reads its own files.
   - Recovery steps are in the migration document.

5. **Capacity:**

   | Resource | Used | Total |
   |---|---|---|
   | Values per set | 17 | 32 |
   | Setting IDs in 0x3e0–0x3ff (0x3fd–0x3ff free) | 29 | 32 |
   | Page groups | 7 | 8 |
   | Row and title icons (measured in the run) | 14 | 16 |
   | File reserve | | 60 bytes |

6. **Memory** (`X100T_M57_MEMORY_OPTIMIZATION.md`, `reports/m57-prov/budget.json`, `memory-layout.json`):
   - **image 289,712 bytes, headroom 37,968** (M56: 320,424 and 7,256; M51: 299,428).
   - The gain is a **relocation**: the 36,168-byte halation tables moved into the mod state region, as a checked NOLOAD `.state_bss`, zeroed at install.
   - Without it, M57 grew the image by 5,456 bytes, so total candidate use rose and did not fall.
   - Algorithms, Taylor's engines and optimization levels are unchanged. `-Os` was measured but not applied.
   - Spill stays off. No region is verified.

7. **Screenshots:** `reports/m57-prov/sheet-menu.png`. CREATIVE EFFECTS lists FILM BORDERS and DATE STAMP; the DATE STAMP page and its four lists use stock fonts and the original calendar icon. Values end at x 651–653 (stock's edge is 651).

8. **Sheets:**
   - `sheet-stamp.png`: formats, styles, corners and clocks, each with a full-resolution crop;
   - `sheet-borders.png`: every border with a stamp, L 3:2 and S 1:1, and three sizes;
   - `sheet-combined.png`: films, card film, every effect, recipe, cold boot.

9. **Compatibility:**
   - **Recipes:** M56 recipes load with DATE STAMP off. A recipe with DATE STAMP keys equals the same chosen by hand. An invalid `date_stamp_format` refuses the whole recipe. SAVE writes all four keys. 32 native recipes and 255 host recipes are unchanged.
   - **C1–C7:** all seven saved with different stamp settings and recalled pixel-identical to the same chosen by hand.
   - **RESET:** OK resets all 17 values (the shot equals effects-off). CANCEL and BACK change nothing.
   - **Restart:** a cold boot keeps the stamp.
   - **Settings file vs recipe format:** the settings file's version and the recipe format are separate. Recipes keep their own `v`.

10. **RAW/JPEG:**
    - all nine sizes keep their JPEG dimensions;
    - RAW+JPEG at L 3:2 and S 1:1 leaves the CFA byte-identical to OFF and to M56;
    - the **RAF's embedded preview shows the stamp**: it is stock's downscale of the developed picture and differs from OFF only inside the stamp's scaled box. M56's frames appear there too (measured). Earlier notes said only that the pass does not re-encode the preview, which remains true.
    - Orientation is metadata only; pixels are not rotated, so the stamp sits on the sensor's bottom edge.

11. **NEGATIVE:** it belongs to the FILM BORDERS entry, because FujiMod lists it on that page, but it has its own recipe key `negative`. It is **not implemented**; requirements are below. FILM BORDERS stays EMULATOR VERIFIED for its five frames, with completeness recorded as incomplete. Full FujiMod equivalence is not claimed.

12. **Inventory** (`reports/m57-prov/feature_inventory.generated.json`, 65 entries):
    - **DATE STAMP NOT IMPLEMENTED → EMULATOR VERIFIED** (an original implementation; hardware not verified).
    - Both changed entries carry six separate records: implementation, completeness, algorithm equivalence, accuracy, provenance and physical.
    - Totals: **11 EMULATOR VERIFIED, 7 EMULATOR PARTIAL, 3 HOST ONLY, 15 BLOCKED, 29 NOT IMPLEMENTED.**

13. **Regression:** 3,146 passed, 0 failed, 0 skipped; 0 input mutations of 4,898; 79 handled reports at the baseline sites; 0 activations; integrity OK (see "Final regression").

14. **Blockers:**
    - unchanged from M56: naming, editing, recipe EXIF, TEXTURE, smooth skin, extended NR, extended tone, RAW-card restart, F14, uncached bit, spill region, burst, movie, Wi-Fi;
    - DATE STAMP's capacity blocker is resolved;
    - new limits:
      - no stock "clock not set" flag is known;
      - the emulated RTC accepts boot clocks only before 2051-01-01 (`emulator/browser_factory.py`, 0x5fee6600), so 2051–2100 are host-only.

15. **Next task (not begun):** NEGATIVE on the FILM BORDERS page using setting 0x3fd, or a faster ORANGE LED glow. Either needs a measured instruction cost first.

## DATE STAMP evidence

All 83 checks pass (`reports/m57_tools/check.py` → `reports/m57-prov/m57.json`). Host: `tests/test_m57_stamp.py`, 77 engine tests plus recorded evidence. Highlights:

- **OFF:** pixel-identical to M56's effects-off JPEG at clock 2026 and at clock 0. OFF with other rows set is identical to OFF.
- **Date and time:** on every stamped shot they equal the JPEG's own EXIF `DateTimeOriginal`, to the minute: the camera's clock, never the host's.
  - formats: `'26 10 25`, `25 10 '26`, `10 25 '26`, `09:01`;
  - single digits: `'26 01 04`, `07:06`;
  - leap day: `29 02 '24`;
  - year end: `12 31 '26` at 23:59;
  - 2050 (the emulator's last year): `'50`;
  - clock 0: `'00 01 01`.
- **Placement:**
  - only the stamp's area changes, at 4 % of the shorter side tall and 5 % in;
  - with each border it sits above the frame and inside its sides;
  - the frame's pixels are unchanged.
- **No effects on the digits:** with every effect, leaks and 35-TO-120, the lit cores' Y standard deviation is 0.42, against 3.58 for the same pixels without the stamp.
- **Edge cases (host, sanitizers):**
  - the calendar from 2000 to 2099 matches Python;
  - clocks from 2100 on and invalid settings draw nothing;
  - nothing is written outside the box.

## Cost (emulated board instructions per shot; no physical-time claim)

| Shot | Pass |
|---|---|
| OFF | 0.5 M |
| ORANGE LED, 'YY MM DD | 60.5 M |
| ORANGE LED, TIME | 30 M |
| WHITE, 'YY MM DD | 22 M |
| 35MM NEGATIVE + stamp | 61 M |
| 35-TO-120 + stamp | 44.5 M |
| Every effect + leaks + 35-TO-120, without and with TIME | 1,779.5 M and 1,805 M |

- The glow (a per-pixel distance search) makes ORANGE LED about 2.7 times WHITE.
- Borders' own cost is M56's (2–17 M); their code is unchanged.
- M48 clarity and M55 leaks are unchanged.
- OFF bypasses the stamp pass.

## NEGATIVE requirements (not implemented)

- **Row and key:** on the FILM BORDERS page, NEGATIVE OFF/ON; recipe key `negative` (off, on), default off.
- **Settings:** value 17 in format 3, which needs no format change; setting 0x3fd; the page already exists. No new icon (14 of 16 used).
- **Pipeline:** a C-41-style inversion of the whole developed picture. It must come before borders and stamp, so they are not inverted, and its position relative to grain, halation and leaks has to be decided and documented.
- **Equivalence:** FujiMod's inversion curve is not documented on its manual page. An original curve would be ours; no equivalence would be claimed.
- **Memory:** fits (37,968 bytes of headroom). Cost: one full-plane pass, to be measured.

## Upstream (focused, read only)

`reports/m57-prov/upstream.txt`. Only commit subjects were read:

- Jake's `origin/main` (`<private rev>`) has twelve commits naming DATE STAMP or negative rows (2026-11-21 to 2026-12-01). None is in the checkout HEAD `<private rev>`.
- No upstream source, font, asset or table was opened or used. Nothing was fetched, and the protected repositories are unchanged.

## What changed

- **Settings:** `mod/x100t_fx_settings.h`/`.c`:
  - format 3 and the earlier-format reader;
  - `fx_limits`;
  - `x100t_fx_setting_slots`;
  - eight page slots;
  - the read-only state.
- **Entry routines:** `mod/x100t_still_entry.S`, one `SLOT` table lookup.
- **Slots:** `mod/x100t_fx_profiles.c`, a slot reset clears 32 values.
- **DATE STAMP engine:** `mod/x100t_date_stamp.c`, `.h` (new).
- **Frames:** `mod/x100t_film_borders.c`/`.h`, the clear-area helper and shared geometry.
- **Still pass:** `mod/x100t_still_effects.c`, the stamp stage after the borders; the halation tables moved to `.state_bss`.
- **Recipes:** `mod/x100t_fx_recipes.c`, the date_stamp keys; recipe size 48; one serializer table.
- **Host side:**
  - `src/x100t_dev/fx_menu.py`, `still_effects.py`, `memory_layout.py` (`STATE_BSS`, state blocks);
  - `custom_run.py` (`stamp()`, FXSETS records), `recipe_editor.py`;
  - `fx_value_extents.json`, nine labels measured.
- **Icon:** `adapted/x100t/icons/date-stamp.gvff`, `date_stamp_icon.py` (new, original).
- **Tests:**
  - new: `tests/test_m57_settings.py`, `tests/test_m57_stamp.py`, `tests/host/settings_host.c`, `tests/host/stamp_host.c`;
  - `tests/conftest.py`.
- **Tools:** `reports/m57_tools/*`.
- **Pre-change copies:** `reports/m57-prov/pre-change/*.m56`. Failed attempts are kept in `reports/m57-prov/attempts/`.

### Regression corrections

- **The M37 pin:** `M57_RECIPE_HUNKS`, eight exact (M57, M56) pairs (`reports/m57_tools/hunks.py`). They are reverted first, and reverting them reproduces the M56 file byte for byte.
- **Thirteen earlier pins updated, each keeping its intent, marked "M57 correction"** (`test_custom_settings` one-sector record, plus):
  - `test_m46` (seven pages);
  - `test_m47` (four keys appended; recipe 48);
  - `test_m48` (limits now in the header);
  - `test_m49` and `test_m53` (action rows via the table);
  - `test_m51`, `test_m53`, `test_m55` and `test_m56` (state blocks end at +0x2ca0);
  - `test_m55` (LIGHT LEAKS IDs via the table);
  - `test_m56` (CREATIVE EFFECTS has DATE STAMP next).

## Final regression

`reports/m57-prov/final/`, run alone:

- **3,146 passed, 0 failed, 0 skipped** (2,939 at the baseline; +207 new tests);
- 0 input mutations of 4,898;
- 79 handled Unicorn reports at the baseline's three sites (the baseline had 79 too), with no unexpected or fatal faults beyond them;
- 0 correction activations;
- integrity OK;
- Taylor's sources unchanged against `records/m56-end` (27 files);
- Jake's checkout status identical, HEAD `<private rev>`. Its `origin/main` now reads `<private rev>`, moved by its owner; nothing was fetched.

**First final run kept** (`reports/m57-prov/attempts/final-run1/`): 1 failed, 3,145 passed. `test_custom_settings.py::test_record_is_one_sector_with_room_for_recipes` still pinned format 2 (16 values, `reserved[188]`).
- The pin is corrected to format 3 (32 values, `reserved[60]`, still one 512-byte sector, checked by the header's static assertion) and marked "M57 correction", for **thirteen corrected pins** in all.
- That run's 7 input mutations were edits to documentation and the seal tool made while it ran; the second run was alone.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

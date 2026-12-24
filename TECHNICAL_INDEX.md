# Technical index

Firmware for everything here: **X100T 1.11** (SHA-256 `8c84b29e…60f3dd3d`). "Emulator verified" means verified in the
emulated camera; nothing is hardware verified.

**Reading each row:**
- **Dependencies:** **F** firmware, **E** FujiMod emulator (with `emulator-patches/`), **P** private facts/tooling, **T** Taylor's engines, **H** a held-back file (see DEPENDENCIES.md and docs/HELD_BACK.md).
- **Tests:** most are evidence checks over recorded runs that are not published. They document the expected results; they don't re-run anything.
- **Reproduce:** the run tools in `tools/mNN_tools/runs.py` drive the emulated camera with native key presses.

## Menus and interface

| Contribution | Problem solved | Source | Firmware facts | Deps | Evidence and tests | Status and limits |
|---|---|---|---|---|---|---|
| Sixth SHOOTING tab | the shooting menu was full (35 rows, 5 tabs) | `src/x100t_dev/fx_menu.py` (`register_tab`), `src/x100t_dev/still_effects.py` (tab sites), `mod/x100t_fx_settings.c` (tab draw) | tab registry `0xa9f698`; availability table `0x10864ec` (key `0xd7` → `0x10868a0`); count immediates `0x19ecde8`/`0x19ecdfc`; icon calls `0x19ecf50`/`0x19ed008` | F E P | `docs/reports/X100T_M46_MENU_ARCHITECTURE.md` §1; `tests/test_m46_menu_architecture.py` | emulator verified |
| Tab-6 icon from stock glyphs | no stock SHOOTING-6 bitmap exists | `fx_menu.py` (`tab_six_icon`) | catalog `0x2c0910`; tab-5 icons; digits `0x7a5`/`0x7a6` | F P (GVFF parser) | `docs/images/m46-tab6-icons.png` | emulator verified |
| Column scrolling (9 tabs in 8 slots) | SETUP 3 would fall off the column | `mod/x100t_fx_settings.c` (`x100t_fx_tab_*`) | drawer `0x19ecdc0`; menu state `0x1839824` | F E | M46 architecture §1 | emulator verified; window follows the cursor |
| Full-page submenus (FILM EFFECTS) | rows overflowed; nested values were missing | `fx_menu.py` (`plan`), `mod/x100t_fx_settings.c`, `mod/x100t_still_entry.S` | group roots `0xb5929c`; title switch `0x19eddf0`; screen switch `0x106fd8c`; OK handler `0xfdd3c8`/`0xfdd360`; page value `0x19ead6c`; translate `0x108e2b0` | F E P | M46 architecture §2 (seven failure modes and fixes) | emulator verified |
| Right-aligned values | supplementary texts started at a fixed x | `fx_menu.py` (`value_shift`), `src/x100t_dev/fx_value_extents.json`, `film_menu.py` (metric shift) | metric x via `0x1c78a54`; 640-wide layout ×9/8 | F E P | M46 §3, M47 alignment | within 1–3 px of stock |
| Current values on pages | nested values were not shown | as above | page translate per stock's `0x17d` case | F E | M46/M47 screenshots | emulator verified |
| FILM EFFECTS RESET | no way back to the defaults without stock's full reset | `fx_menu.py`, `mod/x100t_fx_settings.c` | stock's confirmation dialog | F E P | `X100T_M48_HANDOFF.md`; `tests/test_m48_settings.py`; `docs/images/m48-reset.png` | emulator verified; C1–C7 and SHOOTING MENU RESET unchanged |
| CREATIVE EFFECTS page | FILM EFFECTS had no room for borders and the stamp | `fx_menu.py`, `mod/x100t_fx_settings.c` | page groups as M46 | F E P | `X100T_M56_CREATIVE_MENU.md`; `docs/images/m57-date-stamp-menu.png` | emulator verified; 7 of 8 page groups used |
| Menu navigation (SET-UP tabs) | SET-UP seemed unreachable in M53 | — | tab cursor 9–11 for SET-UP 1–3 | F E | `X100T_M54_NATIVE_MENU_RELIABILITY.md` | the M53 issue was our key sequence |

## Photographic effects

| Contribution | Source | Firmware facts | Deps | Evidence and tests | Status and limits |
|---|---|---|---|---|---|
| Still-pass integration (begin seam, cache maintenance, once-per-capture rule) | `mod/x100t_still_effects.c`, `mod/x100t_chrome_entry.S`, `src/x100t_dev/still_effects.py` | begin slot, start and submit sites (in `still_effects.py`); plane descriptor | F E T | `docs/reports/X100T_JPEG_SEAM.md`, `X100T_M41_STILL_PLANE.md` | emulator verified |
| Grain, halation, Color Chrome / FX Blue integration | same | — | T | `X100T_M43_NATIVE_GRAIN.md`, `X100T_M44_NATIVE_EFFECTS.md`; `tests/test_m43_*`, `test_m44_*` | engines not included |
| Halation SIZE and ULTRA (original extensions) | `mod/x100t_still_effects.c` (`halo_config`) | — | T | `X100T_M47_ADVANCED_EFFECTS.md`, `X100T_M47_IMAGE_QUALITY.md`; `tests/test_m47_effects.py` | emulator verified (M47); not FujiMod's algorithm |
| RED halation color (original) | a patch to Taylor's engine (not included) | — | T | `X100T_RED_HALATION.md` | emulator verified; CineStill-inspired, not a film match |
| Clarity (original approximation) | `mod/x100t_clarity.c`, `x100t_clarity.h` | — | E | M47 reports; `docs/images/m47-clarity-*.png`; `X100T_M48_PERFORMANCE.md`, `tests/test_m48_clarity_host.py` | emulator verified; M48 restructuring halved its cost with byte-identical output; not FujiMod's algorithm |
| LIGHT LEAKS with EXPIRED (original implementation of FujiMod's documented behavior) | `mod/x100t_light_leaks.c`, `.h` | — | E | `X100T_M54_CREATIVE_EFFECTS.md`, `X100T_M55_NATIVE_LIGHT_LEAKS.md`; `tests/test_m54_leaks.py`, `test_m55_leaks.py`; `docs/images/m55-*.png` | emulator verified; not an exact match of FujiMod's output |
| FILM BORDERS (original implementation) | `mod/x100t_film_borders.c`, `.h` | — | E | `X100T_M55_FILM_BORDERS.md`, `X100T_M56_FILM_BORDERS.md`; `tests/test_m56_borders.py`; `docs/images/m57-film-borders.png` | emulator verified; NEGATIVE not implemented |
| DATE STAMP (original implementation) | `mod/x100t_date_stamp.c`, `.h` | clock word `0xd6ce34` (seconds since 2000), read only | F E | `X100T_M56_DATE_STAMP.md`, `X100T_M57_DATE_STAMP.md`; `tests/test_m57_stamp.py`; `docs/images/m57-date-stamp.png` | emulator verified |
| Which effect work is whose | — | — | — | [docs/PHOTOGRAPHIC_EFFECTS.md](docs/PHOTOGRAPHIC_EFFECTS.md) | — |
| Memory lease for working planes | `mod/x100t_fx_memory.c` | resource group `0x22` | P (record-memory) | `X100T_MEMORY_LEASE.md` | inferred availability |
| Mod image budget and layout checks | `src/x100t_dev/memory_layout.py` | candidate region; mod state region | F E | `X100T_M51_MEMORY_BUDGET.md`, `X100T_M51_MOD_ARCHITECTURE.md`, `X100T_M57_MEMORY_OPTIMIZATION.md`; `tests/test_m51_memory.py` | build and install refuse overruns; 289,712-byte image, 37,968 bytes headroom (M57); no region verified on hardware |
| Additional memory range (examined) | `tools/m51_tools/` | `0x2488000`, from an upstream claim | F E | `X100T_M51_ADDITIONAL_REGION.md` | UNKNOWN for hardware; an opt-in emulator experiment only |
| Still plane and all nine image sizes | `tools/m43_tools/`, `docs/reports/X100T_M43_IMAGE_SIZES.md` | plane 4896 × 3264, pitch 9888; crop and resize at encode | F E | M43, M44 image quality | emulator verified |
| RAW+JPEG | M44/M45 reports | pass runs on the preview encode; RAF CFA data unchanged | F E | `X100T_M45_PHOTOGRAPHIC_RELIABILITY.md` | emulator verified |
| Bounded chart route | `src/x100t_dev/chart_route.py`, `src/x100t_dev/test_chart.py` | descriptor at the primary request's packet | F E | M45 reliability §1 (the RAW+JPEG fixed-address defect and its fix) | emulator verified |
| Camera-side reference scene | `test_chart.film_scene`, `src/x100t_dev/two_boot.py`, `power_cycle.py` | sensor scene input | F E | M45 reliability §5 | X-E2 sensor data |
| NEGATIVE (original implementation of FujiMod's definition) | `mod/x100t_negative.c`, `.h`, `x100t_negative_table.generated.h`; model `src/x100t_dev/negative_model.py` | runs at the still pass's end, after borders | F E | `X100T_M58_NEGATIVE.md`; `tests/test_m58_negative.py` | emulator verified; RAW unchanged; live view stays positive |
| Half-step HIGHLIGHT and SHADOW TONE (original definition) | `mod/x100t_tone.c`; `src/x100t_dev/still_effects.py` | tone grid `0xb6289c` (236 entries), count `0xb654e4`; stock's blend rule | F E | `X100T_M72_HALF_STEP_TONE.md`, `X100T_M73_*`, `X100T_M74_*`; `tests/test_m72_*.py` | emulator partial; whole steps byte-identical to stock; no metadata field for a half step |
| MONOCHROMATIC COLOR | integration in `mod/x100t_still_effects.c`, `mod/x100t_fx_settings.c`; toning stage held back | monochrome film values | F E T H | `X100T_M64_MONOCHROMATIC_COLOR.md`, `X100T_M65_MONOCHROMATIC_AVAILABILITY.md` | emulator verified; stage adapted from Taylor Chapman's library |
| Effects in RAW CONVERSION | `mod/x100t_still_effects.c`, `mod/x100t_fx_settings.c`, `src/x100t_dev/fx_menu.py` | stock RAW CONVERSION picker and conversion record | F E P | `X100T_M65_*`–`X100T_M68_*` | emulator partial; halation and clarity skipped (no spare memory) |
| VIGNETTE | calls in `mod/x100t_still_effects.c`, `mod/x100t_fx_settings.c`, menu in `src/x100t_dev/fx_menu.py` | none beyond the still pass | F E T | `X100T_M78_VIGNETTE.md`, `X100T_M79_NATIVE_VIGNETTE.md`, `X100T_M87_RAW_CONVERSION.md` | native row; engine is Taylor Chapman's with tomasrotger's port, not included |
| SMOOTH SKIN | calls in `mod/x100t_still_effects.c`, `mod/x100t_fx_settings.c` | none beyond the still pass | F E | `X100T_M81_SMOOTH_SKIN.md`, `X100T_M82_SMOOTH_SKIN.md`, `X100T_M83_SMOOTH_SKIN_PORTRAITS.md` | native setting; engine is Christopher Rudmin's, not included; not skin-selective |

## Films, custom settings and recipes

| Contribution | Source | Firmware facts | Deps | Evidence | Status |
|---|---|---|---|---|---|
| Added films in the stock picker, conversion tables, three-slot bracket | `src/x100t_dev/film_menu.py`, `film_recipes.py`, `film_tables.py` | 44-byte nodes; compatibility 12 × 1 (corrected from earlier claims); three bracket conversion slots | F E P H | `X100T_BRACKET_REPORT.md`, M42 image pipeline; `tests/test_film_menu.py`, `test_film_bracket.py` | emulator verified; film assets, sources and processing adapter held back |
| Card films, hidden films | `mod/x100t_fx_directory.c`, `mod/x100t_fx_recipes.c`, `src/x100t_dev/hide_films_page.py`, `card_format.py` | — | F E | `X100T_CARD_FILM_CAPACITY.md`, `X100T_M28_FEATURE_HIDEFILM.md`; tests m28/m29 | emulator verified |
| C1–C7 effects and the slot-icon correction | `mod/x100t_fx_profiles.c`, `mod/x100t_fx_recipes.c` (`x100t_fx_slot_icon`) | slot lookup `0xf5a6a4`; draws at `0x19fcc44` | F E | `X100T_CUSTOM_SETTINGS.md`, `X100T_M38_ICON_FIX.md` | emulator verified |
| Recipe editor, library, browser, card exchange, recipe EXIF | `src/x100t_dev/recipe_editor.py`, `recipe_library.py`, `recipe_browser.py`, `card_exchange.py`, `recipe_exif.py` | — | none (Python) | `X100T_M40_RECIPE_LIBRARY.md`; tests m25/m39/m40 | host tools; runnable |
| Settings storage, format 3 and migration | `mod/x100t_fx_settings.c` / `.h` | setting IDs `0x3e0`–`0x3ff` | F E | `X100T_NATIVE_SETTINGS.md`, `X100T_M57_SETTINGS_V2.md`, `X100T_M57_SETTINGS_MIGRATION.md`; `tests/test_m57_settings.py` | emulator verified; 32 values per set, 17 used; earlier formats migrate, later ones are refused |
| Native RECIPES list and apply | `mod/x100t_fx_recipes.c`, `mod/x100t_fx_directory.c` | stock's choice list | F E P | `X100T_M49_NATIVE_RECIPES.md`, `X100T_M49_RECIPE_STORAGE.md`; `tests/test_m49_library.py`; `docs/images/m49-recipe-library.png` | emulator verified; up to 32 recipes, all or nothing |
| SAVE CURRENT SETTINGS, FAVORITE RECIPES, DUPLICATE and DELETE | `mod/x100t_fx_recipes.c` | stock's confirmation; path delete `0x99a4a8` | F E P | `X100T_M50_NATIVE_RECIPE_MANAGEMENT.md`, `X100T_M53_NATIVE_RECIPE_EDITOR.md`, `X100T_M53_RECIPE_NAMING.md`; `tests/test_m50_recipes.py`, `test_m53_recipes.py`; `docs/images/m50-recipe-management.png` | emulator verified; default names only, no native editing |
| Relative film transfer (X100VI films carried relative to PROVIA) | `src/x100t_dev/film_transfer.py` | — | F E P | `X100T_M52_FILM_SIMULATION_ACCURACY.md`, `X100T_M52_CALIBRATION.md`, `X100T_M52_PHOTOGRAPHIC_COMPARISONS.md`; `tests/test_m52_films.py`; `docs/images/m52-films.png` | approximations; the method reproduces the shared films far better than a direct copy |
| Capture header and recipe EXIF (examined) | `src/x100t_dev/recipe_exif.py` (host) | header builder `0x1cb58b8`; APP1 fixed at 65,468 bytes | F E | `X100T_M48_RECIPE_EXIF.md`, `X100T_M49_RECIPE_EXIF.md`, `X100T_M50_CAPTURE_METADATA.md` | blocked in camera: buffer capacity unknown |
| ULTRAFINE and ULTRAFINE+RAW | `mod/x100t_fx_settings.c`, `mod/x100t_still_entry.S`, `src/x100t_dev/fx_menu.py` | stock IMAGE QUALITY rows and encoder quality | F E P | `X100T_M58_JPEG_QUALITY.md` | emulator verified; about 15 % larger than FINE |
| Added aspect ratios with per-image Exif | `mod/x100t_shape.c`, `.h`; `mod/x100t_still_entry.S`; `src/x100t_dev/still_effects.py` | encoder crop sites; IMAGE SIZE footer join `0x19e7928` | F E P | `X100T_M75_ASPECT_RATIOS.md`, `X100T_M75_CROP_ARCHITECTURE.md`, `X100T_M76_ADDITIONAL_ASPECTS.md` | emulator partial; RAW never cropped; remaining frames show the 3:2 figure |
| Native text entry, NAME and RENAME RECIPE | `mod/x100t_text_entry.c`, `.h`; `mod/x100t_fx_recipes.c` | native menu primitives (not stock's keyboard, which only serves the wireless screens) | F E P | `X100T_M76_NATIVE_KEYBOARD.md`, `X100T_M76_RECIPE_NAMING.md`, `X100T_M78_RECIPE_STORAGE.md` | emulator partial (part of the recipes entry); card-fault recovery statuses not exercised |
| CUSTOM SETTINGS BKT | `mod/x100t_custom_bracket.c`, `mod/x100t_custom_bracket_fields.h`, `src/x100t_dev/shooting_menu.py` | film bracket prepare and clone routines; stage fields | F E P | `X100T_M86_CUSTOM_SETTINGS_BKT.md`, `X100T_M87_CUSTOM_SETTINGS_BKT.md` | emulator verified; three JPEGs from any three of C1–C7 |
| Bracket frames keep their own film | `mod/x100t_still_effects.c` | each stage's film | F E P | `X100T_M86_DEVELOPMENT_IDENTITY.md` | emulator verified (B-27 resolved) |
| C1–C7 names, favorite protection | `mod/x100t_fx_recipes.c`, `mod/x100t_text_entry.c`, `mod/x100t_shooting.c` | stock custom-setting pages | F E P | `X100T_M87_CUSTOM_PROFILE_NAMES.md`, `X100T_M87_FAVORITE_PROTECTION.md` | emulator verified |
| Playback, RESIZE, CROP and phone copies of the added sizes | held back (`mod/x100t_playback.c`); installers in `src/x100t_dev/still_effects.py` | playback size table `0x1e947b4`; phone copy size reads | F E H | `X100T_M80_NATIVE_PLAYBACK.md`, `X100T_M81_NATIVE_RESIZE.md`, `X100T_M84_PLAYBACK_DEFAULT.md`, `X100T_M87_WIRELESS_GEOMETRY.md` | emulator verified; default since M84 |
| Playback film icons | `mod/x100t_playback_film.c` | playback film question and photo record word | F E P | `X100T_M86_PLAYBACK_ICONS.md` | emulator verified |
| Live-view framing, FRAMING STYLE, FILM ROLL | `mod/x100t_framing.c`, `mod/x100t_film_roll.c` | display composer geometry table and framing call; overlay packets | F E P | `X100T_M85_FRAMING.md`, `X100T_M87_FRAMING.md`, `X100T_M87_FILM_ROLL.md` | BLACK masking in the default; LINE, SEMI-TRANSPARENT and FILM ROLL opt-in; optical viewfinder not modeled |
| UPDATE RECIPE, UNSELECT RECIPE, COMPARE WITH CURRENT, SETTING CONTROL | `mod/x100t_fx_recipes.c`, `mod/x100t_fx_settings.c` | settings dispatcher | F E P | `X100T_M64_RECIPE_UPDATE.md`, `X100T_M66_*`, `X100T_M67_*` | emulator verified |

## Emulator reliability and diagnostics

| Contribution | Source | Evidence | Status |
|---|---|---|---|
| Unicorn translated-code buffer correction | `src/x100t_dev/code_buffer_commit.py` | `X100T_M42_NATIVE_EXCEPTIONS.md`: the M38–M40 shutdown crash, first misdiagnosed as the mod, then traced to Unicorn's commit past its reservation. Fault records: `emulator-patches/unicorn-code-buffer/evidence/` | handled in every run since M42 |
| Emulator source changes | `emulator-patches/000*.patch`, `verify.py` | graphics tile upload, the X100T USB charge controller, a face-result latency knob; against FujiMod `8ecd0309` | patches verified against a fresh base clone |
| Emulator identity enforcement | `src/x100t_dev/emulator_identity.py`, `launch.py` | `X100T_M40_EMULATOR_IDENTITY.md`: the wrong-emulator diagnosis (runs had used the wrong build) | enforced |
| Diagnostics | `function_tracer.py`, `entry_tracer.py`, `menu_trace.py`, `still_effects.py` drive tokens `CALLS:`/`WATCH:`, `tools/m42_tools/av_*.py`, `tools/m46_tools/` | per milestone | — |
| Memory-safety analysis | `tools/m17_tools`–`m34_tools`, `src/x100t_dev/stock_image.py`, `menu_abi.py` | `X100T_MEMORY_SAFETY.md` and milestone reports 13–39 | no safe region verified |

The history of corrections is in each milestone's handoff report. The compatibility-table size, the film-fact novelty
claims and the emulator diagnosis were all corrected in later milestones, and the corrections are kept rather than rewritten.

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

## Photographic effects

| Contribution | Source | Firmware facts | Deps | Evidence and tests | Status and limits |
|---|---|---|---|---|---|
| Still-pass integration (begin seam, cache maintenance, once-per-capture rule) | `mod/x100t_still_effects.c`, `mod/x100t_chrome_entry.S`, `src/x100t_dev/still_effects.py` | begin slot, start and submit sites (in `still_effects.py`); plane descriptor | F E T | `docs/reports/X100T_JPEG_SEAM.md`, `X100T_M41_STILL_PLANE.md` | emulator verified |
| Grain, halation, Color Chrome / FX Blue integration | same | — | T | `X100T_M43_NATIVE_GRAIN.md`, `X100T_M44_NATIVE_EFFECTS.md`; `tests/test_m43_*`, `test_m44_*` | engines not included |
| Halation SIZE and ULTRA (original extensions) | `mod/x100t_still_effects.c` (`halo_config`) | — | T | `X100T_M47_ADVANCED_EFFECTS.md`, `X100T_M47_IMAGE_QUALITY.md`; `tests/test_m47_effects.py` | emulator verified (M47); not FujiMod's algorithm |
| RED halation color (original) | a patch to Taylor's engine (not included) | — | T | `X100T_RED_HALATION.md` | emulator verified; CineStill-inspired, not a film match |
| Clarity (original approximation) | `mod/x100t_clarity.c`, `x100t_clarity.h` | — | E | M47 reports; `docs/images/m47-clarity-*.png` | emulator verified (M47); not FujiMod's algorithm |
| Which effect work is whose | — | — | — | [docs/PHOTOGRAPHIC_EFFECTS.md](docs/PHOTOGRAPHIC_EFFECTS.md) | — |
| Memory lease for working planes | `mod/x100t_fx_memory.c` | resource group `0x22` | P (record-memory) | `X100T_MEMORY_LEASE.md` | inferred availability |
| Still plane and all nine image sizes | `tools/m43_tools/`, `docs/reports/X100T_M43_IMAGE_SIZES.md` | plane 4896 × 3264, pitch 9888; crop and resize at encode | F E | M43, M44 image quality | emulator verified |
| RAW+JPEG | M44/M45 reports | pass runs on the preview encode; RAF CFA data unchanged | F E | `X100T_M45_PHOTOGRAPHIC_RELIABILITY.md` | emulator verified |
| Bounded chart route | `src/x100t_dev/chart_route.py`, `src/x100t_dev/test_chart.py` | descriptor at the primary request's packet | F E | M45 reliability §1 (the RAW+JPEG fixed-address defect and its fix) | emulator verified |
| Camera-side reference scene | `test_chart.film_scene`, `src/x100t_dev/two_boot.py`, `power_cycle.py` | sensor scene input | F E | M45 reliability §5 | X-E2 sensor data |

## Films, custom settings and recipes

| Contribution | Source | Firmware facts | Deps | Evidence | Status |
|---|---|---|---|---|---|
| Added films in the stock picker, conversion tables, three-slot bracket | `src/x100t_dev/film_menu.py`, `film_recipes.py`, `film_tables.py` | 44-byte nodes; compatibility 12 × 1 (corrected from earlier claims); three bracket conversion slots | F E P H | `X100T_BRACKET_REPORT.md`, M42 image pipeline; `tests/test_film_menu.py`, `test_film_bracket.py` | emulator verified; film assets, sources and processing adapter held back |
| Card films, hidden films | `mod/x100t_fx_directory.c`, `mod/x100t_fx_recipes.c`, `src/x100t_dev/hide_films_page.py`, `card_format.py` | — | F E | `X100T_CARD_FILM_CAPACITY.md`, `X100T_M28_FEATURE_HIDEFILM.md`; tests m28/m29 | emulator verified |
| C1–C7 effects and the slot-icon correction | `mod/x100t_fx_profiles.c`, `mod/x100t_fx_recipes.c` (`x100t_fx_slot_icon`) | slot lookup `0xf5a6a4`; draws at `0x19fcc44` | F E | `X100T_CUSTOM_SETTINGS.md`, `X100T_M38_ICON_FIX.md` | emulator verified |
| Recipe editor, library, browser, card exchange, recipe EXIF | `src/x100t_dev/recipe_editor.py`, `recipe_library.py`, `recipe_browser.py`, `card_exchange.py`, `recipe_exif.py` | — | none (Python) | `X100T_M40_RECIPE_LIBRARY.md`; tests m25/m39/m40 | host tools; runnable |
| Settings storage | `mod/x100t_fx_settings.c` / `.h` | — | F E | `X100T_NATIVE_SETTINGS.md` | emulator verified |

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

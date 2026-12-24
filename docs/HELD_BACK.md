# Held-back source files

Ten files are not published, because each one states that it follows, adapts or reads at run time, source we have no
right to redistribute. They stay out until those rights are established. This page records what can be published
independently: the interface each file provides, what it depends on, and what it showed. The published code that
calls them is unchanged, so those imports fail without the files.

| File | Lines | Why it is held back |
|---|---|---|
| `src/x100t_dev/film_assets.py` | 347 | Reads Jake Teton-Landis's FujiMod film generator and UI-asset extractor at run time, and its labels, captions and picker order |
| `src/x100t_dev/film_sources.py` | 59 | Builds film source rows "the way" Jake's film generator does, with his slugs |
| `mod/x100t_chrome_pass.c` | 73 | Its shape follows Taylor Chapman's still-pass library; it calls Taylor's Color Chrome engine |
| `mod/x100t_film_processing.c` | 235 | Its film logic follows Jake's film-simulation source |
| `mod/x100t_mono_color.c`, `mod/x100t_mono_color.h` | 67, 22 | MONOCHROMATIC COLOR's toning stage, adapted from Taylor Chapman's tone-effects library |
| `tests/test_m64_mono_color.py` | 280 | Its test, which restates the library's arithmetic and constants to compare against |
| `src/x100t_dev/grain_reference.py` | 76 | A NumPy port of Taylor Chapman's grain oracle. It was published in this repository's M47 and M57 versions by mistake, and is removed from M78 on |
| `mod/x100t_playback.c` | 276 | Playback, RESIZE, CROP and phone-copy hooks for the added sizes, adapted from Christopher Rudmin's shaped-capture playback in a private upstream change |
| `mod/x100t_raf_geometry.c` | 120 | The RAF metadata rewrite for wide added sizes, adapted from Christopher Rudmin's aspect-ratio RAF code |

## `src/x100t_dev/film_assets.py`

**It provides** the film list for the picker, the Q menu and the card films:
- `Film`: a frozen record of `value`, `slug`, `label`, `lines` (description), `picker` and `q` (vector icon blobs), and
  the source label and lines. `visible` is false for card films and for editor-only profiles (`neutral`), unless
  `X100T_SHOW_EDITOR_ONLY=1`.
- `load(first_value=14)`: the added films as `Film` records, starting at native film value 14.
- `picker_order(films)`, `with_cards(films)` and `manifest(films)`.
- `numbered_icon(blob, number)` and `segment_icon(...)`: numbered card-film icons drawn into a GVFF vector blob.
- Constants: `CARD_COUNT` (16, or `X100T_FILM_CARDS`), `CARD_FIRST` (24), `PICKER` (36 × 36) and `Q` (80 × 48)
  icon sizes, `ACROS_FIRST` (20), and `ICON_STYLE` (`blocks` or `segments`, from `X100T_ICON_STYLE`).

**It depends on:**
- the private film generator, UI-asset extractor and calibrated film table;
- the X100VI 1.31 update file, for its catalog text and icons (Fujifilm's artwork, extracted at run time into ignored
  local output, never published);
- `stock_image.ROOT`.

**Findings published elsewhere:**
- The X100VI catalog lies at offset `0xbfb0` of its decoded stream, with `0x114a` entries and resource base `0x681000`.
- ACROS uses picker icons `0xb88`, `0xb8b`, `0xb8e` and `0xb91`, Q icons `0xaab`–`0xaae`, and descriptions `0x32c`–`0x32f`.
- The GVFF parser's header fields and the uniform-size rule are in `docs/reports/X100T_M12_Q_MENU_ICON_RESEARCH.md`.
- The card icon designs are in `X100T_M11_ICON_ARCHITECTURE.md` and `X100T_M12_ICON_VISUAL_QUALIFICATION.md`.

**Published callers:** `film_menu.py`, `film_menu_paths.py`, `film_processing_mod.py`, `film_ui_run.py`,
`power_cycle.py`, `still_effects.py` and `dial_probe.py`, plus 5 test modules.

## `src/x100t_dev/film_sources.py`

**It provides** `stock_rows(image, cfg, spans)`, `added_rows()`, `all_rows()` and `source_text(rows)`. These are the
copy sources for a card film's `base`: X100T's 11 stock films, then the adapter's 6 added films. `source_text` emits
a C table, `x100t_film_sources[]` and `x100t_film_source_names[]`, with the fields `matrix`, `chroma`, `bounds`,
`corrections`, `gains`, `segments`, `gain_source` and `points`.

**It depends on:**
- `film_recipes.py` (published), which locates X100T's film tables from code;
- the stock configuration defaults read from the emulated camera;
- `film_processing_mod.recipes_source()`.

Nothing is transferred from the X70.

**Findings published elsewhere:**
- Stock picker values: PROVIA 0, ASTIA 1, Velvia 3, SEPIA 5, MONOCHROME 7, its R, Ye and G filters 8–10, PRO Neg.
  Std 11, PRO Neg. Hi 12 and CLASSIC CHROME 13.
- Each row's gain source is the film's own value plus one, with PROVIA as 0.
- Table locations: `docs/reports/X100T_STOCK_FILM_SOURCES.md` and `X100T_FILM_REGISTER_COMPARISON.md`.

**Published callers:** `still_effects.py`, plus 4 test modules (`test_card_discovery.py`, `test_m25_recipe_editor.py`,
`test_parser_host.py` and `test_recipe_groups.py`).

## `mod/x100t_chrome_pass.c`

This was the M43–M44 Color Chrome study at the stock begin slot, superseded by `mod/x100t_still_effects.c`, which is
published.

**It provides:**
- `void x100t_begin_body(unsigned char *state)`. It acts once per capture, when the request words at `+0x0c` and
  `+0xc0` are 1. It reads the plane descriptor at request `+0xa0 + 0x3c` (base, pitch, width and height words 4–7) and
  runs the engine's setting, prepare and row calls. Their results go to `x100t_pass_state[0..4]`.
- The ARM EABI division helpers and `memcpy`/`memset` that the engine needs.

**It depends on** Taylor Chapman's Color Chrome engine and its headers (`x70_color_chrome.h`,
`x70_color_chrome_setting.h`), and on `mod/x100t_chrome_entry.S` (published).

**Findings:** in `docs/reports/X100T_M44_NATIVE_EFFECTS.md` and `X100T_COLOR_PIPELINE_RECONSTRUCTION.md`.

## `mod/x100t_film_processing.c`

**It provides** the processing-only film adapter, for emulated RAM only. It is built at `0x4d0000`, with a limit of
`0x600000`, and attached by branch hooks that `hook_verify.py` checks. Its entry points:

| Function | Role |
|---|---|
| `film_translate(int *out, unsigned int native)` | translates an added native value to a stock option group |
| `film_translate_filter(int *out, unsigned int native)` | the same for the kind 8/9/10 (monochrome filter) path |
| `film_matrix_lookup`, `film_chroma_lookup` | supply the recipe's matrix and chroma for a configuration index |
| `film_export_value(void *dev, unsigned short *out)` | the export value |
| `film_luma_bands(void *dev, unsigned char *out)` | the paired coefficients and luma bands |
| `film_metadata(const void *capture)` | the film mode tag written to the file |

**Its interface is published** in `mod/x100t_film_processing.h`:
- `struct film_recipe` (116 bytes, `gain_source` at 59);
- `struct film_adapter_state`;
- `FILM_FIRST` (14), `FILM_COUNT` (10), `FILM_CARDS` (16), card ids 200–215, and `FILM_ADAPTER_MAGIC`.

It also places `film_card_recipes[FILM_CARDS]` and `film_card_valid` in its `.state` section.

**It depends on** these stock routines, by link name:
- `scan_translate_option_group` and `scan_translate_kind_8_9_10`;
- `scan_compute_configuration_words` and `scan_compute_four_key_values`;
- `scan_compute_export_value`, `scan_compute_paired_coefficients` and `scan_compute_blended_curve`;
- the film mode tag routine.

It also needs the private film thunks and the generated recipe table, which `film_processing_mod.py` builds.

**Findings:** in `docs/reports/X100T_FILM_PROCESSING_REPORT.md`, `X100T_FILM_SIMULATION_PORT.md` and
`X100T_FILM_REGISTER_COMPARISON.md`. Added and card films are processed by the stock pipeline from recipe tables. The
stock picker range is unchanged.

## What would release them

Each file needs either the source authors' permission to publish code derived from their work, or an independent
rewrite from the interfaces and findings above. The rewrite must not use the held-back text.

## `mod/x100t_mono_color.c` and `.h`

**They provide** MONOCHROMATIC COLOR for monochrome films:
- `struct x100t_mono_table`: Cb and Cr offsets indexed by a pair's mean luma (256 each);
- `x100t_mono_color_prepare(wc, mg, table)`: builds the table for WARM-COOL and MAGENTA-GREEN (−9..+9 each); returns 0,
  with nothing built, when both are 0 or either is out of range;
- `x100t_mono_color_apply(plane, pitch, x0, y0, x1, y1, ...)`: adds the offsets to every Y0 Y1 Cb Cr pair of the window;
- `x100t_mono_step(stored)`: the stored setting value as a step.

**They depend on** the toning constants and weighting of Taylor Chapman's tone-effects library, taken unchanged.
Luma is not changed. The published still pass (`mod/x100t_still_effects.c`), menus, settings and recipes call them.

**What they showed:** WARM-COOL and MAGENTA-GREEN tone monochrome films in the expected directions; the row is greyed
out for color films and keeps its values (`docs/reports/X100T_M64_MONOCHROMATIC_COLOR.md`,
`X100T_M65_MONOCHROMATIC_AVAILABILITY.md`).

## `src/x100t_dev/grain_reference.py`

**It provides** `apply(rows, width, strength, size, seed)`: Taylor Chapman's integer grain, computed block by block with
NumPy for whole-plane comparison with the emulated ARM output, and its helpers `tables`, `band_noise` and `oracle`.

**It depends on** Taylor Chapman's grain oracle, loaded at run time for its tables.

**What it showed:** the emulated grain pass matches the oracle row for row (`tests/test_grain_arm.py`).

## `mod/x100t_playback.c`

**It provides** the answers stock playback asks about a picture's size, so that each added size is treated as the stock
3:2 frame it was cut from: `x100t_playback_allowed(width, height)`, `x100t_playback_class(width, height)`,
`x100t_playback_resize(parameters)`, `x100t_playback_size_code(destination, source, size)`,
`x100t_playback_encode_index(width, height, mode)`, and for phone copies `x100t_phone_class`, `x100t_phone_fits` and
`x100t_phone_request`. Frames of any other size keep stock's answer. The default build includes it since M84
(`X100T_PLAYBACK=0` builds without it).

**It depends on** the approach and hook choice of Christopher Rudmin's shaped-capture playback, with the X100T 1.11
addresses of the same stock routines.

**What it showed:** quality icons, RAW CONVERSION, RESIZE and CROP for all eighteen added sizes, and phone copies in
every ratio (`docs/reports/X100T_M80_NATIVE_PLAYBACK.md`, `X100T_M81_NATIVE_RESIZE.md`, `X100T_M84_PLAYBACK_DEFAULT.md`,
`X100T_M87_WIRELESS_GEOMETRY.md`).

## `mod/x100t_raf_geometry.c`

**It provides** `x100t_raf_records(source, destination, tags, count)`: while the RAF's records are written, it rewrites
the RAFData record of a wide added size (65:24, 17:6, 2.35:1) as a letterbox of the 3:2 frame, as stock does for 16:9.
Every other RAF keeps stock's record. Opt-in (`X100T_RAF_GEOMETRY=1`).

**It depends on** Christopher Rudmin's aspect-ratio RAF code, with the X100T 1.11 record layout measured from stock RAFs.

**What it showed:** the record is rewritten as intended; stock RAW CONVERSION develops the full frame for every aspect
anyway (`docs/reports/X100T_M81_RAF_GEOMETRY.md`, `X100T_M82_STOCK_RAW_BEHAVIOR.md`).

# Feature status

Generated from `inventory/feature_inventory.json` (milestone M47, 65 entries): the project's authoritative inventory of
FujiMod functionality as it applies to the X100T on firmware 1.11. Do not edit by hand.

**Classes:** NOT IMPLEMENTED, BLOCKED (cannot proceed: missing definition, hardware, or a safety gate), HOST ONLY
(a computer-side tool, not in-camera), EMULATOR PARTIAL, EMULATOR VERIFIED (works in the emulated camera with its
documented controls), HARDWARE VERIFIED, HARDWARE LIMITATION. **Nothing is hardware verified.**

| Class | Count |
|---|---|
| NOT IMPLEMENTED | 33 |
| BLOCKED | 14 |
| HOST ONLY | 4 |
| EMULATOR PARTIAL | 6 |
| EMULATOR VERIFIED | 8 |
| HARDWARE VERIFIED | 0 |
| HARDWARE LIMITATION | 0 |

## Film simulations

| Feature | Status | Notes |
|---|---|---|
| FILM SIMULATION (refined and added films) | EMULATOR PARTIAL | the emulated still model uses borrowed X-E2 sensor data, so comparisons show films differing, not X100T or X100VI color accuracy; a private upstream change's calibrated route not integrated |
| Hide Films | EMULATOR VERIFIED | HOST + EMULATOR: SETTINGS.JSN films.hidden; host page hide_films_page.py; mod filters all four pickers (M29-M38) |
| FILM SIMULATION BKT | EMULATOR PARTIAL | bracket capture needs the declared face-result model (X100T_BRACKET_REPORT.md) |
| FILM ICONS | EMULATOR VERIFIED | EMULATOR (partial): mod draws tile icons for card films (x100t_fx_tile_icons) |
| COLOR NEGATIVE / NEGATIVE | NOT IMPLEMENTED | NOT IMPLEMENTED |
| Card films (films on SD card) | EMULATOR VERIFIED | EMULATOR: 16 card films 200-215, full lifecycle (tracker F11); HOST: editor writes card films |

## Film editing

| Feature | Status | Notes |
|---|---|---|
| FILM EDITOR | HOST ONLY | HOST: recipe/film editor (recipe_editor.py) writes card films; NOT in-camera |
| Multipass / separate R/G/B curves | NOT IMPLEMENTED | NOT IMPLEMENTED |

## JPEG effects

| Feature | Status | Notes |
|---|---|---|
| GRAIN EFFECT | EMULATOR PARTIAL | TEXTURE not implemented; not Fujifilm's algorithm; hardware not verified. The M44 menu defects are resolved in M46 |
| CLARITY | EMULATOR VERIFIED | not FujiMod's or Fujifilm's algorithm; emulated cost about 1.04 billion instructions per shot (the costliest effect); 377,088 bytes from the halation lease (peak unchanged); hardware not verified |
| COLOR CHROME / FX BLUE | EMULATOR VERIFIED | law fitted to the X100VI; hardware not verified |
| MONOCHROMATIC COLOR (WARM-COOL, MAGENTA-GREEN -9..+9) | NOT IMPLEMENTED | NOT IMPLEMENTED (stock X100T has no such row) |
| HALATION (STRENGTH, COLOR) | EMULATOR VERIFIED | ULTRA and SIZE are original extensions, not FujiMod's or Fujifilm's algorithm; large white areas flood adjacent dark regions by engine design; memory: a 503,168-byte lease from stock's resource group 0x22 (unchanged by SIZE), tables in the unverified candidate region; hardware not verified |
| LIGHT LEAKS (incl. EXPIRED) | NOT IMPLEMENTED | NOT IMPLEMENTED |
| FILM BORDERS | NOT IMPLEMENTED | NOT IMPLEMENTED |
| DATE STAMP | NOT IMPLEMENTED | NOT IMPLEMENTED |

## Image quality

| Feature | Status | Notes |
|---|---|---|
| TONE CURVE (HIGHLIGHTS/SHADOWS -2..+2) | NOT IMPLEMENTED | EMULATOR (stock range): stock highlight/shadow tone recalled by recipes; extended half-steps NOT IMPLEMENTED (tracker F20, F21) |
| Extended tone and color steps (half-steps; COLOR beyond ±2) | NOT IMPLEMENTED | NOT IMPLEMENTED |
| D RANGE PRIORITY | NOT IMPLEMENTED | NOT IMPLEMENTED (combination of stock DR and tone rows; tracker F22) |
| NOISE REDUCTION modes | NOT IMPLEMENTED | NOT IMPLEMENTED (stock NR only) |
| ULTRAFINE+RAW / JPEG quality | NOT IMPLEMENTED | NOT IMPLEMENTED |
| PIXEL MAPPING (FUJIMOD/HOTPIX.TXT) | BLOCKED | NOT IMPLEMENTED |
| RAW CONVERSION additions | NOT IMPLEMENTED | NOT IMPLEMENTED |

## Recipes and custom settings

| Feature | Status | Notes |
|---|---|---|
| Recipes: library of up to 255 named recipes, 7 favorites on C1-C7 | EMULATOR PARTIAL | no native on-camera library browser |
| Recipe browsing: BY NAME, BY FILM SIMULATION, BY AUTHOR, ANY COLOR, ANY MONOCHROME, USES CUSTOM FILM, HIDDEN | HOST ONLY | HOST (M39 library, M40 CLI): python -m x100t_dev.recipe_browser list/show with name, film, author, kind and hidden filters (tests/test_m40_recipe_browser.py) |
| Recipe author NAME and URL | HOST ONLY | HOST (M39): optional author metadata |
| AUTO-UPDATE CURRENT / SAVE ALL / SAVE CURRENT AS NEW | NOT IMPLEMENTED | NOT IMPLEMENTED in camera; the host browser can create and edit recipes (not the same feature) |
| Q menu recipe switching / command dial from BASE | NOT IMPLEMENTED | NOT IMPLEMENTED |
| RECIPE IN EXIF | HOST ONLY | HOST: recipe_exif.py writes ImageDescription on a copy, metadata-only, idempotent (M32-M38); in-camera NOT IMPLEMENTED (tracker F36) |
| CUSTOM SETTINGS BKT | NOT IMPLEMENTED | NOT IMPLEMENTED |
| DISPOSABLE (rolls of 24/27/36) | NOT IMPLEMENTED | NOT IMPLEMENTED |

## Framing and aspect ratios

| Feature | Status | Notes |
|---|---|---|
| ASPECT RATIO (17:6 … 1:1; up to 8 custom; hide) | NOT IMPLEMENTED | NOT IMPLEMENTED |
| SURROUND VIEW / DESQUEEZE / DESQUEEZE JPEG | NOT IMPLEMENTED | NOT IMPLEMENTED |
| FRAMING GUIDELINE (grids, golden ratio/spiral, dynamic symmetry) | NOT IMPLEMENTED | NOT IMPLEMENTED |
| DIGITAL FOCAL LENGTH / RAW TELECONVERTER | NOT IMPLEMENTED | NOT IMPLEMENTED (X100T has a stock digital teleconverter; FujiMod additions not traced) |

## Focus and exposure

| Feature | Status | Notes |
|---|---|---|
| HIGHLIGHT metering / RAW HIGHLIGHT | BLOCKED | NOT IMPLEMENTED |
| MF SNAP FOCUS / ZONE FOCUS | BLOCKED | NOT IMPLEMENTED |
| Focus/Exposure Lock changes | BLOCKED | NOT IMPLEMENTED |

## Shooting controls

| Feature | Status | Notes |
|---|---|---|
| SOFTWARE ND | BLOCKED | NOT IMPLEMENTED |
| INTERVAL TIMER (∞) | NOT IMPLEMENTED | NOT IMPLEMENTED |
| Unlocked controls / BUTTON-DIAL SETTING | NOT IMPLEMENTED | NOT IMPLEMENTED |
| TOUCH SCREEN SETTING | BLOCKED | NOT APPLICABLE / BLOCKED: the X100T has no touch screen |
| QUICK START / power management | BLOCKED | NOT IMPLEMENTED |

## Menus and interface

| Feature | Status | Notes |
|---|---|---|
| MENU STYLE / MENU ORDER / MENU ANIMATIONS | NOT IMPLEMENTED | NOT IMPLEMENTED |
| HUD LAYOUT / OVERLAY OPACITY | NOT IMPLEMENTED | NOT IMPLEMENTED |
| HIDE FEATURES | NOT IMPLEMENTED | NOT IMPLEMENTED (Hide Films only) |
| Build overlay / welcome message | NOT IMPLEMENTED | NOT IMPLEMENTED |

## Movie recording

| Feature | Status | Notes |
|---|---|---|
| F-LOG RECORDING / movie film simulation | BLOCKED | BLOCKED: movie NOT-EXERCISED (two model refusals, M34-M38) |
| HDMI OUTPUT | BLOCKED | BLOCKED |

## System, storage and diagnostics

| Feature | Status | Notes |
|---|---|---|
| CHECK FOR UPDATES (Wi-Fi) | BLOCKED | BLOCKED: Wi-Fi NOT-EXERCISED; no network or updater work allowed |
| BACK UP INTERNAL DATA (BACKUP folder) | BLOCKED | BLOCKED: camera data access |
| BOOT SETUP / boot resilience (SD dual boot) | BLOCKED | BLOCKED: no boot media or physical firmware output allowed |
| Hardware divide / live view optimization | NOT IMPLEMENTED | NOT IMPLEMENTED |
| USB DEBUGGING / BUG REPORTS | BLOCKED | BLOCKED: no USB operations allowed |
| DATE FOLDERS / FORMAT CARD NAME | NOT IMPLEMENTED | NOT IMPLEMENTED |
| FUJIMOD SET-UP info (FIRMWARE, MODS, BUILT, COMMIT) | NOT IMPLEMENTED | NOT IMPLEMENTED |

## Image processing

| Feature | Status | Notes |
|---|---|---|
| GRAIN TEXTURE | BLOCKED | the FujiMod manual (grain-effect-and-clarity page, read 2026-11-29) names TEXTURE but lists no options; Taylor's grain engine exposes only strength and size; no option names are invented |
| HALATION SIZE (REALISTIC, MEDIUM, LARGE) | EMULATOR VERIFIED | not FujiMod's definition (the manual states only 'how far the glow spreads'); hardware not verified |
| HALATION ULTRA strength | EMULATOR VERIFIED | not FujiMod's definition (the manual lists ULTRA without defining it); hardware not verified |
| Continuous-burst limitation of still passes | EMULATOR PARTIAL | the pass skips burst frames by code (mod/x100t_still_effects.c, ui_input_settings +0x0c == 1); not exercised with a burst in M44 |

## Recipes

| Feature | Status | Notes |
|---|---|---|
| Halation size in recipes and EXIF | EMULATOR PARTIAL | recipes: halation_size and Ultra are parsed by the mod and written by the host editor, and recall in the emulator (M47); EXIF: depends on RECIPE IN EXIF, still host only |

## Exposure

| Feature | Status | Notes |
|---|---|---|
| Crop-aware exposure metering | NOT IMPLEMENTED |  |
| D RANGE PRIORITY STRONG tone-curve update | NOT IMPLEMENTED |  |

## System

| Feature | Status | Notes |
|---|---|---|
| Power-off prevention during system operations | NOT IMPLEMENTED | needs the physical readiness gate for any camera evidence |
| Automatic boot self-disable correction | NOT IMPLEMENTED | boot behavior is physical-gated |

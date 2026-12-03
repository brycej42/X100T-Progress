# Feature status

Generated from `inventory/feature_inventory.json` (milestone M57, 65 entries): the project's authoritative inventory of
FujiMod functionality as it applies to the X100T on firmware 1.11. Do not edit by hand.

**Classes:** NOT IMPLEMENTED, BLOCKED (cannot proceed: missing definition, hardware, or a safety gate), HOST ONLY
(a computer-side tool, not in-camera), EMULATOR PARTIAL, EMULATOR VERIFIED (works in the emulated camera with its
documented controls), HARDWARE VERIFIED, HARDWARE LIMITATION. **Nothing is hardware verified.**

| Class | Count |
|---|---|
| NOT IMPLEMENTED | 29 |
| BLOCKED | 15 |
| HOST ONLY | 3 |
| EMULATOR PARTIAL | 7 |
| EMULATOR VERIFIED | 11 |
| HARDWARE VERIFIED | 0 |
| HARDWARE LIMITATION | 0 |

## Film simulations

| Feature | Status | Notes |
|---|---|---|
| FILM SIMULATION (refined and added films) | EMULATOR PARTIAL | the emulated still model uses borrowed X-E2 sensor data, so comparisons show films differing, not X100T or X100VI color accuracy; a private upstream change's calibrated route not integrated; M52: ETERNA, Bleach Bypass, Nostalgic Neg. and REALA ACE carried from X100VI relative to PROVIA (film_transfer.py), removing X100VI's toe and sensor correction; the method reproduces X100T's own five shared stock films (model mean dE76 2.3 vs 7.6 direct; emulator Velvia 3.4 vs 7.8, Classic Chrome 3.1 vs 9.0); still original approximations, no X100T or X100VI photograph compared; stock films pixel-identical (X100T_M52_FILM_SIMULATION_ACCURACY.md) |
| Hide Films | EMULATOR VERIFIED | HOST + EMULATOR: SETTINGS.JSN films.hidden; host page hide_films_page.py; mod filters all four pickers (M29-M38) |
| FILM SIMULATION BKT | EMULATOR PARTIAL | bracket capture needs the declared face-result model (X100T_BRACKET_REPORT.md) |
| FILM ICONS | EMULATOR VERIFIED | EMULATOR (partial): mod draws tile icons for card films (x100t_fx_tile_icons) |
| COLOR NEGATIVE / NEGATIVE | NOT IMPLEMENTED | NOT IMPLEMENTED |
| Card films (films on SD card) | EMULATOR VERIFIED | M50: base-only card films (200 classic-chrome, 201 pro-neg-hi, 203 eterna, 204 classic-neg) are pixel-identical to their base on the camera-side scene; M49's 'renders as PROVIA' was the bounded chart, written after film processing; M52: bases eterna and classic-neg still equal their films after the change; malformed and unknown-base files refused in every picker |

## Film editing

| Feature | Status | Notes |
|---|---|---|
| FILM EDITOR | HOST ONLY | HOST: recipe/film editor (recipe_editor.py) writes card films; NOT in-camera |
| Multipass / separate R/G/B curves | NOT IMPLEMENTED | NOT IMPLEMENTED |

## JPEG effects

| Feature | Status | Notes |
|---|---|---|
| GRAIN EFFECT | EMULATOR PARTIAL | TEXTURE not implemented; not Fujifilm's algorithm; hardware not verified. The M44 menu defects are resolved in M46 |
| CLARITY | EMULATOR VERIFIED | not FujiMod's or Fujifilm's algorithm; emulated cost about 0.54 billion board instructions per shot on the chart (M47: 1.04 billion), 0.59 billion on the camera-side scene; 377,088 bytes from the halation lease (peak unchanged); hardware not verified |
| COLOR CHROME / FX BLUE | EMULATOR VERIFIED | law fitted to the X100VI; hardware not verified |
| MONOCHROMATIC COLOR (WARM-COOL, MAGENTA-GREEN -9..+9) | NOT IMPLEMENTED | NOT IMPLEMENTED (stock X100T has no such row) |
| HALATION (STRENGTH, COLOR) | EMULATOR VERIFIED | ULTRA and SIZE are original extensions, not FujiMod's or Fujifilm's algorithm; large white areas flood adjacent dark regions by engine design; memory: a 503,168-byte lease from stock's resource group 0x22 (unchanged by SIZE), tables in the unverified candidate region; hardware not verified; M51: the mod image (code, constants and zero-initialized tables) is 299,428 of 327,680 bytes (headroom 28,252), checked at build and install by memory_layout.py; upstream's 0x2488000 spill range UNKNOWN for hardware, emulator experiment only |
| LIGHT LEAKS (incl. EXPIRED) | EMULATOR VERIFIED | M55: native FILM EFFECTS > LIGHT LEAKS page (LEAKS OFF/SUBTLE/STRONG, COLOR WARM/RED/RAINBOW, EXPIRED OFF/ON; defaults OFF, WARM, OFF), persisted values 8-10 (settings 0x3f8-0x3fa), FujiMod recipe keys light_leaks, light_leaks_color, light_leaks_expired, C1-C7, FILM EFFECTS RESET, restart; emulator-verified (X100T_M55_NATIVE_LIGHT_LEAKS.md). Algorithm: original approximation of FujiMod's documented behavior, not an exact match; monochrome leaks are brightness-only by our choice; hardware not verified |
| FILM BORDERS | EMULATOR VERIFIED | M56: native SHOOTING MENU 6 > CREATIVE EFFECTS > FILM BORDERS (BORDERS OFF/ON, STYLE 35MM NEGATIVE, 35MM SLIDE, INSTANT, THIN BLACK, 35-TO-120; defaults OFF, 35MM NEGATIVE), values 11-12 (settings 0x3fb-0x3fc), FujiMod recipe keys film_borders and film_borders_style, C1-C7, FILM EFFECTS RESET, restart; drawn in place in the saved window at every size (X100T_M56_FILM_BORDERS.md). Original implementation of FujiMod's documented proportions and wording, not an exact match: own 5x7 font, square-dot edge print (no anti-aliased glyphs), frame number not saved across power-off, holes near black; NEGATIVE (C-41 inversion) not implemented; hardware not verified. M57 review: NEGATIVE belongs to this entry (FujiMod lists it on the FILM BORDERS page) but has its own recipe key (negative: off, on); the entry stays EMULATOR VERIFIED for the frames, with completeness recorded as incomplete. NEGATIVE's requirements are in X100T_M57_HANDOFF.md; it was not implemented in M57 |
| DATE STAMP | EMULATOR VERIFIED | M57: native SHOOTING MENU 6 > CREATIVE EFFECTS > DATE STAMP (STAMP OFF/ON, STYLE ORANGE LED/WHITE/YELLOW, FORMAT 'YY MM DD/DD MM 'YY/MM DD 'YY/TIME, CORNER BOTTOM RIGHT/LEFT; defaults OFF, ORANGE LED, 'YY MM DD, BOTTOM RIGHT), values 13-16 (settings 0x3ec-0x3ef) in settings format 3, FujiMod recipe keys date_stamp, _style, _format, _corner, SAVE, C1-C7, FILM EFFECTS RESET, cold boot (X100T_M57_DATE_STAMP.md). Original implementation (own seven-segment digits, own colours and proportions), not an exact match of FujiMod's rendering. Clock: stock's word 0xd6ce34, the same date stock writes to EXIF; no stock 'clock not set' flag identified, so an unset clock stamps what EXIF records; years outside 2000-2099 draw nothing (host only: the emulated RTC stops at 2050). The RAF's embedded preview shows the stamp (stock's downscale); the CFA is untouched. ORANGE LED costs about 60 M emulated board instructions per shot (glow). Hardware not verified |

## Image quality

| Feature | Status | Notes |
|---|---|---|
| TONE CURVE (HIGHLIGHTS/SHADOWS -2..+2) | NOT IMPLEMENTED | EMULATOR (stock range): stock highlight/shadow tone recalled by recipes; extended half-steps NOT IMPLEMENTED (tracker F20, F21) |
| Extended tone and color steps (half-steps; COLOR beyond ±2) | NOT IMPLEMENTED | M48: not implemented. Half steps through stock's tone registers were shown only at H+0.5 on PROVIA and the words depend on film and the other tone control; there is no stock or other established reference beyond ±2, so no extension was implemented (X100T_M48_EXTENDED_SETTINGS.md) |
| D RANGE PRIORITY | NOT IMPLEMENTED | NOT IMPLEMENTED (combination of stock DR and tone rows; tracker F22) |
| NOISE REDUCTION modes | BLOCKED | M48: blocked on evidence. The emulator does not model noise-reduction pixel processing: stock NR -2, 0 and +2 JPEGs are pixel-identical under emulation (X100T_TONE_AND_NR.md), so no extended or OFF mode can be validated; stock -2 already sets the identified strength field to 0 (X100T_M48_EXTENDED_SETTINGS.md) |
| ULTRAFINE+RAW / JPEG quality | NOT IMPLEMENTED | NOT IMPLEMENTED |
| PIXEL MAPPING (FUJIMOD/HOTPIX.TXT) | BLOCKED | NOT IMPLEMENTED |
| RAW CONVERSION additions | NOT IMPLEMENTED | NOT IMPLEMENTED |

## Recipes and custom settings

| Feature | Status | Notes |
|---|---|---|
| Recipes: library of up to 255 named recipes, 7 favorites on C1-C7 | EMULATOR PARTIAL | native: at most 32 recipes, the first by file name; saved recipes take default names RECnnnnn (no native text entry); favorites assign the recipe last applied; no native edit, duplicate, delete, rename, import or export (the card is the exchange with the host tools); host: 255 recipes; hardware not verified; M51: management code compiled for size (-Os), same files and behavior; M53: native DUPLICATE RECIPE (a byte-identical new RECnnnnn.JSN through the verified save route) and DELETE RECIPE (stock's path delete 0x99a4a8, verified gone; refused while a favorite names the recipe) on SHOOTING 6; native naming and editing still absent (X100T_M53_NATIVE_RECIPE_EDITOR.md, X100T_M53_RECIPE_NAMING.md) |
| Recipe browsing: BY NAME, BY FILM SIMULATION, BY AUTHOR, ANY COLOR, ANY MONOCHROME, USES CUSTOM FILM, HIDDEN | EMULATOR PARTIAL | M49 native: one list in file-name order showing each recipe's name and its favorite slot; the filters (film, author, color/monochrome, custom film, hidden) remain host only (recipe_browser.py) |
| Recipe author NAME and URL | HOST ONLY | HOST (M39): optional author metadata |
| AUTO-UPDATE CURRENT / SAVE ALL / SAVE CURRENT AS NEW | NOT IMPLEMENTED | NOT IMPLEMENTED in camera; the host browser can create and edit recipes (not the same feature) |
| Q menu recipe switching / command dial from BASE | NOT IMPLEMENTED | NOT IMPLEMENTED |
| RECIPE IN EXIF | HOST ONLY | M50: capture header built by 0x1cb58b8 (called from 0x1caf794 with a context whose word 0 is the destination): SOI, APP1, IFDs (0x750 bytes here) at the destination, the length stored, then the thumbnail and stream placed after the measured header; APP1 is a fixed 65,468 bytes (thumbnail reserve plus ~56 KB unreferenced, of unknown purpose); destination supplied by the JPEG request, its allocation and capacity not identified: in-camera writing stays blocked (X100T_M50_CAPTURE_METADATA.md). Host transformation unchanged |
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

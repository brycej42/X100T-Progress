# X100T-Progress

An independent development project bringing applicable [FujiMod](https://fujimod.com) functionality to the **Fujifilm
X100T, firmware 1.11**, while keeping the camera's original interface: the stock menus, fonts, icons, highlights and
navigation.

This repository shares the actual development work for anyone else working on the X100T:
- reverse-engineered firmware facts;
- the emulated-camera modification source;
- tools, diagnostics, emulator fixes and tests;
- milestone reports, including the approaches that failed.

> **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
>
> Everything here runs in an emulated X100T. Nothing has been run on a physical camera, and nothing here is firmware
> to install. See [SAFETY.md](SAFETY.md).

## Highlights (emulator verified unless marked)

![SHOOTING MENU 6: effects and recipe management](docs/images/m76-shooting-menu-6.png)

**A genuine sixth SHOOTING tab** in the stock tab registry (key `0xd7`):
- its icon is assembled from the stock "6" glyph;
- the eight-slot column scrolls natively, so all nine tabs stay reachable;
- the FILM EFFECTS and CREATIVE EFFECTS pages are built on stock's MOVIE SET-UP page architecture, with room for 128
  setting IDs and 13 pages;
- values are right-aligned within 1–3 px of stock's edge.

Details: [docs/reports/X100T_M46_MENU_ARCHITECTURE.md](docs/reports/X100T_M46_MENU_ARCHITECTURE.md),
[docs/reports/X100T_M65_NATIVE_MENU_ARCHITECTURE.md](docs/reports/X100T_M65_NATIVE_MENU_ARCHITECTURE.md).

**Native photographic effects**, applied by ARM code in the emulated camera before stock's JPEG encoder:
- grain, halation, and Color Chrome / FX Blue, run by Taylor Chapman's engines, which are not included (see [DEPENDENCIES.md](DEPENDENCIES.md));
- **our original approximations**: halation SIZE (REALISTIC, MEDIUM, LARGE) and ULTRA, the RED halation color,
  CLARITY (+5 … −5, luma only), and half-step HIGHLIGHT and SHADOW TONE (±0.5, ±1.5; emulator partial);
- **our original implementations of FujiMod's documented creative effects**: LIGHT LEAKS (with EXPIRED),
  FILM BORDERS (five styles), NEGATIVE (an unconverted color negative on an orange base) and DATE STAMP. FujiMod's
  documentation defines what they do; the code, fonts and art are ours, and the output is not expected to match
  FujiMod's;
- MONOCHROMATIC COLOR (WARM-COOL, MAGENTA-GREEN, ±9). Its toning stage is adapted from Taylor Chapman's library:
  the integration is published, the adapted stage is held back;
- VIGNETTE (OFF, WEAK, MEDIUM, STRONG) as a native CREATIVE EFFECTS row, and SMOOTH SKIN as a native setting. Their
  engines are Taylor Chapman's (with tomasrotger's VIGNETTE port) and Christopher Rudmin's, and are not included.

[docs/PHOTOGRAPHIC_EFFECTS.md](docs/PHOTOGRAPHIC_EFFECTS.md) separates whose work is which and gives the measurements.

![LIGHT LEAKS on the reference chart and the camera-side scene](docs/images/m55-light-leaks.png)

![Combined creative effects: leaks, borders and the date stamp](docs/images/m57-combined-effects.png)

![NEGATIVE with films, effects, recipes and persistence](docs/images/m58-negative.png)

![Half-step HIGHLIGHT TONE in the stock list](docs/images/m72-half-step-tone-list.png)

**Image formats:**
- ULTRAFINE and ULTRAFINE+RAW in stock IMAGE QUALITY (about 15 % larger than FINE; not lossless);
- added aspect ratios 65:24, 4:3, 5:4, 17:6, 2.35:1 and 7:6 in IMAGE SIZE and Q, each an exactly centered crop of the
  stock 3:2 encode with matching Exif. RAW is never cropped (emulator partial).

![Added aspect ratios in IMAGE SIZE](docs/images/m76-image-size-aspects.png)

**Options built but off by default:** FILM ROLL with a frame counter, and the LINE and SEMI-TRANSPARENT framing styles.
The added ratios are masked in black on the LCD and EVF; the optical viewfinder is not modeled.

**RAW CONVERSION:** the added and card films in stock's film picker, with WB SHIFT and the effects that fit its
memory: grain, Color Chrome, light leaks, borders, NEGATIVE, MONOCHROMATIC COLOR and VIGNETTE. Halation and clarity
are blocked there by memory (emulator partial).

**Playback of the added sizes:** stock playback shows their quality, and RAW CONVERSION, RESIZE and CROP work on them
(default since M84). The hooks are adapted from Christopher Rudmin's code and are held back. Phone copies keep the
picture's shape in all nine ratios (experimental emulator build 12).

![Playback of every added size: quality icons and RAW CONVERSION](docs/images/m80-playback-added-sizes.png)

**Recipes in the camera:**
- a native RECIPES list on SHOOTING MENU 6 (up to 32 recipes from the card), applied all or nothing;
- SAVE CURRENT SETTINGS, UPDATE, DUPLICATE, DELETE, NAME and RENAME RECIPE (a native text-entry screen built from
  the camera's own menu primitives), UNSELECT RECIPE and COMPARE WITH CURRENT;
- FAVORITE RECIPES on C1–C7, with a question before a favorite is replaced, names for C1–C7, and SETTING CONTROL per
  effect group;
- CUSTOM SETTINGS BKT: one press, three JPEGs developed with any three of C1–C7, each pixel-identical to a single shot;
- FujiMod's recipe keys for every effect.

The host tools (library, browser, editor, card exchange) still do filtering, import and export.

**Film simulations:**
- added films in the stock picker;
- card films (films loaded from the SD card);
- hidden films;
- FILM SIMULATION BKT with all 20 films, each frame keeping its own film and effects;
- C1–C7 recall.

Since M52, the four films carried from the X100VI are transferred relative to PROVIA. Checked against the five films
both bodies share, this reproduces X100T's own versions far more closely than a direct copy (mean ΔE76 2.3 against
7.6 in the model). They are still approximations ([docs/reports/X100T_M52_FILM_SIMULATION_ACCURACY.md](docs/reports/X100T_M52_FILM_SIMULATION_ACCURACY.md)).

**Settings:** format 3 migrates every earlier file without loss and refuses later formats rather than truncating them
([docs/reports/X100T_M57_SETTINGS_MIGRATION.md](docs/reports/X100T_M57_SETTINGS_MIGRATION.md)).

**Emulator work:**
- a correction for Unicorn's translated-code buffer, which crashed long sessions at shutdown;
- our changes to the approved emulator, as GPL patches against FujiMod `8ecd0309` with a verifier ([emulator-patches/](emulator-patches/README.md));
- enforced emulator identity;
- a bounded chart route, and test scenes fed to the emulated sensor;
- memory-layout checks that refuse overruns and overlaps at build and at install;
- the mod image is built with Thumb-2 and -Oz where they were qualified: 311,529 of 327,680 bytes.

## Status: milestone M87, sealed

Everything here corresponds to the sealed M87 state. Each copied source matches the M87 end record, or the tree that
was hashed after the final M87 regression: 4,226 passed, 0 failed, 0 skipped, no source or evidence changed. Later,
unsealed work is not included.

- [FEATURE_STATUS.md](FEATURE_STATUS.md): the 65-entry inventory, generated from
  [inventory/feature_inventory.json](inventory/feature_inventory.json) as it stood at M83, the last milestone that
  regenerated it. 16 emulator verified, 8 emulator partial, 3 host only, 15 blocked, 23 not implemented, 0 hardware
  verified. Changes from M84 on are in [docs/reports/X100T_FEATURE_MATRIX.md](docs/reports/X100T_FEATURE_MATRIX.md) and
  the blocker register [docs/reports/X100T_BLOCKER_DATABASE.md](docs/reports/X100T_BLOCKER_DATABASE.md).
- [ROADMAP.md](ROADMAP.md), [KNOWN_ISSUES.md](KNOWN_ISSUES.md) and [docs/HISTORY.md](docs/HISTORY.md), which lists
  the corrections.

## Where things are

| Path | Contents |
|---|---|
| [TECHNICAL_INDEX.md](TECHNICAL_INDEX.md) | each contribution: problem, firmware facts, source, dependencies, reproduction, tests, limits, verification |
| `src/x100t_dev/` | Python: emulator drivers, menu installers, firmware fact tools, recipe tools, diagnostics |
| `mod/` | C and ARM assembly of the emulated-camera modification (our code; Taylor Chapman's engines are external) |
| `tests/` | the regression tests (most read recorded run evidence that is not published; see TECHNICAL_INDEX.md) |
| `tools/mNN_tools/` | per-milestone analysis and run tools |
| `docs/reports/` | milestone reports and technical notes (history kept, corrections included) |
| `docs/images/` | emulator screenshots and reference-chart comparisons |
| `emulator-patches/` | our approved-emulator changes (GPL-2.0-only patches), the verifier, and the Unicorn code-buffer diagnosis |
| [docs/PHOTOGRAPHIC_EFFECTS.md](docs/PHOTOGRAPHIC_EFFECTS.md) | our original effects versus the engines and the FujiMod definitions |
| [docs/HELD_BACK.md](docs/HELD_BACK.md) | interfaces and findings of the ten files not published |
| [MANIFEST.md](MANIFEST.md) | every published file with its source and SHA-256, and every excluded candidate with the reason |

## Can I build or run it?

**Not as a whole. The repository is not buildable on its own.** The code is published so that its methods,
addresses and fixes can be read and reused. Running the emulated camera needs:
- the original firmware;
- FujiMod's emulator built with our patches;
- Taylor Chapman's effect engines;
- private firmware facts;
- ten held-back files;
- for most tests, recorded run evidence.

None of these is redistributed here. **What does run on its own:** the host recipe tools (once the package
initializer is bypassed), the emulator patches against a FujiMod checkout, and some of the published tests.
[docs/RUNNING_INDEPENDENTLY.md](docs/RUNNING_INDEPENDENTLY.md) has the measurements and how to do it.
[DEPENDENCIES.md](DEPENDENCIES.md) says what each part needs.

## Credits and licensing

This project's own code is under **GPL-2.0-or-later** ([LICENSE](LICENSE), [LICENSING.md](LICENSING.md)). The
emulator patches are GPL-2.0-only. Third-party material is **not** included and is not covered by these terms. See
[CREDITS.md](CREDITS.md).

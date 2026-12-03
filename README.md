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

## Highlights (emulator verified)

![Tab column with a sixth SHOOTING tab](docs/images/m46-tabs-and-column.png)

**A genuine sixth SHOOTING tab** in the stock tab registry (key `0xd7`):
- its icon is assembled from the stock "6" glyph;
- the eight-slot column scrolls natively, so all nine tabs stay reachable;
- the FILM EFFECTS and CREATIVE EFFECTS pages are built on stock's MOVIE SET-UP page architecture;
- values are right-aligned within 1–3 px of stock's edge.

Details: [docs/reports/X100T_M46_MENU_ARCHITECTURE.md](docs/reports/X100T_M46_MENU_ARCHITECTURE.md).

**Native photographic effects**, applied by ARM code in the emulated camera before stock's JPEG encoder:
- grain, halation, and Color Chrome / FX Blue, run by Taylor Chapman's engines, which are not included (see [DEPENDENCIES.md](DEPENDENCIES.md));
- **our original approximations**: halation SIZE (REALISTIC, MEDIUM, LARGE) and ULTRA, the RED halation color, and
  CLARITY (+5 … −5, luma only);
- **our original implementations of FujiMod's documented creative effects**: LIGHT LEAKS (with EXPIRED),
  FILM BORDERS (five styles) and DATE STAMP (three styles, four formats, two corners). FujiMod's documentation
  defines what they do; the code, fonts and art are ours, and the output is not expected to match FujiMod's.

[docs/PHOTOGRAPHIC_EFFECTS.md](docs/PHOTOGRAPHIC_EFFECTS.md) separates whose work is which and gives the measurements.

![LIGHT LEAKS on the reference chart and the camera-side scene](docs/images/m55-light-leaks.png)

![Combined creative effects: leaks, borders and the date stamp](docs/images/m57-combined-effects.png)

![The DATE STAMP page and its lists](docs/images/m57-date-stamp-menu.png)

**Recipes in the camera:**
- a native RECIPES list on SHOOTING MENU 6 (up to 32 recipes from the card), applied all or nothing;
- SAVE CURRENT SETTINGS, DUPLICATE RECIPE and DELETE RECIPE through stock's confirmations;
- FAVORITE RECIPES on C1–C7;
- FujiMod's recipe keys for every effect.

The host tools (library, browser, editor, card exchange) still do naming, editing and filtering.

![Native recipe list](docs/images/m49-recipe-library.png)

**Film simulations:**
- added films in the stock picker;
- card films (films loaded from the SD card);
- hidden films;
- three-slot film bracketing;
- C1–C7 recall.

Since M52, the four films carried from the X100VI are transferred relative to PROVIA. Checked against the five films
both bodies share, this reproduces X100T's own versions far more closely than a direct copy (mean ΔE76 2.3 against
7.6 in the model). They are still approximations ([docs/reports/X100T_M52_FILM_SIMULATION_ACCURACY.md](docs/reports/X100T_M52_FILM_SIMULATION_ACCURACY.md)).

**Settings:** format 3 holds 32 values per custom-setting set, migrates every earlier file without loss, and refuses
later formats rather than truncating them ([docs/reports/X100T_M57_SETTINGS_MIGRATION.md](docs/reports/X100T_M57_SETTINGS_MIGRATION.md)).

**Emulator reliability:**
- a correction for Unicorn's translated-code buffer, which crashed long sessions at shutdown;
- our emulator changes, as GPL patches against FujiMod `8ecd0309` with a verifier ([emulator-patches/](emulator-patches/README.md));
- enforced emulator identity;
- a bounded chart route that writes only inside the plane the firmware describes;
- memory-layout checks that refuse overruns and overlaps at build and at install.

## Status: milestone M57, sealed

Everything here corresponds to the sealed M57 state. Each copied source matches the M57 end record, or the tree that
was hashed after the final M57 regression: 3,146 passed, 0 failed, 0 input changes. Later, unsealed work is not
included.

- [FEATURE_STATUS.md](FEATURE_STATUS.md): the authoritative 65-entry inventory, generated from
  [inventory/feature_inventory.json](inventory/feature_inventory.json). 11 emulator verified, 7 emulator partial,
  3 host only, 15 blocked, 29 not implemented, 0 hardware verified.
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
| `emulator-patches/` | our FujiMod emulator changes (GPL-2.0-only patches), the verifier, and the Unicorn code-buffer diagnosis |
| [docs/PHOTOGRAPHIC_EFFECTS.md](docs/PHOTOGRAPHIC_EFFECTS.md) | our original effects versus the engines and the FujiMod definitions |
| [docs/HELD_BACK.md](docs/HELD_BACK.md) | interfaces and findings of the four files not yet published |
| [MANIFEST.md](MANIFEST.md) | every published file with its source and SHA-256, and every excluded candidate with the reason |

## Can I build or run it?

**Not as a whole. The repository is not buildable on its own.** The code is published so that its methods,
addresses and fixes can be read and reused. Running the emulated camera needs:
- the original firmware;
- FujiMod's emulator built with our patches;
- Taylor Chapman's effect engines;
- private firmware facts;
- four held-back files;
- for most tests, recorded run evidence.

None of these is redistributed here. **What does run on its own:** the host recipe tools (once the package
initializer is bypassed), the emulator patches against a FujiMod checkout, and 170 of the published tests.
[docs/RUNNING_INDEPENDENTLY.md](docs/RUNNING_INDEPENDENTLY.md) has the measurements and how to do it.
[DEPENDENCIES.md](DEPENDENCIES.md) says what each part needs.

## Credits and licensing

This project's own code is under **GPL-2.0-or-later** ([LICENSE](LICENSE), [LICENSING.md](LICENSING.md)). The
emulator patches are GPL-2.0-only. Third-party material is **not** included and is not covered by these terms. See
[CREDITS.md](CREDITS.md).

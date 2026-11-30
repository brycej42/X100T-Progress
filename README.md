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
- the FILM EFFECTS pages are built on stock's MOVIE SET-UP page architecture;
- values are right-aligned within 1–2 px of stock's edge.

Details: [docs/reports/X100T_M46_MENU_ARCHITECTURE.md](docs/reports/X100T_M46_MENU_ARCHITECTURE.md).

![FILM EFFECTS pages](docs/images/m46-film-effects-pages.png)

**Native photographic effects**, applied by ARM code in the emulated camera before stock's JPEG encoder:
- grain, halation, and Color Chrome / FX Blue, run by Taylor Chapman's engines, which are not included (see [DEPENDENCIES.md](DEPENDENCIES.md));
- **our original approximations**: halation SIZE (REALISTIC, MEDIUM, LARGE) and ULTRA, the RED halation color, and
  CLARITY (+5 … −5, luma only). FujiMod's manual names these options without defining them, so ours are not
  FujiMod's algorithms. [docs/PHOTOGRAPHIC_EFFECTS.md](docs/PHOTOGRAPHIC_EFFECTS.md) separates whose work is which and
  gives the measurements.

![Halation SIZE and ULTRA on the reference chart](docs/images/m47-halation-size-ultra.png)

![Clarity on gratings: broad structure changes, fine detail does not](docs/images/m47-clarity-gratings.png)

**Film simulations:**
- added films in the stock picker;
- card films (films loaded from the SD card);
- hidden films;
- three-slot film bracketing;
- C1–C7 recall.

**Recipes:** a host-side recipe library, browser and editor, and card exchange.

**Emulator reliability:**
- a correction for Unicorn's translated-code buffer, which crashed long sessions at shutdown;
- our emulator changes, as GPL patches against FujiMod `8ecd0309` with a verifier ([emulator-patches/](emulator-patches/README.md));
- enforced emulator identity;
- a bounded chart route that writes only inside the plane the firmware describes.

## Status: milestone M47, sealed

Everything here corresponds to the sealed M47 state. Each copied source matches the M47 end record, or the tree that
was hashed after the final M47 regression: 2,392 passed, 0 failed, 0 skipped, 0 input changes. Later, unsealed work is
not included.

- [FEATURE_STATUS.md](FEATURE_STATUS.md): the authoritative 65-entry inventory, generated from
  [inventory/feature_inventory.json](inventory/feature_inventory.json). 8 emulator verified, 6 emulator partial, 4 host
  only, 14 blocked, 33 not implemented, 0 hardware verified.
- [ROADMAP.md](ROADMAP.md), [KNOWN_ISSUES.md](KNOWN_ISSUES.md) and [docs/HISTORY.md](docs/HISTORY.md), which lists
  the corrections.

## Where things are

| Path | Contents |
|---|---|
| [TECHNICAL_INDEX.md](TECHNICAL_INDEX.md) | each contribution: problem, firmware facts, source, dependencies, reproduction, tests, limits, verification |
| `src/x100t_dev/` | Python: emulator drivers, menu installers, firmware fact tools, recipe tools, diagnostics |
| `mod/` | C and ARM assembly of the emulated-camera modification (our integration code; the effect engines are external) |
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

None of these is redistributed here. **What does run on its own:** the host recipe tools (Python only), the emulator
patches against a FujiMod checkout, and 170 of the published tests. [docs/RUNNING_INDEPENDENTLY.md](docs/RUNNING_INDEPENDENTLY.md)
has the measurements and how to do it. [DEPENDENCIES.md](DEPENDENCIES.md) says what each part needs.

## Credits and licensing

This project's own code is under **GPL-2.0-or-later** ([LICENSE](LICENSE), [LICENSING.md](LICENSING.md)). The
emulator patches are GPL-2.0-only. Third-party material is **not** included and is not covered by these terms. See
[CREDITS.md](CREDITS.md).

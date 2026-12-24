# Dependencies

None of the following is redistributed here. Where part of this repository needs one, the
[technical index](TECHNICAL_INDEX.md) says so. What runs without them was measured, and is recorded in
[docs/RUNNING_INDEPENDENTLY.md](docs/RUNNING_INDEPENDENTLY.md).

| Dependency | Used by | Status here |
|---|---|---|
| **X100T firmware 1.11** (`FPUPDATE.DAT`, 53,086,984 bytes, SHA-256 `8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d`) | everything that reads stock code or runs the emulator | **not included**; obtain it from Fujifilm. Tools verify the hash and refuse anything else |
| **FujiMod emulator** (Rust, Python bindings, Unicorn), by Jake Teton-Landis | all emulated runs; `import x100t_dev` | **not included**. Public, GPL-2.0. Our three source changes are published in [emulator-patches/](emulator-patches/README.md), against base `8ecd0309` with Unicorn `a2dfdfa0` unchanged. The package accepts only our build's hash (`src/x100t_dev/emulator_identity.py`) |
| **Private firmware facts and tooling** (an X70/X100T reverse-engineering repository: symbol facts, resource-catalog hook plans, a GVFF vector parser, a decompilation used for reference, film generator and thunks) | the menu and film installers, the catalog and icon code, some tools | **not included**: private and unlicensed. The code reads it from `<PRIVATE_CHECKOUT>` or from paths relative to `parents[4]` (`decomp/…`, `firmware/x100t/1.11/facts.json`, `tools/…`) |
| **Taylor Chapman's grain, Color Chrome / FX Blue and halation engines**, our X100T adaptation of the halation engine (RED), and the effect icon motifs | `mod/x100t_still_effects.c`, `src/x100t_dev/still_effects.py`, the icon code | **not included**: authorized for our local use only. The integration code is published and calls the engines through their headers (`x70_grain.h`, `x70_halation*.h`, `x70_color_chrome*.h`) |
| **Jake Teton-Landis's record-memory lease library** | `mod/x100t_fx_memory.c` | **not included** (private) |
| **Taylor Chapman's tone-effects library** (MONOCHROMATIC COLOR's source; with tomasrotger's VIGNETTE port) | `mod/x100t_still_effects.c` (VIGNETTE, development only), the held-back MONOCHROMATIC COLOR stage | **not included**: authorized for our local use only |
| **Experimental FujiMod builds** (a newer FujiMod with our local corrections and upstream contributions) | opt-in experimental runs (`tools/m59_tools`–`m87_tools`) | **not included**; their local patches are not published here. Sealed results use the approved emulator |
| **Menu icon sources** for RECIPES, LIGHT LEAKS, FILM BORDERS / CREATIVE EFFECTS, DATE STAMP and MONOCHROMATIC COLOR | the menu installers | **not included**. The drawings are our own, but the generators sit in the adaptation tree beside Taylor Chapman's code, use the private icon parser, and write icon binaries built on a stock plate template |
| **Ten held-back files** (`film_assets.py`, `film_sources.py`, `x100t_chrome_pass.c`, `x100t_film_processing.c`, `x100t_mono_color.c`/`.h` and its test, `grain_reference.py`, `x100t_playback.c`, `x100t_raf_geometry.c`) | added and card films, film icons, MONOCHROMATIC COLOR, the grain comparison, playback of the added sizes, RAF geometry, some tests |
| **Christopher Rudmin's SMOOTH SKIN engine** | SMOOTH SKIN | **not included**: authorized for our local use only | **held back** until their redistribution rights are established. Their interfaces and findings are in [docs/HELD_BACK.md](docs/HELD_BACK.md) |
| **Recorded run evidence** (`reports/m*-prov`, `reports/custom-run`) | most tests | **not included**: it is large and contains emulated memory images. Curated images and small fault records are included |
| **Toolchains:** Python 3.14 (numpy, Pillow, capstone, pytest), LLVM/clang for ARM (`armv7r-none-eabi`, `armv7a-none-eabi`), a binutils `ld`, Rust for the emulator | builds and tests | install them yourself; versions in `docs/reports/X100T_MOD_BUILD.md` |

**Independently usable** (measured):
- reading the source, reports and firmware facts;
- the host recipe tools: the browser, library, editor, card exchange and recipe EXIF. They need Python only,
  once the package initializer is bypassed as shown in [docs/RUNNING_INDEPENDENTLY.md](docs/RUNNING_INDEPENDENTLY.md);
- `emulator-patches/`, applied to a FujiMod checkout;
- 217 of the published tests.

**Not independently usable:** emulator runs, the mod build (including the native recipe, LIGHT LEAKS, FILM BORDERS and
DATE STAMP code, which is readable C but links against stock addresses), the film and menu installers, and most tests
and analysis tools.

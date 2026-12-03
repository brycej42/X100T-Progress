# What runs without the missing dependencies

**This repository is not buildable or runnable as a whole.** Most of it needs some of: the X100T 1.11 firmware, the
FujiMod emulator built with our patches, Taylor Chapman's engines, private firmware facts, the four held-back files,
or recorded run evidence that is not published (DEPENDENCIES.md). This page records what we measured on a clean copy of
the published tree. The setup was Python 3.14 with numpy, Pillow and pytest, and no emulator, firmware or private
checkout.

## The package refuses to import, by design

`src/x100t_dev/__init__.py` verifies the emulator before anything else loads. It requires the approved FujiMod
build, checked by SHA-256 (`emulator_identity.py`), and then installs the Unicorn code-buffer correction. Without the
emulator, every `import x100t_dev...` fails with `EmulatorIdentityError: no fujimod package is importable`.
`tests/conftest.py` does the same. This fail-closed rule is part of the sealed M57 source, so the copy here keeps it.

To use the host-only tools without the emulator, register the package without running its initializer:

```python
import sys, types
pkg = types.ModuleType('x100t_dev')
pkg.__path__ = ['path/to/X100T-Progress/src/x100t_dev']
sys.modules['x100t_dev'] = pkg

from x100t_dev import recipe_browser
recipe_browser.main(['library.json', 'init'])
```

Anything run this way gets no emulator identity check and no code-buffer correction. That is harmless for the host
tools, which never start the emulator.

## Measured results

| Component | Runs independently? | What we observed |
|---|---|---|
| Recipe browser (`recipe_browser.py`) | **Yes** | `init`, `new`, `list` and `show` completed on a fresh library, schema `x100t-recipe-library-1` |
| Recipe library, recipe editor, card exchange, recipe EXIF (`recipe_library.py`, `recipe_editor.py`, `card_exchange.py`, `recipe_exif.py`) | **Yes, as libraries** | import with Python only. The library, browser and editor are exercised by the 49 recipe tests that pass (below). Card-exchange round-trip tests read an unpublished run record, and the editor's parser-comparison tests need the held-back `film_sources.py`. Recipe EXIF was not exercised |
| 41 of the 106 modules in `src/x100t_dev/` | import | they include `stock_image`, `film_recipes`, `menu_abi`, `hook_verify`, `chart_route`, `test_chart`, `grain_engine` and `memory_layout`. Several then read the firmware or build output when called |
| The other 65 modules | **No** | they need the emulator (`fujimod`, `emulator`), private tools (`tools`), or a held-back file (`film_assets`, `film_sources`) |
| The test suite | **Mostly no** | with the initializer and `conftest.py` bypassed: 1,072 tests collected, **170 passed**, 795 failed or errored, 107 skipped, and 66 modules failed to collect. The failures need the emulator, firmware, unpublished records or held-back files. The sealed regression, with every dependency present, ran 3,146 passed and 0 failed |
| Recipe tests (`test_m39_recipe_library.py`, `test_m40_recipe_browser.py`, `test_m25_recipe_editor.py`) | **Partly** | 49 passed. 21 need `film_sources.py`, and 4 read unpublished run records |
| `mod/` (the emulated-camera modification) | **No** | it links against stock firmware addresses and against the engines and headers that are not included. It is never a firmware image |
| `emulator-patches/` | **Yes**, against a FujiMod checkout | `verify.py` applies the three patches to FujiMod `8ecd0309` and checks the four patched files' hashes |
| Analysis tools in `tools/mNN_tools/` | **Mostly no** | most read the firmware, run records or the private checkout. The ones that work on decoded images need those images |

## With every dependency

With the dependencies available, this tree corresponds to the sealed M57 state: the tests, the run tools
(`tools/m57_tools/runs.py` and earlier) and the reports. Our machine-specific environment files are in
`tools/setup-examples/` as examples only, with their local paths replaced.

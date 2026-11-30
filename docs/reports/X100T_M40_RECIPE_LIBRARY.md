# X100T milestone 40: recipe browser and editor, and host grain (Gates 4–5)

*X100T research and development by Bryce Joles. Host only: nothing here runs in the camera or the emulator, and nothing claims FujiMod file-format compatibility.*

2026-11-28.

## Recipe browser and editor (`src/x100t_dev/recipe_browser.py`)

```
python -m x100t_dev.recipe_browser LIBRARY.json COMMAND ...
```

| Command | Does |
|---|---|
| `init` | an empty `x100t-recipe-library-1` file; refuses an existing one |
| `list [--name] [--film] [--author] [--kind color\|monochrome\|custom-film] [--hidden]` | sorted lines: entry, name, film, author, `C1`–`C7`, `HIDDEN`, `MISSING CARD FILM n.JSN` |
| `show ENTRY` | every setting, as JSON |
| `new ENTRY --name --film [--author] [--description] [--set KEY=VALUE]` | validated by the recipe model |
| `edit ENTRY --set KEY=VALUE` | changes only the given keys; refused values write nothing |
| `duplicate ENTRY NEW [--name]` | a copy under a new entry name |
| `delete ENTRY --yes` | without `--yes` nothing is deleted; a favorite must be unpinned first |
| `pin ENTRY C1..C7`, `unpin C1..C7`, `favorites` | the seven favorites |
| `hide`, `unhide` | hidden recipes leave browsing |
| `missing` | recipes whose card film is not carried (exit 1 if any) |
| `add-card-film FILE` | carry a card film object (200–215) |
| `import FILE [--favorites]` | merge a library or `x100t-card-exchange-1` document; identical entries are skipped, conflicting ones refuse the whole import |
| `export FILE`, `export-exchange FILE` | deterministic library or exchange JSON |

- **Exit status:** 0 done, 1 missing card films, 2 refused (nothing written).
- **Writes** are atomic: a temporary file in the same directory, then `os.replace`.
- **Library change:** `recipe_library.py` gained `replace` (edit keeps favorites and the hidden flag) and two card-film read accessors. Pre-change copy: `reports/m40-prov/recipe_library.py.m39`.
- **Exchange format:** unchanged.

**Tests:** `tests/test_m40_recipe_browser.py` (16, written first; red log `reports/m40-prov/recipe_browser_red.log`). The M39 library tests (27) still pass, including the 255-recipe limit, the seven favorites and exact exchange round trips.

## Host grain (`src/x100t_dev/host_grain.py`, `x100t-host-grain-1`)

`apply(input, output, strength, size, seed)`:
- **Supported input:** JPEG or PNG, mode RGB or L. Other formats and modes are refused, not converted.
- **Output:** a new `.jpg`, `.jpeg` or `.png`. The input path and any existing file are refused, so the original is never written.
- **Algorithm:**
  - seeded PCG64 Gaussian noise; "large" grain is drawn at half resolution, upsampled and box-blurred;
  - the same noise goes on every channel (monochrome grain);
  - amplitude: WEAK 4 and STRONG 8 levels, times `4·y·(1−y)` of luminance, so highlights and shadows get less.
- **Metadata:** EXIF and the ICC profile are copied unchanged; JPEG quality 95.
- **Determinism:** the same input, settings and seed give identical bytes.

**Tests:** `tests/test_m40_host_grain.py` (14, written first; red log `reports/m40-prov/host_grain_red.log`). They cover:
- the original left unchanged;
- determinism and seed sensitivity;
- dimensions and modes;
- neutral colour and mean brightness;
- strength and size effects, and highlight and shadow protection;
- EXIF and ICC kept;
- invalid settings, overwrite refusal, and unsupported formats and modes.

**Not claimed:** equivalence to FujiMod's or Fujifilm's grain, or any in-camera effect. A host preview runs on the finished 8-bit JPEG; the camera's grain runs before compression. Upstream's a private upstream change has an X100VI-law grain for the X-E2S in camera, which would be the route to real in-camera grain on the X100T (see `X100T_M40_UPSTREAM_RECONCILIATION.md`).

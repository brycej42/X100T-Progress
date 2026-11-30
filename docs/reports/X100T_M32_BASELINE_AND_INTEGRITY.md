# X100T milestone 32: baseline and integrity (Gate 0)

*X100T research and development by Bryce Joles.*

2026-11-19. **No camera.**

| Check | Result |
|---|---|
| Firmware | `firmware/x100t/1.11/original/FPUPDATE.DAT`: 53,086,984 bytes, SHA-256 `8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d` |
| Jake's checkout | HEAD `<private rev>`; 20 modified, 0 untracked (read with `git --no-optional-locks`) |
| `records/m31-end` | **354 of 354** hashes verify |
| Older records | every mismatch is a living doc or a tool with a later recorded change (see below) |
| Background processes | none of ours; one unrelated desktop-app runtime (another desktop application) |

## The frozen regression

| Item | Value |
|---|---|
| Command | `python -m pytest tests -q -p no:cacheprovider` |
| Working directory | `.tools/x100t-dev` |
| Start / end | 2026-11-19 01:02:32 → 01:07:44 −06:00 |
| Result | **1,824 passed, 0 failed, 0 skipped, exit 0, 310.05 s** |
| Freeze | `reports/m32_tools/freeze.py` hashed 1,698 input files before and after: **0 differences** |

The freeze covers top-level docs and scripts, `src/`, `mod/`, `tests/`, `records/`, every `reports/m*_tools` and `reports/m*-prov` directory, and every `reports/custom-run/*/run.json`.

Records in `reports/m32-prov/baseline/`: `pytest.log`, `pytest.times`, `environment.txt` (OS, CPU, Python 3.14.8, capstone 5.0.7, pytest 9.1.1, interpreter path, `pip freeze`), `freeze-before.json`, `freeze-after.json` and `freeze-compare.txt`.

**Tier correction.** The brief gave the host tier as 418. M31's final run had 913 replay, 727 host, 128 static and 56 boot tests.

## Older records

Across `m19-end` … `m30-end`, the mismatches are:

- the 9 standing docs;
- `conftest.py`;
- `mod/x100t_fx_recipes.c` (matches `m29-end`);
- `still_effects.py`, `recipe_editor.py`, `recipe_exif.py` and `hide_films_page.py` (all match `m31-end`);
- three analysis tools:
  - `witness_independent.py` matches `m28-end` (M28 svc change);
  - `effect_records.py` matches `m26-end`;
  - `reports/m21_tools/effect_census.py` matches **no** record.

`effect_census.py` was changed in M22 at 16:37, 29 minutes after `m21-end` was sealed. The change was the VFP-double stride fix, documented in `X100T_M22_EFFECT_CENSUS.md:27`. `m22-end` did not list the file, so no record ever hashed it. It is a provenance gap, not unexplained drift. `records/m32-end` hashes every `reports/m*_tools` file to close it.

No `m*-prov` file, witness or census output differs from its record.

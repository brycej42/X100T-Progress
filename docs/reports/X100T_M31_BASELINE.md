# X100T milestone 31: baseline (Gate 0)

*X100T research and development by Bryce Joles.*

2026-11-19. **No camera.**

| Check | Result |
|---|---|
| `records/m30-end` | **368 of 368** hashes verified at the start of M31 |
| Firmware | 53,086,984 bytes, SHA-256 `8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d` |
| Jake's checkout | HEAD `<private rev>`; 20 modified entries (pre-existing), 0 untracked; read with `git --no-optional-locks` only |
| Regression | **1,768 passed, 0 failed, 0 skipped, exit 0, 322.72 s** (2026-11-18 23:56:15 → 2026-11-19 00:01:42 −06:00). Records: `reports/pytest-m31-baseline.log`, `.times`. Command: `python -m pytest tests -q -p no:cacheprovider` |

Host: Windows 11 10.0.26200 on an AMD64 Family 25 Model 68 machine; Python 3.14.8, capstone 5.0.7, pytest 9.1.1.

## Disclosure: the baseline did not run fully alone

While the baseline regression ran, I made additive edits to `still_effects.py` (the new `--watch-ranges` option) and `recipe_exif.py` (idempotence). No emulator boot ran at the same time.

The 1,768 count matches M30's final count and the M30 modules. The run took 35 s longer than M30's 287.48 s. The final M31 regression (see `TEST_RESULTS.md`) ran alone.

## Upstream

There was no `gh api` check in M31; the M30 state is the last recorded one (`reports/m30-prov/upstream/`). Nothing was fetched, merged or pushed.

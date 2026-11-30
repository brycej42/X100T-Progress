# X100T milestone 11: film-switching stress

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Fresh emulated boots of the sixteen-film build (`X100T_FILM_CARDS=16`, adapter `build-cards16`), card `reports/native-recipes/m10/cap16.json` (16 files; IDs 200 and 215 hold the `cf-200` content, the rest the `cf-201` content). Script `reports/m11_stress.py`; records `reports/m11-stress/*/stress.json`, `summary.json`.

## Method

Each run selects films through the native picker, reads stock's stored film after every selection, then opens the menu, Q, takes a lamps shot and checks the menu reopens. Every fourth switch, and before the shot, the board is captured and the capture restored at once (the emulator host defect, `X100T_M11_CRASH_ROOT_CAUSE.md`); `bc.restore` refuses unless every digest matches, so the guest is unchanged by it.

## Results (VERIFIED THROUGH EMULATION)

| Run | Pattern | Seed | Switches | Correct | Restores | Final film | Shot against reference | Menu |
|---|---|---|---|---|---|---|---|---|
| `st-forward` | 200 → 215 | | 16 | 16 | 5 | 39 | 0 differing values (`cf-200`) | Reopened |
| `st-reverse` | 215 → 200 | | 16 | 16 | 5 | 24 | 0 (`cf-200`) | Reopened |
| `st-alternate` | 200, 215 × 10 | | 20 | 20 | 6 | 39 | 0 (`cf-200`) | Reopened |
| `st-random` | 40 random card films | 11 | 40 | 40 | 11 | 33 | 0 (`cf-201`) | Reopened |
| `st-mixed` | 24 random card and built-in films, then 215 | 7 | 25 | 25 | 7 | 39 | 0 (`cf-200`) | Reopened |
| **Total** | | | **117** | **117** | **34** | | **5 of 5 equal** | |

Built-in films in `st-mixed`: PROVIA (0), Velvia (3), Classic Chrome (13), ETERNA (14), Classic Neg. (15), ACROS (20).

The known crash point (seven switches then a shot, in one uninterrupted process) was passed in every run, under the containment.

## Not covered

- Uninterrupted sessions this long: they crash on the emulator host defect, whatever the films.
- A shot after every selection: one shot per run.
- Switching after a reload or a reappearing file: covered for four films in milestone 10 (`dd-reload`, `lc-back`), not at sixteen.

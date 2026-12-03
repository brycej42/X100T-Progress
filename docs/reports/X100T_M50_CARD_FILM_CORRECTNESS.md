# X100T M50: card film correctness

*Card films follow Jake's FujiMod film files and numbering (FUJIMOD/FILMS, IDs 200–215); the X100T adapter and its stock-film sources are ours. X100T research and development by Bryce Joles.*

2026-11-30. Evidence level: full emulated boots of firmware 1.11 under the approved emulator. No camera. The emulator uses X-E2 sensor data, so no X100T colour accuracy is claimed.

## Finding: no defect

M49 saw card film 200 ("base classic-chrome") render as PROVIA. The cause was the measuring route, not the card film.

**The bounded chart (`--chart`) is written into the developed plane after film processing.** Films cannot show there:

| Run | Film | Chart against the PROVIA effects-off chart |
|---|---|---|
| m49-lib-velvia | stock Velvia (value 3) | **pixel-identical** |
| m49-lib-card, m49-manual-card | card film 200 (value 24) | pixel-identical |

**On the camera-side scene** (`--film-scene 0.67`, through film processing; runs `m50-scene-*`, `reports/m50-prov/card-films.json`), each base-only card film is pixel-identical to its base chosen in stock's picker:

| Card film (file: `name`, `base` only) | Value | Against its base | Against PROVIA |
|---|---|---|---|
| 200 `classic-chrome` | 24 | = Classic Chrome (13): **identical** | mean 3.06, max 47 |
| 201 `pro-neg-hi` | 25 | = Pro Neg. Hi (12): identical | mean 1.61, max 37 |
| 203 `eterna` | 27 | = ETERNA (14): identical | — |
| 204 `classic-neg` | 28 | = Classic Neg. (15): identical | — |

## Route, as traced in source

1. `parse_film` (`mod/x100t_fx_recipes.c`) starts from `x100t_film_sources[base]`.
   - These rows are X100T's own stock films, built from its firmware tables (`film_sources.py`), and the adapter's added films.
   - Without a `base`, the film starts from PROVIA.
2. It replaces only the groups the file carries, then checks curve segments and bounds as Jake's `film_parse` does.
3. A base-only file is its base exactly, which the identical scenes confirm.

**Unknown `base` names** are refused: the film gets no row and is counted in FILMS_REFUSED. A recipe naming that card film is refused (M49), never applied as PROVIA.

**Missing-card behavior is unchanged.** A saved card film whose file is gone falls back to PROVIA (`fx_film_fallback`, M33), as before.

**The fixture is complete for its purpose.** A base-only card film is valid and means "that base". No firmware behavior was changed.

## Consequence for testing

Film identity must be measured on the camera-side scene. The chart measures only the still-pass effects. M49's recipe equivalence (recipe-applied against chosen by hand) still holds: both sides used the same route.

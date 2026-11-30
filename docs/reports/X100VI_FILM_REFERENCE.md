# X100VI film reference inventory

*FujiMod by Jake. X100T research and development by Bryce Joles.*

The update was pulled with approval and verified. Decoded data and results stay in the local workspace.

## Minimum input

**One file is enough for ETERNA, Bleach Bypass, Nostalgic Negative and REALA ACE.**

| File | Size | SHA-256 | Available here |
|---|---:|---|---|
| `firmware/x100vi/1.31/original/FPUPDATE.DAT` | 109,251,576 bytes | `0d48d2ae26ac7ebab9b0e4cac56324807ec1ea8ae30df06b0b9e79066dc0a14a` | Yes: pulled, hash verified |


Not needed: the 7.6 MB manual, and the 20 MB default RAF scene.

Parts of that one file that the extraction reads:

| Item | DAT location | Size | SHA-256 |
|---|---|---|---|
| Stream | `0x9c02bc` | Base `0x11c1000`, `0xb22000` bytes | `77456fe5…09d4` |
| Stream | `0x10e02bc` | Base `0x2b8f000`, `0x1539000` bytes | `14b0557b…b174` |
| Factory cfgdata | `0x6602bc..0x8b4bcc` | `0x254910` bytes | `b35b2c02…046e` |

## Existing research that recovers these parameters

- `tools/extract_x100vi_film_engine.py`: recovers 23 enum entries, 34 tone records, tone rows and luma-band branches, offline.
- `research/x100vi-131/film-engine.md`: addresses, layouts and the backport verdict.
- `research/x100vi-131/color-chrome.md`: Color Chrome research.
- `lib/films/generate.py` (private source): produces X70 recipes at build time.
- `film-sims/NOTES.md` (private source): per-film sources and what is lost.

The recipes themselves are **not** checked in. Only Classic Negative's calibrated values are, in `calibrated_films.json`.

## Per-film status on the X70 engine, from Jake's notes

| Film | X100VI source | Tone | What is lost beyond the curve fit |
|---|---:|---|---|
| ETERNA | 18 | 7 / 7 / 7 | No active color group lost |
| Bleach Bypass | 20 | 25 / 25 / 25 | Active extra-color selector 7 |
| Nostalgic Neg. | 21 | 27 / 28 / 29 | Active extra-color selector 8; separate channel curves |
| REALA ACE | 22 | 1 / 1 / 1 | Active six-row selective-color group |

Implication (Inferred): ETERNA should port with the least loss. REALA ACE loses the most. All four remain approximations, and none has been compared with photographs from either camera.

## What X100T changes

- **Verified:** X100T accepts the same film word layout and writes the same groups as the recipes use.
- **Verified:** stock film words reach a saved JPEG in the emulator, so added recipes can be tested end to end once loaded.
- **Unknown:** appearance on a real X100T.

## Recovered results

Jake's extractor ran locally: 23 film entries and 34 tone curves, in `x100vi/film-engine.json`.
`src/x100t_dev/x100vi_films.py` converts the four films with Jake's `fit()`.

| Film | Curves | Mean curve error (u14) | Worst channel error | Status |
|---|---|---:|---:|---|
| ETERNA | 7/7/7 | 0.5 | 0.5 | Approximate, unverified on X100T |
| Bleach Bypass | 25/25/25 | 15.8 | 15.8 | Approximate, unverified on X100T |
| Nostalgic Neg. | 27/28/29 | 7.7 | 346.4 | Approximate; three curves merged |
| REALA ACE | 1/1/1 | 0.3 | 0.3 | Approximate, unverified on X100T |

All four fit the engine's ranges and write only the words stock X100T writes (Verified).

## Sensor matrix issue

X100VI's PROVIA matrix (`1058, -72, 38`) differs greatly from X100T's (`1332, -399, 91`). Each includes its own sensor
correction (Inferred). The direct X70-style port therefore carries X100VI's sensor correction onto X100T's sensor.

`relative_matrix()` tests an alternative: film × inverse(X100VI PROVIA) × X100T PROVIA. PROVIA maps exactly to X100T's PROVIA (Verified).

| Film | Direct chroma | Relative chroma |
|---|---:|---:|
| ETERNA | 55.58 | 64.83 |
| Bleach Bypass | 30.08 | 36.17 |
| Nostalgic Neg. | 91.58 | 103.42 |
| REALA ACE | 77.42 | 85.50 |

Reference: stock PROVIA 97.83, Velvia 155.17, on the same synthetic scene. **Which method looks right is Unknown.**
It needs a matched X100VI reference. Chroma is a simple scene metric, not a quality score.

Host render: `reports/x100vi-sheet/contact-sheet.png`. Its colors come from an X70-fitted model and PROVIA's gain table.

## Next step

Decide direct or relative with reference images, then load them through the mod path.

# X100T ACROS research

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-05. Emulator only. **These are tone prototypes, not an ACROS port.** No ACROS reference image has been compared. Source: `src/x100t_dev/acros_recipes.py`.

## Stock monochrome on X100T (Verified from firmware tables)

| Film | Value | Matrix row 1 | Chroma | Curve |
|---|---|---|---|---|
| Monochrome | 7 | 1332, −399, 91 | 0 | 1 |
| Mono + Ye | 9 | 1096, 32, −171 | 0 | 1 |
| Mono + R | 8 | 1605, 130, −408 | 0 | 1 |
| Mono + G | 10 | 925, 335, −87 | 0 | 1 |

Stock Monochrome uses PROVIA's matrix and curve. Filters are matrices.

## X100VI ACROS (Verified from recovered tables)

Enums 14–17, processing indexes 16–19, tone curve 8, separate filter matrices. Its description reads "Based on ACROS, a monochrome film renowned for its super fine grain". Grain and any ACROS-specific texture stage are not in these recipes.

## Design

- **No conflict with the filter field.** Stock's monochrome path reads the filter at `+0x114` when `+0x108` is 2. ACROS stays on the adapter's color path with `+0x108` at 0 and zero chroma, so `+0x114` only ever holds the adapter's value. Stock monochrome rendering is untouched.
- **IDs:** 20–23. FilmMode `0xf106`–`0xf109`. Nothing renumbered.
- **Matrices:** X100T's own stock mono and filter matrices, because X100VI's include that camera's sensor correction.
- **Tone:** `curve8(curve1_VI⁻¹(curve1_X100T(x)))`, fit error 15.4 of 16,383.

My first attempt used curve 8 directly. It lifted blacks (patch 20 instead of 10), because X100VI's curves carry a toe for that camera's input range. X100VI's PROVIA curve shows the same toe. The mapping keeps ACROS's relationship to PROVIA, the same idea as Jake's Classic Negative toe remap.

| Input | Stock | ACROS mapped | Curve 8 direct |
|---|---|---|---|
| 0.03 | 1428 | 1315 | 1884 |
| 0.18 | 7929 | 7828 | 7754 |
| 0.50 | 13243 | 13240 | 13151 |
| 0.75 | 15109 | 15333 | 15292 |
| 0.90 | 15927 | 16086 | 16074 |

Shadows are deeper and highlights brighter than stock.

## Results (Verified under emulation, one synthetic scene)

Real captures through stock processing, native picker, `reports/film-final/mono-jp`. All frames have R = G = B on every patch. Mean of first four patches, 8-bit:

| Variant | ACROS | Stock counterpart |
|---|---|---|
| Plain | 19.0, 15.0, 9.0, 34.3 | 20.8, 17.0, 11.0, 39.0 |
| + Ye | 19.9, 17.0, 6.0, 41.3 | 22.9, 18.8, 7.0, 45.4 |
| + R | 31.7, 14.0, 4.0, 48.8 | 34.0, 15.0, 4.4, 52.2 |
| + G | 11.6, 21.0, 8.4, 37.2 | 13.4, 24.0, 10.4, 41.5 |

ACROS is darker than stock on all these patches, and filters separate colors as their stock counterparts do. The scene is dim, so highlight behavior was not exercised here.

Stock playback opened all eight frames. Stock frames carry no FilmMode tag, as before.

**Bracket (Verified under emulation):** with slots PROVIA, ACROS, ASTIA saved through a clean shutdown, one S2 saved three frames with FilmMode `0x0`, `0xf106`, `0x120`. The ACROS frame decodes pixel-identical to a single ACROS shot, and a following single shot stayed plain.

**Persistence (Verified under emulation):** ACROS (value 20) survives a shutdown and cold boot, and the next photo has the same neutral patch values.

**Cold boot, exact (Verified under emulation):** all 30 live film words match the recipe, and the photo is pixel-identical to the pre-restart ACROS frame.

## Compared with a private upstream change

a private upstream change, head `<private rev>`, by Taylor Chapman (heytchap). Unmerged. Experimental X70 card films in slots 208–211, not camera-qualified. Studied, not imported. `reports/acros_compare.py`, `reports/acros/upstream-acros.json`. Host film-stage model, X100T stock gain table, one set of test inputs.

| Item | a private upstream change | Ours |
|---|---|---|
| Delivery | Card film on `mono` bases | Built-in values 20–23 on the color path |
| Tone | Curve 8 fit directly | Curve 8 mapped through both PROVIA curves |
| Matrices | X100VI filter matrices; plain is identity | X100T stock matrices |
| Caption | Discloses no grain, path or extended color | Same idea, shorter |
| Validation | ColorChecker fit errors, curve error, native walkthrough, JPEG mono check | Native capture, film words, pixels, playback |

| Plain ACROS on X100T | Stock | Ours | a private upstream change |
|---|---|---|---|
| Quarter tone | 31 | 28 | 35 |
| Mid | 121 | 120 | 118 |
| Three-quarter | 186 | 185 | 183 |
| White | 229 | 232 | 231 |
| Sky, foliage, skin, red | 142, 113, 191, 103 | 141, 112, 190, 101 | 144, 138, 187, 102 |

| + R on X100T | Stock | Ours | a private upstream change |
|---|---|---|---|
| Sky, foliage, skin, red | 66, 139, 205, 178 | 64, 137, 205, 178 | 51, 125, 207, 184 |

Readings:

- a private upstream change's direct curve lifts X100T's shadows, as my first attempt did in emulation. On X70 it is untested here, and its toe may behave differently there.
- Its identity matrix drops sensor correction, which lifts foliage from 112 to 138 here.
- Its +R darkens sky more strongly than stock, which may be closer to X100VI behavior. **Unknown** without references. Trying its filter strength is a fair next experiment.
- Our result stays closest to stock monochrome. That is a difference, not a measure of accuracy.
- a private upstream change's test method is stronger on ColorChecker fit error, and worth adding here.

No code or `.JSN` was copied. The numbers are the same X100VI tables we recovered ourselves.

## Not shown

Skin tone and sky behavior on real subjects, highlight roll-off in a bright scene, match to any ACROS photograph, and grain. X100VI's own filter matrices were not tried.

## Lightroom reference

**Not investigated.** It needs a real X100T RAF, Lightroom and Adobe's profiles, none of which are here.

## RAW conversion

**Not reached.** The emulator has no working RAF input path yet, and no separate picker node appears in the seven film pickers. Next step: trace stock's RAW CONVERSION dispatcher.

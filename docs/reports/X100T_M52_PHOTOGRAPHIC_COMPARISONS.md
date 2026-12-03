# X100T M52: photographic comparisons

*X100T research and development by Bryce Joles. Stock films are Fujifilm's; added-film recipes come from Jake Teton-Landis's FujiMod generator; grain, halation and Color Chrome are Taylor Chapman's engines (unchanged).*

2026-12-01. Evidence level: full emulated boots of firmware 1.11 under the approved emulator. No camera. X-E2 sensor data.

Machine-readable: `reports/m52-prov/m52.json` (`reports/m52_tools/check.py`, 58/58 checks).

## Method

**Scene:** the M45 camera-side scene (`test_chart.film_scene`, scale 0.67). It enters the emulated sensor **before** film processing.
- Contents: 12 gray steps, a gray ramp, 18 patches (saturated, half-saturated, three skin tones, sky, foliage, three neutrals), luma gratings, deep shadow (dark ground), mid ground, and bright discs.
- Input identity: the scene is generated deterministically by `film_scene(scale=0.67)`, and every run report records its arguments.

**The bounded chart** (`--chart`) is written after film processing. It stays the reference for effects, clipping, clarity, grain and halation, but it cannot show films (M50).

**Settings held constant:** ISO 200, AUTO white balance and every tone setting at stock defaults, image size L 3:2 (unless stated), JPEG FINE, sRGB, effects off.

**Measurement** (`reports/m52_tools/measure.py`):
- decoded JPEG resampled to scene geometry;
- nominal sRGB → CIELAB (D65);
- per-region means;
- 1:1 and 16:9 frames are measured as centered crops.

## Stock reference set (M52 adapter; identical to M51)

| Film | Value | Step 1 L* | Step 6 L* | Step 11 L* | Dark ground L* | Black clip | Gray chroma max | Saturation | Separation | Shadow | Midtone | Highlight |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| PROVIA | 0 | 1.08 | 53.10 | 94.10 | 0.50 | 0.61 | 2.01 | 92.3 | 96.4 | 4.65 | 30.93 | 14.28 |
| Velvia | 3 | 0.26 | 53.42 | 96.15 | 0.27 | 1.00 | 2.96 | 91.7 | 101.9 | 3.40 | 31.35 | 18.06 |
| ASTIA | 1 | 1.09 | 54.04 | 93.42 | 0.55 | 0.99 | 2.26 | 90.9 | 96.9 | 4.88 | 32.07 | 14.51 |
| Classic Chrome | 13 | 1.10 | 53.74 | 94.69 | 0.55 | 1.00 | 1.89 | 86.3 | 86.5 | 4.35 | 35.06 | 13.38 |
| PRO Neg. Hi | 12 | 0.82 | 52.87 | 95.70 | 0.30 | 1.00 | 2.11 | 88.8 | 93.0 | 3.82 | 32.42 | 15.93 |
| PRO Neg. Std | 11 | 2.87 | 53.17 | 94.21 | 2.18 | 0.00 | 1.61 | 88.3 | 89.2 | 7.42 | 30.44 | 14.23 |
| Monochrome | 7 | 1.10 | 53.22 | 94.16 | 0.55 | 1.00 | 0.01 | 0.0 | 22.5 | 4.84 | 31.04 | 14.23 |
| Mono + Ye | 9 | 1.10 | 53.39 | 94.34 | 0.55 | 1.00 | 0.01 | 0.0 | 24.0 | 5.02 | 31.04 | 14.22 |
| Mono + R | 8 | 1.10 | 54.01 | 94.20 | 0.55 | 1.00 | 0.01 | 0.0 | 28.1 | 5.30 | 31.12 | 13.82 |
| Mono + G | 10 | 1.06 | 53.24 | 94.17 | 0.55 | 1.00 | 0.01 | 0.0 | 25.0 | 5.05 | 31.15 | 14.24 |
| Sepia | 5 | 1.10 | 53.22 | 94.16 | 0.55 | 1.00 | 0.01 | 0.0 | 22.5 | 4.84 | 31.04 | 14.23 |

**Columns:**
- Steps are the gray steps of scene value 23 (1), 138 (6) and 253 (11).
- *Shadow* is L*(step 2) − L*(step 1); *Midtone* is L*(step 7) − L*(step 4); *Highlight* is L*(step 11) − L*(step 9).
- *Saturation* is the mean C* of the 7 saturated patches; *Separation* is the mean pairwise ΔE76 of the 18 patches.
- *Black clip* is the fraction of dark-ground pixels at or below 2. White clip is 0 for every film (the discs at scale 0.67).

**Sepia** equals Monochrome pixel for pixel: the tint is not emulated (known gap).

## Added films (M52)

| Film | Value | Step 1 L* | Step 6 L* | Step 11 L* | Dark ground L* | Black clip | Gray chroma max | Saturation | Separation | Shadow | Midtone | Highlight |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ETERNA | 14 | 2.25 | 53.15 | 93.88 | 1.91 | 0.00 | 1.62 | 85.4 | 83.9 | 7.46 | 29.17 | 14.99 |
| Classic Negative | 15 | 0.95 | 55.05 | 97.00 | 0.55 | 1.00 | 1.87 | 75.4 | 78.2 | 5.17 | 40.79 | 10.14 |
| Bleach Bypass | 16 | 1.22 | 54.55 | 96.63 | 0.76 | 0.22 | 1.04 | 63.0 | 64.6 | 5.96 | 39.46 | 10.29 |
| Nostalgic Neg. | 17 | 0.20 | 52.71 | 94.45 | 0.27 | 1.00 | 4.32 | 90.8 | 93.0 | 3.82 | 29.02 | 15.07 |
| REALA ACE | 18 | 1.10 | 53.16 | 94.14 | 0.55 | 1.00 | 2.22 | 91.5 | 95.3 | 4.81 | 30.85 | 14.27 |
| ACROS | 20 | 0.82 | 52.58 | 95.38 | 0.55 | 1.00 | 0.01 | 0.0 | 22.7 | 4.39 | 31.57 | 15.77 |
| ACROS + Ye | 21 | 0.82 | 52.77 | 95.52 | 0.55 | 1.00 | 0.01 | 0.0 | 24.3 | 4.62 | 31.41 | 15.78 |
| ACROS + R | 22 | 0.82 | 53.39 | 95.01 | 0.55 | 1.00 | 0.01 | 0.0 | 28.5 | 4.68 | 31.44 | 14.76 |
| ACROS + G | 23 | 0.82 | 52.61 | 95.22 | 0.55 | 1.00 | 0.01 | 0.0 | 25.2 | 4.46 | 31.46 | 15.52 |

**Before and after:** `X100T_M52_FILM_SIMULATION_ACCURACY.md`. The four changed films differ from M51 by mean patch ΔE76 of 8.39 (ETERNA), 6.93 (Bleach Bypass), 7.78 (Nostalgic Neg.) and 7.87 (REALA ACE). Every other film is pixel-identical to M51.

**Transfer method:** the film-stage model on five held-out shared films, and the emulator with X100VI Velvia and Classic Chrome as card films (`X100T_M52_CALIBRATION.md`). Relative transfer: emulator ΔE76 3.37 and 3.10; direct port: 7.79 and 8.98.

## Sheets and screenshots

- `reports/m52-prov/sheet-films.png`: every native film, same scene and settings, labeled stock, approximation or prototype.
- `reports/m52-prov/sheet-changed.png`: stock PROVIA, then each changed film M51 against M52.
- `reports/custom-run/m52-u-picker/`:
  - drive-57: SHOOTING MENU 1 with ETERNA's icon as the current value;
  - drive-59 to drive-69: the native picker on ETERNA/CINEMA, Classic Negative, Bleach Bypass, NOSTALGIC Neg., REALA ACE and ACROS, each with its name, caption and icon;
  - drive-71: after BACK, unchanged.
- Recipe library list: `reports/custom-run/m52-c-recipe-every/drive-*`.

## Compatibility

| Check | Result |
|---|---|
| Card film 203 (base `eterna`), 204 (base `classic-neg`) | pixel-identical to ETERNA and Classic Negative |
| Card films 209 (malformed matrix, base eterna) and 210 (unknown base `superia`) | refused: absent from the shooting menu, Fn, custom and Q pickers |
| ETERNA + every effect: recipe applied (H_ALL) and chosen by hand | pixel-identical |
| Favorite C1 assigned from that recipe, then recalled after PROVIA and effects off | pixel-identical |
| ETERNA every effect against effects off | differs (effects active: grain, halation ULTRA NEUTRAL LARGE, Color Chrome and FX Blue STRONG, clarity −2) |
| ACROS + every effect (halation NEUTRAL) | gray chroma 0.01, saturation 0.01: stays monochrome |
| RAW+JPEG L 3:2, S 1:1 | JPEG pixel-identical to JPEG-only; RAF CFA (32,909,312 bytes) identical between the two (sensor data independent of film and size); embedded 1920×1280 preview within 3.9 mean of the developed L 3:2 frame |
| The nine image sizes, ETERNA | each at its stock dimensions; every visible patch within ΔE76 0.07 of L 3:2 |
| Cold restart (media saved with no shot, halted, as M43–M48) | ETERNA kept (film 14 after boot), shot pixel-identical to ETERNA; stock Velvia control kept likewise |
| Shot-then-save path (a shot, media saved at the end without halt) | ETERNA came back as ASTIA (film 1, pixel-identical); the stock Velvia control did too, so this is the harness save path, not the film change. Not investigated further in M52 |
| Hidden films, C1–C7 recall, bracketing | unchanged code paths (M33, M47 and M12 regressions in the full suite) |

## Memory and performance

| Item | M51 | M52 |
|---|---:|---:|
| Film adapter | 5,420 bytes | 5,420 (four 116-byte rows changed in place) |
| Mod image | 299,428 | 299,428 (the card-film source table's eterna, bleach-bypass, nostalgic-neg and reala-ace rows changed in place) |
| Mod headroom | 28,252 | 28,252 |
| Scratch lease | 503,168 | 503,168 |
| Still pass cost, changed films | — | within 0.5 % of M51 (film stages are hardware, unchanged in count) |
| Spill experiment | off by default | off by default |

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

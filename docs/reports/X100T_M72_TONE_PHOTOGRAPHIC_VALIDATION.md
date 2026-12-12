# X100T M72 — half-step tone: photographic validation in the emulator

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-08. Priority C/D. **Emulator photographs only. No camera execution.** The photographs come from the stock
X100T 1.11 firmware's own still pipeline: the M60 experimental emulator (build 4), with the M70 sensor scenes, installs
the mod through the M67 plan replay (stage G). Stage A is the same emulator with no mod. The emulator's sensor and
spatial filter are experimental models (M70). The photographs show what the firmware programs and how the modeled
pipeline renders it. They do not show what a camera would record.

## Runs

* Tool: `reports/m72_tools/runs.py` (groups hl, sh, both, stock, scenes, raw, state, hl250, conv250, stock250,
  conv250t, q, multi, films, planc, pland, bothd, halvesd). Measurements: `reports/m72_tools/measure.py`,
  `betweenness.py` and `makernote.py`.
* Run directories: `m59-experimental/m60/qual72/`. Measurements are in `reports/m72-prov/measure/`:
  * `runs.json`: batch 1, 63 runs;
  * `runs-b.json`: batch 3, 36 runs;
  * `runs-f.json`: batch 5, films, 9 runs;
  * `runs-c.json`: batch 6, 10 runs;
  * `runs-d.json`, `runs-d2.json`, `runs-d3.json`: batches 7–9, 23 runs;
  * `betweenness.txt` (plan-b), `betweenness-d.txt` (plan-d), `velvia-betweenness.txt`, `scenes.txt`,
    `makernotes.txt`, `films.txt`, `planc.txt`, `pland.txt`, `combined-d.txt`, `halves-d.txt`.
* Plans (X100T_M72_HALF_STEP_TONE.md). All have the same 130 rows, 12 hooks and 114 install writes.

| Plan | Image bytes | Change | Batches |
|---|---|---|---|
| plan-a | 307,932 | first build | 1 |
| plan-b | 307,964 | RAW CONVERSION suspension | 3–5 |
| plan-c | 307,996 | keys 100–199 mixed | 6 |
| **plan-d (final)** | 308,156 | keys 200–224 mixed | 7–9 |

* Each JPEG records, in EXIF: shutter, aperture and ISO. In the FUJIFILM maker note: white balance, film, DR, NR,
  HIGHLIGHT and SHADOW. Every run: f/8, ISO 200, AUTO white balance (0), DR100 (dynamic range 1), NR 0, sharpness 3.
  * Film: PROVIA (film 0) unless the run selects Velvia (3), CLASSIC CHROME (13) or ACROS (20); the film field
    0xca278c is peeked.
  * Shutter: 1/500, 1/250, 1/125 or 1/60 s, per group.
* Each run also records:
  * the requested values (from the run name);
  * stock's committed fields 0xca2d34 / 0xca2d38 and the mod's half values `x100t_fx_values[20..21]`;
  * the mod's tone report `x100t_fx_tone[8]` (from plan-c on, at the plan's own symbol address);
  * the still engine's gain table FFF44108–130 as programmed at the shot (bus watch, 0 transactions omitted);
  * every stock grid key the gain table equals;
  * whether it equals the independent definition (`reports/m72_tools/half_step.py`), and in which key block;
  * JPEG and RAF hashes and the RAF CFA hash.

## Programmed coefficients

* **Every validly navigated run's gain table equals the definition for its requested levels and its film's key
  block.** The one exception is plan-b's Velvia +1.5, a failure (below) that plan-c fixed.
  * 64 stage-G runs on plan-a/b: 43 in batch 1 and 21 in batch 3, all block 0 (PROVIA).
  * Batch 5 (plan-b): 6 runs on CLASSIC CHROME and ACROS (block 0), plus Velvia +1 and +2 (block 100, stock keys 161 and
    181).
  * 33 runs on plan-c/d (batches 6–9): PROVIA, CLASSIC CHROME and ACROS in block 0; Velvia +1, +1.5 and +2 in block 100.
  * 16 stage-A runs: batch 1's `m72-a-hl0` and the 15 batch-3 reruns. Each equals stock's own entry for its level.
* Integer levels equal exactly one stock grid key. Half levels equal no stock key, which shows they are interpolated
  values rather than a substituted neighbor.
* Combined settings, such as HL +1.5 with SH −1.5, equal the bilinear definition (HL mix first, then SH mix).
* **The other 19 runs of batch 1 failed navigation** (nav1; *Failed attempts* below): 10 stage-G combined or state runs
  and 9 stage-A runs. Their committed fields differ from the requested levels, so they do not match. All 19 were rerun
  in batch 3, and every rerun matches.

## Final plan (plan-d) against the earlier photographs

The plan-b evidence below holds for plan-d where it is reproduced byte for byte. Where plan-d differs, its photograph
replaces plan-b's.

| Runs (plan-d `m72-p4-*` vs plan-b) | Max abs difference |
|---|---|
| HL +1 (integer); HL −0.5, +0.5, +1.5; SH −1.5, −0.5, +0.5, +1.5; CLASSIC CHROME and ACROS +1.5; Velvia +1, +2; the RAW CONVERSION run (both files) | **0** |
| HL −1.5 | 11 |
| HL +1.5 / SH −1.5; HL +1 / SH −1.5; HL −0.5 / SH +1.5 | 12, 13, 11 (≈3.3 % of pixels, mean ≈2) |
| HL +1.5 / SH −1; HL −1.5 / SH −0.5; HL +0.5 / SH +0.5; the integer combinations | 0 |
| Velvia +1.5 | 14: plan-b did not apply the half step; plan-d does |

* The changed photographs differ only through the keys 200–224 lookups that plan-d mixes. Their wedge means and gain
  tables are unchanged, so the betweenness tables below are unchanged on plan-d (`betweenness-d.txt`: 0 of 168
  outside).
* Which stage consumes keys 200–224 is **not identified**. Its effect is small and spread across the frame.

## Integer levels are exact

Stock (stage A, no mod) and mod (stage G) photographs at the same integer level decode to identical pixels: maximum
absolute difference 0.

| Pair | Shutter | Max abs difference |
|---|---|---|
| `m72-ah-hl-2` / `m72-h-hl-2` | 1/250 | 0 |
| `m72-ah-hl0` / `m72-h-hl0` | 1/250 | 0 |
| `m72-ah-hl+1` / `m72-h-hl+1` | 1/250 | 0 |
| `m72-ah-hl+2` / `m72-h-hl+2` | 1/250 | 0 |
| `m72-a-sh-2` / `m72-sh-2` | 1/125 | 0 |
| `m72-a-sh+1` / `m72-sh+1` | 1/125 | 0 |
| `m72-a-hl0` / `m72-hl0` | 1/500 | 0 |

The files differ only in metadata.

## Half steps lie between their neighbors (scene `m70-tone`, 21-step wedge)

Each value is a step's mean of the three channel means. Columns run −2, −1.5, −1, −0.5, 0, +0.5, +1, +1.5, +2.

**HIGHLIGHT, 1/250 s (`m72-h-*`).** Steps 9–20 change; steps 0–8 are identical at every level.

| Step (input) | −2 | −1.5 | −1 | −0.5 | 0 | +0.5 | +1 | +1.5 | +2 |
|---|---|---|---|---|---|---|---|---|---|
| 10 (127.5) | 152.55 | 153.98 | 155.00 | 156.90 | 158.32 | 160.46 | 162.53 | 164.99 | 167.67 |
| 12 (153.0) | 170.99 | 174.58 | 178.16 | 182.23 | 186.25 | 190.92 | 195.02 | 199.94 | 204.48 |
| 14 (178.5) | 188.64 | 193.42 | 197.69 | 202.50 | 206.95 | 211.46 | 215.67 | 219.89 | 223.75 |
| 16 (204.0) | 206.61 | 211.23 | 215.43 | 219.57 | 223.35 | 226.83 | 230.12 | 233.04 | 235.62 |
| 18 (229.5) | 222.80 | 226.27 | 229.72 | 232.54 | 235.34 | 237.75 | 240.08 | 242.01 | 243.85 |
| 20 (255.0) | 234.25 | 236.82 | 239.37 | 241.18 | 243.03 | 244.66 | 246.18 | 247.39 | 248.53 |

**SHADOW, 1/125 s (`m72-sh*`).** Steps 1–5 change.

| Step (input) | −2 | −1.5 | −1 | −0.5 | 0 | +0.5 | +1 | +1.5 | +2 |
|---|---|---|---|---|---|---|---|---|---|
| 1 (12.75) | 10.99 | 8.95 | 6.92 | 5.30 | 4.00 | 3.10 | 2.99 | 2.00 | 1.00 |
| 2 (25.5) | 39.36 | 34.35 | 29.18 | 24.69 | 20.38 | 17.20 | 13.97 | 11.28 | 9.00 |
| 3 (38.25) | 69.29 | 64.42 | 58.97 | 53.46 | 47.83 | 42.49 | 36.94 | 31.88 | 26.90 |
| 4 (51.0) | 93.06 | 90.54 | 87.95 | 84.85 | 81.66 | 77.75 | 73.72 | 68.95 | 64.14 |

* Each series has 84 half-value checks (21 steps × 4 half levels).
* HIGHLIGHT: 48 checks have differing neighbors. SHADOW: 20 do.
* **0 of the 168 checks lie outside their neighbors** (`betweenness.txt`). Both series are monotone across all 9 levels.
* At 1/500 s every wedge step is at or below 129, the same as M70, so HIGHLIGHT changes no step there. The 1/500 s HL
  series (batch 1) is therefore valid for the gain tables only. Its photographs are identical across levels within the
  wedge and are not used as pixel evidence.

## Combined settings (1/250 s, `m72-b-*`)

The wedge at every second step, steps 0, 2, …, 20:

| Run | Values |
|---|---|
| HL 0, SH 0 | 0.0, 5.0, 33.9, 80.3, 122.2, 158.3, 186.2, 207.0, 223.4, 235.3, 243.0 |
| HL +1, SH −1 | 0.0, 8.0, 44.5, 86.8, 122.2, 162.5, 195.0, 215.7, 230.1, 240.1, 246.2 |
| HL +1.5, SH −1 | 0.0, 8.0, 44.5, 86.8, 122.2, **165.0, 199.9, 219.9, 233.0, 242.0, 247.4** |
| HL +1, SH −1.5 | 0.0, **10.6, 50.3, 89.5**, 122.2, 162.5, 195.0, 215.7, 230.1, 240.1, 246.2 |
| HL +1.5, SH −1.5 | 0.0, 10.6, 50.3, 89.5, 122.2, 165.0, 199.9, 219.9, 233.0, 242.0, 247.4 |
| HL +2, SH −2 | 0.0, 13.0, 55.8, 92.1, 122.2, 167.7, 204.5, 223.8, 235.6, 243.8, 248.5 |

* The HL half step moves only the upper steps, and the SH half step only the lower steps.
* HL +1.5 with SH −1.5 is exactly the union of the two single half steps, which is what the bilinear definition
  predicts for this grid.
* Mid-gray (step 8, 122.2) is unchanged throughout.

## Films (1/250 s, HL +1 / +1.5 / +2)

| Film | Key block | +1.5 gain table | Mixed / refused lookups at the +1.5 shot (plan-d) |
|---|---|---|---|
| CLASSIC CHROME | 0 (keys 61 / 81) | equals the definition | 13 / 0 |
| ACROS | 0 (keys 61 / 81) | equals the definition | 13 / 0 |
| Velvia | **100** (keys 161 / 181) | equals the block-100 definition (plan-c/d); **equaled key 161 on plan-b** | 13 / 0 |

* Velvia's wedge on plan-d: +1.5 lies between +1 and +2 at all 12 steps that move, for example step 12: 190.43,
  195.93, 201.34 (`velvia-betweenness.txt`).
* DR200/DR400 and high ISO are not exercised. Grid variants other than 1 are not seen at a shot; the mix keeps
  whatever variant stock looked up.

## Other scenes (1/250 s)

The values are channel-mean averages; Lab values are from `m70_tools.measure`.

| Scene, patch | HL 0 | +0.5 | +1 | +1.5 |
|---|---|---|---|---|
| nature, white bar | 247.76 | 248.65 | 249.47 | 250.33 |
| nature, skin disc | 180.42 | 184.37 | 188.27 | 192.14 |
| nature, gray card | 134.10 | 134.18 | 134.28 | 134.42 |
| skin, light (L*) | 73.95 | 75.16 | 76.31 | 77.70 |
| skin, medium (L*) | 62.59 | 62.66 | 62.74 | 62.84 |
| skin, dark / neutral | unchanged | unchanged | unchanged | unchanged |
| detail, 2-px grating Michelson | 0.9830 | 0.9832 | 0.9833 | 0.9836 |
| detail, amplitude-16 luma std | 20.717 | 21.373 | 22.031 | 22.921 |

| Scene, patch | SH −1 | −0.5 | 0 |
|---|---|---|---|
| nature, foliage | 88.00 | 87.14 | 86.27 |
| skin, dark (L*) | 40.02 | 38.23 | 36.34 |
| skin, neutral (L*) | 49.17 | 49.07 | 48.96 |

* Every half value lies between its neighbors.
* Skin hue moves little: light skin's a*/b* go from 13.79/34.81 to 12.59/34.31 between HL 0 and +1.5.
* Edge and grating contrast follow the tone curve. No artifact appears.
* 1/60 s (`m72-s-hl+1-60`, `m72-s-hl+1.5-60`): the half step again moves only the upper steps (e.g. 176.8 → 180.9), and
  its gain table matches the definition.

## RAW and RAW+JPEG

* FINE+RAW at HL +1, +1.5 and +2 (1/500 s): the RAF CFA samples are identical, sha256 192df363…, 16,454,656 samples.
* FINE+RAW in the conversion runs at 0, +1 and +1.5 (1/250 s): the CFA is identical, 1cc5c088….
* The half step never changes RAW samples. The JPEG of each RAW+JPEG pair follows the half step.

## RAW CONVERSION (suspension from plan-b on)

* The RAF records stock's anchor, and the half step has no RAF field. Plan-a let the live half value reach the
  development lookup (batch 1, `m72-c-*`, `x100t_fx_tone` counters).
* Plan-b suspends the half step from `x100t_fx_conversion_developing` until the next capture starts
  (`x100t_fx_start`), so a RAF is developed at its recorded integer.
* `reports/m72-prov/conversion/conv250.json`:

| Pair | Max abs difference |
|---|---|
| converted +1 RAF vs converted +1.5 RAF | **0** |
| in-camera +1 JPEG vs in-camera +1.5 JPEG | 20 (mean 1.334) |
| converted 0 RAF vs converted +1 RAF | 18 |

* Conversion therefore keeps stock's integer behavior and never applies a half value that the file does not record.
* Plan-d repeats it (`m72-p4-ct-hl+1.5`): its converted JPEG equals the plan-b converted +1 RAF's (max difference 0). Its
  report after conversion reads 38 lookups, 13 mixed, 0 refused and 1 suspended, so the development lookup was not
  mixed.
* M72 does not add half steps to RAW CONVERSION's own HIGHLIGHT / SHADOW rows. No contract establishes where a
  converted half value would be recorded. Classification: **not implemented, by design**
  (X100T_M72_TONE_MENU_INTEGRATION.md).

## Metadata

* The maker note records the stock field: HIGHLIGHT +1 → −16, −1 → 16; SHADOW likewise.
* A half step records its anchor, the stock value the menu path stores: +1.5 → +1, +0.5 → 0, −0.5 → −1, −1.5 → −2.
* No field is invented for the half value, so a half-step JPEG's maker note is lower than its rendering by 0.5 in the
  anchor's direction. That is a known limitation of using only stock fields.

## Failed attempts (kept)

* **nav1** (batch 1): the 22 stage-A, combined and state runs are kept in `qual72/failed-nav1/` and in `runs.json`.
  19 of them missed their requested levels. Three (`m72-a-hl0`, `m72-b-hl0-sh0`, `m72-s-hl+1.5-reopen`) needed no
  second change and reached them anyway.
  * Stage-A runs pressed twice per level, as the M72 list needs, but stock's 5-entry list needs one press, so they
    landed on wrong levels (`m72-a-hl-2` committed −1).
  * The combined and state runs' second change went to SHOOTING MENU 3 (DISP. CUSTOM SETTING), because the menu reopens
    on the last row.
  * Fixed by `stock_tab2()` and `again()`, and rerun as batch 3.
* **plan-b tone-report peeks** (batches 3 and 4 before the fix): `runs.py` peeked plan-a's `x100t_fx_tone` address
  0x5dea98. In plan-b, which is 32 bytes longer, it is 0x5deab8, so those peeks read zeros from the block before it.
  * The gain tables, values peeks and pixels are unaffected.
  * `runs.py` now resolves both addresses from the plan's symbols, and `m72-ct-hl+1.5` reruns a conversion with the
    corrected peek.
* **Velvia at +1.5 on plan-b: silent substitution.** plan-b mixed only keys 0–99. Velvia shoots from keys 100–199, so
  `m72-f-velvia-hl+1.5` was captured at +1 (gain table = key 161; 0 mixed, 15 refused lookups) while the menu showed
  +1.5. That is the failure the brief forbids. It is kept (`runs-f.json`) and fixed by plan-c (`m72-p3-f-velvia-hl+1.5`).
* **plan-c still left keys 200–224 at the anchor.** Every half-step shot refused 7 lookups (report word 7: 215, 205,
  202, 217), so a stage outside the gain table still used the anchor. Kept (`runs-c.json`), fixed by plan-d.
* **1/500 s HIGHLIGHT pixels**: see above. The wedge stays below the HIGHLIGHT range.

## Limits

* Experimental emulator, experimental sensor model, spatial filter unmodeled (M70/M71).
* No camera photograph exists. Nothing here establishes how a half step looks on a camera.
* A half step is the linear mix of two firmware grid rows at t = 64/128, an independent definition (X100T_M72_HALF_STEP_TONE.md).
  Fujifilm has no X100T half step to compare it against.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

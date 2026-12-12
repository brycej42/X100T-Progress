# X100T M70 — shutter integration: a bounded direct observation from linear RAF samples

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track F. Experimental emulator. Data: `reports/m70-prov/measure/shutter.json` (`reports/m70_tools/shutter.py`),
runs `qual70s/m70-s-*`. No emulator change, no compensation in any mod, EXIF untouched.

## 1. Method

* **Scene and settings.** The uniform m70-flat field (sRGB 40, linear 0.021) at the capture sensor; FINE+RAW, PROVIA, f/8, ISO 200, manual shutter.
* **RAF samples.** The CFA data is read through the RAF offset table (bytes 100/104) as 16-bit samples, and the central 50 % is averaged. With black at 0 the mean is proportional to the integrated light. A central-10 % crop gives the same ratios within 2 %.
* **Why not `global_seconds`.** The sensor's `global_seconds` stays unreachable. It sits in the `xtrans16-controls` checkpoint inside another device, and `DEV:` cannot read it (as M69 found).

## 2. Measurements

| Shutter (EXIF) | RAF mean | Relative to 1/125 | JPEG mean |
|---|---|---|---|
| 1/30 (0.0333) | 292.7 | **0.773** | 39.9 |
| 1/60 (0.0167) | 815.3 | 2.152 | 100.5 |
| 1/125 (0.008) | 378.9 | 1.000 | 53.3 |
| 1/250 (0.004) | 238.4 | 0.629 | 30.9 |
| 1/500 (0.002) | 72.7 | 0.192 | 5.0 |
| 1/1000 (0.001) | 1349.6 | **3.562** | 135.4 |

EXIF records every speed correctly. RAF and JPEG agree in ordering at every speed.

## 3. Reading

* **Wrap at both ends.** 1/1000 integrates more light than 1/60, and **1/30 integrates less than 1/125**. Both are wraps of the modulo in `interval = (drive + closing_delay(f) − reset).rem_euclid(frame_seconds)` (`emulator-parts-sensor/src/leaf_shutter.rs`, via `xtrans16.rs:136`): 1/1000 because t < Δ, 1/30 because t exceeds the frame period. M69 measured only 1/125 and faster, so it missed the long-end wrap.
* **The frame period.** With 1/125 taken as t − Δ, the two wraps imply a frame period of about **26–27 ms**. This is an estimate.
* **No single offset Δ fits.** 1/60 and 1/500 imply Δ ≈ 0.5 ms; 1/250 implies a negative Δ. So stock's reset schedule is not "t minus one constant" across speeds, or the model's timing has another speed-dependent term.
* **M69's estimate is not supported.** M69's Δ ≈ 1.5–1.9 ms came from JPEG means through the tone curve. The linear data does not support it.
* **What is established:** the integration is not proportional to t at any adjacent pair except roughly 1/60 → 1/125 (2.15×).

## 4. Consequences

* The exposure range valid for scene tests is narrowed to **1/60–1/500**, monotone though not proportional. All M70 tone, NR and film runs used 1/125 or 1/500.
* The model defect (wrap instead of refusal, uncalibrated closing delay) is recorded as an emulator-fidelity defect. Nothing is compensated in the photographic mods, and no exposure metadata is altered.
* **Next.** Expose the sensor controls' `global_seconds`, `shutter_drive` and reset row read-only in the runner, to separate stock's schedule from the model's closing curve.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

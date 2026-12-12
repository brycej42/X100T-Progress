# X100T M69 — high-speed shutter model (1/250–1/2000), bounded analysis

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track D. Experimental emulator only, with the camera-side scene of X100T_M69_STILL_SCENE.md. Data
`reports/m69-prov/still-scene.json`. No emulator change was made.

## 1. Measurements (manual, f/8, ISO 200)

| Shutter | Chart mean | Chart clipped high | Gray128 mean |
|---|---|---|---|
| 1/125 | 108.2 | 0 | 210.1 |
| 1/250 | 67.0 | 0 | — |
| 1/500 | 34.8 | 0 | — |
| 1/1000 | **167.6** | 14.5 % | **255 (all clipped)** |
| 1/2000 | **166.5** | 13.5 % | **255 (all clipped)** |

EXIF records every speed correctly (0.008, 0.004, 0.002, 0.001, 0.0005 s). Up to 1/500 brightness falls with the
shutter; at 1/1000 it jumps above 1/125 and 1/1000 equals 1/2000. This reproduces M68's "above 1/500 renders wrongly"
on a structured scene.

## 2. Model

The X100T's light interval is computed by the leaf shutter part
(`crates/emulator-parts-sensor/src/leaf_shutter.rs`, called from `xtrans16.rs:136`):

    interval = (drive + closing_delay(f) - reset).rem_euclid(frame_seconds)

`drive` is when stock commands the blades, `reset` the global reset (from the shutter-line register), `closing_delay`
the body's calibration curve (2.82 ms at f/2.8 rising to 2.89 ms at f/4 and beyond). The model never receives the
photographic shutter speed; it only times reset against optical closure.

## 3. Bounded reading

* If stock schedules the reset at `drive + D_fw - t` for a shutter time `t` with its own closing estimate `D_fw`, the
  model integrates `t - Δ` where `Δ = D_fw - closing_delay(f)`.
* The darkening from 1/125 to 1/500 is steeper than one stop per step (in gamma-encoded means, about 1.5 and 2 stops),
  which fits `t - Δ` with Δ of roughly 1.5–1.9 ms. This estimate comes from JPEG means through stock's tone curve, not
  from linear RAW values.
* For `t` < Δ (1/1000 = 1 ms, 1/2000 = 0.5 ms) the difference is negative and `rem_euclid` wraps it to almost a whole
  frame: a very long exposure, the same for both speeds. That matches the measured jump and the equal brightness at
  1/1000 and 1/2000.

So the most likely cause is a closing-delay calibration about 1.5–1.9 ms shorter than the timing stock schedules
around, exposed by the modulo wrap. Not confirmed: M69 did not read the sensor's `global_seconds` (it sits inside the
ISP input device's controls, not reachable by `DEV:` with a single device name, see `m69-s-law-*`, kept), and has no
camera measurement of the blade delay.

## 4. Consequences and next step

* Exposure tests stay valid from 1/15 to 1/500. Shots at 1/1000 and faster are not representative.
* Do not alter EXIF or brightness to compensate. The fix belongs in the model: a negative interval should be refused
  (an error) rather than wrapped, and the closing-delay curve needs a measured basis. Next: expose `global_seconds`
  read-only, then compare `t - Δ` against linear RAF values at 1/125–1/500.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

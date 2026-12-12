# X100T M78 — photographic compatibility (§18-§19, §32-§34, §37-§38)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Emulator evidence and desk analysis. No camera execution.

## 1. Wireless with mod outputs (§18; a private upstream change)

* **Upstream finding (a private upstream change):** stock EXR II Wi-Fi transfer fails for JPEGs over 12.29 MB (`0xbb8000` = 12,288,000 B).
* **Our largest recorded JPEG** across `m60/qual70*`-`qual78` is 10,807,933 B (`m75-e-grain-3x2`, GRAIN, 3:2 L). Nothing recorded exceeds the limit.
* **VIGNETTE's ring dither** raises JPEG size about 2.7× on flat scenes (X100T_M78_VIGNETTE.md). Combined with grain on a detailed L scene at the highest quality, a JPEG could exceed the limit; this is untested.
* **Not exercised:** a transfer of a mod JPEG. No virtual phone session was established (X100T_M78_VIRTUAL_PHONE.md), so nothing was transferred.
* **Next:** a size guard (upstream's jpeg-max) is a candidate once a transfer can run.

## 2. Eye sensor (§19)

* **Unchanged from M77.** B-18 is resolved in the emulator on build 5 (`EYE:1`/`EYE:0`, X100T_M77_EYE_SENSOR.md).
* Candidates 6-8 are built from build 5 and carry the same input. No eye-sensor run was repeated in M78.

## 3. Oversaturation, builds 4 and 5 (§32)

* **Not a build difference.** M77 compared 13 stock pairs on builds 4 and 5. The pixels were identical; the only difference was one Exif second (X100T_M77_EXPERIMENTAL_EMULATOR.md).
* **Cause:** the sensor scene's colors are not colorimetric. Saturated patches oversaturate and shift hue in both builds (X100T_M70_SENSOR_SCENE_VALIDATION.md, B-06). M71 did not isolate the first oversaturating stage.
* **Effect on comparisons:** a film comparison in the emulator shows films differing, not their accuracy.
* **No M78 change.**

## 4. Fractional RAW CONVERSION (§33)

* **Unchanged:** conversion develops the RAF's integer tone value (X100T_M73_TONE_RAW_CONVERSION.md, X100T_M74_TONE_RAW_CONVERSION.md).
* A conversion-only half value remains feasible in outline and is not implemented.

## 5. Card films in FILM SIMULATION BKT (§34)

* **Unchanged:** the bracket picker offers the 20 stock and added films and no card film (X100T_M74_FILM_BRACKETING.md).
* Exposing a card film there needs its processing path established in the bracket's two-frames-before-encode order. Not done in M78.

## 6. Aspects and display (§37)

* **New (Track C):** stock refuses RAW CONVERSION, RESIZE and CROP on an L 65:24 FINE+RAW frame. Nothing is written. 3:2 works (X100T_M78_PLAYBACK_GEOMETRY.md).
* VIGNETTE on L 65:24 gives 0.872 EV on the 4896×1808 frame, centered on the cropped frame (X100T_M78_VIGNETTE.md).
* **Unchanged:** remaining-frames figure (B-16) and live-view boundary (B-15).

## 7. EXR II research coverage (§38)

M78 adds to the EXR II index (X100T_EXR2_RESEARCH_INDEX.md):

* VIGNETTE on EXR II (a private upstream change);
* SMOOTH SKIN at EXR II width (4896, `lib/smooth-skin`);
* the X100T NR menu addresses (a private upstream change);
* proposed X100T rows for the four added films (a private upstream change);
* the browser-camera overlay defects at fujimod `4ecd0dcc`/`22341bb0` (audio node; no power-on settings record).

Other bodies' firmware is still not materialized (B-08).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

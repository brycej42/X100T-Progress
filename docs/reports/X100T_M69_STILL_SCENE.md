# X100T M69 — still scene delivered at the sensor

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track D. Experimental emulator only. Tool `reports/m69_tools/still_scene.py`; measurements
`reports/m69-prov/still-scene.json`; runs `reports/m69-prov/experimental/qual69s/`.

## 1. Defect

Before M69 every X100T still showed a flat field whatever `--picture` said. On the EXR II body the capture sensor reads
its own external RGB input, `capture_sensor`, which the boot creates as a **1×1 rgb24 asset** from the catalog's
`initial_rgb` [128,128,128] (`crates/emulator-boot/src/exr2.rs:182-193`) at the body's declared white luminance. The
host picture (`picture` / `set_scene_picture`) feeds other models (frame statistics, the XP5 codec) but not this
sensor. So the camera exposed, read out and developed a uniform gray.

## 2. Fix (camera-side, opt-in)

`run.py --sensor-scene BMP` replaces that input after boot through the native API the emulator already exposes:
`Board.native.sensor_rgb('capture_sensor', width, height, rgb, white_luminance)` with the X100T radiometry's
`white_luminance` 10000.0 (`--sensor-node`, `--sensor-white` override them). The scene enters **before** exposure,
readout and development; stock's own exposure, its readout DMA, development, film simulation and JPEG encoder
process it. Nothing is inserted after readout and no EXIF value is touched. The report records the BMP's path,
SHA-256, size, node and luminance. A BMP reader in `run.py` accepts uncompressed 24/32-bit files.

## 3. Acceptance

Deterministic scenes: `film-scene.bmp` (the 720×480 `test_chart.film_scene`, SHA-256 `bbdca0f4…3afd0`) and a uniform
`gray128.bmp` written by the tool (SHA-256 `b383fa96…8a23a`). Manual 1/125 s, f/8, ISO 200, FINE.

| Run | Scene | JPEG mean | std | correlation with scene | patch luma (first 6 of 18) |
|---|---|---|---|---|---|
| `m69-s-ref` | none (1×1 stand-in) | 225.4 | 5.4 | — | flat |
| `m69-s-gray` | gray128 | 210.1 | 5.2 | — | flat |
| `m69-s-chart` | film scene | 108.2 | **71.9** | **0.759** | 80, 138, 40, 150, 105, 200 |
| `m69-s-chart-g` | film scene, M67 plan loaded | 108.2 | 71.9 | 0.759 | identical to stock |
| `m69-s-chart-p` | film scene, program AE | 137.7 | 80.1 | 0.781 | 88, 150, 51, 169, 105, 224 (camera chose 1/250 f/5.6) |

The chart's structure reaches the JPEG (luma correlation 0.76 against the scene resampled to the frame; the residual
is development, film tone and the lens model). The mod-loaded run equals stock in every measured value; its JPEG
differs in bytes only (EXIF/maker data). Program AE meters the scene: EXIF 1/250 f/5.6 instead of the flat field's
choice.

Gray128 against the stand-in: centers agree (RGB 215/219/218 against 217/220/219), corners do not (197 against 236).
The stand-in never passes the lens projection, so stock's shading correction brightens its corners; the projected
scene carries the lens falloff that the correction offsets. This is the likely reading, not a verified one.

## 4. Limits

* Opt-in for experimental runs only. Default runs (no option) are unchanged; the approved emulator is untouched.
* One static frame per run (no motion, no live-view sequence change after boot).
* `--picture` still drives live view statistics; for a consistent preview pass the same file to both.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

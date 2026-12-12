# X100T M75: geometry validation

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. Experimental build 4, emulator only. Fixed capture conditions: manual focus, scene `m75-geometry` (720×480), 1/500 s, f/8, ISO 200, stock WB and DR. **Status: every added choice is an exactly centered window of the stock 3:2 encode of the same size.**

## Method

`reports/m75_tools/evidence.py` locates each added-choice JPEG inside its size's stock 3:2 reference (`m75-r-a-L3x2`, `-M3x2`, `-S3x2`):
1. It searches exhaustively ±4 pixels around the centered position, on a subsampled grid.
2. It records the position, the mean and maximum pixel difference there, and whether the window is identical.

Output: `reports/m75-prov/evidence.json` (`crops`).

## Result

| Run | Choice | Size | Found at (top, left) | Centered position | Mean / max difference |
|---|---|---|---|---|---|
| m75-n2-L65x24 | L 65:24 | 4896×1808 | 728, 0 | 728, 0 | 0 / 0 (identical) |
| m75-n2-L4x3 | L 4:3 | 4352×3264 | 0, 272 | 0, 272 | 0.000 / 8 |
| m75-n2-L5x4 | L 5:4 | 4080×3264 | 0, 408 | 0, 408 | 0.319 / 9 |
| m75-n2-M65x24 | M 65:24 | 3456×1280 | 512, 0 | 512, 0 | 0 / 0 (identical) |
| m75-n2-M4x3 | M 4:3 | 3072×2304 | 0, 192 | 0, 192 | 0.000 / 5 |
| m75-p-M54 | M 5:4 | 2880×2304 | 0, 288 | 0, 288 | 0.001 / 16 |
| m75-n2-S65x24 | S 65:24 | 2496×920 | 372, 0 | 372, 0 | 0.480 / 10 |
| m75-p-S43 | S 4:3 | 2224×1664 | 0, 136 | 0, 136 | 0.387 / 9 |
| m75-n2-S5x4 | S 5:4 | 2080×1664 | 0, 208 | 0, 208 | 0.001 / 16 |

**Why some windows are not identical:** where a crop's left edge or top is not a multiple of the 16×8 MCU, the encoder blocks fall differently, so JPEG requantization gives small differences. Where the offset is MCU-aligned (L and M 65:24), the window is identical.

**Same check at other qualities and with effects** (on the scene `m70-tone`, plan-size5): the 65:24 frame equals the 1808-row center band of its 3:2 twin exactly at:
- NORMAL, ULTRAFINE and ULTRAFINE+RAW (`reports/m75-prov/quality.json`);
- the no-effect runs, and with grain, HALATION, Color Chrome and FX Blue, CLARITY, NEGATIVE and half-step tone (`reports/m75-prov/effects.json`).

## Small images

The 160×120 Exif thumbnail and the 320×240 FPXR preview are letterboxed inside their stock canvas, filled from row 0's bytes (stock's own margin), as stock does for 16:9 and 1:1. They have no Exif dimension claim of their own.

## Tools and tests

- `reports/m75_tools/image_geometry.py`: per-image SOF and Exif claim.
- `evidence.py`, `effects.py`, `quality_check.py`.
- `tests/test_m75_shape_and_aspect.py::test_added_choices_are_centered_crops_of_stock_3_2`.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

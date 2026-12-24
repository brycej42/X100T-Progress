# X100T M79 — photographic validation (§14)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. Every image is an emulator output from the approved emulator and runner (`reports/custom-run/m79-*`). No image comes from a camera.

## 1. Five-level check

| Level | VIGNETTE | Playback geometry | B-20 | Wireless |
|---|---|---|---|---|
| 1. Static / source | settings, recipes, pass, menu read and pinned by tests | size table and reader routine read (`0x1390bc0`, `0x10616f4`) | upstream `clock.rs` power-hold path read | upstream test read |
| 2. Host | `tests/test_m79_vignette_native.py` (parser host, ASan/UBSan), `tests/test_m78_vignette.py` (engine host) | — | — | — |
| 3. Emulator, native keys | every grade, reset, C1, recipe, cold boot (`X100T_M79_NATIVE_VIGNETTE.md` §3) | stock card-file variants (`X100T_M79_PLAYBACK_GEOMETRY.md` §2) | 14-run matrix (`X100T_M79_B20_POWER_STATE.md` §3) | upstream harness on build 9 |
| 4. Photographic measurement | falloff, symmetry, banding, chroma, OFF identity (below) | — | — | — |
| 5. Camera | **not exercised (B-01)** | **not exercised** | **not exercised** | **not exercised** |

## 2. VIGNETTE measurements

Source: `reports/m79-prov/vignette/measure.json`, by `reports/m79_tools/vignette_measure.py`.

**Positive tests:**

* **Monotone falloff.** Corner falloff on flat 128 is 0.318, 0.633 and 0.936 EV for WEAK, MEDIUM and STRONG.
* **Center unchanged.** 0.000 EV in every graded frame.
* **Symmetric.** The four corners agree within 0.002 EV on flat planes.
* **No visible banding.** The largest radial-band residual is ≤ 0.008 EV on flat planes, ≤ 0.012 EV with texture and ≤ 0.029 EV at 65:24.
* **No color shift.** Corner Cb/Cr change 0.0 on gray.
* **The window follows the image.** 4896×3264, 4896×1808, 4352×3264 and 4080×3264.

**Negative tests:**

* **OFF changes nothing.** The pass reports "skipped" (status 1, 0 passes), and the OFF JPEG equals the pre-VIGNETTE stock-pipeline chart JPEG except for 6 Exif date/time bytes.
* **Wrong input refuses.** An unknown tone text leaves VIGNETTE OFF and marks the recipe partial. A non-string or overlong value refuses the recipe.

**Quality independence:** NORMAL, FINE and FINE+RAW give the same 0.749 EV outer-ring falloff on the chart.

**Not measured in M79:**

* ULTRAFINE;
* a natural scene with skin or sky;
* comparison with a camera.

## 3. Interaction

With GRAIN, HALATION, CLARITY, COLOR CHROME and FX BLUE all on (`m79-v-every-*`), VIGNETTE runs after Chrome and before GRAIN. The outer-ring ratio against the same settings without VIGNETTE is 1.20 EV. Grain added after the vignette changes the base, so 1.20 EV is a combined figure, not a VIGNETTE figure.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

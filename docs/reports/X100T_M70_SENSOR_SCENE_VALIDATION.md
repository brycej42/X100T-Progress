# X100T M70 — sensor-side scene model: validation and limits

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Experimental emulator only (`m59-experimental/m60`, build 4, tree 98e18fef), through
`experimental/m63_loader/run.py --sensor-scene`. Data: `reports/m70-prov/measure/*.json`; runs in
`reports/m70-prov/experimental/`.

## 1. What the path is

`--sensor-scene BMP` calls `sensor_rgb('capture_sensor', w, h, rgb, 10000.0)` (`emulator-exr2-images/src/lib.rs:274`).
The emulator then does the following, and nothing is inserted after readout:

* **Decoding** (`emulator-image-formation/src/optics/scene.rs`). The 8-bit sRGB scene is decoded through the sRGB curve to 16-bit linear, per channel.
* **Projection** (`optics.rs` `prepare_readout`):
  * focal length 23 mm, sensor width 23.6 mm, subject distance 2000 mm;
  * radial relative illumination (r² 0.651, r⁴ 0.492), cos⁴ falloff, a defocus PSF;
  * area binning by prefix sums.
* **Sensor sampling.** Each CFA site of color c samples linear channel c directly. No spectral matrix exists: the sRGB primaries stand in for the sensor's channels.
* **Capture color.** The X70 X-Trans II capture color is reused: reference white [612, 302, 545], full scale 16380, black 0, saturation 0.4 lux·s. Its basis note calls it "fitted on a grey scene", not measured.
* **Exposure.** Scaled by the leaf-shutter integration (§4).
* **Downstream.** Stock X100T 1.11 code then programs the EXR II still processor (FFF40000) and encodes the JPEG.

## 2. Verified properties

| Property | Result | Evidence |
|---|---|---|
| Determinism | m70-t-hl0-repeat and m70-t-hl+0 JPEGs are **byte-identical**; so are the NR −2..+2 and ISO 3200 pixel sets (§3) | `tone-1of125.json` |
| Geometry | 720 × 480 scene fills the 4896 × 3264 frame at a uniform scale of 6.8; band and patch edges fall at the scaled boundaries | visual check of m70-t-hl+0, measurement insets 15 % |
| Neutrality | three neutral patches render with chroma ≤ 1.1 (L\*a\*b\*), PROVIA; ACROS 0.0 | `tone-1of125.json`, `film.json` |
| Tone monotonicity | 21-step wedge strictly increasing below clipping at 1/125 and 1/500 | `tone-1of125.json`, `tone-1of500.json` |
| Setting response | HIGHLIGHT and SHADOW TONE move the expected parts of the curve; all fields read back (PEEK 0xca2d34/38) | X100T_M70_EXTENDED_TONE.md |
| Film response | 12 films distinct and in the stock saturation order; plan-loaded PROVIA pixel-identical to stock | X100T_M70_FILM_ACCURACY.md |
| Linear RAF | RAF CFA means agree in ordering with JPEG means at every shutter speed | `shutter.json` |

## 3. Limits (measured)

1. **Colorimetry is not valid.** Saturated patches come out heavily oversaturated and hue-shifted, e.g.:

   | Patch | Scene L\*a\*b\* | Output L\*a\*b\* (PROVIA, 1/125) |
   |---|---|---|
   | red | 44/61/41 | 55/84/6 |
   | sky | 61/0/−36 | 87/−30/−20 |
   | foliage | 43/−22/30 | 78/−67/76 |

   The cause is that sRGB primaries feed the sensor channels and the X-Trans color matrix is then applied as if they were real spectral responses. So film color comparisons here are **relative only**: film against film on the same input.
2. **No spatial filtering in the still processor.**
   * The module comment of `emulator-exr2-isp-output/src/still.rs` says "Spatial filtering remains unmodeled".
   * Line 98 says "RAW denoising and defect correction are not modeled".
   * Stock NOISE REDUCTION −2..+2 produces bit-identical pixels at ISO 200 and ISO 3200: one byte differs between files, offset 0x425 in the MakerNote. So noise reduction, sharpening, grain from the ISP and any texture smoothing **cannot be evaluated**.
3. **No sensor noise of its own** beyond the scene's: a flat field measures luma std ≈ 2.7 after JPEG. Scene noise patterns are passed through unchanged.
4. **Exposure scale.** At 1/125 f/8 ISO 200 a scene white is about two stops over (m70-tone clips 46 %); 1/500 puts white at output ≈ 130. Tone work therefore uses both.
5. **Shutter.** The integration wraps for 1/30 and for 1/1000 and faster (X100T_M70_SHUTTER_MODEL.md). The valid range is **1/60–1/500**, narrower than M69's 1/15–1/500.
6. **Highlight recovery and dynamic range** are bounded by the fitted capture saturation (0.4 lux·s), which is not measured.

## 4. Use rules adopted

* Scenes enter only at the sensor. No chart is inserted after film processing.
* Exposure stays within 1/60–1/500.
* Colors are compared only film against film on the same scene.
* No NR, sharpening or texture result is claimed from pixels.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

# X100T M44: reference scene, sizes, RAW+JPEG and grain quality (2026-11-28)

Emulator only. Runtime: fork `bd5b709e…` plus `code_buffer_commit` `1df1d8e8…`, recorded in every `run.json`. Measurements are in `reports/m44-prov/effects.json`, `raw.json` and `seeds.json`. Run plan: `reports/m44_tools/runs.py`.

## Reference chart (`src/x100t_dev/test_chart.py`, `--chart`)

**Content:**
- 16 gray steps and a smooth luma ramp;
- 18 color patches: saturated and half-saturation primaries and secondaries, three neutrals, three skin tones, sky, foliage, orange;
- luma gratings with periods of 2 to 64 pixels, and a checkerboard;
- clipped discs of radius 8 to 120 px, and a hard white/black edge, each on dark ground (Y 20) and on mid gray.

**Properties:**
- 5.2% of pixels are black and 5.9% white; the M43 scene was about 75% clipped black.
- Chart SHA-256: `19193ffb4ab1119203cba0f7e23029a3bdae438deb543e5d738a65ea983220a1`. A preview is in `reports/m44-prov/images/chart-preview.png`.

**How it gets into the camera:** the chart is written as JFIF full-range Y0 Y1 Cb Cr into the developed plane after the warp and before the still pass, the same host route as `--lamps`. Row padding is kept.

**Fidelity:** the effects-OFF JPEG decodes within 1.7 mean luma and 0.1 chroma of the chart, so the encoder sees the chart as written.

**Limits:**
- The chart replaces the developed image, so it evaluates plane effects, not film simulations.
- The M43 lamps scene stays for regression.
- In RAW+JPEG mode the plane is at `0x46a0e7f0`, 0x30 bytes later. The chart and lamps routes write at the JPEG-mode address `0x46a0e7c0`, so in RAW+JPEG runs the chart sits 24 px off, and 48 bytes before the plane are overwritten in emulated memory. A fix is to take the address from the begin descriptor.

## Pitch and plane at every size

- Each shot now logs its pitch (`mod/x100t_still_effects.c`, `FX_PITCH`).
- **All nine sizes, OFF and with all effects:** the begin descriptor is the 4896 × 3264 plane at `0x46a0e7c0`, **pitch 9888**. The encoded widths match each JPEG (4896, 3264, 3456, 2304, 2496, 1664).
- **Every effect applies at every size.** All-effects against OFF luma difference SD is 21.6–22.1 at every size; the halation glow is large enough to survive downscaling.
- **Processing cost:** the same at every size, because the plane is the same.

## RAW+JPEG (FINE+RAW; `reports/m44-prov/raw.json`)

Exercised at L 3:2 and S 1:1, with effects OFF and all on.

| Part | OFF against all effects |
|---|---|
| RAF CFA data (RAW sensor samples) | **byte-identical** |
| RAF CFA header | differs (metadata) |
| Embedded preview (1920 × 1280) | differs: the effects are in it |
| Camera JPEG | differs: the effects are in it |

**Pass order:** the first encode is the 1920-wide preview, which runs the pass. The JPEG encode follows within the 3 s window and is recognized as a repeat (`repeat` 1). So the pass runs once and both outputs carry it.

**Not exercised:** other RAW+JPEG sizes beyond these two, and which RAF header fields differ.

## Grain on the chart (L 3:2, fixed seed)

**Luma noise SD of the difference by gray level:**

| Level | 0 | 51 | 102 | 153 | 204 | 255 |
|---|---|---|---|---|---|---|
| STRONG | 0 | 4.21 | 3.87 | 3.31 | 2.54 | 0 |
| WEAK | 0 | 1.29 | 1.37 | 1.22 | 0.95 | 0 |

- **Overall:** whole-frame SD 1.18 for WEAK and 3.37 for STRONG; mean brightness change under 0.1.
- **Chroma:** unchanged (0.0).
- **Clipping:** clipped black and white stay clean, with no noise added at 0 or 255.
- **Detail:** gratings keep their modulation.
- **Edges:** unchanged.

**Seeds** (`reports/m44-prov/seeds.json`):
- Within one session each shot gets a new seed and pattern, in seed mode 0 (fixed base plus a per-shot step) and mode 1 (stock tick).
- **Across boots, the first shot repeats:** mode 0 restarts at the same base, and the emulator's tick is deterministic, so mode 1 repeats as well.
- On a camera the tick would vary, but mode 0, the native default, would still repeat its first pattern after every power-on. **Open (M45):** derive the native seed from a source that varies across boots, while keeping fixed-seed validation.

## Not established

- Film evaluation on a reference scene: the chart bypasses films, and a sensor-side chart was not built.
- Color accuracy of any effect.
- Hardware behavior.

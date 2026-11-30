# X100T M47: image quality measurements (2026-11-29)

Bounded still-plane chart route (M45: descriptor-driven, outside bytes checked), L 3:2 unless stated, PROVIA, fixed seed.

**Method:**
- every run sets all effect values by native keys through the FILM EFFECTS pages;
- every result compares the run's camera JPEG with the chart's OFF run (`m47-chart-off`);
- tools are in `reports/m47_tools/` (analyze, clarity, sizes, raw, alignment, results); images are in `reports/m47-prov/images/`.

**Not claimed:** X100T color accuracy (the emulator uses X-E2 sensor data), Fujifilm or FujiMod equivalence, or physical timing.

## Identities

| Check | Differing pixels |
|---|---|
| Chart OFF against M45's chart OFF | 0 |
| Halation STRONG WARM **REALISTIC** against M45's STRONG WARM | 0 |
| CLARITY 0 against OFF | 0 (bit-identical, chroma included) |

## Halation SIZE and ULTRA (`halation.json`; `images/halation-size-ultra.png`, `halation-colors-large.png`)

Added luma beside the 120 px disc on dark ground (Y 20). The radius is the distance from the disc's edge where the added luma falls below the threshold.

| Setting | Radius < 5 | Radius < 2 | +10 px | +40 px | +120 px | +240 px | +400 px | Mid-gray radius < 5 |
|---|---|---|---|---|---|---|---|---|
| STRONG REALISTIC | 245 | 258 | 156 | 116 | 61 | 7 | 0 | 159 |
| STRONG MEDIUM | 333 | 354 | 151 | 105 | 69 | 27 | 0 | 203 |
| STRONG LARGE | 426 | 466 | 140 | 92 | 67 | 37 | 7 | 235 |
| ULTRA REALISTIC | 259 | 273 | 178 | 136 | 78 | 10 | 0 | 182 |
| ULTRA LARGE | 468 | ≥ 520 | 165 | 118 | 85 | 50 | 13 | 279 |

**SIZE spreads the light rather than brightening it.** From REALISTIC to LARGE the reach grows 1.7×, the near field falls (156 → 140), and the far field rises (7 → 37 at 240 px).

**ULTRA** at REALISTIC adds about 14–28% over STRONG at the same reach. The ring 4–40 px around the 60 px disc rises from +111 to +138.

**Highlight dependence** (ring 20–40 px, dark ground; discs of radius 8, 24, 60, 120): REALISTIC 32/60/98/131, LARGE 34/57/78/108. Larger sources glow more; LARGE flattens the dependence a little.

**Surround dependence:** the same ring on mid gray is +26 (REALISTIC), +19 (LARGE) and +39 (ULTRA), against +111/+92/+138 on dark ground.

**Color** (Cb/Cr shift in the ring of the 120 px disc):

| Color | Cb, Cr |
|---|---|
| WARM REALISTIC | −49, +59 |
| WARM LARGE | −44, +52 |
| ULTRA | −60, +66 |
| RED LARGE | −49, +84 |
| NEUTRAL | 0, 0 |

**Large-area flooding** (the black side of the white block): 0–95 px +129/+122/+112 (REALISTIC/MEDIUM/LARGE), and 95–400 px +28/+45/+55.
- Flooding moves outward with SIZE.
- Haze on open dark ground 200–300 px from a disc rises from +1.8 (REALISTIC) to +24 (LARGE) and +34 (ULTRA LARGE).

This is the engine's design (M45), widened. It is the visible cost of LARGE.

**Clipping:** 0 newly clipped pixels for every WARM and RED setting including ULTRA LARGE; 1 for NEUTRAL LARGE.

**Cost** (emulated instructions for the pass):

| Setting | Instructions | Lit cells |
|---|---|---|
| REALISTIC | 265.5 M | 15,238 |
| MEDIUM | 297.5 M | 18,568 |
| LARGE | 326.5 M | 21,560 |
| ULTRA REALISTIC | 274.5 M | — |
| ULTRA LARGE | 339.0 M | — |
| RED LARGE | 361.5 M | — |

The lease is 503,168 bytes in every case.

## CLARITY (`clarity.json`; `images/clarity-gratings.png`, `clarity-steps-ramp.png`)

Grating amplitude (standard deviation) relative to OFF:

| Clarity | 2 px | 4 px | 8 px | 16 px | 32 px | 64 px |
|---|---|---|---|---|---|---|
| +2 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.125 |
| +5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.001 | 1.315 |
| −3 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.814 |
| −5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.693 |

**Broad structure moves; fine detail and noise-scale texture do not.**
- **Midtones:** mean absolute change over the color patches is 2.0 (+2), 4.9 (+5), 3.0 (−3) and 4.9 (−5).
- **Smooth ramp:** 0.5–0.7.
- **Halos:** the largest change within 64 px of a gray-step edge is 3–5 luma; step interiors are unchanged (0).
- **Hard white/black edge:** 0 on both sides (protected).
- **Clipping:** new 0 values come only from Y 1 (10,341 at positive settings), and new 255 values only from 253–254. Those are one-code moves; real blacks and whites are untouched.
- **Neutral colors:** Cb/Cr change 0 everywhere (luma-only). Decoded directly as YCbCr; an RGB round trip shows spurious 3–7 from gamut clipping.
- **Noise:** clarity runs before grain, so grain is never amplified. The chart carries no sensor noise, so amplification of camera noise is untested.

**Cost:** 1,038 M emulated instructions per shot at any nonzero amount, using 377,088 bytes of the lease.

## All nine IMAGE SIZEs (`sizes.json`) and RAW+JPEG (`raw.json`)

The still pass always sees the full 4896 × 3264 plane (pitch 9888). Cropping and resizing happen at encode.

- **Halation LARGE:** at every size the pass ran identically (21,560 lit cells, 503,168 bytes, released). Each JPEG has its size's dimensions and lies 0–3 luma from the L LARGE shot resampled, against 19–27 from OFF.
- **Clarity +3:** at every size the pass ran (+3, 377,088 bytes). Against the same size without clarity, its effect in light-free grating rows is 1.86–2.33 luma; it varies only with the aspect's crop.

**RAW+JPEG** (FINE+RAW), at L 3:2 and S 1:1, for LARGE and for clarity:
- RAF CFA data **identical** to OFF;
- CFA header differs (metadata, as in M45);
- the embedded preview and the JPEG carry the effect (preview mean difference 7.8 for LARGE, 1.7 for clarity).

## Native interface (`alignment.json`; `images/`)

- **Value edges:** every new value ends at x 652–654, against stock's 651: ULTRA, REALISTIC, MEDIUM, NEUTRAL, RED, STRONG, 0, −2. Shifts are whole 640-wide layout units, so REALISTIC's ideal −37 px lands as −36.
- **List order:** STRENGTH lists five values ending in ULTRA; SIZE lists REALISTIC, MEDIUM, LARGE; CLARITY lists +5 … −5.
- **Cold boot:** the pages show the loaded values.
- **RESET:** stock's SHOOTING MENU RESET screens are shown with the effects kept.

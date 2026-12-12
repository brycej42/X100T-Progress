# X100T M75: photographic compatibility of the added aspects

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. Experimental build 4, plan-size5, emulator only. **Status: every listed effect, half-step tone and every JPEG quality works at L 65:24.** Each has its own photograph pair (stock 3:2 and 65:24), compared with a no-effect twin of the same scene, exposure and film.

**Fixed conditions:** manual focus, ISO 200, stock WB and DR, PROVIA unless noted.

**Exposure:**
- 1/500 f/8 by default;
- 1/60 f/8 and 1/60 f/4 for HALATION, which needs highlights above its 244 threshold. At 1/500 f/8 the scene peaks at 148.

**Settings:** effect values come from the card's FXSETS record; the aspect comes from its M75 word. Half-step tone is chosen through SHOOTING MENU 2, as M72-M74 did.

## Effects (`reports/m75-prov/effects.json`, `reports/m75_tools/effects.py`)

| Effect (settings) | Scene | Change 3:2 / 65:24 (mean) | 65:24 vs 3:2 center band | Where it lands in 65:24 |
|---|---|---|---|---|
| GRAIN (STRONG, LARGE) | m70-detail | 2.53 / 2.68 | 0 (identical) | whole frame |
| CLARITY (stored value 5) | m70-detail | 3.85 / 5.73 | 0 | edges of detail |
| HALATION (MEDIUM, WARM, SIZE 2), 1/60 f/8 | m70-tone | 3.65 / 5.62 | 0 | highlights |
| HALATION, 1/60 f/4 | m70-tone | 1.21 / 1.94 | 0 | highlights |
| HALATION ULTRA, SIZE 2, 1/60 f/8 | m70-tone | 7.01 / 10.44 | 0 | highlights, about twice MEDIUM |
| COLOR CHROME STRONG + FX BLUE STRONG | m70-tone | 4.42 / 3.15 | 0 | saturated patches |
| NEGATIVE | m70-tone | 103.1 / 105.2 | 0 | whole frame |
| HIGHLIGHT TONE +1.5 (native menu) | m70-tone | 0.24 / 0.41 | 0 | highlight ramp |
| MONOCHROMATIC COLOR WC +5, MG -3 on MONOCHROME | m70-tone | 4.62 / 4.60 | 0 | whole frame (chroma 0 → 10.6) |
| LIGHT LEAKS (with color and EXPIRED) | m70-tone | 10.21 / 9.16 | 4.46 | laid out to the crop's own edges |
| FILM BORDERS (style 2) | m70-tone | 41.5 / 39.6 | 36.7 | border around the 4896×1808 frame |
| DATE STAMP | m70-tone | 0.18 / 0.16 | 0.16 | the crop's lower-right corner (x 4394-4811, y 1642-1723 of 1808) |

**Pixel-local effects** give a 65:24 frame identical to the center band of the 3:2 frame. They are computed on the full frame before the encoder's window, so halation near a crop edge includes light from outside the crop, as a real crop would.

**Frame-relative effects** (leaks, borders, stamp) are laid out to the cropped frame.

**Exif:** every image's claim equals its encoded size.

**Kept attempts:** in `m75-e-negative-3x2` the save came before the capture finished. In `m75-e-halation-*` the exposure was too low. In `m75-e-tone-*` the card file alone does not select a half step. The reasons are in `effects.py`.

## JPEG quality (`reports/m75-prov/quality.json`, `quality_check.py`)

| Quality | Tables 3:2 = 65:24 | 65:24 vs band | Bytes 3:2 / 65:24 |
|---|---|---|---|
| FINE (plan-size2 and plan-size5 runs) | yes; equal to stock FINE | 0 (L 65:24) | — |
| NORMAL | yes | 0 / max 0 | 2,144,256 / 1,230,254 |
| ULTRAFINE | yes | 0 / max 0 | 4,537,040 / 2,652,889 |
| ULTRAFINE+RAW | yes | 0 / max 0 | 4,537,040 / 2,652,889; CFA equal |
| RAW only | — | — | see X100T_M75_RAW_JPEG_GEOMETRY.md |

The ULTRAFINE output allocation (11,985,408) is unchanged. A crop never encodes more than its 3:2 source.

## Multi-frame

- FILM SIMULATION BKT: `m75-p-fbkt`, 3/3 frames at 4896×1808 with matching Exif, using the experimental `--face-results empty` fixture.
- Repeated single shots: `m75-p-L6524-play`, 6 frames, then playback.
- CONTINUOUS: `m75-p-cl` (plan-size5), a held press gave 4/4 frames at 4896×1808 with matching Exif (4 Exif rewrites, 0 mismatches). The interrupted build's CL run gave 15/15 cropped frames. The mod's effect passes stay off in CONTINUOUS by Taylor's rule (B-14, unchanged).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

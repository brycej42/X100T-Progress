# X100T Halation as emulated ARM

*FujiMod by Jake. Halation, grain and Color Chrome by Taylor Chapman (heytchap). X100T research and development by Bryce Joles.*

2026-11-05. Evidence level: stock firmware under emulation, with pass code as emulated ARM on CPU0. No menu, setting or persistence exists, and nothing ran on a camera. **NO SAFE REGION VERIFIED.**

Taylor's `lib/halation` is exported unchanged from a private branch (`<private rev>`), including `extract_row.S` and the integer oracle. It runs after grain, in the same pass and the same cache pair.

The chart has no lamps, so `--lamps` has the host darken the plane and draw four clipped lamps before the seam. That plane is a test scene.

| Setting | Gain | Lit cells | ARM vs oracle | JPEG bytes | Instructions |
|---|---|---|---|---|---|
| Weak, Warm | 96 | 3,720 | **0 bytes differ** | 1,292,189 | 160 M |
| Medium, Warm | 160 | 4,354 | **0 bytes differ** | 1,330,347 | 166 M |
| Strong, Warm | 256 | 4,895 | **0 bytes differ** | 1,369,304 | 171 M |
| Strong, Neutral | 128 | 4,087 | **0 bytes differ** | 1,258,176 | 163 M |

- ARM-built tables pass Taylor's `check_tables`; the oracle then uses those tables, as his tests do.
- Row padding is unchanged.
- **Final JPEG:** the host wrote the oracle's Strong Warm plane before the seam, and stock's encode gave the same SHA-256 as ARM, `4e6b26a6…`.
- **No light source:** on the plain chart, Strong finds 0 lit cells and the JPEG equals stock, `cfebf07f…`. It still costs 119 M instructions, because extraction reads the plane.
- **All three effects:** Color Chrome, FX Blue, Strong grain and Strong Halation. ARM's result differs from the oracle applied to ARM's color and grain plane by **0 bytes**. Total 670 M instructions, first shot.
- **Two shots:** two runs, tables reused.
- **RAW+JPEG:** one run, one repeat.
- **Set/way mode check:** grain under `--cache 1` gives the same hash as the other two modes.

## Memory

The working set is about 540 KB. **Resolved:** the 503,168-byte working planes now come from a stock lease (`X100T_MEMORY_LEASE.md`), and Halation runs beside the film adapter. Only its 36 KB of tables stay with the code. See `X100T_RED_HALATION.md` for the third color.

## Limits

- Test lamps are synthetic, and Taylor's settings are artistic values fitted on X70.
- Halation with added films ran through the RED tests; WARM was not rerun on each film.
- Strengths and colors have no native menu.
- Cost on hardware is unmeasured. Taylor's core-1 split is not adapted.

## Next in the sequence

Custom tone curves need no seam: X100T already has stock HIGHLIGHT TONE and SHADOW TONE, and Taylor's screen is a menu over them. High-ISO noise reduction changes stock still registers, and X100T's words are unchecked. Native image-quality menus wait for settings storage and the memory region.

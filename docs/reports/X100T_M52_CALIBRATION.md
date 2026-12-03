# X100T M52: calibration and the X100VI transfer

*FujiMod imaging model, extractor and fit() by Jake Teton-Landis and contributors; the shared-film principle for ported films also appears in Christopher Rudmin's upstream X70 work (`<private rev>`, read only, not copied). X100T research and development by Bryce Joles.*

2026-12-01. Evidence level:
- firmware tables and stock execution under the approved emulator;
- the film-stage integer model (`emulator/film_stage.develop`);
- camera-side scene captures.

**No camera. No X100T or X100VI photograph was compared.** The emulator uses X-E2 sensor data.

## What each stage is on X100T

| Stage | Where | Shared with other EXR II bodies? | Body-specific evidence |
|---|---|---|---|
| Sensor input | Emulated X-E2 sensor model | — | **Not X100T's.** Limits every color conclusion |
| White balance | Stock AWB, gains before the film stage | Law shared (EXR II) | Gains are stock defaults under emulation |
| Brightness gain table | `0x304–0x32c`, 22 points | Law shared | **Per film on X100T:** PROVIA, Classic Chrome, mono and Sepia carry a curve up to ×1.75; Velvia, ASTIA and the PRO Neg. films are flat (×1.0) and use brighter tone curves instead (rec-sweep-1) |
| Color matrix | `0x400–0x414`, Q10 3×3 | Layout shared | Values are X100T's own. X100T PROVIA `1332, -399, 91` against X100VI `1058, -72, 38`: each carries its body's sensor correction |
| Tone curve | `0x500–0x53c`, 28 points, one set per film | Layout shared; one combined curve on EXR II | X100T curves per film and DR slot. X100VI's start higher (PROVIA at input 0.01: X100VI 1,159 u14, X100T 337) |
| Chroma 2×2 | `0x604–0x608` | Layout shared | Values per body |
| Luma bands | `0x640–0x654` | Layout shared | Values per film |
| Gamut mapping | No separate stage found | — | None observed beyond clipping in 8-bit RGB |
| Monochrome | Zero chroma; filter by matrix | Same scheme | X100T filter matrices are its own |
| sRGB and Adobe RGB | Color space setting | Not exercised in M52 | All M52 captures use the default (sRGB) |

**Shared architecture does not mean shared color.** The register layout and the integer law are the same across EXR II, but the matrices, gains and curves are per body.

## The transfer problem

The added films ETERNA, Bleach Bypass, Nostalgic Neg. and REALA ACE come from X100VI 1.31's factory film inputs.
- M51 used X100VI's numbers as they are (the direct port).
- Those numbers sit on top of X100VI's own sensor correction and input range, which X100VI's PROVIA also carries.
- On X100T, the direct port carries both across.

**Emulator evidence of the defect:** REALA ACE uses X100VI's PROVIA curve (curve 1). Yet under the M51 adapter its gray step 1 rendered at L* 4.86, against 1.08 for X100T's PROVIA, and its blacks never clipped. ETERNA's dark ground sat at L* 5.78 and Bleach Bypass's at 4.31 (`reports/m52-prov/m52.json`, "films").

## The M52 method: relative to PROVIA

`src/x100t_dev/film_transfer.py` keeps each film's relation to X100VI PROVIA and applies it to X100T PROVIA:
- **tone:** `film(provia_X100VI⁻¹(provia_X100T(x)))`, fitted with Jake's `fit()`. This is the mapping ACROS already used (`acros_recipes.tone`);
- **matrix:** `film · provia_X100VI⁻¹ · provia_X100T` (the existing `x100vi_films.relative_matrix`);
- **chroma:** the same on the 2×2 matrix, in builder order;
- **unchanged:** luma bands and the gain source (PROVIA's).

Classic Negative (Jake's X70 camera calibration, the same sensor generation) and ACROS (already relative) are not changed.

## Validation on held-out films

Both bodies ship five color films:

| Film | X100VI enum | X100T value |
|---|---:|---:|
| ASTIA | 1 | 1 |
| Velvia | 3 | 3 |
| PRO Neg. Std | 11 | 11 |
| PRO Neg. Hi | 12 | 12 |
| Classic Chrome | 13 | 13 |

The transfer uses only PROVIA, so these five are a fair test: carry X100VI's version across and compare it with X100T's own.

**Film-stage model** (`reports/m52_tools/transfer_method.py`, `transfer-method.json`; 24 grays and 108 colors; CIE76 in nominal sRGB):

| Film | PROVIA unchanged | Direct (M51) | Relative curve | + matrix | + chroma (M52) |
|---|---:|---:|---:|---:|---:|
| ASTIA | 5.25 | 7.32 | 6.69 | 4.02 | **1.82** |
| Velvia | 8.84 | 7.50 | 7.11 | 4.52 | **2.35** |
| PRO Neg. Std | 5.51 | 8.03 | 7.51 | 4.38 | **2.24** |
| PRO Neg. Hi | 3.86 | 8.46 | 7.98 | 4.10 | **2.28** |
| Classic Chrome | 11.27 | 6.57 | 6.01 | 3.74 | **2.84** |
| Mean | | 7.58 | | | **2.31** |

- The direct port is worse than leaving PROVIA for three of the five films.
- Each relative stage helps.
- Neutral error falls from 0.85–1.54 to 0.37–0.81 L*.

**Emulator, camera-side scene:**
- X100VI's Velvia and Classic Chrome were loaded as card films 205–208, each direct and relative (`reports/m52-prov/cards/transfer.json`).
- They were compared with X100T's stock films over the 18 patches, as mean CIE76:

| Film | PROVIA | Direct | Relative |
|---|---:|---:|---:|
| Velvia | 8.93 | 7.79 | **3.37** |
| Classic Chrome | 10.03 | 8.98 | **3.10** |

## What this does and does not establish

- **Established:** in this processor's model, and in the emulator, carrying X100VI films relative to PROVIA reproduces X100T's own versions of shared films about three times more closely than the direct port. That makes it the better method for films X100T lacks.
- **Not established:**
  - that M52's ETERNA, Bleach Bypass, Nostalgic Neg. or REALA ACE match Fujifilm's look on any camera;
  - stages X100T lacks stay lost: Bleach Bypass and Nostalgic Neg. extra-color selectors, Nostalgic Neg. channel curves, REALA ACE selective color;
  - the residual 1.8–2.8 ΔE on shared films is the method's floor here.
- **No X100T-specific calibration exists:**
  - no X100T photographs or measured X100T sensor data are available;
  - nothing in M52 is labeled X100T-calibrated;
  - all M52 measurements depend on the X-E2 sensor model.

## Upstream (read only)

- **Revisions:** Jake's checkout HEAD `<private rev>`; `origin/main` `<private rev>`, moved by its owner.
- **Newer commits:** 41 since `<private rev>`. Only CI film-table input changes touch films (`<private rev>`, `<private rev>`). No X100T calibration and no new X100T film simulations.
- **Upstream's mapping:** upstream's X70 film-sims maps ported films through the six shared films, with a mean matrix correction and chroma scales (`cross_camera.py`, Christopher Rudmin, `<private rev>`, `<private rev>`, `<private rev>`), plus a PROVIA tone transfer. Our method is independent and uses PROVIA alone, which leaves the shared films free for validation. No upstream code or tables were copied.
- **Supported films:** FujiMod's X70 (EXR II) film-sims ships ETERNA, Classic Negative, Bleach Bypass, Nostalgic Neg., REALA ACE, Neutral and ACROS (four filters), the same set the X100T adapter carries.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

# X100T M68 — ISO, Auto ISO and exposure controls

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track C of M68. Experimental emulator only (build 4, `experimental/m63_loader/run.py`). Stage A runs are
stock X100T 1.11 with no mod; stage G runs replay the M67 plan. Controls are driven only through the catalog's
physical controls (`S:` dial positions, `P:` key presses) and stock's own menus. Tool:
`reports/m68_tools/exposure.py`. Runs: `m59-experimental/m60/qual68e/`. Check: `reports/m68-prov/checks/exposure.json`.
No camera.

## The scene

Experimental build 4 feeds EXR II sensors a 1 × 1 scene, so every shot is a near-uniform field (with the lens's
shading, luma std ≈ 5). Brightness and EXIF are measurable. Detail, noise texture and focus are not.

## Exposure modes, EC and metering (stock)

| run | dials | EXIF (time, f, ISO, bias, program) | mean luma |
|---|---|---|---|
| auto | A / A | 1/250, f/5.6, 200, 0, **2 program** | 234.2 |
| p-ec-plus2 | EC +2 | 1/125, f/5.0, 200, **+2**, 2 | 255 (clipped) |
| p-ec-minus2 | EC −2 | 1/750, f/5.6, 200, **−2**, 2 | 55.3 |
| a-f8 | aperture 8 | 1/50, f/8, 200, 0, **3 aperture priority** | 246.7 |
| s-250 | shutter 250 | 1/250, f/5.6, 200, 0, **4 shutter priority** | 237.8 |
| m-125-f2 / f8 / f16 | M | 1/125 at f/2, f/8, f/16, 200, 0, **1 manual** | 255 / 225.4 / 159.1 |
| m-60-f8, m-15-f8 | M | 1/60, 1/15 | 255, 255 |
| m-250-f8, m-500-f8 | M | 1/250, 1/500 | 166.3, 109.5 |
| m-1000-f8, m-2000-f8 | M | 1/1000, 1/2000 | **255, 255** |
| m-1000-f16 | M | 1/1000 f/16 | **0 (black)** |
| m-4000-f16 | M | 1/4000 f/16 | 232.0 |

Metering is recorded as 5 (multi) in every run. Program, aperture priority, shutter priority, manual and EC reach EXIF
as set, and brightness follows them from 1/15 to 1/500.

**Anomaly above 1/500.** In M at f/8, brightness falls from 1/60 to 1/500 as expected, then clips at 1/1000 and
1/2000. 1/1000 at f/16 is black, while 1/4000 at f/16 is mid-bright. The EXIF is right in every run. The mod-loaded
run equals stock pixel for pixel (`mod-m-125-f8` = `m-125-f8`, `mod-auto` = `auto`), so the mod is not involved. The
experimental emulator's radiometric model (`emulator-imaging/src/exposure.rs`) renders from the exposure the sensor
device is programmed with, relative to 1/125 s. The sensor timing stock programs for short exposures is evidently
decoded wrongly. **Classification:** experimental emulator exposure-model defect, cause not traced. It is not a stock
or mod defect.

## ISO through stock's menu (stock)

SHOOTING MENU 1 → ISO → popup → n rows → OK → BACK, then M 1/125 f/8:

| run | popup selection | EXIF ISO | mean luma |
|---|---|---|---|
| iso-down1 | L (100) | **100** | 187.9 |
| (m-125-f8) | 200 | 200 | 225.4 |
| iso-down3 | **AUTO2** (base 200, limit 1600, min shutter 1/60; `qual68e/m68-e-iso-down3/s10.png`) | **320** (Auto ISO chose it) | 243.2 |
| iso-up3 | 400 | **400** | 252.9 |
| iso-up9 | 1600 | **1600** | 255 |
| iso-up13 | 4000 | **4000** | 255 |

The popup rows match `X100T_ISO_NATIVE_TRACE` (200 at row 18, L(100) below it, AUTO1–3 at the bottom). Selected ISO
reaches EXIF and brightness rises with it. **Auto ISO works in M**: AUTO2 raised 200 to 320 for this scene.

FujiMod PR a private upstream change (squash `5723b1bb`) stores the X70's ISO in profile bytes 453–461 and 463. Those offsets are the X70's.
The X100T's ISO is stock's setting, and M68 neither moves nor rewrites it.

## Outcome

* ISO, Auto ISO, P / A / S / M and EC are **verified as stock native controls** on the experimental emulator, from the
  physical control or menu to EXIF and pixels. The mod changes none of them.
* No mod ISO or exposure feature was added. Stock already provides these controls on the X100T.
* Short-exposure rendering is an experimental emulator defect (above).

NO CAMERA EXECUTION.

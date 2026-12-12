# X100T M68 — focus ring, ND filter, VIEW MODE and eye sensor

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track C of M68. Experimental emulator only, stock X100T 1.11 (stage A, no mod). Physical controls from
the catalog (`m60/src/catalog/bodies/x100t/controls.json`). Tool: `reports/m68_tools/exposure.py` (`CONTROLS`). Runs:
`m59-experimental/m60/qual68e/m68-k-*`. Stock input fields peeked at ui_input (0xca2704) offsets. No camera.

## ND FILTER

SHOOTING MENU 2, row 0 (the menu walk `m68-n-menu`). The popup was opened, moved one row either way, then OK.

| run | field +0x638 (0xca2d3c) before → after | EXIF | mean luma (M 1/125 f/8) |
|---|---|---|---|
| reference `m68-e-m-125-f8` | 0 (OFF) | 1/125 f/8 ISO 200 | 225.4 |
| `m68-k-nd-down1` | 0 → **1 (ON)** | 1/125 f/8 ISO 200 | **82.6** |
| `m68-k-nd-up1` | 0 → **1 (ON)** | same | 82.6 |

The two-row popup wraps, so either direction selects ON. With ND ON the same exposure gives a much darker picture
while EXIF is unchanged, as with an optical ND. **Verified (stock).**

## Focus ring

The ring is an encoder on ADC channels 6/7 (`controls-encoder-adc-6-7`). The catalog maps it to native inputs
KEY_FOCUS_RING_LEFT / RIGHT (events 524/525, from FujiMod `63edf401`). The focus mode selector at M gives MF.

| step (`m68-k-focus-mf`) | MF distance scale |
|---|---|
| focus selector M | MF scale shown, mark at 2.0 m (`s02.png`) |
| ring +20 steps | mark at ≈ 2.5–3.0 m (`s11.png`) |
| ring −40 steps | mark at 0.1 m (`s13.png`, unchanged at the shot, `s24.png`) |

The ring moves stock's MF focus distance both ways. In AF-S (`m68-k-focus-afs`) the ring has no visible effect, and the
shot equals `auto`. The MF shot's exposure was 1/250 f/5.6 (mean 235.6, against 234.2 in AF-S). The scene is a uniform
field, so sharpness cannot be judged. **Verified (stock): input and indicator.** Optical effect: not observable in this
emulator.

## VIEW MODE and eye sensor

| press (`m68-k-view`) | screen | eye sensor field +0x6e0 (0xca2de4) | live view +0x70c |
|---|---|---|---|
| before | rear LCD, standard | 1 (ENABLE) | 0 |
| 1 | **VIEWFINDER ONLY** (`s08.png`) | 0 | 0 |
| 2 | **LCD ONLY** (`s17.png`) | 0 | 0 |
| 3 | back to the eye-sensor mode | 1 | 0 |
| 4 | eye-sensor mode | 1 | 0 |

VIEW MODE cycles stock's display modes and clears or sets the eye-sensor field accordingly. The eye sensor itself is
a TAOS/AMS proximity sensor declared from the X-E2S (catalog `body.json`); its replies are declared, not measured, so an
eye approach was not simulated. FujiMod PR a private upstream change's eye-sensor work is for other bodies and was not used. **Verified
(stock): the mode cycle.**

## Not established

* The optical effect of focus distance (no spatial scene reaches an X100T shot in build 4).
* An eye actually approaching the sensor.
* NO CAMERA EXECUTION.

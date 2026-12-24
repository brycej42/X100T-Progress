# X100T M87 — FRAMING STYLE: BLACK, LINE, SEMI-TRANSPARENT, OFF

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23. BLACK stays the default, unchanged since M86. **The other three are an option** (`X100T_FRAMING_STYLE=1`), chosen on SHOOTING MENU, sixth
page > FRAMING STYLE.

## 1. The four styles

| Style | Live view with an added ratio |
|---|---|
| BLACK | The part outside the photo is black |
| LINE | The whole scene stays visible. A thin white line, with a black one outside it, marks the edge. No pixel of the picture is covered |
| SEMI-TRANSPARENT | The whole scene stays visible. The part outside the photo is darkened by half |
| OFF | Stock's live view, no marking |

The menu row shows SEMI for SEMI-TRANSPARENT, because the full word does not fit beside the label; the list shows it in full.

**The saved photo does not depend on the style.** The style only changes the display.

## 2. The drawing route (new in M87)

M84 to M86 could not draw on the display. Stock draws its framing grid from two places, stand-by (0x1c5a8c4) and half-press (0x1c60d00), behind every icon and the
focus frame. The mod calls stock's grid first, then adds its own rectangles with stock's own drawing routine (0x19aba94). That these calls draw the grid is a finding of
`lib/framing` (Jake Teton-Landis; its X100T places by itsties, a private upstream change). The drawing code here is new.

**Each display has its own drawing routine**, which M87 found when a first version drew on the rear screen and not in the finder:

| Display | Grid calls (stand-by, half-press) | Canvas | Picture area |
|---|---|---|---|
| Rear screen | 0x1c5a8c4, 0x1c60d00 | 720 × 480 | all of it |
| Finder | 0x1c59b90, 0x1c5e410 | 640 × 480 | 640 × 426, from line 27 |
| Finder, camera held upright | 0x1c5a1a0, 0x1c5f874 | 640 × 480 | 426 × 640, turned |
| A fourth layout, its display unknown | 0x1c5c454, 0x1c62198 | 640 × 480 | 640 × 426, from the top |

The first two were run in the emulator. The last two were only checked on the computer.

## 3. Results on both displays

Experimental build 12, a test chart as the scene, `reports/m87_tools/framing_runs.py`.

Each style against OFF, on the rear screen and in the electronic finder, in stand-by and at half-press:

| Ratio | Styles | Pixels changed inside the picture | JPEG and RAF the same in every style | Playback the same |
|---|---|---:|---|---|
| 65:24 | BLACK, LINE, SEMI | 0 | yes | yes |
| 4:3 | BLACK, LINE, SEMI | 0 | yes | yes |
| 5:4 | LINE | 0 | yes | yes |
| 17:6 | LINE | 0 | yes | yes |
| 2.35:1 | LINE | 0 | yes | yes |
| 7:6 | LINE, SEMI | 0 | yes | yes |

* Every style changes pixels outside the picture and none inside it. BLACK was run on all nine ratios in M86.
* **Eye to the finder, away, and back:** the style follows to the right display each time (`m87-fr-eye-line`).
* **Dark and bright scenes:** both edges of LINE stay visible on a nearly black and a nearly white scene, on both displays (`m87-stk-line-dark`, `-bright`). The displays lift the dark scene to mid-gray, so a truly black picture was not seen.
* **Optical view:** a first version drew its lines and FILM ROLL's counter over the optical finder's page, off stock's bright frame. Nothing is drawn there now. BLACK never was.
* After a photo has been taken the emulated camera stays on the finder when the eye leaves. M86's image does the same (`m87-fr-return-stock`), so it is not this feature.

## 4. Limits

* **Optical finder: no claim.** It is not modeled (B-30, split from B-15).
* LINE and SEMI-TRANSPARENT were not run with focus peaking, the electronic level or the histogram showing.
* Grids by thirds, spirals, SURROUND VIEW and DESQUEEZE are not built (X100T_M87_FUTURE_FEATURES.md). LINE proves the drawing route they would use.

| # | Question | Class |
|---|---|---|
| 45 | BLACK still correct? | VERIFIED (emulator; LCD and EVF) |
| 46 | LINE native? | DEVELOPMENT-ONLY (an option; works on LCD and EVF) |
| 47 | SEMI-TRANSPARENT native? | DEVELOPMENT-ONLY (an option; works on LCD and EVF) |
| 48 | Saved geometry preserved in every style? | DEVELOPMENT-ONLY (experimental build 12; files identical in every style) |
| 49 | EVF qualified? | DEVELOPMENT-ONLY (the electronic view, on experimental build 12) |
| 50 | OVF unverified? | UNEXERCISED (yes, unverified; not modeled) |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

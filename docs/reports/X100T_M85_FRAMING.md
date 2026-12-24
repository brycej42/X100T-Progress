# X100T M85 — B-15 native framing for the added IMAGE SIZE ratios

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. **The live-view boundary for the six added ratios is reproduced in the emulator on the LCD and the EVF
(VERIFIED (emulator): geometry), opt-in (`X100T_FRAMING=1`).** The default image is unchanged (306,428 B). The framing
image is 306,988 B (20,692 B headroom; plan `reports/m85-prov/plan-m85-framing`, plan blob 505281c3). **OVF: no claim.** The saved JPEG pipeline is unchanged.

## 1. Display path (static, verified against the bytes)

Each frame, stock's live-view composer FUN_013113b0 builds a layer descriptor on its stack and calls FUN_012054e4 (BL at
0x13117a0, word 0xebfbcf4f). Descriptor layout:

| Offset | Field |
|---|---|
| +0x10 | top margin |
| +0x12 | bottom margin |
| +0x14 | left margin |
| +0x16 | right margin |
| +0x18 | H |
| +0x1c | W |
| +0x20 | x |
| +0x24 | y |

FUN_012054e4 publishes (x+left, y+top, W−left−right, H−top−bottom) at 0x178d79c. FUN_01204fd8 feeds it to the scanout
clip each frame (FUN_00964294, shadow 0xc61554).

The descriptor comes from table 0x1469524: 3 windows × 7 aspects, 0x24 bytes per entry. The aspect index comes from
FUN_013110d8 (0x162d774), the window from FUN_013110a0 (0x162d7a8).

| Window | Entry |
|---|---|
| LCD 3:2 | (0, 0, 720, 480), no margins |
| EVF 3:2 | (0, 43, 1024, 682) |

**The clip is what changes. The source stays the full sensor view; the destination window is stock's.** The composer
adds its own adjustment (top 2, left/right +1 when 0x162d80e is 2), which the hook reproduces.

## 2. The change

`mod/x100t_framing.c` hooks that one BL (0x13117a0, `still_effects.FRAMING_SITES`). For an added ratio it writes the
margins of a stock-shaped descriptor, then calls the stock routine. It never touches the descriptor of a stock ratio,
an already-margined layer, or window 2.

* **Rounding:** the visible extent is rounded up; the cut is split floor-first, with the odd pixel at the bottom or
  right. This reproduces stock's own 16:9 entries on LCD and EVF and its 1:1 on the LCD (`test_m85_framing`, 13 tests).
* **Presentation mode: BLACK** (the clip). LINE, SEMI-TRANSPARENT and an OFF option are **not implemented**. OFF today
  means the build without `X100T_FRAMING`, i.e. stock.

## 3. LCD (approved emulator, calibrated chart)

`framing_chart.py` is a calibrated 720×480 scene: a 24/120-px grid, a crosshair, circles, colored corners, tick marks at
every ratio's crop lines and a 24-gray border. It is fed as the camera-side scene. Runs: `m85-fr-lcd` (framing) and
`m85-fr-lcd-stock`. Measurement: `framing_measure.py`, which aligns the saved JPEG into the presented frame (normalized
cross-correlation, scale 0.97–1.03, pixel aspect 0.99–1.01).

| Ratio | JPEG | Framing clip | JPEG / clip H | JPEG / clip V | Center (px) | Stock clip |
|---|---|---|---:|---:|---|---|
| 3:2 | 4896×3264 | (0,0,720,480) | 0.975 | 0.985 | −3.0, +0.3 | same |
| 16:9 | 4896×2760 | (0,37,720,405) | 0.980 | 0.992 | −3.2, +1.4 | same |
| 1:1 | 3264×3264 | (120,0,480,480) | 0.975 | 0.985 | −3.0, +0.3 | same |
| **65:24** | 4896×1808 | **(0,107,720,266)** | 0.980 | 0.980 | −3.2, +0.3 | (0,0,720,480) |
| **4:3** | 4352×3264 | **(40,0,640,480)** | 0.980 | 0.990 | −2.4, +0.6 | (0,0,720,480) |
| **5:4** | 4080×3264 | **(60,0,600,480)** | 0.985 | 0.985 | −2.5, +0.4 | (0,0,720,480) |
| **17:6** | 4896×1728 | **(0,112,720,255)** | 0.980 | 0.986 | −3.2, +1.3 | (0,0,720,480) |
| **2.35:1** | 4896×2080 | **(0,86,720,307)** | 0.975 | 0.981 | −3.0, +1.1 | (0,0,720,480) |
| **7:6** | 3808×3264 | **(80,0,560,480)** | 0.985 | 0.985 | −3.2, +0.4 | (0,0,720,480) |

**Visible versus JPEG:** for every added ratio, the JPEG covers 97.5–99.2% of the presented field in each axis, centered
within 3.2 px. That is the same band as stock's own 3:2, 16:9 and 1:1, so live view shows about 2% more than the JPEG,
as stock always does. The aspects agree (clip 2.707 vs JPEG 2.708 for 65:24; the largest gap is 2.345 vs 2.354 for
2.35:1). Pixel aspect is 0.99–1.00. No distortion was found. **The stock build shows the JPEG on only 52–87% of one
axis for the added ratios:** that is the defect, now corrected in the framing build.

**Sizes:** M and S 65:24 (3456×1280, 2496×920) give the same clip (0,107,720,266).

## 4. Clearing and transitions (LCD)

Clip after each step of `m85-fr-lcd` (scanout state):

| Transition | Clip |
|---|---|
| half-press | (0,107,720,266) |
| Q open | (0,107,720,266) |
| Q closed | (0,107,720,266) |
| DISP, four modes | (0,107,720,266) in the three live-view modes; the information-only screen has no video plane, as in stock |
| playback | the playback picture (0,0,720,480), as in stock |
| return to shooting | (0,107,720,266) |
| back to 3:2 | (0,0,720,480): cleared, nothing stale |
| back to 16:9 | stock's (0,37,720,405) |

**Power cycle:** `m85-fr-recall-b` booted from recall-a's saved memory. It kept L 65:24 (4896×1808 JPEG); the hook
narrowed 0x483 of 0x48b layers, with margins 107/107 and clip (0, 107, 720, 266).

**Experimental runtime (build 10), LCD at 65:24 (`m85-fe-controls`):**

* exposure compensation +1 and back, and AE-L: the band stays at rows 107–373;
* manual focus with a focus-ring step: the band stays, and the FOCUS CHECK / INSTANT AF hint, MF distance scale and
  exposure scale draw over the black bars;
* AF-S restores the plain band.

**AF and exposure indicators are preserved.** The approved emulator cannot drive the ADC-ladder controls (B-19); those
LCD attempts are preserved in `m59-experimental/m85/attempts/framing-lcd-adc-controls`.

## 5. EVF (experimental runtime, build 10, eye sensor EYE:1)

The approved emulator never presents the finder: it has no eye-sensor input
(`attempts/framing-evf-lever-no-eye`). Jobs `m85-fe-R` used `plan-m85-framing` (the proposed default with
`X100T_FRAMING=1`); jobs `m85-fe-R-stock` used the default plan. Live area is measured per screenshot
(`framing_evf.py measure`, `reports/m85-prov/framing/finder.json`).

| Ratio | Expected finder field | Measured live area | Stock build |
|---|---|---|---|
| 3:2 | (0,43,1024,682) | (3,46,1018,676) | — |
| 16:9 | (0,96,1024,576) | (3,96,1018,576) | — |
| 1:1 | (128,0,768,768) | (128,3,768,762) | — |
| **65:24** | (0,194,1024,379) | **(3,194,1018,379)** | (3,46,1018,676) |
| **4:3** | (57,43,910,682) | **(57,46,910,676)** | (3,46,1018,676) |
| **5:4** | (85,43,853,682) | **(85,47,853,674)** | — |
| **17:6** | (0,203,1024,362) | **(6,203,1012,362)** | — |
| **2.35:1** | (0,166,1024,436) | **(3,166,1018,436)** | — |
| **7:6** | (114,43,796,682) | **(114,46,796,676)** | — |

Every cut edge matches exactly. The 3–6 px inset at the uncut edges appears identically in stock 3:2, so it comes from
the chart's border and the threshold, not the clip.

* **View-mode switching:** the finder button cycles through a mode whose instance 0 shows only overlay graphics
  (49,33,926,615). The framing is restored when live view returns.
* **Capture:** the band holds through the shot and the eye leaving.

**Not measured on the EVF:** JPEG-to-field alignment. The JPEGs come from the same pipeline as the LCD runs.

## 6. OVF

**No claim.** OVF framing is optical; framebuffer evidence does not describe it.

## 7. Status

* **B-15 narrowed:** the added-ratio live-view boundary is reproduced in the emulator on LCD and EVF, opt-in.
* **Still open:** the framing guides (grids, golden ratio), SURROUND VIEW / DESQUEEZE, and the LINE / SEMI-TRANSPARENT
  modes.
* **Adoption as default is not proposed in M85.** The final regression qualifies the frozen default without the hook;
  the framing build is covered by `test_m85_framing` and the runs above.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

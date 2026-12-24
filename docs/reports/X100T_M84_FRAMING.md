# X100T M84 — Native framing (B-15)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. **Native LCD framing does not work. B-15 is narrowed to a precise hook point; NOT VERIFIED.** The opt-in
framing build hooks a routine that live view never calls. EVF framing is not verified. OVF: nothing is claimed; an
emulated framebuffer says nothing about the optical finder.

## 1. What was built

`mod/x100t_framing.c`: `x100t_framing_geometry` wraps stock FUN_01143320 at its 8 BL sites. It narrows mode 0, aspect
1 to a centered window for the selected added ratio. It is opt-in (`X100T_FRAMING=1`) and absent from every default
build; with framing the image is 306,732 B. `tests/test_m84_framing.py` passes 12 host tests:

* the table clips read from the image (0x13a46d0);
* the windows: LCD 65:24 (0,107,720,266), 17:6 (0,113,720,254), 2.35:1 (0,87,720,306), 4:3 (40,0,640,480), 5:4
  (60,0,600,480) and 7:6 (80,0,560,480), plus the finder equivalents;
* each window's shape within 1% of its JPEG.

## 2. Earliest divergence

Approved runner, framing build over the default, emulator sensor scene; `reports/custom-run/m84-fr-*`.

* **The hook is never reached.** The framing report counts 0 calls in LCD live view (m84-fr-lcd) and across finder
  lever presses (m84-fr-evf-6524-1, -6524-2, -76-1, rerun from live view). `CALLS:1143320` records nothing.
* **Stock still changes the clip.** Scanout main-plane clip per aspect (m84-fr-lcd and the M84 stock control
  m84-probe-b15-aspects):
  * 3:2 (0,0,720,480);
  * 16:9 (0,37,720,405);
  * 1:1 (120,0,480,480);
  * every added ratio (0,0,720,480), so the preview shows the full 3:2 frame.
* **The real chain**, found with WATCH and CALLS, read only:
  1. The scanout clip registers are the shadow at 0xc61554, plane 1 (stride 0x1a4 from 0xc613b0). FUN_00964294
     (0x9642f0, 0x9642fc) writes them every frame (m84-fr-watch).
  2. FUN_00964294 is reached only through FUN_0096af54. Every frame that call comes from FUN_01204fd8 (lr 0x1205010).
     FUN_01204fd8 copies the shadow rectangle at 0x178d79c when dirty bit 4 of 0x178d75c is set (m84-fr-calls).
  3. FUN_012054e4 writes 0x178d79c each frame (0x12055fc–0x1205624, m84-fr-watch2) from a layer descriptor built by
     the composer **FUN_013113b0**. The composer calls FUN_012054e4 from lr 0x13117a4, so the BL is at 0x13117a0.
  4. The composer takes the descriptor's geometry from its own tables:
     * 0x1469158 when DAT_0162d80c == 1;
     * 0x146944c for mode 3;
     * otherwise 0x146952c.

     The tables have 0x24-byte entries, 7 per mode, indexed by FUN_013110d8, the aspect index. Choosing L 16:9 moves
     the entry pointer from 0x146956c to 0x1469548 (m84-fr-calls2).
* **Classification:** wrong hook point. FUN_01143320's table (0x13a46d0) holds the same numbers, but live view does not
  use it. The M83 classification (INPUT STATE, the framing guideline item) only explained why stock draws no grid.

## 3. Remaining acceptance condition (precise)

1. Re-site the hook to the composer's BL at 0x13117a0, or to FUN_013110d8's result. Narrow the descriptor's clip
   fields (FUN_012054e4 param_1[4..9]) for added ratios.
2. Show that the scanout clip equals the windows in section 1 for each ratio on LCD and EVF.
3. Show that the saved JPEG equals the region shown.

Until then, framing stays opt-in and unqualified.

## 4. Other findings

* **Saved images:** the added-ratio JPEGs from m84-fr-lcd are correctly shaped:

  | Size | Dimensions |
  |---|---|
  | L 3:2 | 4896×3264 |
  | L 65:24 | 4896×1808 |
  | L 4:3 | 4352×3264 |
  | L 5:4 | 4080×3264 |
  | L 17:6 | 4896×1728 |
  | L 2.35:1 | 4896×2080 |
  | L 7:6 | 3808×3264 |
  | M 65:24 | 3456×1280 |
  | S 65:24 | 2496×920 |

  The preview does not match: it shows the uncropped 3:2 frame, so it shows more than is saved.
* **Clearing:** returning to L 3:2 and then L 16:9 restores stock clips (0,0,720,480) and (0,37,720,405).
* **No interference:** the half press, Q menu and four DISP presses left the clip and the run intact.
* **Options:** OFF / LINE / BLACK SURROUND / SEMI-TRANSPARENT need drawing primitives in the overlay-resident packets
  (kind 5 rectangles, opacity +0x3c), which are not resident with the mod. These options are DEFERRED; BLACK SURROUND
  through the clip is the only primitive-free option.
* **Inputs:** the VIEW MODE button (EVF_LCD) has no checked body input in this emulator, so it was refused (preserved
  attempt). The finder runs used the EVF/OVF lever (EVF_OVF).
* **References:** a private upstream change (X-E2S aspect mask) and a private upstream change (stock display collector: items are boxes cut to their clip
  rectangle) were used as reference only. No X-E2S or X70 geometry was copied.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

# X100T M83 — SMOOTH SKIN portraits (Track D)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-17. Classification: **PARTIAL (emulator, procedural fixtures)**. No photograph of a person was used. No
licensed portrait was downloaded: a download needs explicit approval, which this milestone did not ask for. The
fixtures are generated from numbers, so their provenance and license are this project's. Real skin and real optics
are UNEXERCISED.

## 1. Fixtures (`reports/m83_tools/portraits.py planes`)

* Five planes in the still seam's packed Y0 Y1 Cb Cr layout, 4,896 × 3,264, injected with `--host-plane`; the L 3:2
  FINE JPEG maps 1:1 onto them.
* **Six faces per plane**, one per skin tone, light to deep: (Y, Cb, Cr) = (205,116,146), (180,112,150),
  (155,110,154), (125,112,152), (95,116,148), (65,120,142).
* **Regions per face:** cheek (pore texture, blurred noise SD 6), eyes (sclera, iris, pupil), hair (dark 1–2 px
  strands), clothing (saturated woven check), a skin-colored wood object, background, and the hard silhouette edge.
* **Planes:** neutral, warm (Cb −6, Cr +8), cool (Cb +8, Cr −6), under (luma × 0.5), over (luma × 1.6).

| Plane | SHA-256 prefix |
|---|---|
| neutral | 2bc9daa636cf |
| warm | c410d6e08b7a |
| cool | d8aa0ef74ad1 |
| under | 5c8e9ea84747 |
| over | 4b96a682bc2c |

Layout: `reports/m83-prov/portraits/layout.json`.

## 2. Runs

* 15 native runs `m83-pt-<plane>-<off|weak|strong>`: image 320,700 B, the frozen M83 source.
* SMOOTH SKIN is chosen through the native CREATIVE menu (`smooth_skin(value, CREATIVE_ROW_NO_LIBRARY)`), after
  IMAGE QUALITY FINE.
* All 15 exited 0. The first batch set FILMROW after SHOOTING 6, where the menu cannot reach it, and failed with
  "Film row not reached". It is kept in `m59-experimental/m83/attempts/pt-order-1`.

## 3. Measurements (`portraits.py measure`, `reports/m83-prov/portraits/measure.json`)

Texture is the luma standard deviation in each region after removing its local mean. Ratios are against OFF.

| Plane | Cheek WEAK | Cheek STRONG | Eye STRONG | Hair STRONG | Clothing STRONG | Object STRONG | Background STRONG |
|---|---|---|---|---|---|---|---|
| neutral | 0.92–0.95 | 0.84–0.90 | 0.99–1.00 | 0.97 | 0.98 | 0.90 | 0.81–0.82 |
| warm | 0.92–0.95 | 0.84–0.90 | 0.99–1.00 | 0.97 | 0.98 | 0.90 | 0.81–0.82 |
| cool | 0.92–0.96 | 0.84–0.90 | 0.99–1.00 | 0.97 | 0.98 | 0.90 | 0.81–0.82 |
| under (luma × 0.5) | 0.96–0.98 | 0.90–0.92 | 0.97–0.98 | 0.93 | 0.92 | 0.81–0.82 | 0.87–0.88 |
| over (luma × 1.6) | see below | | 0.99–1.00 | 0.99 | 1.00 | — | — |

* **Tone and color are preserved.** The largest cheek mean shift, STRONG against OFF, is 0.04 code values in Y, Cb or
  Cr, over all planes and faces.
* **Edges are preserved.** The silhouette step changes by at most 0.08 (for example −1.65 → −1.69).
* **Fine detail is preserved.** Eyes, hair strands and the woven clothing keep 97–100 % of their texture (92–98 % in
  the under-exposed plane).
* **Not skin-selective.** The warm and cool planes give the same texture ratios as neutral, with only their chroma
  means shifted. The skin-colored wood object loses about as much texture as a cheek, and the neutral grey
  background loses more (0.81). SMOOTH SKIN reduces low-amplitude luma texture wherever it is; it does not key on
  skin hue. A skin mask, if wanted, is new work for M84.
* **Over-exposure:** several cheeks clip (texture SD 0.07–0.5 at OFF). Their ratios are noise (0.63–15) and are not
  used. The unclipped deep tones behave as neutral.

## 4. Integrations exercised

* SMOOTH SKIN OFF, WEAK, STRONG through the native menu: VERIFIED in these 15 runs.
* With VIGNETTE STRONG and every other effect (M82's every-effect drive, SMOOTH SKIN STRONG), and stack depth:
  X100T_M83_STACK_MARGIN.md.
* Recipes carrying `smooth_skin` and its independence from VIGNETTE: host tests (`tests/test_m83_partial_recipes.py`).
  Native recipe apply and save with SMOOTH SKIN were verified in M82 (X100T_M82_SMOOTH_SKIN.md).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

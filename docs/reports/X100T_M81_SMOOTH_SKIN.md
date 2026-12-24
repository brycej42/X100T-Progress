# X100T M81 — SMOOTH SKIN (development builds only)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15/16. Approved emulator and runner, native keys, host plane written before the seam. No camera.

**Classification: DEVELOPMENT-ONLY.** The engine runs inside the still pass and its photographic effect matches upstream's model within JPEG limits. There is no menu row or stored setting, it is not in the default image, and the walkthrough requirement is not met.

## 1. Integration

* **Engine, unchanged:** Christopher Rudmin's `lib/smooth-skin` from upstream a private upstream change, revision `d41ebb72`, copied byte for byte to `adapted/upstream-m81/smooth-skin/`: `smooth_skin.c` `6aed4ce9…afc1`, `smooth_skin_row.S` `560416f5…9c`, `include/x70_smooth_skin.h` `4ab95301…e359` (SHA-256 of `git show`), and `tests/smooth_skin_model.py` (bit-exact numpy model). Taylor's engines are untouched.
* **Pass** (`mod/x100t_still_effects.c`, `smooth_skin()`, only with `-DX100T_SMOOTH_SKIN_LEVEL`): one core, the saved window in one `x70_smooth_skin_apply` call. The 95,240 B `struct x70_smooth_skin_scratch` comes from the pass lease and is given back; there is no new image buffer and nothing in 0x004D0000–0x00600000 beyond the code. Order: after VIGNETTE and before grain in the default order, and before grain in the grain-first order, as upstream (still pass order 180). Without a lease (RAW CONVERSION) it is skipped, as HALATION and CLARITY are. Report `x100t_fx_skin`: status, level, window, applied count.
* **Build switch:** `X100T_SMOOTH_SKIN_LEVEL=1` (WEAK) or `2` (STRONG) in `still_effects.py` adds the define and the two engine sources. Unset, none of it is built: `reports/m81_tools/skin_build_check.py` compiles `x100t_still_effects.c` as the default build does and the pre-M81 copy with the same command, and their code is identical (7,768 B).
* **Cost:** code 320,348 B with STRONG against 314,604 B default (+5,744 B; 7,332 B headroom left). Pass time on 4896×3264: +420 M emulated instructions (226 M → 646 M); at 65:24 +231 M (area-proportional).

## 2. Photographic validation (`reports/m81-prov/skin/measure-m81-skin.json`)

Host plane `reports/m81-prov/skin/plane-skin.bin` (skin chroma Cb 110, Cr 152): three fields of fine luma texture (sd 3, 6, 12), a hard-edged dark block, 2 px line pairs and a gradient. Runs `m81-skin-{off,weak,strong}`, FINE.

| | OFF | WEAK | STRONG | model WEAK / STRONG |
|---|---|---|---|---|
| texture sd, field 0 (sd 3) | 3.167 | 2.870 | 2.571 | 2.604 / 2.273 (input 2.929) |
| field 1 (sd 6) | 5.966 | 5.637 | 5.119 | 5.505 / 4.971 (5.842) |
| field 2 (sd 12) | 11.739 | 11.556 | 10.935 | 11.495 / 10.869 (11.678) |
| edge step (dark block) | 123.05 | 123.06 | 123.00 | 123.11 / 123.05 |
| line-pair amplitude | 176.17 | 176.17 | 176.17 | 170 / 170 |
| chroma vs OFF (max abs) | — | 0 | 0 | unchanged by design |
| PSNR, fields 0–1, vs model STRONG | 37.21 | 37.65 | **38.15** | |

* The texture removed tracks the model: STRONG/OFF ratios on the camera JPEG 0.81, 0.86, 0.93 against the model's 0.78, 0.85, 0.93; WEAK lies between.
* Edges and fine line pairs are kept; chroma is untouched.
* JPEG itself smooths noise, so OFF already sits slightly toward the smoothed models. The texture ratio, not absolute PSNR, discriminates the levels. A bit-exact check of the ARM output is not possible through JPEG and was not run on a plane dump.
* L 65:24 STRONG (`m81-skin-l6524-strong`): status 0, level 2, window 4896×1808, one pass.

## 3. Not done

Menu row and native walkthrough of OFF/WEAK/STRONG; a stored setting (FX_LIMITS has 23 entries, no free slot without a format change); recipe keys; natural-portrait validation; RAW CONVERSION (skipped by design); two-core banding.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

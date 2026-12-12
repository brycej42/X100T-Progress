# X100T M66: extended HIGHLIGHT and SHADOW tone

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-06. Track B (evidence-gated). **Status: not implemented. The stock contract for a half step is not established.**

## 1. The target

FujiMod's TONE page (read only, `reports/m66-prov/fujimod-manual-notes.md`):
- HIGHLIGHT TONE and SHADOW TONE also take −1.5, −0.5, +0.5 and +1.5, beside stock's −2..+2;
- these values appear in the SHOOTING MENU, Q, custom settings, recipes and RAW CONVERSION.

The brief names no upstream implementation for tone; nothing upstream was used.

M48 (`X100T_M48_EXTENDED_SETTINGS.md`) already found the following:
- half steps through stock's tone registers were shown only at H+0.5 on PROVIA;
- the register words depend on the film and on the other tone control;
- no stock or other established reference exists beyond ±2.

## 2. What M66 established on the X100T (static analysis of firmware 1.11, `8c84b29e…`)

| Item | Address | Finding |
|---|---|---|
| HIGHLIGHT setting | 0x1a6 | recipe key `highlight` (`x100t_fx_recipes.c` stock key table) |
| SHADOW setting | 0x1a7 | recipe key `shadow` |
| Imaging cache | 0x107df0c, case r0 = 0x50 (0x107e100) | on a change of 0x1a6, reads the setting through 0x8a092c and stores it at 0x152f3f4; for 0x1a7, at 0x152f420 |
| The same cache | 0x107e100 | also holds 0x16c WB (0x152f428), 0x16d kelvin (0x152f444), 0x16e NR (0x152f424), 0x193 film (0x152f454), 0x199 DR (0x152f3ec), 0x1a4 color (0x152f3e8), 0x1a5 sharpness (0x152f3fc), and 0x1ce |

This is the apply path the M65 framing note called "event 0x50" (see `X100T_M66_HANDOFF.md`, Track E).
- The cache holds each tone setting as an index.
- A half step needs one of two things: tone curves at that index, or a consumer that interpolates. Neither was traced.
- The consumer of 0x152f3f4 and 0x152f420 is the next step.

## 3. Why nothing was built

A ±0.5 value written into the index would select a neighboring curve, or none. That is not the tone FujiMod defines, and the brief forbids inventing a contract.

**Next:**
1. Watch reads of 0x152f3f4 and 0x152f420 during a development, in the experimental emulator.
2. Find the curve table those reads index.
3. Decide between generating half-step curves and interpolating between neighbors. Measure the result against stock's ±1 and ±2 development on the reference scene.

The brief requires measured tone curves on grayscale ramps, shadow and highlight detail, skin, saturated colors and the stock, added and monochrome films. It also forbids treating menu labels as evidence of finer tonal resolution. None of that can be met before the consumer is known.

Inventory: "Extended tone and color steps" stays NOT IMPLEMENTED. Its note now records §2.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

# X100T M64: native MONOCHROMATIC COLOR

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160. MONOCHROMATIC COLOR's toning is Taylor Chapman's tone effects, adapted locally.*

2026-12-06. **Status: IMPLEMENTED AND VERIFIED (approved emulator, native input, captured photographs).** Classification: **native camera feature, emulator-verified**. Not verified on a camera.

## 1. What the user sees

- **Place:** SHOOTING MENU 6 > CREATIVE EFFECTS > MONOCHROMATIC COLOR, the fourth row (after FILM BORDERS, NEGATIVE and DATE STAMP). It opens a page, as FILM BORDERS and DATE STAMP do.
- **Rows:** WARM-COOL and MAGENTA-GREEN, each a list of 19 values, −9 first, 0 default. Values are drawn right-aligned at stock's value edge (labels ±6…±9 measured in M64: `reports/m64-prov/extents/`).
- **Icon:** an original ring with its left half filled (`adapted/x100t/icons/mono_color_icon.py`, `mono-color.gvff`).
- **Films:** applied to MONOCHROME (7), its Ye, R and G filters (9, 8, 10) and the four ACROS films (20–23). Every other film, SEPIA included, is left unchanged.
- **Difference from FujiMod's manual:** the manual grays the row for other films. Here the row stays available and simply has no effect on them; graying was not implemented.
- **RAW:** the RAF is not changed (the pass runs on the developed JPEG plane only).

## 2. Engine (`mod/x100t_mono_color.c`)

**Origin:** adapted from Taylor Chapman's `lib/tone-effects/tone_fx.c` (the private upstream repository origin/main `<private rev>`, blob `b3b20be3`), its MONOCHROMATIC COLOR stage only, under the local adaptation permission (`X100T_ADAPTATION_LEDGER.md`, M64). HIGHLIGHT ROLLOFF, SPLIT TONING and VIGNETTE are not taken.

**Arithmetic, unchanged from upstream:**
- Per step at full weight, in sixteenths of a code value: WC_B −19, WC_R +16, MG_B −14, MG_R −18. WC + is warm (Cb down, Cr up); MG + is green (both down).
- Weight by the pair's mean luma m: `p = m(255−m)·4/255`, `w = p(512−p) >> 8` (a broad midtone bell), then a taper over 16 lumas at black and white, so both stay neutral.
- Offsets rounded as `(q12 + 2048) >> 12`, clamped to ±127; at +9 the midtone offset is Cb −11, Cr +9.
- Per Y0 Y1 Cb Cr pair: `Cb += cb[m]`, `Cr += cr[m]`, saturated; Y0 and Y1 are never written.

**Integration:**
- A 512-byte offset table (`.bss`), rebuilt only when the setting changes. No image buffer: the pass works in place on the developed plane, over `saved_window()` (the encoded crop).
- (0, 0) builds nothing and runs nothing.
- Order in the still pass: clarity → chrome/grain → halation → light leaks → **MONOCHROMATIC COLOR** → FILM BORDERS → NEGATIVE → DATE STAMP. So frames and the stamp are drawn untoned, and NEGATIVE inverts the toned picture.
- Report: `x100t_fx_mono[4]` (pairs written, film, steps, passes).

**Host evidence (`tests/test_m64_mono_color.py`, 56 tests):**
- `tests/host/mono_host.c` compiles our C together with upstream's `tone_fx.c` (read by blob from Jake's checkout into the ignored `reports/mono-host/upstream`).
- For all 361 settings, our output equals upstream's `x70_tone_pairs` word for word over every (Y0, Y1) pair with neutral chroma, every luma with each extreme chroma corner and 20,000 random words.
- Also tested: neutral and out-of-range settings refuse; directions; RGB gamut; the window only and chroma only are written; bad windows are refused.

## 3. Storage

- **Settings format 3:** values 18 (WARM-COOL) and 19 (MAGENTA-GREEN) at settings 0x3fe and 0x3ff, the last two free IDs of 0x3e0–0x3ff. Stored as CLARITY is: 0; 1–9 for +1…+9; 10–18 for −1…−9. Limit 19 each. Files written by M57–M63 builds hold 0 (neutral) there: format 3 carries 32 values per set, every file starts zeroed (`clear_file`), and earlier builds keep values past their own count unchanged. A value out of range rejects the whole record (`accept`, −2), so an invalid setting is never loaded.
- **C1–C7:** each set holds both values (stock custom slots save and recall them with the rest).
- **Recipes:** one key, `monochromatic_color`, with upstream's tone-text grammar restricted to WC and MG:
  - case-insensitive;
  - the words highlight, split, toning, monochromatic, color, colour, tone and effects are ignored;
  - one-digit signed numbers; at most 40 characters.
- **Canonical output:** "WC +2 MG -1", "WC 0 MG +9", or "" when both are 0.
- **Refusals:** a recipe with any other text, or a non-string value, is refused whole. A recipe without the key is neutral.
- **Recipe struct:** 50 bytes (was 48); the C1–C7 recipe block is 0x160 bytes.
- **Host editor:** `src/x100t_dev/recipe_editor.py` lists the 361 canonical texts and refuses others.

## 4. Results on captured photographs

**95 of 95 checks pass** (`reports/m64_tools/mono_check.py`, giving `reports/m64-prov/mono-check.txt` and `.json`). The 59 runs of `mono_jobs.py`, the cold boot `m64-m-keep-b` and two final-build reruns, each a full boot of the approved emulator with `--native` and native keys.

| Area | Result |
|---|---|
| Neutral | (0, 0) and set-then-back-to-0 are pixel-identical to the untoned shot; no pass runs |
| Engine on the camera | the table the camera built for (+5, −3) equals the host harness's |
| Films toned | ACROS (chart and scene), ACROS Ye, R and G (21–23), MONOCHROME and its filters (7–10): one pass each, steps (+5, −3), Cr raised and Cb lowered at mid luma, **decoded Y identical** to the untoned twin (same quantization tables) |
| Films left alone | SEPIA (5) and PROVIA (0): pixel-identical, no pass |
| Directions at ±9 | WC +9: Cb −, Cr +; WC −9: Cb +, Cr −; MG +9: both −; MG −9: both + |
| Every image size | sizes 0–8: the pairs written cover exactly the saved picture (4896×3264 down to 1664×1664) |
| RAW+JPEG | L 3:2 and S 1:1: the RAF CFA data is identical, the JPEG toned |
| With other effects | every effect on: toned. FILM BORDERS: the frame's ink keeps its chroma (shift −0.36, +0.71) while the picture beside it is toned (−2.99, +7.98). NEGATIVE: the shift is inverted (Cb +1.31, Cr −4.69) |
| Persistence | a recipe with "WC +5 MG -3", C1 recalled after the setting went back to 0, and the kept card booted cold are each pixel-identical to the toned shot. FILM EFFECTS RESET is identical to untoned. "WC +12" is refused while the valid recipe loads. SAVE CURRENT SETTINGS writes `"monochromatic_color": "WC +5 MG -3"` |
| Final build | with UPDATE RECIPE linked (image 302,700 bytes), the untoned and toned ACROS shots are pixel-identical to the earlier build's, with the same pass counters and table |

**Midtone shift on the chart at (+5, −3):** Cb −2.96, Cr +7.99 (7,990,272 pairs, 2448×3264 at full size).

## 5. Memory

- Mod image 294,796 bytes with MONOCHROMATIC COLOR alone (M63: 292,116; +2,680, including the 512-byte table); 302,700 with UPDATE RECIPE as well, headroom 24,980 of 327,680 (`X100T_M64_MEMORY_ACCOUNTING.md`).
- Mod state 48,456 of 65,536, unchanged: the two values use existing words of the 32-word values block.
- No new image buffer, no spill, no new guest region.

## 6. Not done

- The row is not grayed for color films.
- No physical camera run.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

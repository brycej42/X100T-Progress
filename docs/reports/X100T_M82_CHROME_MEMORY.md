# X100T M82 — Color Chrome memory and RAW CONVERSION

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16. Classification: Chrome RAW CONVERSION **VERIFIED (emulator, experimental build 4, M82 plan)**; tables
optimization **not applied**.

## Tables

- `static struct x70_chrome_tables tables` (`mod/x100t_chrome_pass.c`) is 50,372 B in BSS, the same size as M81.
- `x70_chrome_prepare` (`adapted/taylor/color-chrome/color_chrome.c`) rebuilds it from the law constants
  (`x70_color_chrome_law.generated.h`, 2,147 B of source) at the start of each pass: gates, shapes, profiles and the
  atan table (65 entries, rodata).
- A lossless reconstruction is therefore possible in principle. The same function, given the same configuration,
  rebuilds identical tables. But the buffer must still exist while the rows are processed, and a RAW CONVERSION pass
  has no lease (M66–M68). Moving the tables into a lease removes no resident memory for conversions. It would need a
  new memory contract, which M82 has not established.
- Decision: **the tables stay as they are.** No relocation, compression or reduction. Memory moved elsewhere is not
  counted as eliminated.

## M66/M68 Chrome RAW CONVERSION workflows, rerun on the M82 image

- Tool: `reports/m82_tools/chrome_conv.py` → `reports/m82-prov/chrome/conv.json`.
- Runner: `m59-experimental/m60/qual82c` (M68's runner and film scene). Plan: `reports/m82-prov/plan-m82`, built by
  M63's unchanged `install_plan.py` from the M82 default image (320,412 B, 136 rows, 12 hooks).
- Input: the scene RAF of `m52-c-raw-l32`, developed AS SHOT, with M68's steps unchanged plus one read of the SMOOTH
  SKIN report.

| Run | Settings | Result |
|---|---|---|
| m82-cc-off | none | developed JPEG pixels identical to M68's m68-r-off; one pass; no lease |
| m82-cc-chrome-weak | COLOR CHROME WEAK | pixels identical to m68-r-chrome-weak; chrome_pairs 5,212,814 |
| m82-cc-chrome-strong | COLOR CHROME STRONG | pixels identical to m68-r-chrome-strong; chrome_pairs 5,212,814 |
| m82-cc-skin-strong | SMOOTH SKIN STRONG | report status 6 (conversion: not applied), level 2; no lease; pixels identical to m82-cc-off |
| m82-cc-chrome-skin | COLOR CHROME STRONG + SMOOTH SKIN STRONG | status 6; pixels identical to m82-cc-chrome-strong |

None of the runs ended in supply-off, and each finished with the converted JPEG stored.

## Optimization status

- Thumb-2 for the four size-optimized files saves 14,144 B of image (X100T_M82_THUMB2_OPTIMIZATION.md). That is
  code, not the Chrome tables, and it does not change the 50,372 B.
- Chrome table optimization: not applied, for the reasons above.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

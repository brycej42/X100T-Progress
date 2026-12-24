# X100T M87 — Smaller code with -Oz: qualified and adopted

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23 and 24. **Adopted.** `-Oz` builds seven files that never touch a pixel for size. It is on in the proposed default
(`X100T_OZ_COLD=0` turns it off). M84, M85 and M86 deferred it only because it had not had a full regression of its own. M87 ran **the complete final
regression on the -Oz image** (X100T_M87_FINAL_REGRESSION.md).

## 1. The four images

| Image | Bytes | Free of 327,680 |
|---|---:|---:|
| A. M86's default | 307,576 | 20,104 |
| B. A + -Oz | 304,820 | 22,860 |
| C. M87's features, without -Oz | 314,477 | 13,203 |
| **D. C + -Oz, the proposed default** | **311,529** | **16,151** |
| D + FILM ROLL and FRAMING STYLE (options) | 317,456 | 10,224 |

`-Oz` saves 2,756 bytes on M86's image and 2,948 on M87's. A is byte-identical to M86's sealed image, so it is a true control.

## 2. The same photos and menus on all four

Experimental build 12, the same steps on each image:

| Workflow | A and B | C and D |
|---|---|---|
| One photo, every effect but SMOOTH SKIN | identical file | identical file |
| The same with SMOOTH SKIN STRONG | identical file | identical file |
| 7:6 photo, playback, menu, Q menu, second photo | both files identical | both files identical |
| Task 27 stack | 1,744 and 1,744 bytes | 1,760 and 1,760 bytes |
| Passes begun and ended | equal | equal |

"Identical" is every byte but the clock second in Exif. The phone, conversion, bracket, name and framing tests of M87 all ran on -Oz images.

## 3. Code audit

`reports/m87_tools/interworking_audit.py` read the linked image: 239 Thumb functions, 17 linker thunks, 82 crossings between ARM and Thumb code, 75 stored
function addresses, 52 installer symbols, stack alignment, saved registers and relocations. **0 defects**, also with FILM ROLL and FRAMING STYLE built in (118 crossings).

## 4. What stays at normal optimization

Every file that computes pixels: film, grain, HALATION, CLARITY, VIGNETTE, SMOOTH SKIN, borders, date stamp. Those files are unchanged by this switch.

| # | Question | Class |
|---|---|---|
| 60 | Did -Oz complete a full regression? | VERIFIED (emulator and host; X100T_M87_FINAL_REGRESSION.md) |
| 61 | Was -Oz adopted? | VERIFIED (yes, in the proposed default) |
| 62 | Final image size | VERIFIED (311,529 bytes) |
| 63 | Allocation left | VERIFIED (16,151 bytes) |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

# X100T M75: IMAGE SIZE aspect ratios — the 18-choice matrix

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. Experimental build 4, emulator only, plan-size5. **Status: all 18 choices are selectable through the native IMAGE SIZE picker. Each encodes at the size its footer states, with Exif equal to the encoded size.** No choice is restricted or substituted.

## Matrix

Footer readings come from `m75-p-list`: native cursor movement over every row, with screenshots `s04`-`s43`.

| Choice | Key | Encoded JPEG | Actual ratio | Footer (MP) | Frames shown | Run |
|---|---|---|---|---|---|---|
| L 3:2 | 1 | 4896×3264 | 1.5000 | 4896X3264 (16M) | 883 | m75-r-a-L3x2, m75-p-raw-L32 |
| L 16:9 | 2 | 4896×2760 | 1.7739 | 4896X2760 (14M) | 1042 | m75-r-a-L16x9, m75-p-switch |
| L 1:1 | 3 | 3264×3264 | 1.0000 | 3264X3264 (11M) | 1321 | m75-r-a-L1x1, m75-p-switch |
| M 3:2 | 5 | 3456×2304 | 1.5000 | 3456X2304 (8M) | 1756 | m75-r-a-M3x2 |
| M 16:9 | 6 | 3456×1944 | 1.7778 | 3456X1944 (7M) | 2077 | m75-s-M16x9 |
| M 1:1 | 7 | 2304×2304 | 1.0000 | 2304X2304 (5M) | 2617 | m75-s-M1x1 |
| S 3:2 | 9 | 2496×1664 | 1.5000 | 2496X1664 (4M) | 3313 | m75-r-a-S3x2 |
| S 16:9 | 10 | 2496×1408 | 1.7727 | 2496X1408 (4M) | 3849 | m75-s-S16x9 |
| S 1:1 | 11 | 1664×1664 | 1.0000 | 1664X1664 (3M) | 4847 | m75-s-S1x1 |
| **L 65:24** | 13 | 4896×1808 | 2.7080 | 4896X1808 (9M) | 883 † | m75-n2-L65x24, m75-p-* |
| **L 4:3** | 14 | 4352×3264 | 1.3333 | 4352X3264 (14M) | 883 † | m75-n2-L4x3, m75-p-raw-L43 |
| **L 5:4** | 15 | 4080×3264 | 1.2500 | 4080X3264 (13M) | 883 † | m75-n2-L5x4, m75-p-raw-L54 |
| **M 65:24** | 16 | 3456×1280 | 2.7000 | 3456X1280 (4M) | 1756 † | m75-n2-M65x24 |
| **M 4:3** | 17 | 3072×2304 | 1.3333 | 3072X2304 (7M) | 1756 † | m75-n2-M4x3 |
| **M 5:4** | 18 | 2880×2304 | 1.2500 | 2880X2304 (7M) | 1756 † | m75-p-M54, m75-p-raw-M54 |
| **S 65:24** | 19 | 2496×920 | 2.7130 | 2496X920 (2M) | 3313 † | m75-n2-S65x24, m75-p-raw-S6524 |
| **S 4:3** | 20 | 2224×1664 | 1.3365 | 2224X1664 (4M) | 3313 † | m75-p-S43, m75-p-raw-S43 |
| **S 5:4** | 21 | 2080×1664 | 1.2500 | 2080X1664 (3M) | 3313 † | m75-n2-S5x4 |

65:24 is 2.70833. The panoramic sizes are kept as 4896×1808, 3456×1280 and 2496×920; their actual ratios are 2.7080, 2.7000 and 2.7130, set by the 16/8 alignment. S 4:3 is 2224 = 1664 × 4/3 (2218.7) rounded to the nearest multiple of 16. No extra resampling is applied: each crop is a window of the stock 3:2 encode (`X100T_M75_GEOMETRY_VALIDATION.md`).

## † Frames remaining

**Where the frame figure comes from (0x19e7628, traced):**
- The routine reads the cursor key's translated value for setting 0x184 (IMAGE SIZE), the quality word `ui+0x5c` and setting 0x188.
- It indexes a per-format table at 0x1390fb4 by (0x188 value) + 4 × (quality + 2 × size value).
- It returns the entry `[*(0xc5de98)] + (table + 2) × 4`, a count stock computes per stock format.

**Why the added choices show their size's 3:2 figure:** the table has no entries for the added formats, and each added key resolves to its size's 3:2 entry (observed: the figures are identical in `m75-p-list`; the translation step through 0x8a1600 was not traced further).

**What M75 does not do:** compute an area-ratio estimate. That would be an invented figure, not the camera's native capacity calculation. The shown frame count is therefore conservative: an added crop encodes fewer pixels than its 3:2 source.

**What remains open:** tracing how stock fills the `0xc5de98` array (from free card space and a per-format average size) is the remaining work if an exact native figure is wanted.

## Footer dimensions

**Mechanism:**
- 0x19e794c dispatches setting 0x184 to 0x19e769c.
- That routine reads the live size and aspect words (`*(0xc9671c)` = `ui_input_settings` 0xca2704, read in `m75-p-list`) and picks the width and height.
- It joins at 0x19e7928 for the megapixel figure and the formatter.

**The M75 hook:** the join's first word is replaced by a branch to `x100t_footer_entry`. For an added key at a 3:2 size, it returns that key's crop; every other key keeps stock's values.

**Verification:** the 18 footers above were read from the screenshots.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

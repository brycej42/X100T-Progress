# X100T M87 — Reduced phone copies keep every ratio (B-29)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23. **Result: VERIFIED (emulator).** B-29 is resolved in the proposed default image. Experimental build 12, a virtual phone, loopback
only. No real phone and no real network were used.

## 1. The cause

Playback sorts a photo into one of three shapes when a reduced copy is made: 3:2, 16:9 or 1:1. Anything else is treated as **4:3** and
copied as 2048 × 1536, so the sides (or the top and bottom) of an added ratio were cut away.

| Part | Address (overlay 4b) |
|---|---|
| The shape test | 0x1d30bdc, class kept at context 0x193c220 + 0x1c |
| The size per class | switch 0x1d32068, table 0x1e951fc |

This is stock's own **phone** pathway. It is not the playback RESIZE menu, and the mod's earlier playback classifier is not on it.

## 2. The fix and the full matrix

`X100T_PHONE_COPY` (`mod/x100t_playback.c`, eight call sites, on by default) gives each added ratio its own size inside stock's 2048 × 1536
limit. Both sides are multiples of 16 or 8, as the encoder needs. Stock ratios take stock's path untouched.

| Ratio | L file | Copy before | Copy now | Largest ratio change, L M S | Whole field, worst of L M S | Before |
|---|---|---|---|---:|---:|---:|
| 3:2 | 4896 × 3264 | the same | **1776 × 1184** | 0.0% | 37 dB | — |
| 16:9 | 4896 × 2760 | the same | **2048 × 1152** | 0.3% | 36 dB | — |
| 1:1 | 3264 × 3264 | the same | **1664 × 1664** | 0.0% | 40 dB | — |
| 65:24 | 4896 × 1808 | 2048 × 1536 | **2032 × 752** | 0.4% | 30 dB | 22 dB |
| 4:3 | 4352 × 3264 | 2048 × 1536 | **2048 × 1536** | 0.2% | 31 dB | 34 dB |
| 5:4 | 4080 × 3264 | 2048 × 1536 | **1920 × 1536** | 0.0% | 32 dB | 23 dB |
| 17:6 | 4896 × 1728 | 2048 × 1536 | **2048 × 720** | 0.4% | 29 dB | 21 dB |
| 2.35:1 | 4896 × 2080 | 2048 × 1536 | **2048 × 872** | 0.2% | 30 dB | 22 dB |
| 7:6 | 3808 × 3264 | 2048 × 1536 | **1792 × 1536** | 0.3% | 32 dB | 22 dB |

* "Whole field" compares the received copy with the source photo scaled to the same size. 29 dB and more is the same picture after a
  second JPEG compression; the old copies scored 21 to 23 dB because they show another field.
* **No crop and no stretch.** The largest shape change is 0.4%, from rounding to encoder blocks. Stock's own 16:9 differs by 0.3%.
* Each copy's Exif size equals its real size, orientation is kept, and the thumbnail is stock's 160 × 120.
* A 1:1 S photo is already small enough: stock sends the file itself, byte for byte.
* ULTRAFINE 3:2 arrives as 1776 × 1184, whole field.

27 of 27 ratio and size combinations pass (`reports/m87-prov/phone/summary.json`).

## 3. Original files

With RESIZE IMAGE FOR SMARTPHONE off, 2.35:1 L, 7:6 L, 65:24 M and 5:4 S arrived **byte-identical**. M86 showed the same for a standard
file, every effect, ULTRAFINE, 65:24 and 17:6.

## 4. Several photos in one session

| Session | Result |
|---|---|
| 4:3, 17:6, 7:6 one after another | all three whole |
| 7:6 S, 65:24, 5:4 one after another | all three whole |
| First transfer cancelled, then 5:4 and 2.35:1 sent | both whole; the partial file is reported as an error |
| Back to shooting after each session | the next photo saves normally |

The **fourth** connection in one power-on fails, in stock without the mod as well (`five-stock`, `five-mod`): three pictures arrive in both,
and every byte of the three stock-ratio copies is equal except the clock second in Exif. So stock ratios are unchanged by the fix, and the
limit is not part of B-29.

## 5. Kept separate

| Path | State |
|---|---|
| Playback display, RESIZE and CROP | unchanged (M79 to M81) |
| PC AUTO SAVE | sends the file itself and never uses this routine. Not run in M87; in M86 six files arrived identical, with stock firmware sending |
| Print and image export | not run; the hooks are only on the phone copy |

## 6. The proposed default image

The same file built with -Oz, as in the final image:

| Photo | Copy | Whole field kept | Same as section 2, clock aside |
|---|---|---|---|
| 65:24 | 2032 × 752 | 36 dB | yes |
| 2.35:1 | 2048 × 872 | 37 dB | yes |
| 7:6 M | 1792 × 1536 | 33 dB | yes |
| 3:2 | 1776 × 1184 | 37 dB | yes |
| 4:3 with its RAF beside it | 2048 × 1536 | 34 dB | yes |

With RAW+JPEG on the card, the camera offers the JPEG and sends its reduced copy. The RAF is not offered.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

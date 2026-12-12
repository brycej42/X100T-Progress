# X100T M75: 65:24 panoramic capture

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. Experimental build 4, plan-size5, emulator only.

**Status: L, M and S 65:24 are native IMAGE SIZE choices:**
- each records a panoramic JPEG that is an exact centered band of the stock 3:2 frame;
- the Exif states the encoded size;
- the footer states the size;
- the choice survives a power cycle;
- the panoramic JPEGs play back.

The X100F panoramic project served only as an architectural reference: a ratio applied as an encoder crop. No code was copied.

## Sizes

| Choice | JPEG | Ratio | Band rows of the 3:2 frame | Identical to the 3:2 band |
|---|---|---|---|---|
| L 65:24 | 4896×1808 | 2.7080 | 728-2535 of 3264 | yes, every pixel (m75-n2-L65x24) |
| M 65:24 | 3456×1280 | 2.7000 | 512-1791 of 2304 | yes (m75-n2-M65x24) |
| S 65:24 | 2496×920 | 2.7130 | 372-1291 of 1664 | mean 0.48: the top is not a multiple of 8, so the MCUs fall differently |

## Native behavior verified (real menu input)

- **Selection:** SHOOTING MENU > IMAGE SIZE lists `L 65:24` after L 1:1, and the same for M and S. MENU/OK applies it, and the menu row shows the choice (plan-size2 `m75-n2-*`).
- **Footer:** `4896X1808 (9M)`, `3456X1280 (4M)`, `2496X 920 (2M)` (m75-p-list).
- **Repeated capture and playback:** m75-p-L6524-play.
- **Switching:** m75-p-switch. 65:24 changes to a stock 16:9 and then to 1:1, and the ratio word clears.
- **Cold boot:** m75-p-persist. The ratio is restored from FXSETS after stock power-off and power-on.
- **Multi-frame:** CONTINUOUS (m75-p-cl, 4/4) and FILM SIMULATION BKT (m75-p-fbkt, 3/3).
- **RAW+JPEG:** the RAW is untouched (`X100T_M75_RAW_JPEG_GEOMETRY.md`).
- **Q menu:** opening and leaving Q keeps 65:24 (m75-qn-keep). Turning the dial selects a stock choice (m75-qn-turn).

## Limits

- Live view and the LCD show the stock 3:2 view, with no 65:24 boundary (B-15, `X100T_M75_FRAMING_GUIDELINES.md`). OVF behavior was not examined.
- The remaining-frames figure is the size's 3:2 figure (B-16).
- Q shows `L 3:2` while 65:24 is active.
- Physical behavior is not verified (B-01).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

# X100T M55: FILM BORDERS and DATE STAMP status

*Definitions are FujiMod's (read only, M54). X100T research and development by Bryce Joles.*

2026-12-02. **Neither was started in M55.** The milestone put finishing LIGHT LEAKS as a usable camera feature first, as directed, and does not leave a second engine half-built.

## FILM BORDERS (deferred to M56)

**Definition (FujiMod):**
- BORDERS OFF, ON (default OFF);
- STYLE 35MM NEGATIVE, 35MM SLIDE, INSTANT, THIN BLACK, 35-TO-120 (default 35MM NEGATIVE);
- NEGATIVE OFF, ON (its own row, default OFF).

**Established for an X100T implementation:**
- **Plane geometry:** the still pass sees the full developed plane, 4896×3264, at every image size. The encoder keeps a centered window with the output's aspect, whose width and height are request `+0xa0`/`+0xa4` (M54 run `m54-p-*`). A border must be drawn inside that window, in place, so no second full-resolution buffer is needed. JPEG dimensions and RAW samples stay as they are.
- **Stage:** after LIGHT LEAKS and before the date stamp, so borders receive no grain, halation, clarity or leak.

**Menu capacity:**
- FILM EFFECTS now holds its seven rows (LIGHT LEAKS took the last free one).
- FILM BORDERS needs another place. A nested page inside LIGHT LEAKS would be wrong, and SHOOTING 6 has one free row. Choosing that is part of M56.

**Memory:** 14,076 bytes of image headroom remain. Edge printing needs glyphs; stock font resources would avoid new tables.

## DATE STAMP (deferred)

**Definition (FujiMod):**
- STAMP OFF, ON;
- STYLE ORANGE LED, WHITE, YELLOW;
- FORMAT 'YY MM DD, DD MM 'YY, MM DD 'YY, TIME;
- CORNER BOTTOM RIGHT, BOTTOM LEFT.

**Known:**
- stock's clock word `0xd6ce34` (seconds since 2000, M45);
- the saved window (above);
- its stage after borders.

**Not chosen:** glyph source, date conversion and placement scaling.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

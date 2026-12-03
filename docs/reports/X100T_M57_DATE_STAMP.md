# X100T M57: native DATE STAMP

*DATE STAMP's definition (rows, choices, recipe keys) is FujiMod's, read from its public manual and recipe schema only. The implementation is original to this project: no FujiMod or the private upstream repository code, font, art or table was read or used. X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

2026-12-02. Emulator evidence only. No camera.

## Settings

SHOOTING MENU 6 > CREATIVE EFFECTS > DATE STAMP: a native page (stock page architecture, stock fonts, MENU/OK opens, BACK and cancel leave), the second row after FILM BORDERS. The row and title icon is an original calendar sheet (`adapted/x100t/icons/date_stamp_icon.py` → `date-stamp.gvff`).

| Row | Choices | Default | Value (setting) | Recipe key and values |
|---|---|---|---|---|
| STAMP | OFF, ON | OFF | 13 (0x3ec) | `date_stamp`: off, on |
| STYLE | ORANGE LED, WHITE, YELLOW | ORANGE LED | 14 (0x3ed) | `date_stamp_style`: orange, white, yellow |
| FORMAT | 'YY MM DD, DD MM 'YY, MM DD 'YY, TIME | 'YY MM DD | 15 (0x3ee) | `date_stamp_format`: year_month_day, day_month_year, month_day_year, time |
| CORNER | BOTTOM RIGHT, BOTTOM LEFT | BOTTOM RIGHT | 16 (0x3ef) | `date_stamp_corner`: right, left |

Every value's text is right-aligned at stock's value edge from measured extents (`fx_value_extents.json`, each one cited to its run).

## Rendering (`mod/x100t_date_stamp.c`)

- **Clock:** stock's real-time clock word `0xd6ce34` (seconds since 2000-01-01, M45), read once when the still pass begins (`x100t_fx[FX_CLOCK]`). It is the camera's clock, the one stock writes into the photo's EXIF. The host's clock is never read: in the emulator the clock comes from the harness input `X100T_CLOCK_SECONDS_2000` (fixed per run).
- **Calendar:** years 2000–2099 (every fourth year leap, 2000 included). A clock outside that range draws **nothing**: a two-digit year would be ambiguous, and nothing is invented. The emulated board accepts boot clocks only before 2051-01-01 (`emulator/browser_factory.py`, 0x5fee6600), so 2050-12-31 is the latest emulator run; 2051–2100 are checked on the host only (attempts kept in `reports/m57-prov/attempts/rtc-limit/`).
- **Unset clock:** no stock "clock not set" flag was identified in this study. The stamp therefore shows exactly the date stock records in the JPEG's EXIF `DateTimeOriginal`, never a date of its own. The checks compare the two on every stamped shot. At the emulator's default boot clock (0), stock records 2000-01-01, and so does the stamp. This is a documented limit (see the handoff).
- **Text:** `'YY MM DD`, `DD MM 'YY`, `MM DD 'YY` (two digits each, zero-padded) or `HH:MM` (24-hour).
- **Digits:** original seven-segment shapes drawn as rectangles, procedurally. No font asset.
- **Size and placement:**
  - height 4 % of the picture area's shorter side (even), segment thickness 1/7 of that;
  - digit width 0.55 h, gap 0.22 h;
  - 5 % in from the bottom and from the chosen side of the **picture area**, which is the saved window less any film border (`x100t_film_borders_clear`).
- **Colors:** full-range BT.601, our values.
  - ORANGE LED: Y 150, Cb 60, Cr 203, with a glow of one segment thickness at alpha 80/256.
  - WHITE: 245/128/128.
  - YELLOW: 210/32/160.
- **Bounds:**
  - writes only inside the stamp's box, which must lie inside the picture area, or nothing is drawn;
  - even x (whole pixel pairs);
  - no extra buffer (the glyph rectangles are on the stack), no padding or out-of-window writes;
  - invalid settings (STAMP not 0 or 1, STYLE > 2, FORMAT > 3, CORNER > 1) draw nothing.
- **Deterministic:** the same clock and settings give the same bytes.

## Processing order

film (stock) → clarity → Color Chrome and grain → halation → light leaks → film borders → **date stamp** → encode.

- The stamp is drawn on the developed plane inside the saved window (`saved_window()`: the part the encoder keeps for the chosen size and aspect), **before** the encoder's crop and resize. So it scales with the output and the JPEG keeps its dimensions.
- It is drawn **after** grain, halation and leaks, so the digits take none of them.
- It is drawn after the frame, inside the frame's clear area, so it shows with every border style.
- **RAF:** the CFA is byte-identical with and without a stamp. The RAF's embedded preview **shows the stamp**: stock builds it by downscaling the developed picture, after the pass, and it differs from OFF only inside the stamp's scaled box (measured; M56's frames appear there the same way). The mod writes no preview code of its own.
- **Orientation:** the stamp is placed in sensor (landscape) pixels. The X100T records orientation in EXIF; pixels are never rotated. A portrait shot shows its stamp along the sensor's bottom edge, which is the photo's side once rotated for viewing.

## Bypass and cost

STAMP OFF returns before any work (`date_stamp()` in `x100t_still_effects.c`). The OFF JPEG is pixel-identical to M56's effects-off JPEG.

Emulated board instructions per shot (no physical-time claim): OFF 0.5 M; ORANGE LED 'YY MM DD 60.5 M; ORANGE LED TIME 30 M; WHITE 22 M; 35MM NEGATIVE + stamp 61 M; 35-TO-120 + stamp 44.5 M; every effect without and with TIME 1,779.5 M and 1,805 M. The ORANGE LED glow's distance search dominates.

## Menu organization (documented; menus not reorganized)

| Place | Holds | Room |
|---|---|---|
| SHOOTING MENU 6 | FILM EFFECTS, RECIPES, SAVE, FAVORITE RECIPES, DUPLICATE, DELETE, CREATIVE EFFECTS | full while the card has recipes (seven rows per tab) |
| FILM EFFECTS page | GRAIN, HALATION, COLOR CHROME, FX BLUE, CLARITY, LIGHT LEAKS, RESET | full |
| CREATIVE EFFECTS page | FILM BORDERS, DATE STAMP | five rows free |

A sustainable rule for later effects:

- **picture-wide looks** that change color or texture go on FILM EFFECTS;
- **overlays and framing** (borders, stamp, a future NEGATIVE or MIST) go on CREATIVE EFFECTS;
- an effect with more than one row gets its own nested page.

FILM EFFECTS is full, so a new tone effect would need its own nested page there (one page group is left, `FX_PAGE_SLOTS` 8), or a move of LIGHT LEAKS to CREATIVE EFFECTS. That move would be a reorganization and is not made here. No tab is added.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

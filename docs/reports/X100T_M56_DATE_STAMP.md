# X100T M56: DATE STAMP (not implemented)

*DATE STAMP's definition is FujiMod's (read only). X100T research and development by Bryce Joles.*

2026-12-02. **Not started in M56.** FILM BORDERS was finished first, as directed. DATE STAMP is blocked by settings capacity, and not by its rendering.

## Definition (FujiMod)

| Row | Choices | Default | Recipe key and values |
|---|---|---|---|
| STAMP | OFF, ON | OFF | `date_stamp`: off, on |
| STYLE | ORANGE LED, WHITE, YELLOW | ORANGE LED | `date_stamp_style`: orange, white, yellow |
| FORMAT | 'YY MM DD, DD MM 'YY, MM DD 'YY, TIME | 'YY MM DD | `date_stamp_format`: year_month_day, day_month_year, month_day_year, time |
| CORNER | BOTTOM RIGHT, BOTTOM LEFT | BOTTOM RIGHT | `date_stamp_corner`: right, left |

Seven-segment digits; the stage is after borders.

## The blocker

- **Settings capacity:** each EFFECTS.BIN set (`struct fx_settings_file`, `FX_FILE_VALUES`) holds **16 values**. After FILM BORDERS, 13 are used; DATE STAMP needs four more (17).
- **What it needs:** a settings-file version 2 with a larger set and a migration of version-1 files (C1–C7 sets included). That is a format change, outside M56.
- **Memory:** the image has 7,256 bytes of headroom after FILM BORDERS. A seven-segment renderer and date arithmetic would fit, but not alongside a second engine.

## What is ready

- **Clock:** stock's real-time clock word `0xd6ce34` (seconds since 2000, M45), read only. M45 found it follows the emulator's clock input; a fixed-clock run was not set up in M56.
- **Placement:** the saved window (`saved_window`) and the frame geometry for a stamp inside a border.
- **Rendering:** seven-segment digits drawn procedurally, so no font asset is needed.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

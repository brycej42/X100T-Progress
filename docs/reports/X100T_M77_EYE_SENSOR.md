# X100T M77: eye sensor and VIEW MODE

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

## Result

The eye sensor works in the emulator on experimental build 5 under stock firmware (stage A, no mod). This closes M69's eye-sensor blocker for the emulator; it is not a camera result.

## Input

- **M69's assumption was wrong.** It treated the sensor as a GPIO pad (serial_gpio 12.1), and stock never reacted.
- **The actual input** (fujimod `2a8647d38aaf1967519e70aeafb22b96111ac51b`, frogboy33b, 2026-11-13; a private upstream change, tho160):
  - byte 1 bit 0 of the two-byte status frame of the one register/status target on `control_bus0`;
  - the host holds the bit while an eye is at the finder;
  - this run's target address is 68 (0x44).
- **The runner step is `EYE:1` / `EYE:0`** (`experimental/m63_loader/run.py`). It looks the target up through `serial_state('control_bus0')` and calls `serial_status_input(bus, target, 1, value)`.
- **It refuses** unless exactly one status target exists.

## Observed (run `m77-w-eye`, control `m77-w-eye-none`, build 5, picture: color bars)

| VIEW MODE (presses) | No eye | Eye at finder | Eye away |
|---|---|---|---|
| EYE SENSOR (0) | LCD live view (720x480) | OVF page on the finder output (1024x768, frame lines) | LCD live view |
| VIEWFINDER ONLY (1) | finder, `VIEWFINDER ONLY` | finder | finder |
| LCD ONLY (2) | LCD, `LCD ONLY` | LCD | LCD |
| EYE SENSOR (3) | LCD | OVF page | LCD |

The screenshot digests repeat exactly:

- EYE SENSOR with the eye is `d941c12f7c...`; without the eye it is `8b5dc500f5...`.
- The no-eye control run passes through the same VIEW MODE states (`529c...`, `cdf8...`, `8b5d...`), and its displays never change without an eye input.

## Limits

- The finder page is the OVF page (stock's default finder mode). The EVF selection (viewfinder_selector) was not exercised.
- The eye sensor needs build 5. Build 4 has no status-input API, and the approved emulator is unchanged (Recommendation B).
- The mod's own pages with the eye at the finder are not exercised.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

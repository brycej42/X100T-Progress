# X100T Auto ISO native trace

*FujiMod by Jake, whose recipe vocabulary this follows. X100T research by Bryce Joles.*

2026-11-10. X100T 1.11, `FPUPDATE.DAT` SHA-256 `8c84b29e…f3dd3d`. ARM mode, runtime addresses. **Emulation only.**

Evidence: `reports/auto_iso_static.py`, `reports/iso-trace/auto-a`, `auto-base`, `auto-max`, `auto-shutter` (unmodified stock), and `reports/custom-run/a-*`.

## Selection

| Item | Finding | Label |
|---|---|---|
| Rows | ISO popup cursors 21, 22, 23 are AUTO1 to AUTO3. ISO table rows 28 to 30 store profile codes 1 to 3 in `0x1d0` | VERIFIED THROUGH EMULATION (`sweep-d`) |
| Path | The same as manual: `ui_apply_setting(0x1ce, row)`, then `0x91530c`, then `0x90c8bc` | VERIFIED THROUGH EMULATION |
| Live state | `0xca2788` holds the preset's maximum input, not a manual ISO: 2 for AUTO1 at 800, 3 for AUTO2, 4 for AUTO3 | VERIFIED THROUGH EMULATION |

## Presets

`0x90c8bc` reads each field through stock getters and writes three live words.

| Field | Key table (mode × 3 + preset) | Code table | Getter | Setter | Live word |
|---|---|---|---|---|---|
| Default sensitivity | `0xabc644` | `0x1d7` | `0x914c24` | `0x914c84` | `0xca2d68` (input `+0x664`), written by `0x9013d8` |
| Max sensitivity | `0xabc05c` | `0x1e4` | `0x914ccc` | `0x914d2c` | `0xca2788` while an AUTO row is selected |
| Minimum shutter | `0xabcba0` | `0x1f1` | `0x914d74` | `0x914dd4` | `0xca27b0` (input `+0xac`), written by `0x901448` |

VERIFIED IN ORIGINAL FIRMWARE. Earlier documents named `0xca2d68` the ISO limit. It is the default sensitivity, as `0x90c8bc` shows.

P mode (record mode 33) keys:

| Preset | Base | Maximum | Shutter |
|---|---|---|---|
| AUTO1 | `0x1de` | `0x1eb` | `0x1f8` |
| AUTO2 | `0x1df` | `0x1ec` | `0x1f9` |
| AUTO3 | `0x1e0` | `0x1ed` | `0x1fa` |

Modes 0, 29, 31 and 33 to 36 use these same keys.

## Values stock offers

Each popup row was selected on unmodified stock and read back, label and live word.

| Field | Rows, top to bottom | Code | Input |
|---|---|---|---|
| Default sensitivity | 6400, 5000, …, 250, 200: 16 rows | Row number | 25 down to 10, the manual ISO inputs |
| Max sensitivity | 6400, 3200, 1600, 800, 400 | 4, 0, 1, 2, 3 | 5, 4, 3, 2, 1 |
| Minimum shutter | 1/125, 1/100, 1/80, 1/60, 1/40, 1/30, 1/15, 1/8, 1/4 | 6 to 14 | 8 down to 0 |

The default sensitivity table has a 17th row, input 8 (L100), which the popup does not reach. The shutter table has inputs 9 to 14 (1/160 to 1/500), also unreachable. Recipes refuse all of these.

Defaults, read on a fresh boot: every preset has base 200 (code 15) and shutter 1/60 (code 9). Maximums are 800, 1600 and 3200 for AUTO1 to AUTO3 (codes 2, 1, 0).

## Lifetime

| Question | Answer | Label |
|---|---|---|
| Global or per slot | **Per slot**: all nine P-mode preset settings are in stock's custom copy list (`0x8b46ec`, 42 settings) | VERIFIED IN ORIGINAL FIRMWARE |
| BASE | `0x107df0c(1)` stores ISO and the presets; `0x51` restores them | VERIFIED IN ORIGINAL FIRMWARE |
| Preview | Each popup row is written at once through `0x914c84`, `0x914d2c`, `0x914dd4`, then the apply step | VERIFIED THROUGH EMULATION |
| Constraints | Stock accepted base 6400 with maximum 800: the menu does not enforce base ≤ maximum | VERIFIED THROUGH EMULATION |
| Dynamic range | DR400 is allowed under AUTO1, and the effective word reads 3 | VERIFIED THROUGH EMULATION (`a-sdr`) |

## Not determined

- Exposure: the emulator does not meter, so which ISO Auto picks in a scene is not evidence. Shots where Auto reaches ISO 2500 and above stop at `0xfff30004`, as manual shots do.
- Modes other than P.
- What stock does on a camera when base exceeds maximum.

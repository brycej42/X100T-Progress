# X100T native effect settings

*FujiMod by Jake, including `lib/cardio`, `lib/record-memory` and the menu designs. Effects by Taylor Chapman (heytchap). X100T research and development by Bryce Joles.*

2026-11-05. Evidence level: stock firmware under emulation, driven through native keys, with ARM effects. Nothing ran on a camera. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY.**

## What works

Six rows now appear in stock's SHOOTING MENU, drawn by stock, on a sixth page stock added itself.

| Row | Choices | Engine |
|---|---|---|
| GRAIN ROUGHNESS | OFF, WEAK, STRONG | Strength 0, 1, 3 |
| GRAIN SIZE | SMALL, LARGE | Size 1, 2 |
| HALATION STRENGTH | OFF, WEAK, MEDIUM, STRONG | 0–3 |
| HALATION COLOR | WARM, RED, NEUTRAL | Engine colors |
| COLOR CHROME EFFECT | OFF, WEAK, STRONG | 0–2 |
| COLOR CHROME FX BLUE | OFF, WEAK, STRONG | 0–2 |

These are **flat rows**. GRAIN ROUGHNESS stands in for GRAIN EFFECT > ROUGHNESS. Stock's nested page kinds are not explored yet. Rows have no icon, and they exist only in SHOOTING MENU, not Q or Fn.

HALATION is a FujiMod addition, not an X100VI control.

## How it works

| Part | Mechanism | Level |
|---|---|---|
| Rows | Real 44-byte nodes cloned from NOISE REDUCTION, with setting IDs `0x3e0`–`0x3e5`, above stock's range (`0x33d`) | Verified under emulation |
| Current value | Stub on stock's setting read `0x8a35b8`; only our IDs are answered | Verified by call trace |
| Selection | Hook at stock's menu step `0x107ec68` reads the cursor report | Verified by logged reports |
| OK or BACK | Event `0x11` with key `0x1f` commits; `0x1c` does not | Verified by logged events |
| Storage | `FUJIMOD/EFFECTS.BIN` through stock's storage requests | Verified: files written and reloaded |

I first hooked `ui_profile_setting_write` and `ui_apply_setting`, and they are never called for these rows. The JPEG check caught it: the menu displayed and did nothing. Those two stubs remain as a harmless fallback and could be removed.

## Storage

- **Card, not NAND.** Nothing touches stock settings or NAND. Deleting the file returns every effect to Off. This matches Jake's `FUJIMOD/` card layout, and it suits recovery.
- **Format.** A fixed 44-byte record: magic, version, eight values, checksum. It is binary for now, not Jake's JSON. Stock's calls follow `lib/cardio`'s sequence.
- **Reusable.** `fx_settings_pack` and `fx_settings_unpack` work on a plain record, so a future C1–C7 slot, recipe or Film Editor profile can hold a copy.
- **No card.** Not tested. Reads fail, values stay Off, and saves would fail. An unformatted or full card is also untested.

## Results

JPEG comparisons are decoded pixels, because files differ in metadata.

| Test | Result |
|---|---|
| Menu Weak + Large vs direct engine | **0 values differ** |
| Menu: all effects, RED, lamps vs direct engine | **0 values differ** |
| All Off vs stock | **0 values differ** |
| Popup, move, BACK | Value unchanged; **0 differ from stock** |
| Clean card | Load status 6, all Off |
| Change, shot, auto power-off, cold boot, no menu use | Values restored `[2,0,0,1,0,0]`; second frame the same size. The pixel figure here compared a file with itself: see `X100T_NESTED_MENUS.md` |
| Damaged record (injected) | Refused, all Off, stock image |
| Halation, all nine strength and color pairs | Engine state and JPEG sizes match direct runs |
| Color Chrome alone, FX Blue alone | Each changes the image, and differently; sizes equal direct runs |
| Three shots | Three runs |
| Film bracket | Three runs |
| RAW+JPEG | One run, one repeat |
| Film picker, ETERNA, ACROS with rows present | Work |
| Select Custom Setting row | Still opens and shoots |

The C1 test is shallow: it opens stock's custom row and takes a shot. It does not edit or load a custom bank.

## Halation on black-and-white films

The earlier forced rule is replaced, as requested:

| Color on ACROS, MONOCHROME, SEPIA | Result |
|---|---|
| WARM, the default | Falls back to NEUTRAL; chroma stays 128 |
| NEUTRAL | Chroma stays 128, identical to the above |
| RED | **Kept as an intentional override**; the file gains red |

ACROS was tested in all three. MONOCHROME and SEPIA use the same rule but were not rerun this way.

## Boot order

In these runs, the host installs rows and code during emulated boot, as with the film adapter. Stock boots normally, then the stub loads the file on the UI task. How this would start on a camera is not designed, and it is not part of this work.

## Open

- Nested GRAIN EFFECT and HALATION EFFECT pages.
- Q and Fn rows, and icons.
- C1–C7 copies, recipes and the Film Editor. The record is ready; nothing uses it yet.
- No-card and full-card behavior.
- Native tone rows, and any NR control. Neither is exposed.

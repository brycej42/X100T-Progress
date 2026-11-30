# X100T card film capacity

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-10. **Emulator maximum: 16, verified. Default: 4, kept until the remaining blocker is resolved.**

## Limits by component

| Component | Limit | Evidence |
|---|---|---|
| Jake's ID range | 200–215: 16 | UPSTREAM SOURCE FACT (`generate.py` `USER_FIRST, USER_LAST, USER_CAPACITY = 200, 215, 16`) |
| Valid mask `film_card_valid` | 32 bits | VERIFIED IN STOCK FIRMWARE layout (ours) |
| Native film value byte in recipes and profile codes | 255 | Code |
| Status tile icons | 64 values (was 32, which allowed only 8 cards) | Changed this milestone |
| Availability sentinel `cmp r6, #limit` | 8-bit immediate: 255 | Stock instruction form |
| Compatibility columns `mov r3, #n` | 8-bit immediate | Stock instruction form |
| Text and bitmap keys | 16-bit identifiers | Plan |
| Picker rows | 37 rows navigated and selected (11 stock, 10 added, 16 card) | VERIFIED IN EMULATION |
| Adapter state | 116 bytes per film: 4,028 bytes at 4, 5,420 at 16 | MEASURED HOST RESULT |
| Effects image | 270,016 at 4; 270,048 at 16 | MEASURED HOST RESULT |
| Card plan in STATE | 772 bytes at 16, inside `+0x1000`–`+0x2000` | Layout |
| Discovery report | 240 bytes at 16, at `+0x2200` | Layout |
| **Numbered canister icons** | **Numerals drawn for 1–4 only** | **Blocker** |

## Experiment at 16

`X100T_FILM_CARDS=16`, adapter built separately in `reports/film-processing/build-cards16`, card `reports/native-recipes/m10/cap16.json`: 16 files `200C00.JSN` to `215C15.JSN`, IDs 200 and 215 holding the same content as the reference film.

| Run | Check | Result |
|---|---|---|
| `cap16-215` | All 16 claimed and loaded; film ID 215 (value 39) chosen in the picker; shot | Mask `0xffff`; JPEG equal to `cf-200`: 0 differing values; menu reopened |
| `cap16-200` | Value 24 in the same build | 0 differing values against `cf-200` |
| `cap16-save` → `cap16-boot` | Value 39 saved to C3, cold boot, recall | Film 39 after recall; 0 differing values against `cap16-215` |

So the ID mapping, processing, saved-slot storage and picker navigation hold at 16 (VERIFIED IN EMULATION).

## Default: 16 (milestone 12)

Since 2026-11-11 the default is sixteen card films, emulator only, after all 20 release gates passed and Bryce Joles approved the 3 × 5 block numerals by visual review (`X100T_M12_SIXTEEN_FILM_RELEASE_GATES.md`). Smaller capacities remain experiments (`X100T_FILM_CARDS=N`, build `build-cardsN`). The section below is the milestone 10 reasoning, kept as history.

## Why the default stayed 4 (milestone 10, superseded)

Slots 5–16 show a **blank canister**: the numbered icon replaces one 12-point path, and holes or two-digit numbers do not fit it. An icon that does not say which film it is would mislead. Enabling 16 needs icon designs for 5–16 drawn and checked on every surface first. Picker rows were navigated, not inspected on screen, beyond the menu screenshot.

Not measured: whether the camera's real memory and display behave the same.

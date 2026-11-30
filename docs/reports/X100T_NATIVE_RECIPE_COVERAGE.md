# X100T native recipe coverage

*FujiMod by Jake, whose recipe format and `recipes/settings.c` this follows. Effect keys are Taylor Chapman's schema. X100T research and development by Bryce Joles.*

2026-11-06. **Stock code under emulation. Nothing here ran on a camera.** Recipes apply when a slot is recalled, and stay in RAM until committed.

## Coverage

| Schema key | Status | Setting | Result against stock's own controls |
|---|---|---|---|
| `film_simulation` | Applied | `0x193`, `0x2f` | 0 values. Optional: without it the slot's film stays |
| `color` | Applied | `0x1a4` | 0 values |
| `highlight`, `shadow` | Applied, integers | `0x1a6`, `0x1a7` | 0 values. Half steps refused unless an override replaces them |
| `sharpness` | Applied, **readback only** | `0x1a5` | Stock's value matches; no pixel effect under emulation |
| `high_iso_nr` | Applied, **readback only**, ±2 | `0x16e` | Stock's value matches. **The emulator does not model noise reduction pixels, so this is not validated image processing** |
| `dynamic_range` | Applied | `0x199` | 0 values at DR200 and DR400, with ISO from the recipe or the slot |
| `white_balance` | Applied | `0x16c` | 0 values on Daylight, Shade, Auto, Kelvin |
| `wb_kelvin` | Applied, 31 values | `0x16d` | 0 values at 7100 K |
| `white_balance_red`, `white_balance_blue` | Applied, ±9 | Pairs from `0x1ab` | 0 values on Daylight, Kelvin, Auto |
| Effects | Applied | Effect store | Unchanged from earlier milestones |
| `iso`, manual | Applied, 20 values | `0x1d0` by `0x91530c` | See `X100T_ISO_EMULATOR_VALIDATION.md`. JPEG blocked at ISO 2500 and above |
| `iso` −1 to −3 | **Not applied**, `partial` | | Auto ISO, separate ticket |
| `auto_iso1` to `3` | **Not applied**, `partial` | | Unstudied |
| `exposure_compensation_thirds` | **Unsupported**: integer −9 to 9 checked, never applied, `partial` | | Stock re-applies compensation from the dial's key flags: `X100T_EXPOSURE_COMPENSATION_TRACE.md` |
| `stock_choices` | **Kept, not applied**: Jake's schema checked, entries naming a dedicated field refused, `partial` when non-empty | | No extension owner on this body: `X100T_STOCK_CHOICES_NATIVE_MAPPING.md` |
| `d_range_priority`, `clarity` | Neutral accepted, others refuse the file | | This body has no such control, as on X70 |
| `white_balance` 12 to 14 | Refuse the file | | No input here |

A recipe with any `partial` key is not fully applied. The flag and a count are kept in the recipe's status.

## Addresses and contracts

| Item | X100T | Evidence |
|---|---|---|
| Availability | `0x8a1b9c` → `0x8b5328` | Verified: same two forwarder callers as X70; 483 of 636 normalized words |
| Code exists | `0x8b5304` | Verified against X70's `0x8b69fc` |
| Menu row state | `0x10857a0`, 2 = disabled | Body 150 of 200 words; behavior verified: refuses DR by ISO, Color on Monochrome |
| Apply step | `0x107de90` | Verified by shape against Jake's `ui_caller_0107f668_helper_3`, and stock calls it after its copy |
| Record mode | `0xca2704` | Verified: the store in `0x9001e8` |
| Shift settings | Red `0x1ab`, `0x1b1`, `0x1b3`, `0x1b5`, `0x1b7`, `0x1b9`, `0x1bb`, `0x1bd`, `0x1ad`, `0x1af`; blue is red + 1 | Verified from X100T names. **X70's +11 does not apply** |
| Custom 2 | No shift setting; stock refuses it here | Emulated |

Order: ISO, then dynamic range, white balance, Kelvin, red, blue, highlight, shadow, color, sharpness, NR. Keys are written raw and flushed once, as stock's copy does: `0x8a9bb8`, `0x8a2c7c`. ISO goes through stock's `0x91530c`. Details: `X100T_ISO_RECIPE_CONTRACT.md`.

## Failure behavior

| Case | Result |
|---|---|
| File invalid in any way | Refused whole. The slot behaves as stock, 0 values against its reference |
| Key stock refuses now | That key keeps its slot value and is counted in `RECIPE_UNAVAILABLE`. The rest apply. Every key is checked before the first write |
| White balance refused | Its shift is dropped too, and counted |
| DR200 at ISO 200 | Refused, as stock's menu does: `x-low6` reads DR100 |
| Color on Monochrome | Refused by stock's rule: `x-mono` reads 0, Shadow applied |
| Color on ACROS | Refused here, since stock does not know these added films are black and white |
| SELECT cancel | 0 values against no recall, shift restored |
| Moving past a slot | Its shift is undone before the next preview |

Stock's slots and its BASE store do not hold white balance shift, so `mod/x100t_fx_profiles.c` captures all 20 shift settings at the first preview, and restores them on each preview and on cancel.

Bugs found by these comparisons and fixed: shift leaking between previews; DR accepted at ISO 200, which stock's menu forbids; menu rules reading the previous slot's ISO during recall, which refused DR200 only when the slot before held a lower ISO.

## Numeric results

Decoded JPEGs of the same frame. Files: `reports/custom-run/tone.json`, `wb.json`, `gate.json`, `final.json`.

| Comparison | Differing values |
|---|---|
| Tone recipe against stock menus | 0, with equal readback |
| Daylight R+3 B−2 against stock's WB and SHIFT screens | 0 |
| 7100 K R−4 B+5 | 0 |
| Auto R+2 B+1 | 0 |
| Shade | 0 |
| DR200, DR400 at ISO 1600 | 0, 0 |
| Cold boot after Daylight recipe | 0 |
| Q selection against SELECT | 0 |
| Control: DR400 against DR200 | 37,478,649 |
| Control: Daylight shift against Shade | 29,642,326 |

Single keys against no key, on Velvia: Color +2 27,381,875, Color −2 27,000,158, Highlight +2 25,087,273, Shadow −2 3,245,862, Sharpness +2 0, NR +2 0.

## Limits

- White balance shift is global in stock, one per white balance. A committed shift stays when a later slot does not set it, and survives power off (`q-cold`). Same as Jake's X70 behavior.
- A slot brings its own ISO. A DR200 or DR400 recipe with no `iso` key still depends on that ISO.
- `0x19f`, the multiple exposure dynamic range, is not mirrored. X100T's record mode numbers are unverified, so recipes in that mode are untested.
- The apply step runs one or two extra times per recipe preview. Stable under emulation; its cost and any side effect on a camera are Unknown.
- Emulated scene and AWB. Auto results show equal processing, not correct color.
- Fluorescent, Incandescent, Underwater and Custom 1 are table-checked but have no pixel reference.

## Next

See `X100T_NEXT_MILESTONE.md`.

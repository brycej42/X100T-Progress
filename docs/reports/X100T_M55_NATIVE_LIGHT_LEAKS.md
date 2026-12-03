# X100T M55: native LIGHT LEAKS

*LIGHT LEAKS, its settings and recipe keys are FujiMod's (Jake Teton-Landis and contributors; read from upstream READMEs and the generated recipe schema, read only). The engine (`mod/x100t_light_leaks.c`, M54) and its integration are original, by Bryce Joles; no FujiMod code, tables or assets were used.*

2026-12-02. Evidence level: full emulated boots (native keys), and host tests with sanitizers. No camera. Machine-readable: `reports/m55-prov/m55.json` (33/33). Sheets: `reports/m55-prov/sheet-menu.png`, `sheet-leaks.png`.

## What the camera now has

**SHOOTING MENU 6 > FILM EFFECTS > LIGHT LEAKS:** a page with three rows, built as GRAIN EFFECT and HALATION EFFECT are:
- page group `0x28` and page setting `0x3f3`;
- stock choice lists, right-aligned values (edges measured for SUBTLE, RAINBOW and ON), a title icon and stock BACK and OK.

| Row | Choices (FujiMod) | Default | Value | Setting |
|---|---|---|---|---|
| LEAKS | OFF, SUBTLE, STRONG | OFF | 8 | `0x3f8` |
| COLOR | WARM, RED, RAINBOW | WARM | 9 | `0x3f9` |
| EXPIRED | OFF, ON | OFF | 10 | `0x3fa` |

**FILM EFFECTS layout:** GRAIN EFFECT, HALATION EFFECT, COLOR CHROME EFFECT, COLOR CHROME FX BLUE, CLARITY, **LIGHT LEAKS**, RESET. That is seven rows, a stock page's capacity; RESET stays last.

**Capture path:**
- Every still pass reads the three values (`use_native_settings`) and runs the M54 engine after halation. No diagnostic flag is needed.
- The drive key `LEAKS<word>` remains a diagnostic override (bit 31) and takes precedence. Without it, the camera's settings apply.

## Verified (emulator)

| Behavior | Evidence |
|---|---|
| Page values reach the pass (OFF, STRONG WARM, SUBTLE RED, STRONG RAINBOW + EXPIRED, EXPIRED) | `m55-n-*`, values and pass word |
| Native = diagnostic override = M54 test control, pixel for pixel at the same seed | `m55-n-*` vs `m55-c-*`, `m54-l-strong-warm` |
| OFF = M54 effects-off | `m55-n-off` = `m54-l-off` |
| All 18 combinations: COLOR has no effect with LEAKS OFF; 14 distinct images | `m55-c-*` |
| Recipe with `"light_leaks": "strong"`, `"light_leaks_color": "warm"`, `"light_leaks_expired": "on"` = the same chosen on the page | `m55-n-recipe` = `m55-n-manual-provia` |
| A recipe with an invalid value (`"blinding"`) is refused whole (not listed) | `m55-n-recipe` library: 1 of 2 |
| SAVE CURRENT SETTINGS writes the three keys | `m55-n-save` card file |
| FILM EFFECTS RESET returns all eleven values to their defaults; the shot = effects-off | `m55-n-reset` |
| C1 saved with STRONG RED ON, recalled after OFF = chosen by hand | `m55-n-c1` |
| Cold boot after stock power-off keeps STRONG RAINBOW ON; same image | `m55-n-keep`, `-b` |
| Nine sizes; RAW+JPEG L 3:2 and S 1:1 (CFA unchanged) | `m55-n-size*`, `m55-n-raw-*` |
| ACROS + STRONG + EXPIRED stays monochrome | `m55-n-scene-acros` |
| PLAYBACK menu tabs (cursor 6–8) and SET-UP (9–11) reachable | `m55-n-playback` |

## Randomness (unchanged from M54)

- **Per-shot plan:** each shot's plan comes from the still pass's seed, as grain's does. A fixed seed gives identical output; successive shots differ.
- **No-leak shots:** about one shot in six has no leak, from a plan draw that the deterministic host tests cover over fixed seed sets.
- **EXPIRED:** applies whether or not a shot has a visible leak.
- **After a restart:** the seed is mixed with stock's clock (M45), so plans differ after each power-on.
- **Grain:** its seed and plan are separate and unchanged.
- **Monochrome:** films get brightness-only leaks. That is our interpretation; FujiMod's text does not say.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

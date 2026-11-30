# X100T milestone 36: input routes, pickers and the dial (Gate 3)

*X100T research and development by Bryce Joles. Menu routes from the checked x100t-111 menu facts and firmware children tables; controls from the resolved firmware document (FujiMod catalog at pin `8ecd0309`).*

2026-11-19. Emulator only. The mod is C running in emulated RAM inside the candidate range.

## Which controls our emulator can press

There are 25 resolved controls. Keys with a checked input include **`KEY_FUNCTION3` (control `fn1_button`, GPIO)**, `K_Q`, the selector, `DISP_B`, `EXE_M`, `DRIVE` and `K_PLAY`.

There is **no input** for `wifi_button` (key `WLAN`) or for `KEY_FUNCTION`. The firmware's FUNCTION (Fn) SETTING page lists Fn1 through Fn7, with Fn7 shown with a Wi-Fi icon.

## The four pickers

| Picker | Route (native keys only) | Status |
|---|---|---|
| Shooting menu | `OPEN FILMROW EXE_M` | exercised (M33–M35) |
| Q | `K_Q`, the film tile, the dial | exercised (M34–M35) |
| **Fn** | shooting menu row 17 FUNCTION (Fn) SETTING (node #38) → Fn1 → assignment list (node #39, 28 choices) → **18 rows below the default MOVIE = FILM SIMULATION** → OK; then press **Fn1 = `KEY_FUNCTION3`** | **EXERCISED** (`m36-fn-picker2`) |
| **Custom** | shooting menu row 16 EDIT/SAVE CUSTOM SETTING → C1 → CUSTOM 1 page → FILM SIMULATION (3 rows down) → OK | **EXERCISED** (`m36-custom-picker`) |

**The Fn picker, run with Sepia hidden and current:**

- it opens on SEPIA;
- UP and OK apply Monochrome+G, with the same image plane as M35's main-picker pick;
- Sepia leaves the rows (the M35 close hook covers the Fn popup);
- reopening starts on Monochrome+G, and cancel keeps it.

**Fn1's default is MOVIE.** Pressing it after a menu session stopped the emulator at a separate model refusal, "scaler zero-chroma validity tags are unsupported" (`m36-explore-fn-custom`). The first assignment attempt, 19 rows down, chose WHITE BALANCE, and Fn1 then opened that popup (`m36-fn-picker`). That confirms the route.

**The custom picker opens on the slot's stored film**, not the live film. During the edit, the live `fsim` reads the edited film; the live film returns afterwards.

## Defect found and fixed: a hidden film stored in the edited slot

**Before the fix** (`m36-custom-hidden-stored`): a card hides Velvia, and C1 stores Velvia. Opening C1's film picker showed **PROVIA**, the first row, because Velvia had no row. OK would have silently replaced C1's film.

**The fix** (`mod/x100t_fx_recipes.c`, `mod/x100t_fx_profiles.c`, `mod/x100t_fx_settings.h`; pre-change copies in `reports/m36-prov/*.m35`):

- `fx_film_rows_follow_slot(slot)` rebuilds the rows keeping both the live film and the slot's stored film (`also_keep`).
- It runs at edit entry (`x100t_fx_kind(KIND_ENTER)`) and on every close while editing.
- `fx_film_rows_follow()` clears `also_keep`, so the stored film leaves the rows after the edit.
- `forget()` also clears it.

**After the fix** (`m36-fix-custom-hidden-stored`):

- the picker opens on **Velvia**, in its stock position between PROVIA and ASTIA;
- Velvia is gone from the rows after the edit;
- the JPEG is identical (nothing was saved).

**No other navigation changed.** The M35 main pick, the Fn picker, Q with the dial, and the exchange card re-ran with identical live films, rows, image planes and JPEGs (`m36-regress-*`, `m36-exchange-c3`).

## The dial

| | Evidence |
|---|---|
| Firmware | transition table `0xb66c3c` (command dial on port 3, pins 8/9): **one event per half quadrature cycle**, two per full cycle (M28/M29, static) |
| Emulator | the native encoder schedules a **full cycle per modeled detent** (rest phase 3, `phase_ticks` 120000) |
| Menu stepping | no menu-specific multiplier found. Q moved two rows per step, as the two events predict (M28 probe; M34–M36 runs: 5 → 24 → 25) |

**The mismatch is shown:** two firmware events per emulator detent. The correction belongs to the native encoder (a half-cycle rest phase), which lives in the protected FujiMod copy, and it would also need physical evidence that the X100T's detents are half-cycle. That evidence is OFFLINE-REQUIRED. **No change** and **no physical calibration claim**.

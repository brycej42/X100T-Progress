# X100T M69 — Fn / Q and the eye sensor

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track E. Experimental emulator only; native controls only. Runs `reports/m69-prov/experimental/qual69e/`.

## 1. Fn and Q (stock)

| Control / path | Observed | Run | Status |
|---|---|---|---|
| Fn1 (`fn1_button`), stock default | movie recording starts (REC dot; remaining 14m31s → 14m29s) | `m69-e-buttons` | **verified (stock)** |
| `fn6_button` | not a physical control of this body: the run stops `physical control is unavailable: fn6_button` | `m69-e-buttons-fn6` (kept) | — |
| Q (`quick_menu_button`) | stock quick menu, 16 items (BASE, ISO 200, DR100, WB AUTO, NR 0, image size 3:2, FINE, film, H/S tone, color, sharpness, self-timer, AF, flash, EVF/LCD brightness); selector moves between items | `m69-e-qmenu` | **verified (stock)** |
| SET-UP 2 → EDIT/SAVE QUICK MENU | the editor: QUICK MENU 1 list (SELECT CUSTOM SETTING, ISO, DYNAMIC RANGE, WHITE BALANCE, NOISE REDUCTION, IMAGE SIZE…) | `m69-e-qedit` | **verified (stock UI)**; no assignment saved |
| SET-UP 2 → SELECTOR BUTTON SETTING | row present, value Fn | `m69-e-setup2` | seen |

SET-UP 2's rows as shown: FOCUS CHECK, SOUND SET-UP, SCREEN SET-UP, SELECTOR BUTTON SETTING (Fn), EDIT/SAVE QUICK MENU,
POWER MANAGEMENT, SHUTTER COUNT. `m69-e-s2row0` opened FOCUS CHECK and set it ON inside that run only.

A Fn reassignment was not completed: the FUNCTION (Fn) SETTING page was not located in this pass. **No mod shortcut
was implemented.** Stock already provides an assignable Fn and an editable quick menu, and no mod shortcut was fully
functional, so none is exposed (no placeholder).

## 2. Eye sensor

The X100T body declares the EVF eye sensor as a TAOS/AMS proximity part on control bus 0 (address 57, ID 0x39) whose
replies are the X-E2S declaration (proximity data 0x00/0x0000, "not measured"), with its output on GPIO 12.1, polled by
stock's eyesensor task.

Runner step added: `GPIO:node:port:pin:0|1` (`Board.native.gpio_input`) sets an external level on a declared pad and
records the level before and after. The level takes effect at the next run slice (readback lags by one step).

| Run | Display mode | GPIO 12.1 toggled | Screen | Field 0xca2770 |
|---|---|---|---|---|
| `m69-e-eye` | boot default | 0 → 1 → 0 → 1 | unchanged | 2 throughout |
| `m69-e-eye-modes` | each of the four VIEW MODE states | 1 → 0 in every state | each mode's screen unchanged by the input | 2 throughout |

The pad level alone does not switch the display in any mode. The likely reason is that stock reads the proximity value
over the control bus, and the declared reply is a fixed zero. The experimental tree has a TMD2772 proximity model with
an external proximity input (`crates/emulator-parts-io/src/tmd2772.rs`, used by other bodies), but the X100T is not
wired to it. Approach therefore needs an emulator change (wire the X100T's bus-0 target to that model), which is
outside M69. **Eye sensor: not verified; blocked on the proximity model.** The fujimod eye-sensor work (a private upstream change) was not
copied; the local tree's own model is the route.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

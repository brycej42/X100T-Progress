# X100T M81 — power state before screenshots (B-22), build 10

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15/16. Experimental emulator only, under the M80 supervisor (`m60/qual80`). No camera.

**Classification: VERIFIED in the emulator (B-22 resolved on build 10).** Watchdog termination stays classified as failure containment; none of the qualifying runs needed it.

## 1. Cause

Build 9's `Board.screenshot()` reaches `emulator-boot::screenshot`, which acquires scanout without asking whether the session's modeled supply is on. After stock AUTO POWER OFF releases the power hold, the board executes nothing and no scanout presents, so the runner's next screenshot blocked (M80 `m80-b9-idle-2min-stack`: watchdog after 300 s of silence). `Session::powered_off()` existed (`power_cycle.rs:80`); the MCP camera already checks it before frames (`camera.rs` 225, 308, 392). Build 9's Python `power_supply()` is XP5-only.

## 2. Build 10

A new identity; build 9 is not overwritten.

* Source: `m59-experimental/m81/src10`, a clone of build 9's tree (FujiMod `406f443d`) with `m81/b22_patch.py` (3 files, +30 lines):
  * `crates/emulator-boot/src/lib.rs`: `screenshot()` returns an error naming the powered-off state when `session.powered_off()`; `lcd_frames()` returns none then.
  * `bindings/python/emulator/src/board/boot.rs` and `fujimod/emulator/board.py`: `Board.powered_off()` and `Board.screenshot_if_powered()` (None while off).
* Package `m59-experimental/m81/pkg10`: `_native.pyd` 217,198,592 B, SHA-256 `48d96423e7c4aeb2a01c6de727412dd17fbe477682c451cdcc8314d49418ed1a`. Only `_native.pyd` and `emulator/board.py` differ from pkg9.
* Loader: `BUILDS['10']` (opt-in; default stays build 4). `test_loader.py`'s unknown build moves from '10' to '11', marked *M81 correction*.
* Runner (`experimental/m63_loader/run.py`): `powered_off(board)` before every screenshot (steps and trace samples). While off, a sample records `powered_off` and no frame. A trace that sees the supply off runs one more slice to prove nothing executes, records `supply_off` and ends; the run continues with its next step. Builds without the method keep M80 behavior.

## 3. Qualification (stage A, stock firmware)

| Run | AUTO POWER OFF | Result |
|---|---|---|
| `m81-b10-apo2` | 2 MIN | supply off **103.9 s** after the last key; a further 600 M-tick run executed 0 instructions; no screenshot while off; `S:power_switch:ON` wakes; first frame after wake refused as "no active scanout" during boot, then a fresh playback frame (s08) |
| `m81-b10-apo5` | 5 MIN | supply off **283.9 s**; wake as above |
| `m81-b10-apooff` | OFF | no supply-off over 1,204 traced seconds; 41 samples |
| `m81-b10-switch` | switch OFF | instruction count frozen at 449,208,164 through two R:50 steps; ON boots to rec and playback |
| `m81-b10-apo5-persist` | 5 MIN, then switch OFF/ON | after the power cycle, supply off again at **283.9 s**: the setting persisted |

The idle times equal build 4's stock fit from M79 (2 MIN 103.95 s, 5 MIN 283.92 s; `reports/m79-prov/power/b20_matrix.json`). Every run completed with exit 0 and no watchdog.

Not exercised on build 10: a screenshot while off in the MCP path (it already checked), and mod (stage G) runs to power-off.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

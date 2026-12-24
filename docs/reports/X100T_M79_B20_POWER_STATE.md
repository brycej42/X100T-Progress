# X100T M79 — B-20 power state (Track A)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. Emulator only, experimental runner. Stage A runs are pure stock: no mod installed. **Classification: verified in the emulator; camera not exercised (B-01).**

## 1. Result

**B-20 is stock's AUTO POWER OFF.** It is a legitimate shutdown, not an emulator or mod defect, so nothing is suppressed.

* Pure stock reproduces it with no playback edit at all: the camera simply sits in playback.
* Every supply-off in the matrix falls **101.9–104.0 virtual seconds after the last key press** with AUTO POWER OFF at its stock default of 2 MIN. This includes:
  * the M78 refusal runs;
  * a completed 3:2 RESIZE;
  * the M78 PC AUTO SAVE wait.
* With AUTO POWER OFF set to **5 MIN** through native keys, it moves to 281.9–283.9 s.
* With AUTO POWER OFF set to **OFF**, it does not occur in 1,204 s and 1,309 s of idle playback.
* A key press every 300 M instructions keeps the camera on after the refusal.

**Blocker status:** B-20 is closed as "not a defect" (`X100T_BLOCKER_DATABASE.md`).

## 2. Seven candidate causes (§ Track A)

| # | Candidate cause | Test | Verdict |
|---|---|---|---|
| 1 | The playback refusal (CANNOT EXECUTE) path releases the hold | refusal vs completed 3:2 RESIZE vs idle playback, all stock | **refuted**: same timing without a refusal |
| 2 | The mod's state or hooks | stage A (no mod) reproduces | **refuted** |
| 3 | PC AUTO SAVE / wireless (MT5931, capability reply) | M78 runs with and without a capability reply, and the timed M79 rerun `m79-b-pcset-trace-b7` (102.56 s after the last OK) | **refuted** as a cause; the scan simply idled past the timer |
| 4 | Emulator power model (the hold release limit of 100,000 ticks) | the limit only delays the error after the firmware's own write; candidate 9 models the supply and drops it at the same point | **refuted** as a cause; it only reports the firmware's shutdown |
| 5 | Card or file geometry (65:24 files) | 3:2 RESIZE (completed) powers off identically | **refuted** |
| 6 | A firmware fault or low-battery path | screen unchanged to the end; no fault; key activity prevents it | **refuted** |
| 7 | Stock AUTO POWER OFF | 2 MIN → about 102 s; 5 MIN → about 282 s; OFF → none in more than 1,200 s | **confirmed** |

## 3. Matrix

Source: `reports/m79-prov/power/b20_matrix.json` (`reports/m79_tools/power_matrix.py`). Runs live in `m59-experimental/m60/qual79`. Ticks are 12,000,000 per second (`catalog/bodies/x100t/body.json`).

| Run | Build | Stage | AUTO POWER OFF | Operation | Idle s at supply-off | Traced idle s without one |
|---|---|---|---|---|---|---|
| m79-a-idle-play | 4 | A (stock) | 2 MIN | playback, no key | 103.95 | — |
| m79-a-resize-32 | 4 | A | 2 MIN | RESIZE 3:2, completed | 101.93 | — |
| m79-a-resize-6524 | 4 | A | 2 MIN | RESIZE 65:24, CANNOT EXECUTE | 101.96 | — |
| m79-a-resize-6524-active | 4 | A | 2 MIN | as above, then DISP/BACK every 300 M | none | ran to 5.49 G instructions |
| m79-a-idle-play-apo5 | 4 | A | 5 MIN | playback, no key | 283.92 | — |
| m79-a-resize-6524-apo5 | 4 | A | 5 MIN | RESIZE 65:24 refusal | 281.93 | — |
| m79-a-idle-play-apooff | 4 | A | OFF | playback, no key | none | 1,204.3 |
| m79-a-resize-6524-apooff | 4 | A | OFF | RESIZE 65:24 refusal | none | 1,308.7 |
| m79-b-pcset-trace-b7 | 7 | A | 2 MIN | M78 PC AUTO SAVE scan | 102.56 | — |
| m79-a-resize-6524-b9-apooff | 9 | A | OFF | RESIZE 65:24 refusal | none | 529.7 |
| m79-a-idle-play-b9 | 9 | A | 2 MIN | playback, no key | the screen goes black (trace slice 11); the next slice never returned, even bounded by `pause_at_tick`, and the run was stopped after 7 min of wall time (partial `report.json`) | — |
| m79-a-idle-rec / -b9 | 4 / 9 | A | 2 MIN | shooting mode from boot | none in the traced 27 s | — |

The AUTO POWER OFF setting was changed only through native keys:

1. MENU/OK, then the tab column;
2. SET-UP 2, POWER MANAGEMENT;
3. AUTO POWER OFF (stock lists 5 MIN, 2 MIN, OFF; default 2 MIN).

The screenshots are in `m60/qual79/m79-a-pm-nav` and `m79-a-*-apooff/s38.png`.

## 4. Earliest divergence

* **Stock vs mod:** there is none. The same firmware timer powers off both.
* **Between emulator builds,** the first divergence is at the firmware's power hold release (write of FFF88084 bit 0 = 0):
  * builds 4-8 wait 100,000 ticks, then raise `NativeError: supply off: power hold FFF88084 bit 0 released`;
  * candidate build 9 (FujiMod main `406f443d`; `emulator-devices/src/exr2/clock.rs` `advance`) hands the release to the modeled power supply. The supply drops, `Board.power_supply()` reads `"off"` and no further instruction executes.
* **Consequence for build 9:** an instruction-limited `Board.run` never returns after the drop. The first build 9 RESIZE run spun at 100% CPU for 30 minutes in the slice where builds 4-8 raise the error.
* **Runner fix:** the experimental runner (`experimental/m63_loader/run.py`, function `modeled_supply_off`) now does two things on build 9:
  * bounds each TRACE slice by 50 virtual seconds (`pause_at_tick`);
  * after each slice or `R:` step, reports a modeled supply-off as an error of the same kind.

  Boards without `power_supply` (builds 4-8) are unaffected.

  This is not enough. In `m79-a-idle-play-b9` the bounded slice after the black screen still never returned, which suggests virtual time also stops once the supply is off. A build 9 run must therefore set AUTO POWER OFF to OFF, or the runner needs a wall-clock guard. Both are left for M80.

## 5. Open detail

The 2 MIN setting ends 102–104 s after the last key, not 120 s. 5 MIN ends at 282–284 s. The slope between the two is 1.006, so the timer runs at the right rate. It ends about 18 s early, because the countdown starts about 18 s before the last recorded key press. The camera's true figure is unknown (B-01). This is recorded and not investigated further.

## 6. What this changes

* Runs that idle for more than about 100 s must first set AUTO POWER OFF to OFF through native keys, as M68 planned and never completed.
* B-20 no longer blocks PC AUTO SAVE or the playback refusal paths. Those paths remain as recorded:
  * refusal is stock behavior for unlisted sizes (`X100T_M79_PLAYBACK_GEOMETRY.md`);
  * PC AUTO SAVE: `X100T_M79_WIRELESS.md`.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

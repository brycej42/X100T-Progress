# X100T M80 — build 9 runner shutdown handling (Track B)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. Experimental candidate build 9 (public FujiMod main `406f443d`, unpatched, SHA-256 `3ff7dd58…94ec4`), opt-in. Emulator only. **Classification: PARTIAL.**

* The supervisor is VERIFIED.
* The hang location is identified.
* The runner is not yet corrected.

B-20 keeps its M79 classification: resolved, stock behavior.

## 1. Supervisor

**Files.** `experimental/m80_supervisor/supervise.py`, with tests in `test_supervise.py`.

**How it runs a child:**

* Every experimental run starts as an **isolated child process** in its own process group.
* A reader thread records the child's last output.
* An external wall-clock watchdog ends **only that child's process tree** (`taskkill /T /F /PID <child>`) when either limit is reached:
  * the wall limit;
  * a silence limit.

  It works even when the child is blocked inside native code.
* No other process is touched.

**After the child ends,** the supervisor writes `OUT/manifest.json`. It records:

* the command;
* **the declared AUTO POWER OFF setting** (2MIN, 5MIN or OFF; a run without one is refused before it starts);
* start and end times;
* the exit code;
* the watchdog reason;
* the last output;
* the outcome.

**Outcomes:**

* `completed`;
* `supply-off` (the runner raised its supply-off error, so control returned);
* `failed`;
* `watchdog`.

A watchdog termination is **never** counted as successful shutdown handling.

**Runs.** `m60/qual80/run-one.sh` and `batch.sh` run every M80 experimental job through it. Each job's `NAME-apo.txt` is required.

**Tests:** 9 functions, 12 cases, all passed.

* normal completion;
* silent hang → watchdog;
* wall limit → watchdog;
* supply-off handled;
* other failure;
* undeclared AUTO POWER OFF refused (×4, with no manifest written);
* only the child tree is ended (a bystander process survives);
* CLI manifest;
* the output directory is left for the child.

## 2. Where build 9 hangs

**What M79 knew.** After stock AUTO POWER OFF, build 9's supply drops and the runner never returns. M79 bounded TRACE slices in virtual time (`pause_at_tick`) and checked `Board.power_supply()` after each slice; the run still hung.

**M80 diagnostic** (`m80-b9-idle-2min-stack`):

* The runner ran unchanged under `m59-experimental/m80/b9-stack/dump_run.py`, which makes Python's faulthandler dump every thread's stack every 60 s.
* Every dump after the stall shows the same frame:

```
fujimod/emulator/board.py:1328  screenshot   (native Board.screenshot)
experimental/m63_loader/run.py:440  sample   (TRACE sampler)
experimental/m63_loader/run.py:478  main
```

**Reading the dumps:**

* **The bounded `Board.run` slice returned.**
* The supply check after it did **not** raise.
* The process then blocked inside the native `screenshot` call.

So the hang is not the guest execution loop. It is a host observation call on a board whose display or supply has gone away.

**Build 9's source:**

* `emulator-boot` `screenshot` claims not to advance guest time.
* `session.run_window` returns when the board is powered off and has no wake deadline.

Why `scanout` then blocks was not established in M80.

**Against the brief's candidate causes:**

| Candidate | M80 |
|---|---|
| Blocking native extension call | **yes**: `Board.screenshot` |
| Guest execution loop waiting for progress | no: the run slice returned |
| Session waiting for a physical wake | not observed: no wake alarm or power key was queued |
| Python/Rust thread synchronization | not excluded: the blocked call is native |
| Callback that never returns | not observed |
| Runner assumes execution continues while off | partly: the sampler asks for a frame after every slice |
| Incorrect session state | not excluded: `power_supply()` did not report "off" before the blocked call |

**Upstream a private upstream change** (session power cycle, in build 9) documents `power_supply()` ("on", "off", "wake") and `power_on`. A host must re-read the board's inputs after any run that may cross a power cycle. The runner already checks `power_supply()`. It does not yet stop observing once the display stops presenting.

## 3. The seven cases

| # | Case | Run | Outcome | Classification |
|---|---|---|---|---|
| 1 | Normal run | `m80-g-shot-b9` (mod installed, shot, card saved, playback) | completed, exit 0 | VERIFIED (emulator) |
| 2 | Legitimate AUTO POWER OFF (2MIN) | `m80-b9-idle-2min`, `m80-b9-idle-2min-stack` | **watchdog**: silent 300 s after `R:150` in playback; control never returned | **BLOCKED**: the hang is in `Board.screenshot` (§2) |
| 3 | Explicit physical OFF | — | not run: the runner has no build 9 power-switch step | UNEXERCISED |
| 4 | Powered-off observation | — | unreachable while case 2 hangs | BLOCKED |
| 5 | Physical ON or modeled wake | — | `Board.power_on` exists in build 9; not run | UNEXERCISED |
| 6 | Runner cancellation | supervisor tests | the watchdog ends only the child's tree; a bystander survives | VERIFIED (host) |
| 7 | Long idle, AUTO POWER OFF OFF | `m80-b9-idle-off` | completed, exit 0 | VERIFIED (emulator) |

**Guest execution while the supply is off** stops by build 9's design (`advance_unpowered`, static reading). It was not observed in M80.

## 4. Rule until the runner is corrected

Long experimental runs on build 9 set AUTO POWER OFF to OFF first. Each run's manifest records the setting. Firmware power management is not disabled globally.

## 5. Next (M81)

Record `power_supply()` and the scanout state before each TRACE sample, and sample a frame only while a scanout output is presented. Then rerun cases 2–5.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

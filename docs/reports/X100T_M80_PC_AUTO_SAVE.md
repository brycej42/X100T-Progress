# X100T M80 — PC AUTO SAVE in our runner (Track D)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. No real wireless network was used. **Classification: BLOCKED in our runner.** M79's DEVELOPMENT-ONLY result (upstream's own test) stands.

## 1. Why it did not run

**Where upstream attaches the virtual PC.** Upstream's PC AUTO SAVE test (`crates/mcp-camera/src/camera/pc_auto_save.rs`, build 9 tree) attaches the virtual PC through the Rust `mcp-camera` harness, as its configuration's `"pc"` entry.

**What build 9's Python `Board` exposes** (the interface our runner drives), for `open_camera`:

* `access_point`;
* `phone`;
* `capability_reply`.

It exposes **no virtual PC**, so the PC that PC AUTO SAVE registers and imports to cannot be attached from our runner.

**What it would take:**

* a binding change in build 9 (a new experimental build);
* or driving upstream's harness with our mod plan.

Neither was done in M80.

**Our runner's wireless options.** `--access-point` is accepted only on builds 5 and 7 (`run.py`).

## 2. The 13 stages

| # | Stage | M80 |
|---|---|---|
| 1 | Virtual wireless device initialization | not run in our runner (M79: upstream harness) |
| 2 | Virtual PC availability | **BLOCKED**: not exposed to Python on build 9 |
| 3–13 | Association, discovery, registration, persistence, initiation, import discovery, PTP session, enumeration, transfer, completion, native completion | not reached |

**Byte comparison:**

* in our runner: not done;
* in M79 (upstream harness, stock firmware): the received photo equaled the card file byte for byte.

**Mod outputs:** not exercised.

## 3. Next

**M81 option:** a build 10 that exposes upstream's virtual PC through the Python `Board`, as builds 6–8 added the phone and access point.

That would be a new experimental build: opt-in, with the approved emulator untouched. Until then, long wireless runs also need the AUTO POWER OFF = OFF rule (X100T_M80_BUILD9_RUNNER.md §4).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

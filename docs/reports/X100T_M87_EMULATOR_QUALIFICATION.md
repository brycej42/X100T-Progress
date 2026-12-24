# X100T M87 — Which emulator proves what

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23. No emulator was built or changed in M87. All builds are local; nothing was contributed upstream.

| Build | Used in M87 for | Role |
|---|---|---|
| **Approved emulator** (`bd5b709e…`, unchanged) | Bracket photos, menus, favorites, names, FILM ROLL, long sessions, stacks | The reference |
| **Build 12** (`95d21805…`, unchanged) | Phone copies, electronic finder, RAW CONVERSION, the four-image compiler comparison, movie | Primary experimental build |
| Builds 4 to 11 | — | Kept unchanged; every hash checked |

## 1. Parity

M86 showed builds 11 and 12 agree byte for byte in 18 workflows. Build 12 has not changed since, and the same files are used here, so M87 did not repeat that
matrix. **No newer upstream emulator was adopted**, so there is no new parity to claim.

## 2. What was added to the test runner

`--image-work-ticks`, one option of build 12's own, is now reachable from our runner for the movie study (X100T_M87_MOVIE.md). It is off unless given, and every
report records it. The virtual phone client can now ask for reduced copies and thumbnails.

## 3. Still needed

* The B-22 patch: a screenshot after power-off hangs without it. Upstream's current head still has no check.
* The RAF preview correction in the **approved** emulator. A corrected copy of its decoder passes on the computer; changing the approved
  build itself needs its own full qualification (X100T_M87_RAF_PREVIEW.md).

## 4. Classes

The approved emulator and build 12 are never mixed in one comparison. Where a result rests on build 12 alone the report says so. Times are the
emulator's clock, not a prediction of the camera's speed.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

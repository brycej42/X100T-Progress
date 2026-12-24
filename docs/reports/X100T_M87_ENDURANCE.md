# X100T M87 — Long sessions

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23 and 24. Approved emulator, one continuous power-on per run, no restart and no memory reset between photos. AUTO POWER OFF stays at its 2 MIN; the camera is in use the whole time. **Emulated hours are not camera hours:** heat, battery and a real card are not modeled.

## 1. Runs

| Session | Photos saved | Camera clock | Working memory | Task 27 stack | Effects time, first and last photo |
|---|---:|---:|---|---:|---:|
| FILM ROLL 12, and one photo after it | **13 of 13** | 11 min | 13 taken, 13 returned | 1,760 | 5.50 s, 5.41 s |
| FILM ROLL 24, and one photo after it | **25 of 25** | 19 min | 25 taken, 25 returned | 1,760 | 5.50 s, 5.41 s |
| FILM ROLL 36, and one photo after it | **37 of 37** | 26 min | 37 taken, 37 returned | 1,760 | 5.50 s, 5.41 s |
| Two rolls of 36, one after the other | **72 of 72** | 48 min | 72 taken, 72 returned | 1,760 | 5.50 s, 5.41 s |
| 100 photos with menus, playback, Q menu and film changes between them | **100 of 100** | 70 min | 100 taken, 100 returned | 1,760 | 5.50 s, 5.27 s |
| Mixed: every film, slots, recipe, sizes, brackets | **36 of 36**, 1 RAF | 28 min | 30 taken, 30 returned | 1,760 | 5.49 s; the last photo has no effects |

In the first five, every photo had GRAIN, HALATION, COLOR CHROME and the other effects on. The FILM ROLL sessions ran on the image with the options built in, the 100-photo and mixed sessions on the
proposed default itself. The two rolls of 36 ran on the build just before the optical-finder fix (32 bytes larger); that fix touches only what the finder draws. FILM ROLL counted right to the end every time: the page read COMPLETE after the last frame, and a further photo saved normally.

## 2. Growth

**None found.**

| Measure | Result |
|---|---|
| Working memory | every lease returned in all 283 photos, none skipped |
| Largest free block, every tenth photo (first five) | between 1,260,288 and 1,297,152 bytes; at the end of the 100 photos 1,260,288 |
| Task 27 stack | 1,760 to 1,760 of 3,072 bytes, whatever the length |
| Lowest free stack | 344 bytes, stock's boot task, the same after 12 photos and after 100 |
| Effects time per photo | 5.27 to 5.50 s; it does not climb |
| Camera time from one photo to the next | two rolls of 36: 35.84 s for the first ten, 35.85 s for the last ten. 100 photos: 40.05 and 40.11 s |
| The saved files | all 283 decode to the end, no two alike, 4896x3264 (the mixed session also 65:24 and 4:3), each with the film that was set (`reports/m87-prov/roll/files.json`) |
| Emulator faults | none |

## 3. Between the photos

In the 100-photo session one step runs between photos, in turn: open and leave the shooting menu; open and leave playback; open and leave the Q menu; change the film
(VELVIA and ASTIA by turns). **Playback is visited only four times.**

The reason is a limit found here (B-31). **On stock without the mod, the emulated camera stops answering at its fifth or sixth visit to playback**: the picture stays and
no key works. One photo and three minutes are enough to show it.

| Run | Image | Stops at |
|---|---|---|
| `m87-roll-playstock` | stock, approved emulator, one photo | sixth visit |
| `m87-roll-uptime-stock` and `-apo` (AUTO POWER OFF: OFF) | stock, approved emulator | fifth visit |
| `m87-roll-mix24stock`, `m87-roll-mix23` | stock; the mod | sixth visit, after 22 photos, in both |
| `m87-play-stock12` | stock, experimental build 12 | fifth visit |

Five earlier tries at 100 photos failed and are kept: two never started (card size, menu row), one took a wrong menu and was stopped by hand, and two ended at this
playback stop (one with AUTO POWER OFF at OFF). AUTO POWER OFF was suspected first and cleared. What playback waits for was not found.

## 4. The mixed session

Thirty presses in one power-on: all twenty films with every effect on, C1 and C2 recalled, a recipe applied, 65:24 ULTRAFINE, 4:3 with RAW,
FILM SIMULATION BKT, CUSTOM SETTINGS BKT, one visit to playback, MENU and Q, AE BKT, then C7, saved without effects at the start.

**The last photo has no pixel different from the same photo on a camera that did none of this.** The twenty films carry twenty different film tags.
Runs `m87-roll-features` and `m87-roll-featuresref`. A first reference run took no photo by mistake and is kept as `-noshot`.

## 5. Not covered

* RAW CONVERSION, RESIZE, CROP and phone transfers inside a long session. Each ran in its own power-on on build 12 (X100T_M87_RAW_CONVERSION.md, X100T_M87_SMARTPHONE.md).

* A session longer than the longest above.
* More than four playback visits in one power-on (B-31).
* The largest free block is stock's, read at every tenth photo; the mod itself allocates nothing.
* An interrupted write in the middle of a long session. Card-full and cancelled transfers were run on their own.

## 6. A record that was lost

A mistake in a diagnostic script started the finished job list again for nine minutes. Every finished run folder refused to be overwritten, so photos, screens and results
are unchanged. The console text of four runs was replaced and is gone: `two36`, `mix23`, `uptime` and `uptime-stock`. Their figures here come from `run.json`.

| # | Question | Class |
|---|---|---|
| 69 | 24 photos complete? | VERIFIED (emulator) |
| 70 | 36 photos complete? | VERIFIED (emulator) |
| 71 | 72 photos complete? | VERIFIED (emulator) |
| 72 | 100 photos complete? | VERIFIED (emulator; playback visited four times only, B-31) |
| 73 | Longest continuous session? | VERIFIED (emulator) |
| 74 | Leaks or growth? | VERIFIED (emulator; none found) |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

# X100T M87 — FILM ROLL in the camera

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23. **An option, off by default** (`X100T_FILM_ROLL=1`). A working version now runs in the emulator; M86 had only a computer model.

## 1. How it works for the photographer

SHOOTING MENU, sixth page > **FILM ROLL**:

| Row | Choices |
|---|---|
| ROLL OFF / ROLL 24 LEFT / ROLL COMPLETE | START ROLL, FINISH ROLL, CANCEL ROLL |
| ROLL LENGTH | 36, 24, 12 |
| FILM RECIPE | CURRENT, C1 to C7 |
| LOCK RECIPE | ON, OFF |
| IMAGE REVIEW | OFF, ON |
| FRAME COUNTER | ON, OFF |

* **FRAME COUNTER** shows the frames left as white digits on a small dark box at the top left of live view, a place stock leaves empty.
  It is drawn only while a roll is loaded, so it goes when the roll ends. The menu row shows the count too.
* While a roll is loaded, its length, recipe and lock cannot change. A locked roll refuses film, COLOR, SHARPNESS, tone and NOISE REDUCTION changes from every
  stock menu; exposure, ISO and focus stay free.
* IMAGE REVIEW OFF uses stock's own IMAGE DISP. setting and puts the old choice back when the roll ends.
* The last frame and FINISH ROLL keep the recipe. **CANCEL ROLL puts back** the film, tones and effects that were set before.
* No photo is ever deleted or changed.

Seen on the rear screen and in the electronic finder: 24 when a 24-frame roll is loaded, 23 after one photo (`m87-fr-roll-6524`). It does not touch LINE or stock's icons.
In the optical view it is not drawn.

## 2. What counts as a frame

| One | Three | None |
|---|---|---|
| Single, RAW+JPEG | AE BKT | RAW CONVERSION |
| FILM SIMULATION, CUSTOM SETTINGS, ISO and WHITE BALANCE BKT | DYNAMIC RANGE BKT | RESIZE, CROP, transfer |
| Each frame of CONTINUOUS | | |

Counted in one run, in this order, with the page shown after each photo:

| Press | Left |
|---|---:|
| Roll loaded | 36 |
| Single | 35 |
| RAW+JPEG | 34 |
| FILM SIMULATION BKT | 33 |
| ISO BKT | 32 |
| WHITE BALANCE BKT | 31 |
| AE BKT | 28 |
| DYNAMIC RANGE BKT | 25 |

Seventeen photos and one RAF were saved. CONTINUOUS, RAW CONVERSION, RESIZE and CROP are covered by host tests only.

## 3. Whole rolls

Rolls of 12, 24 and 36 were each shot to the end in one power-on, then two rolls of 36 one after the other. After the last frame the page shows `ROLL COMPLETE`, the
counter goes, and the next photo saves normally without being counted. Figures: X100T_M87_ENDURANCE.md.

## 4. Interruption

The count is saved once per exposure in the settings file, which stock's own storage writes to two places in turn. A power cut can lose **at most the frame being taken**.
A roll belongs to the card it is shot on.

* **Power cut:** a 36-frame roll was cut off after two photos. After a cold start with the same card the page showed `ROLL 34 LEFT`, and 33 after the next photo.
* **CANCEL ROLL:** the photo after canceling a locked C3 roll equals, in every pixel, one from a camera with the same settings that never loaded a roll
  (`reports/m87-prov/roll/cancel.json`). A CUSTOM SETTINGS BKT shot during that roll also equals its three references.
* **IMAGE REVIEW OFF:** with stock's IMAGE DISP. at CONTINUOUS, no review appeared during the roll. FINISH ROLL put CONTINUOUS back and the next photo was reviewed
  again. Traced through stock's own setting call: OFF at START, CONTINUOUS at FINISH.

## 5. Why it stays an option

* MULTIPLE EXPOSURE, MOTION PANORAMA and movies were not run on a roll.
* A card swapped in the middle of a roll was not run.
* The counter was checked against stock's icons in the drive modes listed above, not against every display setting.

| # | Question | Class |
|---|---|---|
| 34 | Emulator implementation? | DEVELOPMENT-ONLY (complete menu and counting) |
| 35 | Roll lengths working | DEVELOPMENT-ONLY (12, 24 and 36) |
| 36 | Recipe locking? | DEVELOPMENT-ONLY (host tests on every stock write; menu shown in emulator) |
| 37 | Image review suppressed? | DEVELOPMENT-ONLY (yes; stock's own setting, put back afterwards) |
| 38 | Frame counter displays? | DEVELOPMENT-ONLY (rear screen and electronic finder) |
| 39 | RAW+JPEG one frame? | DEVELOPMENT-ONLY (yes; counted in the emulator) |
| 40 | FILM SIMULATION BKT one? | DEVELOPMENT-ONLY (yes; counted in the emulator) |
| 41 | AE BKT three? | DEVELOPMENT-ONLY (yes; counted in the emulator) |
| 42 | Interrupted roll recovers? | DEVELOPMENT-ONLY (yes; power cut and cold start in the emulator) |
| 43 | Cancellation restores? | DEVELOPMENT-ONLY (yes; the next photo is pixel-identical) |
| 44 | Still optional? | DEVELOPMENT-ONLY (yes) |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

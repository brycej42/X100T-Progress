# X100T M87 — CUSTOM SETTINGS BKT as a camera feature

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23. **In the proposed default** (`X100T_CUSTOM_BKT=0` leaves it out). One press takes **one exposure** and saves three JPEGs, each developed
with its own custom setting.

## 1. How a photographer uses it

SHOOTING MENU, sixth page > **CUSTOM SETTINGS BKT**:

| Row | Choices |
|---|---|
| BRACKET | OFF, ON |
| FRAME 1, FRAME 2, FRAME 3 | C1 to C7, each with its name if it has one. Repeats are allowed |

ON switches the camera's DRIVE to stock's FILM SIMULATION BKT and takes over its three frames. OFF returns to single shots.

* **FILM SIMULATION BKT is not replaced.** Any choice made on stock's own DRIVE list gives the bracket back to stock, and the page then shows OFF.
* The choices are kept in the settings file on the card, and survive power-off.
* X70's DRIVE entry was not copied. This body's DRIVE list has no free place that was proven here, so the feature lives in the menu.

## 2. What each frame takes from its slot, and what it cannot

| Varies per frame | Shared by all three |
|---|---|
| Film simulation, COLOR, SHARPNESS, HIGHLIGHT, SHADOW, NOISE REDUCTION | Shutter speed, aperture, ISO |
| Half-step tones, GRAIN, HALATION, COLOR CHROME, FX BLUE, CLARITY, VIGNETTE and the other effects | DYNAMIC RANGE, white balance and its shift |
| | IMAGE SIZE, aspect ratio, IMAGE QUALITY |

There is one exposure, so the right-hand column **cannot** differ. It stays as the camera was set when the shutter was pressed, not as the slot says.
The report states this because the menu, by the owner's rule on extra text, does not.

A favorite on a slot counts, just as when the slot is selected. A partial recipe changes only what it names. If the recipe file is missing, the slot's own stored
settings are used.

## 3. Against single shots

Every frame was compared, pixel for pixel, with a single shot taken on that custom setting (`reports/m87_tools/bracket_runs.py`,
`reports/m87-prov/bracket/summary.json`). Approved emulator, camera keys only.

| Test | Photos | Result |
|---|---:|---|
| C1 C2 C3, then C4 C5 C6, then C7 C7 C1 | 9 | All equal their single shots |
| C3 C2 C1 (reversed) | 3 | All equal |
| A single photo after the bracket, then stock's own FILM SIMULATION BKT | 4 | All equal photos from a camera that never used this bracket |
| Power off, cold start, bracket again without touching the menu | 3 | All equal; the page still shows ON, C3 C1 C2 |
| Two brackets with a favorite's recipe file missing from the card | 6 | All equal single shots taken without the file |
| IMAGE QUALITY with RAW | 1 JPEG and 1 RAF | One photo with the present settings, equal to the same photo without the bracket |

**26 of 26 comparisons: no pixel differs.** Film, exposure and the rest of the MakerNote and Exif are equal too. Every thumbnail belongs to its own picture.

* **RAW:** stock turns every bracket off in DRIVE while IMAGE QUALITY includes RAW. This bracket follows that rule; the page still shows ON, because stock
  keeps its own DRIVE choice too.
* **Full card:** `MEMORY FULL`, no file, exactly as stock.
* Three identical slots were compared through C7 C7 C1, where the two C7 frames are the same picture.

## 4. How it works

Stock's film bracket makes two copies of the photo's settings record, then develops all three. The mod fills each of the three records from its slot after stock has
copied them (0x119eb30, 0x119eb34). Per-photo identity (M86) then gives each JPEG its own effects, Exif and film icon. After Jake Teton-Landis's
custom-settings bracket for the X70, whose X100T port is by itsties
(a private upstream change); the slot reading, the menu and the DRIVE rule here are this project's.

## 5. Not covered

An exposure interrupted by pulling the battery inside the three saves was not run on the bracket. Card-full was. The optical finder and real shutter timing
are outside emulation.

| # | Question | Class |
|---|---|---|
| 17 | Dedicated native menu? | VERIFIED (emulator) |
| 18 | Any three slots? | VERIFIED (emulator; all seven slots shot; every ordered triple on the host) |
| 19 | One acquisition, three correct JPEGs? | VERIFIED (emulator) |
| 20 | Match independent references? | VERIFIED (emulator; 26 of 26, no pixel differs) |
| 21 | What varies? | VERIFIED (emulator; section 2, left column) |
| 22 | What is shared? | VERIFIED (emulator; section 2, right column) |
| 23 | Does RAW coexist? | VERIFIED (emulator; stock allows no bracket with RAW, so one photo is taken) |
| 24 | Original settings restored? | VERIFIED (emulator; the next single photo and stock bracket are identical to a camera that never used it) |
| 25 | Promoted or optional? | VERIFIED (promoted to the proposed default) |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

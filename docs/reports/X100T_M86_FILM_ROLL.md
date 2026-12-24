# X100T M86 — FILM ROLL: host model and menu proposal

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. **HOST-ONLY.** Nothing here is in the mod or was run in an emulator.

## 1. The model

`reports/m86_tools/film_roll_model.py` keeps M85's rules and its 27 tests and adds:

| Rule | Behavior |
|---|---|
| Counting | Each written acquisition counts once, by identity. A repeated completion notice uses no frame. |
| Several files, one press | RAW+JPEG and FILM SIMULATION, ISO and WHITE BALANCE brackets are one exposure. AE and DYNAMIC RANGE brackets are three. |
| Failure | A photo that was not written uses no frame. Power lost before the count is saved gives one extra frame, never one fewer. |
| Saving | Two alternating 64-byte records with a checksum on the card. A torn or damaged record falls back to the other. |
| Another card | The roll belongs to its card and resumes when that card returns. |
| Ending | The recipe in use before the roll returns, also after a power cut. |
| Photos | **Never deleted, hidden or renamed**, in any state. |

RAW CONVERSION, CROP and RESIZE make new files and use no frame.

B-27's result makes the native count possible: the capture stage names each photo's frame within a press
(X100T_M86_DEVELOPMENT_IDENTITY.md).

## 2. Menu proposal

One row, FILM ROLL, in the SHOOTING MENU (`reports/m86_tools/film_roll_menu.py`):

| Row | Values | While a roll is loaded |
|---|---|---|
| ROLL | OFF, 12, 24, 36 | shows the size; locked |
| SELECT RECIPE | the saved recipes | locked |
| LOCK RECIPE | ON, OFF | locked |
| IMAGE REVIEW | OFF, ON | may change |
| SHOW REMAINING | ON, OFF | may change |
| FINISH ROLL | asks first | ends the roll early as finished |
| CANCEL ROLL | asks first | ends it as incomplete |

ROLL stays unavailable until a recipe is chosen. A finished roll never restarts by itself.

## 3. Tests

`tests/test_m86_film_roll_model.py` 27, `tests/test_m86_menu_models.py` (FILM ROLL part) 9: all pass. M85's 27 are unchanged.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

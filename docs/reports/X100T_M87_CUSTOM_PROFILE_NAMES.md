# X100T M87 — Names for C1–C7

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23 and 24. **On in the proposed default** (`X100T_SLOT_NAMES=0` turns it off).

## 1. What it does

SHOOTING MENU > **CUSTOM SETTING NAMES**: choose a SLOT, add characters from a list with OK, DELETE to correct, then SET and confirm. The
name then follows the slot's number everywhere the slot is listed: `C3 STREET`.

| Place | Shows names |
|---|---|
| SELECT CUSTOM SETTING | yes |
| EDIT/SAVE CUSTOM SETTING | yes |
| CUSTOM SETTINGS BKT, FRAME 1–3 lists | yes |
| FILM ROLL, FILM RECIPE list (when that option is built) | yes |
| A menu row's short value | the number only: `C3` |

**C1–C7 always stays visible**, so a name can never hide which slot is meant.

## 2. Rules

| Case | Result |
|---|---|
| Length | up to 15 characters |
| Characters | A–Z, 0–9, `-`, `.`, space |
| Leading or trailing space, lower case, accents, quotes | refused when typed; ignored when found on the card |
| The same name twice | allowed: the number tells them apart |
| Empty | the slot shows C1–C7 again |
| Slot with a favorite and no name | the number. The favorite's name is shown on FAVORITE RECIPES |
| A damaged entry on the card | only that slot loses its name |
| A card from before M87 | works, no names. Its other entries are kept word for word |

## 3. Where names live

In a `custom_names` part of `FUJIMOD/SETTINGS.JSN`, written with the same backup and read-back as favorites. A name changes neither the
custom setting nor a recipe. Because the file is on the card, **names belong to the card**: another card shows its own.

The old obstacle (B-17) was that the settings record in the camera had no room. This route needs none.

## 4. On the emulated screens

Approved emulator, camera keys only, the proposed default image.

| Step | Shown |
|---|---|
| C3 named STR, C1 KODACHROME II-9, C5 STR as well | All three lists show them. The custom-setting lists have room for ten letters, so C1 reads `KODACHROME` there |
| Power off, cold start | The same names |
| C3: DELETE the last letter, DELETE all, SET | C3 is `CUSTOM 3` again on every list; C1 and C5 keep their names |
| Image with FILM ROLL built in: its FILM RECIPE list, then C6 named NIGHT | The list shows C1, C3 and C5 with their names (C6 is below the visible rows) |

Pictures: `reports/m87-prov/flow/rollnames.png`, `names.png`, `namesb.png`.

| # | Question | Class |
|---|---|---|
| 29 | Native names implemented? | VERIFIED (emulator) |
| 30 | Editable through native controls? | VERIFIED (emulator; character rows, not stock's keyboard) |
| 31 | Survive a cold boot? | VERIFIED (emulator) |
| 32 | Do bracket lists show the names? | VERIFIED (emulator) |
| 33 | Older records preserved? | HOST-ONLY (older, damaged and empty files) |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

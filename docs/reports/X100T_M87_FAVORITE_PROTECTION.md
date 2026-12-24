# X100T M87 — Asking before a favorite is replaced

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23 and 24. **On in the proposed default** (`X100T_FAVORITE_GUARD=0` turns it off).

## 1. What was wrong

A favorite links a recipe to one of C1–C7. Until M86 the camera replaced it without a word, and saving a custom setting over a linked slot
did nothing visible, because the link kept winning at the next recall.

## 2. What happens now

| Action | Before M87 | Now |
|---|---|---|
| FAVORITE RECIPES, a slot that already holds another recipe | Replaced at once | `REPLACE C3?`, the present favorite's name, OK or CANCEL. **CANCEL is selected first** |
| Stock's EDIT/SAVE CUSTOM SETTING on a slot with a favorite | Stock's own `CUSTOM 3 SET OK?`; the favorite stayed in charge | `REPLACE C3?` and the favorite's name, in stock's own dialog. OK saves the setting **and** removes the link, so what was saved is what is recalled |
| The same on a slot without a favorite | Stock's question | Unchanged |
| SAVE CURRENT, SAVE AS NEW, DUPLICATE | Always a new recipe file | Unchanged: no favorite can be lost |
| UPDATE RECIPE | Asks since M64 | Unchanged. The links stay and follow the updated recipe |
| Selecting a favorite | Applies it | Unchanged. The recipe file is not rewritten |

The recipe file itself is never touched by a replacement; only the link changes.

## 3. When something goes wrong

The links are kept in `FUJIMOD/SETTINGS.JSN`. M87 first writes the old text to `SETTINGS.BAK`, then the new text, then reads it back.

| Event | Favorite afterwards |
|---|---|
| CANCEL | The old one |
| The menu is closed, or BACK pressed, at the question | The old one |
| Power lost at any byte of either file | The old one or the new one, never neither |
| Card full, write refused, or the read-back differs | The old one, and an error |
| The settings file is deleted by the user | None. The backup does not bring it back |

Power loss was tried on the computer at 1-byte steps near the ends of both files and 7-byte steps between
(`tests/test_m87_settings_file.py`), with the camera's own C code.

## 4. On the emulated screens

Approved emulator, camera keys only, the proposed default image.

| Step | Shown |
|---|---|
| Rolloff made the favorite of C4, then Vignette Provia over it | `REPLACE C4?`, CANCEL selected |
| CANCEL, and leaving the menu | C4 still Rolloff |
| OK | C4 is Vignette Provia |
| Power off, cold start | C4 is Vignette Provia. With Velvia set, recalling C4 gives PROVIA, its film |
| `SETTINGS.JSN` cut in half by hand, `SETTINGS.BAK` whole | C4's favorite is read from the backup; the next change saves normally |
| Stock's EDIT/SAVE CUSTOM SETTING over C4, then CANCEL | `REPLACE C4?` and Rolloff; the link stays |
| The same over C1 to C7, OK each time | Seven questions, each with the right name. All links gone; after a cold start each slot gives its new film |

Pictures: `reports/m87-prov/flow/saves.png`, `savesb.png`, `guard.png`, `guardb.png`, `backup.png`.

| # | Question | Class |
|---|---|---|
| 26 | Overwrite warning implemented? | VERIFIED (emulator; both ways a favorite can be replaced) |
| 27 | Does cancellation preserve the favorite? | VERIFIED (emulator; CANCEL and menu close; write failures and power loss on the host) |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

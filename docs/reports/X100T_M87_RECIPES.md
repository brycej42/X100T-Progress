# X100T M87 — Recipes, favorites and custom settings C1 to C7

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23 and 24. Approved emulator, camera keys only, the proposed default image. The card holds two recipes: Vignette Provia and Rolloff.

## 1. All seven slots

Vignette Provia (PROVIA) was made the favorite of C1, C3, C5 and C7, and Rolloff (VELVIA) of C2, C4 and C6. After power-off and a cold start the list still
showed them, and each slot was recalled in turn. Film on the standard screen:

| C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|
| PROVIA | VELVIA | PROVIA | VELVIA | PROVIA | VELVIA | PROVIA |

**Seven of seven correct** (`reports/m87-prov/flow/slotsb-films.png`). A first version of this check looked at the cursor on RECIPES. That cursor follows recipes chosen
there, not slot recalls, so it proved nothing and was replaced. The bracket runs also shot all seven slots (X100T_M87_CUSTOM_SETTINGS_BKT.md).

Then stock's EDIT/SAVE CUSTOM SETTING was used over each of the seven favorites, with a different film each time. Every slot asked first. After OK all seven links
were gone, and after a cold start each slot gave the film saved in it: ASTIA, VELVIA, CLASSIC CHROME, ACROS, ETERNA, CLASSIC Neg. and PRO Neg. Hi (`saves.png`, `savesb.png`).

## 2. Each action on a recipe

| Action | Tested in M87 | Class |
|---|---|---|
| Save, recall | Recall on all seven slots; save over the favorite on all seven, then cold start; over an empty slot (host) | VERIFIED (emulator) |
| Make a favorite | All seven slots | VERIFIED (emulator) |
| Replace a favorite | The question, CANCEL, menu close, OK (X100T_M87_FAVORITE_PROTECTION.md) | VERIFIED (emulator) |
| Cold start | Favorites, names and recalled values read back | VERIFIED (emulator) |
| Partial recipe | Rolloff names only some values; the others stay | VERIFIED (emulator) |
| Reset a name | SET with no text returns C3 (X100T_M87_CUSTOM_PROFILE_NAMES.md) | VERIFIED (emulator) |
| New recipe, duplicate | Settings saved as NIGHT; Rolloff duplicated under the same name in a new file | VERIFIED (emulator) |
| Rename a recipe | NIGHT, the favorite of C2, became NIGHTS. The link stayed, also after a cold start | VERIFIED (emulator) |
| Update, compare | Vignette Provia updated: compared, it reads SAME AS CURRENT. NIGHTS reads 1 DIFFERENT, VIGNETTE, which is right | VERIFIED (emulator) |

## 3. Unusual values

Told apart by host tests that run the camera's own C code: a missing value, OFF, zero, a value equal to the default, a malformed value, one this version does not
know, and older files. A value that is missing leaves the present setting alone; OFF turns the effect off. Files from every older format still load, and saving
a favorite or a name does not rewrite any recipe.

## 4. A menu difference to know

On a card with no recipes four rows are hidden, so the rows below them move up. Settings and favorites are not affected.

| # | Question | Class |
|---|---|---|
| 28 | Seven profile workflows verified? | VERIFIED (emulator; assign, save over, cold start and recall on all seven; the other actions on one to three slots) |
| 33 | Legacy records preserved? | HOST-ONLY (every older settings format loads, and recipe files are not rewritten) |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

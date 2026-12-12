# X100T M64: UPDATE RECIPE

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-06. **Status: IMPLEMENTED AND VERIFIED (approved emulator, native input), except the write-failure path, which the emulator cannot reach (§4).** Classification: **native camera feature, emulator-verified**. Not verified on a camera.

## 1. What the user sees

- **Place:** SHOOTING MENU 6, after DELETE RECIPE. Like DUPLICATE RECIPE and DELETE RECIPE (M53), it is listed only while the card holds a recipe.
- **Choices:** the library's rows, with the RECIPES list's own labels.
- **Confirmation:** stock's SET-UP RESET dialog with the title UPDATE RECIPE, the question UPDATE RECIPE OK? and the note line FILE RECnnnnn.JSN (the file that will be rewritten), then OK and CANCEL.
- **OK:** the chosen recipe's file gets the live settings: film, dynamic range, white balance and shift, tone, color, sharpness, noise reduction and every mod value (grain, Color Chrome, clarity, light leaks, FILM BORDERS, NEGATIVE, DATE STAMP, MONOCHROMATIC COLOR). This is the same text SAVE CURRENT SETTINGS writes.
- **Kept:**
  - the file name (RECnnnnn.JSN or any other name the card uses);
  - the recipe's display name ("name"), copied raw from the old file, escapes included. A file without a name keeps its file title;
  - C1–C7 assignments in SETTINGS.JSN, which name files, not contents. A favorite can therefore be updated, unlike DELETE, which refuses one.
- **No helper text** was added. The note line only names the file.

## 2. Operation (`mod/x100t_fx_recipes.c`)

1. The no-card and no-recipe refusals come first, as for DELETE (status −40, −45).
2. **Read:** the file is opened for reading and read whole. It is kept in RAM (`update_original`, 4,096 bytes, the text buffer's size). The name is taken, and the live settings are serialized under that name. Refusals: a file that is too long, not a JSON object, a name of 64 bytes or more (−43); nothing to serialize (−50).
3. **Backup:** `RECIPES\UPDATE.BAK` is created (mode 1), written with the original and read back. Only if it equals the original byte for byte is the recipe opened for writing. Otherwise −48, and the recipe is not touched.
4. **Replace:** the recipe file is truncated and written (mode 1, as favorites rewrite SETTINGS.JSN), then read back. It must equal the new text and parse whole, with no partial recipe.
5. **Adopt:** only then do the library row, its label and every C1–C7 recipe naming that file take the new recipe, and the lists are published.
6. **Clean up:** UPDATE.BAK is deleted. A failed delete is reported in word 50; the update still stands.
7. **Restore on failure:** any write, read-back or parse failure at step 4 rewrites the original bytes from RAM and reads them back.
   - Status −47 if the restore verified.
   - Status −49 if the restore itself failed. UPDATE.BAK is then left on the card.
   - The library row is unchanged in both cases.
8. **Power loss during step 4:** UPDATE.BAK stays on the card with the original. The library lists only .JSN files, so it never shows it.

**Report:** `x100t_fx_update` (64 words at STATE + 0x1400). Words 0–34 hold the row (node, texts, list pair, record). Words 40–51 hold:

| Words | Fields |
|---|---|
| 40–44 | done, refused, failed, status, stage |
| 45–49 | position, number, planned, bytes, restores |
| 50–51 | bak, step |

**Setting and layout:**
- Setting 0x400, the first ID past the 32 the mod classified since M57 (all now used).
- The entries' classification span is 48 (`cmp r12, #48`; `x100t_fx_setting_slots[48]`, 0x400 = A, 0x401–0x40f stock's).
- The report block uses the free STATE gap 0x1400–0x2000 (`X100T_M64_MEMORY_ACCOUNTING.md`).

## 3. Tests

**Host:**
- `tests/test_m64_recipe_update.py` (11 tests): the row, setting and span; the slot table; rows 39–42; the block and plan; operation order (backup verified before the replace; only a verified file adopted; restore paths); name and file kept; refusals.
- **M64 corrections, none weakened:**
  - `test_m38_gates` undoes the 17 UPDATE hunks, then reproduces the M63 file;
  - `test_m53` (the first two rows unchanged, a third listed);
  - `test_m56` (CREATIVE EFFECTS row 42);
  - `test_m57` (48 slot entries, 0x400 = A).

**Emulator runs (`reports/m64_tools/update_jobs.py`, checked by `update_check.py`):**

**14 of 14 checks pass** (`reports/m64-prov/update-check.txt` and `.json`). The card is M49's library (A_PROV 0, B_CC 1 = C2, …).

**Live settings for every run:** ETERNA, grain STRONG SMALL, Color Chrome WEAK, clarity −2, MONOCHROMATIC COLOR +5 −3, set by native keys.

| Run | Result |
|---|---|
| `m64-u-update` | **Done once, status 0, no restore.** A_PROV.JSN keeps its file name and its name "Bright Provia". It holds the live settings (ETERNA, Strong, Small, Weak, −2, "WC +5 MG -3"). UPDATE.BAK was deleted; no file was added or removed; every other recipe file is byte-identical. A shot after applying it equals `m64-u-manual` (the same settings set by hand) pixel for pixel |
| `m64-u-update-b` | The kept card booted cold. The updated A_PROV, applied from the list, gives the same picture |
| `m64-u-fav` | B_CC (C2's file) updated with its name kept. SETTINGS.JSN is unchanged (C2 still names B_CC.JSN). After A_PROV was applied, recalling C2 through stock's SELECT CUSTOM SETTING gives the updated look |
| `m64-u-cancel`, `m64-u-back` | No update ran. A_PROV.JSN is unchanged and no UPDATE.BAK exists |
| `m64-u-nocard` | No card means no library, so the manage rows are not listed: row 38 opens CREATIVE EFFECTS (drive-06). Nothing ran |

**Confirmation as drawn:** UPDATE RECIPE / UPDATE RECIPE OK? / FILE A_PROV.JSN, then OK and CANCEL (`m64-u-locked-pass2`, drive-84).

**Write failure: an emulator boundary, recorded, not passed.**
- **`-pass1`:** a card write-protected at boot keeps stock's menu from opening, as in M50's `m50-save-locked`.
- **`-pass2`:** protected after boot (the new `LOCK` drive step sets the card's protect contact, an external input). After OK, the emulator refuses stock's CMD25 to the protected card as unmodeled.
- **`-pass3`:** a write data fault injected before the load is met by an earlier settings write. The emulator then refuses stock's error handling (`SD PIO without request`, as in M11).
- **Coverage instead:** the failure paths are covered by the host tier's order checks: the backup is verified before the replace; only a verified file is adopted; three verify failures restore; the restore reads back.

**Two navigation fixes, no feature change:**
- `m64-u-fav` first used `keys(film=0)` after the update. Its FILMROW step found the menu reopened on SHOOTING 6.
- `m64-u-nocard` first ejected the card mid-run, which turns the emulated camera's supply off.
- The first passes are kept as `-pass1`.

## 4. Not done

- A power cut during the replace was not simulated. The emulator's card has data faults only for multi-block transfers, and a recipe is one block.
- The write-failure, full-card and restore paths were not reached in the emulator (§3). A full card would show up as a backup write failure (−48).
- No physical camera run.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

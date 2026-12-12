# X100T M78 — recipe storage and duplicate-name semantics (§7-§8, §35-§36)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Emulator only, native keys only.

## 1. Result

* **One defect found and fixed.** A recipe could not be renamed to its own unchanged name when another file on the card held the same name. M77 refused this with −64 (TEXT_DUPLICATE). Two files can share a name: DUPLICATE copies a recipe's text, name included, and a card can be prepared that way.
* **Preserved (§7):** NAME RECIPE and the m77-n-twice reproducer. The M77 naming runs and `tests/test_m77_naming_and_builds.py` still pass.

## 2. Identity (§8: never by display name alone)

* **Storage identity** is the file name: `RECnnnnn.JSN`, or a card's own name such as `A_STREET.JSN`.
* **C1-C7 favorites** name files (`SETTINGS.JSN` `"recipes": {"c1": "A_STREET.JSN"}`).
* **The active recipe** is held by its file name (M67 `active_file`).
* **The display name** is the `"name"` key inside the file and is only compared at NAME and RENAME.

None of the M78 changes alters any of these.

## 3. Comparison rule (`fx_name_taken`, `mod/x100t_fx_recipes.c:3165`)

* **Exact match:** byte-exact over the whole length. A recipe at the `except` position is skipped.
* **Case:** the page offers only A-Z, 0-9, `-`, `.` and space. A card name with any other character (lower case, for example `"Half Tone"`) is cached with length −1 and never equals an entered name, so case never collides.
* **Whitespace:**
  * a leading or trailing space is refused before the lookup (−62);
  * inner spaces are significant (`STREET 400` ≠ `STREET  400`).
* **Maximum length:** 24 characters (RENAME_BYTES 25). The 25th character is refused (M77 `m77-n-max`). A card name of 25 or more characters is cached as −1 and is not opened for renaming (`D_LONG.JSN`, 26 characters).

## 4. The fix (`mod/x100t_text_entry.c`)

* `own_name(position, n)` is true when the edited text equals the chosen recipe's own cached name.
* SET now skips the duplicate lookup in that case: `!own_name(position, n) && fx_name_taken(...)`.
* A changed name, or NEW RECIPE, that equals any other recipe's name is still refused.
* Under `X100T_TEXT_ENTRY_DIAGNOSTIC` its only caller is compiled out and the helper is unused. The M76 pin allows exactly one `#ifndef X100T_TEXT_ENTRY_DIAGNOSTIC`, so the helper is not guarded. A re-recorded plan is byte-identical (`m59-experimental/m78/plan-check`).
* The accepted rename takes UPDATE's whole transaction (UPDATE.BAK, verify, replace, read back). The rewritten file is byte-identical, so the card is unchanged.

Code cost: +128 B (`plan-m78` 311,572 B against `plan-vig` 311,444 B).

## 5. Runs (card `reports/m78-prov/cards/duplicate.json` = M76's rename card + `E_DUP.JSN`, a byte copy of `A_STREET.JSN`)

Each case ran on `plan-name2` (M77) and `plan-m78`, build 4. Summary in `reports/m78-prov/name-runs.json`, tool `reports/m78_tools/name_check.py`.

| Case | Keys | M77 | M78 | Card after |
|---|---|---|---|---|
| unchanged name, unique (`same`, M76 card) | open STREET 400, SET | accepted (0) | accepted (0) | unchanged |
| unchanged name, shared, row A (`same-dup`) | open A, SET | **refused −64** | accepted (0) | unchanged |
| unchanged name, shared, row E (`same-dup-e`) | open E, SET | **refused −64** | accepted (0) | unchanged |
| changed to a held name (`change-dup`) | open C_NONAME, type STREET 400, SET | refused −64 | refused −64 | unchanged |
| NEW RECIPE with a held name (`new-dup`) | NEW, type STREET 400, SET | refused −64 | refused −64 | nothing written |
| trailing space (`edge-dup`) | open A, add space, SET | refused −62 | refused −62 | unchanged |

No run had an error, a missing file or an added file. Test: `tests/test_m78_duplicate_names.py` (3 tests).

## 6. Names created through DUPLICATE and imported duplicates

* DUPLICATE (`duplicate_read`) copies the source text verbatim into the next free `RECnnnnn.JSN`, so the copy has the source's name. Before M78, neither copy could be "renamed" to its current name. Both now can, and either can be renamed to a new unique name.
* Imported duplicates (`E_DUP.JSN`) behave the same. They load, list and are opened by file.

## 7. C1-C7 names and recovery (§35-§36)

* **C1-C7 names:** still deferred (B-17): settings format 3 has no room.
* **−47/−48/−49 recovery statuses:** NOT EXERCISED in M78, as in M77.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

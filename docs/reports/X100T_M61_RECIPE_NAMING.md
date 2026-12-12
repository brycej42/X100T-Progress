# X100T M61: native recipe naming (RENAME RECIPE and naming during SAVE CURRENT SETTINGS)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

2026-12-05. **Status: BLOCKED. Designed, not implemented.**
- No row, picker or keyboard was added, so no unfinished control is exposed.
- SAVE CURRENT SETTINGS, DUPLICATE RECIPE, DELETE RECIPE and favorites behave exactly as in M58.

## 1. Why it is blocked

- Both features need the native keyboard opened from a mod row, with a buffer of ours and a completion back to our menu.
- `X100T_M61_NATIVE_KEYBOARD.md` §4: the X100T's stock keyboard engine is mapped and works through its stock routes, but its only established host is the wireless application's state machine.
- Hosting it from SHOOTING MENU 6 is either a foreign-state hook or a partial replacement keyboard. The second needs separate approval.
- Ties' X100T keyboard (a private upstream change) has unknown permission and is not available locally.

**Progress since M53**, which had none of these established:
- the entry point;
- the buffer owner;
- the maximum length;
- confirmation;
- cancellation;
- return;
- reentry prefill.

## 2. Established limits (from native behavior and our code)

| Item | Value | Source |
|---|---|---|
| Stock character set | A–Z, 0–9, '-', '.', and a blank key; lowercase and symbol pages exist for the 32/63-byte fields | screens `m61-k-name-set`; tables `0x13910f4`, `0x1390ea8`, `0x13914cc` |
| Stock field lengths | 24 (NAME), 32 (`0x1ff`), 63 (`0x200`), 4 (sRGB prefix), 3 (Adobe prefix) | `X100T_M61_NATIVE_KEYBOARD.md` §2 |
| Recipe schema `name` | up to 63 characters | `mod/x100t_fx_recipes.c` `recipe_texts` |
| Camera library | 32 recipes (`LIBRARY_MAX`) | `mod/x100t_fx_recipes.c:1170` |
| Host library | 255 recipes (`MAX_RECIPES`) | `src/x100t_dev/recipe_library.py:22` |
| File identity | `RECnnnnn.JSN`, one above the highest listed number; never user text | M50 save route |

## 3. Policy for when the host exists (decided now, so nothing is truncated silently)

- **Field:** the 63-byte field `0x200` if its owner allows a caller buffer. This matches the schema's 63-character limit, so nothing is truncated.
- If only a 24- or 32-byte field can be hosted:
  - rename is offered only for names that fit;
  - a longer existing name is shown read only, with no keyboard opened;
  - stored names are never cut.
- **Characters:** a name containing a character outside the active keyboard's set is not opened for editing. Cancel then cannot change it, and an unsupported character can never be rewritten.
- **Empty name:** SET is refused, as an empty display name is not a recipe name.
- **Duplicate display names:** allowed. Identity is the file name, as for DUPLICATE RECIPE today.
- **Cancel / BACK:** discard the buffer, write nothing and return to the parent row.
- **Naming during SAVE CURRENT SETTINGS:**
  - open the keyboard prefilled with the proposed `RECnnnnn`;
  - SET runs the existing verified save route with the name;
  - cancel creates no file, because the save route is only entered after SET;
  - the 32 (camera) and 255 (host) limits and the existing refusals are unchanged.
- **Menu placement:** the action joins DUPLICATE and DELETE as a third action row in the same picker layout. If FAVORITE RECIPES' page has no eighth row, RECIPE MANAGEMENT becomes a subpage (`X100T_M61_COMPATIBILITY.md` §3). That page is not built until the action works.

## 4. Test matrix carried forward (none run; the feature does not exist)

- successful rename;
- prefill;
- empty;
- maximum length;
- unsupported characters;
- duplicate names;
- cancel;
- BACK;
- missing card;
- full card;
- failed write;
- interrupted write;
- cold boot;
- host editor read-back;
- favorite still assigned;
- photographic output identical before and after.

Transaction details: `X100T_M61_RECIPE_PERSISTENCE.md`.

## 5. Recipe editing and update-current

- Not started, as the brief orders: naming comes first.
- Jake's X70 recipe flows (local use only) were not adapted.
- No update or AUTO-UPDATE control exists. Recipes are never rewritten when live settings change.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

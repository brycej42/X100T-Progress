# X100T M61: recipe rename transaction and data integrity (design)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

2026-12-05. **Static analysis of our own code. No rename exists, so nothing here is a run result.**

## 1. What the camera writes today

| Operation | Card effect | Rewrites an existing recipe? |
|---|---|---|
| SAVE CURRENT SETTINGS | creates `RECnnnnn.JSN` after an open-for-read probe proves the name is unused; write, close, read back, compare. Only a verified file joins the library | no |
| DUPLICATE RECIPE | reads the chosen file's bytes whole and writes them as the next `RECnnnnn.JSN` through the same route | no |
| DELETE RECIPE | removes the chosen file after the stock confirmation | no (removal only) |
| Favorites | rewrites `SETTINGS.JSN` (C1–C7 → 8.3 file names) | no |

**Consequence:** a rename would be the first operation that rewrites an existing recipe file in place. Its replacement semantics are not yet established:
- whether the stock open-for-write truncates;
- what a short write leaves on the card;
- whether stock has a FAT rename primitive.

Atomicity is therefore **not** claimed.

## 2. Serializer and unknown fields

- **Camera:** the camera never re-serializes an existing recipe.
  - DUPLICATE copies bytes, so every field is kept, known or not.
  - A rename should do the same: splice only the `name` value into the file's own text. This is the smallest metadata update.
  - Film, white balance, WB shift, DR, tones, color, sharpness, NR, grain, halation, Color Chrome, FX Blue, clarity, light leaks, expired film, borders, date stamp, NEGATIVE, schema version and unrelated metadata would all be untouched byte for byte.
- **Host:** `src/x100t_dev/recipe_library.py:185` **refuses** unknown top-level keys rather than dropping them. So the host never discards metadata silently; it rejects the file.
- **Favorites** reference file names, so a display-name change cannot break them.

## 3. Proposed transaction (failure-safe without assuming atomicity)

1. Read the chosen file whole, as DUPLICATE does. Refuse a file longer than the text buffer.
2. Build the new text with only the `name` value replaced. Reparse it with the library's parser. Refuse it if anything other than the name differs in the parsed recipe.
3. Write the new text to a **staging file** (the next unused `RECnnnnn.JSN`, through the verified save route). The original is untouched.
4. Rewrite the original file with the staged bytes, then read it back and compare.
5. On success, delete the staging file. On any failure:
   - the original is either intact (failure before step 4 completes) or recoverable from the staging copy;
   - the library is reloaded from the card;
   - a truncated original is refused at load like any truncated file, and the staging copy remains a complete, valid recipe.
   - No unusable entry joins the library.

**Cost:** one extra file write per rename. The 32-entry camera limit needs one free number at step 3; when the library is full, rename is refused before step 3.

## 4. Not exercised

- missing card;
- full card;
- write-protected card (if the stock menu cannot reach it, it stays NOT-EXERCISED);
- interrupted write.

All wait for the implementation.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

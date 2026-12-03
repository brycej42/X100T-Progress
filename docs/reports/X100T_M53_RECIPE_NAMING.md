# X100T M53: native recipe naming

*X100T research and development by Bryce Joles.*

2026-12-01. **Native naming stays BLOCKED.** Saved and duplicated recipes keep the default and original names, and no keyboard was built. Evidence level: static reading of firmware 1.11, emulator menu surveys.

## Established

**Stock character sets for text entry** (static):
- `0x13910f4`: `ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 -.`
- `0x1390ec4`: `abcdefghijklmnopqrstuvwxyz0123456789 -.`

**How they are stored:**
- Each set is 39 characters, terminated by `0xff`, preceded by a type word (4).
- Around them sit layout records: three-word rows such as `3, 0x6c0, 0x6c0` (`0x1390e00`–`0x1390ea4`).
- A typed pointer table at `0x1390ed8` (`0x1390f04` type 1 count 21, `0x1390a18` type 2 count 49, `0x13913f4` type 3 count 16, `0x13914f8` type 4 count 9, `0x139185c` type 6) points into the same block.
- **No code literal references the block.** It is reached through other data or a computed base. Its owner and the screen that uses it are not identified.

**Character set:** uppercase or lowercase ASCII letters, digits, space, hyphen and period. That is narrower than what the host accepts in recipe names.

**Entry point:** not located.
- The character tables show stock has text entry. Which menu reaches it was not established; SET-UP is the likely place, unverified.
- Our drive tools could not reach SET-UP in emulation. From the tab column, row 6 is not accepted (`reports/m53-prov/attempts/m53-u-setup-tab-row6`). From the item column, the cursor wraps within SHOOTING (run `m53-u-setup`: 30 rows shown, SHOOTING 1–4 repeated).
- **Not established:** the buffer owner, capacity, encoding, maximum length, cursor behavior, confirmation and return.

## Why it stays blocked

Reusing stock's entry safely needs:
- its screen and state machine;
- the buffer it edits and who owns it;
- its length limit;
- how it confirms and returns;
- and that SAVE CURRENT SETTINGS can hand it a buffer of ours and get the text back without disturbing the setting stock normally edits.

None of these was established in M53. Building a replacement keyboard is out of scope.

## Unchanged behavior

- **New recipes** are named `RECnnnnn` (file and display name). A duplicate keeps the original's display name under a new `RECnnnnn.JSN`.
- **File names** never come from user text.
- **Names written on the host** are stored untouched.
- **The native list** shows the first 27 plain-ASCII characters. Stock's font draws `0xe100 + ASCII` and the list drops other characters for display only. The stored name is never changed; the renderer was not investigated further.

## Next steps

1. Drive SET-UP in emulation: find how stock's tab column reaches SET-UP 1–3 (a key or state our `to_row` does not model).
2. Open stock's text entry, once found, and watch writes from the first key, to find the buffer and its owner.
3. Find who reads `0x1390ed8` (a data watch from that entry).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

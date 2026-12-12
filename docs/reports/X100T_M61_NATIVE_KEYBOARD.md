# X100T M61: native stock keyboard

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

2026-12-05. Approved emulator, X100T 1.11, stock firmware paths. Mod build7 is loaded but not involved; the mod is unchanged since M58.

**Status:** the stock keyboard engine is mapped and driven end to end through two stock routes. It is **not hosted by the mod**, so no mod control uses it and no new control is exposed.

## 1. Upstream implementation: not used

- Ties reports a native stock keyboard for the X100T (`lib/text-entry/stock_keyboard.c`, eight stock tables) in a private upstream change, revisions `8c85ef9308` and `d236c995f7`.
- **Availability:** neither revision is in Jake's local checkout. Checked with `git --no-optional-locks cat-file -e` and `GIT_NO_LAZY_FETCH=1`: both are missing. They were not fetched.
- **Permission:** unknown.
  - The PR is unmerged and the repository is private, without a license.
  - Jake's local-use permission (2026-11-05) does not cover other contributors' unmerged code.
  - Ties' acknowledgment of our hue-stage report is not a source grant.
- **The component that needs clarification:** `lib/text-entry/stock_keyboard.c` and its X100T tables as of `d236c995f7`.
- No request was drafted or sent.
- Jake's X70 `lib/text-entry` (`x70_text_entry_open`, playback keyboard, scene `0x15e`) is authorized for local use. It was read as a reference only: the X70's keyboard scene structure is not the X100T's (§4).
- **Approach:** D (independent, from X100T code), with F for hosting.

## 2. The X100T engine (static, X100T 1.11)

| Element | Address or value |
|---|---|
| Key dispatch | `0x107b2c4` |
| Insert character | `0x107a834` |
| DEL | `0x107a538` |
| Cursor (arguments `0x23` left / `0x24` right) | `0x107a00c` |
| Initialize | `0x107c714` |
| Character lookups per page | `0x107a714`, `0x107a7a4` |
| Current item setting id, sub id, key index | `FUN_008a12d4`, `FUN_008a1234`, `FUN_008a1324` |
| Character for a key | `FUN_008a1600(id, key, 0, 1)` |
| Keys | `0x27` ←, `0x28` →, `0x29` DEL, `0x2a` SET; `0x24`–`0x26` specials |

**Fields and buffers**, the ownership of the stock text buffers:

| Field (setting id) | Use | Length | Buffer |
|---|---|---|---|
| `0x1c1`, subs `0x50`/`0x59` | wireless NAME | 24 bytes, editable after the fixed "FUJIFILM-" (cursor starts at 9) | `0xcbc578`, cursor `0xcbc568` |
| `0x1c1`, other subs | — | 14 bytes | `0xcbc569` |
| `0xbe` | — | 24 bytes | `0xcbc578` |
| `0x1c3` | Adobe RGB file prefix | 3 | `0xcbc6d4` |
| `0x1c4` | sRGB file prefix (DSCF) | 4 | `0xcbc6d8` |
| `0x1ff` | paged text | 32 | `0xcbc608`; page word `0xcbc628`: 0 upper (`0x13910f4`), 1 lower (`0x1390ea8`), else symbols (`0x13914cc`/`0x1391274`) |
| `0x200` | paged text | 63 | `0xcbc62e`; page word `0xcbc670` |

- **SET on NAME:**
  - `0x1079e20(0xcbc578, 0x18)` trims the buffer;
  - `0x8a090c(0xb1, len + 1, 0)` stores the length;
  - `0x8a095c(0xb0, 0xcbc578, 0)` stores the string.
- **Settings API:** `0x8a095c` sets a string, `0x8a096c` gets one; `0x8a090c` / `0x8a092c` set and get an integer.
- **Host:** the wireless application's state machine (state word `0x15eec34`; state table near `0x136d794`).
  - `0xfe80e8` handles GENERAL SETTINGS item `0xbd`: row 0 enters state `0x24`, sets cursor 9, initializes and draws `0x927`.
  - `0xfe81d8` routes keys to the engine.

## 3. Driven through stock routes (native input, approved emulator)

| Run | Route | Result |
|---|---|---|
| `m61-k-wireless` | SET-UP 3 > WIRELESS SETTINGS > GENERAL SETTINGS > NAME, then BACK out | the keyboard opens with the stock glyphs. The set is A–Z, 0–9, '-', '.' and one blank key. OK INPUT / BACK CANCEL. BACK restores GENERAL SETTINGS, then the parent |
| `m61-k-name-trace` | as above, with calls and a buffer watch on `0xcbc560–0xcbc700` | insert (`0x107a834`), cursor right (`0x107a00c`) and dispatch (`0x107b2c4`) traced. Each insertion wrote the cursor position in `0xcbc578` |
| `m61-k-name-set` | DOWN DOWN EXE_M inserts N at the cursor; UP UP to SET; EXE_M | `0x1079e20`, `0x8a090c(0xb1,…)` and `0x8a095c(0xb0, 0xcbc578, 0)` called. GENERAL SETTINGS shows `FUJIFILM-NX..` (`drive-21-panel.png`). Reentry prefills `FUJIFILM-NX100T-` with the cursor on the first editable character (`drive-26-panel.png`) |
| `m61-k-editname` | SET-UP 3 > EDIT FILE NAME (sRGB) | 4-character keyboard, A–Z and 0–9 (M54's route) |
| `m61-k-pcautosave` | SET-UP > PC AUTO SAVE SETTING | **refused by the approved emulator** at Wi-Fi MMIO `0xfff5102e`; kept as a failed attempt |
| `m61-k-editname-control-failed` | the same route under `--control` | "Row 11 not reached" (the stock control build's SET-UP row map differs); kept |

**Verified:**
- the stock renderer and glyphs;
- the character tables;
- the layout;
- the buffer and its maximum length for NAME (24 bytes);
- the cursor;
- insertion;
- selection;
- SET (confirmation);
- BACK (cancellation);
- parent-menu restoration;
- reentry with prefill.

**Not verified:**
- DEL: an early attempt pressed it by mistake, before the layout was known. Its effect was not isolated.
- The paged fields `0x1ff`/`0x200` were not reached by a route.
- Buffer lifetime outside the wireless app.

## 4. Why the mod cannot host it yet

- The engine has no stand-alone entry. Its draw and key routing belong to the wireless application: state `0x24`, handlers `0xfe80e8`/`0xfe81d8`, string `0x927`.
- Opening it from a mod row in SHOOTING MENU 6 would require one of:
  - (a) entering the wireless app's state machine from a foreign menu and returning, which writes another app's state;
  - (b) reproducing the app's draw and key loop around the engine, which is a partial replacement keyboard and needs separate approval.
- The X70's `x70_text_entry_open` uses a playback keyboard scene with a different structure. Mapping it to an X100T scene is unestablished.
- The result would also write through stock setting `0xb0`/`0xb1` (the camera's wireless name) unless a field without a stored setting is found. The 63-byte field `0x200` (buffer `0xcbc62e`) is the candidate. Its stock owner and route are not yet identified.

**Next step:**
1. Identify the stock screen that owns `0x1ff`/`0x200`.
2. Find whether its scene can be opened with a caller-supplied buffer and a completion callback, as the X70's playback keyboard is.
3. Do this before any mod row is added.

## 5. Screenshots

- Keyboard: `reports/custom-run/m61-k-name-set/drive-13-panel.png`.
- After SET: `reports/custom-run/m61-k-name-set/drive-21-panel.png`.
- Reentry: `reports/custom-run/m61-k-name-set/drive-26-panel.png`.
- EDIT FILE NAME: `reports/custom-run/m61-k-editname/`.

These show the stock feature only. No mod feature was completed, so no mod screenshot is claimed.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

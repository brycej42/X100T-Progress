# X100T M53: native recipe management (duplicate, delete; editing not yet)

*Recipe format and SETTINGS.JSN favorites follow Jake Teton-Landis's FujiMod. X100T research and development by Bryce Joles.*

2026-12-01. Evidence level: full emulated boots under the approved emulator, with disposable card images. No camera; nothing here says anything about physical SD card reliability. Machine-readable: `reports/m53-prov/m53.json` ("manage"), runs `m53-m-*`.

## What is new on SHOOTING 6

Six rows; a stock page holds seven, and there is no overflow:
1. FILM EFFECTS
2. RECIPES
3. SAVE CURRENT SETTINGS
4. FAVORITE RECIPES
5. **DUPLICATE RECIPE** (new)
6. **DELETE RECIPE** (new)

**How the two new rows work:**
- They are built as FAVORITE RECIPES is: a clone of stock's SET-UP RESET row, with stock's choice list and stock's shooting confirmation (screens in `reports/custom-run/m53-m-dup/`, `m53-m-del-fav/`).
- Their choices are the RECIPES list's own label texts, so they always name the library's rows. Both are listed only while the library holds a recipe.
- Each has its own setting (`0x3ea`, `0x3eb`; stock resolves a popup's records by group and setting), read as 0 with writes ignored, as `0x3e8` and `0x3e9` are.
- OK on OK queues the operation for the settings tick, when no other card request is in flight. CANCEL writes nothing.

| Operation | Route | Outcome (emulator) |
|---|---|---|
| DUPLICATE RECIPE | Read the chosen file whole, then SAVE CURRENT SETTINGS' route to the next free `RECnnnnn.JSN`: probe (never replaces), create, write, close, read back and compare, insert in file-name order | `REC00001.JSN` byte-identical to `B_CC.JSN`; library 10 → 11; every other file unchanged; the copy applied is pixel-identical to the original applied; listed after a cold boot |
| DELETE RECIPE | Stock's path delete request (`0x99a4a8`), then the file must fail to open before the row leaves the library | `A_PROV.JSN` removed, nothing else; library 10 → 9; SETTINGS.JSN unchanged; 9 after a cold boot |
| DELETE of a favorite | Refused: the note names the slot ("C2 USES IT: REMOVE IT FIRST") | Status −42; no file touched |
| DUPLICATE, 32 recipes | Refused: "LIBRARY FULL: 32 RECIPES" | Status −41 |
| CANCEL (either) | — | Every file byte-identical |
| No card | The rows are not listed (no library) | — |

**Duplicate display names:** a copy keeps the original's name, so the list shows the name twice, as the host allows. The file names differ.

**Deleting a favorite:** C1–C7 favorites are SETTINGS.JSN references (M50). Refusing the delete keeps every reference valid. Remove the favorite first (FAVORITE RECIPES), then delete.

**Failure behavior:**
- A failed read, write or verify leaves the original and the library as they were. A partly written copy stays on the card and is refused at the next load, as in M50.
- A delete that reports success while the file still opens is counted as a failure (`MAN_STILL_THERE`) and the row stays.
- Not run: write-protected and interrupted deletes. A write-protected card keeps stock's menu from opening (M50), and the M50 power-cut key covers the save store state only.

## The stock delete request

`storage_request_delete_path`, located on X100T at `0x99a4a8`:
- 39 of 40 words equal X70's routine at `0x996bfc` in FujiMod's decomp;
- the same callees, matching the addresses the mod already uses (media ready `0x99b910`, current task `0x9c5298`, request send `0x99e1cc`);
- the same request code `0x2c0a` and argument 56.

**Static match plus emulator behavior; not verified on hardware.**

## Editing: not implemented

A native EDIT RECIPE needs:
- a full page per recipe holding a bounded working copy;
- per-field stock choice lists;
- a save that replaces a file.

**SETTINGS.JSN rewriting** (M50) shows that create-or-truncate works with read-back verification, but no recipe file is replaced yet. A safe replacement (write and verify a new file, then delete the old one) needs the delete established here. Keeping the original file name would also need a stock rename; none was searched for in M53.

M53 spent its time on the persistence cause, duplicate and delete. **EDIT RECIPE is not exposed.** Live shooting settings remain untouched by every operation here.

## Memory

| Item | M52 | M53 |
|---|---:|---:|
| Mod image | 299,428 | **302,884** (+3,456: two operations, row publishing) |
| Image headroom | 28,252 | 24,796 |
| STATE | to `+0x29c0` | to `+0x2c00`: `x100t_fx_manage` (512 bytes, 128 words) |
| Menu data | 147,320 | + two nodes (32 records each), no new label texts |
| Scratch lease | 503,168 | 503,168 |

**Build flags:** management code stays at `-Os` and photographic code at `-O2`. The spill experiment stays off.

## Favorites, C1–C7

- **Unchanged and preserved:** the references, the seven slots, assignment, replacement and removal (M50; the M50 and M49 suites run in the full regression).
- **Renaming a referenced recipe:** does not arise natively; there is no native rename.
- **Editing a referenced recipe:** does not arise natively either; there is no native edit.
- **Duplicating:** never changes a reference.
- **Deleting:** is refused while referenced.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

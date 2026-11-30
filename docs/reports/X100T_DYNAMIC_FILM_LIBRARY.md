# X100T dynamic film library

*FujiMod and its card film rules by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-10. Emulator and host only. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION.**

## What changed

The fixed loader opened `FUJIMOD/FILMS/200.JSN` to `203.JSN` by name. Discovery now lists the folder and follows Jake's rules (UPSTREAM SOURCE FACT: `lib/film-storage/film_parse.c` `film_file_id`, `film_loader.c`, `lib/films/identity/identity.c`).

| Rule | X100T | Jake's X70 |
|---|---|---|
| Names | `NNN*.JSN` or `NNN*.JSO`, 7 to 12 characters, extension in any letter case | Same |
| IDs | 200 to 215 | 200 to 215 |
| Slot and native value | One slot per ID: value 24 + ID − 200 | Stored value is the ID; picker key `FILM_USER_KEY` |
| Capacity | 4 by default (IDs 200–203); a build may hold 1 to 16 | 16 |
| IDs above this build's capacity | Counted as `beyond`, not loaded | Loaded |
| Duplicate IDs | Every file with that ID stays out | Same |
| Corrupt or invalid file | That slot stays empty, counted | Same |
| Folders, volume labels | Not listed: stock's find-first filter 0 lists files only | Excluded by attribute |
| Order | Slots load in ID order; rows publish in that order | Lowest IDs first |
| Recipe reference | `film_simulation` names a **loaded** file, letter case aside; anything else refuses the file | Same lookup, among loaded films |
| Entries walked | 64 per listing | 48 |

The four existing values keep their meaning: file `200*.JSN` is value 24 exactly as `200.JSN` was. Existing cards, saved slots and recipes naming `200.JSN` to `203.JSN` behave as before (VERIFIED IN EMULATION, below).

## Code

| File | Change |
|---|---|
| `mod/x100t_fx_directory.c` | Discovery: listing with `*.*`, Jake's name rule (`fx_card_id`), slot claims, duplicate marks, report at STATE `+0x2200` |
| `mod/x100t_fx_recipes.c` | Loader reads each claimed file; `loaded_card` resolves recipe names; `forget` makes every load replace the last; fixed name table removed |
| `mod/x100t_fx_settings.c` | Load gate: REC and stock's media check, every 64th tick; diagnostics in store words 12–14 |
| `mod/x100t_film_processing.h` | `FILM_CARDS` a build parameter (1–16), `FILM_VALUE_LIMIT`; default adapter rebuilds byte-identical (`3196e658…`) |
| `mod/x100t_still_entry.S` | Tile icon bound 64, matching `FX_TILE_ICONS` |
| `src/x100t_dev/*` | `X100T_FILM_CARDS` sets plan, effects build and adapter build together; runs refuse a capacity mismatch |

Image: 270,016 bytes at capacity 4 (268,640 at milestone 09).

## Startup

The load runs on the next settings tick after it is requested, and now only when stock reports REC (UI 3, system 1) and its own media check passes. In emulation the host installs the mod after boot, so the gate passed at once on task 33 in every run with a card. Without a card it waited (reason 1, `dd-nocard`) and the UI stayed responsive. Whether starting the listing during stock's own startup is safe was **not tested**: the mod is never installed before REC in these runs. The gate is what makes an earlier install wait.

## Reload

Card films load once per load request: at boot in practice. A load replaces the previous one completely. There is no reload on card insertion; on this body removing the card powered the camera off under emulation (`dd-eject`: stock released its power hold), so a card change is a cold boot.

## Results

`X100T_DIRECTORY_LOADER_VALIDATION.md`, `X100T_CARD_STORAGE_LIFETIME.md`, `X100T_CARD_FILM_CAPACITY.md`.

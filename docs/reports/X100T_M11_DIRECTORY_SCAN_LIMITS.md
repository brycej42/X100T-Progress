# X100T milestone 11: directory scan limits

*FujiMod's `lib/directory` and card film rules by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-10. Emulator and source. Code `mod/x100t_fx_directory.c`.

## What 64 was

| Candidate | Finding |
|---|---|
| Firmware packet limit | No: find-next (`0x2c07`) returns one entry per request; the walk continues until stock's end status 6 (VERIFIED THROUGH EMULATION, 302 entries walked) |
| Directory handle limit | No evidence of one: stock keeps one cursor, advanced by each find-next |
| Memory limit | No: nothing is kept per entry; only the claimed name per slot (13 bytes × slots) |
| **Our own cap** | **Yes**: `MAX_SCANNED`, so a walk always ends. Jake's X70 lister keeps 48 entries |

## Change

`MAX_SCANNED` 64 → 1,024. The walk still ends at the bound with status −1, reported in the discovery report, so a truncated listing is visible. Entries are classified as they arrive (Jake's `film_file_id` rule); unrelated files never use slot capacity. Duplicate handling is unchanged and independent of order: a second file with a claimed ID marks the ID duplicated, and both stay out.

## Results (VERIFIED THROUGH EMULATION, image with the new bound)

| Run | Folder | Seen | Status | Films loaded | Shot |
|---|---|---|---|---|---|
| `dd-crowd` (M10, bound 64) | 66 other files, then 2 films | 64 | −1 | **0** | |
| `sc-crowd66` | Same layout | 68 | 6 | `0b11` | Film 24, photo saved |
| `sc-crowd300` | 300 other files, then 2 films | 302 | 6 | `0b11` | Same |
| `sc-crowd1100` | 1,100 files | **BLOCKED** | | | The card tool refuses a directory larger than one cluster |

So the bound can no longer be reached with folders this project's tooling can build. Order: entries came back in creation order in every run; the loader's result does not depend on order.

## Cost

Each entry is one storage request; 302 entries completed within the existing 40,000,000-instruction window after install. Not measured more finely.

## Supported folder conditions

Up to 1,024 entries in `FUJIMOD/FILMS`, 8.3 names. Long file names remain untested (card tool).

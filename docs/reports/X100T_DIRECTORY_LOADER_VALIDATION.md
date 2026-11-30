# X100T directory loader validation

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-10. Fresh emulated boots of the milestone 10 image (270,016 bytes) unless noted; references are the fixed loader's runs `cf-*`. Comparisons are decoded JPEG pixels (files differ in 3 EXIF bytes). Records: `reports/custom-run/discovery10.json`; cards in `reports/native-recipes/m10/`. Commands: `python reports/discovery_batch.py discovery|life1|life2`, `python reports/discovery_compare.py`.

## Interface (VERIFIED IN EMULATION unless noted)

| Item | Finding |
|---|---|
| Open, enumerate, close | Stock find-first `0x2c06` and find-next `0x2c07` through `storage_send_request_packet`; stock's terminal status 6 ends the walk and releases its cursor |
| Pattern `*.*` | Works: all files seen (`dd-mixed`: 7 of 7) |
| Handle ownership | Stock's single directory cursor; payloads static because stock reads them after the request returns |
| Name encoding | 8.3 names, upper case from the card tool; extension compared without case |
| Long file names | **BLOCKED**: the card image tool refuses a name with spaces (`dd-long`: "Expected up to eight valid ASCII path components") |
| Memory | Names 13 bytes per slot in the report; details buffer 104 bytes; no allocation |
| Lifetime of names | Report memory, cleared at each listing; loader reads them in the same load |
| Concurrency | Listing, then file reads, then `SETTINGS.JSN` and recipes, all sequential through callbacks |
| Task | The load started on task 33 in every run |

## Results

| Run | Card | Directory report | Loaded mask | Pixels against reference |
|---|---|---|---|---|
| `dd-same-200/201/203` | `200.JSN`, `201.JSN`, `203.JSN` | seen 3, claimed `0b1011` | `0b1011` | 0, 0, 0 against `cf-200/201/203` |
| `dd-jake-200` | `200BARNG.JSN`, `201SWAP.JSO`, `203SKIP.JSN` | claimed `0b1011` | `0b1011` | 0 against `cf-200` |
| `dd-jake-recipe` | Recipe names `201SWAP.JSO` | | | 0 against `cf-recipe` |
| `dd-jake-recipe-bad` | Recipe names absent `202.JSN` | Recipe refused | | 0 against `cf-recipe-bad` |
| `dd-dup` | `201A.JSN` and `201B.JSN` | duplicates 2 | `0b0001` | 0 for film 200 |
| `dd-mixed` | Two films, `README.TXT`, `NOTJSON.JSO`, `199X.JSN`, `204.JSN`, `212CNCV3.JSN` | seen 7, ignored 3, beyond 2 | `0b0011` | 0 for film 200 |
| `dd-corrupt` | Truncated `200.JSN`, valid `201.JSN` | claimed `0b0011` | `0b0010` | 0 for film 201 |
| `dd-empty` | Folder with `README.TXT` | status 6, ignored 1 | 0 | Menu reopened |
| `dd-nofolder` | No `FILMS` folder | status 6, seen 0 | 0 | Menu reopened |
| `dd-crowd` | 66 other files first, then 200 and 201 | **status −1 at 64 entries; films not reached** | 0 | Menu reopened |
| `dd-nocard` | No card | Gate waited (reason 1), no load | 0 | Menu reopened |
| `dd-reload` | 20 more loads in one session | Each: claimed `0b1011`, card idle, store idle | `0b1011` ×20 | 0 against `cf-200` after them |
| `dd-switch-ns` | Seven film switches, menu | | | Menu reopened |
| `dd-switch3` | Four switches, then a shot | | | 0 against `cf-200` |
| `dd-eject` | Card removed in REC | Stock released its power hold: supply off | | Camera off |

## Failures, not hidden

| Run | What happened | Classification |
|---|---|---|
| `dd-switch` | Seven switches, menu, then the shot: the host process crashed with an access violation, twice. The menu screen after the switches was captured | Emulator host crash. Four switches with a shot, and seven without, both pass. Not a firmware result |
| `dd-fault-once`, `dd-fault-many` | A read CRC fault made stock recover with an SD PIO access the emulator refuses ("SD PIO without request") | Emulator model gap. Storage fault recovery cannot be qualified with this model |
| `dd-long` | Card tool refused the long name | Tooling gap |
| First batch | Ended by the host (exit `0x40010004`), outputs moved to `reports/custom-run/killed-m10/` | Not counted |

## Limits found

- More than 64 entries in `FUJIMOD/FILMS` before the films hides them (Jake's X70 walks 48). INFERRED rule for users: keep the folder to film files.
- Capacity 4 by default; IDs 204–215 counted, not loaded.

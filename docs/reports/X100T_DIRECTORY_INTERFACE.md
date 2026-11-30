# X100T directory listing

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-06. Stock code under emulation. Tested in isolation: **the fixed loader still reads `200.JSN` to `203.JSN` and does not use this listing.**

## Interface

`mod/x100t_fx_directory.c` follows Jake's `lib/directory`, files only (filter 0). It lists `FUJIMOD\FILMS\*.JSN` once after loading and writes a report at STATE `+0xf88`.

| Item | X100T | Evidence |
|---|---|---|
| `storage_send_request_packet` | `0x99e1cc` | Verified: 18 of 18 normalized words equal X70 |
| `storage_check_media_ready` | `0x99b910` | Verified: first 40 of 40 words equal |
| `dispatch_current_task` | `0x9c5298` | Verified: 12 of 12 words equal |
| Codes `0x2c06`, `0x2c07` | Same | Verified by the listing running through stock's own task; no `movw` of either constant exists on either body, so not read statically |
| Payload layout | Same as X70 | Verified by behavior: `path[32]`, `pattern[16]`, details name field 48 bytes |
| Filter 2, all entries | Not ported | Needs stock FAT cursor symbols, unlocated |

Payloads and the details buffer are static, because stock reads them after the request returns.

## Results

| Run | Status | Seen | Kept | Refused | Note |
|---|---|---|---|---|---|
| `d-four` | 6 | 4 | 4 | 0 | `200.JSN` to `203.JSN`, in order |
| `d-many` | 6 | 11 | 8 | 3 | 11 `.JSN`; `README.TXT` and `NOTJSON.JSO` filtered by stock's pattern; 3 past the cap of 8 |
| `d-empty` | 6 | 0 | 0 | 0 | Folder without a match |
| `d-absent` | 6 | 0 | 0 | 0 | No folder: same status as empty |
| `d-nocard` | 2 | 0 | 0 | 0 | Media check refuses before any packet |

Status 6 is stock's end of listing. Limits: 64 entries walked, 8 names kept, 12 characters each. A repeated name is dropped and counted, though FAT cannot produce one here, so that branch is untested under emulation.

## Open

- `.JSO` is what Jake's listing also accepts; stock's `*.JSN` pattern excludes it, so a replacement needs a second pass or a wider pattern.
- Long file names, exFAT and very full folders are untested.
- Invalid names and IDs are left to the loader's rules, which are not joined to this yet.
- Replacing the fixed loader needs a table beyond four cards, and more picker rows than the plan holds. **Not done.**
- Cached buffers: the details buffer is ordinary memory under an emulator without a cache model for this path. Physical behavior is Unknown.

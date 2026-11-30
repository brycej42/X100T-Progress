# X100T milestone 10 test report

*FujiMod by Jake Teton-Landis. Contributed implementations by Taylor Chapman. Imaging research by Christopher Rudmin and MariMul. X100T research, testing and development by Bryce Joles.*

2026-11-10. Emulator and host only. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION.**

## Baseline

| Item | Value |
|---|---|
| Suite at start | 1,161 passed, 0 failed, 0 skipped, 160.04 s (`reports/pytest-m10-baseline.log`) |
| Firmware | `FPUPDATE.DAT` SHA-256 `8C84B29E…F3DD3D` |
| Sources | Unchanged since milestone 09's end record (`records/m10-start/sources.sha256`) |
| Reference checkout | `HEAD `<private rev>`, status unchanged; full uncapped scan: 0 of 488 differences outside `.git` |

## Final suite: 1,239 passed, 0 failed, 0 skipped

`reports/pytest-m10-final.log`, 177.03 s. Smoke: 1,183 passed, 56 deselected, 118.92 s. Tiers and attributes: `X100T_TEST_INVENTORY.md`.

## Fresh emulator qualification (final image, 270,016 bytes)

| Area | Runs | Result |
|---|---|---|
| Discovery equals the fixed loader | 3 | 0 differing values against `cf-200/201/203` |
| Jake-style names, recipe by file name | 3 | 0 against references |
| Duplicates, mixed names, corrupt file, empty and absent folders, crowded folder, no card | 7 | As designed; crowded folder hides films after 64 entries |
| 20 reloads, film switching | 3 | 0 against `cf-200`; card idle after every load |
| Lifecycle: C3, recipe, file gone, file back, all across cold boots | 9 | All 0 against references |
| Capacity 16 | 4 | Mask `0xffff`; value 39 picked, processed, saved and recalled; 0 differing values |
| Power cuts through an effects save | 20 | Always one whole record: previous (9 cuts) or new (1) |
| Load writes nothing | 2 | Card byte-identical after a load and after 5 reloads |
| Checkpoint qualification | 3 | 23 of 23 checks; installed digest `67621433…` in two independent boots; import exact |

Details: `X100T_DIRECTORY_LOADER_VALIDATION.md`, `X100T_CARD_STORAGE_LIFETIME.md`, `X100T_CARD_FILM_CAPACITY.md`, `X100T_STORAGE_FAULT_QUALIFICATION.md`.

## Failures

| Run | Classification |
|---|---|
| `dd-switch`, twice | Host crash after seven switches and a shot; shorter sequences pass |
| `dd-fault-once`, `dd-fault-many` | Emulator refuses stock's SD recovery access |
| `dd-long` | Card tool refuses long names |
| First cut series (11 runs) | The effects menu change never started a save on a fresh recipe card; nested menu stayed open. Rerun on the effects-file card passed. **Open** |
| 26 runs ended by the host or a session end | Outputs kept in `reports/custom-run/killed-m10/`, not counted |

## Integrity

- No C source changed while a batch ran: the C edits came before every emulator batch; later edits touched only tests, reports and documents.
- `tools/arm_corpus.py` was not run from the reference checkout.

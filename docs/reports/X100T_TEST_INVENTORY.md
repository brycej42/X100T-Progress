# X100T test inventory

*X100T research and development by Bryce Joles.*

2026-11-11 (milestone 11). Generated list: `reports/test-inventory.json` (`python reports/test_inventory.py`), one row per collected test with its attributes. Suite log: `reports/pytest-m11-final.log`.

## Totals

| Item | Count |
|---|---|
| Collected | 1,285 |
| Passed | 1,285 |
| Failed | 0 |
| Skipped | 0 |
| Tests without an assertion (body or a called helper in the module) | 0 |

## Tiers: mutually exclusive

Each test module belongs to exactly one set in `tests/conftest.py`; the 8 host-fake checkpoint tests moved in milestone 10 from a replay module to `test_board_checkpoint_host.py`, which removed the only overlap.

| Tier | Mark | Tests | Launches emulator | Uses checkpoint | Replays recorded output | Host only | Runs firmware code | Historical fixture |
|---|---|---|---|---|---|---|---|---|
| Fresh emulator boot | `boots` | 56 | Yes | No | No | No | Yes | No |
| Recorded-run replay | `replay` | 824 | No | Records of checkpoint runs, read only | Yes | Yes | No | Yes |
| Host compiled code | `host` | 282 | No | No | No | Yes | No: mod C compiled for the host | No |
| Static and unit | none | 123 | No | No | No | Yes | No | Firmware image read |
| **Total** | | **1,285** | | | | | | |

The smoke run (`-m "not boots"`) is the last three tiers: 1,229 tests. Milestone 11 added 29 static icon tests and 17 replays.

## Change since milestone 09

| Item | Tests |
|---|---|
| Milestone 09 | 1,161 |
| Discovery host tests, `test_card_discovery.py` | +40 |
| Card film library replays, `test_card_film_library.py` | +33 |
| Checkpoint replays now cover both builds | +5 |
| **Milestone 10** | **1,239** |

Milestone 09's category note said "replay 777 includes the 8 host-fake checkpoint tests"; those categories overlapped. With the move, its counts read: host 242, replay 769, boots 56, static 94.

## Emulator work outside pytest, this milestone

Counted from run records, not tests. A replay test reading a run does not repeat the boot.

| Item | Count |
|---|---|
| Fresh boots, modified firmware, completed | 57: discovery 18, lifecycle 9, capacity 4, storage 23, checkpoint processes 3 |
| Fresh boots, unmodified stock | 2: register writers, DMA map |
| Checkpoint restores | 32 of `installed` in `q-m10`, plus nested and portable restores |
| Storage fault runs | 22: 10 cuts, 10 boots after them, 2 read-only checks |
| Independent negative controls | 11 checkpoint controls; discovery negatives: duplicate, corrupt, mixed names, empty, absent folder, crowded folder, no card, recipe naming a missing film, file gone after save |
| Failed or killed, not counted | 2 fault runs (emulator refusal), 2 switch runs (host crash), 1 long-name run (card tool), 21 in a batch ended by the host, 5 at a session end, 11 in a cut series whose save never started |

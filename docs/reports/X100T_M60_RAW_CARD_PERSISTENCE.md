# X100T M60: RAW card capacity and persistence

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

2026-12-05. Approved emulator only (sha `bd5b709e…`, unchanged). Each run uses a disposable card under `reports/custom-run/`.

## 1. Correction of the standing description

- **M59's description:** "a RAW+JPEG card fails to boot with `SD write exceeds sparse allocation bound`" (`X100T_M59_HANDOFF.md` item 5, `X100T_M59_BLOCKER_RESOLUTION.md`).
- **Why it is wrong:**
  - A RAW+JPEG card restarts. In `m60-r-rawrestart-noshot`, the M59 RAW card cold-boots to REC, powers off through the stock sequence and keeps both files.
  - The same refusal occurs with **no restart at all**. In `m60-r-raw-two-shots`, the second RAW+JPEG shot in one session is refused.
- **Correct description:** the run's card carries a host sparse-allocation budget of 81,920 retained sectors (40 MiB). One RAW+JPEG shot retains about 67,250 sectors, so a second RAW write in the same card's lifetime exceeds the budget.
- **Classification:**
  - not a firmware defect, a card-model defect, a mod defect or a restart defect;
  - a workspace test-fixture capacity setting.
- The emulator's refusal is correct behavior for the budget it was given.

## 2. The capacity layers, measured

Values are read from the saved card images through the emulator's own `CardMedium` (MBR, FAT32 boot sector and the full FAT).

| Layer | Value | Source |
|---|---|---|
| Advertised logical capacity | 8,388,608 sectors = 4 GiB (SDHC) | `card.bin` `sectors`; `blank()`/`formatted()` option `sectors` |
| Partition | type 0x0B FAT32, start 8,192, 8,380,416 sectors | MBR |
| Filesystem | 130,816 clusters × 64 sectors (32 KiB); FAT at 14,338 (1,023 sectors); data at 16,384 | boot sector, `geometry()` |
| Filesystem free space | factory card 130,815 clusters free = 4,286,545,920 bytes. After 3 RAW+JPEG pairs, 127,657 free = 4,183,064,576 bytes (FSInfo reports "unknown", 0xFFFFFFFF; counted from the FAT) | FAT |
| **Sparse allocation budget** (`max_dirty`) | **81,920 sectors** on every card prepared by the workspace. It is a host limit on how many distinct nonzero sectors the model retains; it is not visible to the firmware | `card.bin` `max_dirty` |
| Allocated (retained) sectors | factory 9; after 1 RAW+JPEG ≈ 67,250; after 2 pairs 134,486; after 3 pairs 201,723 | `len(data)` |
| Saved-media size | factory 9,558 bytes; after 3 pairs 304,661,244 bytes (≈ 1,510 bytes per retained sector) | `card.bin` file size |
| Host memory | in-process sparse map ≈ 512 bytes of data + map overhead per retained sector. Saving serializes the whole map (above) | — |

**Per-shot use:**
- One FINE+RAW pair writes a 33,166,848-byte RAF (64,779 sectors) and a JPEG of about 1.27 MB (2,477 sectors), plus FAT and directory sectors.
- One RAW-only shot retains about 64,765 sectors (`m60-r-rawonly-budget`: 129,530 after two).

## 3. Source of the 81,920-sector limit

- The card is prepared in workspace `tools/emulator/prepare/storage_factory.py:25`:
  ```python
  budget = min(1 << 21, 65536 + sum((len(data)+511)//512 for _,data in files) + 16384)
  if max_dirty_sectors is not None:
      budget = max_dirty_sectors
  ```
  - For an empty card that is 65,536 + 16,384 = 81,920.
  - The function already accepts an explicit `max_dirty_sectors`: this is the supported configuration input.
- The stock-formatted base card `reports/card-1/card.bin` was prepared once with that default and stores `max_dirty` 81,920. Every run restores it, or a card saved from it, so the default travels with the card.
- The emulator enforces the budget:
  - `CardMedium.blank()` refuses 0 and anything above 2^21 sectors;
  - a write that would retain more sectors fails with `SD write exceeds sparse allocation bound` and changes nothing.
- The emulator also refuses writes past `sectors` regardless of the budget.

## 4. The correction

**Supported configuration, no bounds removed:**
- `still_effects.py --card-budget N` rebinds the starting card's `max_dirty` to N before the card is attached (`rebind_card_budget`).
- The rebinding refuses:
  - an unexpected card format;
  - a budget below the sectors already retained.
- It verifies through the emulator that capacity, file tree and revision are unchanged.
- It does not touch:
  - capacity (`sectors`), the partition, the filesystem or files;
  - the write-past-capacity check;
  - the budget check itself.
- Nothing is discarded or recreated. Without the option every run behaves exactly as before, so frozen inputs and golden tests are unchanged.

**Justified budget: 327,680 sectors (160 MiB):**
- Four FINE+RAW pairs = 269,024 sectors.
- Plus the 16,384-sector margin the factory formula already uses.
- Plus about 4,400 sectors for restarts, FAT and directory updates.
- Total ≈ 290,000, about 11 % headroom.
- That is 3.9 % of the advertised capacity.
- **Cost:**
  - worst case ≈ 160 MiB of retained sector data in process (about 200 MiB with map overhead);
  - about 495 MB if a full card is saved;
  - a run that saves three pairs writes a 305 MB `card.bin`.
- Larger budgets are allowed up to the emulator's own 2^21 bound but are not needed for any planned run.

**Tests** (`tests/test_m60_card_budget.py`, 7, pass on the approved emulator):
- the base card carries 81,920 and 2^23 sectors;
- rebinding keeps tree, revision, capacity and sparse sectors;
- a budget below retained data is refused;
- budgets 0 and 2^21+1 are refused;
- writes past the card are refused;
- writes past the budget are refused and change nothing.

## 5. Validation

All runs use stock FINE+RAW through the native IMAGE QUALITY picker (the drive is in each `run.json`). The clock is `X100T_CLOCK_SECONDS_2000=846234000`.

| Run | Firmware | Budget | Shots | Result |
|---|---|---|---|---|
| `m60-r-raw-two-shots` (original reproducer, kept) | stock | 81,920 | 2 RAW+JPEG, same session | **refused at the second shot**: `SD write exceeds sparse allocation bound` |
| `m60-r-rawrestart-noshot` (kept) | stock | 81,920 | restart of the M59 RAW card, no shot | REC, stock power-off, both files kept |
| `m60-r-raw-budget-a-failed-helper` (failed attempt, kept) | stock | 327,680 | — | helper bug (`revision()` called as a method); fixed |
| `m60-r-raw-budget-a` | stock | 327,680 | 2 RAW+JPEG | **pass**: 2 RAF + 2 JPG; stock power-off; 134,486 retained sectors |
| `m60-r-raw-budget-b` | stock | from card a | cold boot from card a, 1 RAW+JPEG | **pass**: REC; DSCF0001/0002 RAF and JPG byte-identical before and after; DSCF0003 pair added; stock power-off; 201,723 retained; revision 25,288 |
| `m60-r-rawonly-budget` | stock | 327,680 | 2 RAW-only | **pass**: picker row RAW (`drive-09-panel.png`); DSCF0001.RAF and DSCF0002.RAF only (sha `4e0796f3…`, `1a30533c…`); stock power-off |
| JPEG-only control | stock | 81,920 | M59 `m59-b-rawrestart-a/-b` and the 3,252-test regression | unchanged, pass |
| `m60-m-raw-budget-a` | M58 mod (build7) | 327,680 | 2 RAW+JPEG | **pass**: 2 RAF (33,257,472 bytes) + 2 JPG; mod image loaded; one effect pass per capture; stock power-off; 138,241 retained |
| `m60-m-raw-budget-b` | M58 mod | from card a | cold boot, 1 RAW+JPEG | **pass**: REC with the mod; FINE+RAW persisted without reselection; DSCF0001/0002 RAF and JPG byte-identical; DSCF0003 pair added; mod image 292,116 bytes; one pass; stock power-off; 207,355 retained; revision 26,216 |

**RAW and filesystem integrity** (`reports/m60-r-raw-budget-integrity.txt`):
- Every RAF begins `FUJIFILMCCD-RAW `.
- Its embedded JPEG is at 148 (235,260 bytes), the CFA header at 235,440 (22,096) and the CFA at 257,536 (32,909,312 bytes), all inside the file.
- The CFA hash is identical for the three shots of the static scene.
- Files extracted after the restart match the files saved before it, byte for byte.
- The FAT accounts for the files: 3,158 clusters used by three pairs.
- **With the mod** (`reports/m60-m-raw-budget-integrity.txt`): the same RAF layout with a larger embedded preview (325,526 bytes; CFA at 348,160). The CFA hash `89b2bf41…` equals stock's, so the mod's still passes leave the RAW sensor data untouched. Files from before the restart are byte-identical after it.
- **Out-of-range writes:** refused in the tests above. No run wrote past the advertised capacity.

## 6. Approved and experimental configurations

- The approved emulator binary was not modified. The budget is a card-image configuration passed through its public `CardMedium.restored` API.
- The experimental build (`X100T_M60_EMULATOR_REPAIR.md`) prepares its own cards through `Board.open_camera(sd_card=…)`.
  - Its JPEG card persisted across a cold boot (`m60/qual/s6`).
  - RAW cannot be selected there because the menu keys are unavailable, so its RAW budget was not exercised.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

# X100T M69 — documented storage features

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track C. Static assessment; no storage feature was implemented. Inventory: entries 51 and 55
(`reports/m69-prov/feature_inventory.generated.json`).

## 1. Date-based folders: contract not established

The documented feature is FujiMod's `date-folders` mod (X70 1.10, `date-folders` (private source), read only): a new DCF
folder `NNN_MMDD` on the first picture of each camera day. Its contract hooks seven stock routines. Their X100T 1.11
counterparts in `reports/function-map.json` (shape pairing, X70 → X100T):

| X70 routine | X70 | X100T 1.11 | State |
|---|---|---|---|
| `dcfu_format_channel_bounds_text` | 0x11f4398 | 0x11ef2fc | shape-paired, unverified |
| `storage_file_complete_create_named` | 0x98b818 | 0x98f0c4 | shape-paired, unverified |
| `fs_catalog_rebuild` | 0x994060 | 0x99790c | shape-paired, unverified |
| `fs_catalog_choose_name_pair` | 0x9905a4 | 0x993e50 | shape-paired, unverified |
| `system_build_capture_basename` | 0x11f051c | — | **unmapped** |
| `file_open_output` (five call sites) | — | — | **unmapped** |
| `storage_execute_file_open` | — | — | **unmapped** |

The mod's hooks are instruction-level (`BL` at fixed offsets into these routines). None of the X100T offsets or
instruction bytes is verified, and the folder-naming path for stills and the media-file path are not traced on the
X100T. The brief's condition, "documented and the contract is established", is not met. Not implemented; no control
exposed.

What establishing it takes: locate the three unmapped routines, confirm the four pairings by decompiling the X100T
bodies, verify every hook site's instruction bytes, and trace one still from naming to file open on the experimental
emulator with the card's directory listing as evidence.

## 2. Backup and export

* Stock X100T 1.11 has no internal-data backup.
* The mod's only backup is UPDATE RECIPE's backup file (M64/M65). Its restore paths stay **NOT EXERCISED**: error
  codes **-47, -48 and -49 NOT EXERCISED** (they need the opt-in SD error model of X100T_M65_RECIPE_RECOVERY.md §4).
* Export to a computer through PC AUTO SAVE is blocked (X100T_M69_PC_AUTO_SAVE.md).
* **No AUTO-UPDATE.**

## 3. Storage limitations preserved

Spill disabled; no new guest region; no new full-resolution buffer; `--card-budget 327680` and the 160 MiB sparse card
unchanged. Nothing in M69 writes the card except the stock camera in emulator runs.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

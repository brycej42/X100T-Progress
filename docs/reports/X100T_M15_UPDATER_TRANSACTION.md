# X100T milestone 15: stock updater transaction

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Static firmware analysis. Data `reports/m15-prov/updater_writes.json`. **No modified update package, no camera-ready DAT, no recovery media produced. No camera.** Addresses: runtime CPU addresses.

## Persistent-write primitives (VERIFIED IN ORIGINAL X100T FIRMWARE)

Located via the sd-boot `storage_redirect` facts and confirmed in the binary:

| Primitive | Address |
|---|---|
| `storage_erase_blocks` | `0x94c958` |
| `storage_write_bytes` | `0x94c9dc` |
| `storage_write_blocks` | `0x94cb28` |
| `nand_write_mapped_blocks_request` | `0x9bc4a0` |
| `nand_erase_mapped_blocks_request` | `0x9bc690` |
| `nand_write_mapped_bytes_request` | `0x9bc8dc` |
| `nand_write_mapped_blocks_default_request` | `0x9bc758` |

ABI: block-offset. These are the only persistent-write entry points the storage layer exposes; the updater reaches NAND through them.

## Transaction stages (reconstructed as far as the firmware permits)

| Stage | Located | Grade |
|---|---|---|
| File discovery (SD update or update UI) | partial | INFERRED from the X70 DISP/BACK entry |
| Header / magic validation | loader header check | VERIFIED IN FIRMWARE |
| Model / version check | internal `1.56` / screen `1.11` discriminators | VERIFIED IN FIRMWARE |
| Checksum / integrity | loader section table + boot-checked tail (`checks_complete:false`) | VERIFIED IN FIRMWARE (partial) |
| Decompress / stage | method-4 decoder | VERIFIED IN FIRMWARE |
| Erase | `storage_erase_blocks` / `nand_erase` | VERIFIED IN FIRMWARE |
| Program | `storage_write_blocks` / `nand_write` | VERIFIED IN FIRMWARE |
| Per-block / global verify | **not traced** | UNKNOWN |
| Metadata / version update | **not traced** | UNKNOWN |
| Success marker / restart | **not traced** | UNKNOWN |

The firmware was used to determine the real primitives; the later stages (verify, metadata, commit) were **not** forced into this structure — they are honestly UNKNOWN.

## Commit / rollback model

| Property | Finding |
|---|---|
| Dual-bank / A-B images | **UNKNOWN** — two mapped kernels do **not** establish A/B banks (`research/firmware-failure-model.md`) |
| Staging area | UNKNOWN |
| Journal | UNKNOWN |
| Commit marker | UNKNOWN |
| Rollback record | **UNKNOWN** — a temporary copy is not a rollback |
| Boot-selection flag | UNKNOWN |

No rollback is claimed. The erase→program ordering is located; the verify/commit/restart ordering and any atomicity guarantee are not.

## Emulator failure injection (Phase I): BLOCKED

The sd-boot qualification is `accepted:false` — storage is not redirected, flash-free equivalence has not passed, blank-storage boot is not established. **The emulator cannot faithfully model the updater's persistent-write path**, so interruption/power-loss injection at transaction boundaries would be modeling invented behavior. Per the milestone's stop rule, this experiment is **BLOCKED**; no injection was performed and nothing was invented. The failure *consequences* are reasoned statically in `X100T_M15_UPDATER_FAILURE_MATRIX.md`.

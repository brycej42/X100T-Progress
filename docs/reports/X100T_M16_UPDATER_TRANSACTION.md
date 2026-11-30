# X100T milestone 16: updater transaction

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Static analysis only. **No updater executed; no fake updater device model; no injected "successful recovery". No modified package, DAT or recovery media.** Data `reports/m16-prov/updater-graph.json`. Addresses: runtime CPU addresses.

## Revalidated write primitives (X100T BINARY VERIFIED)

| Function | Address | Arguments | Gate |
|---|---|---|---|
| `storage_erase_blocks` | `0x94c958` | r0 = block, r1 = count | global `0xb66c9c == 1` |
| `storage_write_blocks` | `0x94cb28` | r0 = source buffer, r1 = block, r2 = count | global `0xb66c9c == 1` |
| `nand_write_mapped_blocks_request` | `0x9bc4a0` | mapped blocks | — |
| `nand_erase_mapped_blocks_request` | `0x9bc690` | mapped blocks | — |

Both high-level primitives are block-oriented and gated on the same readiness global `0xb66c9c`; the M15 boundaries are confirmed.

## Transaction graph (stages supported by evidence)

| Stage | Evidence | Grade |
|---|---|---|
| Package recognition | partial | INFERENCE |
| Header validation | loader header check | X100T BINARY VERIFIED |
| Version/model validation | internal `1.56` / screen `1.11` | X100T BINARY VERIFIED |
| Checksum/integrity | loader section table + tail (`checks_complete:false`) | X100T BINARY VERIFIED (partial) |
| Decompression | method-4 decoder | X100T BINARY VERIFIED |
| **Erase** | `storage_erase_blocks` | X100T BINARY VERIFIED |
| **Program** | `storage_write_blocks` | X100T BINARY VERIFIED |
| Readback/verify | **not traced** | UNKNOWN |
| Metadata update | **not traced** | UNKNOWN |
| Commit | **not traced** | UNKNOWN |
| Restart | **not traced** | UNKNOWN |

Unknown stages remain UNKNOWN; none was forced into the structure.

## Commit / bank / rollback model (all UNKNOWN)

Bank selection, active/inactive markers, journal, validity flags, generation counters, transaction markers, backup blocks, rollback state, commit words, post-program verification, version metadata, boot-selection metadata — **all UNKNOWN**. A/B architecture is neither assumed present nor absent; two mapped kernels do **not** establish A/B.

## F2 controls (host-only transaction-parser; `tests/test_m16_controls.py`)

Synthetic transaction sequences validate the **analyzer**, not the camera: erase-without-program, program-without-verify, verify-failure branch, metadata-before-program, metadata-after-program, two-bank pattern, single-bank pattern, rollback-like false positive, and an interrupted state between every identified persistent stage. The parser classifies each; it is labelled HOST SYNTHETIC.

## Rule kept

The updater was not executed (the emulator cannot faithfully model it — `X100T_M15_UPDATER_TRANSACTION.md`), no device model was faked, and no recovery response was invented. Erase and program are VERIFIED; everything past program is UNKNOWN.

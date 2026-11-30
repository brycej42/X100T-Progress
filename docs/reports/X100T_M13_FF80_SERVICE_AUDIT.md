# X100T milestone 13: FF80 service and USB audit

*FujiMod and the FF80/app80 research by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Static analysis of the verified X100T 1.11 firmware facts (`firmware/x100t/1.11/facts.json`, SHA-256 `7c1a6397…`, read only), compared with X70 1.10. No camera was operated; **no diagnostic command was sent to any hardware.**

## Service entry and gate (VERIFIED IN ORIGINAL X100T FIRMWARE, emulator-confirmed strict)

| Item | X100T | X70 | Same? |
|---|---|---|---|
| Debug gate value | `0xf7` (247) | `0xf7` | **Yes** |
| FF80 limits | read 256 B, write 1, config 1, console 256 | identical | **Yes** |
| USB service IDs (VID:PID) | `0x4cb:0xff80` | `0x4cb:0xff80` | **Yes** |
| USB normal IDs | `0x4cb:0x2c2` (706) | `0x4cb:0x2ba` (698) | No (per-model PID) |
| app80 dispatcher | `0x10e08b8` | `0x10e07…` | Different address, same scheme |
| app80 table | `0x1396040`, 150 records, SHA-256 `c88d32b4…` | `0x13a…`, 151 records | X70 has one extra |
| app80 mailbox | page 0, offset 128, config limit 256 | identical | **Yes** |
| Identity checks | two blocks, `0x918b50` (256 B) and `0x11e6e58` (180 B) | different addresses | per-model |

The gate byte `0xf7` is the temporary debug flag set in service mode (the X70 set it `1→0` on exit). The FF80 limits mean: **a single FF80 memory-read request returns at most 256 bytes; memory write is limited to 1** (one word per request through the service codec), matching the X70 exactly.

## Service functions mapped to X70 (VERIFIED IN ORIGINAL X100T FIRMWARE)

150 of the X100T's app80 entries match the X70's by code and label; the X70 has one extra (`0xe5 configuration_service_exchange_device9`). The memory/storage-relevant entries:

| Code | Label | X100T handler | X70 handler | Service modes | Known side effect |
|---|---|---|---|---|---|
| `0x24` | `service_media_memory_word` | `0x10e2ee4` | `0x10e55b0` | 95 | Reads/writes a memory word via the mailbox; the bulk RAM read path |
| `0x28` | `service_media_erase_storage` | `0x10e3064` | `0x10e5730` | 95 | **Erases storage**; destructive |
| `0x31` | `service_media_format_storage` | `0x10e3288` | `0x10e5954` | 95 | **Formats storage**; destructive |
| `0x30` | `service_media_storage_status` | `0x10e31e0` | `0x10e58ac` | 95 | Reads storage status |
| `0x60`/`0x62` | `storage_service_load/store_parameter_pair` | `0x10ed5a4`/`0x10ed680` | `0x10efa64`/`0x10efb40` | 24 | Per-unit parameter (calibration) read/write |
| `0x61` | `storage_service_reset_parameter` | `0x10ed624` | `0x10efae4` | 24 | Resets a parameter |
| `0xa3` | `service_update_select_mode` | `0x10e05ac` | `0x10e2e90` | 24 | Selects update mode |
| `0xb1` | `adjustment_request_reset` | `0x10e9c58` | `0x10ec15c` | 2 | Requests a reset; `next_mode` 1 |
| `0x1c`/`0x1d` | charge control/status | `0x10e2c28`/`0x10e2d1c` | — | 95 | Power/charge |
| `0x18` | `service_media_hdmi` | `0x10e2a14` | — | 95 | HDMI control |

The bulk RAM read callback located earlier (`0x010aa3c8`, decoder `0x010aae20`, `X100T_BOOT_RECOVERY_FEASIBILITY.md`) is the read path FujiMod's X70 captures used at ≥1 MiB/s. On the X100T it is **statically located only**; the public tracker lists "Bulk reads at 1 MiB/s or more" as an unchecked camera item needing an owner.

## Safety distinctions (documented, per the milestone)

1. **A memory-read function in firmware does not prove a physical USB command reaches it.** The X100T FF80 handlers are located statically and are marked `emulator_confirmed: strict` in the emulator, but no X100T hardware has answered an FF80 command in this project.
2. **A service interface is not arbitrary RAM execution.** `service_media_memory_word` is a word read/write through a 256-byte-read / 1-write mailbox, not a jump-to-RAM. No app80 entry transfers execution to a caller-supplied address.
3. **"Read-only" operations can have side effects.** Entering service mode sets the debug gate `0xf7`; the X70 had to restore it on exit. Entries `0x28`/`0x31` erase/format storage, and `0x60`–`0x62` touch per-unit calibration. Issuing the wrong code is destructive.
4. The service **exit** path is unreviewed for X100T (`research/service-exit/` has no X100T entry; `X100T_PHYSICAL_TEST_READINESS.md`).

## Evidence level

- Table addresses, labels, gate, limits: **VERIFIED IN ORIGINAL X100T FIRMWARE** (facts `emulator_confirmed: strict` for gate/limits/IDs; app80 table hash fixed).
- Any hardware behavior of these handlers on an X100T: **UNKNOWN** (no X100T FF80 session has occurred).
- The X70 equivalents have **VERIFIED ON RELATED HARDWARE ONLY** status (X70 FF80 sessions exist; X100T does not inherit them).

No diagnostic command was sent. No FF80 session was opened on any camera.

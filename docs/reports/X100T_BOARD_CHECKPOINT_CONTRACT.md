# X100T board checkpoint contract

*FujiMod by Jake, whose emulator provides the keyframes. X100T research and development by Bryce Joles.*

2026-11-10. Emulator only. Determinism results: `X100T_CHECKPOINT_DETERMINISM.md`. Timings: `X100T_CHECKPOINT_PERFORMANCE.md`.

## What the emulator captures

Read from our emulator fork at pin `8ecd0309` (`.tools/x100t-dev/fork/fujimod`), not changed.

| Layer | Source | Holds |
|---|---|---|
| Session | `crates/emulator-session/src/checkpoint.rs`, `Snapshot` | Board keyframe, resources (logic levels, wires), control panel positions, contact driver |
| Board keyframe | `crates/emulator/src/board/keyframe.rs`, `Keyframe` | Every processor, all memory, decoders, exclusive monitors, scheduler timeline, deadlines, pending interrupts, event and wait flags, instruction counts, records, console, current core and slice |
| Bus | `crates/emulator/src/board/bus.rs`, `Checkpoint` | Every device's typed state, the device graph and mappings, transactions, unknown-access ledger, wake queue |
| Devices | `Device::checkpoint` per model | Registers, pending operations and owned media. NAND: registers, aperture, pending job, cache and the medium. Card: through its host device |

A device with no exact implementation refuses (`crates/emulator-devices/src/bus.rs`): "has no exact checkpoint implementation". A successful X100T checkpoint therefore means every device on the board supplied one.

Capture and restore also refuse while any host instrumentation is active: a memory, function or MMIO watch, instruction points, an isolated call or a transaction watch (`bindings/python/emulator/src/board/mod.rs`). Restore validates the execution mode, device graph and each device's state shape first. An in-memory keyframe belongs to the board that took it.

`board.fingerprint()` hashes memory, processors, scheduler, devices, records, frames and session resources. It is the restore check.

## What it does not capture

| State | Owner | Handling |
|---|---|---|
| Key transport: held key, event log, queued encoder detents | Python `BodyKeys` | Capture refuses unless no key is held and no detent is queued; restore puts back the captured values |
| Instruction ceiling of the key transport | Python | Absolute; restore lowers the instruction count, so the ceiling stays valid |
| `Meter` pass log | Python | Created per test |
| Output files (screens, JPEG copies, run JSON) | Host filesystem | Each test writes its own folder; never restored |
| Module globals set before boot (`film_menu.EXTRA_ROWS`, face result profile, environment) | Python | Fixed for a process; a checkpoint is used only by the process configuration that took it |
| Emulator source and mod build | Host | A portable checkpoint is only meaningful with the same emulator and the same build; the qualification records `code_bytes` and the state hash |

## Lifecycle

`src/x100t_dev/board_checkpoint.py`:

| Step | Function | Rule |
|---|---|---|
| Capture | `capture(rec, label, settle, expect)` | Refuses (`NotReady`) with a key held, encoder detents queued, card busy, a board failure, UI or system mode, menu flag or film changing across `settle` seconds of virtual time, or modes failing `expect` |
| Validate | `validate(rec, point)` | Differences between now and the capture digest |
| Restore | `restore(rec, point)` | Restores, resets host key state, then refuses (`RestoreMismatch`) on any digest difference |
| Inject | `still_effects.drive` | The same key scripts as fresh runs |
| Execute | stock code under emulation | |
| Collect | `store`, `saved`, digests | Read only; collection issues no access or tick |
| Dispose | `dispose(point)` | Drops the keyframe; a later restore refuses |

The digest is the fingerprint hash, instruction count, virtual ticks, NAND content hash, card content hash and card contact state.

## Capture points

| Point | Ready when | Used for |
|---|---|---|
| `installed` | Stock booted, mod installed, card recipes read, 40,000,000 instructions after install, shooting screen, menu closed, quiet for 0.5 s | Every recipe test |
| `after-c3` | `installed`, C3 recalled, menu closed, quiet | Nested restore, portable export |

## Separation of storage

| Medium | Restored by | Evidence |
|---|---|---|
| RAM | Keyframe memory | Fingerprint |
| NAND | NAND device medium | NAND hash; `saved_slot` control |
| Card image | Card device medium | Card hash and file tree; `card_file` control |
| Host files | Not restored | Per-test folders |

## Not claimed

- That a checkpoint matches a camera. It matches the emulator, which does not model caches, MPU or DMA timing accurately.
- That portable checkpoints work across emulator or build versions.
- Refusal coverage for every device: only that the X100T board's devices all checkpointed.

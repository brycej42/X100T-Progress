# X100T milestone 15: updater failure matrix

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Static reasoning only — **emulator failure injection is BLOCKED** (`X100T_M15_UPDATER_TRANSACTION.md`): the emulator cannot faithfully model the updater's persistent writes. These are modeled consequences, **not** tests on any camera or a faithful emulator. Extends `X100T_M13_RECOVERY_FAILURE_MATRIX.md` with the located write primitives.

## Failure at each located boundary

| Interruption point | Persistent state | Recovery that could apply | X100T evidence |
|---|---|---|---|
| Before first persistent write (validation) | unchanged | retry via intact updater | validation located; first-mutation point not pinned → UNKNOWN exact boundary |
| After `storage_erase_blocks` (`0x94c958`), before program | **erased, not reprogrammed** — region blank | needs a working erase+program path to complete | erase located; no journal/rollback located → **possibly unrecoverable** |
| Mid-program (`storage_write_blocks` `0x94cb28`) | **partial image** | independent recovery not needing that region | loader error traps dead-loop (F08); no A/B bank → **possibly unrecoverable** |
| After program, before verify | written, unverified | re-verify if updater re-enters | verify stage UNKNOWN |
| After verify, before metadata/commit | image written, not committed | depends on commit semantics | commit model UNKNOWN |
| During metadata/version update | **inconsistent version/boot metadata** | restore metadata via a working path | metadata path UNKNOWN; **possibly unrecoverable** |
| After success marker, before reset | committed | cold boot | success-marker stage UNKNOWN |

## Commit-model consequences

Because dual-bank, journal, staging and rollback are all **UNKNOWN**, the worst-case assumption stands: an interruption between erase and successful commit can leave the firmware region blank or partial with **no located independent recovery entry** (F07/F08/F09). This is the same conclusion as M13, now anchored to the exact erase/program primitives. No recovery guarantee is claimed.

## What would change this (offline)

A static trace of the verify/metadata/commit stages and any boot-selection/journal structure would move several rows from "possibly unrecoverable" to a defined outcome. That is an **OFFLINE WORK STILL AVAILABLE** item; the interruption *testing* needs either a faithful updater emulator (not available) or hardware (not authorized).

## Rules kept

No modified update package, camera-ready DAT or recovery media was produced. No injection was run against an unfaithful emulator. The matrix is explicitly labelled static reasoning, not VERIFIED IN EMULATION.

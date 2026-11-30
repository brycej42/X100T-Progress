# X100T milestone 15: host-crash checkpoint differential

*FujiMod and its emulator by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Preserves the minimal pair; no automatic-restore workaround added. Data `reports/m15-prov/host_crash_diff.json`. **Project-local instrumentation only; no OS crash/debug settings changed. The crash is NOT fixed.** No camera.

## Minimal pair (unchanged)

`ra0` (one checkpoint restore right after boot) survives; `sa0` (same capture, no restore) segfaults. Both reach guest state `1b5e8aaafe72082e`. Preserved in `X100T_M13_EMULATOR_CRASH_STATUS.md`, logs `reports/m12-crash-{ra0,sa0}.log`.

## What the checkpoint serializes (basis for the inventory)

`Checkpoint.to_bytes` serializes the **guest** state; the digest covers `state` sha256, `instructions`, `virtual_ticks`, and NAND/card media (`board_checkpoint.digest`). Host-side native state is **not** in those bytes — on `restore_checkpoint` the board is rebuilt from the serialized guest state, so native state is discarded and reconstructed.

## Host-state inventory

| Component | Class on restore | Basis |
|---|---|---|
| Guest CPU registers | SERIALIZED | in `to_bytes`, digest-checked |
| Guest RAM | SERIALIZED | in `to_bytes`, digest-checked |
| Device model state (guest-visible) | SERIALIZED | in `to_bytes` |
| NAND / card media | SERIALIZED | `media()` sha in digest |
| Instruction / tick counters | SERIALIZED | `Checkpoint.instruction_counts`/`ticks` |
| **Native CPU backend / translated-code cache** | **RESET ON RESTORE** | rebuilt from serialized state; not in checkpoint bytes |
| **TLB / host memory-mapping tables** | **RESET ON RESTORE** | reallocated on rebuild (`hook_tlb_flush_tests.rs`) |
| **Host native allocations / object lifetimes** | **RESET ON RESTORE** | freed + recreated on board rebuild |
| Scheduled events / pending callbacks | RECONSTRUCTED ON RESTORE | derived from restored device state |
| Host timers / scheduler history | RESET ON RESTORE | history discarded, counters restored |
| Interrupt-controller host state | UNKNOWN | serialization internals not inspected |
| File handles / host buffers / logging objects | EXTERNAL TO CHECKPOINT | process-level, not per-board |
| Checkpoint serializer state | EXTERNAL TO CHECKPOINT | the serializer itself |

## Differential

The crash correlates with the **RESET ON RESTORE** class — native backend / translated-code cache, TLB tables, native allocations, timer history. That state is present in `sa0` (uninterrupted, accumulated across boot) and discarded in `ra0` (restore rebuilds it). The guest state is identical in both, so the fault is host-side.

## Bisection and limitation

A restore rebuilds **all** RESET-ON-RESTORE components together, so without native instrumentation the smallest responsible component cannot be isolated from the Python side. The exact native fault is **BLOCKED** (no native stack on Windows; the host profiler needs a Unix thread clock; crash dumps would change system settings). This is **correlation, not root cause** — no root cause is claimed.

## Checkpoint protection intact (regression)

`restore()` still raises `RestoreMismatch` on any digest mismatch (`board_checkpoint.py:123`); a deliberately incompatible checkpoint is rejected. Test: `tests/test_m14_controls.py::test_incompatible_checkpoint_is_rejected`. The digest protection was not weakened to investigate the crash, and no automatic-restore workaround was added to the qualified tree.

# X100T milestone 14: host emulator crash differential

*FujiMod and its emulator by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Review and differential only; no new crash runs. Preserves `X100T_M13_EMULATOR_CRASH_STATUS.md` / `X100T_M12_HOST_CRASH_INVESTIGATION.md`. **The crash is NOT fixed. Project-local instrumentation only; no Windows system settings changed.**

## Preserved minimal pair (unchanged)

`ra0` (one checkpoint restore right after boot) survives; `sa0` (same capture, `M12_NO_RESTORE=1`, no restore) segfaults (exit 139). Both reach the identical pre-shot guest state `1b5e8aaafe72082e`. Reproducer and logs in `X100T_M13_EMULATOR_CRASH_STATUS.md`, `reports/m12-crash-ra0.log` / `-sa0.log`.

## Host-component lifecycle differential

Treating this as **host/emulator state dependence**, not a named bug, the differential across the four host paths:

| Host path | Rebuilds native processor/memory state | Reinitializes device sessions | Resets scheduler/event history | Guest-visible |
|---|---|---|---|---|
| Fresh boot | from construction | yes | from zero | — |
| Checkpoint capture | no (snapshots guest) | no | no | no |
| **Checkpoint restore** | **yes** (rebuilds from the snapshot) | **yes** | **yes** | no |
| Fresh-process import | from construction + snapshot | yes | from zero | no |

The surviving case (`ra0`) and the crashing case (`sa0`) differ **only** in whether the restore's rebuild ran. So the crash correlates with host state that is: reset by a restore, not guest-visible (guest digests match), and accumulated by the uninterrupted boot. Candidates consistent with that: a native event/timer lifetime, a device-session handle, a native pointer/handle, or the translated-code/TLB tables sized at construction (`hook_tlb_flush_tests.rs` shows the TLB may reallocate). **No single cause is claimed** — none is isolated without a native stack, which is BLOCKED on Windows.

## Negative control: checkpoint validation is not weakened

The investigation must not weaken checkpoint validation. It has not: `board_checkpoint.restore` (`src/x100t_dev/board_checkpoint.py:108`) recomputes the guest digest on restore and **raises `RestoreMismatch` if anything differs** from the capture digest (line 123). A deliberately incompatible or stale checkpoint is therefore rejected, not silently accepted. This is the preserved guarantee that keeps checkpoint-restored qualification honest; the crash workaround never bypasses it. Test: `tests/test_m14_controls.py::test_incompatible_checkpoint_is_rejected`.

## Outstanding (unchanged)

A native stack at the fault; restores at progressively earlier points to bound the creation moment; a host process memory-map comparison around a K=0 restore (no system-setting change needed). No speculative emulator change was merged into the qualified mod tree; Jake's checkout is untouched. If no native stack is obtainable, this differential is the strongest supported result.

# X100T milestone 16: host crash component-wise differential

*FujiMod and its emulator by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Component-wise hypotheses, not causes. Preserves the minimal pair. **No OS debugger/crash settings changed; no automatic-restore workaround added; checkpoint digest validation not weakened. The crash is NOT fixed. No camera.** Builds on `X100T_M15_HOST_CRASH_DIFFERENTIAL.md`.

## Minimal pair (preserved)

`ra0` (restore right after boot) survives; `sa0` (same capture, no restore) segfaults; identical guest state `1b5e8aaafe72082e`. Logs `reports/m12-crash-{ra0,sa0}.log`.

## Component-wise minimal-pair design

The experiment form the milestone asks for:
- **A**: boot → preserve all host state → continue.
- **B**: boot → reset only component X → continue.
- **C**: boot → serialize/restore only component X where architecture permits → continue.

**What is achievable from the project (Python) side**: the checkpoint path rebuilds **all** RESET-ON-RESTORE native components together (`Checkpoint.to_bytes` serializes only guest state; the native backend is reconstructed wholesale). There is **no project-local API to reset or restore a single native component** (translated-code cache, TLB, native allocations, timers) in isolation — that is inside the Rust engine. So experiment B/C per-component is **BLOCKED** without native instrumentation this project cannot add safely.

## Component hypotheses (not causes)

| Component | Class on restore | Can isolate from Python? |
|---|---|---|
| Translated-code cache | RESET ON RESTORE | No |
| Emulator TLB / backend mapping | RESET ON RESTORE | No |
| Native device allocations | RESET ON RESTORE | No |
| Timer / event-queue history | RESET ON RESTORE | No |
| Scheduler native state | RECONSTRUCTED | No |
| File/device handles | EXTERNAL | No |
| Callback registrations | RECONSTRUCTED | No |
| Device reset counters | UNKNOWN | No |

These remain **hypotheses**. The crash correlates with the RESET-ON-RESTORE class (present uninterrupted in `sa0`, discarded in `ra0`), but per-component attribution needs a native stack / native single-component reset, which is **BLOCKED** (no safe project-local native stack on Windows; no OS debugger change permitted).

## Checkpoint digest protection (strengthened test)

`restore()` raises `RestoreMismatch` on any digest mismatch (`board_checkpoint.py:123`). This milestone adds `tests/test_m16_controls.py::test_checkpoint_digest_rejection_still_enforced` (static assertion that `restore` still raises on mismatch), alongside the M14 runtime test. Validation is not weakened.

## Conclusion

Component-wise minimal pairs are **BLOCKED** from the project side (no single-component native reset/restore API; no native stack). The differential stays: crash correlates with reset-on-restore native state, correlation not cause. No camera feature code was touched to mask it.

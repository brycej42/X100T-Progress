# X100T milestone 14: future evidence prerequisites

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. **Prerequisites only. No operational instructions, command sequences, payloads, or addresses-to-write. No physical step is authorized.**

## Milestone 15 recommendation (from the exit matrix, not by default)

**Outcome A + B**: offline work remains, and the critical questions require physical evidence that the project is not ready to obtain. So Milestone 15 should continue the **OFFLINE WORK REMAINS** items (dataflow for runtime-derived candidate pointers; SD/imaging DMA descriptors; complete allocator inventory; updater transaction trace with offline failure injection; per-transfer cache maintenance) and may continue emulator/UI feature work, while **hardware stays untouched**. A physical-evidence phase is not justified to start now.

## If a future boot-ROM capture is ever discussed (prerequisites, not a procedure)

A read-only X100T ROM capture is the first physical evidence that would unblock the BLOCKED rows. Before it could be *considered* (not performed), all of the following evidence and approvals must exist:

1. **Independent review of service entry** — the exact FF80 session-entry path reviewed by someone other than the implementer.
2. **Review of every command and helper used** — each app80 command and shared helper on the path, with its side-effect class, reviewed and shown non-destructive.
3. **Review of service exit** — a verified X100T service-exit that restores the debug gate and any session state (currently unreviewed; the X70 exit is related-hardware evidence only).
4. **Proof no persistent state must change** — evidence that the read path writes no NAND/config/calibration.
5. **Recovery evidence** — a demonstrated way back to stock if the session faults, independent of the session.
6. **Owner authorization** — the camera owner's explicit, informed authorization for that specific read-only capture.
7. **Explicit abort conditions** — pre-agreed conditions that stop the attempt (any persistent write, any failure to restore the gate, any unexpected mode).
8. **Separate hardware safety approval** — a safety sign-off distinct from this research, matching the exact scope.

Each item is a gate: a single missing item blocks the phase. None of these is satisfied today.

## What is deliberately not written here

- No command/index byte sequences.
- No pointer-setup or diagnostic-session scripts.
- No addresses to write, no payload, no SD image layout.
- No step-by-step camera procedure.

The prerequisites describe *what must be proven and approved first*, not *how to do it*. The operational detail is intentionally withheld until the prerequisites are met and a separate milestone is authorized.

# X100T milestone 13: emulator host crash status

*FujiMod and its emulator by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Review only; no new crash runs this milestone. Full investigation: `X100T_M12_HOST_CRASH_INVESTIGATION.md`, `X100T_M11_CRASH_ROOT_CAUSE.md`. Evidence `reports/m12-crash-*.log`. **The crash is NOT fixed.**

## Preserved minimal reproducer

```
X100T_FX_WORK=m12-ra0 python -X faulthandler reports/m11_crash_bisect.py restore-at reports/m12-crash/ra0 \
    18000000000 50000000 reports/m12-crash-ra0.log \
    "FILM14 FILM15 FILM16 FILM14 FILM15 FILM16 FILM14 WAIT0.5" 0            # survives (one restore at K=0)
# control: add M12_NO_RESTORE=1  -> same guest state, no restore -> SEGMENTATION FAULT (exit 139)
```

Minimal pair (unchanged from milestone 12): `ra0` (restored once at boot) and `sa0` (same capture, no restore) reach the **identical** pre-shot guest state `1b5e8aaafe72082e` at 18,640,350,000 instructions. `ra0` survives; `sa0` crashes. The guest is identical; only the host's execution history differs.

## Checkpoint differential (the fact that constrains the cause)

- A single checkpoint restore anywhere — including K=0, right after boot/install and before any film switch — prevents the crash, although all seven switches and the shot then run uninterrupted (~18.3 G instructions).
- The capture alone does not prevent it; the restore's rebuild of processor and memory state does.
- So the host condition exists by the end of boot/install and is cleared by a restore; switching work exposes it but is not its origin (this corrected milestone 11's "accumulated during switching").

## Hypotheses, against the available traces

| Hypothesis | Supported by the traces? |
|---|---|
| Event-queue lifetime | Not distinguished; no native queue instrumentation available |
| Native device-state mismatch between uninterrupted and restored runs | Consistent (restore rebuilds device state), but not isolated to a device |
| Host memory ownership / native object lifetime after initial boot | Consistent with "condition created by boot, cleared by restore"; **INFERRED, not proven** |
| Scheduler-history effect | Consistent (restore resets history); not isolated |
| Emulator translated-code cache / TLB table sized at construction | Milestone 11 INFERRED candidate; `hook_tlb_flush_tests.rs` shows the TLB may resize/reallocate; still **INFERRED** |
| Improper cleanup after the first boot | Fits the K=0 result; **INFERRED** |

No single cause is claimed. The defect is reproducible and host-side; the exact native fault is **BLOCKED** (Windows gives Python's fault handler no native stack; the host profiler needs a Unix thread clock; capturing crash dumps would change system-wide settings, which is forbidden).

## Outstanding native-debugger requirements

1. A native stack at the fault (a debugger or a Unix host where the profiler's thread clock works).
2. Restores at progressively earlier points (before `boot_install`, before the first `run`) to bound the creation point.
3. A before/after host process memory-map comparison around a K=0 restore (MEASURED HOST RESULT, no system-setting change needed).
4. Report to the emulator owner with `ra0`/`sa0` as the minimal pair.

## Reliability-risk statement

This is an **independent emulator reliability risk**, separate from the X100T hardware safety case. It does not touch guest firmware behavior (the guest state is identical across crashing and surviving runs). It does limit uninterrupted emulated session length to under ~18.6 G instructions for the seven-switch-plus-shot workload. Qualification runs that need more pass through a checkpoint restore and **say so in their records**; the restore is never presented as a fix, and no test silently inserts it.

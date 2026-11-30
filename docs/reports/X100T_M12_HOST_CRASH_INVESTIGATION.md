# X100T milestone 12: emulator host crash investigation

*FujiMod and its emulator by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Emulator only; nothing here ran on a camera. Script `reports/m11_crash_bisect.py` (mode `restore-at` added this milestone). Logs `reports/m12-crash-ra*.log`, `reports/m12-crash-sa*.log` and their `.out` files. Milestone 11 evidence (`X100T_M11_CRASH_ROOT_CAUSE.md`, `reports/m11-crash/`) is kept unchanged.

**Status: the uninterrupted crash is NOT fixed.** It remains an open emulator defect. Checkpoint-restored passes below are evidence about *where the host condition comes from*, never evidence that it is gone.

## Two execution classes, kept apart

| Class | Meaning | Used for |
|---|---|---|
| Uninterrupted | One process, boot to shot with no checkpoint restore | The defect itself; every REPRODUCED CRASH below |
| Checkpoint-restored | Somewhere in the run, `bc.capture` then `bc.restore` (digest-checked) into the same board | Guest-behavior qualification (lifecycle, icons); boundary experiments here |

No test was silently moved from one class to the other. Lifecycle runs (`reports/m12_life.py`) state `execution: checkpoint-restored every two steps` in each `life.json`.

## Reproduction (shared by every row)

```
X100T_FX_WORK=m12-raK python -X faulthandler reports/m11_crash_bisect.py restore-at reports/m12-crash/raK \
    18000000000 50000000 reports/m12-crash-raK.log \
    "FILM14 FILM15 FILM16 FILM14 FILM15 FILM16 FILM14 WAIT0.5" K
```

The settle-only control adds `M12_NO_RESTORE=1` (capture, but no restore). Fresh boot of the milestone 10 image with `reports/native-recipes/m10/same.json`; then K film switches; then the capture point; then the remaining switches and the no-lamps shot in 50,000,000-instruction slices, logging every core's registers from instruction 18,000,000,000.

## Results

| Run | Class | Capture after K switches | At capture (instructions, state) | Before shot (instructions, state) | Outcome |
|---|---|---|---|---|---|
| `ra0` | Restored at K=0 | 0 | 376,350,000, `5782cfff99854ff2` | 18,640,350,000, `1b5e8aaafe72082e` | **Survived** |
| `ra1` | Restored at K=1 | 1 | 3,038,350,000, `623cf2e5bf8a0c34` | 18,632,350,000, `5e2940a3e7feb9e3` | **Survived** |
| `ra3` | Restored at K=3 | 3 | 6,472,350,000, `4b1befce797c1ab4` | 18,640,350,000, `a21907f92c2dd6d0` | **Survived** |
| `ra6` | Restored at K=6 | 6 | 14,214,350,000, `c64284baa8134e9d` | 18,644,350,000, `28eebc62c66258ab` | **Survived** |
| `sa0` | Settle-only control, K=0 | 0 | 376,350,000, `5782cfff99854ff2` | 18,640,350,000, `1b5e8aaafe72082e` | **REPRODUCED CRASH**: segmentation fault, exit 139, last slice logged at 19,090,350,000 |
| `sa3` | Settle-only control, K=3 | 3 | 6,472,350,000, `4b1befce797c1ab4` | 18,640,350,000, `e3e2f577edffc089` | **REPRODUCED CRASH**: exit 139, last slice at 19,090,350,000 |

The controls crash in the same window as milestone 11's `chainw` (after 18,970,350,000), so the defect still reproduces today in uninterrupted execution.

**`ra0` and `sa0` form a minimal pair**: the same capture state (`5782cfff99854ff2`) and the *same* pre-shot guest state (`1b5e8aaafe72082e` at 18,640,350,000 instructions). One survives, the other crashes. The guest is identical; only the host's history differs (VERIFIED THROUGH EMULATION). Other pre-shot hashes differ by a few slices of virtual-time scheduling and are not equality claims.

## What this changes

Milestone 11 INFERRED that "the guest work only grows the host condition", that is, a condition accumulated during switching. **That inference is corrected.**

- A single restore at K=0 (right after boot and install, before any film switch) prevents the crash, although all seven switches and the shot then run uninterrupted for about 18.3 G instructions. (VERIFIED THROUGH EMULATION, `ra0`.)
- The capture alone does not: the same point without the restore crashes (`sa0`, `sa3`). So it is the restore's rebuild of processor and memory state that clears the condition, not the settle the capture performs.
- So the condition exists by the end of boot and install (or is created by the state the board was *constructed* with) and is cleared by a restore. Switching work is what eventually exposes it; it is not where it originates. (INFERRED from the above.)

Candidates consistent with this (INFERRED, not verified): native state built at board construction or during the first boot that a restore replaces wholesale: the translated-code cache, TLB tables sized at construction, or a host-side region mapping that `restore_checkpoint` re-creates. The milestone 11 note on TLB resizing (`hook_tlb_flush_tests.rs`) still fits.

## Diagnostics attempted

| Attempt | Result |
|---|---|
| Python fault handler (`-X faulthandler`) | Prints the about 36 handled access violations at board construction (benign, present in passing runs) and the final segmentation fault; no native frames. BLOCKED for a native stack |
| Native host profiler | BLOCKED: needs a Unix thread clock |
| Windows crash dumps | Not enabled: would change system-wide crash-dump settings, which the milestone forbids |
| Debugger attach | Not attempted: no debugger is permitted to alter system settings, and none is installed in the workspace |
| Changing the emulator | Not done: the emulator is Jake's; this project does not modify it in this milestone |

## Remaining limitations

- The native fault address and the exact host structure are UNKNOWN.
- Uninterrupted sessions longer than about 18.6 G instructions with seven switches and a shot crash the host. Qualification runs that need more go through a checkpoint restore and say so.
- A restore right after install is now the smallest known containment. It is **not** inserted into any test by default.

## Next steps (emulator side)

1. Restore at progressively earlier points (before `boot_install`, before first run) to locate the creation point.
2. Compare host process memory maps before and after a restore at K=0 (MEASURED HOST RESULT, no system settings needed).
3. Give the emulator owner `ra0` and `sa0` as the minimal pair (equal guest state, different outcome).

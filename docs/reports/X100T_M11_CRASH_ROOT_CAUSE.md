# X100T milestone 11: host crash root cause

*FujiMod and its emulator by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-10. Emulator only. Evidence in `reports/m11-crash/`; scripts `reports/m11_crash_probe.py`, `reports/m11_crash_bisect.py`.

## Conclusion

**The crash is a defect in the emulator's native host state, not in the firmware or the mod.** An identical guest state, restored from a checkpoint, never crashes; reached by uninterrupted execution, it always does. The guest work only grows the host condition. The exact native fault is **BLOCKED**: Windows gives no native stack to Python's fault handler, the emulator's host profiler needs a Unix thread clock, and capturing crash dumps would change system settings.

## Environment (MEASURED HOST RESULT)

| Item | Value |
|---|---|
| Host | Windows 11 (MINGW64 shell), 15.6 GB RAM |
| Python | 3.14.8 (workspace interpreter) |
| Emulator | Local fork of FujiMod at pin `8ecd0309`, Unicorn engine |
| Firmware | X100T 1.11, SHA-256 `8c84b29e…f3dd3d` |
| Mod image | 270,016 bytes, SHA-256 `cde8e702…` (milestone 10, unchanged) |
| Adapter | `3196e658…` |
| Media | `build7` NAND `b99e66ed…`; card from `same.json` (`4943befe…`) |
| Exit | `0xC0000005` access violation (exit 139 in the shell) |

## Reproduction and minimization

| Run | Sequence | Result | Last logged point |
|---|---|---|---|
| `r1` | 7 card-film switches, menu, lamps shot | Crash | Shot, `run_to_warp` |
| `solo1` | Same, nothing else running | Crash | Step 176, instruction 22,260,550,000, RSS about 1 GB |
| `p2` | Same with three processes | Crash at the same step | Same instruction |
| `v1` | Same, no lamps (no MMIO watch) | Crash | Shot, meter run |
| `v2` | 7 switches, no menu visit, lamps | Crash | Shot |
| `builtin7` | 7 switches among built-in films 14–16 | Crash | Shot |
| `card6` | 6 card-film switches | Crash, after the warp stage | Shot |
| `dd-switch3` (M10) | 4 switches | Passes | |
| `wait92` | 1 switch, 92 s wait, shot at 24.7 G instructions | Passes | |

So the trigger is the work of repeated picker visits in one process, whatever the film type, and not elapsed guest time. Card films, the MMIO watch and the menu visit are not required.

Every log also shows about 36 handled access violations during board construction, in passing runs too: Windows' fault handler prints exceptions that are later handled. An early reading took those for startup crashes; **withdrawn**.

## The decisive comparison

All from the same seven built-in switches; the state hash before the shot is `03fa38dd9c48ade6` at 18,520,350,000 instructions in each.

| Run | How the state was reached | Shot |
|---|---|---|
| `chainw` | Straight on, same process | **Crash**, after 18,970,350,000 |
| `chain2` | Same, repeated | **Crash**, same window |
| `selfrestore2` | Same process; capture, restore that capture at once | Survives to 21.97 G |
| `chainr` | Same process; capture, two more switches, restore | Survives |
| `run` | Fresh process; import the capture | Survives |

Restoring a checkpoint rebuilds the emulator's processor and memory state; uninterrupted execution keeps whatever the native engine has accumulated. INFERRED, not verified: the engine's translated-code cache or its TLB tables, a class the emulator's own tests already guard (`hook_tlb_flush_tests.rs`, "The flush may resize the TLB (QEMU frees and reallocates the table)").

## Withdrawn or rejected hypotheses

| Hypothesis | Why rejected |
|---|---|
| Host memory exhaustion under parallel runs | Solo run crashes at the same instruction with 1 GB RSS |
| Stale card-film pointer in the mod | Built-in films crash too; restored state does not crash |
| MMIO watch overflow | No-lamps run crashes without any watch |
| Guest memory corruption by the mod | Guest state is identical in crashing and surviving runs |
| Accumulated guest time | 24.7 G instructions with one switch passes |

## Correction and containment

No mod change: there is no mod defect to fix. The completion criteria's "failing test before the fix" applies to the emulator, which this project does not modify in this milestone. Containment for testing: long qualification runs pass through a checkpoint restore before shots that follow long navigation (`reports/m11_crash_bisect.py chain-restore`). This does not alter guest behavior: the restored state's hash equals the uninterrupted one.

Gate 4 consequence: the crash does not depend on the card film count or the mod, so it does not block the sixteen-film configuration by itself; it remains an open emulator defect that limits uninterrupted session length.

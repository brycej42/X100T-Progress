# X100T milestone 39: the mod-specific native crash (Gate 2)

*X100T research and development by Bryce Joles. Emulator only; no camera.*

2026-11-22. **Still reproducible, on both emulator builds. Root cause not established. Independent of the bus1 refusal. No code was changed for it, and no fix is claimed.**

## The reproducer (preserved)

`reports/m38_tools/crash_runs.py`, variant `full`, through `reports/m38_tools/halt_probe.py`:

1. hidden Velvia, no recipes;
2. C1 edit → PROVIA → OK → save dialog OK;
3. leave → recall C1;
4. one shot → auto power-off.

M38 showed that removing any one of the four conditions prevents the crash. M39 did not repeat those removal variants on the fork, so that result rests on the workspace emulator.

| Run | Emulator | Mod | Result | Fatal 2M chunk starts at |
|---|---|---|---|---|
| M37 `m37-p3-change-provia-crash1/2` | fork (launched with `fork_env.sh`) | pre-fix | `0xC0000005` | (not traced) |
| M38 `m38-crash-full`, `crash2`, `crash3` | workspace | pre-fix | `0xC0000005` | 21,179,350,000 (identical traces) |
| M38 `m38-crash-fixed-*` (3 runs) | workspace | M38 fix | `0xC0000005` | 21,061,150,000 (identical) |
| **M39 `m39-fork-crash-full`** | **fork** | M38 fix | **`0xC0000005`** | **21,061,150,000**: chunk-for-chunk identical to the workspace run |

## Relation to the bus1 refusal

**Independent:**
- The crash comes at second **39** of the idle power-off. The device-`0x0A` access comes at second 105 or later, at the end of power-off.
- The crash happens on the fork, where that access is modeled and power-off otherwise completes.
- Both builds run the crashing route identically up to the crash.

**A clean bus1 result does not fix the crash:** on the fork, the four-condition route still crashes.

## Location (from M38, unchanged)

- The host faults while core 0 executes `mov r5, r0` at `0x92f980`, after returning from stock's nested-critical entry `0x9c4bb8`.
- No device deadline is due at that tick.
- That instruction cannot fault by itself. The fault is in the native execution path, and nothing here says it lies in FujiMod rather than being provoked by guest state.

## Mod state before power-off (all runs)

| Check | Result |
|---|---|
| Installed mod text equals the built binary | yes (fork run too) |
| Mod settings store (load or save pending, state) | idle throughout power-off: `[0, 0, 0]` |
| SD card busy | never |
| Slot-hook words | the expected `bl x100t_fx_slot_icon` words |
| Mod code running near the fault | `fx_settings_tick` in an earlier chunk; no fatal chunk starts in mod code |

**Not established:**
- whether a mod write elsewhere left stale stock state;
- whether stale pointers, or hook data outside the checked words, are involved.

**No unsafe mod write was found, and none is claimed.**

## Limits

- **No native debugger or symbols** for the FujiMod native module on this machine. Python's `faulthandler` shows only `exr2.py:853 run`, plus many handled first-chance access violations that are normal.
- **No PC-filtered whole-RAM write watch** is available. The memory watch records by address range and would saturate on stock traffic.

## What a fix would need

Repeatable evidence that the original four-condition route completes its power-off on the fork. There is none yet.

## Next steps (M40)

1. Checkpoint just before power-off, then bisect the mod state by restoring stock values one at a time: the picker rows, `also_keep`, the slot hook words. This would find which state the fault needs.
2. Watch writes by the mod's store instructions, by instrumenting each one (read only), from the recall to the crash.
3. Report the reproducer to Jake (your decision).

# X100T milestone 40: the mod-specific native crash (Gate 2)

*X100T research and development by Bryce Joles. Every run here went through the verified-fork launcher (`x100t_dev.launch`; each launch has a record in `reports/launch-log/` with the emulator hash). Emulator only; no camera.*

2026-11-28. **Still reproducible. Root cause not established. Not fixed. The condition set is narrower than M38 reported, and no mod memory corruption was found.**

## Removal variants on the approved fork, with the current mod (`reports/m40_tools/crash_runs.py`)

| Variant | Hidden film | Saved change | Recall | Shot | Result |
|---|---|---|---|---|---|
| `full` (the M38 reproducer) | yes | yes | yes | yes | **crash** `0xC0000005` |
| `visible` | **no** | yes | yes | yes | **crash** `0xC0000005` |
| `no-recall` | yes | yes | no | yes | completes (exit 0) |
| `no-shot` | yes | yes | yes | no | completes (exit 0) |
| `no-change` | yes | no | yes | yes | completes (exit 0) |
| `control` (no mod) | yes | yes | yes | yes | completes (exit 0) |

**Correction (73):** M38's "requires a hidden film" came from removal runs made with the **pre-fix** mod on the **workspace** emulator. With the current mod on the fork, the crash needs **the saved change, the recall and the shot**; the hidden film is not needed.

## Mod state at the start of power-off (`reports/m40_tools/crash_probe.py`, `crash_state_diff.py`)

The candidate region `[0x4D0000, 0x600000)`, which holds the film adapter, the mod code, its state and its card plan, was dumped read only when power-off began, in every variant.

- **Crashing runs against `no-recall` and `no-shot`:** no word separates the groups. Only the film adapter's per-hook call counters (`calls[]` at `0x4D0040`–`0x4D0064`) and the first still-pass tick are higher in the crashing runs, which is expected since those runs did both a recall and a shot.
- **Crashing runs against `no-change` (same recall and shot, no change):** 26 words differ, all consistent with **one extra settings save** caused by the slot change:
  - store saves 2 against 1, plus the generation and target words;
  - the settings file-name buffer alternating between its two names;
  - the settings checksums;
  - profile commit and save counts, the C1 set's present flag, a recipe-status word;
  - the activity counters.
- **Everywhere:** the settings store is idle, the card is not busy, and the mod text equals the build.

The extra save alone does not crash: `no-recall` and `no-shot` save it too and complete. **No unsafe mod write was found, and none is claimed.**

## Location (unchanged from M38)

The host faults while core 0 executes `mov r5, r0` at `0x92f980`, after stock's nested-critical entry `0x9c4bb8` returns. No device deadline is due, and the crash comes at second 39 of power-off.

## Limits

- No native debugger or symbols for the FujiMod extension on this machine.
- No PC-filtered whole-RAM write watch.
- The dumps cover the candidate region only, so stock memory outside it was not compared.

## Status

**Reproducible, not explained, not fixed.** A fix needs the original route to complete its power-off. Next would be a checkpoint before power-off, then restoring one piece of mod state at a time, beginning with the second settings save's state.

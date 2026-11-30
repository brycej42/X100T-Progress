# X100T milestone 38: the power-off access violation (Gate 4)

*X100T research and development by Bryce Joles. The native emulator is FujiMod's (Jake Teton-Landis, GPL-2.0), protected and read only here. Emulator only; no camera.*

2026-11-21. **Still reproducible, with and without the icon fix. Not fixed: the fault is in protected native code. No evidence that the mod corrupts state or memory.** Record: `reports/m38-prov/power_off.json` (from `reports/m38_tools/power_off_summary.py`).

## Method

`reports/m38_tools/halt_probe.py` runs `still_effects` unchanged except for its power-off loop. That loop is replaced by the same loop (one virtual second at a time, in 2,000,000-instruction runs, as `first_start.hold` does). Before each run it appends, flushed and synced:

- the instruction count, ticks and each core's PC;
- the mod's store words (`x100t_fx_store`);
- the SD card's present/busy flags.

Before power-off it compares the installed mod code with the built binary. Optional finer stages step 100 and then 1 instruction at a time, and record the emulator's own device-state observation. All of this is read only.

`faulthandler` reports 30–36 *handled* access violations in every run, including during board construction, so they are not evidence. Only the final one is fatal.

## Minimal reproducer

Velvia hidden, no recipes (`reports/m37-prov/cards/norecipe-hide-velvia.json`), from `build7`:

1. C1 edit → film picker → UP (PROVIA) → OK;
2. BACK → SAVE CUSTOM SETTING OK;
3. leave → SELECT C1 (recall) → one shot → `--halt`.

Exit `0xC0000005` (`reports/m38_tools/crash_runs.py`, variant `full`).

| Variant (one element dropped) | Result |
|---|---|
| `full` (M37 route) | **crash**, 3 runs pre-fix, 3 runs with the fix |
| `no-recall` | no crash |
| `no-shot` | no crash |
| `no-change` (OK on the stored film) | no crash |
| `visible` (nothing hidden) | no crash |
| `control` (no mod) | no crash |

**All four elements are needed:** a hidden film, the saved change, the recall and the shot. "No crash" here means the power-off ended in the bus1 refusal described below.

## Location

- **Deterministic:** the pre-fix traces agree chunk for chunk across three runs, and so do the fixed traces across three runs.
  - Pre-fix: fatal 2M chunk from instruction 21,179,350,000 (second 40 of power-off); with 10k steps, the window from 21,179,930,000.
  - With the fix: the mod adds instructions, so the counts shift. Fatal chunk from 21,061,150,000.
- **Single steps (fixed):**
  - 21,061,673,200: core 0 at `0x9c4c88` (`mov r0, sl`, the end of stock's `0x9c4bb8`, nested-critical entry), SVC mode, SP `0xffff9f04`;
  - next: `0x9c4c8c` (`pop {…, pc}`);
  - next: **`0x92f980` (`mov r5, r0`)**, the instruction after `bl 0x9c4bb8` in `0x92f96c`. The host process dies executing it.
  - Core 1 sits in its `wfi` loop at `0x9410e4` throughout.
- **Device state** at those steps (`m38-crash-fixed-state-full.trace.jsonl.state-*.json`): only the instruction count, the quantum slice and the timeline phase change. No device deadline is due: now is tick 1,394,721,467, the earliest deadline 1,394,722,534.
  - A register move with nothing scheduled cannot fault the host by its own semantics. The fault is in the native execution path. Which part (code translation, a memory view, the scheduler) cannot be told without native debugging.
- **Host stack trace:** none. Python's `faulthandler` shows only `exr2.py:853 run`, and the native frames are unavailable on this system.

## Does the mod corrupt state?

**No evidence found:**

- The installed mod text equals the built binary before power-off in all six crash runs.
- The mod's settings store is idle throughout power-off (no load or save pending; two saves completed with status 0).
- The card is never busy.
- The seven hooked words hold the expected values.
- No crashing chunk starts in mod code near the end; mod code last ran in `fx_settings_tick` (`0x5ad4dc`), one chunk before.

Not established: whether a mod write elsewhere changed stock state. A whole-RAM write watch filtered by PC was not available.

**Containment:** power-off is not skipped and nothing is worked around. The route stays a known failing scenario; the tests assert its reproduction.

## A separate change found: power-off ends in a model refusal in M38

The same drives that ended in a clean **supply-off** in M37 now end, reproducibly, in

```
unmodeled MMIO write4 at 0xfff85044, CPU0 PC=0x94abc0 value=0x14: Unknown bus1 transmit 0x14 in phase awaiting-address
```

at second 105–118. This happens **with and without the mod**:

- M37's `m37-p1-hidden-ok` and `m37-p3c-change-control-halt` ended in supply-off;
- three plain M38 repeats of the first drive, and the M38 control, ended in this refusal.

Every recorded field (photos, states, slots, mode records, card and store) is identical; only the end of power-off differs.

- **Boundary:** every run up to `m37-exchange-c3` (2026-11-21 01:49) powered off cleanly; every run from 02:42 on is refused.
- Between those times only the M37 final regression, the sealing and the M38 baseline regression ran. No file a run reads changed: the workspace outside `.tools`, the emulator Python, the FujiMod trees, `build7`, and the venv were checked by modification time and tree hash.
- The card image is built the same way each time.
- **Cause not identified.**

The emulator refuses the unmodeled write, as it must; this is not a crash. It does mean M38 power-offs no longer complete, so `--halt` runs (including the Gate 5 exchange) end refused. The NAND state they save still carries the slot and live film, and the restarts confirm it.

## Report for Jake (FujiMod)

A deterministic native access violation in the X100T 1.11 EXR II board during power-off, after this route with a RAM mod loaded. The guest is executing `mov r5, r0` at `0x92f980` (core 0, SVC), with no device deadline due. The traces and the reproducer above are the evidence. Nothing has been sent; that is your decision.

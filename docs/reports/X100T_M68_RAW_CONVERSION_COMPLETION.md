# X100T M68 — why heavy RAW conversions "powered off" before their JPEG

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track A of M68. Experimental emulator only (build 4, mod replayed from `reports/m67-prov/plan-final` by
`experimental/m63_loader/run.py`); no camera. Tools: `reports/m68_tools/completion.py` (trace runs),
`reports/m68_tools/conv_runs.py` (corrected matrix). Runs: `m59-experimental/m60/qual68/` (traces) and `qual68c/`
(corrected matrix and its two pilots). Check: `reports/m68-prov/checks/completion-trace.json`.

## Result

**The cause was the test harness, not the photographic path.** Stock RAW CONVERSION develops after Q, then shows
the developed picture with **OK STORE / BACK CANCEL** and writes the JPEG only on OK. The M67 harness pressed OK at a
fixed instruction count after Q. When development and the mod's pass took longer than that, the OK press arrived
before the STORE prompt existed and was lost. The camera then waited at STORE with nothing to do, and stock AUTO POWER
OFF (2 minutes) powered it off. With OK pressed after the pass is seen to finish, EXPIRED, NEGATIVE, MONOCHROMATIC
COLOR and the combined run write their converted JPEGs (X100T_M68_RAW_CONVERSION_EFFECTS.md).

M67's classification of these four effects ("not written before the emulated auto power-off") is withdrawn: the
power-off was real stock behavior, but it followed a lost key, not an unfinished conversion.

## Who powers the camera off

`NativeError: supply off: power hold FFF88084 bit 0 released for 100000 ticks` is raised by the emulator's clock
device (`crates/emulator-devices/src/exr2/clock.rs`) when **the guest** clears the power-hold bit and leaves it clear
for 100,000 ticks. The harness never writes that register. The board's clock is 12 MHz
(`catalog/bodies/x100t/body.json`, `ticks_per_second` 12,000,000).

| Run (TRACE, 20 M slices) | Last key (s) | Supply off (s) | After last key | Conversion pass done | JPEG on card |
|---|---|---|---|---|---|
| m68-t-idle (no conversion: shot, playback, nothing) | 36.07 | 140.13 | **104.06 s** | — | — |
| m68-t-grain | 437.57 | 543.53 | 105.96 s | before the trace | yes, before the trace |
| m68-t-off | 460.64 | 566.03 | 105.39 s | before the trace | yes, before the trace |
| m68-t-expired | 418.12 | 538.79 | 120.67 s | 419.68 s (RUNS 1 → 2) | **no** |
| m68-t-negative | 422.50 | 545.39 | 122.90 s | 426.61 s | **no** |
| m68-t-mono | 508.32 | 628.96 | 120.64 s | 512.19 s | **no** |
| m68-t-combined | 420.80 | 544.99 | 124.20 s | 426.67 s | **no** |

"Last key" is the end of the last key step, whose release is followed by 60 M instructions; in playback those take
about 16-18 s of virtual time, so the guest's own count runs from roughly 120 s before the supply off in every run,
idle or not. That is stock's AUTO POWER OFF (2 MIN), acting the same way with and without a conversion.

The causes the brief lists were checked against this evidence:

| Candidate | Finding |
|---|---|
| test harness | **yes**: the STORE key was lost (below) |
| scheduled power-off command | no: the harness issues none; the guest released the hold |
| stock auto power-off | **yes, as the consequence**: about 2 minutes after the last key, idle or converting |
| guest processing failure | no: the pass finished (RUNS 1 → 2, one pass, none skipped) and the STORE prompt was drawn |
| exhausted execution budget | no: each run stopped on the supply-off error, not on an instruction limit |
| storage allocation | no: the card had space (one shot on a 160 MiB sparse card) and no write was attempted |
| watchdog / guest timeout | no other timeout fired; the screen stayed on STORE |
| host emulator fault | no: no failure other than the supply off; the runtime correction reports its usual commits only |

## The lost key

In m68-t-expired the trace's first changed screen after the OK step (`qual68/m68-t-expired/t00-0001.png`) is stock's
developed preview with **OK STORE / BACK CANCEL**, drawn after the mod's pass (RUNS 2 at 419.68 s). The OK press of the
M67 step list had already been issued and released at 418.12 s. The screen then stayed unchanged for 119 s of virtual
time (the guest idle: 400 M instructions advanced 1,430 M ticks) until the supply off. GRAIN and OFF were
developed fast enough that the same fixed OK landed on the prompt, so M67 saw them pass.

## The corrected harness

`run.py` gained two read-only steps (opt-in; no stock or mod behavior changes):

* `WAITW:addr:value:L`: run in 1 M slices until the 32-bit word at `addr` equals `value` (at most L M instructions);
  the instruction count and ticks at the match are recorded. Used on x100t_fx word 1 (RUNS), which the still pass
  increments at its exit, once per pass.
* `UNTILJPG:n:L`: run in 20 M slices until the card's DCIM holds `n` JPEGs whose sizes did not change between two
  samples; the files, instructions and ticks are recorded.

A conversion is now: Q; `WAITW` RUNS → its next value; 100 M instructions; the screen recorded (the STORE prompt);
OK; `UNTILJPG`; counters; SAVE. The card is read while the camera is on, not after a supply off. `TRACE` (sampling of
instructions, ticks, guest words, screen and DCIM) remains available for diagnosis.

Pilots, kept under their own names: `qual68c/m68-c-expired-pilot1` and `m68-r-off-pilot1` used `TRACE:20:900` after OK.
Both wrote their converted JPEG (EXPIRED's `DSCF0002.JPG`, 727,627 bytes), but the 900 M trace outlasted the 2-minute
auto power-off, so their saves are flagged `after_supply_off`. `UNTILJPG` replaced it.

## Milestones observed

| # | Milestone | How it is observed | Status |
|---|---|---|---|
| 1 | development requested | the Q step | observed |
| 2 | conversion settings accepted | committed code at the conversion block (0xcbf34c + 8) and the picker | observed (M65-M67 method) |
| 3 | source RAW opened | the source RAF's tag answers (x100t_fx_raw word 21) | observed |
| 4-5 | film processing | x100t_raw_develop_entry marks the conversion (x100t_fx_raw word 22) | start observed; end not separately visible |
| 6-7 | mod effects begin / complete | the still pass at the encoder's begin slot: x100t_fx_raw word 23 (passes) and RUNS | observed, with timing |
| 8 | JPEG encoding begins | the pass runs at stock's encoder begin (x100t_fx_begin), so encoding starts when it returns | inferred from the hook site |
| 9 | JPEG encoding completes | not separately visible | — |
| 10-12 | file created, written, readable | `UNTILJPG`; the saved file decodes at 4896 × 3264 | observed |
| 13 | native screen completes | the STORE prompt before OK, playback after | observed (screens) |

## What this does not establish

* Whether a camera's auto power-off timer is held during a long development was not tested: no conversion here is
  long enough to reach 2 minutes once the key is pressed in time.
* NO CAMERA EXECUTION.

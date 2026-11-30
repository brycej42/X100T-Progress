# X100T milestone 31: scenarios (Gate 3)

*X100T research and development by Bryce Joles. Emulator by Jake Teton-Landis (FujiMod, GPL-2.0), run as a read-only fork. The memory watch is the emulator's native API.*

2026-11-19. **No camera.** Record: `reports/m31-prov/scenarios_status.json`. Tests: `tests/test_m31_scenarios.py` (replay tier).

## What was watched

| Session | Watched range | Bytes |
|---|---|---|
| M30 stock-only scenarios | all of [0x4D0000, 0x600000) | 0x130000 |
| M31 edge runs | [0x4D2000, 0x510000) and [0x52F000, 0x5A0000) | **0xaf000 of 0x130000** |

The M31 edge runs need the emulator mod, which occupies these parts of the candidate, so they could not be watched in these runs:

- adapter 0x4d0000–0x4d2000;
- film menu 0x510000–0x52f000;
- mod code and state 0x5a0000–0x600000.

The watch records CPU and device (DMA, `model-bus-write`) writes. Its positive control is the language bank: two 0x20000 writes at 0x600000.

## Results

| Scenario | Status | Evidence |
|---|---|---|
| Boot, photo (SD write), playback, film bracketing | EXERCISED (M30) | 0 writes in the candidate; no violation |
| DR400 recipe photo at ISO 1600 (maximum DR) | EXERCISED | run `m31-edge2-iso1600-dr400`: recipe applied (film 1, dr 3); **0 writes** in the watched subranges; no violation |
| Maximum-ISO recipe (ISO 51,200 + DR400, C3) | EXERCISED, refused | run `m31-edge2-maxiso51200-dr400`: stock's rules refused the combination and the whole recall rolled back (`rolled_back 1`, `accepted 0`, readback dr 1, film_set 0). The record does not say which key was refused. The photo was taken at stock settings. **0 writes**; no violation |
| Hidden-film recipe photo (page-written card, C5) | EXERCISED | run `m31-edge2-page-hidden-c5`: film 12 applied; **0 writes**; no violation |
| Movie | **NOT-EXERCISED** | the emulator refuses: `warp.rs:123`, "warp geometry exceeds packed422 endpoint law". This is a modeling gap; it is not overridden, because an override could mask a real constraint. No workaround in M31 |
| Card eject while running | **NOT-EXERCISED** | eject drops the modeled supply (power hold FFF88084 bit 0), consistent with the X100T battery and card sharing one door; not verified on hardware |
| Language change | **NOT-EXERCISED** dynamically | no checked menu path in this harness. Statically, the loader re-runs on a change (0x919bb8 compares with 0xc69d0c), and all 35 rows target [0x600000, 0x640000), outside the candidate |
| Wi-Fi button | **NOT-EXERCISED** | no checked body input; upstream reports that the MT5931 capability query refuses without a modeled reply |

## Defects and corrections during Gate 3

- **Harness defect (M31's own).** The new `--watch-ranges` code named a local `state`, shadowing the module function `state()`. Every run failed with UnboundLocalError. The fix renames it to `watch_state`. A static guard test was added (`test_harness_main_shadows_no_module_function`). The failed runs `m31-edge-*` are kept as evidence; replay tests cannot detect such a failure.
- **Label correction.** The ISO 1600 run was first labeled "maximum ISO/DR". ISO 1600 is not the maximum, so a separate ISO 51,200 run was added.

## Limits

Absence of writes in the exercised scenarios is not evidence of absence. Interrupt timing, other film/ISO combinations, burst mode, the self-timer, panorama and video are not covered.

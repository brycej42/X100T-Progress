# X100T test optimization report

*X100T research by Bryce Joles.*

2026-11-10.

## Layers

`tests/conftest.py` marks each module by what it does. Classified by reading the code; mixed modules carry the mark of their slowest part.

| Layer | Mark | Modules | Boots? |
|---|---|---|---|
| Fresh emulator boots inside pytest | `boots` | `test_real_rec`, `test_leads_and_emulator`, `test_card_and_sweep`, `test_capture` | Yes |
| Recorded emulator replay | `replay` | `test_recipe_groups`, `test_iso_recipe`, `test_auto_iso`, `test_custom_settings`, `test_native_menus`, `test_nested_menus`, `test_film_display_recipes`, `test_film_menu`, `test_memory_lease`, `test_round_coverage`, `test_film_bracket`, `test_cache_and_halation`, `test_acros_boot`, `test_grain_arm`, `test_playback`, `test_power_cycle`, `test_film_processing`, `test_grain`, `test_film_ui`, `test_bracket` | No: they read `reports/` |
| Host code under sanitizers, parser tests | `host` | `test_parser_host` | No |
| Static firmware and host unit tests | none | The rest, including `test_symbol_audit`, `test_stock_film`, `test_clang_*`, `test_cache_model`, `test_x100vi_films` | No |
| Full camera workflows | outside pytest | `reports/*_batch*.py`, `custom_run.py`, `iso_trace.py` | Yes, one boot per run |

Commands:

```bash
python -m pytest -p no:cacheprovider -p no:faulthandler -c pytest.ini --confcutdir=. --rootdir=. tests -q -m "not boots"
```

```bash
python -m pytest -p no:cacheprovider -p no:faulthandler -c pytest.ini --confcutdir=. --rootdir=. tests -q
```

The first is the smoke run; the second is qualification. Timings are in `TEST_RESULTS.md`.

## What still needs a full workflow

Menu selection, recipe confirmation and cancellation, C1 to C7 recall, cold boot, film selection, JPEG capture, card film loading, power-cut simulation and UI responsiveness all run as fresh boots in the batch scripts. Pytest then replays their recordings. **A replay test passing does not repeat the boot.**

UI responsiveness: every recipe and lifetime run since milestone ISO-01 ends by reopening the menu (`READ`). The freeze found then would have passed every earlier shot-only test.

## Integrity rules now in place

| Risk | Rule |
|---|---|
| Shared build folders | `still_effects.WORK` is per process; tracer builds are per process; `X100T_FX_WORK` names a folder for variant builds |
| Tracer overrun | `iso_trace.py` asserts the ring ends below `0x5f0000`; 32-byte rows, `0x2000` rows |
| Diagnostics changing firmware behavior | The menu-state row diagnostic compiles only with `FX_DR_ROW_DIAGNOSTICS`; `test_iso_recipe` checks the tick does not call it |
| Reused output folders | Runs refuse an existing folder; failed runs keep theirs, so reruns use new names |
| Evidence | Each run records arguments, firmware hash through the stock image check, code size and failures in `run.json`; comparison scripts store results as JSON |

## Faster setup, measured

`reports/checkpoint_probe.py`: boot 7.6 s, checkpoint 0.19 s, restore 0.19 s. Replaying the same keys after a restore gave the same memory hash and instruction count. Most run time is mod install, menu navigation and the emulated shot, so checkpoints would save the boot share only. Not wired into the batch scripts yet.

## Not done

- No per-test checkpoint fixtures.
- The batch scripts are not under pytest. Qualification means running them, then the suite.

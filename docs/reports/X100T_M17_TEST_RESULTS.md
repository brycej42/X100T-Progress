# X100T milestone 17: test results

*X100T research and development by Bryce Joles.*

2026-11-11. **No film/effect feature changed. No camera.**

| Metric | Value |
|---|---|
| Baseline at start | 1,340 passed (reproduced) |
| **Final** | **1,351 passed, 0 failed, 0 skipped** (`reports/pytest-m17-final.log`, 165 s) |

| Tier | Count | Runs |
|---|---|---|
| Recorded-run replay | 850 | recorded traces |
| Host compiled code | 317 | host parsers/analyzers (incl. 11 new M17 controls) |
| Static and unit | 128 | static analysis |
| Fresh emulator boot | 56 | **stock firmware** (not modified film code) |

The 56 boot tests run stock firmware; they are **not** modified-film execution coverage. New M17 tests are 11 HOST SYNTHETIC adversarial controls (`tests/test_m17_controls.py`) cross-checked by an independent decoder; each fails for the expected reason. No reference image changed; film/effect source identical to M16 end.

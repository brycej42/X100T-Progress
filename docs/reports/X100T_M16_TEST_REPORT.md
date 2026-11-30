# X100T milestone 16: test report

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. **No film/effect feature changed. No camera.**

## Totals

| Metric | Value |
|---|---|
| Baseline at start | 1,334 passed (reproduced) |
| **Final** | **1,340 passed, 0 failed, 0 skipped** (`reports/pytest-m16-final.log`, 171.46 s) |
| Collected | 1,340; 0 without assertions |

## By tier (do not imply every test runs modified firmware)

| Tier | Count | What it runs |
|---|---|---|
| Recorded-run replay | 850 | recorded emulator traces |
| Host compiled code | 306 | host-compiled parsers/analyzers (incl. new M16 controls) |
| Static and unit | 128 | static analysis / geometry |
| Fresh emulator boot | 56 | **stock firmware** (not modified film code) |

The 56 boot tests execute stock firmware; they do **not** execute the modified film implementation. The sixteen-film functional qualification is the separate rerun set (`X100T_M12_DEFAULT_ENABLEMENT.md`), unaffected this milestone.

## New M16 tests (HOST SYNTHETIC)

6 host controls in `tests/test_m16_controls.py`:
- effective-address dataflow self-test (5 fixtures: direct, indexed partial-overlap, loaded-pointer, argument, scalar false-positive)
- allocator-triage self-test (overlap, above, overflow→unknown, dynamic-base→unknown)
- SD alias false-positive/false-negative (flag bit / masked bit not alias proof; physical identity never VERIFIED)
- DMA descriptor interval controls (in-range, outside, crossing, 32-bit wraparound→unknown, boundary)
- updater interruption controls (consistent / incomplete / unknown; no "recoverable")
- checkpoint digest rejection still enforced (static assertion)

All labelled HOST SYNTHETIC; each fails for the expected reason (sensitivity, not just syntax). The two M16 analyzer scripts also carry `--self-test` harnesses invoked by the tests.

## Regression

No film/effect source changed (start sources identical to the M15 end record). All preserved features — 16 card films, icons, C1–C7, recipes, ISO/Auto ISO/DR/WB/tone, grain, Halation, Color Chrome, effects persistence, fallback, parser hardening, transaction rollback, JPEG behavior — are covered by the unchanged suite, which passes. No reference image was updated.

# X100T milestone 09 test report

*FujiMod by Jake Teton-Landis. Hue stage by Christopher Rudmin; per-channel curves by MariMul; contributed implementations by Taylor Chapman. X100T research, testing and development by Bryce Joles.*

2026-11-10. Emulator and host only. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION.**

## Baseline

| Item | Value |
|---|---|
| Suite at start | 1081 passed, 0 failed, 0 skipped, 145.84 s (`reports/pytest-m09-baseline.log`) |
| Firmware | `FPUPDATE.DAT` SHA-256 `8C84B29E3B9B4B7385653E66C7027707995826DDF29A7E80232302DE60F3DD3D` |
| Code at start | 267,200 bytes of a 327,680-byte scratch allocation |
| Reference checkout | `HEAD `<private rev>`, status identical to milestone 08's record; every difference inside `.git` (`records/m09-start/compare.txt`) |

## Final suite: 1161 passed, 0 failed, 0 skipped

`reports/pytest-m09-final.log`, 168.66 s. Smoke, `-m "not boots"`: 1105 passed, 56 deselected, 96.33 s (`reports/pytest-m09-smoke.log`).

| Mark | Tests | What runs |
|---|---|---|
| `host` | 234 | Parser compiled for the host with AddressSanitizer and UBSan |
| none | 94 | Static firmware reads and host unit tests |
| `replay` | 777 | Assertions over recorded emulator runs; includes the 8 host-fake checkpoint tests, since marks are per module |
| `boots` | 56 | Fresh emulator boots inside pytest |

New: 57 parser tests (177 to 234), 13 in `test_board_checkpoint.py`, 10 in `test_recipe_transactions.py`. One existing expectation changed with the contract: `test_pending_keys_mark_partial` now counts one skipped key, because an empty `stock_choices` requests nothing.

## Tier 1: host

234 parser tests and 94 static tests passed, plus 8 checkpoint refusal tests on a host fake (key held, encoder queued, UI changing, unexpected modes, incomplete keyframe, host key reset, dispose, round trip).

## Tier 2: checkpoint emulator qualification

Final image, `reports/checkpoint-qualify/`. 23 checks, 23 passed.

| Run | Checks | Result |
|---|---|---|
| `q-final` | 4 equal C3 legs (fresh and three restored); 11 negative controls; corruption detected; nested restores; portable restore in the same board; disposed point refused; capture with a held key refused | 20 passed |
| `b-final` | Independent boot reaches the same `installed` digest | Passed |
| `x-final` | Another process imports `after-c3`: equal digest; probe after it equal | 2 passed |

Details: `X100T_CHECKPOINT_DETERMINISM.md`. Timings: `X100T_CHECKPOINT_PERFORMANCE.md`.

## Tier 3: fresh firmware qualification

Every run below is a fresh emulated boot of the final image, SHA-256 `53a9fc1d468d6a4a…`, 268,640 bytes, except the fault builds, which are labeled.

| Set | Boots | Result |
|---|---|---|
| Regression `r9` (`reports/custom-run/regress-r9.json`) | 19 | 16 comparisons, all 0 differing pixels, no failures, menu reopened after every recall |
| Fault simulation `f9b` (`fail-f9b.json`) | 8, one build per stage | Stage 0 complete; stages 1 to 7 rolled back, equal to the plain slot, 0 pixels |
| Checkpoint runs `q-final`, `b-final`, `x-final` | 3 | Above |

Regression pairs: tone; white balance Daylight, Kelvin, Shade; DR200 at the slot's ISO; Monochrome color held; ACROS; ISO 200 DR100; ISO 1600 DR200; ISO 1600 DR400; cancel; Velvia base; Q menu; fallback; **new:** recipe with `stock_choices` and EV against stock's ISO 1600 DR200 (0 pixels, `partial`); recipe whose `stock_choices` names `iso` against the plain slot (0 pixels: refused file).

## Not counted

| Run | Why |
|---|---|
| Fault set `f9` | Its control shot stopped at the unmodeled `0xfff30004` (Auto ISO maximum 3200), so its comparison proves nothing. Kept as `fail-f9.json` |
| `q1`, `b1` | Earlier build, 267,200 bytes. All checks passed; superseded by the final runs |
| `i2` | Unmodified stock: inventory only |

## Integrity notes

- The fault points were added to the C source at 01:47:58 while the regression batch had started (01:47:18). That broke the rule against editing C during a batch. Every normal image built that day after the parser change, including `m09-size` from before the edit, has the same SHA-256, so the edit changed no runs.
- `tools/arm_corpus.py`, run once from the reference checkout, tried to update an index there; it failed on `utime`. The reference checkout's status and file comparison afterward show no change outside `.git` (`records/m09-end`).
- The checkpoint runs ran beside other batches; their timings are loaded figures and say so.

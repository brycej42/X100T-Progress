# X100T milestone 30: baseline (Gate 0)

*X100T research and development by Bryce Joles.*

2026-11-19. **No camera.**

| Check | Result |
|---|---|
| `records/m29-end` | **361 of 361** hashes verify |
| Firmware | 53,086,984 bytes, SHA-256 `8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d` |
| Jake's checkout | HEAD `<private rev>`; 20 modified entries (pre-existing), 0 untracked; status identical to `m29-end` |
| Local `origin/main` | `<private rev>` (moved; no fetch by us) |
| Concurrent processes | none of ours; the baseline ran alone |
| Regression | **1,727 passed, 0 failed, 0 skipped, exit 0, 296.24 s** (2026-11-18 23:24:47 → 23:29:46 −06:00) |

Host: Windows 11 10.0.26200 on an AMD64 Family 25 Model 68 machine; Python 3.14.8, capstone 5.0.7, pytest 9.1.1. Records: `reports/pytest-m30-baseline.log` and `.times`.

## Upstream (read-only `gh api`)

There is no new X100T PR and no change of state since M29:

- a private upstream change are open; a private upstream change and a private upstream change were closed as superseded by `<private rev>`;
- fujimod #377, #378 and #379 are open.

Public mains: fujimod `2bf962cc7a`, the private upstream repository `<private rev>`. Records: `reports/m30-prov/upstream/`.

## Corrections to the M30 brief

- The language table is in the firmware image at `0xaecfb8`, not "flash 0xAECFB0". Flash offsets are row fields starting at `0x1700000`.
- The 24 flash→RAM call sites come from M29's `table_copy.py`, not from M23/M27 evidence.
- 0x10BB480's issue is that the **address of a stack slot** holding the value escapes. It is not a stack pointer into the candidate. It is labeled UNSAFE_ESCAPE as the brief asks.

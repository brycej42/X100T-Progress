# X100T milestone 16: baseline and integrity

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Phase A. **No camera. No fetch. Read-only Git.**

| Check | Result |
|---|---|
| Firmware SHA-256 | `8c84b29e…f3dd3d` — **verified** (scanners fail closed on mismatch) |
| Test suite at start | **1,334 passed, 0 failed, 0 skipped** (`reports/pytest-m16-baseline.log`) |
| Tools | Python 3.14.8, capstone 5.0.7 |
| M15 input scripts hashed | `records/m16-start/m15-scripts.sha256` |
| Film/effect source vs M15 end | **unchanged** (dev sources identical to `records/m15-end/sources.sha256`) |
| Jake's checkout | `HEAD `<private rev>`, status unchanged (read-only `--no-optional-locks`) |
| `origin/main` | moved (recorded, not interpreted) |
| Records | `records/m16-start` |

All binary scanners verify the firmware hash before analysis and fail closed; a mismatch would classify binary analysis as BLOCKED. The hash matched, so M16 binary conclusions are admissible as X100T BINARY VERIFIED (static, not physical).

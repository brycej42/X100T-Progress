# X100T milestone 17: baseline and integrity

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Phase A. **No camera. No fetch. Read-only Git.**

| Check | Result |
|---|---|
| Firmware SHA-256 | `8c84b29e…f3dd3d` — **verified** (scanners fail closed on mismatch) |
| Test suite at start | **1,340 passed, 0 failed, 0 skipped** (`reports/pytest-m17-baseline.log`) — M16 final reproduced |
| Tools | Python 3.14.8, capstone 5.0.7 |
| Dev sources vs M16 end | **identical** (`records/m16-end/sources.sha256`) |
| Film/effect source | **unchanged** (mod/* and film_assets hashes identical to M16 end) |
| Jake's checkout | `HEAD `<private rev>`, status unchanged (read-only `--no-optional-locks`) |
| Records | `records/m17-start` |

GATE 1 PASS: firmware hash exact, 1,340 baseline reproduced, workspace integrity accounted for, film source intact.

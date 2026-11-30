# X100T milestone 37: baseline and records (Gate 0)

*X100T research and development by Bryce Joles.*

2026-11-20. **No camera.**

| Check | Result |
|---|---|
| Firmware | 53,086,984 bytes, SHA-256 `8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d` |
| Jake's checkout | **HEAD** `<private rev>` (not its moving local `origin/main`). Status and submodules identical to `m36-end` (20 modified tracked entries), 0 untracked |
| FujiMod trees (no git) | equal to the M35 reference: `fork/fujimod` 2,860 files `6bd932b9…`, workspace `fujimod` 3,235 files `e9f89e2f…` |
| `records/m36-end` | **515 of 515** verify |
| `records/m35-end` | 494 entries, **12 mismatches**: the disclosed post-seal `X100T_NEXT_MILESTONE.md` and the 11 files M36 changed (7 standing docs, conftest, 3 mod files). **Every mismatch's current bytes are the ones sealed in `m36-end`**, so nothing changed after M36. Record: `reports/m37-prov/records_check.json` |
| Processes | none of ours |

**Note on the brief's "493 verify".** That was true at the start of M36. M36's own disclosed writes then changed 11 more files that `m35-end` hashes, so 482 verify today. The check above proves all 12 differences are accounted for.

## Frozen regression

| Item | Value |
|---|---|
| Command | `python -m pytest tests -q -p no:cacheprovider` (foreground, nothing else running) |
| Start / end | 2026-11-20 21:03:36 → 21:09:21 −06:00 |
| Result | **1,995 passed, 0 failed, 0 skipped, exit 0, 340.98 s** |
| Freeze | **2,024** input files hashed before and after: **0 differences** (M36 recorded 2,008; the difference is the files M36 added after its own freeze, its records among them) |
| Environment | Windows 11 10.0.26200; Python 3.14.8; capstone 5.0.7; pytest 9.1.1 (`reports/m37-prov/baseline/`) |

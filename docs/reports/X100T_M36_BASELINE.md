# X100T milestone 36: baseline and provenance (Gate 0)

*X100T research and development by Bryce Joles.*

2026-11-19. **No camera.**

## Integrity

| Check | Result |
|---|---|
| Firmware | `firmware/x100t/1.11/original/FPUPDATE.DAT`: 53,086,984 bytes, SHA-256 `8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d` |
| Jake's checkout | **HEAD** `<private rev>` (not its local `origin/main`, which moves). Status identical to `m35-end` (20 modified tracked entries), **0 untracked**, submodules identical |
| FujiMod (no git) | tree hashes equal the M35 reference: `fork/fujimod` 2,860 files `6bd932b9…`, workspace `fujimod` 3,235 files `e9f89e2f…` |
| Processes | none of ours before or during the baseline |

## The M35 provenance exception

Record: `reports/m36-prov/m35_provenance.json`. Every one of the 494 entries of `records/m35-end/sources.sha256` was checked individually.

| Result | Count |
|---|---|
| Verified | **493** |
| Mismatched | **1**: `X100T_NEXT_MILESTONE.md` |

| | SHA-256 |
|---|---|
| Sealed | `c2714c4fb2e055a687fe830f4ff6d1d5ac4a7ad1c96866073b5ffafb42aa3d4e` |
| Current | `e69584af562a4a29673dd7c901df4cd29abeecf42f6fd23a9da2531646c7cd42` |

**Explanation, as disclosed in `records/m35-end/historical-writes.md`:** the M35 standing-doc script failed its own check before updating this file, the record was sealed, and the lead was then replaced by hand. The disclosure names both hashes verbatim, which the provenance record checks.

`records/m35-end` was not altered or resealed. No other mismatch exists.

## Frozen regression

| Item | Value |
|---|---|
| Command | `python -m pytest tests -q -p no:cacheprovider` (run in the foreground, nothing else running) |
| Start / end | 2026-11-19 19:16:35 → 19:21:38 −06:00 |
| Result | **1,971 passed, 0 failed, 0 skipped, exit 0, 300.75 s** |
| Freeze | 1,954 input files hashed before and after: **0 differences** |
| Environment | Windows 11 10.0.26200; Python 3.14.8; capstone 5.0.7; pytest 9.1.1 (`reports/m36-prov/baseline/environment.txt`) |

**Standing rules reviewed.** `AGENTS.md` (Jake's checkout, read only; our work stays outside it) and the project memory notes. Bryce's workflow overrides the repository's commit rules: nothing is committed.

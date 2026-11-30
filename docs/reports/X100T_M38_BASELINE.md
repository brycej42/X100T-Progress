# X100T milestone 38: baseline (Gate 0)

*X100T research and development by Bryce Joles.*

2026-11-21. **No camera.**

| Check | Result |
|---|---|
| Firmware | 53,086,984 bytes, SHA-256 `8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d` |
| Jake's checkout | HEAD `<private rev>`; status and submodules identical to `m37-end` (20 modified tracked entries), 0 untracked |
| FujiMod trees (no git) | `fork/fujimod` 2,860 files `6bd932b9…`, workspace `fujimod` 3,235 files `e9f89e2f…`: equal to the M35 reference (`reports/m38-prov/baseline/fujimod-trees.txt`) |
| `records/m37-end` | **559 of 559** verified before any M38 edit. `records_check.json` was written later and shows the one M38 harness edit (`still_effects.py`). Its pre-change copy `reports/m38-prov/still_effects.py.m37` equals the sealed bytes |
| `records/m36-end`, `m35-end` | 10 and 13 mismatches. Every one is a later disclosed change whose current bytes equal `m37-end` or `m36-end` (`m38-prov/baseline/records_check.json`) |

## Frozen regression

| Item | Value |
|---|---|
| Command | `python -m pytest tests -q -p no:cacheprovider` (foreground, alone) |
| Start / end | 2026-11-21 02:13:01 → 02:18:16 −06:00 |
| Result | **2,039 passed, 0 failed, 0 skipped, exit 0, 313.68 s** |
| Freeze | raw: 2,128 files before, 2,131 after, 3 differences. All three are **generated outputs** the run wrote into its own output directory (`freeze-before.json`, `pytest.log`, `pytest.times`). **Inputs (everything else): 2,127 before and after, 0 input mutations** |
| Tool | `reports/m38_tools/freeze_compare.py` separates the two classes (tested) |

# X100T milestone 25: baseline and integrity (Gate 0)

*X100T research and development by Bryce Joles.*

2026-11-16. Machine record: `reports/m25-prov/baseline_manifest.json` (55 artifact hashes). **No camera.**

## Verified starting state

| Check | Result |
|---|---|
| Firmware `firmware/x100t/1.11/original/FPUPDATE.DAT` | SHA-256 `8c84b29e…60f3dd3d`, 53,086,984 bytes, verified fail-closed |
| Jake's checkout `<PRIVATE_CHECKOUT>` | HEAD `<private rev>`…`, 0 untracked files; porcelain status byte-identical to `records/m24-end/status.txt` (the 20 pre-existing submodule and walkthrough modifications, not ours) |
| `records/m24-end` | present and consistent |
| Background processes at start | 0 |
| M24 baseline reproduced | **1,446 passed, 0 failed, 0 skipped**, exit 0, 270.29 s (2026-11-16 19:21:32 → 19:26:08 −06:00); tiers: replay 850, static 128, host 412, boots 56; Python 3.14.8, capstone 5.0.7, pytest 9.1.1; log `reports/pytest-m25-baseline.log` |

## The M23 provenance incident, accounted for and repaired

**What happened.** In M23 two untracked background jobs ran `reports/m22_tools/effect_records.py`. Its command line defaulted to `reports/m22-prov`, so one job overwrote M22's `effect_witnesses.jsonl` and `effect_records_summary.json` with the M23 5,000-witness outputs.

**What M25 found** (compared with `records/m22-end/sources.sha256`):

| File | Recorded M22 hash | Found | Status |
|---|---|---|---|
| `effect_witnesses.jsonl` | `5e90e587…` (2,500 lines) | `3593f9f8…` (5,000 lines, == m23-prov) | changed by the incident |
| `effect_records_summary.json` | `c3267415…` | `983b23a1…` (== m23-prov) | changed by the incident |
| `effect_records_sample.jsonl` | `aa2b6192…` | `aa2b6192…` | unchanged |

**Repair.** The census was rerun into a scratch directory with the original cap (2,500). All three outputs reproduced the recorded M22 hashes byte for byte, which also proves the census is deterministic. `m22-prov` was restored from those bytes and verified (`RESTORED-MATCH`). The incident-state files are kept in `reports/m25-prov/m23-incident-evidence/`. Regression test: `test_m22_prov_restored_to_recorded_hashes`.

**Root cause fixed.** `effect_records.py` now refuses to run without `--out-dir` and takes `--witness-cap`; it can no longer default into a historical directory (`test_effect_records_cli_refuses_without_out_dir`).

**Correction to M22.** M22 reported "2,000/2,000" witnesses. The file held 2,500 witnesses; the checker validated the first 2,000.

## Policy

Historical `m*-prov` and `records/m*-end` directories are treated as immutable. The one deliberate write to a historical directory in M25 is the hash-verified restoration above.

# X100T milestone 28: baseline (Gate 0)

*X100T research and development by Bryce Joles.*

2026-11-18. **No camera.**

## Verified

| Check | Result |
|---|---|
| Firmware `firmware/x100t/1.11/original/FPUPDATE.DAT` | 53,086,984 bytes, SHA-256 `8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d` |
| `records/m27-end` | all 412 hashes verify |
| Jake's checkout HEAD | `<private rev>` (unchanged since M20) |
| Jake's checkout untracked files | 0 |
| Jake's checkout working tree | **20 modified entries**: `firmware/x70/1.10/walkthrough.json` and 19 submodule pointers. Identical to `records/m27-end/status.txt` and present unchanged since at least M20. None is ours. |
| Jake's local `origin/main` | `<private rev>`, moved again by shared-checkout activity. No fetch was run. |
| Background tasks at start | none of ours (the only Python processes were this baseline run) |
| Regression | **1,655 passed, 0 failed, 0 skipped, exit 0, 289.61 s** |

The regression ran 2026-11-18 18:17:56 → 18:22:50 −06:00. Command: `python -m pytest tests -q -p no:cacheprovider`. Environment: Python 3.14.8, capstone 5.0.7, pytest 9.1.1, Windows 11 10.0.26200, AMD64 Family 25 Model 68. Records: `reports/pytest-m28-baseline.log` and `.times`.

## Corrections to the M28 brief's audit summary

These statements in the incoming summary do not match the records. They are corrected here and not carried forward.

| Summary statement | Records |
|---|---|
| "Jake's checkout … clean working tree" | 0 untracked, but 20 pre-existing modified entries that are not ours (above). |
| "The M26 baseline of 1,516 tests reproduces" | 1,516 was the M25 → M26 baseline. M27 started from **1,606** and M28 from **1,655**. |
| "The worst was mis-modeling LDM/STM … which removed 22,388 false memory-access instructions" | Two different findings were merged. M26 removed **22,388** non-memory coprocessor words (21,130 main + 1,258 boot/overlays). M27 found the LDM/STM **direction** defect, which changed **0** census sites. |
| "645,926 candidate sites (4,966,142 effects) and 1,072,406 UNKNOWN sites (4,823,546 effects)" | v1 and v2 figures were mixed. 645,926 / 4,966,142 are the **v1** main-population totals. The v2 ledger is 624,796 + 558,682 sites; UNKNOWN 540,649 + 531,757 = 1,072,406 sites; v2 effects 1,214,231 + 727,217. "4,823,546" appears in no record. |
| "88,544 NO_OVERLAP + 4,877,595 UNKNOWN + 0 + 3 = 4,966,142 effects" | That is the M22 v1 effect census, superseded by the sound v2 recount. |
| "Of those [5,233], only 2,664 were backed by encoding proofs; the rest (1,028 sites) are now UNKNOWN" | Different sets. The 5,233 are **withdrawn** v1 claims. 2,664 and 1,028 are **new** v2 upgrades (encoding-backed and analyzer-only respectively). |
| "Menu Layout: Verified Offline" (as a tracker feature) | The menu ABI is a verified **fact**, not a FujiMod feature; the tracker has no such entry. Feature counts stay 3 EMULATOR_ONLY / 53 NOT_IMPLEMENTED. |
| "features upstream discussed (SD boot, controls, ND, EVF) … have no tracker entries" | `controls`, `software-nd`, `sd-boot-v2-runtime` and `sd-boot-v2-stage1-internal-flash-install` **are** tracker entries. The built-in ND, EVF and eye sensor are not. |
| "7 M27 reports" | M27 wrote 4 reports plus the handoff. |
| Gate 3: "hide all custom film slots … camera's internal film index count should still increment" | FujiMod's hide-films (the private upstream repository main, `hide-films` (private source)) hides any film by stable ID (`films.hidden`) and keeps the selected film's row. M28 implements the card-film part to that definition; see `X100T_M28_FEATURE_HIDEFILM.md`. |

**Report placement.** The brief asked for reports in `reports/m28-tools/`. To match M20–M27, the reports stay at the workspace top level, code is in `reports/m28_tools/` and provenance in `reports/m28-prov/`. `reports/m28_tools/README.md` points to them.

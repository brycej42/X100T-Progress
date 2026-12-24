# X100T M84 — Baseline verification

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-18. Emulator and offline only. Evidence: `reports/m84-prov/baseline/` (seals.json, identity.json,
inventory-reconciliation.json).

## 1. Seals

Every sealed record from m69 through m83 verified at the start of M84 (`baseline.py`, copied from M83 and reading
only): 0 bad, 0 missing entries in each.

| Record | Entries | Record | Entries | Record | Entries |
|---|---|---|---|---|---|
| m69-end | 2,980 | m74-end | 8,721 | m79-end | 2,795 |
| m70-end | 5,125 | m75-end | 7,885 | m80-end | 2,940 |
| m71-end | 2,670 | m76-end | 9,427 | m81-end | 3,220 |
| m72-end | 9,837 | m77-end | 2,616 | m82-end | 3,381 |
| m73-end | 12,751 | m78-end | 2,631 | m83-end | 3,781 (manifest fb28d275…28d3) |

Live drift against m83-end: 0 changed and 0 missing. The failed M83 writer run stays preserved as
`records/m83-end-failed-1`. The final M84 pass repeats these checks (X100T_M84_SEAL.md).

## 2. Identity

* Firmware: X100T 1.11 FPUPDATE.DAT, 53,086,984 B, SHA-256 8c84b29e…dd3d.
* Approved runner native: `fork/fujimod/.../_native.pyd`, 130,189,824 B, bd5b709e…ada8.
* Experimental builds 4–10 match their registered SHA-256. Every M84 experimental job ran on build 4, the M60–M83
  qualification build. Build 10 was not used and was not replaced.

## 3. Image inventory

| Configuration | Image | Remaining of 327,680 B | SHA-256 |
|---|---|---|---|
| ARM (M83 default) | 320,700 B | 6,980 B | c5c5097c… |
| Thumb-2, four management files | 306,428 B | 21,252 B | 0dd055e5… (M83's qualified Thumb image) |

The two images differ only in the four SIZE_OPTIMIZED files (`x100t_fx_recipes.c`, `_directory.c`, `_settings.c`,
`_profiles.c`); `inventory_reconcile.py` lists the per-object .text.

## 4. Write guard

The M83 guard (`src/x100t_dev/write_guard.py`) ran as `install(84)` through `reports/m84_tools/__init__.py` in every
M84 tool. It also ran in both regressions (X100T_WRITE_GUARD=84). Writable areas: `m60/qual80/m84-*`,
`m59-experimental/m84/**`, `reports/custom-run/m84-*` and `reports/m84-prov`. No M84 tool imported `m83_tools`. Tools
were copied instead (interworking_audit, post_regression, regress.sh, the report publisher). No guard refusal occurred
in M84. Every attempt was preserved, not overwritten, under `m59-experimental/m84/attempts/`:

* `nr-host-plane-1`
* `framing-view-mode-key`
* `framing-lcd-detail-screen`
* `framing-evf-info-screen`
* the `still_effects.py` and `test_m80_playback.py` copies before each change

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

# X100T M80 — test inventory and reconciliation

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. Collected with `pytest tests --collect-only`.

* M79's list: `reports/m80-prov/collect-m79.txt`.
* M80's list: `collect-m80.txt`.
* Difference: `test-id-diff-m79-m80.txt`.

| Step | Count |
|---|---|
| M78 final | 3,536 |
| M79 final | 3,552 (+16: −1 + 1 + 15 + 1; the "+1" is `test_m57_settings.py::test_value_out_of_range_refuses_the_record[22]`, X100T_M80_BASELINE_VERIFICATION.md §3) |
| Removed in M80 | 0 |
| Added in M80 | 23, all in `tests/test_m80_playback.py` (8 test functions; parametrized: 9 near-miss sizes, 8 RESIZE shapes) |
| **M80 final** | **3,575** = 3,552 − 0 + 23 |

**M80 corrections:** 2 tests in 2 files (X100T_M80_REGRESSION.md §2). Neither changes the count.

**Outside `tests/`:**

* `experimental/m80_supervisor/test_supervise.py`: 9 functions, 12 cases, new;
* `experimental/m63_loader/test_loader.py`: 10, unchanged.

These are not counted in the 3,575.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

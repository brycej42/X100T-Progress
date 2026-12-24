# X100T M82 — Baseline verification

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16. Record: `reports/m82-prov/baseline-verify.txt`. Classification: **VERIFIED**.

| Record | Entries | OK | Bad | Missing |
|---|---|---|---|---|
| m69-end | 2,980 | 2,980 | 0 | 0 |
| m70-end | 5,125 | 5,125 | 0 | 0 |
| m71-end | 2,670 | 2,670 | 0 | 0 |
| m72-end | 9,837 | 9,837 | 0 | 0 |
| m73-end | 12,751 | 12,751 | 0 | 0 |
| m74-end | 8,721 | 8,721 | 0 | 0 |
| m75-end | 7,885 | 7,885 | 0 | 0 |
| m76-end | 9,427 | 9,427 | 0 | 0 |
| m77-end | 2,616 | 2,616 | 0 | 0 |
| m78-end | 2,631 | 2,631 | 0 | 0 |
| m79-end | 2,795 | 2,795 | 0 | 0 |
| m80-end | 2,940 | 2,940 | 0 | 0 |
| m81-end | 3,220 | 3,220 | 0 | 0 |

- M81 manifest: 5edbb97202cb6c8dc239f044d239822fd53a523c0af10bc7cfcd082c3f006e17, 3,220 entries; no drift.
- Firmware 1.11: 53,086,984 B, 8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d.
- Approved emulator `_native.pyd`: 130,189,824 B, bd5b709ef091c25e1a86d72772dcb035fea2cc5081d2085bb9c8dbe6d550ada8.
- Experimental builds 4–10: each package digest matches its loader registration (4 376033b0…, 5 d24b69cf…, 6 3f525c07…,
  7 ca2cc4d0…, 8 859c0923…, 9 3ff7dd58…, 10 48d96423…).
- The record keeps a failed first attempt at the build listing (a Python unpacking error), followed by the rerun.
- Handled first-chance faults (`exr2.py:853 run`) number 10 or 11 between otherwise identical runs. This is
  context-dependent nondeterminism; it is recorded, not hidden, and every run's result is unaffected.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

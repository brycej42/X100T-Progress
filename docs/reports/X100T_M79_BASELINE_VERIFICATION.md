# X100T M79 — baseline verification (§1)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. Source: `reports/m79-prov/baseline-verify.txt`, written by `src/x100t_dev/seal_snapshot.py` `verify` / `drift`.

## 1. Seals

| Seal | Entries | OK | Bad | Missing | `sources.sha256` SHA-256 |
|---|---|---|---|---|---|
| m69-end | 2,980 | 2,980 | 0 | 0 | `e5ac26ce…` |
| m70-end | 5,125 | 5,125 | 0 | 0 | `c0ff7f08…` |
| m71-end | 2,670 | 2,670 | 0 | 0 | `4cdfc47c…` |
| m72-end | 9,837 | 9,837 | 0 | 0 | `5ff580bc…` |
| m73-end | 12,751 | 12,751 | 0 | 0 | `b58eaff2…` |
| m74-end | 8,721 | 8,721 | 0 | 0 | `3b6ea24f…` |
| m75-end | 7,885 | 7,885 | 0 | 0 | `639819fb…` |
| m76-end | 9,427 | 9,427 | 0 | 0 | `e19aab6f…` |
| m77-end | 2,616 | 2,616 | 0 | 0 | `16d91871…` |
| m78-end | 2,631 | 2,631 | 0 | 0 | `2bba5a30859e72498cabca6cad7fd8e15392eaf8c2b6ac334e787c0b34c43081` |

* **`records/m78-end-failed-1`** is preserved. It is the first writer run, which hit WinError 5 on the final rename. Its manifest is byte-identical to m78-end.
* **M78 drift:** 0 changed and 0 missing at the start of M79. At the time of writing, the drift lists exactly the files M79 changed: the generated matrices and ledger, the mod and menu sources, and the corrected tests.
* The 563 unrecovered historical entries stay unverified. No historical manifest was regenerated.

## 2. Identities

| Item | Size | SHA-256 |
|---|---|---|
| Firmware x100t-111 (`FPUPDATE.DAT`) | 53,086,984 | `8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d` |
| Approved emulator | 130,189,824 | `bd5b709ef091c25e1a86d72772dcb035fea2cc5081d2085bb9c8dbe6d550ada8` |
| Build 4 | 194,171,904 | `376033b0…3058` |
| Build 5 | 213,127,168 | `d24b69cf…76ac` |
| Build 6 | 213,127,168 | `3f525c07…62f6` |
| Build 7 | 213,143,040 | `ca2cc4d0…3566` |
| Build 8 | 213,143,040 | `859c0923…e78b` |
| Build 9 (new, M79) | 217,196,032 | `3ff7dd58…4ec4` |

Builds 4-8 are unchanged.

## 3. Recovered state (from local records)

| Item | State |
|---|---|
| B-18 eye sensor | RESOLVED IN EMULATOR (build 5) |
| B-19 X100T configuration pointer | P12 in build 5; M79: fixed upstream (build 9) |
| M76 capability | text entry and RENAME RECIPE, six ratios in Q, -Oz (records/m76-end) |
| Settings capacity | format 3: 512 B, 8 sets × 52 B, 32 value slots per set, `values_count`. M79 writes 23 values. VIGNETTE uses the slot M78 already stored it in (22). Values 24-31 are SETTING CONTROL's policies (`FX_POLICY_FIRST` 24), so value 23 is the one free effect slot |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

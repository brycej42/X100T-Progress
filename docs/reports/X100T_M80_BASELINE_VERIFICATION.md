# X100T M80 — baseline verification (§1, §3)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15, at the start of M80, before any M80 change. Output: `reports/m80-prov/baseline-verify.txt`.

## 1. Seals

Every seal from m69-end to m79-end was verified with `seal_snapshot.verify`: every entry was present and equal.

| Seal | Entries | Bad | Missing | Manifest SHA-256 |
|---|---|---|---|---|
| m69-end | 2,980 | 0 | 0 | `e5ac26ce527e9654acd4562def1c2893fca706a3a965a63581049d76fbebd9bf` |
| m70-end | 5,125 | 0 | 0 | `c0ff7f0861d6c27df9997466a5493a905537566b4d00133d0b7ff01600284e2f` |
| m71-end | 2,670 | 0 | 0 | `4cdfc47ca68a99592d9b74a6494c014a5495342076d933631b595654c61200c6` |
| m72-end | 9,837 | 0 | 0 | `5ff580bc45703701dd8645fe15bc6e8cad468cae70ae03c18a0f1a0e40513456` |
| m73-end | 12,751 | 0 | 0 | `b58eaff296f6ff4dd8adff1517255fea38488ad2abebcb2171ac2c40b8d65314` |
| m74-end | 8,721 | 0 | 0 | `3b6ea24ffac8391a342bb73882a9d9d85d64d68f3c09ed7ef431561a7acf63f8` |
| m75-end | 7,885 | 0 | 0 | `639819fb27566cd5b166976fb264364268926a7211afada6e16982f95091a82d` |
| m76-end | 9,427 | 0 | 0 | `e19aab6f63da4dcb877c3c953a5c517df94c83a97d6f4f90932cec7946c4b512` |
| m77-end | 2,616 | 0 | 0 | `16d91871138898217e09b0bb8718e09653d7e046d9cc0c0178534653316922f1` |
| m78-end | 2,631 | 0 | 0 | `2bba5a30859e72498cabca6cad7fd8e15392eaf8c2b6ac334e787c0b34c43081` |
| m79-end | 2,795 | 0 | 0 | `4279cad8bc4b9a879decd96b6c6b104bc0107ab98b2ce7ce98b55b24931281a3` |

Other checks:

* M79 drift at M80 start: 0 changed, 0 missing.
* `records/m78-end-failed-1` is kept.
* The 563 unrecovered historical entries keep their classification.

## 2. Immutable inputs

| Input | Size | SHA-256 |
|---|---|---|
| X100T 1.11 firmware | 53,086,984 | `8c84b29e3b9b4b7385653e66c7027707995826ddf29a7e80232302de60f3dd3d` |
| Approved emulator `_native.pyd` | 130,189,824 | `bd5b709ef091c25e1a86d72772dcb035fea2cc5081d2085bb9c8dbe6d550ada8` |
| Build 4 | 194,171,904 | `376033b0…8d313058` |
| Builds 5 / 6 / 7 / 8 | 213,127,168 / 213,127,168 / 213,143,040 / 213,143,040 | `d24b69cf…` / `3f525c07…` / `ca2cc4d0…` / `859c0923…` |
| Build 9 | 217,196,032 | `3ff7dd58cb3b8f913df5ab4a06966144986665e6b87f080b8f002ffa59c94ec4` |

## 3. The extra M79 test (§3)

M79's regression said +16 against M78, with one case "not attributed". The collected test IDs explain it (`reports/m80-prov/collect-m78.txt`, `collect-m79.txt`, `test-id-diff-m78-m79.txt`):

| Change | Count |
|---|---|
| `test_m78_vignette.py::test_mod_integration_is_global_and_menu_free` removed (replaced, M79) | −1 |
| `test_m78_vignette.py::test_mod_integration_is_a_native_effect_value` added (its replacement) | +1 |
| `tests/test_m79_vignette_native.py` (15 cases) | +15 |
| **`tests/test_m57_settings.py::test_value_out_of_range_refuses_the_record[22]`** | **+1** |
| Total | **+16** (3,536 → 3,552) |

The unattributed case is the parametrized `[22]` of `test_value_out_of_range_refuses_the_record`. The test is parametrized over `range(COUNT)` with `COUNT = len(LIMITS)`, one case per settings value. M79 added VIGNETTE as settings value 22, which added a 23rd limit and so a 23rd case: a record whose value 22 is past VIGNETTE's maximum must be refused.

It is a legitimate test: it checks that a record with a value past the new maximum is refused. It is kept.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

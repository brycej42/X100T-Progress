# X100T M86 — Baseline, write guard and the pre-seal classification check

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-20. All work offline and emulator-only. Write guard 86 on for every M86 tool and test.

## 1. Seals m69–m85

`reports/m86_tools/baseline.py` (copied from M85's) re-hashed every sealed file of `records/m69-end` …
`records/m85-end` against its manifest and archived objects. Output: `m59-experimental/m86/baseline.out`.

| Seal | Entries | Bad | Missing |
|---|---:|---:|---:|
| m69-end … m84-end (16 seals) | 2,616–12,751 each | 0 | 0 |
| m85-end | 4,115 | 0 | 0 |

**17 seals, 0 bad, 0 missing.** m85-end's manifest is f984eb24edcb8cd8cbcb8a69a15193ed4d5960351068c9afbd9756effa87d11e,
as published. The m85-end drift check lists 0 changed and 0 missing files. The approved emulator (`_native.pyd`
bd5b709e…) and experimental builds 4–11 match their registered hashes (build 11: package 6692a8b0). The same checks run
again after the final regression (X100T_M86_SEAL.md).

## 2. The withdrawn M85 attempt

M85's first seal write (manifest afbb7931…) stays preserved, unchanged, in
`m59-experimental/m85/attempts/m85-end-attempt-1` with its README. The six reports that used unapproved answer classes
are kept as written in `attempts/reports-unapproved-classes/`.

## 3. Write guard

`reports/m86_tools/__init__.py` installs guard 86 (`write_guard.install(86)`) on import. A process already under a later
guard installs nothing, and its writes to `reports/m86-prov` are refused. A process under an earlier guard raises. Every
M86 runner, test and shell queue runs with `X100T_WRITE_GUARD=86`.

Three M85 tests imported the guard-85 package and could not be collected under guard 86. They were corrected, each
annotated "M86 correction":

* `tests/test_m85_film_roll_model.py`: loads M85's model by path;
* `tests/test_m85_blocker_database.py`: reads the M86 register and lists M85's sealed files as historical;
* `tests/test_m77_naming_and_builds.py`: the current milestone pin is M86.

## 4. Pre-seal classification check

M85's first seal had to be withdrawn because six reports used answer classes outside the approved set. M86 adds a check
that runs before anything is written:

* `reports/m86_tools/classifications.py` checks the class column of every `| # | Question | Class |` table, refused
  labels in prose (code spans excepted), and unknown upper-case hyphenated labels. Approved classes are exactly
  VERIFIED, PARTIAL, HOST-ONLY, DEVELOPMENT-ONLY, BLOCKED, DEFERRED and UNEXERCISED, each optionally with a
  parenthesized qualifier.
* `publish_reports.py` refuses to write any report when one draft fails.
* `write_end_record.py` runs the same check over every published `X100T_M86_*.md` before it hashes anything. A failing
  report stops the seal before a file is written.
* `tests/test_m86_classifications.py` (37 tests): M85's published reports pass; the withdrawn texts fail (62
  problems).

| # | Question | Class |
|---|---|---|
| 1 | Do seals m69–m85 verify? | VERIFIED (17 seals, 0 bad, 0 missing) |
| 5 | Is the write guard effective? | VERIFIED (active in every M86 tool and test) |

The withdrawn M85 attempt is preserved, and an invalid classification is refused before anything is sealed.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

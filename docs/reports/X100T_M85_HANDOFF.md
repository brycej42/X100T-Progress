# X100T M85 — Hand-off

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-20. Emulator and offline research only. No camera, no installation, no NAND write or SD package, no commits,
no upstream contact, no wireless network experiment, and no new memory region. The 327,680-byte experimental
allocation is the limit.

## 1. Outcome

| Area | Result | Report |
|---|---|---|
| Baseline | m69–m84 verify (16 seals, 0 bad, 0 missing) at start and end. The −106 is scope; the "two changed files" are reconciled. | BASELINE |
| Blocker register | Generator isolated; 28 records, 17 unresolved; 23 tests | BLOCKERS |
| B-15 framing | Added-ratio boundary reproduced on LCD and EVF in emulation, opt-in, BLACK only; OVF no claim | FRAMING |
| Build 11 | Built offline from openfugaku-tools 20f74bcc + B-22. Pixels equal build 10 in 20/20 JPEG pairs; build 10 stays the reference. | BUILD11, UPSTREAM_REVIEW |
| B-27 / CUSTOM BKT | B-27 narrowed; CUSTOM SETTINGS BKT not implemented | CUSTOM_SETTINGS_BKT |
| B-28 / stacks | FILM SIM BKT route repaired; task 27 margin 1,320 B held; RAW CONVERSION off task 27 | TASK_STACK, BUILD11 §4 |
| -Oz | 303,704 B, byte-identical; DEFERRED | MEMORY |
| Photographic | 20 films preserved; a private upstream change not applied; no grain PR adopted; SMOOTH SKIN unexercised | GRAIN_REVIEW |
| Recipes | C1, C7 and a cold-booted partial favorite (C3) restore correctly | RECIPES |
| FILM ROLL | Host model corrected to count acquisitions; 27 tests | FILM_ROLL_DESIGN |
| Final regression | 3,752 passed, 0 failed, 0 mutations; loader and supervisor 22 passed | FINAL_REGRESSION |
| Seal | `records/m85-end`; count and hash in the hand-over note outside the seal | SEAL |

## 2. Files changed in M85

* **Code and tests:**
  * `mod/x100t_framing.c` (composer hook);
  * `src/x100t_dev/still_effects.py` (`FRAMING_SITES`);
  * `tests/host/framing_host.c`;
  * `experimental/m63_loader/loader.py`, `run.py` and `test_loader.py`.
* **Tests:**
  * new: `tests/test_m85_framing.py`, `tests/test_m85_blocker_database.py` and `tests/test_m85_film_roll_model.py`;
  * annotated: `tests/test_m84_framing.py` (reduced), `test_m77_naming_and_builds.py`, `test_m78_standing.py` and
    `test_m83_evidence.py`.
* **Evidence and documents:**
  * `reports/m85_tools/*` and `reports/m85-prov/*`;
  * the blocker register;
  * the standing documents.
* **Attempts and pre-change copies:** in `m59-experimental/m85/attempts/`, each with notes. They cover:
  * RAW CONVERSION watchdog and idle;
  * the B-27 alias;
  * the framing ADC controls and no-eye lever;
  * the stack-run card budget and marker;
  * the build 11 tries;
  * the standing documents before editing.

## 3. Answers

Classes are the approved set (VERIFIED, PARTIAL, HOST-ONLY, DEVELOPMENT-ONLY, BLOCKED, DEFERRED, UNEXERCISED), with
qualifiers in parentheses. DEVELOPMENT-ONLY marks evidence from the experimental builds 10 and 11.

| # | Question | Class | Answer and evidence |
|---|---|---|---|
| 1 | Seals | VERIFIED | m69–m84: 16 seals, 0 bad, 0 missing, at start and end. The m84 live drift is 17 files, all M85 edits. `records/m85-end` is written last (SEAL). |
| 2 | Why 106 fewer | VERIFIED | 478 m83-only entries, all M83 evidence, against 372 m84-only, all M84 evidence. Nothing was lost; m83-end verifies all 3,781 (BASELINE §2). |
| 3 | Blocker DB repaired | VERIFIED | Only the register files are written. B-02/15/24/27/28 are in. 28 total, 17 unresolved, computed. 23 tests (BLOCKERS). |
| 4 | LCD framing | VERIFIED (emulator) | The clip equals the computed crop for all six added ratios; stock ratios are unchanged. It holds through half-press, Q, DISP, playback, sizes and recall. Opt-in (FRAMING §3–4). |
| 5 | EVF | DEVELOPMENT-ONLY (build 10) | Build 10 with the eye sensor: every cut edge equals the computed finder crop (FRAMING §5). |
| 6 | OVF | UNEXERCISED (no OVF claim) | Optical; framebuffer evidence does not apply. |
| 7 | Visible equals JPEG | PARTIAL (LCD verified in emulator; EVF unmeasured) | The JPEG covers 97.5–99.2% of the field, centered within 3.2 px, pixel aspect 0.99–1.00: stock's own band. EVF alignment is not measured. |
| 8 | Presentation modes | PARTIAL (BLACK only) | BLACK works. LINE and SEMI-TRANSPARENT are not implemented. OFF = the build without `X100T_FRAMING`. |
| 9 | Build 11 created | DEVELOPMENT-ONLY (built, registered) | Offline cargo build; `_native.pyd` 6692a8b0; registered as '11', opt-in. |
| 10 | Upstream contents | VERIFIED | 20f74bcc (a private upstream change) contains 59734163b, a private upstream change, a private upstream change, a private upstream change and a private upstream change (reference only), plus the local B-22 patch. a private upstream change is reference (BUILD11 §1). |
| 11 | Reproduces build 10 | DEVELOPMENT-ONLY | 19 workflows, same outcomes. 20/20 JPEG pairs pixel-identical, 18 byte-identical (2 differ by an Exif timestamp second). Screens differ only in timing transients; ticks −2.3..+1.8%. |
| 12 | Auto shutdown | DEVELOPMENT-ONLY | AUTO POWER OFF 2 MIN powers off at about 2.13 G ticks and returns to REC on both builds. Power switch OFF/ON works on both. |
| 13 | Fast shutter | DEVELOPMENT-ONLY (exposure: B-07) | 1/15–1/1000 s: JPEGs byte-identical across builds. Completion 69–71 M ticks after the press; live view is back by then. Exposure is not claimed (B-07: brightness does not follow speed). |
| 14 | Cache timing | DEVELOPMENT-ONLY | Off for equivalence. On: pixels identical, virtual time −6.3..−21.2%, host time 2.0–3.3×. X-E2S costs, not X100T timing. |
| 15 | B-27 | PARTIAL (B-27 narrowed) | Three identical stock pass entries per JPEG, interleaved 2/3/3/1 inside a bracket; slots unread; 0xca2710 not written (CUSTOM_SETTINGS_BKT). |
| 16 | Development identity | BLOCKED (B-27) | No stable identifier or bounded index found. a private upstream change's X70 keying has no located X100T counterpart. |
| 17 | CUSTOM BKT implemented | BLOCKED (B-27) | Gated on B-27, as instructed. |
| 18 | Three correct JPEGs | BLOCKED (B-27) | Not applicable. FILM SIM BKT's three JPEGs are correct and reproducible in emulation. |
| 19 | Match references | BLOCKED (B-27) | Not applicable. FILM SIM BKT JPEGs are byte-identical across build 10, build 11 and -Oz. |
| 20 | Config restored | BLOCKED (B-27) | No custom config exists. Repeated brackets reproduce the film order, and singles keep their film (no stale state). |
| 21 | B-28 | PARTIAL (B-28 narrowed) | The FILM SIM BKT route is repaired and measured. The approved-runner RAW CONVERSION still fails ("JPEG marker prefix is invalid"). |
| 22 | RAW CONVERSION task owner | DEVELOPMENT-ONLY (no effects) | Not task 27 (496 B, unchanged). Task 29 (entry 0x982104, priority 6) rises 236→452 B; it is the candidate. No effects were on. |
| 23 | Bracket task owner | VERIFIED (emulator, passive) | Task 27 for FILM SIM BKT and DR BKT: 1,752 B, as for a single shot. |
| 24 | Lowest margin | PARTIAL (measured workflows) | Task 27: 1,320 B in every measured effect workflow. Any task: stock's task 110 at 344 B, unchanged by the mod. Not extended to RAW CONVERSION with effects. |
| 25 | IRQ bounds | PARTIAL (IRQ-mode stack unexercised) | IRQ frames are included in each task's high-water mark; the IRQ-mode stack is not measured. |
| 26 | Starvation | PARTIAL (ready-wait unmeasured) | No ready-wait measurement; no X100T failure proven, so no priority changed. |
| 27 | Leaks | VERIFIED (emulator, measured cycles) | Repeated singles, brackets, DR and continuous: entered = exited, acquired = released, 0 lease skips, no stack growth. |
| 28 | -Oz | DEFERRED | 303,704 B (−2,724 B); every-effect and FILM SIM BKT JPEGs byte-identical; same stack. No full regression on it. |
| 29 | Image size | VERIFIED | Default 306,428 B (unchanged); framing 306,988 B; -Oz 303,704 B. |
| 30 | Headroom | VERIFIED | 21,252 B on the default within 327,680 B; no new region. |
| 31 | Films preserved | VERIFIED | 20 films unchanged; film suites pass; a private upstream change not applied. |
| 32 | Grain adopted | DEFERRED (none adopted) | a private upstream change (101,696 B store) does not fit; a private upstream change, a private upstream change and a private upstream change are stacked on a private upstream change. OFF output unchanged. |
| 33 | Smooth Skin natural | UNEXERCISED | No legitimate natural portraits. |
| 34 | Seven partial-recipe workflows | PARTIAL (C4–C6 unexercised) | Native in M83; host suites pass. M85 adds C1, C7 and the cold-booted C3 favorite. C4–C6 and EDIT/SAVE CUSTOM are unexercised. |
| 35 | Film Roll model corrected | HOST-ONLY | RAW+JPEG = 1, FSIM BKT = 1, AE = 3, conversions = 0, plus edge cases; 27 tests. |
| 36 | Open blockers | VERIFIED | B-01, 02, 04, 06, 07, 08, 09, 10, 12, 13, 14, 15, 16, 17, 24, 27, 28. |
| 37 | Regression inventory | VERIFIED | 3,699 − 10 + 63 = 3,752 (FINAL_REGRESSION §2). |
| 38 | Loader results | VERIFIED | 22 passed, exit 0. |
| 39 | Mutations | VERIFIED | 0 input mutations; 79 handled faults, M82's distribution. |
| 40 | Seal hash | VERIFIED | In `m85-handover.md`, outside the seal (SEAL §1). |
| 41 | M86 priorities | DEFERRED (not begun) | RAW CONVERSION with effects (B-28); B-27 then CUSTOM BKT; framing default decision; -Oz regression; build 11 reference matrix and the movie gap; scheduling and the IRQ stack (X100T_NEXT_MILESTONE.md). |

**M85 does not begin M86.**

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

# X100T M78 — hand-off: wireless completion, photographic engine integration, playback compatibility and EXR II development

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Emulator only, native keys only. Record: `records/m78-end` (snapshot seal with output isolation). M79 was not begun.

## 1. Result

| Track | Outcome | Report |
|---|---|---|
| Baseline (§3-§5) | m69-m77 seals verify (2,980 … 2,616 entries, 0 changed, 0 missing). Firmware, emulator, builds 4 and 5 hashes equal. `records/m76-end-failed-1` present. | `reports/m78-prov/baseline-verify.txt` |
| Duplicate names (§8) | **One defect fixed:** the unchanged-name rename was refused (−64) when another file shared the name. Six cases recorded on M77 and M78 plans. | X100T_M78_RECIPE_STORAGE.md |
| Build 5 (§9) | Unchanged, opt-in. Recommendation B stands. Candidates **6, 7 and 8** are independently identified and opt-in. | X100T_M78_VIRTUAL_PHONE.md |
| Upstream (§10) | Cutoff the private upstream repository `<private rev>`, fujimod `22341bb0`; 18 items reconciled. | X100T_M78_UPSTREAM_RECONCILIATION.md |
| A: virtual phone (§11-§13) | **NOT ESTABLISHED.** Phone attaches (P14, build 7); stock never hosts (no beacon); the overlay path is refused (two upstream defects). | X100T_M78_VIRTUAL_PHONE.md |
| B: PC AUTO SAVE (§14-§17) | **NOT COMPLETE.** Supply-off reproduced with and without a capability reply; the hypothesis is refuted; B-20 opened. | X100T_M78_PC_AUTO_SAVE.md |
| Wireless with mod outputs (§18) | not exercised (no session); largest mod JPEG 10.8 MB < 12.29 MB | X100T_M78_PHOTOGRAPHIC_COMPATIBILITY.md |
| Eye sensor (§19) | unchanged (B-18 resolved in emulator, build 5) | X100T_M78_PHOTOGRAPHIC_COMPATIBILITY.md |
| C: playback (§20-§21) | **Exercised.** On L 65:24 FINE+RAW, stock refuses RAW CONVERSION, RESIZE and CROP cleanly; 3:2 completes all three. No fix (cause not located). | X100T_M78_PLAYBACK_GEOMETRY.md |
| D: GRAIN TEXTURE, grain bracketing (§22-§25) | not integrated: upstream texture is an engine constant; in-bracket semantics read from source | X100T_M78_GRAIN_TEXTURE.md, X100T_M78_GRAIN_BRACKETING.md |
| E: SMOOTH SKIN (§26-§27) | measured (4,748 B code, 95,240 B lease), not integrated | X100T_M78_SMOOTH_SKIN.md |
| F: VIGNETTE (§28-§29) | **Integrated for development (no menu row).** 0.30/0.60/0.86 EV, no banding, OFF byte-identical. | X100T_M78_VIGNETTE.md |
| NR (§30) | BLOCKED (B-02); a private upstream change's addresses recorded | X100T_M78_NOISE_REDUCTION.md |
| Calibration (§31) | compared only with a private upstream change: same method family, different numbers | X100T_M78_FILM_CALIBRATION.md |
| §32-§38 | no build 4/5 saturation difference; fractional RAW CONVERSION, card-film BKT, C1-C7 names and −47/−48/−49 unchanged | X100T_M78_PHOTOGRAPHIC_COMPATIBILITY.md, X100T_M78_RECIPE_STORAGE.md |
| Memory (§39-§40) | final plan 311,572 B, headroom 16,108 B; spill disabled; no new buffer | X100T_M78_MEMORY_ACCOUNTING.md |
| Provenance (§45) | one engine copied unchanged (lib/tone-effects + a private upstream change); builds 6-8 local GPL builds | X100T_M78_SOURCE_PROVENANCE.md |

## 2. Five-level check (§41)

| Change | Host | Emulator, stock comparison | Emulator, mod (plan-m78) | Experimental builds | Physical |
|---|---|---|---|---|---|
| Rename-unchanged rule | source test | M77 plan reproduces the defect | 6 cases, as expected | build 4 | NOT EXERCISED |
| VIGNETTE | 8 host tests (4896×3264) | OFF = plan-name2, byte for byte | 4 grades, 3 scenes, 65:24; plan-m78 = plan-vig bytes | build 4 | NOT EXERCISED |
| Candidate builds 6-8 | loader tests | builds 4 and 5 unchanged | — | phone attaches on 7; overlay refused on 6/8 | NOT EXERCISED |

## 3. Preservation (§7, §42)

* Every M77 feature and pin is preserved. Four pins were updated deliberately, each marked "M78 correction":
  * `tests/test_m51_memory.py` and `tests/test_m76_text_entry_and_aspects.py`: the compile level line now includes `UPSTREAM_SIZE` (VIGNETTE's engine at -Os);
  * `tests/test_m77_naming_and_builds.py`: the standing blocker database is M78 and ends B-18, B-19, B-20;
  * `experimental/m63_loader/test_loader.py`: the unknown build is '9', and BUILDS 6/7/8 are asserted exactly, with build 5 unchanged and DEFAULT_BUILD '4'.
* The m77-n-twice reproducer and NAME RECIPE still pass (`tests/test_m77_naming_and_builds.py`).
* VIGNETTE OFF and the default menu are unchanged (FX_LIMITS 22 entries; no VIGNETTE in `fx_menu.py`).

## 4. Blockers (§43)

* **B-18:** RESOLVED IN EMULATOR (unchanged).
* **B-19:** WORKED AROUND LOCALLY (P12 in builds 5-8).
* **New: B-20**, emulator supply-off after playback refusals and in PC AUTO SAVE.
* **B-02 and B-10:** evidence extended.

Database: X100T_BLOCKER_DATABASE.md (20 blockers).

## 5. Candidate lists (§51)

**Community (upstream) candidates, for later integration:**

* a private upstream change VIGNETTE menu row and walkthrough (engine already in);
* `lib/smooth-skin`;
* a private upstream change NR rows (needs B-02);
* a private upstream change film rows (needs a camera reference);
* fujimod `96bad6ecc` / a private upstream change (supply);
* fujimod a private upstream change (PC client);
* jpeg-max (a private upstream change).

**Original-extension candidates (ours):**

* the playback size classification for non-3:2 frames;
* a SMOOTH SKIN band driver;
* a VIGNETTE row with all four options and a walkthrough;
* AUTO grain and ACROS's grain term in FILM SIMULATION BKT;
* the HALATION fallback check in brackets;
* C1-C7 names (settings format 4).

## 6. Regression and seal (§46-§48, §52)

**Focused tests first:** the 1,444 tests over the changed sources found 3 pin failures, all from deliberate M78 changes, and they were corrected (§3). The affected files then passed (103).

**Full regression, run alone** (`reports/m78_tools/regress.sh reports/m78-prov/final`, faulthandler on):

| Measure | Value |
|---|---|
| Result | **3,536 passed / 0 failed / 0 skipped** (M77 3,521 + 15 new: vignette 8, duplicate names 3, standing 4) |
| Exit code | 0, 14 min 15 s |
| Handled Unicorn faults | 79, identical by test and by innermost frame to M77's final (`faults.txt`); 0 fatal, 1 thread |
| Freeze | 173,439 files before, 173,447 after; scope now includes `adapted/` and `experimental/` |
| Differences by category | 21 GENERATED TEST OUTPUT (host executables, `vignette-host` included), 5 TEMPORARY WORKING FILE (film-ui thunks), 1 GENERATED TEST FIXTURE, 3 RUN OUTPUT |
| Mutations / unexpected | **0 mutations, 0 unexpected** (104,574 immutable inputs); every harness source unchanged |

**Other checks:**

* Taylor's engines and halation: 27 files, 0 changed.
* tone-effects copy: 7 files, 0 changed.
* Jake's checkout: status identical to `records/m77-end` (HEAD `<private rev>`).
* No file was modified during the run.

**Seal:** `records/m78-end` was written after the regression by `reports/m78_tools/write_end_record.py`, with its log outside the workspace (output isolation, §46). `records/m76-end-failed-1` is untouched.

## 7. Not done

* No commits, no pushes, no upstream contact.
* No real network, no Focalized UI, no Deep Research, no installation package, no camera execution.
* The 563 unrecovered historical entries are not verified (X100T_M69_HISTORICAL_INTEGRITY.md).

## 8. Credits (§53)

Credits remain as the line above. Newly integrated work in M78:

* Taylor Chapman's `lib/tone-effects`, with contributions by Jake Teton-Landis, Marian Mularski (MariMul) and justjake;
* tomasrotger's a private upstream change VIGNETTE port;
* Daniel Cook's libfuji request layout, as data.

Read and compared: itsties' a private upstream change, tho160's a private upstream change, Christopher Rudmin's a private upstream change and a private upstream change.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

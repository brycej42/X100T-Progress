# X100T M84 — Hand-off

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. Emulator and offline research only: no camera, no installation, no NAND or SD package, no commits, no
upstream contact, no wireless network experiment, no new memory region. The 327,680-byte experimental allocation is
the limit.

## 1. Outcome

| Area | Result | Report |
|---|---|---|
| Default configuration | **Adopted:** native playback hooks and Thumb-2 for the four management files (image 306,428 B, 21,252 B free, SHA-256 0dd055e5, M83's qualified Thumb bytes). Fallbacks `X100T_PLAYBACK=0` and `X100T_THUMB=ARM`. | PLAYBACK_DEFAULT, THUMB_DEFAULT |
| CROP | 18/18 added sizes pass in ARM and Thumb with identical measurements; mixed cards B = D; stock frames unchanged | PLAYBACK_DEFAULT |
| B-15 framing | Not working; narrowed to the composer FUN_013113b0 (BL 0x13117a0); the opt-in hook site is never called in live view | FRAMING |
| CUSTOM SETTINGS BKT | Not implemented. Development brackets (FILM SIM/ISO/WB) make one acquisition; AE/DR make three. Per-development index unidentified (B-27). | CUSTOM_SETTINGS_BKT |
| Task stack | Task 27, [0xD7DF00, 0xD7EB00), 3,072 B; every-effect high-water 1,752 B; 1,320 B margin | TASK_STACK |
| NR | B-02 blocked: stock −2/0/+2 recorded, pixels identical | NOISE_REDUCTION |
| Upstream | 13 + 12 PRs classified; build 10 lacks openfugaku-tools a private upstream change/#1531/#1507; build 11 ranked for M85 | UPSTREAM_REVIEW |
| Final regression | 3,699 passed, 0 failed, 0 skipped on the default, alone (attempt 1 preserved) | FINAL_REGRESSION |
| Seal | `records/m84-end`; count and hash in the hand-over note outside the seal | SEAL |

## 2. Files changed in M84

* `src/x100t_dev/still_effects.py`:
  * defaults: playback on, Thumb four files;
  * opt-in FRAMING sites and source.
* `tests/test_m80_playback.py`: annotated default correction.
* New:
  * `mod/x100t_framing.c`;
  * `tests/host/framing_host.c`;
  * `tests/test_m84_framing.py`;
  * `reports/m84_tools/*`.

Attempts are preserved in `m59-experimental/m84/attempts/`:

* `nr-host-plane-1`;
* the framing view-mode, LCD-detail and EVF-info runs;
* `final-regression-1`;
* the pre-change source copies.

## 3. Answers

| # | Question | Class | Answer and evidence |
|---|---|---|---|
| 1 | Did every historical seal verify before and after M84? | VERIFIED | Before: m69–m83 all ok (BASELINE). After: m69–m83 all verify again (0 bad, 0 missing; baseline/seals-after.json). Live drift since m83-end is only still_effects.py and test_m80_playback.py, the M84 changes. |
| 2 | Did the archive write guard prevent every attempted mutation? | VERIFIED | Guard 84 was active in every tool and both regressions. No refusal was raised, because no M84 step attempted a protected write. Protected contents and mtimes: the protected archive, start vs end of M84, shows 0 content, 0 metadata, 0 added and 0 missing (archive/compare-before-after.txt); the 71,895 files protected in M83 are unchanged in content and mtime (since83-after.json) |
| 3 | Did all 18 CROP sizes pass on the current candidate? | VERIFIED (emulator) | Yes: 18/18 in B and D, identical (crop.json) |
| 4 | Did native playback become the default emulator configuration? | VERIFIED (emulator) | Yes; `X100T_PLAYBACK=0` is the fallback |
| 5 | Did stock playback remain unchanged? | VERIFIED (emulator) | Yes for stock images: B = A on every stock frame of both mixed cards. Added-ratio frames differ by design. |
| 6 | Did RAW geometry remain opt-in? | VERIFIED | Yes (0 RAF sites in every default configuration; configurations.json) |
| 7 | Did all four ARM/Thumb and playback configurations build? | VERIFIED | Yes: A/B 320,700 B, C/D 306,428 B |
| 8 | Did differential replay reveal any unexplained changes? | VERIFIED (emulator) | No: B = D on CROP and mixed cards; ARM and Thumb every-effect JPEGs are byte-identical |
| 9 | Did the complete Thumb regression pass? | VERIFIED | Yes: 3,687/0 (D, pre-switch), then 3,699 passed, 0 failed, 0 skipped on the default, alone (attempt 1 preserved) |
| 10 | Did Thumb become the default emulator configuration? | VERIFIED (emulator) | Yes; `X100T_THUMB=ARM` is the reference |
| 11 | How many bytes remain in the final image? | VERIFIED | 21,252 B of 327,680 (image 306,428 B) |
| 12 | Was -Oz adopted, rejected, or deferred? | DEFERRED | Measured −2,724 B (Thumb) / −2,756 B (ARM); needs its own regression (MEMORY) |
| 13 | What is the earliest divergence in the stock framing path? | VERIFIED (emulator, passive) | FUN_01143320 is never called in live view. Live view's clip comes from composer FUN_013113b0 → FUN_012054e4 (BL 0x13117a0) → 0x178d79c → FUN_01204fd8 → FUN_0096af54 → FUN_00964294 → clip 0xc61558. |
| 14 | Does native LCD framing work? | BLOCKED (B-15) | No: the preview keeps (0,0,720,480) for added ratios |
| 15 | Does the EVF framing path work? | NOT VERIFIED | No: 0 hook calls across lever presses |
| 16 | What is verified about OVF behavior? | UNEXERCISED | Nothing; an emulated framebuffer does not show the optical finder |
| 17 | Does real saved-image geometry agree with the preview? | VERIFIED (emulator) | No: JPEGs are correctly shaped (for example L 65:24 4896×1808), but the preview shows the full 3:2 frame |
| 18 | How does the X100T identify individual bracket processing runs? | PARTIAL (passive) | The per-press counter is DRIVE root 0xa9f944 +0x16BC; the per-development index is not identified (B-27) |
| 19 | Was CUSTOM SETTINGS BKT implemented? | DEFERRED | No |
| 20 | How many distinct, valid files does one bracket produce? | VERIFIED (emulator, stock) | 3 JPEGs per press in FILM SIM/ISO/WB/AE/DR BKT. The first three are one acquisition, AE and DR three. |
| 21 | Do bracket outputs match independently configured references? | UNEXERCISED | Not compared |
| 22 | Are original shooting settings restored after bracketing? | UNEXERCISED | Not measured for a custom bracket (none exists) |
| 23 | What task owns each still processing stage? | VERIFIED (passive) | The still pass runs on task 27 (entry 0x982104, priority 9). Other stages' owners were not separated. |
| 24 | What are its verified stack boundaries? | VERIFIED (passive) | [0xD7DF00, 0xD7EB00), 3,072 B, from the kernel creation record |
| 25 | What is its observed stack high-water mark? | VERIFIED (emulator) | 1,752 B (every effect; also ULTRAFINE, FINE+RAW, 3 shots, ARM); stock 496 B |
| 26 | What remaining stack margin is established? | VERIFIED (emulator) | 1,320 B on those paths. Not established for FILM SIM BKT, RAW CONVERSION or the IRQ stack. |
| 27 | Does stacked-effect processing starve any stock task? | PARTIAL | No halt, guard break or failed write; ready-wait time unmeasured |
| 28 | Was extended noise reduction implemented? | BLOCKED (B-02) | No |
| 29 | Does its photographic output differ predictably? | BLOCKED | Unanswerable: the emulator applies no NR (pixels identical at −2/0/+2) |
| 30 | Were existing film calibrations preserved? | VERIFIED | Yes: film sources byte-identical to m83-end; ARM = Thumb output |
| 31 | Was the upstream preview chroma correction applicable? | REFERENCE ONLY | No (a private upstream change would double-correct the X100T's relative rows) |
| 32 | Were any grain improvements adopted? | DEFERRED | No (a private upstream change reference, a private upstream change deferred; OFF unchanged, AUTO absent) |
| 33 | Did SMOOTH SKIN pass real photographic fixture validation? | UNEXERCISED | No real portraits; procedural-fixture evidence from M83 only |
| 34 | Which non-skin changes remain? | VERIFIED (M83 fixtures) | Textured non-skin regions (hair, fabric, foliage) soften at WEAK and STRONG |
| 35 | Do partial recipe favorites persist across cold boot? | UNEXERCISED | Not run |
| 36 | Which native C1-C7 workflows remain unexercised? | UNEXERCISED | Cold boot with a partial favorite; C1 and C3–C7 with partials; EDIT/SAVE of such a slot; RENAME of a partial (host only) |
| 37 | How many bytes were recovered through optimization? | VERIFIED | 14,272 B by adopting the qualified Thumb default; 0 by new optimization |
| 38 | What changed concerning B-24 and wireless? | VERIFIED | Nothing. a private upstream change is not an X100T port. PC AUTO SAVE tests pass. |
| 39 | What is the proposed FILM ROLL architecture? | HOST-ONLY (design) | One settings-format-3 record; it counts written JPEGs and restores the previous recipe at the end (FILM_ROLL_DESIGN) |
| 40 | Which blockers were resolved, narrowed, or added? | VERIFIED | B-15 narrowed; B-02 extended; B-27 and B-28 added; none resolved; default decisions taken |
| 41 | What is the final regression inventory? | VERIFIED | 3,699 collected = 3,687 + 12 new (test_m84_framing.py), 0 removed, 1 annotated correction (test_m80_playback); 3,699 passed in 943.98 s |
| 42 | What are the final loader and supervisor results? | VERIFIED | test_loader.py and test_supervise.py run separately: 22 passed, exit 0 |
| 43 | Were there unexplained emulator faults or input mutations? | VERIFIED | No. 78 handled faulthandler reports, identical per test and frame to M83. 0 input mutations. One uncategorized file, framing_host.exe, comes from the new test. |
| 44 | What is the M84 seal hash and entry count? | VERIFIED | Published outside the seal (m84-handover.md), as a report cannot contain its own seal's hash |
| 45 | What are the ranked M85 priorities? | DEFERRED (not begun) | 1. Re-site framing to 0x13117a0 and qualify the clip and JPEG match. 2. Experimental build 11 (a private upstream change with 59734163b, a private upstream change, a private upstream change) with a still-matrix comparison. 3. Regenerate the blocker register (B-27, B-28). 4. The per-development bracket index (B-27), then CUSTOM SETTINGS BKT. 5. Stack margin for FILM SIM BKT and RAW CONVERSION, and the IRQ stack. 6. The record-dispatcher ready wait. 7. -Oz qualification. |

Do not begin M85 from this report.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

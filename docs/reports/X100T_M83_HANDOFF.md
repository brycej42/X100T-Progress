# X100T M83 — Handoff

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-17/18. Record: `records/m83-end` (X100T_M83_SEAL.md). M84 is ranked below and not begun.

All evidence is emulator or host evidence. No camera was touched. Nothing was committed or pushed. No contributor was
contacted.

## 1. Outcome

| Track | Result | Report |
|---|---|---|
| Baseline | M82 state verified; seals m69–m82 verified | BASELINE_VERIFICATION |
| Archives | write guard; M81 incident kept visible; before/after snapshots | ARCHIVE_PROTECTION |
| A Thumb-2 | **qualified in emulation, opt-in**; ARM stays default | THUMB2_QUALIFICATION, DEFAULT_CONFIGURATION |
| B Playback | **qualified in emulation, opt-in** (RESIZE 36/36 with M81's set rerun; three mixed cards, stock power-off and cold boot; PROTECT on stock and added frames; malformed and foreign files; stock S RAW) | NATIVE_PLAYBACK |
| C B-26 | **resolved in emulation**: partial recipes listed and applied | PARTIAL_RECIPES |
| D SMOOTH SKIN | procedural portrait fixtures measured; not skin-selective | SMOOTH_SKIN_PORTRAITS |
| E Stack | read-only watch: no mod access below the 1,568 B static bound in the measured run | STACK_MARGIN |
| F -Oz | four candidates measured; none adopted | COMPILER_OPTIMIZATION |
| G Framing | B-15 narrowed; no guide drawn; OVF not exercised | NATIVE_FRAMING |
| H NR | +0x48C verified; B-02 open | NOISE_REDUCTION |
| I CUSTOM SETTINGS BKT | fields verified; design deferred | CUSTOM_SETTINGS_BKT |
| J Film calibration | stage map; no change | FILM_CALIBRATION |
| Upstream | a private upstream change adapted (kernel words); a private upstream change, a private upstream change verified; others reviewed | UPSTREAM_RECONCILIATION |
| Regression and seal | see sections 3 and 4 | REGRESSION, SEAL |

## 2. Final configuration

All-ARM, image **320,700 B**, headroom **6,980 B** of 327,680 B (SHA-256 c5c5097c…). Playback hooks, RAF geometry
and Thumb stay opt-in. The Thumb image is 306,428 B (headroom 21,252 B).

## 3. Regression

Run alone with faulthandler and the M83 write guard (`reports/m83-prov/final/`, X100T_M83_REGRESSION.md):

- **3,687 passed, 0 failed, 0 skipped** in 948.15 s; pytest exit 0.
- 78 handled faults (M82: 79), in M82's tests and innermost frames. The known stock boot test had 10 of its usual
  10–11.
- 125,788 immutable inputs: 0 mutations, 0 unexpected.
- Loader and supervisor, run separately: 22 passed.
- The Thumb configuration's own run (earlier): 3,678 passed, 0 failed, 79 handled faults.

## 4. Seal

`records/m83-end` is written after these reports are published, by `reports/m83_tools/write_end_record.py`
(X100T_M83_SEAL.md). A report cannot contain the hash of the seal that holds it. The entry count, the manifest
SHA-256 and the verification of m69–m83 after writing are therefore recorded in the hand-over note, outside the seal.
The first writer run failed at its final rename (WinError 5, as in M78). It is kept as `records/m83-end-failed-1` and
superseded by the second run (X100T_M83_SEAL.md).

## 5. Answers

| # | Question | Class | Answer |
|---|---|---|---|
| 1 | Were all historical archives protected from writes? | VERIFIED | The write guard refused every write into sealed evidence during M83 tools, the Thumb suite and the final regression. Before and after: 71,895 protected files, 0 content or metadata changes, 0 added, 0 missing; m69–m82 verify with unchanged manifests. The M81 peek.json time (2026-12-16 19:38:30) is kept visible. |
| 2 | Were the two stale replay routes repaired? | VERIFIED | Yes. m57-u-page (the DATE STAMP page) and m64-u-back (UPDATE RECIPE > BACK) replay with repaired drives (`thumb_qual.py` ROUTES) and reach their screens. ARM and Thumb: m57-u-page identical; m64-u-back differs only in two halt-timing fields. |
| 3 | Did all twenty-one ARM/Thumb comparisons execute meaningfully? | VERIFIED | 42 runs, no failure; 7 pairs identical, 14 with only attributed differences (timing, layout peeks, Exif time, NAND counters); 0 unexplained. |
| 4 | Did the complete Thumb configuration pass its own regression? | VERIFIED | Whole suite with X100T_THUMB set: 3,678 passed, 0 failed; 79 handled faults, the same distribution as M82. |
| 5 | Is Thumb-2 now the default development configuration? | DEFERRED | No. Qualified in emulation, opt-in. ARM stays default: Thumb needs four kernel-word writes outside the mod region and ARM fits. |
| 6 | How many functions remain ARM? | VERIFIED | In the opt-in Thumb image, 163 functions are ARM (the 13 `X100T_ARM_ENTRY` functions among them) and 225 are Thumb, plus 15 linker veneers and 15 thunks. The default image is all ARM (357 functions). |
| 7 | Were new interworking defects found? | VERIFIED | No: 0 defects on the frozen source, 73 crossing edges checked. |
| 8 | What are the actual final linked-image size and headroom? | VERIFIED | ARM default 320,700 B, headroom 6,980 B. Thumb opt-in 306,428 B, headroom 21,252 B. Allocation 327,680 B. |
| 9 | Did -Oz provide additional measured savings? | HOST-ONLY | Yes, measured but not adopted: ARM 317,944 B (−2,756), Thumb 303,704 B (−2,724). Hot engines unchanged, no spill. |
| 10 | Are playback hooks enabled by default? | DEFERRED | No. Qualified in emulation; opt-in until the default configuration is requalified with them. |
| 11 | Which native RESIZE combinations were verified? | VERIFIED | All 36 on the M83 default image: six added ratios × L→M, L→S, L→640, M→S, M→640, S→640. M81's ten were rerun or repeated; the seven reruns match M81's files byte for byte except the Exif DateTime seconds. S→S is CANNOT EXECUTE, as in stock. |
| 12 | Which native CROP combinations were verified? | PARTIAL | CROP from all 18 added sizes was verified natively in M82. M83 did not rerun it on its own image; `mod/x100t_playback.c` is byte-identical to M82's sealed copy, and an M82 CROP output plays back identically with and without the hooks. |
| 13 | Were all mixed-card files individually verified? | VERIFIED | 29 frames on three cards (31 files: stock and added sizes, FINE+RAW pairs, ULTRAFINE, RESIZE and CROP output, an every-effect capture). Each frame's file hash and screen were recorded on G and A, and on two cards its PLAYBACK MENU actions. Stock frames are identical; added frames show native size icons; RAW CONVERSION is offered only with a RAF. |
| 14 | Was playback verified after cold boot? | VERIFIED | Yes, after a stock power-off (power switch; stock released the power hold) and a cold boot with the NAND and card kept. All 16 frames of two cards show the same screen as before, with and without the hooks; files unchanged. |
| 15 | Did PROTECT and deletion behave correctly? | VERIFIED | Yes, on disposable cards. A protected stock L 3:2 or added L 65:24 frame makes ERASE show PROTECTED FRAME and keeps its JPG and RAF. Once protection is removed, ERASE removes both. On a two-frame card the unprotected pair is erased and the protected pair remains. Final card trees match; no data faults. |
| 16 | Did malformed-file rejection remain intact? | VERIFIED | Yes. Truncated, empty, damaged-SOI and RAF-as-JPEG files show READ ERROR, as stock. Bad SOF and a JPEG from another model (X100S) render as stock, without a native icon. A JPEG without its RAF gets its icon with RAW CONVERSION greyed; a RAF without its JPEG is listed as stock lists it. Playback left the card unchanged. |
| 17 | Were the two missing stock small-image controls exercised? | VERIFIED | Stock S 16:9 (2496×1408) and S 1:1 (1664×1664) develop to L 3:2 4896×3264; Q equals REFLECT; RAF unchanged. |
| 18 | Does experimental RAF geometry remain opt-in? | VERIFIED | Yes (`X100T_RAF_GEOMETRY`), not installed by the default plan. |
| 19 | What was the exact cause of B-26? | VERIFIED | The library stage dropped every partial recipe, and M79's tone_effects match failed on FujiMod's comma list, so B_ROLL was partial and invisible. |
| 20 | Do valid partial recipes now appear natively? | VERIFIED | Yes: both rows listed (LISTED 2, PARTIAL 1); applied; duplicate survives a cold boot. |
| 21 | How are unspecified partial-recipe fields handled? | PARTIAL | Absent keys take the schema default; unsupported items are skipped and counted; invalid values still refuse the recipe. Natively exercised: a 112-byte recipe with an unsupported item ("rolloff strong") listed and applied, PARTIAL 1. Absent-key defaults and invalid-value refusal: host tests only (`test_m83_partial_recipes.py`). |
| 22 | Were historical recipes preserved? | VERIFIED | A (Vignette Provia) still lists and applies; DUPLICATE is byte-identical; historical tests pass, with one annotated correction. |
| 23 | Were natural portrait fixtures used for SMOOTH SKIN? | PARTIAL | No photographs: procedural portrait fixtures only. No licensed portrait set was available. |
| 24 | What photographic differences were measured? | PARTIAL | Cheek texture 0.92–0.95 WEAK and 0.84–0.90 STRONG of OFF; eyes, hair and clothing 0.97–1.00; mean shift ≤ 0.04; not skin-selective (background 0.81). |
| 25 | What is the actual verified task-stack margin? | PARTIAL | Not established: the owning task's stack limit is unknown. In the measured run no mod access fell below the 1,568 B static bound (0 records). |
| 26 | Was native LCD framing implemented? | BLOCKED | No (B-15 narrowed: stock grid bodies run, nothing drawn). |
| 27 | Was EVF framing implemented? | BLOCKED | No, same blocker. |
| 28 | Was OVF framing exercised? | UNEXERCISED | No. |
| 29 | Did B-02 advance? | PARTIAL | The field was verified (+0x48C, level + 2, native 0/2/4). The output blocker is unchanged. |
| 30 | Does extended noise reduction produce a verified photographic effect? | BLOCKED | No: no level was added, and the emulator does not model NR output (B-02). |
| 31 | Was CUSTOM SETTINGS BKT implemented or advanced? | PARTIAL | Advanced statically (root 0xa9f944, counter +0x16BC). Design deferred; nothing added. |
| 32 | Did distinct bracket frames use their correct complete profiles? | UNEXERCISED | No bracket implemented. |
| 33 | Were any film calibration changes accepted? | DEFERRED | None. Stage map only; 20 films unchanged; a private upstream change's Cr/Cb not applied. |
| 34 | Which remaining VIGNETTE workflows were completed? | PARTIAL | Natively, with a partial VIGNETTE recipe: listing, apply, DUPLICATE and its cold boot, COMPARE, favorite C2 and UPDATE; the historical recipe still lists and applies. RENAME is host-tested only; C1 and C3–C7, and a cold boot with a partial favorite assigned, were not run. |
| 35 | Which blockers were resolved, narrowed, deferred or added? | VERIFIED | B-26 resolved (emulator). B-15 narrowed. B-02 evidence extended. B-17 deferred. B-24 unchanged after one read. None added. |
| 36 | What are the exact final main and experimental regression totals? | VERIFIED | Main: 3,687 passed, 0 failed, 0 skipped (948.15 s; run alone with faulthandler and the write guard). 78 handled faults: M82's distribution, with the known 10/11 boot test at 10. 0 input mutations of 125,788. Experimental loader and supervisor: 22 passed. The Thumb configuration's suite: 3,678 passed, 0 failed. |
| 37 | Did every historical independent seal verify? | VERIFIED | Yes. m69–m82 verified at the start of M83 and again after the final regression: every entry, the same manifests. m83-end is verified after it is written; that result is in the hand-over note. |
| 38 | What is the exact M83 manifest SHA-256? | VERIFIED | Recorded in the hand-over note outside the seal: a report cannot contain the hash of the seal that holds it. |
| 39 | What are the recommended M84 priorities? | DEFERRED | Ranked, not begun: Playback default requalification; B-15 framing; Thumb adoption decision; CUSTOM SETTINGS BKT; stack limit; B-02; film calibration; carried items. |

## 6. M84 priorities (ranked, not begun)

1. **Playback default activation.** Requalify the default configuration with `X100T_PLAYBACK=1`: the full regression,
   a pair replay (hooks off against hooks on) and M82's 18 CROP sizes on that image. Then decide whether the seven
   stock hook sites become default.
2. **B-15 framing.** Find why the stock grid bodies draw nothing on the X100T live view (plane, layer or enable word).
   Then draw added-ratio boundaries on the LCD and EVF without a full-resolution buffer.
3. **Thumb-2 adoption decision.** Decide whether the four kernel-word writes are acceptable for a default; otherwise
   keep the build opt-in. Optionally qualify the -Oz Thumb candidate.
4. **CUSTOM SETTINGS BKT.** A minimal design on the verified drive root 0xa9f944 and counter +0x16BC, with complete
   per-frame profiles.
5. **Stack limit.** Identify the owning task's stack allocation (read only) to turn the measured bound into a margin.
6. **B-02.** Find a stock source of NR coefficients beyond ±2 before any extension.
7. **Film calibration.** Per-stage measurements on X100T output before any X-E2S-derived Cr/Cb change.
8. **Carried:** RENAME with a partial recipe natively, and a cold boot with a partial favorite assigned; licensed
   portrait photographs; B-24 smartphone P2P model; B-16, B-17; native storage (a private upstream change); film roll mode (a plan only).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

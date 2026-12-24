# X100T M83 — Native playback (Track B)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-17; the M81 RESIZE set rerun, PROTECT on stock frames, the mixed cards across a power cycle and the foreign and
missing-pair files on 2026-12-18 (`reports/m83_tools/playback_gaps.py`).

**Classification: QUALIFIED IN EMULATION; stays opt-in** (`X100T_PLAYBACK=1`). The reason is in
X100T_M83_DEFAULT_CONFIGURATION.md. `X100T_RAF_GEOMETRY` stays opt-in and was not used.

| Setting | Value |
|---|---|
| Image | 320,700 B (playback 0 and 1 link the same image) |
| Install plan | `reports/m83-prov/plan-m83-pb` (code SHA-256 c5c5097c…, plan blob feb191d3…) |
| Runners | approved runner, `--native`, native keys; experimental runner stage G (hooks) against stage A (stock, nothing installed) |

## 1. Hook inventory

Playback adds exactly seven install writes to the default plan. The default and playback plans
(`plan-m83/plan.json`, `plan-m83-pb/plan.json`) have identical rows (136) and the same 12 film/tone hooks; only
the install events differ.

| Site | Stock callee | Mod entry |
|---|---|---|
| 0x1D016CC | 0x1CF8E0C | `x100t_playback_allowed` |
| 0x1D38B1C | 0x1CF8E0C | `x100t_playback_allowed` |
| 0x1D25888 | 0x1D257FC | `x100t_playback_class` |
| 0x1D25A38 | 0x1CFB42C | `x100t_playback_resize` |
| 0x1D02580 | 0x9C28A0 | `x100t_playback_size_code` |
| 0x1CB6B08 | 0x1CB66FC | `x100t_playback_encode_index` |
| 0x1CB6C60 | 0x1CB66FC | `x100t_playback_encode_index` |

Each site's stock word is checked before it is written (`still_effects.install`). The RAF geometry site (one) is not
installed.

## 2. RESIZE (approved runner; `reports/m83_tools/playback_runs.py`; measured with M81's `resize_measure.py`)

**List position.** The RESIZE list always shows M, S and 640 and opens on **S**, whatever the source size (screens
m83-rs-l43-s drive-09, m83-rs-s32-640 drive-09). From an S source, S itself answers "CANNOT EXECUTE" (m83-rs-s32-640
drive-14). The first batch (`m83-rs-*`) assumed the list opened on M, so from L its "-s" runs chose 640 and its "-640"
runs chose M. Every run is classified by its measured output frame, not its name. The corrected batch (`m83-rs2-*`)
ran every transition the first did not reach (`m59-experimental/m83/notes-resize.md`).

**Coverage.** Six added ratios × six transitions = 36. M81 ran L→M for all six and 65:24 L→S, L→640, M→S and M→640;
M83 ran the other 26 plus extra L→M checks:

| Source | → M | → S | → 640 |
|---|---|---|---|
| L 4:3 (4352×3264) | 3072×2304 | 2224×1664 | 688×512 |
| L 5:4 (4080×3264) | 2880×2304 | 2080×1664 | 640×512 |
| L 17:6 (4896×1728) | 3456×1216 | 2496×880 | 768×272 |
| L 2.35:1 (4896×2080) | (M81) | 2496×1064 | 768×328 |
| L 7:6 (3808×3264) | (M81) | 1936×1664 | 592×512 |
| M 4:3 / 5:4 / 17:6 / 2.35:1 / 7:6 | — | 2224×1664 / 2080×1664 / 2496×880 / 2496×1064 / 1936×1664 | 688×512 / 640×512 / 768×272 / 768×328 / 592×512 |
| S 65:24 / 4:3 / 5:4 / 17:6 / 2.35:1 / 7:6 | — | — | 768×280 / 688×512 / 640×512 / 768×272 / 768×328 / 592×512 |

- Every output decodes whole, its Exif pixel size equals its frame, and its aspect matches the source within 2%.
- One exception: 65:24 → 640 is 768×280 (2.743 against 2.708). That is the size table's 65:24 640-class entry; M81
  measured the same.
- **PSNR against the host-scaled source:**

  | Target | Added ratios | Stock 3:2 control |
  |---|---|---|
  | M and S | 20.0–25.4 dB | 22.7–23.6 dB |
  | 640 | 16.1–21.6 dB | 18.6–20.8 dB |

  The 640 class is lower for every source because the chart's fine bars alias at that size.

**Stock 3:2 control** (no difference in behavior):

- L→S 2496×1664, L→640 768×512, L→M 3456×2304;
- M→S 2496×1664, M→640 768×512;
- S→640 768×512, rerun as m83-rs2-s32-640 after m83-rs-s32-640 reached "CANNOT EXECUTE".

All results: `reports/m83-prov/resize/measure.json`. Its 36 runs are:
- the 26 added-ratio transitions above;
- 3 repeated L→M checks;
- 7 stock 3:2 runs, one of them the CANNOT EXECUTE run.

**M81's verified set, rerun on the proposed default configuration** (`m83-rs3-*`, `playback_gaps.py rerun81`). The first
pass skipped M81's ten combinations; three of them (L→M at 4:3, 5:4 and 17:6) had been repeated anyway. The other seven
were rerun on the 320,700 B image with plan-m83-pb:

| Combination | Output | M81's output | Bytes against M81's file |
|---|---|---|---|
| L 65:24 → M | 3456×1280 | 3456×1280 | the Exif DateTime seconds only (2 bytes) |
| L 65:24 → S | 2496×920 | 2496×920 | identical |
| L 65:24 → 640 | 768×280 | 768×280 | the Exif DateTime seconds only (1 byte) |
| L 2.35:1 → M | 3456×1472 | 3456×1472 | the Exif DateTime seconds only (1 byte) |
| L 7:6 → M | 2688×2304 | 2688×2304 | the Exif DateTime seconds only (1 byte) |
| M 65:24 → S | 2496×920 | 2496×920 | identical |
| M 65:24 → 640 | 768×280 | 768×280 | the Exif DateTime seconds only (1 byte) |

- Every output decodes whole and its Exif size equals its frame.
- The coarse geometry shift is (0, 0) and the PSNR equals M81's.
- With the first pass, all ten of M81's combinations and all 36 added-ratio transitions now have native output on the
  M83 image. M81's ten come from this rerun and the three repeated checks.
- `reports/m83-prov/resize/m81-set.json`.

## 3. Mixed card, cold boot, per file

Jobs `m83-pb-mixed2-{G,A}` (experimental runner) cold-boot from a 13-file card and show every frame, one screen per
frame:

- stock L 3:2, L 16:9, M 16:9, M 1:1, S 3:2;
- the six added ratios at L;
- 65:24 at M and S.

`reports/m83-prov/playback/mixed2.json` records each frame's source and both screens' SHA-256.

- **Stock frames 0001–0005:** G and A screens are pixel-identical.
- **Added frames 0006–0013:** G shows the native size icon (L, M or S) and quality F; stock shows only the pixel count
  (for example "2496x920" for S 65:24). Nothing else differs.
- Both jobs: 41 steps, no failure, no screenshot error, no watchdog.

The first pair (`m83-pb-mixed-{G,A}`) pressed DISP/BACK first. On this runner that leaves no active scanout ("no
active scanout output presents configured graphics"), so it stepped through all 13 frames without a screen; it is
kept as recorded.

**Two more cards, each frame with its PLAYBACK MENU, then a stock power-off and a cold boot**
(`m83-pb-mixed4-{G,A}`, `m83-pb-mixed5-{G,A}`; `reports/m83_tools/playback_gaps.py`).

| Card | DSCF | File | G (hooks) against A (stock) |
|---|---|---|---|
| mixed4 | 0001 | stock L 3:2 JPEG | identical |
| | 0002 | stock S 1:1 FINE+RAW pair | identical; RAW and S icons |
| | 0003 | stock M 16:9 JPEG | identical |
| | 0004 | RESIZE output, S 4:3 from L 4:3 (`m83-rs2-l43-s`) | G: S, N; A: "2224x1664" |
| | 0005 | CROP output, 2496×1664 (M82 `m82-pb-crop-G-l43`) | identical; S, N |
| | 0006 | ULTRAFINE L 3:2 (M58) | identical |
| | 0007 | every effect, L 3:2 (M82) | identical |
| | 0008 | added L 65:24 JPEG | G: L, F; A: "4896x1808" |
| | 0009 | added L 7:6 JPEG | G: L, F; A: "3808x3264" |
| | 0010 | added S 65:24 JPEG | G: S, F; A: "2496x920" |
| mixed5 | 0001 | stock L 16:9 JPEG | identical |
| | 0002 | added L 4:3 FINE+RAW pair | G: RAW, L, F; A: "4352x3264" |
| | 0003 | stock M 1:1 JPEG | identical |
| | 0004 | added M 65:24 JPEG | G: M, F; A: "3456x1280" |
| | 0005 | added L 17:6 JPEG | G: L, F; A: "4896x1728" |
| | 0006 | added L 2.35:1 JPEG | G: L, F; A: "4896x2080" |

- **Files and identity.**
  - The card's files are the recorded sources, written by the emulator's FAT merge before boot.
  - Each SAVE step lists every file with its SHA-256. The lists are the same at all 30 (mixed4) and 18 (mixed5) SAVE
    steps, in both stages.
- **Native actions.** The first PLAYBACK MENU page was read from each frame's menu screen (row text brightness: 148
  selectable, 90 greyed, cursor on white):
  - ERASE, CROP, RESIZE, PROTECT, IMAGE ROTATE and RED EYE REMOVAL are selectable for every frame.
  - RAW CONVERSION is greyed for every JPEG without a RAF.
  - It is offered for stock's S 1:1 pair on both stages.
  - For the added L 4:3 pair it is offered with the hooks and greyed by stock. M80 recorded the same difference and
    executed RAW CONVERSION of an added L 65:24 pair (`m80-g-conv6524-b9`).
  - Every other menu screen is byte-identical between G and A.
- **Legitimate shutdown and cold boot.**
  - The power switch was set to OFF (M74's POWER_CYCLE, 24 OFF steps). Stock's shutdown released the power hold
    (FFF88084 bit 0) during the first of them, in all four jobs (`power_offs` in each report).
  - PO then powered the camera on with its NAND and card kept: a cold boot, at which stage G installs the plan again.
  - After the cold boot, playback reopened on the frame viewed last. Every frame's screen is byte-identical to its
    screen before the power-off, on both stages.
  - The card's whole-medium hash changed once, across the power cycle. G and A have the same hash before it and the
    same hash after it. The file contents did not change.
  - No playback or menu step changed the card.
- **Runs.** No failure, no error and no watchdog: mixed4 139 steps (235 s G, 243 s A), mixed5 95 steps (142 s, 138 s).
- **Records.** `reports/m83-prov/playback/mixed4.json` and `mixed5.json`.
- **The first attempt.** `m83-pb-mixed3-{G,A}` put all twelve frames and five RAFs on one card. The emulator merges at
  most 64 MiB of host files into a card, so it refused that card before boot ("Merged card files exceed bounds"). It
  is kept in `m59-experimental/m83/attempts/mixed3-card-bounds`.

## 4. PROTECT and ERASE (disposable cards)

**Experimental runner (`m83-pb-protect-{G,A}`, L 65:24 frame).**

- PROTECT > FRAME > OK changes the card at step 21.
- ERASE then shows "PROTECTED FRAME" with OK unavailable (screens s34, s37).
- DSCF0001.JPG is still on the card at the end.
- G and A behave alike.

**Approved runner.**

- `m83-pb-protect-l6524`: the protected frame keeps its JPG and RAF after ERASE.
- `m83-pb-erase-l6524` (unprotected control): ERASE removes both.

**A stock photograph, removing protection, and two frames** (approved runner, `X100T_PLAYBACK=1`, FINE+RAW;
`playback_gaps.py protect2`; `reports/m83-prov/playback/protect2.json`):

| Run | Frames | Keys | Screens | Card at the end |
|---|---|---|---|---|
| `m83-pb-protect-l32` | one stock L 3:2 | PROTECT > FRAME > OK; ERASE > FRAME > OK | "UNPROTECT OK?" once protected; ERASE: "PROTECTED FRAME", OK greyed | DSCF0001.JPG, .RAF |
| `m83-pb-unprotect-l32` | one stock L 3:2 | PROTECT, OK again on the same frame; ERASE | "PROTECT OK?" after the second OK (protection removed); ERASE completes; "NO IMAGE" | empty |
| `m83-pb-unprotect-l6524` | one added L 65:24 | the same | the same | empty |
| `m83-pb-pair2-l6524` | two L 65:24 | PROTECT on DSCF0002; LEFT; ERASE twice | after OK the PROTECT screen moves on to DSCF0001; LEFT returns to DSCF0002; both ERASE attempts: "PROTECTED FRAME" | all four files |
| `m83-pb-pair3-l6524` | two L 65:24 | PROTECT on DSCF0002; ERASE; ERASE | ERASE on DSCF0001 completes; the screen moves to DSCF0002: "PROTECTED FRAME", OK greyed, twice | DSCF0002.JPG, .RAF |

- In every run the files kept are exactly the files in the final card tree, and the card reports no data fault.
  ERASE removes a frame's JPG and RAF together.
- Stock's PROTECT FRAME screen moves to the next frame after OK when the card holds more than one. `pair2`'s keys
  assumed it stayed, so `pair3` repeats the frames without the LEFT press. Both are kept as run.
- The two-frame runs use M60's supported `--card-budget 327680`. Without it, the second RAW write exceeds the default
  host budget: the first attempt, `m83-pb-pair-l6524`, is kept in `m59-experimental/m83/attempts/pair-card-budget`.
- Every card was disposable: produced by its own run, not a fixture or historical card.

## 5. Malformed files (`m83-pb-malformed-{G,A}`)

Five files: an L 65:24 JPEG truncated at half, one whose Exif says 4000×1500, one whose SOF0 says 4000×1500, an empty
file, and the intact original.

| File | G (hooks) | A (stock) |
|---|---|---|
| truncated | READ ERROR | identical |
| empty | READ ERROR | identical |
| SOF 4000×1500 (Exif 4896×1808) | stock's striped decode, "4000x1500" | identical |
| Exif 4000×1500 (SOF 4896×1808) | L icon, F | "4896x1808" |
| intact | L icon, F | "4896x1808" |

The hooks classify by the decoded frame size, never by the Exif field. A size that is not in the table falls through
to stock. No fault, hang or watchdog occurred.

**Image identity and missing RAW pairs (`m83-pb-malformed2-{G,A}`, `reports/m83_tools/playback_gaps.py`).** Five more
card files; the PLAYBACK MENU was opened on each frame that decodes:

| File | G (hooks) | A (stock) |
|---|---|---|
| DSCF0001.JPG, start marker FFD8 damaged | READ ERROR | identical |
| DSCF0002.JPG, the first MiB of a RAF | READ ERROR | identical |
| DSCF0003.JPG, L 65:24 JPEG whose Exif model is X100S | another camera's image (gift icon), "4896x1808"; menu: RAW CONVERSION unavailable | identical |
| DSCF0004.JPG, an added L 4:3 FINE+RAW JPEG without its RAF | L icon, F; menu: RAW CONVERSION unavailable | "4352x3264"; same menu |
| DSCF0005.RAF, that RAF without its JPEG | shown with the RAW icon; menu opens on RAW CONVERSION | identical |

- Seven of the eight screens are byte-identical between G and A; the eighth is DSCF0004's size icon.
- A file from another camera model is not given a native size icon: the hooks do not change stock's handling of a
  foreign image.
- The card's SHA-256 is the same at all eight SAVE steps in both jobs: playback wrote nothing.
- Both jobs: 32 steps, no error, about 72 s.
- `reports/m83-prov/playback/malformed2.json`.

## 6. Stock S 16:9 and S 1:1 RAW development (unmodified 1.11; `reports/m83_tools/stock_s_measure.py`)

| Shot | Original JPEG | RAF preview | RAFData code | Q path | REFLECT path | RAF unchanged |
|---|---|---|---|---|---|---|
| S 16:9 | 2496×1408 | 1920×1280 | 2 | 4896×3264 | 4896×3264 (pixels = Q) | yes |
| S 1:1 | 1664×1664 | 1920×1280 | 3 | 4896×3264 | 4896×3264 (pixels = Q) | yes |

- Stock develops S 16:9 and S 1:1 to L 3:2, as M82 found for the other seven sizes.
- The sensor field reads 4936/3296/4944 and the camera ID X100T.
- M82's UNEXERCISED entry for these two sizes is now VERIFIED.

## 7. Tests

`tests/test_m83_evidence.py` reads the records back:
- `test_resize_outputs_keep_aspect_and_exif` and `test_m81_resize_set_reruns_match_m81` (RESIZE);
- `test_mixed_card_stock_frames_match_stock` and
  `test_mixed_cards_match_stock_except_added_frames_and_survive_a_power_cycle` (mixed cards);
- `test_protect_blocks_erase_and_unprotect_allows_it` (PROTECT and ERASE);
- `test_malformed_identity_and_missing_pairs` (foreign and missing-pair files);
- `test_stock_s_sizes_develop_to_l_3_2` (stock S RAW).

## 8. Not exercised

- Playback on a physical camera.
- RAF geometry (opt-in, unused).
- The 18-size CROP matrix: verified in M82 and not rerun on the M83 image. `mod/x100t_playback.c` is byte-identical
  to M82's sealed copy (SHA-256 a53224f4…, `records/m82-end/sources.sha256`); the image linked around it changed. M83
  displayed one M82 CROP output (mixed4 DSCF0005).
- Slideshow and photobook.
- PROTECT > SET ALL and RESET ALL; ERASE > SELECTED FRAMES and ALL FRAMES.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

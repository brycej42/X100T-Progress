# X100T 1.11 verified findings

*FujiMod by Jake. X100T research and development by Bryce Joles.*

Date 2026-11-03. Firmware SHA-256 `8c84b29e…f3dd3d` (X100T 1.11), `7dd5b358…8fd6` (X70 1.10).
**NO SAFE REGION VERIFIED.** Evidence lives in `reports/`.

- **Verified:** stock bytes or recorded strict execution show it directly.
- **Inferred:** consistent evidence, not directly proved.
- **Unknown:** not established.

## Film path

| Link | Status | Evidence |
|---|---|---|
| Native keys open the menu and picker | Verified | `reports/menu-run-2/`; cursor 0→5, picker drawn |
| Velvia stored as fsim 3 at `0xCA278C` | Verified | Executed: `fsim` reads 3 after native selection |
| `0x9031FC` is the film setter | Verified | References `$INPUT eModeFsim` and the `MODE_FSIM_*` resolver |
| Stock rebuilds the shadow at `0x01532734` | Verified | Hash changes on every selection; loaded directly by `0x10CB044` |
| Shadow words equal the offline model | Verified | 30/30 words for PROVIA, Velvia, ASTIA, Classic Chrome, PRO Neg. Hi/Std, Sepia |
| Monochrome matrices equal the model | Verified | First-row values for 4 monochrome films; other words not compared |
| Stock writes the `FFF19000` bank | Verified | 85–425 writes per selection |
| Every observed bank write is at PC `0x97E034` | Verified | Inside `0x97DFF4`, across the sweep |
| Bank writes carry the shadow's values | Verified | 85 of 85 uploaded words equal the shadow, in UI 3 / system 1 |
| Film words reach the ISP bank | Verified | Model equals the bus-observed bank 30/30 for Velvia |
| Film index table, fsim 3 → index 4 | Verified (static) | `0x10A3CC0` table equals X70 `FUN_010a6474` |
| `0x10A3CC0` runs during selection | Inferred | Not traced in execution |
| Which routines run between setter and shadow | Inferred | Shape-matched candidates only, listed below |

## Corrections to earlier conclusions

| Earlier claim | Result |
|---|---|
| Repo: `0x9031FC` is `ui_input_set_iso` | **Wrong.** It is the film setter; ISO is `0x901368` |
| 11-01 review: `+0x165`/`+0x98` chain carries film | **Not supported.** `0x10A49E4` pairs with X70 `scan_set_translated_kind` (`dev+0xE8`) |
| My earlier report: permutation `0x10A491C` decides Velvia | **Wrong.** It is the kind translation, not the film index |
| `0x0162D7ED` is the live film byte | **Not supported here.** Read 0 for all 11 films in REC; other states Unknown |
| X70 buffer `0x01520494` | **Wrong.** X70 `0x10CD8B4` loads `0x01524494` |
| My guess: X100T buffer is `+0x4000` | **Wrong.** `0x01532734` is correct |
| My inference: chroma scale 141 is global | **Wrong.** X100T executes 128; 141 belongs to the X70 recording's settings |
| v0.7: no X100T boot | **Superseded.** Strict execution reaches REC mode and native menus |
| `body.json` nulls mean incomplete hardware | **Misleading.** The graph has 29 kinds; the real gap is 15 missing kinds |

## Prior leads reproduced

| Lead | Result |
|---|---|
| Copy function X70 `0x97A748` / X100T `0x97DFF4`, 29 instructions | Verified identical |
| 30 direct callers | Verified on X100T corpus |
| Descriptor tables `0xB5BFCC` / `0xB5EFCC` | Verified identical, 112 records, 192 words, 56 unique bank destinations |
| Dispatchers `0x10CD8B4` / `0x10CB044` | Verified, same shape |
| Property `0x193`, value 3, `MODE_FSIM_F2`, `0xCA278C` | Verified |
| 17-helper and 53-instruction bridge | Not rerun; bundle's 18 v0.7 unit tests pass |
| X70 wrapper `0x3C680C`, callbacks `0x404BF5A0/A4` | Unknown: the modified reference archive is not on this machine |
| Display icon value 5 | Unknown: not examined |

## Stock film data

- **Verified:** 18 X70 key tables. 14 located independently from code, all at `-0x11590`.
- **Inferred:** the other 4 share that offset. They have no direct load, but they produce the verified recipes.
- **Verified:** Jake's extractor reproduces Jake's X70 `recipes-srgb.json`, 14 of 14 films.
- **Verified:** with X100T firmware and cfgdata, every film equals X70's recipe. Classic Chrome's
  selectors differ, but both resolve to curve 38.
- **Verified:** cfgdata comes from the firmware's own defaults on erased storage.
- **Unknown:** whether a real X100T's factory cfgdata differs. **Stock defaults are not camera calibration.**
- **Unknown:** the gain table (`0x304–0x32C`) formula. It varies by film, and stock uploads it to the bank,
  so execution supplies it, but the offline model does not compute it. X70's recorded values differ.

## Corpus verification

| Check | X100T (6 units) | X70 (main) |
|---|---|---|
| Receipt | All `complete`, firmware hash matches | `complete`, firmware hash matches |
| Functions | 43,976 | 47,439 |
| Decompiled ok | 43,976 | 47,431 (8 failed) |
| Direct call targets that are functions | Main 97.7%; overlays 54.4–95.7%; kernels 100% | 99.99% |
| Entry bytes equal firmware | 2,326 of 2,327 (one split function) | 498 of 498 |
| Mapped hashes | `mapped_ok` true | All 11 sections match; `mapped_ok` false only for unpacked kernel units |

Overlay units resolve fewer targets because their calls go to other units (Inferred; not checked per call). `overlay4a` at 54.4% is the weakest.

**Sufficient for cross-camera matching (Verified by measurement):** Jake's donor report names 27,689 of 43,976 X100T functions from X70: 21,667 identical, 4,378 call-site, 1,579 same-code, 65 weak. Names are candidates at the lower grades.

## Function coverage

| Measure | Count |
|---|---:|
| X100T main-unit functions (Ghidra 12.1.4) | 31,472 |
| Decompiled, status ok | 31,472 |
| Cross-references | 606,317 |
| Unique masked-shape pairs with X70 | 13,385 |
| Of those with readable X70 names | 13,353 |
| Matching-build X100T decomp | 0 |

Shape pairs are **candidates, not identities.** The mapper itself pairs `ui_input_set_fsim` with `0x9033BC`, which is DRange.

### Film chain candidates (Inferred; shape only)

| X70 name | X100T |
|---|---|
| `scan_import_configuration` | `0x10A4D18` |
| `scan_submit_request` | `0x109350C` |
| `scan_serialize_configuration` | `0x1092C04` |
| `image_pipeline_publish_record` | `0x1093538` |
| `image_pipeline_publish_configurations` | `0x10CAC44` |
| `image_register_restore_hardware_stages` | `0x10CB044` (Verified shape and load) |
| `image_registers_read` | `0x97DFF4` (Verified by execution) |

## Emulator

- **Verified:** strict execution with no patches reaches START MENU, matching Jake's recorded 5/3 state.
- **Verified: real REC reached.** Accepting every first-start page with MENU/OK, then a cold restart retaining
  the guest-written NAND and MCU packet, reaches **UI 3 / system 1** by 40M instructions, held through 400M with no refusal.
  The packet equals Jake's recorded `00000000d00701ff008000070000aaf8`.
- **Verified:** system mode is fixed at boot, not a progress state. Stock writes 3 at PC `0x909244` on a first-run boot.
  Its derivation inside `0x9090F0` is Unknown. It is not a plain copy of `0x400A0144`, which read 0 at that moment.
- **Verified:** BACK cancels a first-start page. That gives UI 3 / system 3 and packet `…05…aafa`, and a restart returns to setup.
  My earlier "REC" runs, including the 11-film sweep, were in that partly accepted state.
- **Verified:** a restart without the packet returns to system 3 even with the retained NAND.
- **Verified:** all 11 films selected in UI 3 / system 1 with a stock-formatted card. Every upload equals the shadow
  (85/85; Sepia 92/92), single writer `0x97E034`. The model matches 30/30 on the 7 non-monochrome films.
- **Verified:** stock FORMAT writes a blank emulated SDHC card (revision 0→9, no faults). The warning clears and stock
  reports 440 shots and 14m29s.
- **Verified:** half-press runs stock AE/AF: green frame, focus dot, 4" / f2.0 locked.
- **Verified: stock capture works.** With X-E2 sensor data and shared still devices added in memory, the release runs to
  completion and saves `/DCIM/100_FUJI/DSCF0001.JPG` (4896×3264; EXIF X100T, Ver1.11, 4 s, f/2.0, ISO 200). See `X100T_CAPTURE_TRACE.md`.
- **Verified:** the earlier stall was a missing sensor-frame source: M48/M51/M52 never cleared. Lens feedback was not the cause.
- **Verified:** REC machine transitions after S2 are the same multiset as X70's.
- **Verified:** four stock films give four different JPEGs from one scene, with no host rendering.
- **Verified:** live video ignores film because X100T lacks `radiometry`, so `set_scene_rgb` bypasses the film-aware renderer.
- **Inferred:** the still output depends on borrowed X-E2 data, so it says nothing about real X100T color.
- **Verified:** live view runs and the scene reaches the panel, with stock overlays on top.
- **Verified:** the emulated live path does **not** apply the film; the still path does, except the Sepia tint. The main plane is byte-identical across films, because
  the scene is injected after the ISP stage. `film_live.py` renders through `film_stage` from bus-observed bank words instead.
- **Verified:** idling on START MENU auto-powers off, and the firmware then uses bus 1 endpoint address 10.
  The model admits only mode 1 on bus 1, so it refuses at `FFF85050`, PC `0x94AB00`, 477.6M instructions.
- **Verified:** admitting mode 9 moves the refusal to `Unknown bus1 transmit 0x14`, at UI mode 14 (`UI_MODE_POWOFF`).
  The chip at address 10 is Unknown and stays refused. It blocks stock shutdown only; real REC does not need it.
- **Inferred:** Windows `faulthandler` access-violation logs during board construction are handled
  exceptions in native code. Every run continues and exits normally.

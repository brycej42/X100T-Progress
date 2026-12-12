# X100T M75 — hand-off: native SHAPE & ASPECT

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Resumed from the interrupted M75 implementation (pre-resumption checkpoint: `reports/m75-prov/checkpoint-resume/`, 18 hashed files). Experimental build 4, emulator only. Record: `records/m75-end` (snapshot seal). M76 was not begun.

## 1. Result

IMAGE SIZE offers **65:24, 4:3 and 5:4 at L, M and S** through the native picker: nine added choices beside stock's nine.

- **Geometry:** every added choice is an exactly centered crop of the stock 3:2 encode. The panoramic sizes are 4896×1808, 3456×1280 and 2496×920 (`X100T_M75_ASPECT_RATIOS.md`, `X100T_M75_GEOMETRY_VALIDATION.md`).
- **Metadata:** every encoded image's Exif equals its own size. The RAF preview defect is fixed, and its reproducer is kept (`X100T_M75_PREVIEW_METADATA_CORRECTION.md`).
- **Footer:** the IMAGE SIZE footer shows each added choice's own dimensions.
- **Persistence:** the ratio persists across a power cycle.
- **RAW:** never cropped; the CFA is byte-identical (`X100T_M75_RAW_JPEG_GEOMETRY.md`).
- **Effects and quality:** all effects, half-step tone, NORMAL, FINE, ULTRAFINE and ULTRAFINE+RAW work in the crop (`X100T_M75_PHOTOGRAPHIC_COMPATIBILITY.md`).
- **Multi-frame:** CONTINUOUS and FILM SIMULATION BKT crop every frame.

**Final build:** plan-size5.

| Fact | Value |
|---|---|
| Image | 311,652 bytes, `76efc127…3ca191` |
| Headroom | 16,028 bytes |
| Hooks | 12 hook records (unchanged) |
| Installer | 122 install writes |
| Spill | disabled |
| Added memory | no image buffer and no guest region (`X100T_M75_MEMORY_ACCOUNTING.md`) |

## 2. The defect and its fix

**Defect:** the interrupted build rewrote every Exif block from a global ratio, so the RAF embedded 1920×1280 preview claimed 1920×712 (`m75-c-raw-1`).

**First fix, failed and kept (plan-size3):** it recorded per-image decisions at crop time. Stock builds an image's Exif before its encoder inputs, so each Exif read the previous image's decision: 17 inconsistent images over 12 runs.

**Final fix (plan-size5):** the crop and the Exif rewrite share one predicate on the image's own stock size, so no state can go stale.
- Only the stock primary frames are cropped and relabeled: 4896×3264, 3456×2304 and 2496×1664.
- Over 15 runs and 105 encoded images, every claim equals its image.
- 0 mismatches are reported.

## 3. Native behavior (real input)

- **Menu:** the menu lists the added choices after each size's stock rows (screenshots in `m75-p-list`).
- **Footer:** shows the crop's dimensions and megapixels. The hook is at stock's join 0x19e7928, and `*(0xc9671c)` = `ui_input_settings`, as read in the run.
- **Frames remaining:** stays the size's 3:2 figure. Stock's per-format table has no added entries, and no estimate was invented (B-16).
- **Switching:** a stock choice clears the ratio (m75-p-switch). RAW only greys out IMAGE SIZE as stock does, and the ratio stays stored (m75-q2-raw-*).
- **Q (§14):** Q cycles the nine stock choices; the added ones are reachable from the menu only.
  - Opening and leaving Q keeps 65:24; one detent selects a stock choice and clears the ratio.
  - While a ratio is active, Q shows `L 3:2`. This is a disclosed limitation.

## 4. Bounded tracks

**D — framing guidelines.** Not implemented: the X100T overlay drawing routine was not located (B-15). Nothing was drawn host-side, and no OVF claim is made.

**E — surround view and desqueeze.** Not implemented (B-15 and resampling).

**F — card films in FILM SIMULATION BKT.** Unchanged from M74.

**G — memory.** +3,368 bytes; no optimization was needed.

**EXR II.** The index grows from 29 to 33 assets; the encoder-crop row is now SEMANTICALLY EQUIVALENT (`X100T_M75_EXR2_GEOMETRY_RECONCILIATION.md`).

## 5. Pinned tests corrected (dated in the tests)

| Test | Original | New | Reason |
|---|---|---|---|
| `test_custom_settings.py::test_record_is_one_sector_with_room_for_recipes` | policies, `reserved[56]` | policies, `aspect`, `reserved[52]`; the sum is still 512 | M75's 4-byte aspect word |
| `test_m66_setting_control.py::test_earlier_record_reserved_word_is_the_policies` | `reserved[56]` | `aspect` then `reserved[52]`, order checked | same |
| `tests/host/settings_host.c` | — | stub `x100t_shape_restore` | the settings host harness links without `x100t_shape.c`, like its other stubs |

The discovery run (`reports/m75-prov/discovery1/`, 2 failed and 48 errors, all from these) is kept. No hook-count or unrelated assertion changed.

## 6. Failed attempts kept

| Run | What went wrong |
|---|---|
| `m75-c-raw-1` | the defect |
| plan-size3 `m75-m-*` | lagging decisions |
| `m75-e-negative-3x2` | saved before the capture finished |
| `m75-e-halation-*` | exposure under the threshold |
| `m75-e-tone-*` | the card file does not select half steps |
| `m75-q-raw-6524` | RAW first; the steps then set ISO 400 |

## 7. Final regression (`reports/m75-prov/final/`)

Run alone with M74's invocation (`python -m pytest tests -q -p no:cacheprovider`, faulthandler on). No file was edited while it ran.

**Result:** 3,482 passed, 0 failed, 0 skipped in 822.18 s. All 3,466 M74 tests are kept and 16 are new (`tests/test_m75_shape_and_aspect.py`).

**Freeze:** 75,507 inputs before and after, 0 input mutations.

**Integrity:** firmware, emulator, both trees and Jake's checkout are OK.
- Jake's status is identical to `records/m74-end`.
- Taylor's and the halation engines: 27 of 27 unchanged.

**Handled faults:** 78 (M74: 79), in 1 distinct thread.
- Per test they equal M74's, except `test_card_and_sweep.py::test_fresh_boot_restores_the_stock_card`, which has 10 reports instead of 11.
- That is the test that has alternated between 10 and 11 since M72. The cause was not investigated, and the test passes.

**Correction activation lines:** 0. **Unexpected or fatal faults:** 0.

## 8. Inventory and ledger

**Inventory:** 65 entries.
- 16 EMULATOR VERIFIED, 8 EMULATOR PARTIAL (+1), 3 HOST ONLY, 15 BLOCKED, 23 NOT IMPLEMENTED (−1).
- The one change: ASPECT RATIO moves from NOT IMPLEMENTED to EMULATOR PARTIAL. Only three of its ratios are implemented, with no custom ratios, no hide and no framing.

**Ledger:** 78 records; INV-32, INV-33 and INV-34 updated.

**Blockers:**
- B-05 resolved in emulation.
- B-15 (overlay drawing routine) and B-16 (remaining-frames entry) added.

## 9. Next

See `X100T_NEXT_MILESTONE.md` (76).

Historical limitation (carried): **563 entries remain unrecovered and are not verified** (X100T_M69_HISTORICAL_INTEGRITY.md).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

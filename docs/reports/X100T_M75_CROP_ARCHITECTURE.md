# X100T M75: crop architecture

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. Experimental build 4, emulator only. Final M75 build: **plan-size5** (`reports/m75-prov/plan-size5/`).

| Fact | Value |
|---|---|
| Image | 311,652 bytes, sha256 `76efc127…3ca191` (equal to every run's install read-back) |
| Installer | 122 install writes |
| Hooks | 12 hook records, unchanged from M74 |
| Source | `mod/x100t_shape.c`, `mod/x100t_shape.h`, `mod/x100t_still_entry.S`, `src/x100t_dev/still_effects.py`, `src/x100t_dev/fx_menu.py`, `mod/x100t_fx_settings.c/.h` |

## 1. How stock makes 16:9 and 1:1 (static analysis, confirmed by the probe runs `m75-r-p-*`)

**Pipeline:** the X100T's encoder pipeline matches the X70's.
- `image_setup_descriptors` (0x1cadd50) and `stream_initialize_image` (0x1caf310) receive the primary input size and the resize packet.
- Call sites: 0x1169848 / 0x1169984 (normal path) and 0x1169de0 / 0x1169f28 (direct path).

**Stock aspect:** the primary input size plus the packet's destination. The source is always the full 4896×3264 frame, warped about its center. No separate crop stage exists.

**Small images:** the 160×120 Exif thumbnail and the 320×240 FPXR preview are cut from one 320×240 buffer, which stock letterboxes for 16:9 and 1:1.

## 2. What M75 adds

The added aspect is one more crop of the same kind: a centered sub-rectangle of the 3:2 primary, set in the encoder's input and packet.

**The crop is applied only when all of these hold:**
- a ratio is selected (`x100t_shape_ratio` = 1, 2 or 3 for 65:24, 4:3, 5:4);
- stock's own aspect is 3:2;
- the image's stock size is a stock primary frame: 4896×3264, 3456×2304 or 2496×1664 (`eligible`).

| Site | Stock call | Mod routine | Role |
|---|---|---|---|
| 0x1169848, 0x1169de0 | 0x1cadd50 | `x100t_shape_setup_descriptors` | crop the primary's input and packet copy (refuse: reasons 1 shape, 2 no aligned crop, 3 span, 4 not a primary) |
| 0x1169984, 0x1169f28 | 0x1caf310 | `x100t_shape_initialize_stream` | the same crop at stream start; letterboxes the 320×240 small images by filling from row 0 |
| 0x116803c | 0x11c5430 `capture_build_metadata_blocks` | `x100t_shape_build_metadata` | ExifImageWidth/Height (0xa002/0xa003) of an eligible block become the crop; nothing else changes |
| 0x10835dc | 0x900aa8 (size setter, ui+0x54) | `x100t_size_entry` | added IMAGE SIZE keys 13-21 → stock size |
| 0x10835e8 | 0x900db8 (aspect setter, ui+0x64) | `x100t_aspect_entry` | added keys → stock 3:2 plus the ratio word; stock keys clear it |
| translate entry, setting 0x184 | stock translate | `x100t_shape_key` | the picker's key for the current size and ratio |
| row-state entry 0x10857a0 | stock | `x100t_shape_row_key` | added keys use their size's 3:2 row state (key 12 is special in stock: 0x1089d5c compares the key with 12) |
| 0x19e7928 (footer join, where stock passes its saved context as the first argument) | stock word replaced by a branch | `x100t_footer_entry` → `x100t_shape_footer` | IMAGE SIZE footer dimensions for the cursor's key |

**Crop alignment:** widths are aligned to 16 and heights to 8, each to the nearest aligned value.

**Menu** (`fx_menu.size_choices`):
- each size lists its stock 3:2, 16:9 and 1:1 rows, then its three added rows (labels such as `L 65:24`, records copied from that size's 3:2);
- value rows 0-11 are stock, row 12 is a filler equal to row 0, and rows 13-21 are copies of their size's 3:2 rows.

**Persistence:** the ratio is saved in the FXSETS record (`fx_settings_file.aspect`, offset 452; reserved space shrank from 56 to 52 bytes, so the file size is unchanged) and restored at boot.

## 3. What is not done

**RAW:** the RAW payload is never cropped, and no RAF crop metadata is invented (see `X100T_M75_RAW_JPEG_GEOMETRY.md`).

**Resampling:** no extra resampling pass; the crop is the encoder's own window.

**Memory:**
- no additional full-resolution buffer and no guest memory region;
- spill stays disabled;
- `.bss` grows by 168 bytes (`x100t_shape_ratio` 4, `x100t_shape_report` 32, `crop_packet` 80, `crop_input` 44, and alignment).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

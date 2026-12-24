# X100T M80 — playback size tables (Track A, M79 correction)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. Static analysis of x100t-111 (SHA-256 `8c84b29e…60f3dd3d`), plus emulator observation (approved emulator, approved runner, `--native`). Tool: `reports/m80_tools/size_table.py`; output `reports/m80-prov/size_table.json`.

## 1. Correction of M79

M79 (X100T_M79_PLAYBACK_GEOMETRY.md) named the 61-row table at `0x1390bc0` as the table that decides playback of the added sizes. **That is wrong.** M80 found:

* **The table at `0x1390bc0` is not on the playback path.** Its only reader is the routine at `0x10616f4`, which selects through MOVW/MOVT pairs at `0x1061868` and `0x1061888`. That routine is outside the playback overlay. Its context reads a per-mode word at `0xcbd164` and compares sizes against 640×480. It is the wireless/print image classifier.
  * The table holds 4:3 camera sizes from many bodies, e.g. 4000×3000 and 4608×3456.
  * The routine was never reached during the M80 playback runs (CALLS on `0x10616f4`, `m80-pb-*`).
* **Playback decides with a different table:** the allowed-pairs table at `0x1e947b4`, in overlay 4b (`0x1cc0000`–`0x1f3a1e0`).
  * Overlay 4b is DMA-loaded once during boot, between 95 M and 105 M instructions.
  * It stays resident through playback and menus (`m80-a-overlay-resident`, `m80-a-overlay-when`).

M79's other playback findings stand:

* the added sizes show their pixel size where stock shows an icon;
* RAW CONVERSION is greyed;
* the M79 refusal screens.

## 2. The playback allowed-pairs table (`0x1e947b4`)

| Property | Value |
|---|---|
| Row format | 8 bytes: width u16, height u16, size code u32 |
| Rows | 27, ended by a row whose width has bit 15 set |
| Content | four (0, 0) placeholders (codes 8, 7, 6, 3); 3:2, 16:9 and 1:1 at L, M, S and 640; the panorama sizes; a final (0, 0, 4) |
| Size codes | 8 = L, 7 = M, 6 = S, 3 = 640 (the icon and RESIZE choices follow the code) |
| Added sizes present | **none**, M 4:3 3072×2304 included (M79 thought M 4:3 was covered because it is in the wireless table) |
| Movie table | a separate table at `0x1e94894`, untouched |

Checked by `tests/test_m80_playback.py::test_stock_table_holds_only_the_stock_shapes`, which reads it from the image.

## 3. Consumers (identified)

| Site | Routine | Role | Evidence |
|---|---|---|---|
| `0x1cf8e0c` | `playback_is_allowed_mode_pair` | walks `0x1e947b4`; returns 1/0 | static |
| `0x1d016cc` | metadata identity check (caller of the above) | gates the info icons, the PLAYBACK MENU RAW CONVERSION row and RESIZE, together | `omit2` runs: this site alone gives icons, RAW CONVERSION and RESIZE |
| `0x1d38b1c` | search/classify identity (caller) | no visible effect alone | `omit2` runs |
| `0x1d02508` → `0x1d02fd0` | decode record: inline lookup; a miss stores code 9 | the size code copied into the decode record (record = destination − 0x52, code at +0x88, w/h at +0/+4) | static; CALLS |
| `0x1d02580` | `app_copy_text` (`0x9c28a0`) call after both paths | where M80's code hook sits | static |
| `0x1d257fc` | classify (called at `0x1d25888` from configure_main_view `0x1d2586c`) | 3:2 / 16:9 / 1:1 class of the source, from `get_source` `0x1d00270` (record `0x1928ec0`, w/h at +0x1c/+0x20) | static; CALLS |
| `0x1cfb42c` | set_image_parameters (called at `0x1d25a38`) | takes the 0x30-byte RESIZE request built at fp−0x44; output size at source +0x1d8/+0x1da/+0x1dc | static; WATCH |
| `0x1d21254` | CROP test | left stock | static |

**Count: 8 sites.** The two table walkers (`0x1cf8e0c`, inline at `0x1d02508`) and their six direct consumers. The readers of the output fields +0x1d8/+0x1dc are listed in `m59-experimental/m80/d8-readers.txt`; they are consumers of the engine record, not of the table.

## 4. What M80 did with it

The table was neither extended nor redirected. "Do not append data beyond a stock table's original allocation" and "do not redirect an entire stock table" both hold.

M80 instead answers the two walkers for the added sizes, as their stock 3:2 frame of the same size class:

* the allowed check answers yes;
* the decode record gets code 8 / 7 / 6;
* the classifier answers 3:2 (0x18000);
* the image's real width and height are kept everywhere.

This is **not** a global 3:2 spoof:

* the JPEG, the Exif sizes and the decode record keep their true dimensions;
* only the size class that selects an icon and the RESIZE choices is supplied.

Details and results: X100T_M80_NATIVE_PLAYBACK.md.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

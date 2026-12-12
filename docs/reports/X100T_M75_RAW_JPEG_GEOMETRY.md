# X100T M75: RAW and JPEG geometry

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. Experimental build 4, plan-size5, emulator only. **Status: the RAW payload is never cropped and its sensor samples are byte-identical to the stock-ratio twin. Every image in a RAF reports stock geometry.**

## Per-image ownership

| Image | Owner | With an added ratio | Exif claim |
|---|---|---|---|
| Main JPEG (primary) | encoder, sizes 4896×3264 / 3456×2304 / 2496×1664 | cropped (centered window) | rewritten to the crop |
| Exif IFD1 thumbnail, 160×120 | the shared 320×240 small buffer | canvas kept, crop letterboxed | none of its own |
| FPXR preview, 320×240 | the same small buffer | canvas kept, crop letterboxed | none of its own |
| RAF embedded JPEG, 1920×1280 | a decimated encode (packet mode 1) | **not cropped**: refused, reason 4 (plan-size5) | stock 1920×1280 |
| RAF embedded JPEG thumbnail, 160×120 | small buffer | as stock | none of its own |
| RAF metadata (tag 0x100 sensor size) | stock | unchanged | n/a |
| RAF CFA payload | sensor | unchanged, byte-identical | n/a |
| Playback | stock, from the files | shows the saved crop (`m75-p-L6524-play`) | n/a |

The RAF embedded preview stays the full 3:2 frame. M75 does not invent a RAF crop-metadata representation. A converter sees a stock RAF.

## Evidence (decoded with `reports/m75_tools/image_geometry.py`; records in `reports/m75-prov/evidence.json`)

| RAW run | JPEG | RAF preview SOF / Exif | CFA equal to twin |
|---|---|---|---|
| m75-p-raw-L32 (stock 3:2) | 4896×3264 | 1920×1280 / 1920×1280 | yes (m75-c-raw-a) |
| m75-p-raw-L6524 | 4896×1808 | 1920×1280 / 1920×1280 | yes (m75-p-raw-L32) |
| m75-p-raw-L43 | 4352×3264 | 1920×1280 / 1920×1280 | yes |
| m75-p-raw-L54 | 4080×3264 | 1920×1280 / 1920×1280 | yes |
| m75-p-raw-M54 | 2880×2304 | 1920×1280 / 1920×1280 | yes |
| m75-p-raw-S6524 | 2496×920 | 1920×1280 / 1920×1280 | yes |
| m75-p-raw-S43 | 2224×1664 | 1920×1280 / 1920×1280 | yes |
| m75-q-ultraraw-6524 (ULTRAFINE+RAW) | 4896×1808 | 1920×1280 / 1920×1280 | yes (its 3:2 twin) |
| m75-q2-raw-6524 (RAW only, L 65:24 set first) | none | 1920×1280 / 1920×1280 | yes (m75-q-raw-3x2), ISO 200 both |
| m75-c-raw-1 (plan-size2, **reproducer**) | 4896×1808 | 1920×1280 / **1920×712** | yes |

**RAW only:** stock disables IMAGE SIZE when IMAGE QUALITY is RAW (the menu shows the row greyed with "RAW"; `m75-q2-raw-menu`). The added ratio stays stored, as stock's own size and aspect do. It applies again when a JPEG quality is chosen.

**Kept harness defect:** `m75-q-raw-6524` selected RAW first. Its IMAGE SIZE steps then landed on ISO and set ISO 400 (RAF Exif), so its CFA differs. That is not a mod effect.

## Tools

- `reports/m75_tools/image_geometry.py`: JPEG SOF, Exif IFD and IFD1 thumbnail, FPXR previews, RAF header and metadata.
- The M74 RAF dissector (`reports/m74_tools/raf_dissect.py`) is unchanged.
- `evidence.py` hashes each CFA payload.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

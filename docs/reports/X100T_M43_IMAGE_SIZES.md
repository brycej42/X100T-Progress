# X100T M43: image sizes and the still-processing plane (2026-11-28)

Evidence: emulator only, approved fork `bd5b709e…` plus the local `code_buffer_commit` correction. Every run records both in `run.json` `runtime`.

**Machine-readable table:** `reports/m43-prov/image_planes.json` (from `reports/m43_tools/analyze.py`). **Drives:** `reports/m43_tools/runs.py`.

## Route

IMAGE SIZE is on SHOOTING MENU 1, three rows above FILM SIMULATION (screenshots in `reports/custom-run/m43-size-explore/`). Its picker lists all nine combinations: L, M and S, each at 3:2, 16:9 and 1:1, in that order.

Each run:
- selects the k-th entry by native keys;
- sets grain OFF and PROVIA;
- shoots one frame.

The selection is confirmed three ways:
- in `ui_input_settings`: `+0x54` holds the size (L 0, M 1, S 2) and `+0x64` the aspect (3:2 1, 16:9 2, 1:1 3), mirrored at `+0x77c` and `+0x78c`;
- by the decoded JPEG's size;
- by the encoded width in the request.

## Measurements (all nine exercised; all decode as sRGB, EXIF ColorSpace 1)

| Request | JPEG | Plane at the still-pass begin | Request `+0xa0` (encoded width) | Encoder capacity | Bound |
|---|---|---|---|---|---|
| L 3:2 | 4896 × 3264 | 4896 × 3264 at `0x46a0e7c0` | 4896 | 11,985,408 | 10,786,867 |
| L 16:9 | 4896 × 2760 | same | 4896 | 10,134,720 | 9,121,248 |
| L 1:1 | 3264 × 3264 | same | 3264 | 7,990,272 | 7,191,244 |
| M 3:2 | 3456 × 2304 | same | 3456 | 5,971,968 | 5,374,771 |
| M 16:9 | 3456 × 1944 | same | 3456 | 5,038,848 | 4,534,963 |
| M 1:1 | 2304 × 2304 | same | 2304 | 3,981,312 | 3,583,180 |
| S 3:2 | 2496 × 1664 | same | 2496 | 3,115,008 | 2,803,507 |
| S 16:9 | 2496 × 1408 | same | 2496 | 2,635,776 | 2,372,198 |
| S 1:1 | 1664 × 1664 | same | 1664 | 2,076,672 | 1,869,004 |

## Findings

- **The still-processing plane does not change with IMAGE SIZE.** Every combination hands the begin seam the same 4896 × 3264 plane at the same address. Cropping (16:9, 1:1) and resizing (M, S) happen **after** the still pass, in the encode stage. JPEG dimensions are not plane dimensions.
- **Grain always runs on the full plane.** The resize later smooths it: at S 1:1 the grain's neighbor correlation falls from 0.41 to 0.05, while its luma SD stays about 3 (`X100T_M43_NATIVE_GRAIN.md`).
- **Encoder capacity** is width × height × 0.75 of the output JPEG, so it describes the output buffer, not the plane.
- **The once-per-capture rule:** it treats an encode of width 1920 as the RAF preview. No JPEG width here is 1920, so it cannot misfire at any size.
- **Pitch:** not logged per run. The pass validates it on every shot (between 2 × width and 9888) and accepted it at every size. The M40 L 3:2 measurement (9888) stands. The pass refuses to run on anything outside those bounds; it never falls back to L 3:2 values.

**Not changed by M43:**
- Pixel layout: Y0 Y1 Cb Cr interleaved, the X70-family layout confirmed by effect in earlier milestones.
- Descriptor lifetime: valid only inside begin.
- Buffer ownership and extent: inferred; pitch × height is not an allocation size.
- `uncached_alias`: inferred. The pass writes through the pointer stock hands it.

## Run incidents

The first S 3:2 run crashed during boot; two diagnostic reruns crashed at the same point. The cause was a gap in the M42 correction, now fixed (`X100T_M43_NATIVE_GRAIN.md` §1). The table uses the run made with the corrected gate (`m43-size-S-3x2-rerun3`).

## Not established

- RAW+JPEG at sizes other than L.
- The plane for movie and panorama modes (NOT-EXERCISED).
- The compatibility rule's inputs: no new route here. In particular, `+0x54` and `+0x64` are `ui_input_settings` words, not the evaluator's record offsets `+0` and `+0x90`. Deferred.

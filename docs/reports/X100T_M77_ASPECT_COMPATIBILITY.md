# X100T M77: aspect compatibility

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

## State

- **Aspects are unchanged from M76.** IMAGE SIZE offers nine ratios at L, M and S (27 choices), and Q cycles all 27. M77 changed no shape code.
- **Upstream review:**
  - a private upstream change: SUPERSEDED. M75/M76 already provide native aspects.
  - a private upstream change: RESEARCH ONLY. We read `ui_input_settings` at 0xca2704 directly.
- **Build 5:** the stock FINE+RAW, RAW and playback pairs are identical with build 4 (`m77-s-rawjpeg`, `m77-s-raw`, `m77-s-play`).

## Playback after non-3:2 FINE+RAW (§24, a private upstream change)

- **Not exercised in M77.** No run shot a non-3:2 FINE+RAW image and then opened RAW CONVERSION, CROP or RESIZE.
- **Background:** a private upstream change is an issue on another body (X-E2s). M75 records that the RAF payload is never cropped (X100T_M75_RAW_JPEG_GEOMETRY.md). RAW CONVERSION therefore starts from the full 3:2 sensor frame.
- **Next action:** a run that sets 16:9 FINE+RAW, shoots, and then runs RAW CONVERSION, CROP and RESIZE from playback, comparing the outputs' sizes and Exif.

## Blockers carried

- **B-15:** no live-view boundary.
- **B-16:** the remaining-frames figure stays conservative.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

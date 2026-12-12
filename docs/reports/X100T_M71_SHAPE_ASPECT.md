# X100T M71 — shape and aspect

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. **Status: not implemented. 65:24 (4896 x 1808) remains a candidate.** No overlay, border or host
rendering was used in place of output geometry.

## X70 reference contract (the private upstream repository `aspect-ratio` (private source), read only, Jake's mod; reference, not copied)

* The native frame stays 3:2. The mod crops only at the JPEG encoder: a hook on the stock image-warp descriptor reads
  a centered crop of the stock 3:2 buffer.
* Exif pixel dimensions follow the crop. Stock writes them late, so the X70 mod's hook had to follow stock's own write.
* A quality-lookup override maps each crop to the smallest containing 3:2 profile.
* Widths are rounded up to a multiple of 16, with the source widened to match. Classification sites extend stock's
  4896-pixel width limit.
* Native 16:9 L is 4896 x 2760 (the stock table), not 4896 x 2752.
* The X70 measured 65:24 at 4896 x 1808.
* Live-view framing uses the shared framing library (surround view), not a host overlay.

## X100T status

* Known: the still encode's window is the main request's +0xa0/+0xa4, and the sensor packet is always 4896 x 3264
  (M67).
* Not located: the X100T image-warp descriptor site, the Exif dimension writer, the quality-table selector and the
  width-limit checks. Without them the full crop and encoder contract the brief requires is not established.
* Framing: M64/M65 records stand; no new comparison was run.

## Next evidence

* A bus or RAM watch on the JPEG encoder's descriptor during a 16:9 shot, to find the warp setup that the X70 mod
  hooks.
* Then the Exif writer, by a write watch on the APP1 buffer.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

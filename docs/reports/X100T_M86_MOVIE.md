# X100T M86 — Movie recording

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. **M86 correction: M85's "movie" runs were MOTION PANORAMA.** Row 8 of the DRIVE menu is panorama on this camera. The missing
address M85 blamed (0xfff6f000) belongs to panorama. Movie recording starts with the Fn1 button, which M86 used.

## 1. Stock

| Run | Emulator build | What happened |
|---|---|---|
| Record, then left alone | 11 and 12 | Recording stops by itself after about 61 frames (one second), then STORING stays on screen |
| Record, stopped early with Fn1 | 12 | STORING, then WRITE ERROR, then back to the live view; the next photo saves normally |
| The same two tests with the mod | 11 (left alone), 12 (stopped early) | The same |

* Recording starts: the red dot, 1080p at 60 frames per second, and the video encoder runs.
* **No movie file is ever saved.** Stopped early, stock shows **WRITE ERROR**. Left alone, it stops after about one second and stays on STORING.
* Stock and the mod behave the same, on builds 11 and 12. This is an emulator limit in saving the movie stream (B-10).

## 2. With the mod

On the proposed default, exposure and focus fixed: one photo, a movie stopped early, one photo.

| Film | Live view while recording | Photo after the movie against the photo before |
|---|---|---|
| ACROS+Ye (added film) | monochrome, film badge shown | same film tag, **every pixel equal** |
| PROVIA | color | same film tag, **every pixel equal** |

So starting and leaving a movie **keeps the chosen film**, and the film is visible in the live view while recording. Runs `m86-mvf-film` and
`m86-mvf-provia`. Two earlier pairs were thrown out: one opened the bracket menu by mistake, and exposure was automatic.

## 3. What stays unknown

* Whether an added film changes the **encoded** movie: there is no file to examine.
* Sound, file format, long recordings.
* Upstream's movie color correction (a private upstream change) was not applied, as instructed.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

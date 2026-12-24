# X100T M87 — Movie recording: why no file is saved (B-10)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23. **Result: PARTIAL (cause narrowed, no movie file).** Stock and the mod fail in the same way, so this is an emulator limit. No
movie was made by any other means.

## 1. What happens, in order

Stock firmware, experimental build 12, 1080p at 60 frames per second (`m60/qual80/m87-mv-*`).

| Step | Measured | Where |
|---|---|---|
| The sensor model delivers movie frames | at 59.94 per second, as programmed | every 200,200 ticks |
| Stock's writer receives encoded frames | **one for every four sensor frames** | counter 0x18cbdfc, every 800,800 ticks; 61 in all |
| The sound recorder fills its buffers | nothing takes sound out after the 29th frame; the ring runs full | the interrupt first read as "encoder" is the sound recorder's |
| Stock gives up | it calls its own abort | movie_abort_writer 0x1cb37e0 |
| Screen | STORING, or WRITE ERROR after an early stop | no file on the card |

The **earliest divergence** is the second row. A picture stream at a quarter of its rate cannot keep step with sound at full rate, and stock
stops the recording.

## 2. Ruled out

| Suspect | Test | Result |
|---|---|---|
| Movie audio path missing | tools a private upstream change is in builds 11 and 12 | recording starts; the fault is later |
| Picture engine too slow | its work time cut to 1,000 ticks, then raised to 100,000 (`iw1000`, `iw100000`) | same one-in-four rate |
| Sensor timing | frame ticks traced twice (`sensor`, `sensor-fix`) | the sensor keeps 59.94 per second |
| Exposure or RAW read-back | traced | not involved |
| The mod | stock alone | same failure |

## 3. Not answered

* Which stage of stock's movie pipeline waits for four frames.
* The emulated sensor, codec and card writer cannot be called correct for movies until a file is written.
* Whether an added film changes a **recorded** movie. Live view while recording shows the film, and photos before and after a movie are equal
  (M86). There is still no file to examine: **BLOCKED** (B-10).

## 4. Upstream

a private upstream change (itsties) lets the X100T start a recording. a private upstream change corrects a per-body movie flag and a private upstream change has movie-readiness checks; neither
concerns the frame rate found here. a private upstream change was not applied.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

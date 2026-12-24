# X100T M80 — RAF compatibility (Track A)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. Static comparison of RAFs written by the approved emulator, approved runner, `--native`. Tool: `reports/m80_tools/raf_runs.py`; outputs `reports/m80-prov/raf-32-vs-6524.json`, `raf-c2-32-vs-6524.json`.

## 1. Upstream's RAF problems, checked against the X100T

Upstream a private upstream change (Christopher Rudmin, X-E2, rev `4edb3aab`) listed six problems. On the X100T:

| Upstream problem | X100T M80 |
|---|---|
| 1. Added RAF record 0x115 raised the record count from ten to eleven | **Not present.** Every X100T RAF at every aspect has **10 records**. No record is added by the mod or by stock |
| 2. Stock RAW importers reject unsupported record counts | not applicable (10 records) |
| 3. Cropped RAF previews interfered with playback identification | **Not present.** The preview is 1920×1280 (3:2) in every aspect, as stock writes it |
| 4. Added JPEG dimensions lacked playback identity entries | **Present**: X100T_M80_PLAYBACK_SIZE_TABLE.md §2 |
| 5. RESIZE and CROP lacked size classifications | **Present** for RESIZE: X100T_M80_NATIVE_PLAYBACK.md. CROP is left stock |
| 6. Additional Exif size mapping needed | not needed: the M75 per-image Exif rule already writes the true size |

## 2. RAFData (`0xC000` record) and the aspect

| Aspect | Byte 212 | Crop pairs (offsets 24–72) | JPEG h/w at @5000 |
|---|---|---|---|
| 3:2 | 1 | 3:2 | 3264 × 4896 |
| 16:9 | 2 | 16:9 | stock |
| 1:1 | 3 | 1:1 | stock |
| 65:24, 4:3, 5:4 (and the other added aspects) | **1** (3:2) | 3:2 | 3264 (3:2) |

For the added aspects the RAFData is the 3:2 RAFData. Between an L 3:2 and an L 65:24 RAF of the same scene, only bytes 4785–4786 differ. The sensor data is always the full 3:2 frame.

## 3. Decision: keep the RAF stock

The RAF is left exactly as stock writes it, for three reasons:

* stock development (RAW CONVERSION) reads it unchanged;
* every desktop reader that opens a stock X100T 3:2 RAF sees a valid file;
* writing a 65:24 aspect into RAFData would need an aspect code that stock never defines (byte 212 has only 1, 2 and 3).

**Upstream's alternative.** a private upstream change's serializer is described in its playback notes (`m59-experimental/m80/up-eight.md`). For wide aspects it writes a serialized RAF copy with:

* the crop pairs 1/4 and 2/5/6;
* the JPEG height and width;
* the letterbox aspect code;
* the added tag 0x115.

Its "V1" record matches the X100T's: aspect byte at 0xd4 = 212, crop pairs at 0x10, JPEG h/w at 0x16f8 / 0x16fc.

Narrower aspects keep stock RAFData there too. It was not adopted on the X100T, for two reasons:

* it raises the record count to 11, which is upstream's own problem 1;
* its desktop effect is untested.

It is recorded as an M81 option.

**Consequence:** a RAF shot at an added aspect develops on the camera and on a desktop as a full 3:2 frame. The crop exists only in the JPEG.

## 4. Classifications

| Item | Classification |
|---|---|
| RAF record count (10) | VERIFIED in the emulator (approved runner, every aspect) |
| Stock RAW CONVERSION of an added-aspect RAF | VERIFIED in the emulator on experimental builds 4 and 9 (`m80-g-conv6524-b4/b9`, X100T_M80_NATIVE_PLAYBACK.md §4); the developed JPEG is 4896×3264, i.e. 3:2 |
| Desktop development of the added aspect | **UNEXERCISED.** No desktop converter was run. **No Lightroom claim is made** |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

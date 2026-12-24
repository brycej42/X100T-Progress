# X100T M86 — Blockers

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. Full register with evidence: X100T_BLOCKER_DATABASE.md, generated from `reports/m86_tools/blockers.json`.

**29 records, 15 unresolved.** M85 ended with 28 records and 17 unresolved.

## 1. Changed in M86

| Blocker | Change |
|---|---|
| B-24 Smartphone access point | **RESOLVED** on build 12. The emulated camera had no network name, and no other network in range |
| B-27 Three encodes per photo | **RESOLVED.** Each photo now carries its own film record |
| B-28 RAW CONVERSION in the approved runner | **RESOLVED** on builds 10 to 12. The approved emulator drops zero bytes at the start of a RAW file's preview; stock fails the same way there |
| B-10 Wi-Fi, HDMI, movie, USB | Narrowed to the movie file, HDMI and USB debugging |
| B-15 Framing | Narrowed: BLACK is the proposed default on the qualified screens |
| B-17 Settings format | Narrowed: names for C1–C7 have a host prototype in a separate file |
| **B-29 Resized phone copies of added ratios** | **Added.** They are cropped to 4:3. Workaround: RESIZE OFF |

## 2. Unresolved

| Blocker | What it is | What would settle it |
|---|---|---|
| B-01 | No safe region verified on hardware | a verified safe region and an approved physical test plan |
| B-02 | Emulator does not model spatial filtering or NR | a still-engine spatial filter model in an experimental-only build whose output follows these words, or camera evidence |
| B-04 | No text-entry host with a caller buffer | the screen owning fields 0xcbc608/0xcbc62e, found by a write watch |
| B-06 | Sensor-scene colors are not colorimetric | stage-by-stage scene calibration against a reference |
| B-07 | Shutter model wraps outside 1/60-1/500 | an emulator integration-time model change (not in scope) |
| B-08 | Other EXR II bodies' firmware not materialized | the owner materializing them; the private upstream repository is read only here |
| B-09 | 563 historical seal entries unrecovered | none known |
| B-10 | Wi-Fi, HDMI, movie and USB debugging paths unmodeled or refused | device models or camera evidence |
| B-12 | No stock metadata field for a half-step tone value | an established field or contract for a fractional tone value; until then RAW CONVERSION develops at the recorded integer |
| B-13 | X100T face-detector result latency unmeasured | an X100T camera measurement of the face detector completion latency |
| B-14 | Burst memory ownership for still passes not established | trace stock's burst buffer ownership and measure per-frame pass cost; decide a disclosure in the UI |
| B-15 | X100T live-view overlay drawing not reproduced (M83: routine located; the stock grid draws nothing in emulation) | framing guides (grids, golden ratio/spiral, dynamic symmetry) and SURROUND VIEW / DESQUEEZE: an X100T overlay drawing path that presents; the added-ratio boundary is reproduced (BLACK, in the proposed default since M86; LINE and SEMI-TRANSPARENT not implemented) |
| B-16 | No native remaining-frames entry for added IMAGE SIZE formats | trace how stock fills the 0xc5de98 array (free space and a per-format average size) |
| B-17 | No room for C1-C7 custom setting names in settings format 3 | native reading of the card file on the CUSTOM SETTING rows, and text entry (B-04) |
| B-29 | Resized phone copies of the added IMAGE SIZE ratios are cropped to 4:3 | give the added ratios their own copy size where stock reads that table (0x1d315ac, 0x1d32280, 0x1d33250), and prove the encoder accepts it |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

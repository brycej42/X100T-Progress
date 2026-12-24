# X100T M86 — Hand-off

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22/23. Emulator and offline work only. No camera, no installable package, no commits, no upstream contact, no real network, and no
new memory region.

## 1. Outcome

| Area | Result | Report |
|---|---|---|
| Default image | 307,576 bytes, 20,104 free. Adds BLACK framing, playback film icons and the per-photo film record | RESOURCE_LEDGER |
| B-27 | Resolved. Three bracket frames equal three single shots, pixel for pixel | DEVELOPMENT_IDENTITY |
| CUSTOM SETTINGS BKT | Works, development only. One exposure gives three photos, each identical to a single shot with that custom setting | CUSTOM_SETTINGS_BKT |
| B-28 | Resolved on builds 10 to 12. All 20 films convert | RAW_CONVERSION |
| B-24 | Resolved on build 12. Photos reach a virtual phone byte for byte | SMARTPHONE, WIRELESS_TRANSFER |
| B-29 | New: smaller phone copies of the added ratios are cropped | WIRELESS_TRANSFER |
| Emulator | Build 12 is the primary experimental build; it equals build 11 | EMULATOR_QUALIFICATION |
| Movie | Starts, then stock's WRITE ERROR; no file to examine | MOVIE |
| Final regression | 3,983 passed, 0 failed, 0 skipped | FINAL_REGRESSION |
| Seal | `records/m86-end`; count and hash are in the hand-over note outside the seal | SEAL |

## 2. Mistakes found and corrected in M86

* M85's "movie" runs had opened MOTION PANORAMA. The address it blamed belongs to panorama.
* M78 to M85 blamed a missing Wi-Fi Direct mode for B-24. The emulated camera lacked a network name and a second network in range.
* Two M85 "balanced" memory counts came from runs with nothing to count.
* Within M86: a scheduling measurement that missed the effects pass, a bracket test that never left the bracket, reference photos in the wrong film, a
  CONTINUOUS log that started too late to see the first photo, an endurance route that could not reach the film picker, and a phone client that
  hung when the camera ended a session. Each was fixed and rerun. The discarded runs are kept in `m59-experimental/m86/attempts/`.

## 3. Answers

DEVELOPMENT-ONLY marks evidence from the experimental builds.

| # | Question | Class | Answer |
|---|---|---|---|
| 1 | Seals m69–m85 verify | VERIFIED | 17 seals, 0 bad, 0 missing. Checked at the start and again after the final regression |
| 2 | The ten removed tests | VERIFIED | All tested M84's old framing hook in `test_m84_framing.py`: 1 retired, 8 renamed, 1 merged |
| 3 | Coverage lost | VERIFIED | None. One bound became stricter |
| 4 | Tests restored | VERIFIED | None needed restoring |
| 5 | Write guard effective | VERIFIED | Active in every M86 tool and test. Its own tests pass |
| 6 | Protected files modified | VERIFIED | None: 0 of 74,307 files protected at the end of M85, by content and by time |
| 7 | a private upstream change since the last review | VERIFIED | Rebased and still open. New: custom bracket with a DRIVE screen, movie readiness, focus work, SD boot |
| 8 | Adopted | VERIFIED | Six pull requests, all in the emulator only: a private upstream change, a private upstream change, a private upstream change, a private upstream change, a private upstream change (virtual phone), a private upstream change (network name) |
| 9 | Adapted | VERIFIED | Four: per-photo film record (a private upstream change), playback film icon (a private upstream change), strict memory reader (a private upstream change), -Oz build (a private upstream change). The test phone client also comes from a private upstream change |
| 10 | Upstream assumptions wrong here | VERIFIED | Film position in the photo record, interface priority, spare memory ranges, still-run identity, film color correction |
| 11 | Still experimental upstream | VERIFIED | a private upstream change itself, the memory-lease and grain-store series, Sync, cache-walk removal, large transfer |
| 12 | B-28 resolved | DEVELOPMENT-ONLY (builds 10 to 12) | Yes, on builds 10 to 12. The approved emulator still cannot do it |
| 13 | Why the runner failed | VERIFIED (host test) | The approved emulator removes 16 of the 20 zero bytes before a RAF's preview. Stock fails the same way |
| 14 | a private upstream change sufficient | VERIFIED (emulator) | Yes. Its fix strips all 20 bytes, and builds that carry the corrected decoder convert |
| 15 | RAW CONVERSION tasks | DEVELOPMENT-ONLY (builds 10 to 12) | Task 27 develops and runs the effects. Task 29 saves |
| 16 | Effects that work there | DEVELOPMENT-ONLY (builds 10 to 12) | Grain, Color Chrome, FX Blue, light leaks, expired film, borders, negative, monochromatic color |
| 17 | Unavailable, and why | DEVELOPMENT-ONLY (builds 10 to 12) | HALATION, CLARITY and VIGNETTE: no working memory then. SMOOTH SKIN and DATE STAMP: skipped by design |
| 18 | Color Chrome preserved | DEVELOPMENT-ONLY (builds 10 to 12) | Pixel-identical to M68 |
| 19 | B-27 resolved | VERIFIED (emulator) | Yes. Each photo is tied to its own film record |
| 20 | Why three entries | VERIFIED (emulator) | Each JPEG has three encodes: thumbnail, small preview and main picture. Only the main one runs the effects |
| 21 | a private upstream change's identity reliable | VERIFIED (emulator) | Yes, in the X100T form: 12 workflows, every photo named its own development |
| 22 | Stale records locally | VERIFIED (emulator) | Yes, before M86: a film bracket printed PROVIA on all three borders. Fixed; each now names its own film |
| 23 | CUSTOM SETTINGS BKT | DEVELOPMENT-ONLY | Built behind a switch, 1,164 bytes. Uses the FILM SIMULATION BKT entry; no menu of its own |
| 24 | One exposure, three JPEGs | DEVELOPMENT-ONLY | Yes. One press, one exposure, three JPEGs |
| 25 | Match single shots | DEVELOPMENT-ONLY | Yes: 0 differing pixels in all three frames |
| 26 | Settings restored | DEVELOPMENT-ONLY | They are never changed. The next single photo is pixel-identical to one from a camera that never bracketed |
| 27 | Settings that cannot vary | VERIFIED (emulator) | Exposure, ISO, DYNAMIC RANGE and WHITE BALANCE belong to the one exposure |
| 28 | Build 12 required | DEVELOPMENT-ONLY | Yes, for the phone |
| 29 | Missing name caused B-24 | DEVELOPMENT-ONLY | Partly. Without a name no network is set up. With a name, the emulated radio also needs another network in range |
| 30 | Virtual network served | DEVELOPMENT-ONLY | Yes. The camera broadcast FUJIFILM-X100T-0001 |
| 31 | Phone associated | DEVELOPMENT-ONLY | Yes |
| 32 | Transfer completed | DEVELOPMENT-ONLY | Yes, twice in one session too |
| 33 | Byte for byte | DEVELOPMENT-ONLY | Yes with RESIZE OFF: 8 of 8 photos, stock and mod |
| 34 | ULTRAFINE and the limit | DEVELOPMENT-ONLY | Cannot reach it: at most 11,985,408 bytes against 12,288,000 |
| 35 | Larger transfer | DEVELOPMENT-ONLY | Stock refuses above the limit with CANNOT BE TRANSMITTED. No change needed |
| 36 | PC AUTO SAVE | DEVELOPMENT-ONLY (stock firmware sending) | Yes on build 12: 6 of 6 files identical, including a 33,398,784-byte RAF |
| 37 | BLACK default | VERIFIED (emulator) | Yes, in the proposed default. `X100T_FRAMING=0` turns it off |
| 38 | LCD matches the photo | VERIFIED (emulator) | Yes, all nine ratios, apart from stock's own 2-pixel edge |
| 39 | Viewfinder matches | DEVELOPMENT-ONLY | Yes, all nine, apart from stock's own 3-pixel edge |
| 40 | Optical viewfinder | UNEXERCISED | Unknown: the emulator has no optical path, bright frame or parallax |
| 41 | LINE and SEMI-TRANSPARENT | DEFERRED | No way to draw on that screen has been found (B-15) |
| 42 | Twenty playback icons | DEVELOPMENT-ONLY | Yes, on both playback screens. Stock films keep stock's display |
| 43 | Card-film icons | DEVELOPMENT-ONLY | Badge shown when the card film is present, none when it is missing |
| 44 | -Oz regression | PARTIAL (no full regression) | Clean in the framing matrix; two effect workflows were identical in M85 |
| 45 | -Oz adopted | DEFERRED | Kept as an option. The space is not needed now |
| 46 | Final size | VERIFIED | 307,576 bytes |
| 47 | Bytes left | VERIFIED | 20,104 of 327,680 |
| 48 | Primary experimental emulator | DEVELOPMENT-ONLY | Build 12 |
| 49 | Build 11 workflows preserved | DEVELOPMENT-ONLY | Yes: 18 workflows, 21 files and 189 screens identical |
| 50 | Build 12 adds | DEVELOPMENT-ONLY | The virtual phone and the camera's network name |
| 51 | Movie workflows | PARTIAL (no file is saved) | Start, stop, live view with a film, and return to photos |
| 52 | Films affect the encoded movie | BLOCKED (B-10) | Unknown. No movie file can be written. The film is visible in live view |
| 53 | Leaving movie restores the film | DEVELOPMENT-ONLY | Yes. Photos before and after are pixel-identical, ACROS+Ye and PROVIA |
| 54 | Instrumentation audit | VERIFIED (host) | Four weak readers, replaced by strict ones |
| 55 | M85 results reclassified | VERIFIED (host) | Two: lease balance in CONTINUOUS and in the plain conversion run are now UNEXERCISED |
| 56 | Task 110 | VERIFIED (emulator) | Boot initialization; finished before the first photo |
| 57 | Does the mod add to it | VERIFIED (emulator) | No. 680 bytes with and without the mod |
| 58 | Lowest margin | VERIFIED (emulator) | Task 110, 344 bytes. Task 27 keeps 1,328 |
| 59 | Interrupt stack bound | PARTIAL (largest seen, not a worst case) | 912 bytes |
| 60 | Dispatcher starvation | VERIFIED (emulator) | None. The interface ran 330 times during a 5.5-second pass; longest wait 0.078 s |
| 61 | Endurance | VERIFIED (emulator, 12 photos) | No failure and no leak: 12 passes and 12 memory leases, all closed. Longer sessions were not run |
| 62 | Largest scratch at once | VERIFIED (emulator, M81 measurement) | 503,168 bytes, HALATION |
| 63 | Seven partial-recipe workflows | PARTIAL (native in M83; host tests now) | All seven pass their host tests. C2, C4, C5 and C6 recalls are new native runs, with cold starts |
| 64 | Twenty films preserved | DEVELOPMENT-ONLY (builds 10 to 12) | Yes; twenty distinct conversions |
| 65 | Grain improvements adopted | DEFERRED | None. The candidate needs 101,696 bytes |
| 66 | AUTO grain | HOST-ONLY | A proposal, not verified on this camera |
| 67 | Smooth Skin looks natural | UNEXERCISED | No portrait with permission was available |
| 68 | Texture outside skin | UNEXERCISED | Same reason |
| 69 | Film Roll | HOST-ONLY | New model rules and a menu proposal. Photos are never deleted |
| 70 | C1–C7 names | HOST-ONLY | Prototype in a separate 160-byte card file |
| 71 | Noise reduction | BLOCKED (B-02) | The emulator does not model it |
| 72 | Exposure accuracy | BLOCKED (B-06, B-07) | The emulated scene is not a light measurement |
| 73 | Blockers resolved | VERIFIED | B-24, B-27, B-28 |
| 74 | Narrowed | VERIFIED | B-10, B-15, B-17 |
| 75 | Added | VERIFIED | B-29 |
| 76 | Unresolved | VERIFIED | 15 of 29 records |
| 77 | Final regression | VERIFIED | 3,983 passed, 0 failed, 0 skipped. M85 had 3,752: none removed, 231 added |
| 78 | Loader and supervisor | VERIFIED | 22 passed |
| 79 | Unexplained faults | VERIFIED | None. 79 handled emulator faults, the same ones as in M85 |
| 80 | Input mutations | VERIFIED | 0 |
| 81 | Seal | VERIFIED | Count and SHA-256 are published in the hand-over note, outside the seal |
| 82 | Most useful next features | DEFERRED (a judgment, not a measurement) | Correct phone copies of the added ratios, a real CUSTOM SETTINGS BKT menu, FILM ROLL, names for C1–C7 |
| 83 | Upstream work for M87 | DEFERRED | a private upstream change for the approved emulator, a private upstream change's DRIVE screen as reference, a private upstream change |
| 84 | M87 priorities | DEFERRED (not begun) | B-29; the bracket menu; a warning when saving over a favorite; LINE framing; the movie file; the approved emulator's preview fix; Film Roll (X100T_NEXT_MILESTONE.md) |

**M86 does not begin M87.**

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

# X100T M87 — Hand-off

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23 and 24. Emulator and offline work only. No camera, no installable package, no commits, no upstream contact, no real phone or network, and no new memory region.

## 1. Outcome

| Area | Result | Report |
|---|---|---|
| Proposed default | 311,529 bytes, 16,151 free, SHA-256 `5abb7042…`. Adds the next five rows and -Oz | RESOURCE_LEDGER, COMPILER |
| Phone copies | Reduced copies keep every ratio. B-29 resolved | WIRELESS_GEOMETRY |
| CUSTOM SETTINGS BKT | Its own menu; one exposure, three JPEGs, no pixel different from single shots | CUSTOM_SETTINGS_BKT |
| Favorites | The camera asks before replacing one, and keeps a backup | FAVORITE_PROTECTION |
| Names for C1–C7 | Edited with camera controls, shown wherever slots are listed. B-17 resolved | CUSTOM_PROFILE_NAMES |
| VIGNETTE in RAW CONVERSION | Works | RAW_CONVERSION |
| FILM ROLL | Works, as an option | FILM_ROLL |
| LINE and SEMI-TRANSPARENT framing | Work, as an option. B-15 resolved | FRAMING |
| Movie | Still no file. Fault narrowed to frames lost before the encoder | MOVIE |
| Long sessions | Rolls of 12, 24, 36 and twice 36, 100 photos with menus between them, and 36 across every film and bracket, all complete, with no growth | ENDURANCE |
| Final regression | 4,226 passed, 0 failed, 0 skipped, exit 0. | FINAL_REGRESSION |

## 2. Mistakes found and corrected in M87

* **IMAGE REVIEW OFF did nothing in the first FILM ROLL.** It wrote the setting where stock does not read it. It now uses stock's own menu call.
* **LINE and the frame counter were drawn over the optical finder's page**, in the wrong place. Nothing is drawn there now.
* **LINE first drew on the rear screen only.** The finder has its own drawing routine.
* A long slot name could run into the next column; it is now cut to fit.
* A trial change to Taylor Chapman's grain engine was withdrawn the same day. The engine equals its sealed copy.
* Two guesses about why the 100-photo session stopped (elapsed time, then AUTO POWER OFF) were wrong. Stock stops at the same place: B-31

Discarded runs are kept with their names ending in `-passN`, `-stopped` or `-before-ovf`.

## 3. Answers

DEVELOPMENT-ONLY marks options that are off by default and results that rest on experimental builds alone.

| # | Question | Class | Answer |
|---|---|---|---|
| 1 | Every seal m69–m86 verifies | VERIFIED | 18 seals, 0 bad, 0 missing. Checked at the start and again after the final regression |
| 2 | Protected files changed | VERIFIED | None: 76,056 protected files unchanged in content and time |
| 3 | Upstream changes since M86 | VERIFIED (read-only) | 34 pull requests reviewed. New: a private upstream change film record, a private upstream change X-Processor 4 custom bracket, a private upstream change menu work for the X100T, tools a private upstream change Wi-Fi interrupt |
| 4 | Did a private upstream change require changes | VERIFIED | No. Both faults it fixes were tried here and do not occur |
| 5 | New upstream tests adapted | VERIFIED | Two: a RAW+JPEG burst across a film change, and COLOR CHROME after REALA ACE |
| 6 | Rejected, and why | VERIFIED | Other cameras' addresses, timing and grain figures; larger phone files (not needed); the 102 KB grain store (does not fit) |
| 7 | Cause of B-29 | VERIFIED (emulator, experimental build 12) | Stock's phone copy knows only 3:2, 16:9 and 1:1. Every other shape was treated as 4:3 and cropped |
| 8 | Historical playback classifier involved | VERIFIED (emulator, experimental build 12) | No. It is not on this pathway |
| 9 | Which stock resize pathway | VERIFIED (emulator, experimental build 12) | The phone copy's own: test at 0x1d30bdc, sizes at 0x1d32068. Not the playback RESIZE menu |
| 10 | B-29 resolved | VERIFIED (emulator, experimental build 12) | Yes |
| 11 | All nine ratios tested | VERIFIED (emulator, experimental build 12) | Yes, at L, M and S: 27 of 27 |
| 12 | Resized copies keep the whole picture | VERIFIED (emulator, experimental build 12) | Yes. Largest shape change 0.4%, from rounding |
| 13 | Originals byte-identical | VERIFIED (emulator, experimental build 12) | Yes, 4 of 4 in M87 |
| 14 | ULTRAFINE transfer | VERIFIED (emulator, experimental build 12) | Reduced copy tested in M87; the original was identical in M86 |
| 15 | Mixed ratios one after another | VERIFIED (emulator, experimental build 12) | Three in a session, twice. A fourth connection fails in stock too |
| 16 | PC AUTO SAVE | DEVELOPMENT-ONLY (M86, stock firmware sending) | Not run in M87, which did not touch its path. In M86 six of six files arrived identical; the mod image has never been booted for it |
| 17 | Dedicated native bracket menu | VERIFIED (emulator) | Yes: SHOOTING MENU > CUSTOM SETTINGS BKT |
| 18 | Three slots selectable | VERIFIED (emulator) | Yes, any of C1–C7, repeats allowed |
| 19 | One exposure, three correct JPEGs | VERIFIED (emulator) | Yes |
| 20 | Match independent references | VERIFIED (emulator) | 26 of 26 comparisons, no pixel differs |
| 21 | Settings that vary per frame | VERIFIED (emulator) | Film, COLOR, SHARPNESS, tones, NOISE REDUCTION and the mod's effects |
| 22 | Settings shared | VERIFIED (emulator) | Shutter, aperture, ISO, DYNAMIC RANGE, white balance, size, ratio and quality |
| 23 | RAW with the bracket | VERIFIED (emulator) | Stock allows no bracket with RAW. One JPEG and one RAF are taken, with the present settings |
| 24 | Original settings restored | VERIFIED (emulator) | They are never changed. The next single photo is identical to one from a camera that never bracketed |
| 25 | Promoted or optional | VERIFIED | Promoted: in the proposed default image |
| 26 | Overwrite warning | VERIFIED (emulator) | Yes, for both ways a favorite can be replaced. CANCEL is selected first |
| 27 | Cancellation keeps the favorite | VERIFIED (emulator) | Yes. Power loss and write errors were tried on the computer |
| 28 | Seven slots verified | VERIFIED (emulator; assign, save over, cold start and recall on all seven; the other actions on one to three slots) | Yes: a favorite on each, then a saved setting over each, both kept over a cold start, each recall setting the right film. Naming and clearing were run on one to three slots |
| 29 | Native names for C1–C7 | VERIFIED (emulator) | Yes, up to 15 characters |
| 30 | Editable with camera controls | VERIFIED (emulator) | Yes, from a character list. Stock's keyboard is not used |
| 31 | Names survive a cold start | VERIFIED (emulator) | Yes; also shown clearing C3 afterwards leaves C1 and C5 |
| 32 | Bracket lists show names | VERIFIED (emulator) | Yes, as in `C3 STR` |
| 33 | Older records preserved | HOST-ONLY | Yes. Older, damaged and empty files load; unknown entries are kept word for word |
| 34 | FILM ROLL implementation | DEVELOPMENT-ONLY | A complete menu, counter and saved state now run in the emulator |
| 35 | Roll lengths | DEVELOPMENT-ONLY (12, 24 and 36) | 12, 24 and 36, each shot to the end; two rolls of 36 in a row as well |
| 36 | Recipe locking | DEVELOPMENT-ONLY | Works. Every stock write is covered by computer tests; a whole locked roll was not tried key by key |
| 37 | Image review suppressed | DEVELOPMENT-ONLY (yes; stock's own setting, put back afterwards) | Yes, through stock's own IMAGE DISP. setting, which is put back when the roll ends |
| 38 | Frame counter | DEVELOPMENT-ONLY | Shown on the rear screen and in the electronic finder; gone when the roll ends |
| 39 | RAW+JPEG counts one | DEVELOPMENT-ONLY | Yes |
| 40 | FILM SIMULATION BKT counts one | DEVELOPMENT-ONLY | Yes |
| 41 | AE BKT counts three | DEVELOPMENT-ONLY | Yes |
| 42 | Interrupted roll | DEVELOPMENT-ONLY (yes; power cut and cold start in the emulator) | Recovers: 34 left after a power cut, 33 after the next photo |
| 43 | Cancellation restores settings | DEVELOPMENT-ONLY (yes; the next photo is pixel-identical) | Yes. The next photo equals one from a camera that never loaded a roll |
| 44 | FILM ROLL still optional | DEVELOPMENT-ONLY | Yes, off by default (`X100T_FILM_ROLL=1`) |
| 45 | BLACK framing | VERIFIED (emulator) | Correct on the rear screen and electronic finder; still the default |
| 46 | LINE | DEVELOPMENT-ONLY | Works on both displays, as an option |
| 47 | SEMI-TRANSPARENT | DEVELOPMENT-ONLY | Works on both displays, as an option |
| 48 | Saved photo independent of the style | DEVELOPMENT-ONLY | Yes. Files are identical in every style, six ratios |
| 49 | Electronic finder | DEVELOPMENT-ONLY | Yes, on experimental build 12 |
| 50 | Optical finder | UNEXERCISED | Still unverified. Nothing is drawn over it (B-30) |
| 51 | Why no movie file | PARTIAL | Only one frame in four reaches the encoder, so stock stops with WRITE ERROR. The stage that waits is not found |
| 52 | B-10 resolved | BLOCKED | No. Narrowed: five possible causes ruled out |
| 53 | A valid encoded movie | BLOCKED | No (B-10) |
| 54 | Films affect recorded video | BLOCKED | Unknown: there is no file to examine |
| 55 | RAF preview in the approved emulator | HOST-ONLY | A corrected copy of its decoder reads 6 of 6. The approved emulator is unchanged |
| 56 | RAW CONVERSION on a corrected reference | DEVELOPMENT-ONLY | Yes, experimental build 12 |
| 57 | VIGNETTE, CLARITY, HALATION added | DEVELOPMENT-ONLY | VIGNETTE yes. CLARITY and HALATION no |
| 58 | Effects still unavailable there | BLOCKED | CLARITY and HALATION: no working memory. SMOOTH SKIN and DATE STAMP are not applied |
| 59 | COLOR CHROME preserved | DEVELOPMENT-ONLY | Yes, no pixel differs from M86 |
| 60 | -Oz full regression | VERIFIED | Yes: the final regression ran on the -Oz image |
| 61 | -Oz adopted | VERIFIED | Yes, seven files that never touch a pixel |
| 62 | Final image size | VERIFIED | 311,529 bytes |
| 63 | Allocation left | VERIFIED | 16,151 of 327,680 bytes |
| 64 | Largest working memory | VERIFIED (emulator) | 503,168 bytes (HALATION), unchanged |
| 65 | Lowest stack margin | VERIFIED (emulator) | 344 bytes, on stock's own boot task; the same without the mod |
| 66 | Interrupt stack measured further | DEVELOPMENT-ONLY | Yes: 912 of 40,960 bytes after a conversion and a photo. Not a proven worst case |
| 67 | Longest dispatcher wait | VERIFIED (emulator) | 0.078 s around a pass. The longest anywhere, 2.58 s, is stock's own |
| 68 | New features short of a resource | VERIFIED (emulator; none did) | None. Every measured limit has room, and every lease was returned |
| 69 | 24 photos | VERIFIED (emulator) | Complete: 24 and one more |
| 70 | 36 photos | VERIFIED (emulator) | Complete: 36 and one more |
| 71 | 72 photos | VERIFIED (emulator) | Complete: two rolls of 36 in one power-on |
| 72 | 100 photos | VERIFIED (emulator; playback visited four times only, B-31) | Complete, with menus, playback, Q menu and film changes between photos |
| 73 | Longest continuous session | VERIFIED (emulator) | 100 photos; the longest by the camera clock is 70 minutes |
| 74 | Leaks or growth | VERIFIED (emulator; none found) | None in 283 photos over six sessions |
| 75 | Twenty films preserved | VERIFIED (emulator) | Yes: 20 of 20 conversions identical to M86, and all differ from one another |
| 76 | Grain improvements adopted | HOST-ONLY | None. One coarser LARGE that needs no memory was found on the computer |
| 77 | AUTO grain verified photographically | BLOCKED | No (B-02) |
| 78 | ACROS fine grain preserved | VERIFIED | Yes, the engine is byte-identical |
| 79 | Smooth Skin on natural portraits | UNEXERCISED | Not tested: no permitted portraits |
| 80 | Exposure accuracy | BLOCKED | Still blocked (B-06, B-07) |
| 81 | Noise reduction | BLOCKED | Still blocked (B-02) |
| 82 | Blockers resolved | VERIFIED (emulator) | B-15, B-17 and B-29 |
| 83 | Blockers narrowed | VERIFIED | B-10. B-28's exact fault is also proven on the computer |
| 84 | Blockers added | VERIFIED | B-30, the optical finder, split from B-15; B-31, emulated playback stops at its fifth or sixth visit, on stock too |
| 85 | Unresolved count | VERIFIED | 14 of 31 |
| 86 | Regression inventory | VERIFIED | 4,226 passed, 0 failed, 0 skipped, exit 0. |
| 87 | Loader and supervisor | VERIFIED | **23 passed, exit 0** (`reports/m87-prov/loader-supervisor.log`). M86 had 22. |
| 88 | Unexpected faults or mutations | VERIFIED | None unexplained: 78 handled faults, all in the same tests as M86. No source, test, record or earlier evidence changed. Four test programs were rebuilt where the older check does not look for them (X100T_M87_FINAL_REGRESSION.md) |
| 89 | Seal count and SHA-256 | VERIFIED | In `m87-handover.md` outside the seal: a report cannot hold the hash of a seal that contains it |
| 90 | M88 priorities | DEFERRED | FILM ROLL and FRAMING STYLE toward the default, the movie frame loss, then HALATION and CLARITY memory (X100T_M87_FUTURE_FEATURES.md). M88 was not begun |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

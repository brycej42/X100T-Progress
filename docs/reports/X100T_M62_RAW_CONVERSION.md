# X100T M62: RAW CONVERSION

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-05.

| Part | Status |
|---|---|
| Stock behavior | **verified** in experimental build 4 |
| Added films in the picker | **BLOCKED**: the mod cannot be loaded where the screen works |
| Photographic verification | of stock only |

## 1. Stock behavior (experimental build 4, stock firmware, native input)

Runs `m62-h-rawconv` and `m62-j-rawconv-velvia`. Evidence: `reports/m62-prov/experimental/`.

**Route and controls:**

| Step | Observation |
|---|---|
| Shot | FINE+RAW set through the SHOOTING MENU, full press: DSCF0001.JPG + DSCF0001.RAF (j s08–s11) |
| Route | PLAYBACK, then MENU/OK (playback menu, row 0 RAW CONVERSION), then MENU/OK (j s12–s15; h s15) |
| Rows | REFLECT SHOOTING COND., PUSH/PULL PROCESSING, DYNAMIC RANGE (dimmed, skipped by the cursor), FILM SIMULATION, WHITE BALANCE, WB SHIFT, COLOR, SHARPNESS, HIGHLIGHT TONE, SHADOW TONE, NOISE REDUCTION, COLOR SPACE (h s15, s19) |
| AS SHOT | REFLECT SHOOTING COND. is row 0; the rows open with the shot's values |
| Picker | two DOWNs reach FILM SIMULATION; MENU/OK opens the stock picker (PROVIA/STD, Velvia, ASTIA, CLASSIC CHROME, …); one DOWN selects Velvia; MENU/OK commits (j s16–s20) |
| Q | CREATE: "OK STORE / BACK CANCEL" (j s21–s22) |
| OK | stores a new JPEG (j s23–s24) |
| BACK | leaves the picker without committing (seen in the M62 menus; not separately photographed here) |

**Output** (`reports/m62_tools/fuji_makernote.py`):

| File | Bytes | Size | FilmMode `0x1401` | WB | Color | Sharpness |
|---|---|---|---|---|---|---|
| DSCF0001.JPG (camera JPEG) | 785,139 | 4896×3264 | `0x0` (PROVIA) | `0x0` | `0x0` | `0x3` |
| DSCF0002.JPG (RAW CONVERSION) | 751,964 | 4896×3264 | **`0x200` (Velvia)** | `0x0` | `0x0` | `0x3` |

- **RAW preserved:** DSCF0001.RAF sha `aa67b7ca9c6726838f05d7b9b51318e53c478e79abe003abaff0db7bc3bb0159` after the conversion. The conversion added a JPEG; it did not change the RAF.
- **Hashes:** `reports/m62-prov/experimental/m62-j-rawconv-velvia/files.sha256`.
- **Restart:** a cold boot was not repeated after a conversion. Cold-boot persistence of card files is shown by run e.

**Failed attempts preserved:**
- `m62-g`: a sparse-medium card image cannot be reopened as a raw image. Shot and conversion were therefore done in one session.
- `m62-i`: auto power-off at the STORE screen. OK must follow promptly.

## 2. Approved emulator

| Run | Result |
|---|---|
| `reports/custom-run/m62-r-explore` | FINE+RAW with `--film-scene 1.0`. Playback works (drive-01). The playback menu shows row 0 RAW現像 (drive-03). MENU/OK into it fails: `NativeError: JPEG marker prefix is invalid` |
| `m62-r-rawplay-noscene` | RAW+JPEG playback works |
| `m62-r-jpegplay-scene` | JPEG playback works |

- The refusal is the approved emulator's own JPEG decoder check, reached when stock decodes for the conversion preview.
- It is a recorded limitation. The approved emulator was not modified.

## 3. Added films: blocked

**Needed:**
- the mod's film table in the RAW CONVERSION picker. The reported picker step is +0x11a (a private upstream change; not verified);
- a run that loads our mod where the screen works.

**The experimental emulator has no mod loader.** Porting `power_cycle.boot_install` + `still_effects.install` needs a code-write and translation-cache coherence check. This is the analog of the approved runtime correction `code_buffer_commit`. It is bounded out of M62.

**Upstream RAW CONVERSION film code** (`01fc8f35c5`, `2cdfef9a01`): permission unknown and absent locally. Not used.

**Next:**
1. the experimental mod loader with coherence tests;
2. then our M52 films in the picker;
3. then a per-film comparison of a RAW CONVERSION JPEG against the camera JPEG of the same film.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

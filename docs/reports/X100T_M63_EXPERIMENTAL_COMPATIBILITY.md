# X100T M63: existing mod in experimental build 4

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-05. All results here are **experimental-emulator evidence**: opt-in, not approved, not physical.

- Loader: `X100T_M63_EXPERIMENTAL_LOADER.md`.
- Evidence: `reports/m63-prov/experimental/` (`files.sha256`); runs in `m59-experimental/m60/qual63/`.

## 1. Verified with the sealed image (`812584f4…`)

| Feature | Evidence | Result |
|---|---|---|
| Native tab column, SHOOTING MENU 6 | `m63-g-menu6` s08 | FILM EFFECTS, SAVE CURRENT SETTINGS, FAVORITE RECIPES, CREATIVE EFFECTS. The empty card holds no recipes, so the library action rows do not appear, as designed |
| FILM EFFECTS page | `m63-g-menu6` s09 | GRAIN EFFECT, HALATION EFFECT, COLOR CHROME EFFECT OFF, COLOR CHROME FX BLUE OFF, CLARITY 0, LIGHT LEAKS |
| GRAIN through native input, in the photo | `m63-g-grain` (s13, s14: ROUGHNESS WEAK → STRONG) | DSCF0001 effects off 785,139 bytes; DSCF0002 grain STRONG 5,453,841 bytes; scan data differs |
| Effects off changes nothing | `m63-g-grain` DSCF0001 against M62 stock `m62-j` DSCF0001 | **scan data identical** (`2d81911e…`); whole-file size equal |
| Settings file | `m63-g-grain`, `m63-h-persist` | `FUJIMOD/FXSETS.BIN` (512 bytes, `b3967ce5…`) written by the mod |
| Persistence across power-off and cold boot | `m63-h-persist` | stock power-off (supply off at 2.985 G); `PO`; reinstall (0 mismatches); second shot again grain (5,453,624 bytes, same size as the first); DSCF0001 `b558f2b5…` unchanged after restart; FXSETS.BIN unchanged |
| IMAGE QUALITY with ULTRAFINE | `m63-c-picker` s06–s07 | picker lists FINE, NORMAL, FINE+RAW, NORMAL+RAW, RAW, ULTRAFINE, ULTRAFINE+RAW |
| RAW+JPEG with the mod | `m63-c-picker` s09 (RAW F), SHOT | DSCF0001.JPG 785,139 + DSCF0001.RAF 33,097,216 (the stock sizes) |
| Added films in the shooting picker | `m63-b-wb-added-cbc` s18, `m63-b-wb-cneg` s14 | ETERNA/CINEMA, CLASSIC Neg., ETERNA BLEACH BYPASS, NOSTALGIC NEG, REALA ACE and ACROS (+Ye, +R, +G) with their stock-style icons and descriptions |
| Added film rendering | `m63-b-wb-cneg`, `m63-b-wb-added-cbc` | CLASSIC NEG and ACROS captures; ACROS chroma exactly 0 |
| WB SHIFT | `X100T_M63_WB_SHIFT.md` | responds on PROVIA and CLASSIC NEG |

## 2. Not verified in M63

- **Effects:** HALATION, COLOR CHROME, FX BLUE, CLARITY, LIGHT LEAKS, EXPIRED, FILM BORDERS, DATE STAMP and NEGATIVE were not exercised.
- **Films:** card films, hidden films and stock films other than PROVIA.
- **Settings and recipes:** recipes, favorites, C1–C7 and FILM EFFECTS RESET (the card held no recipes).
- **Formats:** ULTRAFINE output; RAW+JPEG restart with the mod; unchanged RAW sensor data with an effect on.

The loader replays the same plan for all of them, so these are measurement gaps, not known blockers.

## 3. Card budget (M60)

- The experimental card model is the newer FujiMod sparse card (`sd_card` `files {}`). Its RAW runs did not need a separate host budget: M62 and M63 RAW+JPEG wrote 33 MB RAFs.
- The approved `--card-budget 327680` and its 7 tests are unchanged.
- Host memory was not measured separately.

## 4. Intermittent crash: cause established

**Evidence:**
- **M62 `m62-d-matrix`:** the report has no `run_report`, no error and no `seconds`. The process died inside the host's `board.run_report()` at 2.41 G instructions, after every guest step.
- **M63 `m63-b-wb-added`:** died silently mid-session at 3.17 G instructions (step 35, a selector press). The report stops at s33.
- **Experimental build 4 vendors the same Unicorn `code_gen_buffer_handler`** (`crates/emulator-cpu-unicorn/vendor/unicorn/qemu/accel/tcg/translate-all.c`): near the end of the translation cache it requests `size = base_end - base`, still 4 MiB, past the 128 MiB reservation (`TRANSLATION_CACHE_BYTES`). This is the defect the approved runtime correction completes (`X100T_M42_NATIVE_EXCEPTIONS.md`).

**Test:**
- `run.py --code-buffer-commit` loads the approved correction file unchanged (sha `1df1d8e8…`, loaded by path under a private name; nothing of the approved package is imported).
- The same session (`m63-b-wb-added-cbc`) then completed: 6.16 G instructions, 3 JPEGs.
- The correction activated exactly once (fault `0x24dcaef9000`, committed `0x3f7000` bytes to the allocation end).
- `m63-b-wb-cneg` also activated once and completed.

**Classification:**
- **Host emulator fault** (native extension, translation-cache commit), not a guest fault.
- **Fixed for runs that opt into the correction:** every long experimental run should pass `--code-buffer-commit`. Without it the fault stays possible.

## 5. Adoption recommendation

**B. Useful for specific verified capabilities, not suitable as the default.**

**Verified here:**
- native input;
- stock RAW CONVERSION;
- mod loading, native menus, grain, added-film capture, WB shift, persistence.

**Not yet:**
- a full feature qualification;
- golden comparisons;
- a regression suite.

A full qualification milestone needs:
- the §2 matrix;
- an effects-on RAW integrity check;
- the correction made part of the experimental runner by default.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

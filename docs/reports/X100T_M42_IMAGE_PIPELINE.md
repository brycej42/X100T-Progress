# X100T M42: film library and image pipeline (2026-11-28)

Evidence: emulator under stock firmware with our mod, on the approved fork. Nothing hardware-verified. No accuracy claim against the X100VI.

## 1. Film brackets: no change needed

| Requirement | Local implementation (`src/x100t_dev/film_menu.py`) | Check |
|---|---|---|
| Slots | three bracket nodes (settings `0x195`–`0x197`, slots `0xb58bd4`/`d8`/`dc`) | `tests/test_bracket.py` (three slots, three setters storing three words, "not the X70 six-slot layout", survives a power cycle) |
| Bounds | each conversion table's rows 0–13 checked before extension; each picker must hold 11 children and its terminator | refuses otherwise |
| Per-mode selection | stock setters `0x90326c`/`0x9032dc`/`0x90334c` untouched | stock path |
| Recipes | recipe keys exclude `0x195`–`0x197`; recall never touches bracket settings | `mod/x100t_fx_settings.c` watch list |
| Hidden films | the runtime hide feature covers the four film pickers (shooting, Fn, custom, Q). Bracket pickers follow the install-time order only | not exercised for brackets |
| Card films | never placed in bracket pickers or conversions, so no bracket slot outside the three is ever reached | by construction |

## 2. Compatibility tables (`reports/m42_tools/compatibility.py` → `reports/m42-prov/compatibility.json`)

**Structure:** the reader `0x8a1dd4` calls the evaluator `0x8b5aec` with:
- 3 inputs: the words at `+0x0`, `+0x90` and `+0x18` of the caller's record; the last is the candidate film;
- keys `0xa750d4`, rules `0xa752a8`;
- **1 row, 12 columns, 2 header columns.**

These values were decoded from the reader's instructions. The X70 reader passes 4 inputs, 2 rows, 13 columns and 3 header columns.

**Correction 81:** the X100T rules table is 48 bytes (1 × 12 words). M41 recorded 0x68 bytes, the X70 size. The words after it (50, 10, 0, 1) belong to something else.

**Lookup:** modeled on the X70 evaluator's decomp (`0x8b7258`); the X100T evaluator matches it at mnemonic similarity 0.893.
1. Find the film among the 10 film key columns (1, 3, 11, 12, 5, 7, 8, 9, 10, 13: every stock film except PROVIA).
2. For each rule row, the cell replaces the film when the row's header cells match the inputs (`0x7ffffffe` matches anything).
3. Otherwise the film is unchanged.
4. A film without a key column is never changed.

**X100T content:** one rule. When input 0 = 4 and input 1 = 6, every keyed film becomes 0 (PROVIA).

**Inputs:** not identified on the X100T. The X70 decomp's names for the same-shaped record (`continuous_mode` at `+0`) are an inference only. The records' `ui_settings` dump is `ui_input_settings` (`0xca2704`), a different structure. In the recorded runs its first word is 33, not 4.

**Our film installer:**
- `FilmMenu.compatibility` appends each added film as a key column with a copy of the last rule cell, and patches the column count at `0x8a1e00`. Under the rule's condition, added films 14–23 become PROVIA like stock films; otherwise they are unchanged. This matches the stock design, so **no correction is needed**.
- Card films (200–215) have no column, so they are never changed. Whether that matters depends on what the condition is, which is unknown. **No change is justified.**

## 3. Still processing: what is verified

From `X100T_JPEG_SEAM.md`, `X100T_GRAIN_ARM.md` and `X100T_CACHE_STRATEGY.md` (earlier milestones), re-checked here:

| Item | Status |
|---|---|
| Descriptor | the begin slot `0x1cbb5dc` (table `0x1cbb5c0`); request and plane offsets are X70's, reading the X100T primary 4896 × 3264, pitch 9888, source `0x46a0e7c0`, output `0x5f05c080`, capacity 11,985,408, bound 10,786,867. Verified |
| Provenance and ownership | the plane, the small source and the JPEG output all lie in the recording reservation `0x039c4000`–`0x1ff4aa60`. Addresses verified; owners and release inferred |
| Stage order | begin runs before the primary's warp and encoder; the plane hash at begin equals the hash after the shot. Thumbnail (160 × 120) and preview (320 × 240) come from a separate source, so a pass does not reach them. The 1920-wide RAF preview is encoded from the same plane, which is why passes de-duplicate |
| Pixel layout | luma and chroma interleaved, with row padding 96 bytes. Shown by effect, not inferred from the pitch: a test rectangle written by ARM code lands at the exact place in the JPEG, and ARM grain, Color Chrome and FX Blue produce byte-identical JPEGs to host oracles that use that layout. Chroma and padding are never written |
| Cache | stock hands the encoder the uncached alias and does no range maintenance. The MPU table has region 1 at `0x40000000`, non-cacheable (table verified, decode inferred). `uncached_alias` stays **inferred**; nothing here writes through it |
| Sizes | **every one of the 526 recorded captures is 4896 × 3264.** No run used another IMAGE SIZE or aspect, so the plane fields remain L 3:2 only. Not measured in M42: it needs a new menu drive for IMAGE SIZE, which was not built |

## 4. What changes the image (`reports/m42_tools/image_outputs.py` → `reports/m42-prov/image_outputs.json`)

526 recorded runs with a JPEG, grouped by every argument other than film and effect, then decoded and compared. All are 4896 × 3264, EXIF ColorSpace 1 (sRGB).

| Change | Evidence | Mean absolute pixel difference vs PROVIA (0–255) |
|---|---|---|
| Added film ETERNA (14) | `cf-eterna` vs `cf-provia`, same media and drive | 17.23; FilmMode `0xf100` |
| Added film CLASSIC Neg. (15) | `cf-ref15` | 15.05 |
| Added film ACROS (20) | `rec-bad-ref` | 48.09 (monochrome) |
| Stock films | **no controlled pair in the recorded runs.** `f9b-stage0` to `7` are all Velvia; stage 0 differs from stages 1–7 by 4.11 for a reason the arguments do not show | not measured |
| A recipe run differing in six `ui_input_settings` words (`+0x38`–`+0x4c`, unidentified) | `wb-c6` vs `q-dr6` | 2.31 |
| Card film with its card removed | `cf-gone` vs `f-slot` | 0: renders as PROVIA, the intended fallback |
| Grain, Color Chrome, FX Blue as ARM | earlier milestones: JPEGs byte-identical to host oracles; the plane changes | not re-run here |

**Repeatability:** two independent ETERNA runs (`cf-eterna`, `rec-missing-ref`) have identical decoded pixels and the same pre-encode plane. 82 of 89 sets of runs with identical arguments are pixel-identical. Each of the 7 that are not contains runs whose recorded applied state differs (film at the shot, or `ui_input_settings` words), so they are not true repeats. Why `f9b-stage0` to `7` differ is not established.

**Settings-only features:** the recipe library, browser and editor, the card exchange and hiding films change what is stored or listed. Their image effect is that of the film and settings they select, measured above. **Host grain** changes only the host copy, not the camera image.

**Not claimed:** color accuracy, any X100VI equivalence, live-view rendering accuracy, or any size other than L 3:2.

## 5. Route for advanced film processing

- **Highest value, local:** add IMAGE SIZE and aspect drives to the emulator runs, then measure the plane at M, S, 16:9 and 1:1. That makes every still pass size-aware before any new effect lands.
- **Next:** wire an existing ARM pass (grain) to a native menu setting with persistence. The pass, descriptor and seam are verified; the missing parts are the setting and the menu.
- **Deferred:**
  - calibration (needs reference photos we are authorized to use);
  - color-space handling (the X100T's internal space is unmeasured);
  - a private upstream change's tables (not ours to copy).

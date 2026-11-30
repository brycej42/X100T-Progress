# X100T film processing prototype: build report

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-04. **Result: milestone met in the emulator.** ETERNA and four other added recipes run through stock X100T 1.11 processing code on a strict REC board and produce verified parameter changes. This is emulator execution with film selection by test code. It is not camera integration, and JPEG color accuracy is not demonstrated.

## Evidence types

| Label | Meaning |
|---|---|
| Firmware execution | Stock X100T code on the strict emulator with the adapter in emulated RAM |
| Harness | Adapter routines run alone in Jake's `FirmwareHarness`, with stub callees and a fixture context |
| Static | Bytes, ELF and disassembly only |
| Model | Jake's `film_stage` software model |

Still images use borrowed X-E2 sensor and still device models (`capture=2`). JPEGs show parameters taking effect, not X100T color.

## Design

`mod/x100t_film_processing.c` is a separate X100T adapter. It follows the processing logic of Jake's `lib/films/film_sims.c` and has no menu, picker, compatibility, availability or catalog code.

The native film value never leaves the stock range. The test selects Velvia through the native menu, and the adapter processes that value as the recipe named in its state block. No stock table is extended, so the menu descriptor check is neither reached nor bypassed. No tracked file changed.

Recipes are the exact output of Jake's `generate.py`, run for the X70 target. They are not refitted for X100T.

Left out of the adapter: AUTO completion records, card films, the recipe refresh path, movie selection, live override and the `prepare_recipe_context` automatic-color capture.

## Hook verification (static, then firmware execution)

`src/x100t_dev/hook_verify.py`, output `reports/film-processing/hook-verification.json`.

**Correction:** my previous report said 11 of 12 processing hooks were located. All 12 `HOOK_BL` sites are located. The unlocated item was `ui_special_record_mode_setting_count`, a `HOOK_WORD` that sets the picker count, so it is a menu item and is not needed here.

| Hook | X100T routine | Site offset | Stock callee | Routine / callee words equal | Recipe path run |
|---|---|---|---|---|---|
| translate | `0x10a4338` | `+0xc` | `0x10a3cc0` | 5 / 65 | Yes |
| translate_filter | `0x10a3e14` | `+0xc` | `0x10a3dd8` | 5 / 15 | Yes |
| matrix | `0x109a524` | `+0x80` | `0x109a410` | 232 / 69 | Yes |
| chroma_still | `0x1095d40` | `+0xb8` | `0x1095b5c` | 266 / 38 | Yes |
| chroma_live | `0x1098a7c` | `+0xc8` | `0x1095b5c` | 346 / 38 | Yes |
| gain_a | `0x109c594` | `+0x110` | `0x109c0fc` | 335 / 64 | Yes |
| gain_b | `0x109c594` | `+0x14c` | `0x109c0fc` | 335 / 64 | **No** |
| bands_serialize | `0x1092c04` | `+0x270` | `0x10967d4` | 384 / 129 | Yes |
| bands_paired | `0x109925c` | `+0x14` | `0x10967d4` | 46 / 129 | Yes |
| tone_forward | `0x1098600` | `+0x14` | `0x109a8f8` | 8 / 237 | Yes |
| tone_parts | `0x109acac` | `+0x24` | `0x109a8f8` | 90 / 237 | Yes |
| metadata | `0x11c4f90` | `+0xc` | `0x11c4e70` | 10 / 72 | Yes |

Word comparison ignores BL targets, branch targets and MOVW/MOVT immediates. Everything else, including the structure offsets used in loads and stores, is equal, which supports the `+0x104`, `+0x108`, `+0xe8`, `+0xec`, `+0x114`, `+0x50c` and band layouts. Signatures are inferred from that code and confirmed by the harness and execution results, not by any source.

Caller counts differ for four routines: `scan_set_option_108` (X70 5, X100T 4), `scan_set_option_114` (4, 3), `scan_compute_signed_coefficients` (2, 1) and `scan_forward_configuration_parts` (2, 1). The missing callers were not identified.

**gain_b:** it fires during capture, but its context has `+0x114 == 0`, so no recipe applies. `film_export_value` matters only for recipes with a `gain_source`; of the six, only Neutral has one.

## Clang validation

Compiler: clang 23.1.4 and ld.lld, ARMv7 ARM state, soft float, `-O1`. The adapter is 2,792 bytes at `0x4d0000`.

| Check | Type | Result |
|---|---|---|
| ELF32 ARM, EABI5, soft float, no dynamic or GOT sections | Static | Pass |
| Relocations limited to `R_ARM_CALL`, `JUMP24`, `MOVW_ABS_NC`, `MOVT_ABS` | Static | Pass |
| Undefined names are exactly the eight stock callees | Static | Pass |
| All text decodes as ARM; no VFP, NEON, system, exclusive, `blx` or `ldrd`/`strd` | Static | Pass |
| Branches stay in text or reach a located stock routine | Static | Pass |
| No writable data outside the state block | Static | Pass |
| Struct offsets, five-argument call, 8-byte stack at calls, r4–r10 preserved | Harness | Pass |
| Recipe output, stock pass-through, unity gain | Harness | Pass |

This shows compatibility with the code paths exercised. It is not equivalence with GCC 4.6.4: no reference compiler was available, so no byte or behavior comparison against it exists. Register preservation was tested on the matrix and chroma entries only.

## PROVIA against ETERNA (firmware execution)

Full tables are in `X100T_FILM_REGISTER_COMPARISON.md`.

- 28 words changed: 6 matrix, 14 curve, 2 chroma, 6 luma band. The gain table did not change, as expected for `gain_source` 0.
- All 30 words predicted from the recipe through Jake's encoder match the shadow. No word changed outside that prediction.
- All 85 words uploaded to the FFF19000 bank equal the shadow, all from stock PC `0x97e034`.
- Native state stayed UI 3 / system 1 / fsim 3. MakerNote FilmMode is the private value `0xf100`.

## Rendering model (model)

On identical synthetic input, `film_stage.render` responds to the words. Every colored patch has lower chroma under ETERNA than PROVIA, gray stays neutral, and rendering firmware words equals rendering words rebuilt from the recipe. The emulated JPEGs moved in the same direction for the patch inspected, but the still path shares this code lineage, so that is not independent evidence.

## Regression (firmware execution)

| Check | Result |
|---|---|
| Adapter installed, nothing selected, vs stock | Shadow, uploads and pixels identical; 0 recipe hits |
| Control: Velvia mapped to PROVIA | Words and pixels equal PROVIA |
| All 11 stock films with adapter vs earlier stock runs | Words, uploads and pixels identical; 0 recipe hits |
| Region code after capture | Intact in every run |
| Unknown hook callers | None |

JPEG bytes can differ where pixels match. In the cases inspected the differences were the EXIF timestamp, by one second, and for the control the FilmMode tag. Regression therefore compares decoded pixels.

## Other films (firmware execution)

| Film | Words changed | Model / upload mismatches | Same interface | Limits from Jake's generator |
|---|---|---|---|---|
| Classic Negative | 29 | 0 / 0 | Yes | X70 calibration |
| Bleach Bypass | 28 | 0 / 0 | Yes | Approximate |
| Nostalgic Negative | 28 | 0 / 0 | Yes | Approximate |
| REALA ACE | 28 | 0 / 0 | Yes | Approximate; no selective color |
| Neutral | 38 | 0 / 0 | Yes, plus unity gain table | Not requested; its JPEG is very dark, unexplained |

All reuse the interface without code changes. That proves parameter delivery, not that they look like their X100VI originals.

## Tests

- `tests/test_film_processing.py`, `test_clang_output.py`, `test_clang_abi_harness.py`: 48 passed. Whole workspace suite: 164 passed.
- Current recorded runs are in `reports/film-processing/final2`, on one build checked by hash. See `X100T_FILM_MENU_REPORT.md` for later results, which resolve blockers 1, 4 and 5 below.

## Remaining blockers

1. **Native selection.** Added films cannot be picked in the menu. That needs the 44-byte menu port and the 13 unlocated data symbols.
2. **Color truth.** No X100T reference images, and the sensor and still models are borrowed. The direct versus relative matrix question from `X100VI_FILM_REFERENCE.md` is still open; these recipes are used directly.
3. **Recipes are X70-fitted.** Jake's calibration targets X70. Nothing shows the same numbers suit X100T.
4. **gain_b recipe path** is not exercised. Its context needs identifying.
5. **Neutral's dark JPEG** is not understood. It may be correct for unity gain or may show a still path problem.
6. **Features left out** of the adapter: AUTO records, card films, recipe refresh, movie, live override.
7. **Live view** does not show film in the emulator. Live words were checked, but no live image was rendered by stock paths.
8. **Toolchain.** No GCC 4.6.4 comparison.
9. **Memory.** NO SAFE REGION VERIFIED stands. The adapter stayed intact in these emulated runs, which says nothing about a camera.
10. **Runtime install.** The adapter is installed at REC on a running board, not at boot. Early-boot film state is untested, and uncached aliasing was not modeled.

## Files

Source: `mod/`, `src/x100t_dev/hook_verify.py`, `film_processing_mod.py`, `film_processing_run.py`, `film_processing_compare.py`, `film_processing_report.py`.

Outputs: `reports/film-processing/`. Nothing there is installable: no firmware image, patched unit, loader or card file. `build/emulated-ram-region.bin` is used only by `Adapter.install`.

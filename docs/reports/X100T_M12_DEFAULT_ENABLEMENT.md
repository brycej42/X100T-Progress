# X100T milestone 12: sixteen-film default enablement

*FujiMod, its card film rules, custom-icon method and native recipes by Jake Teton-Landis; Grain and Color Chrome by Taylor Chapman; imaging research by Christopher Rudmin and MariMul. X100T research, testing, validation and development by Bryce Joles.*

2026-11-11. Emulator only. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION.** No installable firmware was produced; nothing was committed or pushed.

## Approval

Gate 4 passed on human visual approval: Bryce Joles reviewed the Q-menu comparison and approved the 3 × 5 block numerals for slots 5–16, including 5/6, 8/9 and 15/16, with slots 1–4 keeping their original icons. All 20 gates pass (`X100T_M12_SIXTEEN_FILM_RELEASE_GATES.md`).

## Change

| File | Change |
|---|---|
| `src/x100t_dev/film_assets.py` | `CARD_COUNT` default 4 → 16 |
| `mod/x100t_film_processing.h` | `FILM_CARDS` default 4 → 16 |
| `src/x100t_dev/film_processing_mod.py` | Default build `reports/film-processing/build` holds sixteen; other capacities build to `build-cardsN`; `build()` now applies `FILM_CARDS` by default |
| `tests/test_film_display_recipes.py` | Expects 16 |
| `reports/film-processing/build-cards4` | Copy of the previous default build, kept for the four-film experiment |

## Code size (MEASURED HOST RESULT)

| Image | Four card films (before) | Sixteen (default now) |
|---|---|---|
| Film adapter (region `0x4d0000`) | 4,028 bytes, `3196e658…` | **5,420 bytes**, `f53c8791…` (+1,392) |
| Effects mod image | 270,016 bytes | **270,048 bytes** (+32; split by section not measured) of 327,680; 57,632 free |

The rebuilt default adapter is byte-identical to the qualified sixteen-film build (`build-cards16`), and `X100T_FILM_CARDS=4` still rebuilds the old default byte for byte.

## Post-enablement regression (VERIFIED THROUGH EMULATION, default build, no environment override)

| Check | Runs | Result |
|---|---|---|
| Full suite | `reports/pytest-m12-default-final.log` | **1,320 passed, 0 failed, 0 skipped** (170.69 s); smoke 1,258 → 1,264 passed |
| 16-film selection, seven surfaces | `reports/m12-icons/surfaces-default` (1 boot, 16 restores) | Films 24–39 chosen and read back; 16 of 16 distinct on 7 surfaces; all 128 panels pixel-identical to the qualification renders |
| C1–C7 save and cold-boot recall | `l-save-d` → `l-boot-d` | C1=24, C2=29, C3=39, C4=0, C5=14, C6=39, C7=27; every step equals the qualification run; shot 0 px against `cf-203` |
| Card-film fallback and restore | `l-gone-d` → `l-back-d` | Missing 205/215 → Provia, recipe skipped; restored files return 29/39; shots 0 px |
| Corrupt, replaced, duplicate, reload | `l-corrupt-d`, `l-replaced-d`, `l-bad2-d`, `l-reload-d` | Same values as qualification; 5 shots 0 px |
| Recipes | C6/C7 in `l-boot-d`, `l-gone-d`, `l-back-d` | Applied, skipped when the film is missing, applied again |
| JPEG rendering | `fx-all-d3`, `fx-none-d3` | All 6 JPEGs and image planes **byte-identical** to the qualification runs; effects pass costs identical (680 / 649 / 648.5 M instructions) |
| JPEG, four against sixteen | `fx-*-c4` against `fx-*-d2` (unlit scene) | Byte-identical |

Comparison: `reports/m12_default_compare.py` → `reports/m12-default/compare.json`. New replays: 6 in `tests/test_m12_records.py`, including a negative control.

The 56 fresh-boot tests in the suite boot stock firmware without the adapter, so the suite checks the new default through static, host and replay tests; the runs above are its functional check. Lifecycle and surface runs are checkpoint-restored execution, as in qualification.

## Launch errors corrected during this check

- `fx-*-d` omitted `--media` and `--lamps`: a different scene, so every pixel differed. Not a regression; kept as the record.
- `fx-*-d2` restored the media but not `--lamps`: still a different scene. Its four-film control (`fx-*-c4`) proved the card count changes nothing.
- `fx-*-d3` used the exact qualification command: byte-identical.

## Known emulator crash: unresolved

The uninterrupted host crash is **not fixed** and not affected by this change. The settle-only controls still crash (`sa0`, `sa3`, exit 139; replay tests require it). Checkpoint restores contain it during testing only; they are not a fix (`X100T_M12_HOST_CRASH_INVESTIGATION.md`).

# X100T M76: memory optimization

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Emulator only.

**Status: the mod image is 8,640 bytes smaller, and photographic code and recipe behavior are unchanged.**
- M75 image (plan-size5): 311,652 bytes, 16,028 bytes of headroom under the 327,680-byte budget.
- M76 image: 303,012 bytes, 24,668 bytes of headroom.
- The target was 4-8 KiB; the saving is 8.4 KiB.

## Change

The four menu, storage and recipe-management sources (`x100t_fx_recipes.c`, `x100t_fx_settings.c`, `x100t_fx_profiles.c`, `x100t_fx_directory.c`) are built with `-Oz` instead of `-Os` (`src/x100t_dev/still_effects.py`, `SIZE_OPTIMIZED`). Nothing else changed:
- every other source keeps `-O2`;
- the still pass, effects, clarity, Taylor's engines and the shape code keep `-O2`.

`-Oz` was measured for each source at each level (`reports/m76_tools/opt_levels.py`, output `reports/m76-prov/memory/opt-levels.json`). Code bytes (`.text`) of the four sources:

| Source | -O2 | -Os (M75) | -Oz (M76) |
|---|---|---|---|
| x100t_fx_recipes.c | 64,720 | 38,356 | 31,324 |
| x100t_fx_settings.c | 12,164 | 8,100 | 7,476 |
| x100t_fx_directory.c | 3,944 | 2,888 | 2,508 |
| x100t_fx_profiles.c | 3,852 | 2,228 | 1,560 |

Built image sections, plan-oz (`reports/m76-prov/memory/memory-plan-oz.json`):

| Section | Bytes |
|---|---|
| .text | 103,724 |
| .data | 32 |
| .bss | 199,236 |
| Image | 303,012 (sha256 279afe73…ef6b9) |

`.bss` is unchanged; it is in the image because objcopy loads it.

## Photographic code unchanged

Compared with M75's build 13632:
- every photographic object is byte-identical: chrome, grain, halation, record memory, film sources, every mod effect, `still_effects`, `still_entry` and `shape`;
- only the four menu objects differ.

## Behavior unchanged

The same native key sequences were run on plan-oz and on plan-size5 (`reports/m76_tools/runs.py`, groups `menu6` and `ops`; comparison `reports/m76_tools/pair_compare.py`, output `reports/m76-prov/memory/ops-compare.json`).

**SHOOTING MENU 6 walk.** All 41 screenshots are identical.

**Recipe operations:**

| Operation | Files compared | Differences |
|---|---|---|
| apply recipe 1 | 27 | none |
| SAVE CURRENT SETTINGS | 41 | none |
| DUPLICATE | 42 | none |
| DELETE | 45 | none |
| UPDATE | 75 | `s68.png` (live view after the shot), `DSCF0001.JPG` |
| COMPARE WITH CURRENT | 67 | none |

The UPDATE JPEG differs only in its Exif DateTime: 09:11:00 against 09:10:59. Its pixels, recipe files and FXSETS.BIN are identical. The `-Oz` menu code takes more emulated time, so the shot lands one second later. This runtime cost is recorded; it is not a behavior change.

## Not done

- No further reductions were attempted in `.bss`.
- Taylor's tables and buffers are protected source.
- The chrome `tables` (50,372 bytes) are photographic precision.

Neither may be reduced under the M76 rules.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

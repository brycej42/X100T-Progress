# X100T ISO emulator validation

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-06. X100T 1.11, `FPUPDATE.DAT` SHA-256 `8c84b29e…f3dd3d`. **Everything here is stock code under emulation, or host tests. No physical result exists.**

Evidence: `reports/custom-run/iso.json`, `iso-compare.txt`, and `reports/iso-trace/`. Scripts: `reports/iso_batch2.py` to `iso_batch4.py`, `iso_compare.py`, `iso_mmio.py`, `iso_exif.py`.

## What each kind of evidence can show

| Layer | Used here | Can it detect a wrong ISO? |
|---|---|---|
| Profile code and live word | Read from stock's store and `0xca2788` | Yes |
| Menu panel | Decoded images compared, ISO page after recall | Yes |
| EXIF ISO | From the recorded JPEG | Yes: 200 and 1600 read correctly |
| Imaging registers | Every register written through a shot | Yes: 47 of 7,851 differ between ISO 200 and 1600 on unmodified stock |
| JPEG pixels | Decoded, same frame | **No, for most values**: ISO 200 against 1600 is 0 differing values. It does detect L(100), DR and film |
| Physical noise, gain, exposure | None | Untested |

Pixel equality on its own proves nothing about ISO here. Shutter stays 4.0 s and aperture f/2.0 at every ISO, so the emulator does not close the metering loop either.

## Stock reference

Stock's own menus, plain card, no recipe. Rows: stock's menu routine `0x10857a0`, where 2 is disabled. These `i-s` runs used the build with row diagnostics and contain no recipe.

| ISO | Code | Live | EXIF | DR200 row | DR400 row |
|---|---|---|---|---|---|
| L(100) | 10 | 8 | 100 | Disabled | Disabled |
| 200 | 11 | 10 | 200 | Disabled | Disabled |
| 250 | 12 | 11 | 250 | Disabled | Disabled |
| 320 | 13 | 12 | 320 | Disabled | Disabled |
| 400 | 14 | 13 | 400 | Allowed | Disabled |
| 500 | 15 | 14 | 500 | Allowed | Disabled |
| 640 | 16 | 15 | 640 | Allowed | Disabled |
| 800 | 17 | 16 | 800 | Allowed | Allowed |
| 1600 | 20 | 19 | 1600 | Allowed | Allowed |

Rows at 2000 and above were not read: the row diagnostic is out of the normal build. See the trace document for effective DR by ISO up to 6400.

## Recipe against stock

Fresh boots on the final build. "Pixels" and "Panel" count differing values against the stock run. A recipe reaches its slot through every slot before it, so these also cover preview order.

| Case | Recipe | Result | Code, live, DR, EXIF equal | Pixels | Panel |
|---|---|---|---|---|---|
| `k-r1` | 200, DR100 | Complete | Yes | 0 | 0 |
| `k-r2` | 200, DR400 | DR refused, as disabled in stock's menu | Yes, against ISO 200 | 0 | 0 |
| `k-r3` | 1600, DR200 | Complete | Yes | 0 | 0 |
| `k-r4` | 1600, DR400 | Complete | Yes | 0 | 0 |
| `k-r5` | 400, DR200 | Complete | Yes | 0 | 0 |
| `k-r6` | 800, DR400 | Complete | Yes | 0 | 0 |
| `k-r7` | 500, DR400 | DR refused | Yes, against ISO 500 | 0 | 0 |
| `k-e1` | L(100) | Complete | Yes | 0 | 0 |
| `t-r2000` | 2000 | Complete | Yes | 0 | Not captured |
| `h-r6` | 6400 | Complete | Yes, without EXIF | Blocked | 0 |
| `k-e5` | 6400, DR400 | Complete | Yes, without EXIF | Blocked | 0 |
| `h-e2` to `h-e4` | H(12800), H(25600), H(51200) | Complete | Yes, without EXIF | Blocked | 0 |
| `h-e6` | H(12800), DR200 | DR refused | Yes, against H(12800) | Blocked | 0 |
| `t-r2500` to `t-r5000` | 2500 to 5000 | Complete | Yes, without EXIF | Blocked | Not captured |

Prior-slot dependency is gone: every slot in these runs holds ISO 200, and DR200 and DR400 apply when the recipe supplies the ISO.

### Blocked shots

At ISO 2500 and above, the shot stops at `unmodeled MMIO write4 at 0xfff30004, CPU0 PC=0x938064 value=0x3fff0000`. ISO 2000 passes. Stock and recipe stop at the same address with the same value, confirmed for 2500, 3200, 4000, 5000 and 6400 with DR400. The register is in the still ISP block, written by routine `0x93802c`. It is left unmodeled on purpose: a model would be an invented hardware response. **JPEG output is BLOCKED at those values, and state and menu are the only evidence there.**

## Imaging registers

Every register written through one shot.

| Comparison | Registers | Different value sets |
|---|---|---|
| Unmodified stock, ISO 200 against ISO 1600 | 7,851 | 47, in `0xfff19`, `0xfff28`, `0xfff30`, `0xfff44`, `0xfff50`, `0xfff7a`, `0xfffb3` |
| Stock's menu against recipe, ISO 1600, DR200 | 7,851 | 6 |
| Stock's menu against recipe, ISO 200 | 7,851 | The same 6 |

The six are `0xfff50008`, `0xfff50020`, `0xfff6e02c`, `0xfffb3084`, `0xfffb3104`, `0xfffb3148`. None is in `0xfff19`, `0xfff28`, `0xfff30` or `0xfff44`. `0xfff50020` carries ASCII from file names, including `JSN `: the two cards hold different files. Inferred: all six are storage or transfer traffic. Each register's list keeps its lowest 64 values, so a register with more distinct values is compared only on those.

Verified: ISO reaches the imaging configuration under emulation, and recipe and menu write the same values there. Unknown: what those registers do to a real sensor.

## Lifetime

| Scenario | Run | Result |
|---|---|---|
| C1 to C7 each recalled | `k-r1` to `k-r7` | All as above |
| C1, C3, C1 | `m-131` | 0 against C1 |
| C3, C1, C3 | `m-313` | 0 against C3 |
| Cancel a pending recall | `m-cancel` | 0 against no recall; code, live and film restored |
| Q selection | `m-quick` | 0 against SELECT |
| Q preview, then back to BASE | `m-qbase` | ISO 200 and original film restored by stock |
| Q preview, then BACK | `m-qback` | Preview kept, as stock's Q does |
| Cold boot after commit | `m-cold1`, `m-cold2` | ISO 1600, DR400 persisted; 0 against the recall and against each other |
| Recall after cold boot | `m-cold-recall` | 0 against the same recall without a reboot |
| Recipe removed | `m-gone` | Stock slot; 0 against the stock run |
| Recipe removed, no recall | `m-gone-keep` | Committed ISO 1600 and DR400 stay |
| Recipe corrupt | `m-corrupt` | Refused; 0 against stock |
| Card removed | `m-nocard` | Stock slot values in state. No shot without a card |
| Card restored | `m-restored` | 0 against the recall. A boot with the card, not a live insertion |
| Native ISO change, then keep | `m-native-keep` | ISO 400 stands; stored DR 3, effective 2, stock's step-down |
| Native ISO change, then recall | `m-native` | Recipe applies again |
| ISO recipe invalidates slot's DR | `m-invalid` | Stored 3, effective 1; 0 against the same change in stock's menu |
| EDIT/SAVE after recall | `m-saved` | Code 20, DR 3 in the stock slot; 0 against recipe |
| Repeat boots | `krep1` to `krep3` | Byte-identical JPEGs, hash `4ebb610369f9d105` |

Stock slots hold ISO independently, proved by code and by `w-slot6`, which shows ISO 1600 in the stock menu after recalling a saved slot.

## Status

`k-alone1`, manual ISO alone: complete. `k-alone2`, with `stock_choices`: applied, partial. Superseded 2026-11-10: that file's `stock_choices` is `{}`, which now requests nothing and no longer marks a recipe partial (`X100T_STOCK_CHOICES_RECIPE_CONTRACT.md`). `k-e7`, ISO −1: partial, ISO unchanged. `k-r2`: requested `0x3`, accepted `0x1`, incomplete. After a cancel, the result words still show the last preview: they report recalls, not what stayed.

## Regressions on the final build

Each reopened the menu after the recall.

| Check | Result |
|---|---|
| Daylight and shift, Kelvin and shift, Shade against stock's screens | 0, 0, 0 |
| DR200 and DR400 with ISO in the slot | 0, 0 |
| DR refused at ISO 200 | Reads DR100 |
| Tone recipe against stock's menus | 0 |
| Color on Monochrome, Color on ACROS | Held at 0, Shadow applied |
| White balance recipe cancel | 0 |

## Controls

| Control | Differing values |
|---|---|
| L(100) against 200 | 35,814,386 |
| DR200 against DR400 at ISO 1600 | 37,478,649 |
| DR100 against DR200 at ISO 1600 | 36,865,195 |
| ISO 200 against 1600 | **0**, which is why state, EXIF and registers carry the proof |

## A failure found and fixed

During this work the UI froze after some recalls: MENU, Q, playback and half-press did nothing, though shots ran. Bisecting builds showed the cause: my test readback called stock's menu state routine from the settings tick, and the recall called it too. Removing either stopped the freeze. The tick call is now compiled only with `FX_DR_ROW_DIAGNOSTICS`, and `tests/test_iso_recipe.py` checks that. The exact mechanism in `0x10857a0` is UNKNOWN. It was introduced in this milestone and was never in an earlier build. A theory that store writes caused it was tested and rejected. Recall still uses stock's batched writes, since they match the copy routine.

Earlier milestones never reopened a menu after a recall, so "the menu still works afterward" had no coverage until now. The regressions above add it.

Invalid evidence, kept but not used: `menu-a`, `sweep-a`, `sweep-b`, `dr-a`, `dr-b`, whose tracer ring ran past `0x600000`, and `trace-c`, `sweep-c`, `dr-c`, which raced on one build folder. All `i-r`, `l-` and `rep` runs predate the fix.

## Limits

- P mode only, one scene, one frame per run.
- ISO 2500 and above have no JPEG evidence.
- Metering, sensor gain, noise and noise reduction pixels are not modeled.
- Whether RAW quality disables extended rows was not run.
- Hot card insertion was not run.
- `i-s` references predate the batched writes. They contain no recipe, so those writes are not on their path.
- Maker note DR fields did not distinguish DR200 from DR400 as parsed, so EXIF is used for ISO only.

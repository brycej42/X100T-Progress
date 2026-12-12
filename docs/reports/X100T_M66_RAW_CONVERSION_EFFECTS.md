# X100T M66: mod effects in RAW CONVERSION

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-06. Track A. **Status: implemented. Experimental-emulator verified: 4 of 4 runs on the final plan, the same results as on plan-a3. Not camera verified.**
- The approved emulator refuses the RAW CONVERSION screen (M62), so this is experimental-emulator evidence only.

## 1. What changed

Before M66, the still pass never ran on a RAW CONVERSION. Across a conversion, `x100t_fx` RUNS stayed 1 while STARTS went from 5 to 8 (run `m66-e-beginlog`). A converted JPEG therefore carried none of the mod's effects.

Now a conversion gets exactly one pass, with the live settings, on the developed film.

| Step | Where | What |
|---|---|---|
| Mark | `x100t_raw_develop_entry` (`mod/x100t_still_entry.S`) → `x100t_fx_conversion_developing()` | stock's conversion development is about to start: `conversion.pending`; `x100t_fx_raw[22]` counts it |
| Arm | `x100t_fx_start` | only the begin with kind 1 and request + 0xc0 == 0 (packet zero) arms, and only while pending. A conversion issues three begins (`m66-e-beginlog`): (0, 1, 160), (2, 0, 320) and the main one |
| Pass | `x100t_fx_begin`, converting branch | source plane at request + 0xa8; width at + 0xa0 and height at + 0xa4; dense pitch width × 2 (9,792; row 1600 correlation 0.9999 in `m66-e-begindump`); Y Y Cb Cr as the shot path. The film is the developed film (0x1927064 = 0x1926898 + 0x7cc), not the shooting film |
| Count | `x100t_fx_raw[23]` | low half: conversion passes; high half: conversions skipped for size |

## 2. Effects in a conversion

| Effect | In a conversion | Reason |
|---|---|---|
| GRAIN EFFECT | applied, live values; **checked** (`m66-e-grain`) | the same engine as the shot |
| COLOR CHROME, HALATION, CLARITY, LIGHT LEAKS, FILM BORDERS, NEGATIVE | applied by the same pass, live values; **not checked one by one in a conversion** | the same engines and pass as the shot |
| MONOCHROMATIC COLOR | applied when the **developed** film is monochrome | a color shot converted to ACROS is toned; a color conversion is not |
| DATE STAMP | **not applied** | its time would be the conversion's, not the capture's. The capture time from EXIF is not wired to the stamp |
| ULTRAFINE | not applied | it sets the shot's JPEG quantizers on stock's FINE encode; conversion encodes at stock's chosen quality |
| Repeat and burst guards | skipped when converting | a conversion is one frame by construction |

**Size:** only L 3:2 (4896 × 3264) conversions get a pass. Other sizes are counted as skipped (`x100t_fx_raw[23]` high half) and left stock. Their plane geometry was not traced, and no extra full-resolution buffer is allocated.

**FujiMod's per-conversion effect rows** in the RAW CONVERSION menu are not implemented. A conversion uses the live settings.

## 3. Single execution

Each conversion must add exactly one pass. The checks require all of these, per stage (before any conversion, then after each):
- `x100t_fx` RUNS = 1 + conversions;
- conversions marked = passes = conversions;
- none skipped.

## 4. Evidence

Experimental build 4 with the mod replayed from the install plan (`experimental/m63_loader/run.py`):
- `reports/m66_tools/conv_effects.py`;
- the card carries a format 3 `FUJIMOD/FXSETS.BIN` (`--card-file`) with the effect under test live from boot;
- reference scene `film-scene.bmp`, FINE+RAW PROVIA shot.

| Run | Sequence | Result (plan-a3, `checks/conv-effects.json`) |
|---|---|---|
| m66-e-grain | grain STRONG LARGE; shot; ETERNA conversion; the same RAF to ETERNA again | passes 0→1→2, RUNS 1→2→3; conversion differs from plain ETERNA; grain energy 0.037 → 1.221 and 1.221; second conversion differs from the first (new seed) |
| m66-e-mono | MONOCHROMATIC COLOR WC +5 MG −3, PROVIA; ACROS conversion; then ETERNA | ACROS toned (chroma 0 → 7.853); ETERNA pixel-identical to M66's plain ETERNA conversion; single execution |
| m66-e-stamp | DATE STAMP on; shot; ETERNA conversion | shot stamped; conversion pixel-identical to plain ETERNA; one pass |
| m66-e-off | every effect off, file present | conversion pixel-identical to plain ETERNA; one pass ran |

All 4 pass on plan-a3. They pass again on plan-final (`qual66f`, `checks/conv-effects-final.json`) with identical results, field for field.

**Earlier passes, kept under their own names:**
- `-pass1` pressed LEFT onto the converted JPEG, which has no RAW CONVERSION, so OK opened ERASE.
- `-pass2` saved between conversions, and the emulated supply turned off on the next step.
- `m66-e-mono-pass3`: the toned ACROS conversion was still processing when develop()'s OK arrived. That OK was lost, every later key landed one screen early, and the run ended in CROP. The rerun stores with one more OK.
- The first checker compared every RAW peek, repeats included, with one value per stage. It now pairs each FX peek with the RAW peek after it.

## 5. Limits

- Experimental emulator only (the approved emulator refuses the screen).
- L 3:2 only.
- No DATE STAMP or ULTRAFINE in conversions.
- No per-conversion effect rows.
- No camera execution.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

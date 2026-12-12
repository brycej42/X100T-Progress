# X100T M67 — each mod effect in RAW CONVERSION

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track A of M67. Emulator only (experimental runner, build 4, mod replayed from `reports/m66-prov/plan-final`, whose
conversion pass M67 does not change); no camera. Tool: `reports/m67_tools/conv_matrix.py` (steps, check). Runs:
`m59-experimental/m60/qual67m/`. Check output: `reports/m67-prov/checks/conv-matrix.json`.

## Method

Each run boots a card with the films fixture and a format 3 `FUJIMOD/FXSETS.BIN` whose current set holds only the
effect under test, live from boot (M66 `conv_effects.fxsets`). It shoots FINE+RAW PROVIA of the runner's reference
picture, opens RAW CONVERSION from playback, picks ETERNA (MONOCHROMATIC COLOR: ACROS) and develops. For
deterministic effects a second run shoots the developed film directly with the same settings; a conversion's pass must
give the pixels that shot gets (M66 established that a plain conversion equals the shot of its film).

Checks for each conversion:

* no error, or the emulated stock auto power-off recorded on a flagged save;
* single execution: one conversion marked, one pass, RUNS 1 → 2, none skipped;
* the RAF unchanged: one size on the card at every step, and its CFA data (RAF header offsets 100/104) byte-equal to
  the plain reference RAF (`qual66f/m66-a-conv-14`). The whole file is not expected to match: the RAF's embedded
  preview carries the shot's live effects;
* a 4896 × 3264 JPEG;
* differs from the plain ETERNA conversion (DATE STAMP and OFF: equal);
* equal to the shot of the film where one exists.

## Results (5 of 13 pass)

| effect | values | outcome | evidence |
|---|---|---|---|
| GRAIN EFFECT | STRONG LARGE | **applied** | mean |Δ| 1.25 vs plain, 58 % of pixels changed; single execution; RAF unchanged |
| LIGHT LEAKS | index 2 | **applied** | mean |Δ| 0.19, 4 % changed |
| FILM BORDERS | ON | **applied** | mean |Δ| 35.5. It equals the shot of ETERNA inside a 300-pixel edge band; the edge print differs because FILM BORDERS prints the frame number (2 for the converted file, 1 for the shot) and lays its sprockets out from it (`reports/m67-prov/checks/m67-borders-diff.png`) |
| DATE STAMP | ON | **not applied, as designed** | pixel-equal to the plain conversion; no capture date is wired into a conversion (M66) |
| OFF | none | **equal to plain** | control |
| HALATION | strength 2 | **partial: not applied in a conversion** | x100t_fx word 37 (lease skips) rises 0 → 1 in the conversion: the pass found the lease unusable and returned untouched. On the shot the lease was taken (word 35 = 1) but 0 pixels were lit (word 29): the reference picture has no highlights |
| COLOR CHROME EFFECT | STRONG | **partial: no pixel to change** | 0 chrome pairs (word 10) on the shot and on the conversion; the reference picture is a near-neutral grey field, so the run proves neither application nor absence |
| COLOR CHROME FX BLUE | STRONG | **partial: no pixel to change** | as COLOR CHROME |
| CLARITY | +3 | **partial: not applied in the conversion** | the converted JPEG was written and is pixel-equal to plain, while the shot of the film differs; the run ended in the stock auto power-off before the second counter read, so its lease counters are not known. CLARITY shares HALATION's lease path, which suggests the same cause; not established |
| LIGHT LEAKS EXPIRED | ON | **partial: not written** | the conversion was not on the card when the emulated camera powered off |
| NEGATIVE | ON | **partial: not written** | as EXPIRED |
| MONOCHROMATIC COLOR | WC +5 MG −3 on ACROS | **partial: not written** | as EXPIRED |
| combined | every effect above | **partial: not written** | as EXPIRED |

The RAF was unchanged in all 13 runs. No run showed a second pass or a skipped geometry.

## The heavy passes and stock auto power-off

Three passes were run:

* **Pass 1** (`NAME-pass1`): no extra waits. NEGATIVE's and the combined shot pass were still running when the
  playback keys came, so those keys were lost. CLARITY lost a key and ended on CROP. EXPIRED's and MONOCHROMATIC
  COLOR's conversions passed (RUNS 2) but were not yet written when SAVE came.
* **Pass 2** (`NAME-pass2`): waits after the shot and after development. The emulated camera powered off during the
  wait (NativeError: supply off: power hold FFF88084 bit 0 released for 100000 ticks), before SAVE.
* **Pass 3** (the kept result): the same waits, plus `run.py --save-on-supply-off`. This new M67 runner option is
  opt-in. When the camera powers itself off and a SAVE step remains, it reads the card as the camera left it, with
  one flagged save.

CLARITY's conversion was written before the power-off. EXPIRED's, NEGATIVE's, MONOCHROMATIC COLOR's and the combined
conversions were not. The power-off is stock's auto power-off acting during a long conversion (the workspace build
refuses the bus1 0x0A write, M39), so the emulated timing cannot say whether a camera would finish these passes. These
effects stay partial. No timing was relaxed and no expectation was changed to make them pass.

## Live effects versus AS SHOT

RAW CONVERSION's FILM SIMULATION row is stock's. AS SHOT selects the film recorded in the RAF, and a card film is
resolved through the card's slot (X100T_M67_CARD_FILM_IDENTITY.md).

The mod's effects come from the live settings at conversion time, not from the shot. This differs from FujiMod's
X70 manual, which lists per-conversion GRAIN EFFECT, CLARITY and MONOCHROME WC/MG rows.

Per-conversion effect rows are not implemented on the X100T, and this difference is documented, not hidden.

## DATE STAMP and NEGATIVE semantics

DATE STAMP is not applied to a conversion: the pass has no capture date to print, and printing the conversion's own
date would misstate when the picture was taken. NEGATIVE is applied by the same pass as in a shot. Its conversion did
not reach the card before the emulated power-off (above), so its result in a conversion is not verified.

NO CAMERA EXECUTION.
